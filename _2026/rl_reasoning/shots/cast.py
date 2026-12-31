"""Recurring characters and scenery: the cat, the fish, the puzzle box, the forest of paths. Not a shot module by itself."""
from functools import lru_cache
from engine.core import *


# ------------------------------------------------------------------ the cat (origin at its feet, faces right, about 240 units tall)
def cat(f, k=1.0, paw=0.0, head=(0, 0), stretch=0.0, tail=0.0, col=(22, 23, 30), a=1.0, eye=(250, 240, 200), blink=False, flip=False):
    """paw 0..1 raises a front paw, stretch 0..1 leans it up the bars, tail is a phase in radians."""
    c = f.c; c.save(); c.scale(-k if flip else k, k)
    pt = skia.Paint(AntiAlias=True, Color=rgba(col, a)); st = lambda w: skia.Paint(AntiAlias=True, Color=rgba(col, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    up = 46 * stretch; lean = 26 * stretch
    body = P_curve([(-62, -4), (-80, -50), (-66 + lean * .3, -104 - up * .4), (-34 + lean * .7, -150 - up * .8), (2 + lean, -176 - up), (30 + lean, -160 - up), (42 + lean, -110 - up * .7), (40 + lean * .6, -50), (46, -3), (0, 0), (-62, -4)], 10)
    c.drawPath(skpath(body, True), pt)
    tl = P_curve([(-60, -14), (-112, -8 + 5 * math.sin(tail)), (-146, -40 + 12 * math.sin(tail + .6)), (-138, -84 + 16 * math.sin(tail + 1.2)), (-160 + 12 * math.sin(tail + 1.6), -118)], 10)
    for i in range(len(tl) - 1): c.drawLine(*map(float, tl[i]), *map(float, tl[i + 1]), st(20 - 9 * i / len(tl)))
    hx, hy = 24 + lean * 1.3 + head[0], -196 - up + head[1]
    c.drawOval(skia.Rect(hx - 41, hy - 33, hx + 41, hy + 35), pt); c.drawOval(skia.Rect(hx + 6, hy - 4, hx + 50, hy + 28), pt)
    for ex in (-1, 1): c.drawPath(skpath(np.array([(hx + ex * 37, hy - 8), (hx + ex * 33, hy - 62), (hx + ex * 6, hy - 28)]), True), pt)
    fx, fy = 46 + lean + 34 * paw, -8 - 128 * paw - up * 1.2
    c.drawPath(skpath(P_curve([(26 + lean, -120 - up), (44 + lean + 12 * paw, -66 - 64 * paw - up), (fx, fy)], 8)), st(23)); c.drawPath(skpath(P_line(22, -80, 26, -9)), st(23))
    c.drawOval(skia.Rect(fx - 13, fy - 9, fx + 20, fy + 11), pt); c.drawOval(skia.Rect(12, -16, 46, 2), pt)
    if not blink:
        for ex in (2, 28): c.drawOval(skia.Rect(hx + ex - 6, hy - 9, hx + ex + 6, hy + 5), skia.Paint(AntiAlias=True, Color=rgba(eye, a))); c.drawOval(skia.Rect(hx + ex - 1.6, hy - 8, hx + ex + 2.4, hy + 4), skia.Paint(AntiAlias=True, Color=rgba((10, 10, 14), a)))
    c.restore()


def fish(f, x, y, k=1.0, col=ORANGE, p=1.0, a=1.0):
    """A small fish drawn in one line. Origin at its middle."""
    up = [(-95, 0), (-40, -40), (30, -36), (72, -4)]; lo = [(72, 4), (30, 38), (-40, 40), (-95, 0)]
    L = np.concatenate([P_curve(up, 10), P_curve([(72, -4), (100, -36), (118, -44), (108, 0), (118, 44), (100, 36), (72, 4)], 6), P_curve(lo, 10)]) * k + [x, y]
    if p > .5: f.fill(L, col, .22 * a * ss(.5, 1, p))
    f.ink(L, col, 5 * k ** .5, p, a, wob=.6, seed=4)
    if p > .8: f.dot(x - 58 * k, y - 8 * k, 5.5 * k, col, a); f.ink(P_arc(x - 40 * k, y, 24 * k, -60, 60, 14), col, 3 * k ** .5, 1, .8 * a, wob=.3)


# ------------------------------------------------------------------ the puzzle box, on the floor of a tilted sheet
BW, BD, BH = 250, 190, 330          # half width, half depth, height


def crate(f, cam, x=0, y=0, p=1.0, door=0.0, part="back", a=1.0, loop=0.0):
    """Draw part='back', then the cat, then part='front'. door 0..1 swings the front door down flat. loop 0..1 pulls the wire."""
    I = lambda *P, w=7, s=0, q=p, c=INK: f.ink3(cam, [(x + u, y + v, z) for u, v, z in P], c, w, q, a, wob=.9, seed=s)
    n = 7
    if part == "back":
        f.poly3(cam, [(x - BW, y - BD, 1), (x + BW, y - BD, 1), (x + BW, y + BD, 1), (x - BW, y + BD, 1)], (120, 110, 96), .20 * a * p)
        sh = [(x - BW, y - BD, 0), (x + BW, y - BD, 0), (x + BW + 210, y + 40, 0), (x + BW + 210, y + BD + 130, 0), (x - 40, y + BD + 130, 0), (x - BW, y + BD, 0)]
        f.poly3(cam, sh, (10, 12, 20), .10 * a * p, 16)
        for i in range(n):
            u = lerp(-BW, BW, i / (n - 1)); I((u, -BD, 0), (u, -BD, BH), w=6, s=i, q=clamp(p * 2 - i * .1), c=(96, 98, 104))
        for i in range(1, 4):
            v = lerp(-BD, BD, i / 4); I((-BW, v, 0), (-BW, v, BH), w=6, s=20 + i, q=clamp(p * 2 - i * .1), c=(70, 72, 78)); I((BW, v, 0), (BW, v, BH), w=6, s=30 + i, q=clamp(p * 2 - i * .1), c=(70, 72, 78))
        for z in (4, BH): I((-BW, -BD, z), (BW, -BD, z), s=40 + z, c=(80, 82, 88)); I((-BW, -BD, z), (-BW, BD, z), s=41 + z); I((BW, -BD, z), (BW, BD, z), s=42 + z)
        d = 46 * loop                    # the loop of wire hangs from the roof, near the back right
        lp = [(110 + 26 * math.sin(t) , -30, 150 - d + 34 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 30)]
        I((110, -30, BH), (110, -30, 184 - d), w=4, s=50, c=BLUE, q=clamp(p * 2 - 1)); I(*lp, w=5, s=51, c=BLUE, q=clamp(p * 2 - 1))
        I((110, -30, BH), (110, BD, BH), w=3.5, s=52, c=BLUE, q=clamp(p * 2 - 1))
    else:
        th = door * math.pi / 2 * 1.0; dz, dy = math.cos(th), math.sin(th); dw = 118
        for i in range(n):
            u = lerp(-BW, BW, i / (n - 1))
            if abs(u) > dw - 5: I((u, BD, 0), (u, BD, BH), s=60 + i, q=clamp(p * 2 - i * .1))
        for z in (4, BH): I((-BW, BD, z), (-dw if z == 4 else BW, BD, z), s=70 + z)
        I((dw, BD, 4), (BW, BD, 4), s=73)
        for u in (-BW, BW): I((u, BD, 0), (u, BD, BH), w=9, s=80 + int(u))
        P = lambda u, h: (u, BD + 1 + h * dy, max(2, h * dz)); hh = BH * .82
        for i in range(5):
            u = lerp(-dw, dw, i / 4); I(P(u, 0), P(u, hh), w=7, s=90 + i, c=WOOD)
        I(P(-dw, hh), P(dw, hh), w=9, s=96, c=WOOD); I(P(-dw, 6), P(dw, 6), w=9, s=97, c=WOOD); I(P(-dw, hh * .5), P(dw, hh * .5), w=7, s=98, c=WOOD)
        I((-BW, BD, BH), (BW, BD, BH), w=8, s=99)


# ------------------------------------------------------------------ the forest of paths
class Forest:
    """A deterministic branching graph on the sheet. Root at (0,0), growing up (negative y)."""

    def __init__(self, seed=3, layers=12, dy=250, spread=150, cap=16, width=900):
        r = np.random.default_rng(seed); self.nodes = [(0.0, 0.0)]; self.parent = [-1]; self.layer = [0]; self.kids = {0: []}; cur = [0]; self.dy = dy
        for L in range(1, layers + 1):
            nxt = []
            for n in cur:
                k = 3 if L < 3 else int(r.choice([1, 2, 2, 3])) if len(cur) < cap else int(r.choice([0, 1, 1, 2]))
                x0 = self.nodes[n][0]; w = spread * (1.7 if L < 3 else 1)
                for j in range(k):
                    x = x0 + (j - (k - 1) / 2) * w * 1.25 + r.normal() * w * .22; x = width * math.tanh(x / width)
                    i = len(self.nodes); self.nodes.append((x, -L * dy + r.normal() * dy * .13)); self.parent.append(n); self.layer.append(L); self.kids[i] = []; self.kids[n].append(i); nxt.append(i)
            cur = nxt
        self.nodes = np.array(self.nodes); self.top = cur; self.edges = {i: self._edge(self.parent[i], i) for i in range(1, len(self.nodes))}

    def _edge(self, a, b):
        (x0, y0), (x1, y1) = self.nodes[a], self.nodes[b]; m = (y0 + y1) / 2
        t = np.linspace(0, 1, 14)[:, None]; P = np.array([[x0, y0]]), np.array([[x0, m]]), np.array([[x1, m]]), np.array([[x1, y1]])
        return (1 - t) ** 3 * P[0] + 3 * (1 - t) ** 2 * t * P[1] + 3 * (1 - t) * t * t * P[2] + t ** 3 * P[3]

    def chain(self, leaf):
        out = []
        while leaf > 0: out.append(leaf); leaf = self.parent[leaf]
        return out[::-1]

    def polyline(self, leaf):
        return np.concatenate([self.edges[i] for i in self.chain(leaf)])

    def leaf_near(self, x, layer=None):
        c = [i for i in range(len(self.nodes)) if (self.layer[i] == layer if layer is not None else i in self.top)]
        return min(c, key=lambda i: abs(self.nodes[i][0] - x))

    def draw(self, f, cam, col=None, w=3.2, a=.5, grow=1.0, skip=(), dots=5.0, weight=None, dot_col=None):
        """Call inside `with f.sheet(cam)`. grow 0..1 reveals layer by layer. weight={edge: (width, colour, alpha)} overrides."""
        col = col or ((150, 156, 170) if not f.dark else (120, 145, 215)); q, s = cam.project(self.nodes); g = grow * (max(self.layer) + 1)
        for i, e in self.edges.items():
            j = self.parent[i]
            if max(q[i][1], q[j][1]) < -60 or min(q[i][1], q[j][1]) > H + 60 or i in skip or max(q[i][0], q[j][0]) < -60 or min(q[i][0], q[j][0]) > W + 60: continue
            p = clamp(g - self.layer[i] + 1)
            if p <= 0: continue
            ww, cc, aa = (weight or {}).get(i, (w, col, a)); f.ink(e, cc, ww, p, aa, wob=.8, seed=i, taper=False)
            if dots and p > .9: f.dot(*self.nodes[i], dots * (ww / w) ** .5, cc if (weight or {}).get(i) else (dot_col or col), min(1, aa * 1.4))


@lru_cache(8)
def forest(seed=3, layers=12, dy=250, spread=150, cap=16, width=900):
    return Forest(seed, layers, dy, spread, cap, width)


# ------------------------------------------------------------------ the network, as a stack of thin sheets
def stack(f, cam, x=0, y=0, n=12, w=440, d=300, z0=70, gap=44, p=1.0, runs=(), a=1.0, spread=1.0, glow=(), col=(196, 208, 236)):
    """n translucent layers. runs=[(start, seconds)]: a pulse climbs through once per run. p builds it up from the bottom,
    spread>1 pulls the layers apart, glow={layer: 0..1} lights single layers. Returns the 3D point above the top layer."""
    zs = [z0 + i * gap * spread for i in range(n)]
    with f.sheet(cam): f.fill(P_rect(x - w / 2 + 60, y - d / 2 + 50, x + w / 2 + 150, y + d / 2 + 120), (10, 12, 20), .16 * a * clamp(p * 2), 26)
    glow = dict(glow or {})
    for i, z in enumerate(zs):
        q = clamp(p * (n + 3) - i)
        if q <= 0: continue
        z = z + 160 * (1 - ease_out(q)); L = glow.get(i, 0)
        for t0, dur in runs:
            u = (f.t - t0) / dur * (n + 2) - 1; L = max(L, math.exp(-((u - i) / .95) ** 2) if -2 < u < n + 3 else 0)
        C = [(x - w / 2, y - d / 2, z), (x + w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z), (x - w / 2, y + d / 2, z)]
        f.poly3(cam, C, mixc(col, BLUE, .75 * L), (.42 + .4 * L) * a * q); f.ink3(cam, C + C[:1], mixc((92, 112, 168), BLUE, L), 2.6 + 2.6 * L, 1, a * q, wob=.25, seed=i)
        for t0, dur in runs:
            u = (f.t - t0) / dur * (n + 2) - 1
            if i - .5 <= u < i + .5: f.ball(cam, x, y, lerp(zs[0] - gap, zs[-1] + gap, clamp((u + 1) / (n + 1))), 19, BLUE, a, shadow=0)
    return x, y, zs[-1] + gap


# ------------------------------------------------------------------ writing you are not meant to read
@lru_cache(256)
def _scrawl(w, seed):
    r = np.random.default_rng(seed); out = []; x = 0
    while x < w - 24:
        L = min(float(r.uniform(38, 130)), w - x); n = max(4, int(L / 5)); t = np.linspace(0, 1, n); h = np.cumsum(r.normal(size=n)); h = h - np.linspace(h[0], h[-1], n)
        yy = 8 * np.sin(np.arange(n) * 2.1 + r.uniform(0, 6)) * r.uniform(.5, 1.1, n) - 5 * (r.random(n) < .12) * r.uniform(1, 3, n); out.append(np.c_[x + t * L, yy + .0 * h]); x += L + float(r.uniform(14, 24))
    return out


def scrawl(f, x, y, w, seed=1, p=1.0, col=INK, lw=3.0, a=1.0, k=1.0):
    """One line of illegible handwriting, w wide, written on as p goes 0..1."""
    ws = _scrawl(round(w / k), seed); tot = w / k
    for i, q in enumerate(ws):
        s = clamp((p * tot - q[0][0]) / max(q[-1][0] - q[0][0], 1))
        if s <= 0: break
        f.ink(q * k + [x, y], col, lw, s, a, wob=.3, seed=seed + i, taper=False)


def glow_path(f, pts, col, w, a=1.0, blur=18):
    """Soft light around a path (night world)."""
    pt = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, Color=rgba(col, a)); pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); f.c.drawPath(skpath(pts), pt)
