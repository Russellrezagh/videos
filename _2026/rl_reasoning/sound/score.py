"""
The score: original, synthesised, quiet.  D minor leaning on D major, one five-note theme.

    THEME  A D E F E    "something is tried"      asked in history, night, reflect; it never settles
           A D E F# D   "it is stamped in"        the same try, answered; only in reveal and end

render([(start, end, mood), ...], total_seconds) -> stereo float32 bed at 48 kHz
Moods: wonder history build tension night reveal reflect clock lift gather end silence.
    lift      a few seconds of light that ends on the cue: it plays A D E F#, and the chime on the cue is the missing D
    gather    one pedal note that gains a voice every bar, for a shot that collects everything
The film is half an hour long, so every mood has several chord cycles, hands and versions of the theme, and the n-th time
it comes back it takes the n-th one.
A section stretches its bars a little so that its last bar ends exactly where the section does.

The reel has no music at all, only silence and sound design. So this bed is sparse, sits ~18 dB under the voice, and
stops dead before a big idea lands.

    python sound/score.py [seconds per mood]     renders one of each mood to sound/build/score_demo.wav
"""
from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from dsp import SR, add, bp, db, fade, hp, hz, limit, lp, n, pan, reverb, rms_db, shelf, tt  # noqa: E402

#        bass  pad voicing             notes the hand may play
CHORDS = {
    "Dm9": (38, (50, 57, 60, 64), (62, 65, 69, 72, 76)),
    "Bb7": (34, (53, 58, 62, 69), (58, 65, 69, 74, 77)),
    "F9":  (41, (53, 57, 60, 67), (60, 65, 67, 69, 72)),
    "C69": (36, (52, 55, 62, 69), (60, 64, 67, 69, 74)),
    "Gm9": (31, (50, 58, 65, 69), (58, 62, 65, 67, 74)),
    "Asus": (33, (52, 57, 62, 64), (57, 62, 64, 69, 74)),
    "D9":  (38, (50, 57, 64, 66), (62, 66, 69, 74, 76)),
    "G/D": (38, (50, 55, 59, 69), (62, 67, 71, 74, 78)),
    "Dark": (38, (50, 57, 58), (62, 63, 69)),
}
ASK = ((0.0, 69), (1.0, 74), (1.5, 76), (2.0, 77), (3.5, 76))            # (beat, note)
ANSWER = ((0.0, 69), (1.0, 74), (1.5, 76), (2.0, 78), (4.0, 74))

ASKS = (ASK, ((0.0, 69), (1.0, 74), (1.5, 76), (2.0, 77), (3.5, 72)), ((0.0, 81), (1.0, 77), (1.5, 76), (2.0, 74), (3.5, 76)),
        ((0.0, 69), (1.5, 74), (3.0, 76)))                               # the question: as it is, falling, upside down, unfinished

#          bar s  chord cycles, one per return               bed level dBFS
MOODS = {
    "wonder":  (4.6, ("Dm9 Bb7 F9 C69", "F9 C69 Gm9 Bb7", "Bb7 Dm9 C69 Gm9", "Gm9 F9 Bb7 Asus"), -31),
    "history": (3.9, ("Dm9 Gm9 Bb7 Asus", "F9 C69 Dm9 Gm9", "Gm9 Dm9 Asus Bb7"), -30),
    "build":   (3.5, ("Bb7 C69 Dm9 F9", "Gm9 Bb7 C69 Dm9", "F9 Gm9 Dm9 C69", "Dm9 C69 Bb7 Gm9", "Bb7 F9 C69 Gm9"), -29),
    "tension": (4.4, ("Dark",), -31),
    "night":   (5.0, ("Dm9 Bb7 F9 C69", "Bb7 F9 Dm9 Gm9", "Gm9 Bb7 Dm9 C69"), -26),
    "reveal":  (4.6, ("D9 G/D Bb7 C69",), -26),
    "reflect": (5.0, ("Bb7 F9 Gm9 Asus", "Gm9 Dm9 Bb7 F9", "F9 Asus Bb7 C69"), -32),
    "clock":   (3.8, ("Dm9 Dm9 Bb7 Bb7", "Gm9 Gm9 Dm9 C69", "F9 Dm9 Gm9 Bb7", "Bb7 Dm9 C69 C69"), -33),
    "lift":    (99., ("D9",), -25),
    "gather":  (4.5, ("D9 D9 G/D G/D Bb7 Bb7 C69 Asus",), -28),
    "end":     (5.4, ("G/D D9",), -26),
}
# which note of the hand each pluck of a bar takes, one pattern per return; the third goes in threes
PLUCKS = ((0, 2, 1, 3, 2, 4, 1, 3), (0, 1, 2, 4, 3, 2, 1, 2), (0, 2, 4, 1, 3, 2), (4, 2, 3, 1, 2, 0, 1, 3), (0, 3, 1, 4, 2, 3, 1, 4))
TICKING = ((0, 3, 6), (0, 2, 3, 6), (0, 3, 5), (0, 1, 4, 6))               # eighths that sound in a bar of clock


