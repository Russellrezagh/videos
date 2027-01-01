"""
Sound effects, all synthesised.  render(name, **options) -> (stereo float32 at 48 kHz, anchor seconds)

The anchor is the instant inside the sound that must land on the cue: the peak of a whoosh, the strike of a hit, the
end of a riser.  Levels are set so that gain 0 dB sits right under a -16 dBFS-RMS narrator; the reel's own booms and
whooshes measure 6-8 dB below its voice.

    python sound/sfx.py            writes one wav per effect into sound/build/sfx/
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from dsp import SR, add, bp, db, fade, hp, hz, lp, n, pan, peak_eq, reverb, tt, with_tail  # noqa: E402


def _noise(seconds, rng):
    return rng.standard_normal(n(seconds)).astype(np.float32)


def _norm(x, peak_db):
    return (x * (db(peak_db) / (np.abs(x).max() + 1e-9))).astype(np.float32)


def _smooth(rng, seconds, rate, lo=0.0, hi=1.0):
    """Slow random curve: `rate` new values per second, cosine-ish interpolation."""
    m = max(3, int(seconds * rate) + 3)
    k = np.linspace(0, m - 1, n(seconds))
    v = rng.uniform(lo, hi, m)
    i = np.minimum(k.astype(int), m - 2)
    f = (1 - np.cos(np.pi * (k - i))) / 2
    return v[i] * (1 - f) + v[i + 1] * f


def _sweep_noise(seconds, centre, rng, width=1.6, block=1024):
    """Noise through a band whose centre moves; done as overlapping FFT frames so there are no zipper clicks."""
    N, hop = block * 2, block // 2
    L = n(seconds)
    x = rng.standard_normal(L + 2 * N)
    out, w = np.zeros(L + 2 * N), np.hanning(N)
    f = np.fft.rfftfreq(N, 1 / SR) + 1
    for i in range(0, L + N, hop):
        c = centre(min(max((i - N / 2) / L, 0), 1))
        g = np.exp(-0.5 * (np.log2(f / c) / (width / 2)) ** 2)
        out[i:i + N] += np.fft.irfft(np.fft.rfft(x[i:i + N] * w) * g) * w
    return out[N // 2 + hop:][:L]


def _mode(f, t60, seconds, phase=0.0):
    t = tt(seconds)
    return np.sin(2 * np.pi * f * t + phase) * 10 ** (-3 * t / t60)


# ------------------------------------------------------------------------------------------ camera


def whoosh(rng, dur=0.85, up=None, **_):
    """Whip-pan: air rushing past, left to right or right to left. Lands on its peak."""
    peak = 0.52
    side = rng.choice([-1, 1]) if up is None else (1 if up else -1)
    u = np.linspace(0, 1, n(dur))
    env = np.where(u < peak, (u / peak) ** 2.6, np.exp(-(u - peak) / 0.13))
    body = _sweep_noise(dur, lambda p: 320 + 2300 * np.exp(-((p - peak) / 0.22) ** 2), rng, 2.4)
    air = _sweep_noise(dur, lambda p: 2500 + 5200 * np.exp(-((p - peak) / 0.2) ** 2), rng, 1.6)
    x = body / body.std() + 0.34 * air / air.std()
    y = pan(x * env, side * np.clip((u - peak) * 1.7, -0.75, 0.75))
    y = with_tail(fade(y, 0.02, 0.08), 0.5)
    y = y + reverb(y, 0.9, 5000, 0.18)
    return _norm(fade(y, 0, 0.2), -10), dur * peak


def boom(rng, dur=3.6, f=38.0, **_):
    """The idea lands: a pitch that falls to the floor of hearing, felt-soft strike, long tail."""
    t = tt(dur)
    ph = 2 * np.pi * np.cumsum(f + (2.6 * f - f) * np.exp(-t / 0.075)) / SR
    sub = np.sin(ph) * (0.75 * np.exp(-t / 0.62) + 0.25 * np.exp(-t / 1.5)) * (1 - np.exp(-t / 0.004))
    knock = np.sin(2 * ph) * np.exp(-t / 0.16) * 0.28 + np.sin(3 * ph) * np.exp(-t / 0.07) * 0.12   # audible on a phone
    felt = lp(_noise(dur, rng), 900) * np.exp(-t / 0.028)
    air = bp(_noise(dur, rng), 250, 2600) * np.exp(-t / 0.55) * 0.05
    x = sub + knock + 0.55 * felt + air
    st = np.stack([x, x], 1).astype(np.float32)
    st += reverb(hp(knock + 0.8 * felt + air, 110).astype(np.float32), 3.2, 2400, 0.85)
    return _norm(fade(st, 0.001, 0.9), -7.5), 0.0


def hit(rng, dur=1.6, **_):
    """A smaller landing: same family as the boom, for ordinary turns."""
    y, a = boom(rng, dur=dur, f=52.0)
    return _norm(y, -13), a


def riser(rng, dur=2.6, **_):
    """Swells into the cue and stops dead there: 43 Hz floor plus a brightening breath."""
    u = np.linspace(0, 1, n(dur))
    sub = np.sin(2 * np.pi * np.cumsum(43 + 3 * u) / SR) * u ** 1.6
    breath = _sweep_noise(dur, lambda p: 260 * 7 ** p, rng, 1.8)
    x = 0.8 * sub + 0.30 * breath / breath.std() * u ** 2.4
    y = np.stack([x, x], 1) + 0.12 * np.stack([_noise(dur, rng), -_noise(dur, rng)], 1) * (u ** 3)[:, None]
    return _norm(fade(y, 0.05, 0.02), -12), dur


def ripple(rng, dur=2.4, **_):
    """A ring running outward through paper: soft water-like swell."""
    u = np.linspace(0, 1, n(dur))
    x = _sweep_noise(dur, lambda p: 380 + 1500 * np.sqrt(p), rng, 1.4)
    trem = 0.72 + 0.28 * np.cos(2 * np.pi * np.cumsum(5.5 - 3 * u) / SR)
    e = np.minimum(u / 0.06, 1) * np.exp(-u / 0.32) * trem
    y = pan(x / x.std() * e, 0.5 * np.sin(2 * np.pi * u * 1.2))
    return _norm(fade(y, 0.01, 0.3), -20), 0.0


# -------------------------------------------------------------------------------------------- hand


def _strokes(rng, dur, lo, hi, rate, grain, tone=0.0):
    """Graphite or nib on paper: noise gated by hand strokes, roughened by the paper's tooth."""
    x = bp(_noise(dur, rng), lo, hi)
    tooth = lp(np.abs(_noise(dur, rng)) ** 3, grain)
    tooth /= tooth.std() + 1e-9
    env, t = np.zeros(n(dur)), 0.0
    while t < dur - 0.03:
        d = min(rng.uniform(0.55, 1.35) / rate, dur - t)
        m = n(d)
        env[n(t):n(t) + m] = (np.sin(np.linspace(0, np.pi, m)) ** 0.6 * rng.uniform(0.55, 1))[:len(env) - n(t)]
        t += d + rng.exponential(0.018)
    y = x * (0.45 + 0.55 * np.clip(tooth, 0, 3)) * env
    if tone:
        y = y + tone * peak_eq(y, 1100, 9, 2.5)
    return y


