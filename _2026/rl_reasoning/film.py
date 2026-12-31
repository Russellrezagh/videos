"""Composes the film: finds the shot for a film time, draws it, then transition, caption, mark and credit."""
import importlib, json, math, pkgutil
from functools import lru_cache
from pathlib import Path

import numpy as np
import skia

from domain import Cut, Timeline
from engine.core import *
from engine.core import _raymarch
from script import FILM

HERE = Path(__file__).parent
WHIP = 0.42          # seconds a whip-pan lasts, centred on the cut
RIPPLE = 0.9         # seconds a ripple takes to open the next shot, starting at the cut
FADE = 0.7
CAP_Y = 1486
CAP = 47


def fake_voice():
    """Until the real voice exists: durations from word lengths, so shots can be built and timed."""
    v = {}
    for bid, b in FILM.beat_ids():
        ws, t, out = b.text.split(), 0.0, []
        for w in ws:
            d = .13 + .047 * len(w); out.append([w, t, t + d]); t += d + (.22 if w[-1] in ".," else 0)
        v[bid] = {"duration": t, "words": out}
    return v


@lru_cache(1)
def timeline() -> Timeline:
    p = HERE / "sound/build/voice.json"
    fake = fake_voice(); real = json.loads(p.read_text()) if p.exists() else {}
    ok = all(k in real and [w[0] for w in real[k]["words"]] == [w[0] for w in fake[k]["words"]] for k in fake)
    if real and not ok:
        print("voice.json is out of date for some beats; using estimates there")
    voice = {k: (real[k] if k in real and [w[0] for w in real[k]["words"]] == [w[0] for w in fake[k]["words"]] else fake[k]) for k in fake}
    return Timeline.build(FILM, voice)


@lru_cache(1)
def manifest():
    p = HERE / "assets/manifest.json"; return json.loads(p.read_text()) if p.exists() else {}


@lru_cache(1)
def load_shots():
    import shots
    for m in pkgutil.iter_modules(shots.__path__):
        importlib.import_module(f"shots.{m.name}")
    return SHOTS


def placeholder(f):
    f.text(f.s.shot.id, 0 + W / 2, 700, 70, GREY)
    words = f.s.shot.brief.split(); y = 780
    for i in range(0, len(words), 7): f.text(" ".join(words[i:i + 7]), W / 2, y, 34, GREY); y += 44


def draw_shot(ts, t, S):
    f = Frame(ts, t - ts.start, S, manifest())
    load_shots().get(ts.shot.id, placeholder)(f)
    return f


# ------------------------------------------------------------------ overlays
def wrap(words, width=880):
    """Balanced one- or two-line caption."""
    w = [text_w("cap", CAP, x) for x in words]; sp = text_w("cap", CAP, " ")
    tot = lambda a, b: sum(w[a:b]) + sp * (b - a - 1)
    n = len(words)
    if tot(0, n) <= width: return [(0, n)]
    if tot(0, n) <= width * 1.9:
        k = min(range(1, n), key=lambda k: max(tot(0, k), tot(k, n)) + (0 if words[k - 1][-1] in ".,?" else 60)); return [(0, k), (k, n)]
    best = min(((i, j) for i in range(1, n - 1) for j in range(i + 1, n)), key=lambda ij: max(tot(0, ij[0]), tot(*ij), tot(ij[1], n)))
    return [(0, best[0]), best, (best[1], n)]


@lru_cache(512)
def layout(text, keyword):
    words = text.split(); hot = set()
    if keyword:
        at = text.rfind(keyword) if text.count(keyword) > 1 and keyword.endswith(".") else text.find(keyword); pos = 0
        for i, x in enumerate(words):
            s = text.index(x, pos); pos = s + len(x)
            if s < at + len(keyword) and pos > at: hot.add(i)
    return words, hot, wrap(words)


def caption(c, tb, t, dark, next_start):
    b = tb.beat
    out = min(tb.end + min(b.pause * .75, .6), next_start - .27)
    a = min(ss(tb.start - .1, tb.start + .1, t), 1 - ss(out, out + .16, t))
    if a <= 0 or not b.caption: return
    words, hot, lines = layout(b.text, b.keyword); f = font("cap", CAP); sp = text_w("cap", CAP, " ")
    base, key = ((250, 250, 246), L_INKS[b.ink.value]) if dark else ((18, 19, 22), INKS[b.ink.value])
    y = CAP_Y - (len(lines) - 1) * 29
    for i0, i1 in lines:
        lw = sum(text_w("cap", CAP, x) for x in words[i0:i1]) + sp * (i1 - i0 - 1); x = W / 2 - lw / 2
        for pas in (0, 1):
            xx = x
            for i in range(i0, i1):
                blob = skia.TextBlob.MakeFromString(words[i], f)
                if pas == 0:
                    hp = skia.Paint(AntiAlias=True, Color=rgba((0, 0, 0) if dark else (243, 244, 241), a * (.55 if dark else .93)), Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=14 if dark else 26)
                    hp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9)); c.drawTextBlob(blob, xx, y, hp)
                else:
                    c.drawTextBlob(blob, xx, y, skia.Paint(AntiAlias=True, Color=rgba(key if i in hot else base, a)))
                xx += text_w("cap", CAP, words[i]) + sp
        y += 60


