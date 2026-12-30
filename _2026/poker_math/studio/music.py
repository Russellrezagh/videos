"""The score: an original spy-lounge theme, written and synthesised here.

It borrows a mood (casino, tuxedo, trouble) and stock genre colours: tremolo guitar, a bass
line that slides down in half steps, muted brass, vibraphone, brushed drums. The tune itself
is new and quotes no existing song.

Every chapter restarts the band. A one-bar riff lands with the chapter title, then the groove
settles under the narration.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

RATE = 48_000
BEAT = 60 / 96
BAR = 4 * BEAT  # 2.5 s: exactly as long as a chapter title stays on screen
TITLE_LANDS = 0.75  # seconds into a chapter

# --------------------------------------------------------------------------- #
# The composition. Pitches are MIDI numbers in E minor.
# --------------------------------------------------------------------------- #
# (bass, chord): the bass falls E, D#, D, C# under a chord that hardly moves
VERSE = ((40, (55, 59, 64, 66)), (39, (55, 59, 63, 66)), (38, (55, 59, 62, 66)), (37, (55, 58, 61, 64)),
         (36, (55, 59, 64, 67)), (45, (54, 57, 60, 64)), (42, (54, 57, 60, 64)), (47, (54, 57, 63, 67)))
BRIDGE = ((45, (55, 59, 60, 64)), (43, (55, 59, 60, 64)), (42, (54, 57, 60, 64)), (47, (54, 57, 63, 66)),
          (40, (55, 59, 62, 66)), (36, (55, 59, 62, 64)), (45, (54, 57, 60, 64)), (47, (54, 57, 63, 67)))

# (beat, pitch, beats held)
RIFF = ((0, 40, 0.7), (0.75, 40, 0.25), (1, 43, 0.5), (1.5, 46, 0.5), (2, 47, 1.0), (3, 50, 0.45), (3.5, 45, 0.5))
MELODY = {  # bar of the phrase -> low guitar line
    0: ((1.5, 59, 0.5), (2, 62, 1.8)), 1: ((0.5, 63, 1.0), (1.5, 59, 0.5), (2, 54, 2.0)),
    2: ((1.5, 57, 0.5), (2, 59, 1.8)), 3: ((0.5, 58, 1.0), (1.5, 55, 2.4)),
    4: ((1.0, 52, 0.5), (1.5, 55, 0.5), (2, 59, 1.8)), 5: ((0.5, 60, 1.0), (1.5, 57, 2.2)),
    6: ((1.0, 54, 0.5), (1.5, 57, 0.5), (2, 60, 1.5)), 7: ((0, 59, 1.4), (1.5, 57, 0.5), (2, 59, 2.0)),
}


def _middle(root: int, chord: tuple[int, ...]) -> int:
    """The chord note nearest a fifth above the bass, so the sliding bass never clashes."""
    above = {root + (note - root) % 12 for note in chord}
    return min(above - {root}, key=lambda note: abs(note - root - 7))


@dataclass(frozen=True)
class Mood:
    drums: int = 1       # 0 none, 1 brushes, 2 full kit
    key: int = 0         # semitones from E minor
    strings: bool = False
    ticking: bool = False


MOODS = {
    "ColdOpen": Mood(drums=0, strings=True),
    "Luck": Mood(drums=1),
    "Rules": Mood(drums=1, key=3),
    "Outs": Mood(drums=2),
    "Price": Mood(drums=2, key=-2),
    "Bluffing": Mood(drums=2, key=1),
    "GameTheory": Mood(drums=1, key=1, strings=True),
    "Ranges": Mood(drums=1, key=-2),
    "Habits": Mood(drums=2, key=3),
    "FiveSeconds": Mood(drums=1, ticking=True),
    "LongRun": Mood(drums=0, strings=True),
}

# --------------------------------------------------------------------------- #
# The instruments
# --------------------------------------------------------------------------- #
_rng = np.random.default_rng(7)
_hz = lambda midi: 440 * 2 ** ((midi - 69) / 12)


def _t(seconds: float) -> np.ndarray:
    return np.arange(int(seconds * RATE)) / RATE


def _filter(x: np.ndarray, kind: str, hz, order: int = 2) -> np.ndarray:
    return sosfilt(butter(order, hz, kind, fs=RATE, output="sos"), x, axis=0)


def _release(t: np.ndarray, held: float, tail: float) -> np.ndarray:
    return np.exp(-np.maximum(0, t - held) / tail)


@lru_cache(None)
def guitar(midi: int, held: float, drive: float = 1.2) -> np.ndarray:
    """A plucked string near the bridge, through tremolo and a warm amplifier."""
    t, f, out = _t(held + 0.9), _hz(midi), 0
    for k in range(1, 26):
        fk = f * k * (1 + 0.00006 * k * k)
        if fk > 7000:
            break
        pluck = np.sin(np.pi * k * 0.13) / k**0.85
        out = out + pluck * np.exp(-t * (0.9 + 0.045 * k * k * (f / 110) ** 0.5)) * np.sin(2 * np.pi * fk * t + 0.3 * k)
    out = np.tanh(drive * out / np.abs(out).max()) / np.tanh(drive)
    tremolo = 1 - 0.32 * (0.5 + 0.5 * np.sin(2 * np.pi * 5.2 * t)) * np.clip(t / 0.15, 0, 1)
    return out * tremolo * np.minimum(1, t / 0.002) * _release(t, held, 0.12)


@lru_cache(None)
def bass(midi: int, held: float) -> np.ndarray:
    t, f = _t(held + 0.25), _hz(midi)
    body = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * d) for k, a, d in ((1, 1, 1.3), (2, 0.55, 2.4), (3, 0.28, 4), (4, 0.12, 7)))
    thump = 0.25 * np.sin(2 * np.pi * 2.02 * f * t) * np.exp(-t / 0.018)
    return (body + thump) * np.minimum(1, t / 0.006) * _release(t, held, 0.06) * 0.6


@lru_cache(None)
def vibes(midi: int, held: float) -> np.ndarray:
    t, f = _t(held + 1.6), _hz(midi)
    bar = np.sin(2 * np.pi * f * t) * np.exp(-t / 1.3) + 0.22 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / 0.25)
    return bar * (1 - 0.25 * (0.5 + 0.5 * np.sin(2 * np.pi * 4.6 * t))) * np.minimum(1, t / 0.003) * 0.6


def _saws(midi: int, seconds: float, detune: tuple[float, ...]) -> np.ndarray:
    t, f = _t(seconds), _hz(midi)
    out = np.zeros_like(t)
    for d in detune:
        phase = _rng.uniform()
        for k in range(1, int(5000 / f) + 1):
            out += np.sin(2 * np.pi * k * (f * (1 + d) * t + phase)) / k
    return out / len(detune)


@lru_cache(None)
def strings(midi: int, held: float) -> np.ndarray:
    raw = _saws(midi, held + 0.8, (-0.0035, -0.001, 0.0015, 0.004))
    t = _t(held + 0.8)[:len(raw)]
    return _filter(raw, "lowpass", 1500) * np.clip(t / 0.7, 0, 1) ** 1.5 * _release(t, held, 0.3) * 0.5


@lru_cache(None)
def brass(midi: int, held: float) -> np.ndarray:
    """Dark on the attack, brighter as the note blooms, then gone."""
    raw = _saws(midi, held + 0.4, (-0.002, 0.002))
    t = _t(held + 0.4)[:len(raw)]
    bloom = np.clip(t / 0.07, 0, 1) * np.exp(-t / 0.35)
    tone = _filter(raw, "lowpass", 650) + bloom * _filter(raw, "bandpass", [650, 2400])
    return np.tanh(1.2 * tone) * np.clip(t / 0.03, 0, 1) * _release(t, held, 0.09) * 0.6


@lru_cache(None)
def drum(name: str) -> np.ndarray:
    noise = lambda s: _rng.normal(0, 1, int(s * RATE))
    if name == "kick":
        t = _t(0.35)
        return np.sin(2 * np.pi * (48 * t + 3.2 * (1 - np.exp(-t / 0.03)))) * np.exp(-t / 0.12)
    if name == "snare":
        t = _t(0.3)
        return 0.45 * _filter(noise(0.3), "bandpass", [900, 5200]) * np.exp(-t / 0.075) + 0.35 * np.sin(2 * np.pi * 186 * t) * np.exp(-t / 0.05)
    if name == "brush":
        t = _t(0.28)
        return 0.4 * _filter(noise(0.28), "bandpass", [1400, 5000]) * np.clip(t / 0.03, 0, 1) * np.exp(-t / 0.08)
    if name == "rim":
        t = _t(0.08)
        return 0.5 * (np.sin(2 * np.pi * 820 * t) + 0.5 * np.sin(2 * np.pi * 1730 * t)) * np.exp(-t / 0.012)
    if name == "crash":
        t = _t(2.4)
        return 0.35 * _filter(noise(2.4), "highpass", 3200) * np.exp(-t / 0.7) * np.clip(t / 0.004, 0, 1)
    t = _t(0.09)  # hat
    return 0.3 * _filter(noise(0.09), "highpass", 6500) * np.exp(-t / 0.022)


# --------------------------------------------------------------------------- #
# The band
# --------------------------------------------------------------------------- #

class Band:
    def __init__(self, seconds: float):
        self.dry = np.zeros((int(seconds * RATE) + 1, 2), dtype=np.float32)
        self.wet = np.zeros_like(self.dry)  # what gets sent to the room
        self.rng = np.random.default_rng(21)

    def play(self, sound: np.ndarray, at: float, gain: float, pan: float = 0.0, room: float = 0.25, loose: float = 0.006):
        i = int(max(0, at + self.rng.uniform(-loose, loose)) * RATE)
        sound = sound[:max(0, len(self.dry) - i)] * gain * self.rng.uniform(0.9, 1.0)
        sides = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)], dtype=np.float32)
        end = min(480, len(sound))
        sound[len(sound) - end:] *= np.linspace(1, 0, end)  # no click when a note is cut off
        stereo = sound[:, None].astype(np.float32) * sides
        self.dry[i:i + len(sound)] += stereo
        self.wet[i:i + len(sound)] += stereo * room

    def riff(self, at: float, key: int, big: bool = False) -> None:
        """The one-bar signature: guitar and bass together, then a brass answer."""
        for beat, pitch, held in RIFF:
            self.play(guitar(pitch + key, held * BEAT, 2.2), at + beat * BEAT, 0.24, -0.2, 0.35, 0.003)
            self.play(guitar(pitch + 12 + key, held * BEAT, 1.6), at + beat * BEAT, 0.11, 0.25, 0.35, 0.003)
            self.play(bass(pitch - 12 + key if pitch > 45 else pitch + key, held * BEAT), at + beat * BEAT, 0.27, 0, 0.05, 0.003)
        for k, pitch in enumerate((52, 59, 62, 66)):
            for beat, held in ((0, 0.45), (2, 1.5 if big else 0.9)):
                self.play(brass(pitch + key, held * BEAT), at + beat * BEAT, 0.085, -0.4 + 0.27 * k, 0.4, 0.004)
        self.play(drum("crash"), at, 0.12 if big else 0.07, 0.2, 0.3)
        for beat in (0, 1.5, 2):
            self.play(drum("kick"), at + beat * BEAT, 0.38, 0, 0.05, 0.002)
        for beat in (1, 3, 3.5):
            self.play(drum("snare"), at + beat * BEAT, 0.20, 0.05, 0.25, 0.002)

    def groove(self, at: float, drums: int, ticking: bool, fill: bool) -> None:
        swing = 0.08 * BEAT
        for eighth in range(8):
            self.play(drum("hat"), at + eighth * BEAT / 2 + (swing if eighth % 2 else 0), (0.20 if eighth % 2 else 0.12) * (0.7 if drums < 2 else 1), 0.35, 0.1)
        if ticking:
            for s in range(4):
                self.play(drum("rim"), at + s * BEAT, 0.16, -0.4, 0.5, 0.001)
        if drums == 1:
            for beat in (1, 3):
                self.play(drum("brush"), at + beat * BEAT, 0.34, 0.05, 0.3)
            self.play(drum("kick"), at, 0.26, 0, 0.05)
        elif drums == 2:
            for beat in (0, 1.5, 2.5):
                self.play(drum("kick"), at + beat * BEAT, 0.40 if beat == 0 else 0.28, 0, 0.05)
            for beat in (1, 3) + ((3.5, 3.75) if fill else ()):
                self.play(drum("snare" if beat != 3.75 else "brush"), at + beat * BEAT, 0.22, 0.05, 0.3)

    def bar(self, at: float, bar: int, phrase: int, mood: Mood) -> None:
        root, chord = (BRIDGE if phrase % 4 == 3 else VERSE)[bar]
        key = mood.key
        fifth = _middle(root, chord)
        for beat, pitch, held in ((0, root, 1.3), (1.5, root, 0.5), (2, fifth, 0.9), (3, root + 12, 0.45), (3.5, fifth, 0.45)):
            if mood.drums or beat in (0, 2):
                self.play(bass(pitch + key, held * BEAT), at + beat * BEAT, 0.32 if beat == 0 else 0.24, 0, 0.05)
        # tremolo guitar: a rising, unhurried arpeggio
        for step, note in enumerate((0, 1, 2, 3, 2, 1)):
            if phrase % 4 != 2 or step < 3:
                self.play(guitar(chord[note] + key, 1.6 * BEAT), at + (0.5 * step + (0.5 if step > 3 else 0)) * BEAT, 0.13, -0.35, 0.5)
        if phrase % 4 in (1, 2) or (phrase % 4 == 0 and phrase > 0 and bar >= 4):
            for beat, pitch, held in MELODY[bar]:
                self.play(guitar(pitch + key, held * BEAT, 1.8), at + beat * BEAT, 0.22, 0.2, 0.55)
        elif bar % 2:
            for k, note in enumerate((3, 1)):
                self.play(vibes(chord[note] + 12 + key, BEAT), at + (2 + 0.75 * k) * BEAT, 0.13, 0.45, 0.6)
        if mood.strings or phrase % 4 == 3:
            for k, pitch in enumerate(chord[1:]):
                self.play(strings(pitch + key, BAR), at, 0.055, -0.5 + 0.5 * k, 0.6)
        if bar == 7 and mood.drums:
            for k, pitch in enumerate(chord[:3]):
                self.play(brass(pitch + key, 0.35 * BEAT), at + 3.5 * BEAT, 0.08, -0.3 + 0.3 * k, 0.5)

    def section(self, start: float, end: float, mood: Mood) -> None:
        """Play whole bars and let the last one ring into whatever comes next."""
        bars = int((end - start) / BAR + 0.35)
        for n in range(bars):
            at = start + n * BAR
            self.bar(at, n % 8, n // 8, mood)
            if mood.drums and n < bars - 1:
                self.groove(at, mood.drums, mood.ticking, n % 8 == 7)

    def record(self) -> np.ndarray:
        room = _rng.normal(0, 1, (int(1.9 * RATE), 2)) * np.exp(-_t(1.9) / 0.42)[:, None]
        room = _filter(room, "bandpass", [220, 4200])
        room /= np.sqrt((room**2).sum(axis=0))
        wet = np.stack([fftconvolve(self.wet[:, c], room[:, c])[:len(self.wet)] for c in range(2)], axis=1)
        out = _filter(_filter(self.dry + wet, "highpass", 35), "lowpass", 9000)
        return np.tanh(out * 1.1)


def score(chapters: list[tuple[str, float]], total: float, title: float, climb: float, finale: float) -> np.ndarray:
    """The whole film's music. `chapters` are (name, start); the other times are story beats:
    the film's title, the moment the long-run line climbs, and the closing page."""
    band = Band(total)
    ends = [start for _, start in chapters[1:]] + [total]
    for (name, start), end in zip(chapters, ends):
        mood = MOODS[name]
        if name == "ColdOpen":
            band.section(start + 0.4, title, mood)
            band.riff(title, mood.key, big=True)
        elif name == "LongRun":
            full = Mood(drums=2, strings=True)
            band.section(start + 0.4, climb, mood)
            band.section(climb, finale, full)
            band.riff(finale, 0, big=True)
            band.section(finale + BAR, total - 1.5, full)
        else:
            band.riff(start + TITLE_LANDS, mood.key)
            band.section(start + TITLE_LANDS + BAR, end, mood)
    return band.record()