# -------------------------------------------------------------------------------------- instruments


@lru_cache(maxsize=256)
def felt(note: int, soft: int = 2):
    """Felt piano: inharmonic partials, two slightly mistuned strings, hammer cloth. soft 0 (clear) .. 3 (muffled)."""
    rng = np.random.default_rng(note * 10 + soft)
    f0, dur = hz(note), 7.5
    t = tt(dur)
    y = np.zeros(len(t))
    cut = (2400, 1700, 1150, 800)[soft]
    t0 = 8.5 * (220 / f0) ** 0.55
    for k in range(1, 16):
        f = k * f0 * np.sqrt(1 + 0.00035 * k * k)
        if f > 9000:
            break
        a = abs(np.sin(np.pi * k / 7.3)) / k ** 0.9 * np.exp(-f / cut)
        d = t0 / (1 + (f / 1500) ** 1.1)
        env = 0.72 * 10 ** (-3 * t / (d * 0.35)) + 0.28 * 10 ** (-3 * t / d)
        for det in (-0.35, 0.4):
            y += 0.5 * a * env * np.sin(2 * np.pi * f * 2 ** (det / 1200) * t + rng.uniform(0, 0.4))
    y /= np.abs(y).max()
    y *= 1 - np.exp(-t / (0.006 + 0.003 * soft))
    cloth = bp(rng.standard_normal(len(t)), 90, 700) * np.exp(-t / 0.02)
    y = y + 0.07 * cloth / np.abs(cloth).max()
    return fade(pan(y, np.clip((note - 66) / 40, -0.5, 0.5)), 0.001, 1.5)


@lru_cache(maxsize=256)
def muted(note: int):
    """Muted pluck, half marimba, half nylon: the clockwork of things being tried."""
    rng = np.random.default_rng(note)
    f, t = hz(note), tt(0.7)
    y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / d) for r, a, d in ((1, 1, .13), (2, .35, .07), (3.96, .16, .03)))
    y = y + 0.1 * bp(rng.standard_normal(len(t)), 500, 2500) * np.exp(-t / 0.004)
    return fade(pan(y, 0), 0.002, 0.2)


@lru_cache(maxsize=128)
def cloud(note: int, bright: float = 1.0, wide: float = 38.0):
    """One pad note as a seamless 21.8 s loop (PADsynth: each harmonic is a bell of noise, phases random)."""
    N = 2 ** 20
    rng = np.random.default_rng(note)
    f = np.fft.rfftfreq(N, 1 / SR)
    amp, f0 = np.zeros(len(f)), hz(note)
    for k in range(1, 24):
        fk = k * f0
        if fk > 7000:
            break
        bw = (2 ** (wide / 1200) - 1) * f0 * k ** 0.8
        lo, hi = np.searchsorted(f, [fk - 4 * bw, fk + 4 * bw])
        a = k ** -1.35 * np.exp(-fk / (900 * bright)) * (1.0 if k % 2 else 0.7)
        amp[lo:hi] += a / np.sqrt(bw) * np.exp(-0.5 * ((f[lo:hi] - fk) / bw) ** 2)
    out = np.stack([np.fft.irfft(amp * np.exp(2j * np.pi * rng.random(len(f))), N) for _ in range(2)], 1)
    return (out / out.std()).astype(np.float32)


def held(note, dur, attack, release, rng, bright=1.0, wide=38.0):
    loop = cloud(note, bright, wide)
    L = n(dur + release)
    i = (int(rng.integers(len(loop))) + np.arange(L)) % len(loop)
    t = np.arange(L) / SR
    env = np.minimum(t / attack, 1.0)
    env = np.sin(env * np.pi / 2) ** 2 * np.where(t > dur, np.cos(np.clip((t - dur) / release, 0, 1) * np.pi / 2) ** 2, 1)
    return loop[i] * env[:, None].astype(np.float32)