def mark(c, dark, a=.8, x=80, y=96, k=1.0):
    col = (250, 250, 246) if dark else (30, 32, 38); s = 31 * k
    for i, line in enumerate(("STAMPED", "IN")):
        c.drawTextBlob(skia.TextBlob.MakeFromString(line, font("mark", s)), x + (text_w("mark", s, "STAMPED") - text_w("mark", s, line) if i else 0), y + i * s * .92, skia.Paint(AntiAlias=True, Color=rgba(col, a)))


def credit_line(c, s, dark):
    f = font("cap", 21); w = text_w("cap", 21, s)
    c.drawTextBlob(skia.TextBlob.MakeFromString(s, f), W - 40 - w, H - 44, skia.Paint(AntiAlias=True, Color=rgba((235, 235, 230) if dark else (90, 92, 96), .85)))


# ------------------------------------------------------------------ transitions
def compose(t, S=1.0):
    """The finished frame at film time t, as an RGBA uint8 array."""
    TL = timeline(); shots = TL.shots; t = clamp(t, 0, TL.duration - 1e-4)
    i = next(k for k, s in enumerate(shots) if t < s.end)
    cur = shots[i]; nxt = shots[i + 1] if i + 1 < len(shots) else None; prev = shots[i - 1] if i else None
    f = None
    if nxt and nxt.shot.cut == Cut.WHIP and t > cur.end - WHIP / 2:
        f = whip(draw_shot(cur, t, S), draw_shot(nxt, t, S), (t - (cur.end - WHIP / 2)) / WHIP, i, S)
    elif prev and cur.shot.cut == Cut.WHIP and t < cur.start + WHIP / 2:
        f = whip(draw_shot(prev, t, S), draw_shot(cur, t, S), (t - (cur.start - WHIP / 2)) / WHIP, i - 1, S)
    elif prev and cur.shot.cut == Cut.RIPPLE and t < cur.start + RIPPLE:
        f = ripple(draw_shot(prev, t, S), draw_shot(cur, t, S), (t - cur.start) / RIPPLE, S)
    elif cur.shot.cut == Cut.FADE and t < cur.start + FADE:
        f = draw_shot(cur, t, S); f.c.drawColor(rgba((246, 247, 244), 1 - smooth((t - cur.start) / FADE)))
    else:
        f = draw_shot(cur, t, S)
    c = f.c
    if not getattr(f, "hide_mark", False): mark(c, f.dark)
    if f.credit_text: credit_line(c, f.credit_text, f.dark)
    allb = [tb for s in shots[max(0, i - 1):i + 2] for tb in s.beats]
    for k, tb in enumerate(allb):
        if tb.start - .2 < t < tb.end + 1.6:
            caption(c, tb, t, f.dark, allb[k + 1].start if k + 1 < len(allb) else 1e9)
    if nxt is None and t > TL.duration - 1.2: c.drawColor(rgba((246, 247, 244), smooth((t - TL.duration + 1.2) / 1.1)))
    return f


def whip(a, b, u, k, S):
    """Fast vertical (or sideways) pan with directional blur: a leaves, b arrives."""
    u = clamp(u); e = ease_io(u); horiz = k % 4 == 3; span = (W if horiz else H); d = -1 if k % 2 else 1
    v = 4 * min(u, 1 - u) ** 1.0; sig = 85 * v ** 1.6
    A, B = a.image(), b.image(); out = b if u > .5 else a
    # join the two shots into one strip first, then blur along the motion, so there is no seam where they meet
    strip = skia.Surface(out.w, out.h); c = strip.getCanvas()
    for im, off in ((A, -e * span * d), (B, (1 - e) * span * d)): c.drawImage(im, off * S if horiz else 0, 0 if horiz else off * S)
    fl = skia.ImageFilters.Blur(sig * S if horiz else 0, 0 if horiz else sig * S, skia.TileMode.kMirror) if sig > .6 else None
    out.c.save(); out.c.resetMatrix(); out.c.drawImage(strip.makeImageSnapshot(), 0, 0, skia.SamplingOptions(), skia.Paint(ImageFilter=fl, BlendMode=skia.BlendMode.kSrc) if fl else None); out.c.restore()
    return out


def ripple(a, b, u, S):
    """The next world opens from the centre, behind a soft expanding ring."""
    e = ease_io(clamp(u * .5 + .5)) * 2 - 1; r = e * 1350; cx, cy = W / 2, H * .43
    A, B = a.image(), b.image(); c = b.c; col = L_BLUE if a.dark or b.dark else BLUE
    c.save(); c.resetMatrix(); c.drawImage(A, 0, 0); c.scale(S, S); c.saveLayer(None, None); c.save(); c.scale(1 / S, 1 / S); c.drawImage(B, 0, 0); c.restore()
    soft = 60
    g = skia.GradientShader.MakeRadial(skia.Point(cx, cy), max(r, 1), [0xFF000000, 0xFF000000, 0], [0, max(0.0, 1 - soft / max(r, soft + 1)), 1])
    c.drawPaint(skia.Paint(Shader=g, BlendMode=skia.BlendMode.kDstIn)); c.restore()
    for dr, w, al in ((0, 34, .8), (-70, 16, .35), (60, 14, .25)):
        if r + dr > 0:
            pt = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, Color=rgba(col, al * (1 - clamp(u)) ** .6)); pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9)); c.drawCircle(cx, cy, r + dr, pt)
    c.restore(); return b
