"""An original lo-fi score: electric piano, soft bass, dusty drums and a worn record.

The film tells the music three things: where chapters start, when the viewer is thinking, and
when to bring in the beat. Everything else (chords, voicings, melody) is composed here.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np
from scipy.signal import butter, oaconvolve, sosfilt, sosfiltfilt

RATE = 48_000
BPM = 74
BEAT = 60 / BPM
BAR = 4 * BEAT
SWING = 0.17  # how late every second eighth-note lands, in eighths

_rng = np.random.default_rng(1928)

# --------------------------------------------------------------------------- #
# Harmony
# --------------------------------------------------------------------------- #
#: Notes above the root, without the root: the bass has that.
COLOURS = {
    "maj9": (4, 7, 11, 14), "min9": (3, 7, 10, 14), "min11": (3, 10, 14, 17), "13": (4, 9, 10, 14), "b13": (4, 8, 10, 13),
    "9sus": (5, 10, 14, 19), "6/9": (4, 7, 9, 14), "m7b5": (3, 6, 10, 17), "min7": (3, 7, 10, 17),
}


@dataclass(frozen=True)
class Chord:
    root: int  # semitones above the key note
    colour: str

    def voiced(self, key: int, near: tuple[int, ...] | None) -> tuple[int, ...]:
        """Close position around middle C, moving each finger as little as possible."""
        classes = sorted({(key + self.root + i) % 12 for i in COLOURS[self.colour]})
        shapes = []
        for turn in range(len(classes)):
            for floor in (48, 60):
                notes, last = [], floor
                for c in classes[turn:] + classes[:turn]:
                    n = last + (c - last) % 12
                    notes.append(n)
                    last = n + 1
                if 52 <= notes[0] and notes[-1] <= 74:
                    shapes.append(tuple(notes))
        target = near or (56, 60, 63, 67)
        return min(shapes, key=lambda s: sum(abs(a - b) for a, b in zip(s, target)))

    def bass(self, key: int) -> tuple[int, int]:
        """Root, and the fifth that fits the chord."""
        root = 34 + (key + self.root - 34) % 12
        return root, root + (6 if self.colour == "m7b5" else 7) - (12 if root > 40 else 0)


WARM = (Chord(2, "min9"), Chord(7, "13"), Chord(0, "maj9"), Chord(9, "min9"))
DRIFT = (Chord(5, "maj9"), Chord(4, "min7"), Chord(2, "min11"), Chord(0, "maj9"))
STROLL = (Chord(0, "maj9"), Chord(9, "min9"), Chord(2, "min9"), Chord(7, "9sus"))
SHADY = (Chord(9, "min9"), Chord(5, "maj9"), Chord(11, "m7b5"), Chord(4, "b13"))
HOME = (Chord(5, "maj9"), Chord(7, "9sus"), Chord(0, "6/9"), Chord(0, "maj9"))


@dataclass(frozen=True)
class Mood:
    chords: tuple[Chord, ...]
    key: int = 3           # E flat, the most lo-fi of keys
    drums: float = 1.0
    pad: float = 0.0
    melody: float = 0.6


MOODS = {
    "Hook": Mood(DRIFT, 3, pad=0.5),
    "KindOfGame": Mood(WARM, 3, 0.9, pad=0.6),
    "Stakes": Mood(STROLL, 1),
    "Cards": Mood(WARM, 5),
    "OneHand": Mood(STROLL, 3, 1.05),
    "Luck": Mood(DRIFT, 0, 0.9, pad=0.6),
    "Chance": Mood(WARM, 1),
    "Price": Mood(STROLL, 5),
    "Bluff": Mood(SHADY, 0, 1.0, pad=0.3),
    "Balance": Mood(SHADY, 3, 0.9, pad=0.6),
    "Reading": Mood(DRIFT, 5, 0.9, pad=0.3),
    "Better": Mood(WARM, 3, 1.05),
    "YourTurn": Mood(STROLL, 1, 1.0),
    "Ending": Mood(HOME, 3, 0.0, pad=1.0, melody=0.8),
}

# --------------------------------------------------------------------------- #
# Instruments
# --------------------------------------------------------------------------- #

def _t(seconds: float) -> np.ndarray:
    return np.arange(int(seconds * RATE)) / RATE


def _hz(midi: float) -> float:
    return 440 * 2 ** ((midi - 69) / 12)


def _pass(x: np.ndarray, kind: str, hz, order: int = 2) -> np.ndarray:
    return sosfilt(butter(order, hz, kind, fs=RATE, output="sos"), x)


def _held(t: np.ndarray, held: float, tail: float = 0.12) -> np.ndarray:
    """Let go of a note without a click."""
    return np.clip((held + tail - t) / tail, 0, 1) ** 1.5


@lru_cache(maxsize=None)
def rhodes(midi: int, held: float) -> np.ndarray:
    """Two-operator FM: a round tone with a struck-metal edge that fades first."""
    t, f = _t(held + 0.15), _hz(midi)
    body = np.sin(2 * np.pi * f * t + (1.5 * np.exp(-t / 0.45) + 0.5) * np.sin(2 * np.pi * f * t))
    tine = 0.22 * np.exp(-t / 0.11) * np.sin(2 * np.pi * min(f * 7, 6000) * t)
    detuned = 0.35 * np.sin(2 * np.pi * f * 1.0025 * t)
    return (body + detuned + tine) * np.minimum(1, t / 0.006) * np.exp(-t / 2.4) * _held(t, held)


@lru_cache(maxsize=None)
def bass(midi: int, held: float) -> np.ndarray:
    t, f = _t(held + 0.12), _hz(midi)
    tone = np.sin(2 * np.pi * f * t) + 0.35 * np.exp(-t / 0.25) * np.sin(4 * np.pi * f * t) + 0.1 * np.sin(6 * np.pi * f * t) * np.exp(-t / 0.1)
    return np.tanh(1.3 * tone) * np.minimum(1, t / 0.012) * np.exp(-t / 1.6) * _held(t, held)


@lru_cache(maxsize=None)
def pluck(midi: int, held: float) -> np.ndarray:
    """Something between a kalimba and a muted guitar."""
    t, f = _t(held + 0.6), _hz(midi)
    tone = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.55) + 0.3 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.2) + 0.12 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t / 0.08)
    return tone * np.minimum(1, t / 0.004) * _held(t, held + 0.4, 0.2)


@lru_cache(maxsize=None)
def pad(midi: int, held: float) -> np.ndarray:
    t, f = _t(held + 1.2), _hz(midi)
    voices = sum(np.sin(2 * np.pi * f * d * t + p) + 0.3 * np.sin(4 * np.pi * f * d * t + p) for d, p in ((0.997, 0), (1.0, 1.3), (1.0035, 2.6)))
    return voices / 3 * np.clip(t / 0.9, 0, 1) * _held(t, held, 1.2)


@lru_cache(maxsize=None)
def drum(name: str, take: int = 0) -> np.ndarray:
    rng = np.random.default_rng(100 + take)
    if name == "kick":
        t = _t(0.32)
        return (np.sin(2 * np.pi * (47 * t + 3.4 * (1 - np.exp(-t / 0.032)))) * np.exp(-t / 0.11) + _pass(rng.normal(0, 0.25, len(t)), "lowpass", 900) * np.exp(-t / 0.006)) * 0.9
    if name == "snare":
        t = _t(0.3)
        rattle = _pass(rng.normal(0, 1, len(t)), "bandpass", [900, 4800]) * np.exp(-t / 0.075)
        return 0.75 * rattle + 0.35 * np.sin(2 * np.pi * 185 * t) * np.exp(-t / 0.05)
    if name == "rim":
        t = _t(0.12)
        return (np.sin(2 * np.pi * 820 * t) + 0.5 * np.sin(2 * np.pi * 1630 * t)) * np.exp(-t / 0.014) * 0.5
    t = _t(0.28 if name == "open" else 0.09)
    return _pass(rng.normal(0, 1, len(t)), "bandpass", [5200, 9500]) * np.exp(-t / (0.09 if name == "open" else 0.022)) * 0.55


# --------------------------------------------------------------------------- #
# The band
# --------------------------------------------------------------------------- #

@dataclass
class Tape:
    """Two stereo tracks: the band, and the drums, so the drums can step out alone."""

    seconds: float
    band: np.ndarray = field(init=False)
    drums: np.ndarray = field(init=False)

    def __post_init__(self):
        n = int((self.seconds + 6) * RATE)
        self.band, self.drums = np.zeros((n, 2), np.float32), np.zeros((n, 2), np.float32)

    def put(self, track: np.ndarray, sound: np.ndarray, at: float, gain: float, pan: float = 0.0, loose: float = 0.007) -> None:
        i = max(0, int((at + _rng.normal(0, loose)) * RATE))
        sound = sound[:len(track) - i]
        gain *= _rng.uniform(0.9, 1.08)
        track[i:i + len(sound), 0] += sound * gain * np.cos((pan + 1) * np.pi / 4)
        track[i:i + len(sound), 1] += sound * gain * np.sin((pan + 1) * np.pi / 4)


def _eighth(k: float) -> float:
    """Seconds into the bar of the k-th eighth note, swung."""
    whole = int(k)
    late = SWING if whole % 2 else 0
    return (k + late) * BEAT / 2


KICKS = ((0, 3, 5), (0, 5), (0, 3, 6.5), (0, 2.5, 5))


def _keys(tape: Tape, at: float, notes: tuple[int, ...], bar: int) -> None:
    """A strummed chord, and a softer answer later in the bar."""
    for i, n in enumerate(notes):
        tape.put(tape.band, rhodes(n, BAR * 0.92), at + 0.018 * i, 0.105, pan=-0.35 + 0.23 * i)
    if bar % 2:
        for i, n in enumerate(notes[1:]):
            tape.put(tape.band, rhodes(n, BEAT * 0.8), at + _eighth(5) + 0.012 * i, 0.055, pan=-0.2 + 0.2 * i)


def _bassline(tape: Tape, at: float, chord: Chord, following: Chord, key: int, bar: int) -> None:
    root, fifth = chord.bass(key)
    tape.put(tape.band, bass(root, BEAT * 1.6), at, 0.19)
    tape.put(tape.band, bass(fifth if bar % 2 else root, BEAT * 0.8), at + _eighth(5), 0.135)
    if bar % 4 == 3:  # lean into the next chord from a half step below
        tape.put(tape.band, bass(following.bass(key)[0] - 1, BEAT * 0.35), at + _eighth(7), 0.095)


def _beat(tape: Tape, at: float, bar: int, gain: float) -> None:
    for k in KICKS[(bar * 7 + bar // 4) % len(KICKS)]:
        tape.put(tape.drums, drum("kick"), at + _eighth(k), 0.34 * gain, loose=0.004)
    for beat in (2, 6):
        tape.put(tape.drums, drum("snare", bar % 3), at + _eighth(beat) + 0.014, 0.40 * gain, pan=0.05, loose=0.004)
    for k in range(8):
        if k == 7 and bar % 4 == 3:
            tape.put(tape.drums, drum("open"), at + _eighth(k), 0.12 * gain, pan=0.3)
        elif k % 2 == 0 or (k * 5 + bar) % 3:
            tape.put(tape.drums, drum("hat", k % 4), at + _eighth(k), (0.19 if k % 2 else 0.12) * gain, pan=0.3)
    if bar % 8 == 7:
        tape.put(tape.drums, drum("rim"), at + _eighth(4.5), 0.22 * gain, pan=-0.3)


def _tune(tape: Tape, at: float, chord: Chord, key: int, state: dict, gain: float) -> None:
    """Two or three notes that move by step and rest on a note of the chord."""
    scale = [n for n in range(67, 87) if (n - key) % 12 in (0, 2, 4, 7, 9)]
    goal = [n for n in range(67, 87) if (n - key - chord.root) % 12 in {i % 12 for i in COLOURS[chord.colour]} and (n - key) % 12 in (0, 2, 4, 7, 9)]
    here = state.get("note", 74)
    rhythm = [(1, 3), (2, 3, 5), (3, 5), (1, 2, 5)][int(_rng.integers(4))]
    for i, k in enumerate(rhythm):
        pool = goal if i == len(rhythm) - 1 else scale
        near = sorted(pool, key=lambda n: abs(n - here - (2 if _rng.random() < 0.5 else -2)))
        here = near[0] if near[0] != here or len(near) < 2 else near[1]
        tape.put(tape.band, pluck(here, BEAT * (1.4 if i == len(rhythm) - 1 else 0.5)), at + _eighth(k), 0.12 * gain, pan=0.25)
    state["note"] = here


def _play(tape: Tape, start: float, end: float, mood: Mood, beat_from: float) -> None:
    """One chapter: a soft first bar under the title, then the groove."""
    bars = max(1, int(np.ceil((end - start) / BAR)))
    voicing, state = None, {}
    for bar in range(bars):
        at = start + bar * BAR
        if at + 0.4 * BAR > end:  # not enough of the chapter left for another bar
            break
        chord, following = mood.chords[bar % 4], mood.chords[(bar + 1) % 4]
        voicing = chord.voiced(mood.key, voicing)
        _keys(tape, at, voicing, bar)
        if mood.pad:
            for n in voicing[:3]:
                tape.put(tape.band, pad(n, BAR), at, 0.03 * mood.pad)
        if bar >= 1:
            _bassline(tape, at, chord, following, mood.key, bar)
            if mood.drums and at >= beat_from - 0.3 * BAR and at + BAR <= end + 0.4 * BAR:
                _beat(tape, at, bar, mood.drums)
        if mood.melody and bar % 8 in (2, 3, 6):
            _tune(tape, at, chord, mood.key, state, mood.melody)


# --------------------------------------------------------------------------- #
# The record it's pressed on
# --------------------------------------------------------------------------- #

def _wobble(x: np.ndarray) -> np.ndarray:
    """A tape machine that needs a service: pitch drifts by about a fiftieth of a semitone."""
    n = np.arange(len(x), dtype=np.float64)
    t = n / RATE
    drift = 0.00052 * np.sin(2 * np.pi * 0.43 * t) + 0.00028 * np.sin(2 * np.pi * 0.71 * t + 1) + 0.000018 * np.sin(2 * np.pi * 5.6 * t)
    where = n + drift * RATE
    return np.stack([np.interp(where, n, x[:, c]) for c in range(2)], axis=1).astype(np.float32)


def _dust(n: int) -> np.ndarray:
    """Surface noise and the odd crackle."""
    hiss = _pass(_rng.normal(0, 1, n), "bandpass", [600, 5200]) * 0.0016
    pops = np.zeros(n)
    at = _rng.integers(0, n, int(n / RATE * 7))
    pops[at] = _rng.exponential(0.035, len(at)) * _rng.choice([-1, 1], len(at))
    crackle = _pass(pops, "bandpass", [900, 5500])
    both = (hiss + crackle).astype(np.float32)
    return np.stack([both, np.roll(both, 23)], axis=1)


def _room(x: np.ndarray, wet: float) -> np.ndarray:
    t = _t(1.3)
    tail = np.stack([_pass(_rng.normal(0, 1, len(t)), "lowpass", 2600) for _ in range(2)], axis=1) * np.exp(-t / 0.28)[:, None]
    tail /= np.sqrt((tail ** 2).sum(axis=0))
    return x + wet * oaconvolve(x, tail.astype(np.float32), axes=0)[:len(x)]


def _windows(n: int, spans, fade: float = 0.35) -> np.ndarray:
    """1 inside the given (start, end) spans, 0 outside, with soft edges."""
    t, out = np.arange(n) / RATE, np.zeros(n)
    for a, b in spans:
        i, j = max(0, int((a - fade) * RATE)), min(n, int((b + fade) * RATE))
        out[i:j] = np.maximum(out[i:j], np.clip(np.minimum((t[i:j] - a + fade) / fade, (b + fade * 0.3 - t[i:j]) / (fade * 0.3)), 0, 1))
    return out


def score(chapters: list[tuple[str, float]], total: float, thinking: list[tuple[float, float]], beat_from: float) -> np.ndarray:
    """chapters: (name, start). thinking: (start, end) of every pause for thought. Returns stereo audio."""
    tape = Tape(total)
    ends = [s for _, s in chapters[1:]] + [total]
    for (name, start), end in zip(chapters, ends):
        _play(tape, start, end, MOODS[name], beat_from)

    n = int(total * RATE) + 1
    band, drums = _room(tape.band[:n], 0.32), _room(tape.drums[:n], 0.10)
    # While the viewer thinks, the drums leave and the band sounds like it's next door.
    away = _windows(n, thinking)[:, None].astype(np.float32)
    next_door = sosfiltfilt(butter(2, 700, "lowpass", fs=RATE, output="sos"), band, axis=0).astype(np.float32)
    mixed = band * (1 - away) + 1.15 * next_door * away + drums * (1 - away)
    mixed = np.tanh(1.25 * mixed) / 1.25
    mixed = _wobble(_pass(mixed.T, "lowpass", 6800).T)
    return mixed + _dust(n)