def pencil(rng, dur=0.9, **_):
    y = _strokes(rng, dur, 1900, 8200, 5.5, 420, 0.25) + 0.5 * lp(_strokes(rng, dur, 220, 1400, 5.5, 160), 900)
    return _norm(fade(pan(y, rng.uniform(-0.2, 0.2)), 0.004, 0.04), -20), 0.0


def ink(rng, dur=1.1, **_):
    """A nib writing: finer, wetter, slower strokes than the pencil."""
    y = _strokes(rng, dur, 2800, 9500, 4.0, 900, 0.1)
    return _norm(fade(pan(y, rng.uniform(-0.15, 0.15)), 0.01, 0.06), -23), 0.0


def strike(rng, dur=0.34, **_):
    """The red line through a wrong idea: one fast stroke."""
    u = np.linspace(0, 1, n(dur))
    x = _sweep_noise(dur, lambda p: 1700 + 3300 * p, rng, 1.7)
    y = x / x.std() * (np.minimum(u / 0.12, 1) * (1 - u) ** 0.7) * (0.7 + 0.3 * _smooth(rng, dur, 90))
    return _norm(fade(pan(y, np.linspace(-0.45, 0.45, len(u))), 0.004, 0.03), -16), 0.05


def highlighter(rng, dur=0.9, **_):
    """Felt tip dragged over a printed line; a hint of squeak, never a shriek."""
    u = np.linspace(0, 1, n(dur))
    felt = bp(_noise(dur, rng), 700, 5200) * (0.75 + 0.25 * _smooth(rng, dur, 60))
    f = 1500 + 240 * _smooth(rng, dur, 9) + 160 * u
    ph = 2 * np.pi * np.cumsum(f) / SR
    slip = np.clip(_smooth(rng, dur, 26, -0.7, 1.0), 0, 1) ** 2
    squeak = (np.sin(ph) + 0.35 * np.sin(2 * ph + 1)) * slip * 0.10
    e = np.minimum(u / 0.07, 1) * np.minimum((1 - u) / 0.08, 1)
    y = pan((felt / felt.std() * 0.32 + squeak) * e, np.linspace(-0.4, 0.4, len(u)))
    return _norm(fade(y, 0.01, 0.03), -20), 0.0


