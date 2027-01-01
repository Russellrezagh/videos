"""
Moving mathematics.  Formulas are made of tagged Terms (see maths.py), so one line can turn into the next,
symbol by symbol, and the camera can point at any single piece.

    eq(f, tex, x, y, size, p=, focus=)    a formula in its Terms' colours; focus dims the rest
    morph(f, A, B, u, ...)                A becomes B: every shared symbol travels, the others fade
    flow(f, [(t0, A), (t1, B), ...], ..)  a formula that changes at the given moments
    Ladder(...).draw(f, times)            a derivation: each line is made out of a copy of the line above
    Axes(...)                             a small graph with hand-drawn axes
    columns(...), words(...), big(...)    odds as 3D blocks, a row of words, a headline
"""
import difflib
from shots.cast import *
from maths import TERMS
import maths as MA

c_ = MA.c                                       # c_("R", r"R") -> \class{R}{R}


def ink_of(part, dark, extra=None):
    if extra and part in extra: return extra[part]
    t = TERMS.get(part); k = t.ink.value if t and t.ink else None
    return (L_INKS if dark else INKS)[k] if k else (WHITE if dark else INK)


@lru_cache(None)
def raw(tex):
    """[(local path, 2x3 matrix, part, signature, bounds)], left to right. Same character = same signature."""
    tex_glyphs(tex); out = []
    for g in json.loads((TEXC / (hashlib.md5(tex.encode()).hexdigest() + ".json")).read_text()):
        a, b, c, d, e, h = g["m"]; p = svg_path(g["d"]); q = skia.Path(); p.transform(skia.Matrix.MakeAll(a, c, e, b, d, h, 0, 0, 1), q); out.append((p, np.array(g["m"], float), g["part"], g["d"], q.computeTightBounds()))
    return sorted(out, key=lambda g: g[4].centerX())


@lru_cache(None)
def pair_up(A, B, by_part=True):
    """Which symbol of A becomes which symbol of B: first within the same Term, then anything left that looks the same, in order."""
    a, b = raw(A), raw(B); used_a, used_b, out = set(), set(), []
    def match(ia, ib):
        m = difflib.SequenceMatcher(None, [a[i][3] for i in ia], [b[j][3] for j in ib], autojunk=False)
        for u, v, n in m.get_matching_blocks():
            for k in range(n): out.append((ia[u + k], ib[v + k])); used_a.add(ia[u + k]); used_b.add(ib[v + k])
    if by_part:
        for part in dict.fromkeys(g[2] for g in a):
            if part: match([i for i, g in enumerate(a) if g[2] == part], [j for j, g in enumerate(b) if g[2] == part])
    match([i for i in range(len(a)) if i not in used_a], [j for j in range(len(b)) if j not in used_b])
    return out, [i for i in range(len(a)) if i not in used_a], [j for j in range(len(b)) if j not in used_b]


@lru_cache(None)
def fit(tex, size, w=880):
    """No formula is ever wider than the page."""
    g = raw(tex); return min(size, w * 1000 / (max(v[4].right() for v in g) - min(v[4].left() for v in g)))


def extent(tex, size=60):
    k = size / 1000; g = raw(tex); return min(v[4].left() for v in g) * k, max(v[4].right() for v in g) * k


def off_of(tex, x, size, align="c", anchor=None):
    """Where the formula's own origin goes. anchor = a Term whose left edge must sit at x."""
    size = fit(tex, size)
    if anchor and not any(v[2] == anchor for v in raw(tex)): return x + size * 1.25 - min(v[4].left() for v in raw(tex)) * size / 1000     # a first line with no equals sign
    if anchor: return x - min(v[4].left() for v in raw(tex) if v[2] == anchor) * size / 1000
    x0, x1 = extent(tex, size); return {"c": x - (x0 + x1) / 2, "l": x - x0, "r": x - x1}[align]


def part_box(tex, part, x, y, size=60, align="c", anchor=None, nth=None):
    """Box of a Term in the coordinates it is drawn in. nth picks one run of a Term that appears several times."""
    size = fit(tex, size); o = off_of(tex, x, size, align, anchor); k = size / 1000; runs, last = [], -2
    for i, v in enumerate(raw(tex)):
        if v[2] == part: runs.append([v[4]]) if i != last + 1 else runs[-1].append(v[4]); last = i
    b = [q for r in runs for q in r] if nth is None else runs[nth]
    return o + min(q.left() for q in b) * k, y + min(q.top() for q in b) * k, o + max(q.right() for q in b) * k, y + max(q.bottom() for q in b) * k


