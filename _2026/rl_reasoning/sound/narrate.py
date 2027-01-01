"""
The voice.  Narration owns time (domain invariant 1), so this runs before anything is drawn.

    python sound/narrate.py              synthesise what changed, write sound/build/voice.json, print the running time
    python sound/narrate.py --part 0/2 & python sound/narrate.py --part 1/2    fill the cache twice as fast, then run it plain
    python sound/narrate.py --check      also transcribe every beat with whisper and list lines that came out wrong
    python sound/narrate.py --say "..."  one-off line to sound/build/say.wav, with its phonemes
    python sound/narrate.py --phonemes   how every beat will be pronounced

voice.json: {beat_id: {"duration": s, "words": [[caption word, start, end], ...], "path": wav relative to the project}}
Times are beat-local. Words are exactly beat.text.split(). They come from the model's own token durations.

A Beat whose voice must differ from its caption uses Beat.say. Inside it you can also write
    [word](/phonemes/)   pronounce it exactly like this
    {0.6}                at least this much silence here
    {x0.85}              at the front: read the whole line at this fraction of normal speed
Words the voice always gets wrong belong in LEXICON below, and how a line is acted in DELIVERY, so script.py stays clean.
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import os
import re
import sys
import warnings
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, lfilter, resample_poly

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT)]
import dsp  # noqa: E402
from dsp import SR, db  # noqa: E402

BUILD = HERE / "build"
MODEL_DIR = Path(os.environ.get("KOKORO_DIR", "/tmp/claude-0/s/836210334861/scratchpad/models/kokoro"))
THREADS = int(os.environ.get("SOUND_THREADS", "2"))

# Voices are vectors, so a weighted sum is a new narrator. Auditioned on 25 lines of the script against the reel's
# narrator (pitch 129 Hz, range 14.6 st): this blend is the closest (134 Hz, 14.3 st), the clearest to whisper
# (1% word errors; george alone 4%, fable alone 2%) and scores highest on DNSMOS (3.52; the reel itself 3.25).
VOICE = {"bm_george": 0.6, "bm_fable": 0.4}
SPEED = 0.95
SENTENCE_GAP = 0.42            # silence between two sentences inside one Beat ("Same charge. Same mass.")
MASTER = 4                     # bump to redo mastering (not synthesis) for every line

# word -> phonemes, in the British misaki alphabet (see --phonemes)
LEXICON: dict[str, str] = {
    "Erdős": "ˈɛːdɪʃ",
    "Sedol": "sˈAdɒl",
    "Qwen": "kwˈɛn",
    "Qwen3": "kwˈɛnθɹˈiː",
}

# caption -> how it is performed, with the marks described above. Ignored where the Beat has its own `say`.
DELIVERY: dict[str, str] = {
    "Wait, wait. Wait.": "{x0.86} Wait. {0.35} Wait. {0.75} Wait.",
    "The policy.": "{x0.88} The policy.",
    "It was stamped in.": "{x0.86} It was stamped in.",
    "It has been stamped in.": "{x0.88} It has been stamped in.",
    "The move that works is stamped in.": "{x0.92} The move that works is stamped in.",
    "It learns to say wait.": "{x0.92} It learns to say wait.",
    "This is the policy gradient.": "{x0.92} This is the policy gradient.",
    "Try something. Score it. Push.": "{x0.92} Try something. {0.6} Score it. {0.6} Push.",
    "The cat. The checkers player. The chatbot. The machine that says wait.":
        "The cat. {0.6} The checkers player. {0.6} The chatbot. {0.6} The machine that says wait.",
    "Its push is one, minus those odds. Up by zero point eight.": "Its push is one, {0.2} minus those odds. {0.5} Up by zero point eight.",
}


# ------------------------------------------------------------------------------------------ voice


class Narrator:
    def __init__(self, voice=None, speed=SPEED):
        warnings.filterwarnings("ignore")
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        import torch
        from kokoro import KModel, KPipeline
        torch.set_num_threads(THREADS)
        repo = "hexgrad/Kokoro-82M"
        model = KModel(repo_id=repo, config=str(MODEL_DIR / "config.json"), model=str(MODEL_DIR / "kokoro-v1_0.pth")).eval()
        self.pipe = KPipeline(lang_code="b", repo_id=repo, model=model)
        mix = voice or VOICE
        self.voice = sum(w * torch.load(MODEL_DIR / "voices" / f"{v}.pt", weights_only=True) for v, w in mix.items())
        self.speed = speed

    def phonemes(self, spoken: str) -> str:
        return self.pipe.g2p(apply_lexicon(read_marks(spoken)[0]))[0]

    def speak(self, text: str, pace: float = 1.0) -> tuple[np.ndarray, list[list]]:
        """-> raw 24 kHz audio and [[spoken word, start, end], ...]."""
        audio, words, offset = [], [], 0.0
        for r in self.pipe(apply_lexicon(text), voice=self.voice, speed=self.speed * pace):
            y = r.audio.numpy()
            words += group_tokens(r.tokens, offset)
            audio.append(y)
            offset += len(y) / 24000
        return np.concatenate(audio), words


def read_marks(spoken: str) -> tuple[str, float, dict[int, float]]:
    """'{x0.9} Wait. {0.7} Wait.' -> ('Wait. Wait.', 0.9, {1: 0.7}); keys are indices of the word that follows the gap."""
    pace, gaps, words = 1.0, {}, []
    for w in spoken.split():
        if m := re.fullmatch(r"\{x([\d.]+)\}", w):
            pace = float(m[1])
        elif m := re.fullmatch(r"\{([\d.]+)\}", w):
            gaps[len(words)] = float(m[1])
        else:
            words.append(w)
    for i in range(1, len(words)):
        if re.search(r"[.?!:]$", words[i - 1]) and i not in gaps:
            gaps[i] = SENTENCE_GAP
    return " ".join(words), pace, gaps


def apply_lexicon(text: str) -> str:
    for word, ph in LEXICON.items():
        text = re.sub(rf"(?<![\w\[]){re.escape(word)}(?![\w\]])", f"[{word}](/{ph}/)", text)
    return text


def group_tokens(tokens, offset) -> list[list]:
    """Join misaki tokens into whitespace-separated words, as the caption splits them."""
    words, text, start, end = [], "", None, None
    for t in tokens:
        text += t.text
        speech = t.start_ts is not None and t.phonemes and re.search(r"\w", t.phonemes)
        if speech:
            start = t.start_ts if start is None else start
            end = t.end_ts
        if t.whitespace:
            if start is not None:
                words.append([text, start + offset, end + offset])
                text = ""
            start = end = None
    if text and start is not None:
        words.append([text, start + offset, end + offset])
    return words


def bare(w: str) -> str:
    return re.sub(r"[^a-z0-9]", "", w.lower())


def caption_times(caption: list[str], spoken: list[list], end: float) -> list[list]:
    """Give every caption word a time. Matching words keep their own; the rest share the gap in proportion to length."""
    a, b = [bare(w) for w in caption], [bare(w[0]) for w in spoken]
    times: list = [None] * len(caption)
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal" or (op == "replace" and i1 - i0 == j1 - j0):
            for i, j in zip(range(i0, i1), range(j0, j1)):
                times[i] = spoken[j][1:3]
        elif i1 > i0:                                  # replaced by a different number of words, or never spoken
            t0 = spoken[j0][1] if j1 > j0 else (spoken[j0 - 1][2] if j0 else 0.0)
            t1 = spoken[j1 - 1][2] if j1 > j0 else (spoken[j0][1] if j0 < len(spoken) else end)
            sizes = np.cumsum([0] + [max(len(w), 1) for w in a[i0:i1]])
            for k, i in enumerate(range(i0, i1)):
                times[i] = [t0 + (t1 - t0) * sizes[k] / sizes[-1], t0 + (t1 - t0) * sizes[k + 1] / sizes[-1]]
    return [[w, *t] for w, t in zip(caption, times)]


# -------------------------------------------------------------------------------------- mastering


def master(y24: np.ndarray) -> np.ndarray:
    """Close, warm, dry: the reel's narrator has no room around him at all. Balance matched to his, octave by octave."""
    x = resample_poly(y24.astype(np.float64), 2, 1)
    x = dsp.hp(x, 70, 2)
    x = dsp.shelf(x, 170, -1.2, high=False)
    x = dsp.peak_eq(x, 520, 2.4, 0.6)                  # body
    x = dsp.peak_eq(x, 2900, -0.8, 0.9)
    x = deess(x)
    x = dsp.shelf(x, 9500, 4.0)
    x += air(x)
    x *= db(-20 - speech_level(x))
    x = compress(x, threshold=-22, ratio=2.0)
    x *= db(-18 - speech_level(x))
    return np.tanh(x * 1.15) / 1.15                    # a trace of tape


