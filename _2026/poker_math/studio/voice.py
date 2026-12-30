"""Narration: text -> speech (Kokoro) -> per-word timing (forced alignment).

Results are cached by text, so editing one line only re-records that line.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import soundfile as sf

from .paths import ASSETS, VOICE

SPEAKER, SPEED, RATE = "am_michael", 0.95, 24_000

# Words missing from the aligner's dictionary, replaced by sound-alikes.
ALIGN_AS = {
    "red's": "reds", "hold'em": "hold them", "gutshot": "gut shot", "semi-bluff": "semi bluff", "bluffing": "bluffing",
    "bayesian": "bay easy in", "neumann": "new man", "outvoted": "out voted", "rarer": "rare",
    "overpaying": "over paying", "mathematicians": "mathematicians", "royal": "royal",
}


@dataclass(frozen=True)
class Recording:
    path: Path
    duration: float
    marks: dict[str, float]


def _signature(beat) -> str:
    return hashlib.sha1(f"{beat.marked}|{SPEAKER}|{SPEED}|v3".encode()).hexdigest()


def load(beat) -> Recording:
    meta = json.loads((VOICE / f"{beat.id}.json").read_text())
    if meta["signature"] != _signature(beat):
        raise RuntimeError(f"Narration for {beat.id!r} is stale: run `python build.py voice`")
    return Recording(VOICE / f"{beat.id}.wav", meta["duration"], meta["marks"])


def record_all(beats, jobs: int = 3) -> None:
    from concurrent.futures import ProcessPoolExecutor

    VOICE.mkdir(parents=True, exist_ok=True)
    stale = [b for b in beats if not _is_fresh(b)]
    shares = [stale[i::jobs] for i in range(jobs) if stale[i::jobs]]
    problems = []
    with ProcessPoolExecutor(jobs) as pool:
        for found in pool.map(_record, shares):
            problems += found
    if problems:
        raise SystemExit("\n".join(problems))


def _record(beats) -> list[str]:
    """Record some beats; returns what went wrong, so one bad line doesn't stop the rest."""
    from kokoro_onnx import Kokoro

    speaker, problems = Kokoro(str(ASSETS / "kokoro-q8.onnx"), str(ASSETS / "voices.npz")), []
    for beat in beats:
        audio, _ = speaker.create(beat.text, voice=SPEAKER, speed=SPEED, lang="en-us")
        audio = _trim(np.asarray(audio, dtype=np.float32))
        try:
            starts = _word_starts(beat, audio)
        except RuntimeError as problem:
            problems.append(str(problem))
            continue
        sf.write(VOICE / f"{beat.id}.wav", audio, RATE)
        (VOICE / f"{beat.id}.json").write_text(json.dumps({
            "signature": _signature(beat),
            "duration": len(audio) / RATE,
            "marks": {name: starts[i] for name, i in beat.marks.items()},
        }, indent=1))
        print(f"  {beat.id:10s} {len(audio) / RATE:5.1f}s", flush=True)
    return problems


def _is_fresh(beat) -> bool:
    try:
        load(beat)
        return True
    except (FileNotFoundError, RuntimeError, KeyError):
        return False


def _trim(audio: np.ndarray, floor: float = 0.004, pad: float = 0.03) -> np.ndarray:
    loud = np.flatnonzero(np.abs(audio) > floor)
    p = int(pad * RATE)
    return audio[max(0, loud[0] - p):loud[-1] + p]


def _word_starts(beat, audio: np.ndarray) -> list[float]:
    """Start time of every word, by aligning the known text to the audio."""
    from pocketsphinx import Decoder
    from scipy.signal import resample_poly

    spoken, owner = [], []
    words = [w for w in beat.text.split() if re.search(r"\w", w)]
    for i, word in enumerate(words):
        clean = re.sub(r"[^a-z'\- ]", "", word.lower()).strip("'-")
        for piece in ALIGN_AS.get(clean, clean).replace("-", " ").split():
            spoken.append(piece)
            owner.append(i)

    decoder = Decoder(lm=None, samprate=16_000, loglevel="FATAL")
    missing = [w for w in spoken if decoder.lookup_word(w) is None]
    if missing:
        raise RuntimeError(f"{beat.id}: add {missing} to ALIGN_AS")
    decoder.set_align_text(" ".join(spoken))
    padded = np.concatenate([audio, np.zeros(RATE // 3, dtype=np.float32)])  # room to finish the last word
    pcm = (np.clip(resample_poly(padded, 2, 3), -1, 1) * 32_000).astype(np.int16).tobytes()
    decoder.start_utt()
    decoder.process_raw(pcm, full_utt=True)
    decoder.end_utt()
    segments = [s for s in decoder.seg() or [] if not s.word.startswith(("<", "["))]
    times = [s.start_frame / 100 for s in segments]
    heard = [re.sub(r"\(\d+\)$", "", s.word) for s in segments]
    missing = len(spoken) - len(heard)
    if heard != spoken[:len(heard)] or missing > 2:
        raise RuntimeError(f"{beat.id}: could not align narration; got {heard}")
    end = len(audio) / RATE  # a short last word can get swallowed; place it by hand
    times += [end - 0.22 * (missing - k) for k in range(missing)]
    starts: list[float] = [None] * len(words)
    for at, i in zip(times, owner):
        if starts[i] is None:
            starts[i] = at
    return starts