def paper(rng, dur=0.55, **_):
    """A sheet sliding onto a desk and settling."""
    u = np.linspace(0, 1, n(dur))
    x = _sweep_noise(dur, lambda p: 1500 + 2600 * np.sin(np.pi * min(p * 1.3, 1)), rng, 2.6)
    crackle = bp((rng.random(n(dur)) > 0.9988) * rng.uniform(-1, 1, n(dur)), 1200, 9000)
    e = np.minimum(u / 0.2, 1) ** 1.5 * (1 - u) ** 1.1
    y = x / x.std() * e + 6 * crackle * e
    land = lp(_noise(0.12, rng), 420) * np.exp(-tt(0.12) / 0.022)
    st = with_tail(pan(y, np.linspace(-0.35, 0.05, len(y))), 0.25)
    add(st, pan(land / np.abs(land).max() * 1.6, 0), dur * 0.72)
    return _norm(fade(st + reverb(st, 0.5, 5000, 0.12), 0.01, 0.1), -15), dur * 0.72


# ----------------------------------------------------------------------------------------- objects


def tick(rng, **_):
    """One typewriter key: hammer, type-bar, a little of the carriage body."""
    d = 0.16
    t = tt(d)
    snap = hp(_noise(d, rng), 2400) * np.exp(-t / 0.0022)
    bar = _mode(2350 * rng.uniform(0.96, 1.05), 0.045, d) + 0.6 * _mode(3710 * rng.uniform(0.96, 1.05), 0.03, d)
    body = _mode(215 * rng.uniform(0.92, 1.08), 0.09, d) + 0.5 * bp(_noise(d, rng), 300, 1100) * np.exp(-t / 0.012)
    x = 0.8 * snap / np.abs(snap).max() + 0.22 * bar + 0.75 * body
    pre = np.zeros(n(0.03))
    ghost = np.concatenate([0.16 * snap / np.abs(snap).max(), pre])[:len(x)]     # key going down, before the strike
    y = np.concatenate([ghost[:n(0.028)], x])
    st = with_tail(pan(y, rng.uniform(-0.25, 0.25)), 0.12)
    return _norm(fade(st + reverb(st, 0.35, 4500, 0.10), 0, 0.05), -17 + rng.uniform(-1.8, 1.2)), 0.028


def typing(rng, dur=1.2, rate=11.0, **_):
    out, t = np.zeros((n(dur + 0.4), 2), np.float32), 0.0
    while t < dur:
        k, a = tick(rng)
        add(out, k, max(0, t - a), rng.uniform(0.6, 1))
        t += np.clip(rng.gamma(9, 1 / rate / 9), 0.045, 0.3)
    return out, 0.0


MARIMBA = ((1.0, 0.95, 1.0), (3.93, 0.30, 0.30), (9.6, 0.10, 0.10))


def marimba(note, rng, dur=1.8):
    f = hz(note)
    y = sum(a * _mode(f * r, t60 * (440 / f) ** 0.35, dur) for r, t60, a in MARIMBA if f * r < 16000)
    mallet = bp(_noise(dur, rng), 350, 2600) * np.exp(-tt(dur) / 0.006)
    return y + 0.16 * mallet / np.abs(mallet).max()


def chime(rng, note=81.0, **_):
    """REWARD. Orange pulse: one warm bar, with its fifth ghosted a breath later."""
    y = np.stack([marimba(note, rng)] * 2, 1).astype(np.float32)
    add(y, pan(marimba(note + 7, rng), 0.35), 0.075, 0.42)
    y = with_tail(y, 0.6)
    y += reverb(y, 2.2, 5200, 0.30)
    return _norm(fade(y, 0.0005, 0.4), -15), 0.0