def air(x, amount=0.5):
    """The model stops at 12 kHz; a breath of generated harmonics above that keeps the voice from sounding like a phone."""
    hi = dsp.bp(x, 4500, 9500, 2)
    return amount * dsp.hp(np.abs(hi), 10500, 4)


def speech_level(x) -> float:
    f = dsp.n(0.02)
    r = np.sqrt((x[:len(x) // f * f].reshape(-1, f) ** 2).mean(1)) + 1e-9
    return float(20 * np.log10(np.sqrt((r[r > r.max() * db(-25)] ** 2).mean())))


def envelope(x, attack, release):
    """Smoothed level: rises within `attack`, holds and falls over `release` seconds."""
    from scipy.ndimage import maximum_filter1d
    k, r = np.exp(-1 / (attack * SR)), np.exp(-1 / (release / 2 * SR))
    e = np.sqrt(lfilter([1 - k], [1, -k], x ** 2))
    e = maximum_filter1d(e, dsp.n(release / 3))
    return np.maximum(lfilter([1 - r], [1, -r], e), 1e-7)


def compress(x, threshold, ratio):
    over = np.maximum(20 * np.log10(envelope(x, 0.006, 0.12)) - threshold, 0)
    return x * db_arr(-over * (1 - 1 / ratio))


def deess(x, lo=5400, amount=0.8):
    hi = dsp.hp(x, lo, 4)
    s, e = envelope(hi, 0.002, 0.04), envelope(x, 0.01, 0.15)
    excess = np.maximum(20 * np.log10(s / e) + 9, 0)
    return x + hi * (db_arr(-excess * amount) - 1)


def db_arr(a):
    return 10 ** (a / 20)


def trim(y24, words, before=0.03, after=0.09):
    """Cut the silence the model leaves around the line; word times move with it."""
    f = 120                                            # 5 ms frames
    r = np.sqrt((y24[:len(y24) // f * f].reshape(-1, f) ** 2).mean(1))
    loud = np.flatnonzero(r > r.max() * db(-38)) * f / 24000
    a, z = max(loud[0] - before, 0), min(loud[-1] + f / 24000 + after, len(y24) / 24000)
    y = dsp.fade(y24[int(a * 24000):int(z * 24000)], 0.004, 0.02)
    clip = lambda t: float(np.clip(t - a, 0, z - a))
    return y, [[w, clip(s), clip(e)] for w, s, e in words]


# -------------------------------------------------------------------------------------------- film


def find_cut(y24, end, start) -> float:
    """
    Where one word can be parted from the next: the quietest 30 ms between them. If they run together with no dip
    ("Longer. Smoother."), part them where the hiss of an s begins or ends, so no consonant is left on the wrong side.
    """
    f, sr = 120, 24000
    frames = lambda x: 20 * np.log10(np.sqrt((x[:len(x) // f * f].reshape(-1, f) ** 2).mean(1)) + 1e-6)
    top = 20 * np.log10(np.abs(y24).max() + 1e-9)
    level = np.convolve(frames(y24) - top, np.ones(6) / 6, "same")
    a, z = int(end * sr / f), max(int(start * sr / f), int(end * sr / f) + 2)
    k = a + int(level[a:z].argmin())
    if level[k] > -31:
        hiss = np.convolve(frames(lfilter(*butter(3, 4500 / (sr / 2), "high"), y24)) - top, np.ones(4) / 4, "same")
        a, z = max(a - 14, 4), min(z + 8, len(hiss) - 5)
        step = hiss[a + 4:z + 4] - hiss[a - 4:z - 4]
        j = int(np.abs(step).argmax())
        k = a + j + (-4 if step[j] > 0 else 4)
    return (k + 0.5) * f / sr


def breathe(y24, words, gaps):
    """Open the line up: make the silence before word i at least gaps[i] seconds."""
    f, sr = 120, 24000
    r = 20 * np.log10(np.sqrt((y24[:len(y24) // f * f].reshape(-1, f) ** 2).mean(1)) / (np.abs(y24).max() + 1e-9) + 1e-6)
    out, moved, last, shift = [], [], 0, 0.0
    for i, (w, s, e) in enumerate(words):
        if i and i in gaps:
            t = find_cut(y24, words[i - 1][2], s)
            lo = hi = min(int(t * sr / f), len(r) - 1)
            while lo > 0 and r[lo - 1] < -40:
                lo -= 1
            while hi < len(r) - 1 and r[hi + 1] < -40:
                hi += 1
            extra = gaps[i] - (hi - lo) * f / sr
            if extra > 0:
                cut = int(t * sr)
                out += [dsp.fade(y24[last:cut], 0.006 if last else 0.0, 0.010), np.zeros(int(extra * sr), np.float32)]
                last, shift = cut, shift + extra
        moved.append([w, s + shift, e + shift])
    out.append(dsp.fade(y24[last:], 0.006 if last else 0.0, 0.0))
    return np.concatenate(out), moved


def key(*parts) -> str:
    return hashlib.sha1(json.dumps(parts, sort_keys=True).encode()).hexdigest()[:16]


def fill(film, part, parts, voice=None, speed=SPEED):
    """One of several parallel workers: only makes raw lines that are missing."""
    voice, narrator = voice or VOICE, None
    (BUILD / "raw").mkdir(parents=True, exist_ok=True)
    for bid, beat in film.beat_ids()[part::parts]:
        text, pace, _ = read_marks(beat.say or DELIVERY.get(beat.text, beat.text))
        k0 = key(voice, speed, pace, apply_lexicon(text))
        if not (BUILD / "raw" / f"{k0}.json").exists():
            narrator = narrator or Narrator(voice, speed)
            y, spoken = narrator.speak(text, pace)
            sf.write(BUILD / "raw" / f"{k0}.wav", y, 24000, subtype="FLOAT")
            (BUILD / "raw" / f"{k0}.json").write_text(json.dumps(spoken))


def narrate(film, voice=None, speed=SPEED, quiet=False) -> dict:
    """Two caches: raw/ is what the model said (slow to make), voice/ is what the film uses (instant to remake)."""
    voice = voice or VOICE
    raw, cache = BUILD / "raw", BUILD / "voice"
    raw.mkdir(parents=True, exist_ok=True), cache.mkdir(parents=True, exist_ok=True)
    narrator, out, fresh, used = None, {}, 0, set()
    for bid, beat in film.beat_ids():
        text, pace, gaps = read_marks(beat.say or DELIVERY.get(beat.text, beat.text))
        k0 = key(voice, speed, pace, apply_lexicon(text))
        k1 = key(k0, sorted(gaps.items()), MASTER)
        wav, meta = cache / f"{k1}.wav", cache / f"{k1}.json"
        if not (wav.exists() and meta.exists()):
            if not (raw / f"{k0}.json").exists():
                narrator = narrator or Narrator(voice, speed)
                y, spoken = narrator.speak(text, pace)
                sf.write(raw / f"{k0}.wav", y, 24000, subtype="FLOAT")
                (raw / f"{k0}.json").write_text(json.dumps(spoken))
                fresh += 1
                if not quiet and fresh % 20 == 0:
                    print(f"  {fresh} new lines ...", flush=True)
            y, _ = sf.read(raw / f"{k0}.wav", dtype="float32")
            y, spoken = trim(*breathe(y, json.loads((raw / f"{k0}.json").read_text()), gaps))
            x = dsp.fade(master(y), 0.003, 0.015)
            sf.write(wav, x, SR, subtype="PCM_24")
            meta.write_text(json.dumps({"said": text, "duration": len(x) / SR, "spoken": spoken}))
        m = json.loads(meta.read_text())
        used.add(wav.stem)
        words = caption_times(beat.text.split(), m["spoken"], m["duration"])
        out[bid] = {"duration": round(m["duration"], 4), "words": [[w, round(a, 3), round(z, 3)] for w, a, z in words],
                    "path": str(wav.relative_to(ROOT))}
    (BUILD / "voice.json").write_text(json.dumps(out, indent=0, ensure_ascii=False))
    for old in cache.iterdir():
        if old.stem not in used:
            old.unlink()
    if not quiet:
        print(f"{fresh} lines synthesised, {len(out) - fresh} from cache")
    return out


def report(film, voice):
    from domain import Timeline
    tl = Timeline.build(film, voice)
    speech = sum(v["duration"] for v in voice.values())
    words = sum(len(b.text.split()) for b in film.beats)
    mmss = lambda s: f"{int(s // 60)}:{s % 60:04.1f}"
    print(f"film {mmss(tl.duration)}  = speech {speech:.0f}s + air {tl.duration - speech:.0f}s; "
          f"{words / speech * 60:.0f} wpm in speech, {words / tl.duration * 60:.0f} wpm overall")
    t = 0
    for act in film.acts:
        d = sum(s.duration for s in tl.shots if s.shot in act.shots)
        print(f"  {act.id} {act.title:14s} {mmss(t)} - {mmss(t + d)}   {d:5.1f}s  {len(act.shots)} shots")
        t += d
    print("\n".join(tl.validate()) or "timeline valid")


def check(film, voice, limit=0.06):
    """Hear every line back with whisper and compare SOUNDS, not spellings, so 'weight' for 'wait' is no error."""
    from faster_whisper import WhisperModel
    from misaki import en
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    g2p = en.G2P(trf=False, british=True, fallback=None, unk="")
    squash = lambda s: re.sub(r"[ˈˌː\s\W]", "", s).translate(str.maketrans("ɐəᵻɪ", "aaii"))
    sound = lambda s: squash(g2p(re.sub(r"-", " ", apply_lexicon(s)))[0])
    ear = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=THREADS)
    memo_path = BUILD / "heard.json"
    memo = json.loads(memo_path.read_text()) if memo_path.exists() else {}
    who = json.dumps([VOICE, SPEED], sort_keys=True)
    bad = []
    for bid, beat in film.beat_ids():
        p = voice[bid]["path"]
        said = json.loads((ROOT / p).with_suffix(".json").read_text())["said"]
        if (k := f"{who} {said}") not in memo:
            x, _ = sf.read(ROOT / p, dtype="float32")
            x = np.pad(resample_poly(x, 1, 3), (6400, 8000)).astype(np.float32)
            segs, _ = ear.transcribe(x, condition_on_previous_text=False, temperature=0.0, max_new_tokens=60)
            memo[k] = " ".join(s.text.strip() for s in segs)
            memo_path.write_text(json.dumps(memo, indent=0, ensure_ascii=False))
        a, b = sound(read_marks(beat.spoken)[0]), sound(memo[k])
        d = 1 - difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()
        if d > limit:
            bad.append((d, bid, beat.spoken, memo[k]))
    print(f"\n{len(bad)} of {len(voice)} lines differ by ear (sound distance > {limit}):")
    for d, bid, said, heard in sorted(bad, reverse=True):
        print(f"  {d:.2f} {bid:16s} said  {said}\n{'':23s}heard {heard}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--phonemes", action="store_true")
    ap.add_argument("--say")
    ap.add_argument("--part", help="i/n: worker i of n, fills the cache only (then run once without it)")
    ap.add_argument("--speed", type=float, default=SPEED)
    a = ap.parse_args()
    if a.say:
        nar = Narrator(speed=a.speed)
        text, pace, gaps = read_marks(a.say)
        y, words = trim(*breathe(*nar.speak(text, pace), gaps))
        BUILD.mkdir(exist_ok=True)
        sf.write(BUILD / "say.wav", master(y), SR, subtype="PCM_24")
        print(nar.phonemes(a.say), [[w, round(s, 2), round(e, 2)] for w, s, e in words], f"{len(y) / 24000:.2f}s", sep="\n")
        return
    from script import FILM
    if a.phonemes:
        nar = Narrator(speed=a.speed)
        for bid, b in FILM.beat_ids():
            print(f"{bid:16s} {b.spoken}\n{'':16s} {nar.phonemes(b.spoken)}")
        return
    if a.part:
        fill(FILM, *map(int, a.part.split("/")), speed=a.speed)
        return
    voice = narrate(FILM, speed=a.speed)
    report(FILM, voice)
    if a.check:
        check(FILM, voice)


if __name__ == "__main__":
    main()