def _mat(M, o, y, size): k = size / 1000; return np.array([M[0] * k, M[1] * k, M[2] * k, M[3] * k, o + M[4] * k, y + M[5] * k])


def _glyph(f, path, m, col, a):
    if a <= .003: return
    f.c.save(); f.c.concat(skia.Matrix.MakeAll(m[0], m[2], m[4], m[1], m[3], m[5], 0, 0, 1)); f.c.drawPath(path, skia.Paint(AntiAlias=True, Color=rgba(col, clamp(a)))); f.c.restore()


def _dim(part, focus, low=.22):
    """focus = {part: 0..1}: while any part is in focus, everything else sinks."""
    if not focus: return 1.0
    return 1 - (1 - low) * max(focus.values()) * (1 - focus.get(part, 0) / max(max(focus.values()), 1e-6))


def eq(f, tex, x, y, size=60, p=1.0, a=1.0, parts=None, focus=None, cols=None, align="c", anchor=None, low=.22):
    """Write a formula on. parts={term: progress}, focus={term: 0..1}. A focused term also swells a little."""
    if a <= 0: return
    size = fit(tex, size); o = off_of(tex, x, size, align, anchor); gs = raw(tex); groups = {}
    for i, v in enumerate(gs): groups.setdefault(v[2], []).append(i)
    for part, idx in groups.items():
        pp = (parts or {}).get(part, p); n = len(idx)
        if pp <= 0: continue
        fo = (focus or {}).get(part, 0); cx = (min(gs[i][4].left() for i in idx) + max(gs[i][4].right() for i in idx)) / 2000 * size + o
        for j, i in enumerate(idx):
            al = clamp(pp * (n + 2) - j) if pp < 1 else 1.0; m = _mat(gs[i][1], o, y, size)
            if fo and len([1 for q in gs if q[2] == part]) == idx[-1] - idx[0] + 1: s = 1 + .07 * fo; m = np.array([m[0] * s, m[1] * s, m[2] * s, m[3] * s, cx + (m[4] - cx) * s, y + (m[5] - y) * s])
            m[5] += (1 - al) * size * .12; _glyph(f, gs[i][0], m, ink_of(part, f.dark, cols), a * al * _dim(part, focus, low))


def morph(f, A, B, u, xa, ya, sa, xb=None, yb=None, sb=None, a=1.0, aa=None, cols=None, align="c", anchor=None, arc=.16, by_part=True, stay=0.0):
    """A at (xa, ya) turns into B at (xb, yb). stay = opacity A keeps where it was (so B is made from a copy)."""
    xb, yb, sa, sb = xa if xb is None else xb, ya if yb is None else yb, fit(A, sa), fit(B, sb or sa); an = lambda t: anchor
    if u <= 0: return eq(f, A, xa, ya, sa, 1, a if aa is None else aa, cols=cols, align=align, anchor=an(A))
    if stay > 0: eq(f, A, xa, ya, sa, 1, stay, cols=cols, align=align, anchor=an(A))
    if u >= 1: return eq(f, B, xb, yb, sb, 1, a, cols=cols, align=align, anchor=an(B))
    ga, gb = raw(A), raw(B); oa, ob = off_of(A, xa, sa, align, an(A)), off_of(B, xb, sb, align, an(B)); same, gone, new = pair_up(A, B, by_part); e = ease_io(u); K = lambda part: ink_of(part, f.dark, cols)
    for i in gone: _glyph(f, ga[i][0], _mat(ga[i][1], oa, ya, sa), K(ga[i][2]), a * (1 - ss(0, .38, u)))
    for i, j in same:
        m0, m1 = _mat(ga[i][1], oa, ya, sa), _mat(gb[j][1], ob, yb, sb); m = m0 * (1 - e) + m1 * e; dx = m1[4] - m0[4]; m[5] -= arc * math.sin(math.pi * e) * clamp(abs(dx) * .6, 0, 150) * (1 if dx > 0 else -1) * (abs(m1[5] - m0[5]) < abs(dx)); _glyph(f, ga[i][0], m, mixc(K(ga[i][2]), K(gb[j][2]), e), a)
    for j in new:
        q = ss(.52, .95, u); m = _mat(gb[j][1], ob, yb, sb); m[5] += (1 - q) * sb * .15; _glyph(f, gb[j][0], m, K(gb[j][2]), a * q)