def pulse(rng, dur=1.2, note=69.0, steps=7, **_):
    """Reward running BACK along a path: chimes walking down to the first choice, getting closer and warmer."""
    scale = (0, -2, -4, -5, -7, -9, -12, -14, -16)
    out = np.zeros((n(dur + 2.2), 2), np.float32)
    for i in range(steps):
        add(out, pan(marimba(note + 12 + scale[i % len(scale)], rng, 1.4), 0.7 - 1.4 * i / max(steps - 1, 1)), dur * i / steps, 0.55 + 0.45 * i / steps)
    out += reverb(out, 2.0, 4500, 0.28)
    return _norm(fade(out, 0.0005, 0.5), -17), 0.0


def wrong(rng, **_):
    """A dull no: damped wood, minor second in the bass, no ring."""
    d = 0.5
    t = tt(d)
    y = _mode(98, 0.22, d) + 0.7 * _mode(104, 0.2, d) + 0.35 * _mode(171, 0.1, d) + 0.7 * lp(_noise(d, rng), 480) * np.exp(-t / 0.018)
    st = pan(y, 0)
    return _norm(fade(st + reverb(st, 0.5, 1200, 0.15), 0.001, 0.15), -13), 0.0


def right(rng, **_):
    """GREEN: checked. Two quick soft bars, a rising fourth."""
    y = np.zeros((n(1.8), 2), np.float32)
    add(y, pan(marimba(76, rng, 1.2), -0.15), 0, 0.7)
    add(y, pan(marimba(81, rng, 1.5), 0.15), 0.095, 1.0)
    y += reverb(y, 1.6, 5200, 0.22)
    return _norm(fade(y, 0.0005, 0.4), -17), 0.095


def clunk(rng, **_):
    """The puzzle-box door: latch lifts, then wood swings and knocks."""
    st = np.zeros((n(1.5), 2), np.float32)
    d = 0.4
    latch = sum(a * _mode(f, t6, d) for f, t6, a in ((1240, .07, 1), (2890, .05, .7), (4420, .03, .5)))
    latch = latch + 0.7 * hp(_noise(d, rng), 1800) * np.exp(-tt(d) / 0.003)
    add(st, pan(latch, 0.25), 0.0, 0.38)
    creak = _strokes(rng, 0.2, 320, 900, 9, 70, 0.4)
    add(st, pan(creak / (np.abs(creak).max() + 1e-9), 0.1), 0.05, 0.16)

    def knock(g, tune):
        w = sum(a * _mode(f * tune * rng.uniform(0.98, 1.02), t6, d) for f, t6, a in
                ((112, .20, 1.0), (187, .15, .8), (334, .10, .55), (560, .06, .35), (910, .04, .2)))
        return pan((w + 0.9 * lp(_noise(d, rng), 1500) * np.exp(-tt(d) / 0.007)) * g, -0.05)
    add(st, knock(1.0, 1.0), 0.24)
    add(st, knock(0.33, 1.05), 0.40)
    add(st, knock(0.12, 1.08), 0.50)
    st += reverb(st, 0.8, 3000, 0.22)
    return _norm(fade(st, 0.0005, 0.3), -10), 0.24


def dice(rng, dur=1.0, **_):
    """One die shaken out onto a wooden table: bounces get closer together, then it settles."""
    st, t, gap, g = np.zeros((n(dur + 0.6), 2), np.float32), 0.0, dur * 0.2, 1.0
    last = 0.0
    while t < dur:
        d, k = 0.09, rng.uniform(0.88, 1.14)
        c = _mode(1850 * k, 0.03, d) + 0.7 * _mode(3300 * k, 0.018, d) + 0.5 * _mode(430 * k, 0.05, d) + 0.6 * _mode(205, 0.06, d)
        c = c + 0.5 * hp(_noise(d, rng), 2500) * np.exp(-tt(d) / 0.0015)
        add(st, pan(c, -0.5 + 0.9 * t / dur), t, g)
        last = t
        t += gap * rng.uniform(0.7, 1.25)
        gap, g = max(gap * 0.8, 0.042), g * 0.82
    st += reverb(st, 0.6, 4000, 0.16)
    return _norm(fade(st, 0.0005, 0.2), -13), last


