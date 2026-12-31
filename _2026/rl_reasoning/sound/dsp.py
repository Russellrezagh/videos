"""Shared signal tools: everything is 48 kHz float32, stereo arrays are shaped (samples, 2)."""
from __future__ import annotations

import numpy as np
from scipy.signal import butter, lfilter, oaconvolve, sosfilt, sosfiltfilt

SR = 48000


def n(seconds: float) -> int:
    return int(round(seconds * SR))


def db(x: float) -> float:
    return 10 ** (x / 20)


def rms_db(x) -> float:
    return float(20 * np.log10(np.sqrt(np.mean(np.square(x, dtype=np.float64))) + 1e-12))


def hz(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


def tt(seconds: float):
    return np.arange(n(seconds)) / SR


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "lowpass", fs=SR, output="sos"), x, axis=0)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "highpass", fs=SR, output="sos"), x, axis=0)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "bandpass", fs=SR, output="sos"), x, axis=0)


def peak_eq(x, f0, gain_db, q=1.0):
    """RBJ peaking filter."""
    a, w = 10 ** (gain_db / 40), 2 * np.pi * f0 / SR
    al = np.sin(w) / (2 * q)
    b = np.array([1 + al * a, -2 * np.cos(w), 1 - al * a])
    d = np.array([1 + al / a, -2 * np.cos(w), 1 - al / a])
    return lfilter(b / d[0], d / d[0], x, axis=0)


def shelf(x, f0, gain_db, high=True):
    """RBJ shelving filter, slope 1."""
    a, w = 10 ** (gain_db / 40), 2 * np.pi * f0 / SR
    c, s = np.cos(w), np.sin(w) / np.sqrt(2)
    g = 2 * np.sqrt(a) * s
    k = 1 if high else -1
    b = np.array([a * ((a + 1) + k * (a - 1) * c + g), -2 * k * a * ((a - 1) + k * (a + 1) * c), a * ((a + 1) + k * (a - 1) * c - g)])
    d = np.array([(a + 1) - k * (a - 1) * c + g, 2 * k * ((a - 1) - k * (a + 1) * c), (a + 1) - k * (a - 1) * c - g])
    return lfilter(b / d[0], d / d[0], x, axis=0)


def fade(x, a=0.005, z=0.01):
    x = np.array(x, dtype=np.float32)
    i, o = min(n(a), len(x)), min(n(z), len(x))
    ramp_in, ramp_out = np.sin(np.linspace(0, np.pi / 2, i)) ** 2, np.cos(np.linspace(0, np.pi / 2, o)) ** 2
    if x.ndim == 2:
        ramp_in, ramp_out = ramp_in[:, None], ramp_out[:, None]
    if i:
        x[:i] *= ramp_in
    if o:
        x[-o:] *= ramp_out
    return x


def pan(mono, p):
    """Equal-power pan. p in [-1, 1], a number or a per-sample curve."""
    th = (np.asarray(p) + 1) * np.pi / 4
    return np.stack([mono * np.cos(th) * np.sqrt(2), mono * np.sin(th) * np.sqrt(2)], 1).astype(np.float32)


def add(bus, x, at: float, gain: float = 1.0):
    """Mix x into bus at `at` seconds, clipping to the edges."""
    i = n(at)
    if i < 0:
        x, i = x[-i:], 0
    m = min(len(x), len(bus) - i)
    if m > 0:
        bus[i:i + m] += x[:m] * np.float32(gain)


def impulse_response(t60=3.0, damp=3500.0, pre=0.018, seed=7):
    """A synthetic hall: decorrelated noise whose highs die first, unit energy, stereo."""
    rng = np.random.default_rng(seed)
    t = tt(t60 * 1.15)
    out = np.zeros((len(t) + n(pre), 2), np.float32)
    for c in range(2):
        w = rng.standard_normal(len(t))
        lo, hi = lp(w, damp / 3), hp(lp(w, damp * 1.6), damp / 3)
        y = lo * 10 ** (-3 * t / t60) + 0.55 * hi * 10 ** (-3 * t / (t60 * 0.45))
        y *= 1 - np.exp(-t / 0.012)
        for _ in range(7):                                   # a few early reflections
            y[n(rng.uniform(0.004, 0.06))] += rng.choice([-1, 1]) * rng.uniform(4, 9)
        out[n(pre):, c] = hp(y, 140)
    return out / np.sqrt((out ** 2).sum(0))


_IR: dict = {}


def reverb(x, t60=3.0, damp=3500.0, wet=1.0, pre=0.018, seed=7):
    """Wet signal only, same length as x (add your own dry)."""
    key = (t60, damp, pre, seed)
    if key not in _IR:
        _IR[key] = impulse_response(*key)
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    return (oaconvolve(x, _IR[key], axes=0)[:len(x)] * wet).astype(np.float32)


def with_tail(x, seconds):
    return np.concatenate([x, np.zeros((n(seconds),) + x.shape[1:], np.float32)])


def gain_curve(level, ceiling, look=0.004, release=0.15):
    """Gain that keeps `level` (a positive envelope) under `ceiling`: looks ahead, lets go slowly, never clicks."""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    m = n(look)
    need = np.maximum(maximum_filter1d(level, 2 * m + 1) / ceiling, 1.0)
    db_need = 20 * np.log10(need)
    k = np.exp(-1 / (release * SR))
    held = _release(db_need.astype(np.float64), k)
    return 10 ** (-uniform_filter1d(held, m) / 20)


def _release(x, k):
    """max(x, decaying memory of x), vectorised in blocks via numba when present."""
    try:
        from numba import njit
    except ImportError:
        out, s = np.empty_like(x), 0.0
        for i, v in enumerate(x):
            s = v if v > s else s * k + v * (1 - k)
            out[i] = s
        return out
    global _release_jit
    if "_release_jit" not in globals():
        @njit(cache=False)
        def _release_jit(x, k):
            out, s = np.empty_like(x), 0.0
            for i in range(len(x)):
                v = x[i]
                s = v if v > s else s * k + v * (1 - k)
                out[i] = s
            return out
    return _release_jit(x, k)


def limit(x, ceiling, look=0.004, release=0.15):
    level = np.abs(x).max(1) if x.ndim == 2 else np.abs(x)
    g = gain_curve(level, ceiling, look, release)
    return (x * (g[:, None] if x.ndim == 2 else g)).astype(np.float32)


def loudness(x, gate=True):
    """Integrated loudness in LUFS, ITU-R BS.1770-4 (48 kHz K-weighting, 400 ms blocks, -70 absolute and -10 relative gates)."""
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x, axis=0)
    y = lfilter([1.0, -2.0, 1.0], [1, -1.99004745483398, 0.99007225036621], y, axis=0)
    hop = n(0.1)
    e = (y[:len(y) // hop * hop] ** 2).reshape(-1, hop, y.shape[1] if y.ndim == 2 else 1).mean(1).sum(1)
    z = np.convolve(e, np.ones(4) / 4, "valid")
    lk = -0.691 + 10 * np.log10(z + 1e-12)
    if not gate:
        return lk
    z = z[lk > -70]
    rel = -0.691 + 10 * np.log10(z.mean()) - 10
    return float(-0.691 + 10 * np.log10(z[-0.691 + 10 * np.log10(z) > rel].mean()))
