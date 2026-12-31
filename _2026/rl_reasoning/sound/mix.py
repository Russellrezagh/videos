"""
The mix: voice + score + effects -> one 48 kHz stereo wav at -14 LUFS, true peak under -1 dBTP (the reel: -14.1, LRA 3.3).

    python sound/mix.py                              the whole film, timed by film.timeline() -> sound/build/mix.wav
    python sound/mix.py --no-music                   the reel's own recipe: voice, effects, and silence
    python sound/mix.py --timeline tl.json --cues cues.json --sections sections.json --out x.wav
    python sound/mix.py --range 60 90                only that stretch of film time (for shot previews; same levels)
    python sound/mix.py --stems --plot               also voice/music/sfx wavs, and a picture of levels and ducking

timeline: [{"id": beat id, "start": film seconds}, ...] or {"beats": [...], "duration": s}
cues:     [{"t": s, "sfx": name, "gain": dB, ...options such as "dur", "note"}], added to the ones in plan.py
sections: [[start, end, mood], ...], replaces the ones in plan.py
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT)]
import dsp  # noqa: E402
import score  # noqa: E402
import sfx  # noqa: E402
from dsp import SR, add, db, limit, n  # noqa: E402

BUILD = HERE / "build"
TARGET_LUFS, CEILING_DBTP = -14.0, -1.3
MUSIC_DB = -1.5                 # overall trim of the score
HUSH = (1.1, 0.55, 0.12)        # before every boom the score is gone: starts leaving, is gone, comes back (s before; s after)
DUCK_MUSIC, DUCK_SFX = -8.0, -2.5


# ------------------------------------------------------------------------------------------ inputs


def film_timeline(voice):
    """The same Timeline the pictures use, so sound and picture cannot drift apart."""
    try:
        import film
        return film.timeline()
    except ImportError as e:                                   # a venv without skia: rebuild it from the same two inputs
        print(f"note: film.py not importable here ({e.name}); building the timeline from script.py + voice.json")
        from domain import Timeline
        from script import FILM
        return Timeline.build(FILM, voice)


def read_timeline(path):
    d = json.loads(Path(path).read_text())
    beats = d["beats"] if isinstance(d, dict) else d
    return [(b["id"], b["start"]) for b in beats], d.get("duration") if isinstance(d, dict) else None


# ------------------------------------------------------------------------------------------- buses


def voice_bus(voice, starts, total):
    bus = np.zeros(n(total), np.float32)
    for bid, t in starts:
        if bid not in voice:
            print(f"no voice yet for {bid}: run narrate.py")
            continue
        x, sr = sf.read(ROOT / voice[bid]["path"], dtype="float32")
        assert sr == SR
        add(bus, x, t)
    return bus


def speech_curve(voice, starts, total, attack=0.10, release=0.55, rate=200):
    """1 while a line is spoken, easing out over `release`: short breaths barely lift the music, long ones let it bloom."""
    m = int(total * rate) + 1
    on = np.zeros(m)
    for bid, t in starts:
        on[int(max(0, t - attack - 0.05) * rate):int((t + voice[bid]["duration"] - 0.05) * rate)] = 1
    out, s = np.empty(m), 0.0
    up, down = 1 - np.exp(-1 / (attack / 2 * rate)), 1 - np.exp(-1 / (release * rate))
    for i, v in enumerate(on):
        s += (v - s) * (up if v > s else down)
        out[i] = s
    return out


def duck(bus, curve, depth_db, rate=200):
    t = np.arange(len(bus)) / SR * rate
    g = np.interp(t, np.arange(len(curve)), db_arr(depth_db * curve)).astype(np.float32)
    return bus * g[:, None]


def db_arr(a):
    return 10 ** (np.asarray(a) / 20)


def hush(bus, cues):
    """Silence is what makes a landing land. The score leaves before each boom and returns inside it."""
    out, gone, back = HUSH
    for c in cues:
        if c["sfx"] == "boom":
            a, b, z = n(max(0, c["t"] - out)), n(max(0, c["t"] - gone)), n(c["t"])
            bus[a:b] *= np.linspace(1, 0, b - a, dtype=np.float32)[:, None] ** 1.5
            bus[b:z] = 0
            e = min(z + n(back), len(bus))
            bus[z:e] *= np.linspace(0, 1, e - z, dtype=np.float32)[:, None]
    return bus


def sfx_bus(cues, total):
    bus = np.zeros((n(total), 2), np.float32)
    for i, c in enumerate(sorted(cues, key=lambda c: c["t"])):
        opts = {k: v for k, v in c.items() if k not in ("t", "sfx", "gain", "why")}
        x, anchor = sfx.render(c["sfx"], seed=opts.pop("seed", i), **opts)
        add(bus, x, c["t"] - anchor, db(c.get("gain", 0.0)))
    return bus


# ------------------------------------------------------------------------------------------ master


def true_peak_level(x, block=SR * 20):
    """Per-sample level that includes the peaks between samples (4x oversampled)."""
    out, pad = np.empty(len(x), np.float32), 64
    for i in range(0, len(x), block):
        a, z = max(0, i - pad), min(len(x), i + block + pad)
        y = np.abs(resample_poly(x[a:z], 4, 1, axis=0)).max(1)
        y = y[:(z - a) * 4].reshape(-1, 4).max(1)
        out[i:min(i + block, len(x))] = y[i - a:i - a + min(block, len(x) - i)]
    return out


def tp_limit(x, ceiling_db):
    level = np.maximum(true_peak_level(x), np.abs(x).max(1))
    g = dsp.gain_curve(level, db(ceiling_db), 0.003, 0.09)
    return (x * g[:, None]).astype(np.float32)


def master(x):
    x = dsp.hp(x, 24).astype(np.float32)
    gain = TARGET_LUFS - dsp.loudness(x)
    for _ in range(3):
        y = tp_limit(x * db(gain), CEILING_DBTP)
        miss = TARGET_LUFS - dsp.loudness(y)
        if abs(miss) < 0.08:
            break
        gain += miss
    return y, gain


def measure(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    r = r[r.rindex("Summary:"):]
    pick = lambda k: float(re.search(rf"{k}:\s+(-?[\d.]+|-?inf)", r).group(1))
    return {"I": pick("I"), "LRA": pick("LRA"), "TP": pick("Peak")}


# -------------------------------------------------------------------------------------------- main


def plot(path, voice, music, effects, mix, curve, t0):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    step = n(0.1)
    lev = lambda x: 20 * np.log10(np.sqrt((x[:len(x) // step * step].reshape(-1, step * (1 if x.ndim == 1 else 2)) ** 2).mean(1)) + 1e-5)
    rows = max(1, int(np.ceil(len(mix) / SR / 120)))
    fig, ax = plt.subplots(rows, 1, figsize=(22, 3.0 * rows), squeeze=False)
    for r, a in enumerate(ax[:, 0]):
        for x, c, l in ((mix, "#bbbbbb", "mix"), (voice, "#2b5edd", "voice"), (music, "#1c8a5c", "music, ducked"), (effects, "#de6812", "effects")):
            y = lev(x)
            a.plot(np.arange(len(y)) * 0.1 + t0, y, c, lw=1, label=l)
        a.set_xlim(t0 + r * 120, t0 + (r + 1) * 120), a.set_ylim(-75, -3), a.grid(alpha=0.3)
    ax[0, 0].legend(loc="lower right", ncol=4)
    plt.tight_layout(), plt.savefig(path, dpi=60)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--voice", default=BUILD / "voice.json")
    ap.add_argument("--timeline"), ap.add_argument("--cues"), ap.add_argument("--sections")
    ap.add_argument("--out", default=BUILD / "mix.wav")
    ap.add_argument("--no-music", action="store_true"), ap.add_argument("--no-plan", action="store_true", help="ignore plan.py cues")
    ap.add_argument("--stems", action="store_true"), ap.add_argument("--plot", action="store_true")
    ap.add_argument("--range", nargs=2, type=float)
    a = ap.parse_args()

    voice = json.loads(Path(a.voice).read_text())
    cues, sections, total = [], [], None
    if a.timeline:
        starts, total = read_timeline(a.timeline)
    if not a.timeline or not (a.no_plan and a.sections):
        import plan
        tl = film_timeline(voice)
        if not a.timeline:
            starts, total = [(b.id, b.start) for s in tl.shots for b in s.beats], tl.duration
        if not a.no_plan:
            lost: list[str] = []
            cues += plan.cues(tl, lost)
            print("\n".join(lost), end="\n" if lost else "")
        sections = plan.sections(tl)
    if a.cues:
        cues += json.loads(Path(a.cues).read_text())
    if a.sections:
        sections = json.loads(Path(a.sections).read_text())
    total = total or max(t + voice[b]["duration"] for b, t in starts) + 2.0

    starts_ok = [(b, t) for b, t in starts if b in voice]
    v, curve = voice_bus(voice, starts, total), speech_curve(voice, starts_ok, total)
    m = np.zeros((n(total), 2), np.float32) if a.no_music else duck(hush(score.render(sections, total), cues), curve, DUCK_MUSIC) * np.float32(db(MUSIC_DB))
    e = duck(sfx_bus(cues, total), curve, DUCK_SFX)
    x, gain = master(v[:, None] + m + e)
    x[-n(1.8):] *= np.cos(np.linspace(0, np.pi / 2, n(1.8), dtype=np.float32))[:, None] ** 2

    lo, hi = (n(a.range[0]), n(a.range[1])) if a.range else (0, len(x))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    sf.write(a.out, x[lo:hi], SR, subtype="PCM_24")
    if a.stems:
        for name, s in (("voice", v), ("music", m), ("sfx", e)):
            sf.write(Path(a.out).with_name(f"{Path(a.out).stem}_{name}.wav"), s[lo:hi] * np.float32(db(gain)), SR, subtype="PCM_24")
    if a.plot:
        k = np.float32(db(gain))
        plot(Path(a.out).with_suffix(".png"), v[lo:hi] * k, m[lo:hi] * k, e[lo:hi] * k, x[lo:hi], curve, lo / SR)
    r = measure(a.out)
    print(f"score plays {sum(z - q for q, z, m in sections if m != 'silence') / total:.0%} of the film" if not a.no_music else "no score")
    print(f"{a.out}: {(hi - lo) / SR:.1f}s, {len(cues)} cues, {len(sections)} music sections | "
          f"{r['I']:.1f} LUFS, LRA {r['LRA']:.1f}, true peak {r['TP']:.1f} dBTP")


if __name__ == "__main__":
    main()
