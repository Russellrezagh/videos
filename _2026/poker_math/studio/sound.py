"""Card-table sound effects, synthesised here, and the final mix with voice and music."""
from __future__ import annotations

import json
import wave

import numpy as np
from scipy.signal import butter, resample_poly, sosfilt, sosfiltfilt

from .music import score
from .paths import SOUND, TIMELINE, VOICE

RATE = 48_000
_rng = np.random.default_rng(11)

SPEECH, MUSIC = 0.115, 0.085  # average levels (RMS) before the final loudness pass
# How much music is left while someone talks: less in the range that carries speech.
UNDER_VOICE, UNDER_VOICE_MID, SPEECH_BAND = 0.24, 0.10, (350, 3800)


def _env(n: int, attack: float, decay: float) -> np.ndarray:
    t = np.arange(n) / RATE
    return np.minimum(1, t / attack) * np.exp(-t / decay)


def _band(x: np.ndarray, lo: float, hi: float, order: int = 2) -> np.ndarray:
    return sosfilt(butter(order, [lo, hi], "bandpass", fs=RATE, output="sos"), x)


def _noise(seconds: float) -> np.ndarray:
    return _rng.normal(0, 1, int(seconds * RATE))


def _norm(x: np.ndarray, peak: float) -> np.ndarray:
    return x / (np.abs(x).max() + 1e-9) * peak


def card() -> np.ndarray:
    n = _noise(0.16)
    return _norm(_band(n, 1800, 7500) * _env(len(n), 0.012, 0.028), 0.30)


def chips() -> np.ndarray:
    out = np.zeros(int(0.5 * RATE))
    for start in (0.0, 0.055, 0.12, 0.165):
        n = int(0.22 * RATE)
        t = np.arange(n) / RATE
        clink = sum(a * np.sin(2 * np.pi * f * _rng.uniform(0.98, 1.02) * t) * np.exp(-t / d)
                    for f, a, d in ((3100, 1, 0.022), (4700, 0.6, 0.016), (6900, 0.35, 0.010)))
        i = int(start * RATE)
        out[i:i + n] += clink * _rng.uniform(0.6, 1.0)
    return _norm(out, 0.22)


def whoosh() -> np.ndarray:
    n = _noise(0.95)
    t = np.linspace(0, 1, len(n))
    low, high = _band(n, 180, 700), _band(n, 700, 2600)
    return _norm((low * (1 - t) + high * t * 0.7) * np.sin(np.pi * t) ** 2, 0.26)


def tick() -> np.ndarray:
    t = np.arange(int(0.08 * RATE)) / RATE
    return _norm(np.sin(2 * np.pi * 1250 * t) * np.exp(-t / 0.012), 0.20)


def good() -> np.ndarray:
    out = np.zeros(int(1.1 * RATE))
    for start, f in ((0.0, 659.3), (0.09, 987.8)):
        n = len(out) - int(start * RATE)
        t = np.arange(n) / RATE
        out[-n:] += (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)) * _env(n, 0.004, 0.22)
    return _norm(out, 0.20)


def fold() -> np.ndarray:
    t = np.arange(int(0.4 * RATE)) / RATE
    thud = np.sin(2 * np.pi * (95 * t + 25 * np.exp(-t / 0.03) * 0.03)) * np.exp(-t / 0.09)
    slide = _band(_noise(0.4), 500, 2200) * _env(len(t), 0.02, 0.06) * 0.25
    return _norm(thud + slide, 0.34)


EFFECTS = {f.__name__: f for f in (card, chips, whoosh, tick, good, fold)}

# --------------------------------------------------------------------------- #
# Mix
# --------------------------------------------------------------------------- #

def _read_voice(beat_id: str) -> np.ndarray:
    import soundfile as sf
    audio, rate = sf.read(VOICE / f"{beat_id}.wav")
    return resample_poly(audio, RATE // rate, 1)


def _events(scene: str) -> list[dict]:
    return json.loads((TIMELINE / f"{scene}.json").read_text())["events"]


def _music(scenes: list[tuple[str, float]], total: float) -> np.ndarray:
    from .voice import load
    from script import BEATS

    starts = dict(scenes)
    spoken = {e["id"]: starts[scene] + e["t"] for scene in starts for e in _events(scene) if e["kind"] == "voice"}
    last = max((e for e in _events("ColdOpen") if e["kind"] == "voice"), key=lambda e: e["t"])["id"]
    return score(scenes, total,
                 title=spoken[last] + load(BEATS[last]).duration + 0.25,
                 climb=spoken["end4"] + load(BEATS["end4"]).marks["many"],
                 finale=spoken["end6"] - 0.3)


def mix(scenes: list[tuple[str, float]], total: float, path) -> None:
    """scenes: (name, start time in the finished film). Writes a stereo wav."""
    n = int(total * RATE) + 1
    voice, effects = np.zeros(n), np.zeros(n)
    bank = {name: make() for name, make in EFFECTS.items()}
    for scene, offset in scenes:
        for e in _events(scene):
            i = int((offset + e["t"]) * RATE)
            clip = _read_voice(e["id"]) if e["kind"] == "voice" else bank[e["id"]] * e["gain"]
            clip = clip[:n - i]
            (voice if e["kind"] == "voice" else effects)[i:i + len(clip)] += clip

    voice = sosfilt(butter(2, 70, "highpass", fs=RATE, output="sos"), voice)
    spoken = voice[np.abs(voice) > 0.01]
    voice *= SPEECH / np.sqrt((spoken**2).mean())

    # The music steps back while someone is talking and leans in when they stop.
    bed = _music(scenes, total)[:n]
    bed *= MUSIC / np.sqrt((bed**2).mean())
    hop = RATE // 100
    level = np.sqrt(np.add.reduceat(voice**2, np.arange(0, n, hop)) / hop)
    talking = np.convolve(level > 0.012, np.ones(90), "same") > 0
    smooth = np.convolve(np.pad(talking.astype(float), 30, "edge"), np.hanning(61) / np.hanning(61).sum(), "valid")
    talk = np.interp(np.arange(n), np.arange(len(smooth)) * hop, smooth)[:, None]
    middle = sosfiltfilt(butter(2, SPEECH_BAND, "bandpass", fs=RATE, output="sos"), bed, axis=0)
    bed = (bed - middle) * (1 - (1 - UNDER_VOICE) * talk) + middle * (1 - (1 - UNDER_VOICE_MID) * talk)
    bed *= np.clip((n - np.arange(n)) / (2.5 * RATE), 0, 1)[:, None]
    out = bed + (voice + 0.55 * effects)[:, None]
    out *= min(1, 0.98 / np.abs(out).max())
    SOUND.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as f:
        f.setnchannels(2), f.setsampwidth(2), f.setframerate(RATE)
        f.writeframes((out * 32767).astype("<i2").tobytes())