def stone(rng, **_):
    """A Go stone set down on kaya wood: glassy click over a warm hollow."""
    d = 0.5
    t = tt(d)
    y = 0.8 * _mode(2620, 0.05, d) + 0.5 * _mode(4150, 0.035, d) + 1.1 * _mode(292, 0.16, d) + 0.7 * _mode(421, 0.11, d)
    y = y + 0.6 * bp(_noise(d, rng), 900, 6000) * np.exp(-t / 0.002)
    st = with_tail(pan(y, 0), 0.7)
    return _norm(fade(st + reverb(st, 1.2, 4500, 0.22), 0, 0.3), -11), 0.0


def pop(rng, note=74.0, **_):
    """A dot of ink appearing. Tiny."""
    d = 0.16
    t = tt(d)
    f = hz(note) * (1 + 0.5 * np.exp(-t / 0.012))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.028)
    return _norm(fade(pan(y, rng.uniform(-0.3, 0.3)), 0.001, 0.03), -21), 0.0


def glide(rng, dur=0.9, **_):
    """A line of maths becomes the next one: symbols slide over paper, then settle one by one, like small wooden letters."""
    u = np.linspace(0, 1, n(dur))
    x = _sweep_noise(dur, lambda p: 1900 + 3000 * np.sin(np.pi * p), rng, 1.7)           # above the voice, like the pencil
    y = 0.5 * x / x.std() * np.sin(np.pi * u ** 0.8) ** 2
    for at in np.sort(rng.uniform(0.62, 0.97, 4)):
        d = 0.06
        f = rng.choice((880, 988, 1175, 1319))
        knock = (_mode(f, 0.05, d) + 0.8 * _mode(2.7 * f, 0.025, d) + 0.5 * _mode(5.2 * f, 0.012, d)) * rng.uniform(1.2, 2.4)
        i = min(n(at * dur), len(y) - len(knock))
        y[i:i + len(knock)] += knock
    return _norm(fade(pan(y, np.linspace(-0.25, 0.25, len(u))), 0.01, 0.05), -19), 0.0


def scribble(rng, dur=2.4, **_):
    """The machine writing for a long time: many small fast strokes."""
    y = _strokes(rng, dur, 2200, 8800, 9.0, 600, 0.15) * (0.6 + 0.4 * _smooth(rng, dur, 3))
    return _norm(fade(pan(y, 0.35 * (_smooth(rng, dur, 2) * 2 - 1)), 0.03, 0.12), -23), 0.0


def bell(rng, note=74.0, dur=7.0, **_):
    """The last sound of the film: open fifths, struck once, left alone."""
    out = np.zeros(n(dur))
    for k, a, t60 in ((0, 1.0, 6.0), (7, 0.6, 5.0), (12, 0.45, 4.2), (16, 0.22, 3.4), (19, 0.2, 2.8)):
        for det in (-0.03, 0.03):
            out += a / 2 * _mode(hz(note + k + det), t60, dur, rng.uniform(0, 6))
    st = pan(out * (1 - np.exp(-tt(dur) / 0.006)), 0)
    st = st + reverb(st, 4.5, 5000, 0.5)
    return _norm(fade(st, 0.002, 2.5), -17), 0.0


EFFECTS = {f.__name__: f for f in (whoosh, boom, hit, riser, ripple, pencil, ink, strike, highlighter, paper, tick, typing,
                                   chime, pulse, wrong, right, clunk, dice, stone, pop, glide, scribble, bell)}
ALIASES = {"whip": "whoosh", "thud": "wrong", "reward": "chime", "typewriter": "tick", "scratch": "pencil", "door": "clunk",
           "squeak": "highlighter", "swell": "riser", "write": "ink", "slide": "paper"}


def render(name: str, seed: int = 0, **options):
    name = ALIASES.get(name, name)
    if name not in EFFECTS:
        raise KeyError(f"no sound effect {name!r}; have {sorted(EFFECTS)} and aliases {sorted(ALIASES)}")
    rng = np.random.default_rng([seed, sum(map(ord, name))])
    return EFFECTS[name](rng, **options)


if __name__ == "__main__":
    import soundfile as sf
    out = Path(__file__).parent / "build" / "sfx"
    out.mkdir(parents=True, exist_ok=True)
    for name in EFFECTS:
        x, anchor = render(name)
        sf.write(out / f"{name}.wav", x, SR, subtype="PCM_24")
        print(f"{name:12s} {len(x) / SR:5.2f}s  anchor {anchor:.2f}s  peak {20 * np.log10(np.abs(x).max()):6.1f} dB")