def flow(f, states, x, y, size, d=.8, a=1.0, cols=None, align="c", anchor=None, p0=.9, focus=None):
    """states = [(t, tex) or (t, tex, x, y, size)]. The first is written on, every later one grows out of the one before."""
    st = [(s + (x, y, size))[:5] if len(s) == 2 else s for s in states]; n = sum(f.t >= s[0] for s in st)
    if n == 0: return None
    t, B, xb, yb, sb = st[n - 1]
    if n == 1: eq(f, B, xb, yb, sb, f.p(t, p0), a, cols=cols, align=align, anchor=anchor, focus=focus); return st[0]
    _, A, xa, ya, sa = st[n - 2]; u = clamp((f.t - t) / d)
    if u >= 1: eq(f, B, xb, yb, sb, 1, a, cols=cols, align=align, anchor=anchor, focus=focus)
    else: morph(f, A, B, u, xa, ya, sa, xb, yb, sb, a, cols=cols, align=align, anchor=anchor)
    return st[n - 1]


class Ladder:
    """A derivation on the page. Equals signs line up; each line is born from a copy of the one above; older lines step back."""

    def __init__(self, steps, y, dy, size=76, note=36, notes=True, width=900, x=None, note_y={}):
        L = R = 0
        for st in steps: g = raw(st.tex); e = min([v[4].left() for v in g if v[2] == "eq"] or [min(v[4].left() for v in g) - 1250]); L, R = min(L, min(v[4].left() for v in g) - e), max(R, max(v[4].right() for v in g) - e)
        size = min(size, width / (R - L) * 1000); self.x = x if x is not None else -(L + R) / 2000 * size; self.note_y = note_y
        self.s, self.size, self.note, self.notes = steps, size, note, notes; self.y = [y + sum((dy if isinstance(dy, (list, tuple)) else [dy] * 9)[:i]) for i in range(len(steps))]

    def box(self, i, part, nth=None): return part_box(self.s[i].tex, part, self.x, self.y[i], self.size, anchor="eq", nth=nth)

    def draw(self, f, times, d=.95, keep=.38, focus=None, hold=(), a=1.0, note_a=1.0, old=1.0):
        """times[i] = when line i appears. focus={line: {term: 0..1}}. Lines in hold never dim."""
        n = sum(f.t >= t for t in times); last = len(times)
        for i in range(n):
            t, nxt = times[i], times[i + 1] if i + 1 < last else 1e9; st = self.s[i]; u = clamp((f.t - t) / d); dim = 1 if i in hold else 1 - (1 - keep) * ss(nxt, nxt + .7, f.t)
            fo = (focus or {}).get(i)
            if i == 0: eq(f, st.tex, self.x, self.y[0], self.size, f.p(t, 1.0), a * dim, anchor="eq", focus=fo)
            elif u < 1: morph(f, self.s[i - 1].tex, st.tex, u, self.x, self.y[i - 1], self.size, self.x, self.y[i], self.size, a, anchor="eq", stay=.001)
            else: eq(f, st.tex, self.x, self.y[i], self.size, 1, a * dim, anchor="eq", focus=fo)
            if self.notes and st.why: f.text(st.why, 0, self.y[i] + self.size * self.note_y.get(i, 1.78 if "frac" in st.tex else 1.62 if r"\sum" in st.tex else 1.1), self.note, mixc(GREY, WHITE, .5) if f.dark else GREY, p=f.p(t + d * .75, .7), a=a * note_a * (1 - (1 - old) * ss(nxt - .2, nxt + .3, f.t)) * min(1, dim * 1.2))


class Axes:
    """A small graph on the sheet. (x0, y0) bottom left, w wide, h tall; data ranges xr, yr."""

    def __init__(self, x0, y0, w, h, xr=(0, 1), yr=(0, 1)): self.x0, self.y0, self.w, self.h, self.xr, self.yr = x0, y0, w, h, xr, yr

    def pt(self, x, y): return self.x0 + (np.asarray(x, float) - self.xr[0]) / (self.xr[1] - self.xr[0]) * self.w, self.y0 - (np.asarray(y, float) - self.yr[0]) / (self.yr[1] - self.yr[0]) * self.h

    def frame(self, f, p=1.0, xl="", yl="", a=1.0, zero=False, size=42, ycol=None, xcol=None):
        k = WHITE if f.dark else INK; yy = self.pt(0, 0)[1] if zero else self.y0
        f.ink(P_line(self.x0, yy, self.x0 + self.w, yy), k, 4.5, p, a, seed=3); f.ink(P_line(self.x0, self.y0, self.x0, self.y0 - self.h), k, 4.5, p, a, seed=5)
        if xl: f.text(xl, self.x0 + self.w, self.y0 + size * 1.25, size, xcol or k, align="r", p=clamp(p * 2 - 1), a=a)
        if yl: f.text(yl, self.x0 + 4, self.y0 - self.h - size * .5, size, ycol or k, align="l", p=clamp(p * 2 - 1), a=a)

    def curve(self, fn, n=90, xr=None): xs = np.linspace(*(xr or self.xr), n); X, Y = self.pt(xs, fn(xs)); return np.c_[X, Y]

    def plot(self, f, fn, col, w=7, p=1.0, a=1.0, xr=None, **k): f.ink(self.curve(fn, xr=xr), col, w, p, a, wob=.35, **k)