def thump(dur=0.5, f=46):
    t = tt(dur)
    y = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.9 * np.exp(-t / 0.02))) / SR) * np.exp(-t / 0.13)
    return fade(pan(y, 0), 0.004, 0.1)


# ------------------------------------------------------------------------------------------- moods


class Bed:
    """One section on its own two buses: dry, and what goes to the hall."""

    def __init__(self, dur, seed):
        self.dur, self.rng = dur, np.random.default_rng(seed)
        self.dry = np.zeros((n(dur + 9), 2), np.float32)
        self.hall = np.zeros_like(self.dry)

    def play(self, x, t, gain=1.0, send=0.5):
        add(self.dry, x, t, gain)
        add(self.hall, x, t, gain * send)

    def piano(self, note, t, vel=0.6, soft=2, send=0.55):
        if t < self.dur - 0.15:
            t = max(0, t + self.rng.normal(0, 0.012))                     # a hand, not a grid
            self.play(felt(int(note), soft), t, vel * self.rng.uniform(0.86, 1.08), send)

    def pad(self, notes, t, dur, gain=0.05, attack=2.2, release=2.8, bright=1.0, wide=38.0):
        for m in notes:
            self.play(held(m, dur, attack, release, self.rng, bright, wide), t, gain * (60 / m) ** 0.8, 0.8)

    def theme(self, shape, t, beat, vel=0.7, soft=1, shift=0, octave=False):
        for b, m in shape:
            self.piano(m + shift, t + b * beat, vel * (1.08 if b == 0 else 1), soft, 0.7)
            if octave:
                self.piano(m + shift - 12, t + b * beat + 0.012, vel * 0.6, 2, 0.7)