def columns(f, cam, X, hs, cols, w=74, y=(-30, 90), a=1.0, z0=0.0, shadow=.25):
    """Odds as upright blocks. Draw back to front (they never overlap if X is spread)."""
    for x, h, k in zip(X, hs, cols):
        if h > .5: f.box(cam, x - w, y[0], x + w, y[1], z0, z0 + h, k, a, top=mixc(k, (255, 255, 255), .25), shadow=shadow)


def words(f, ws, x, y, size=52, p=None, col=None, gap=20, kind="cap", cols=None, a=1.0):
    """A row of words centred on x. Returns the middle of each word. p = progress per word."""
    w = [text_w(kind, size, t) for t in ws]; tot = sum(w) + gap * (len(ws) - 1); X, out = x - tot / 2, []
    for i, t in enumerate(ws):
        f.text(t, X, y, size, (cols or {}).get(i, col), kind, "l", 1 if p is None else p[i], a); out.append(X + w[i] / 2); X += w[i] + gap
    return out


def big(f, s, y, t0, t1=1e9, size=104, col=None, d=.7, a=1.0, x=W / 2):
    """A plain statement, before any symbol. Screen space."""
    o = a * (1 - ss(t1, t1 + .35, f.t))
    if o > 0: f.text(s, x, y, size, col, p=f.p(t0, d), a=o)


def drift(f, items, t1, to=(W / 2, 340), seed=1, y=(640, 1230), size=110, cols=None):
    """Loose symbols (or "~words") hanging in the air; at t1 they fly to where the formula is about to be written."""
    r = np.random.default_rng(seed); n = len(items); rows = math.ceil(n / 3); u = f.p(t1 - .35, .75, ease_in)
    if u >= 1: return
    for i, s in enumerate(items):
        k = r.uniform(.62, 1.2); w = 3 if i // 3 < rows - 1 or n % 3 == 0 else n % 3; x0 = lerp(0, W, (i % 3 + .5) / w) + r.normal() * 30; y0 = lerp(*y, (i // 3 + .5) / rows) + r.normal() * 26
        hw = text_w("it", size * .62 * k, s[1:]) / 2 if s[0] == "~" else (extent(s, size * k)[1] - extent(s, size * k)[0]) / 2
        x0 += (34 * math.sin(f.t * .9 + i * 2.1) - 12 * (f.t - .6)) * k; y0 += 22 * math.sin(f.t * 1.2 + i * 1.3) * k; x0 = clamp(x0, 64 + hw, W - 64 - hw); v = ease_io(clamp(u * 1.25 - .25 * (i % 3) / 3)); x, yy, a = lerp(x0, to[0], v), lerp(y0, to[1], v), lerp(.35, 1, (k - .62) / .58) * (1 - ss(.7, 1, v)) * f.p(-.25 + i * .07, .5)
        if s[0] == "~": f.text(s[1:], x, yy, size * .62 * k * (1 - .5 * v), (cols or {}).get(s, BLUE), a=a)
        else: eq(f, s, x, yy, size * k * (1 - .5 * v), a=a, cols=cols)


def frame_box(f, b, col, p, pad=16, w=4.5, a=1.0):
    """A hand-drawn box around a Term's box."""
    f.ink(P_rect(b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad), col, w, p, a, wob=1.0, seed=int(b[0]) % 97)


def rail(f, x0, x1, y, v, p=1.0, col=None, lo="", hi="", name="", a=1.0, size=40):
    """A slider. v in 0..1."""
    k = WHITE if f.dark else INK; f.ink(P_line(x0, y, x1, y), k, 4, p, .7 * a, wob=.4)
    if p > .9: x = lerp(x0, x1, v); f.dot(x, y, 19, col or BLUE, a); (f.math(name, x, y - 42, size + 14, col or BLUE, a=a) if "\\" in name else f.text(name, x, y - 38, size + 8, col or BLUE, a=a)); f.text(lo, x0, y + 56, size, k, align="l", a=.8 * a); f.text(hi, x1, y + 56, size, k, align="r", a=.8 * a)


@lru_cache(4)
def soft_policy(T): return MA.softmax(MA.Z0 / T)