def compose(mood, dur, seed, last, turn=1):
    """turn = how many times this mood has come round, which picks its chords, its hand and its version of the theme."""
    nominal, cycles, level = MOODS[mood]
    nth = lambda options: options[(turn - 1) % len(options)]
    cycle = nth(cycles).split()
    bars = max(1, round(dur / nominal))
    bar, s = dur / bars, Bed(dur, seed)
    beat, rng = bar / 4, s.rng
    home = len(cycle) - 1 - (bars - 1) if mood == "end" else 0               # the film's last bar must be the home chord
    chord = lambda i: CHORDS[cycle[(i + home) % len(cycle)]]
    release = 5.0 if mood == "end" else 1.6 if last else 2.8

    for i in range(bars):
        t = i * bar
        bass, pad, hand = chord(i)
        hold = bar * (1.02 if i < bars - 1 else 0.96)
        u = i / max(bars - 1, 1)

        if mood == "wonder":
            s.pad(pad, t, hold, 0.040, 2.4, release, 1.1)
            for b in sorted(rng.choice([0, 1, 1.5, 2.5, 3], 2 + i % 2, replace=False)):
                if turn % 3 == 0:                                               # far-off plucks
                    s.play(muted(int(rng.choice(hand)) + 12), t + b * beat, rng.uniform(0.16, 0.26), 1.3)
                else:                                                           # high drops, or pairs in the middle of the piano
                    m = int(rng.choice(len(hand)))
                    s.piano(hand[m] + (12 if turn % 3 == 1 else 0), t + b * beat, rng.uniform(0.28, 0.46), 1, 0.9)
                    if turn % 3 == 2:
                        s.piano(hand[(m + 2) % len(hand)], t + (b + 0.25) * beat, 0.26, 2, 0.9)
        elif mood == "history":
            s.pad(pad[:3], t, hold, 0.022, 2.0, release, 0.7)
            s.piano(bass + 12, t, 0.50, 3)
            tune = i % 4 == (0, 2, 1)[(turn - 1) % 3] and bars > 1
            for j, b in enumerate((0.5, 1, 1.5, 2, 3) if not tune else (0.5, 2.5)):
                s.piano(hand[(j + i) % 5] - (12 if j == 0 else 0), t + b * beat, 0.30 + 0.05 * (j % 2), 2)
            if tune:
                s.theme(nth(ASKS), t, beat, 0.55, 1)
        elif mood == "build":
            s.pad(pad, t, hold, 0.020 + 0.016 * u, 1.6, release, 0.6 + 0.9 * u)
            s.piano(bass + 12, t, 0.42 + 0.2 * u, 2)
            s.play(thump(), t, 0.30 + 0.25 * u, 0.1)
            steps = nth(PLUCKS)
            for j, k in enumerate(steps):
                s.play(muted(hand[k] + 12 * (turn % 4 == 0)), t + j * bar / len(steps) + rng.normal(0, 0.006),
                       (0.13 + 0.14 * u) * (1.25 if j % (len(steps) // 2) == 0 else rng.uniform(0.7, 1)), 0.45)
            if i % 4 == 2:
                a, b = nth(((76, 77), (74, 72), (69, 74), (77, 76)))
                s.piano(a, t + 2 * beat, 0.42, 1), s.piano(b, t + 3 * beat, 0.42, 1)
        elif mood == "tension":
            k = nth((0, 5, -4))
            s.pad((38 + k, 45 + k), t, hold, 0.034, 2.5, release, 0.5, 20)
            if i % 2 == turn % 2:
                s.pad((63 + k, 69 + k), t + beat, hold - beat, 0.011, 2.6, release, 1.3, 55)  # E flat against the D
            s.play(thump(), t, 0.50, 0.15), s.play(thump(), t + nth((0.34, 2 * beat)), 0.26, 0.15)   # a heart
            if i % 2 != turn % 2:
                s.piano(rng.choice((62, 63, 58)) + k, t + 2.5 * beat, 0.36, 2, 0.9)
        elif mood == "night":
            s.pad((*pad, bass + 12), t, hold, 0.060, 1.5, release, 1.5, 48)
            s.pad((bass,), t, hold, 0.045, 1.2, release, 0.5, 14)
            if i % 2 == 0:
                s.theme(ASKS[(turn - 1 + i // 2) % len(ASKS)], t + 0.02, beat, 0.62, 1, octave=turn % 2 == 1)
            else:
                s.piano(rng.choice(hand) + 12, t + 1.5 * beat, 0.30, 1, 1.0)
        elif mood == "reveal":
            s.pad((*pad, bass + 12), t, hold, 0.055, 1.3, release, 1.7, 44)
            s.piano(bass + 12, t, 0.5, 2)
            if i % 4 == 0:
                s.theme(ANSWER, t, beat, 0.66, 0, octave=True)
            else:
                for j, b in enumerate((0, 1, 2, 3)):
                    s.piano(hand[(j * 2 + i) % 5] + 12 * (j == 3), t + b * beat, 0.34, 1)
        elif mood == "reflect":
            s.pad(pad[:2], t, hold, 0.012, 2.6, release, 0.7)
            for j, m in enumerate((bass + 12, pad[1], hand[1 + i % 3])):
                s.piano(m, t + 0.05 * j, 0.42 - 0.05 * j, 2)
            if i % 4 == 0:
                s.theme(ASK[:3], t + beat, beat, 0.40, 1)
            else:
                s.piano(hand[-1 - i % 2], t + 2.5 * beat, 0.32, 1, 0.8)
        elif mood == "clock":
            if i % 2 == 0:
                s.pad((pad[0],), t, 2 * hold, 0.016, 2.5, release, 0.6)
                s.piano(bass + 12, t, 0.34, 3)
            for j, e in enumerate(nth(TICKING)):
                s.play(muted(hand[(j * 2 + turn + (i % 4 == 3)) % 5]), t + e * beat / 2 + rng.normal(0, 0.006), 0.24 * rng.uniform(0.75, 1.05), 0.55)
        elif mood == "lift":
            b = min(0.75, dur * 0.23)
            s.pad((*pad, bass + 12), 0, dur, 0.055, 0.7 * dur, release, 1.6, 44)
            s.theme(((0, 69), (1, 74), (1.5, 76), (2, 78)), dur - 4 * b, b, 0.60, 0, octave=True)
        elif mood == "gather":
            s.pad((bass, 50), t, hold, 0.034, 1.8, release, 0.6, 20)
            s.pad((57, 62, 64, 69, 74, 76)[:1 + i], t, hold, 0.030, 2.2, release, 0.8 + 0.9 * u)
            if i % 2:
                s.piano(bass + 12, t, 0.34, 2)
        elif mood == "end":
            s.pad((*pad, bass + 12), t, hold, 0.052, 1.8, release, 1.4, 44)
            s.piano(bass, t, 0.45, 3)
            if i == bars - 1:
                s.theme(ANSWER, t, beat, 0.66, 0, octave=True)
            elif i % 2 == 0:
                s.theme(ASK[:3], t + beat, beat, 0.5, 1)

    wet = reverb(s.hall, 4.2 if mood in ("night", "reveal", "end", "wonder", "lift", "gather") else 2.6, 3200, 0.42)
    x = tape(s.dry + wet, rng)
    body = x[:n(dur)]
    x *= db(level - rms_db(body))
    x = limit(x, db(level + 11), 0.006, 0.35)                               # no hammer ever pokes through the voice
    if not last or mood == "end":
        return fade(x, 0.02, 2.0)
    return fade(x[:n(dur + 1.4)], 0.02, 1.4)                                 # silence follows: let go sooner


def tape(x, rng, wow=0.0011, hiss_db=-63):
    """Slow pitch drift, softened top, and a little hiss that rises and leaves with the music."""
    t = np.arange(len(x)) / SR
    drift = wow * (np.sin(2 * np.pi * 0.43 * t + rng.uniform(0, 6)) + 0.35 * np.sin(2 * np.pi * 1.1 * t + rng.uniform(0, 6)))
    pos = np.arange(len(x)) + drift * SR * 0.35
    y = np.stack([np.interp(pos, np.arange(len(x)), x[:, c]) for c in range(2)], 1)
    y = shelf(hp(y, 32), 6000, -3)
    hiss = lp(hp(rng.standard_normal(y.shape), 400), 6500)
    follow = lp(np.abs(y).mean(1), 0.6, 1)[:, None]
    return (y + hiss / hiss.std() * db(hiss_db + 30) * np.minimum(follow, 0.03)).astype(np.float32)


# ------------------------------------------------------------------------------------------- render


def _one(job):
    """One section, cached on disk by everything that shapes it, so moving a section costs nothing."""
    mood, dur, last, turn, path = job
    if not path.exists():
        x = compose(mood, dur, seed=int(path.stem[:6], 16), last=last, turn=turn)
        np.save(path.with_suffix(".tmp.npy"), x)
        path.with_suffix(".tmp.npy").rename(path)
    return path


def render(sections, total, jobs=2) -> np.ndarray:
    """Each section enters on its own first bar; the one before it rings on underneath."""
    import hashlib
    from concurrent.futures import ProcessPoolExecutor
    cache = Path(__file__).parent / "build" / "score"
    cache.mkdir(parents=True, exist_ok=True)
    live = [s for s in sections if s[2] != "silence" and s[1] - s[0] > 0.8]
    me, seen, work = Path(__file__).read_bytes(), {}, []
    for i, (a, z, mood) in enumerate(live):
        last = (live[i + 1][0] if i + 1 < len(live) else 1e9) - z > 0.05
        turn = seen[mood] = seen.get(mood, 0) + 1                            # the same mood never plays the same notes twice
        k = hashlib.sha1(me + repr((mood, round(z - a, 1), last, turn)).encode()).hexdigest()[:14]
        work.append((mood, round(z - a, 1), last, turn, cache / f"{k}.npy"))
    todo = [w for w in work if not w[-1].exists()]
    if len(todo) > 1:
        with ProcessPoolExecutor(jobs) as pool:
            list(pool.map(_one, todo))
    out = np.zeros((n(total), 2), np.float32)
    for (a, _, _), w in zip(live, work):
        add(out, np.load(_one(w)), a)
    for old in cache.glob("*.npy"):
        if old not in {w[-1] for w in work}:
            old.unlink()
    return out


if __name__ == "__main__":
    import soundfile as sf
    d = float(sys.argv[1]) if len(sys.argv) > 1 else 18.0
    plan = [(i * d, (i + 1) * d, m) for i, m in enumerate(MOODS)]
    x = render(plan, len(plan) * d + 6)
    p = Path(__file__).parent / "build" / "score_demo.wav"
    p.parent.mkdir(exist_ok=True)
    sf.write(p, x, SR, subtype="PCM_24")
    for a, z, m in plan:
        print(f"{m:8s} {a:6.1f}-{z:6.1f}  rms {rms_db(x[n(a):n(z)]):6.1f}  peak {20 * np.log10(np.abs(x[n(a):n(z)]).max() + 1e-9):6.1f}")
