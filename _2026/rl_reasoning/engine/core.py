"""Everything a shot needs to draw: camera, paper, ink, type, maths, pages, balls, terrain, focus.

A shot is a pure function `def a1_box(f: Frame)`, registered with @shot. It draws on `f.c` (a skia canvas).
Units are "sheet units": 1 unit = 1 px of a 1080x1920 frame when the camera is at rest, origin at the centre, y down,
z towards the viewer. `with f.sheet(cam):` puts the canvas on the sheet, in true perspective.
"""
from __future__ import annotations
import hashlib, json, math, re, subprocess
from contextlib import contextmanager
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path

import numba as nb
import numpy as np
import skia

W, H = 1080, 1920
FPS = 30
ROOT = Path(__file__).parent.parent
FONTS = ROOT / "assets" / "fonts"

# ------------------------------------------------------------------ colour
INK = (24, 26, 30)
GREY = (128, 131, 134)
PALE = (186, 189, 190)
BLUE = (43, 94, 221)
ORANGE = (222, 104, 18)
RED = (208, 45, 42)
GREEN = (28, 138, 92)
WHITE = (250, 250, 246)
CREAM = (240, 233, 208)
WOOD = (104, 62, 34)
# inks on dark worlds
L_BLUE = (150, 180, 255)
L_ORANGE = (255, 178, 92)
L_RED = (255, 132, 120)
L_GREEN = (130, 222, 170)
INKS = {"blue": BLUE, "orange": ORANGE, "red": RED, "green": GREEN}
L_INKS = {"blue": L_BLUE, "orange": L_ORANGE, "red": L_RED, "green": L_GREEN}


def rgba(col, a=1.0):
    return skia.Color(int(col[0]), int(col[1]), int(col[2]), int(255 * max(0.0, min(1.0, a))))


def mixc(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


# ------------------------------------------------------------------ time
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def smooth(x):
    x = clamp(x); return x * x * (3 - 2 * x)


def ease_out(x, p=3.0):
    return 1 - (1 - clamp(x)) ** p


def ease_in(x, p=3.0):
    return clamp(x) ** p


def ease_io(x):
    x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2


def overshoot(x, k=1.6):
    x = clamp(x) - 1; return 1 + (k + 1) * x ** 3 + k * x ** 2


def lerp(a, b, t):
    return a + (b - a) * t


def ss(a, b, x):
    return smooth((x - a) / (b - a)) if a != b else float(x >= a)


@lru_cache(4096)
def _rnd(seed, n):
    return np.random.default_rng(seed).uniform(-1, 1, n)


def noise1(x, seed=0):
    """Smooth value noise in [-1,1] for scalar or array x."""
    r = _rnd(int(seed) % 100003, 1024)
    x = np.asarray(x, float); i = np.floor(x).astype(int); f = x - i; f = f * f * (3 - 2 * f)
    return r[i % 1024] * (1 - f) + r[(i + 1) % 1024] * f


# ------------------------------------------------------------------ camera
@dataclass(frozen=True)
class Cam:
    """Orbit camera. (x, y) is the point on the sheet it looks at. tilt leans the far edge of the sheet away."""
    x: float = 0.0
    y: float = 0.0
    zoom: float = 1.0
    tilt: float = 0.0
    yaw: float = 0.0
    roll: float = 0.0
    fov: float = 38.0
    cy: float = 0.0                 # shifts the picture on screen, in px (positive = down)

    @property
    def D(self):
        return H / 2 / math.tan(math.radians(self.fov / 2))

    def R(self):
        a, b, r = map(math.radians, (self.tilt, self.yaw, self.roll))
        ca, sa, cb, sb, cr, sr = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(r), math.sin(r)
        # frame: x right, y down, z AWAY from the viewer. Sheet height z is towards the viewer.
        yawm = np.array([[cb, -sb, 0], [sb, cb, 0], [0, 0, 1.]])       # yaw spins the sheet about its normal
        tiltm = np.array([[1, 0, 0], [0, ca, sa], [0, -sa, ca]])       # up on the sheet goes far
        rollm = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1.]])
        return rollm @ tiltm @ yawm

    def to_view(self, P):
        P = np.atleast_2d(np.asarray(P, float))
        if P.shape[1] == 2:
            P = np.c_[P, np.zeros(len(P))]
        Q = np.c_[P[:, 0] - self.x, P[:, 1] - self.y, -P[:, 2]]
        V = Q @ self.R().T
        V[:, 2] += self.D / self.zoom
        return V

    def project(self, P):
        """-> (N,2) screen px, (N,) scale (px per sheet unit)"""
        V = self.to_view(P)
        z = np.maximum(V[:, 2], 1.0); s = self.D / z
        return np.c_[W / 2 + V[:, 0] * s, H / 2 + self.cy + V[:, 1] * s], s

    def pt(self, x, y, z=0.0):
        p, s = self.project([[x, y, z]]); return float(p[0, 0]), float(p[0, 1]), float(s[0])

    def matrix(self, z=0.0) -> skia.Matrix:
        R, D = self.R(), self.D
        cx, cy = W / 2, H / 2 + self.cy
        t = R @ np.array([-self.x, -self.y, -z]); t[2] += D / self.zoom
        A = np.c_[R[:, 0], R[:, 1], t]
        M = np.array([[D, 0, cx], [0, D, cy], [0, 0, 1.]]) @ A
        M /= M[2, 2]
        return skia.Matrix.MakeAll(*M.ravel().tolist())

    def billboard(self, x, y, z=0.0) -> skia.Matrix:
        """Matrix that places upright, un-foreshortened drawing at a 3D point (roll kept)."""
        px, py, s = self.pt(x, y, z)
        m = skia.Matrix(); m.setTranslate(px, py); m.preScale(s, s); m.preRotate(self.roll); return m


def cam_mix(a: Cam, b: Cam, t):
    return Cam(*[lerp(getattr(a, k), getattr(b, k), t) for k in ("x", "y")],
               zoom=math.exp(lerp(math.log(a.zoom), math.log(b.zoom), t)),
               **{k: lerp(getattr(a, k), getattr(b, k), t) for k in ("tilt", "yaw", "roll", "fov", "cy")})


# ------------------------------------------------------------------ fonts
def _face(name, wght=None):
    t = skia.Typeface.MakeFromFile(str(FONTS / name))
    if t is None:
        raise FileNotFoundError(name)
    if wght:
        a = skia.FontArguments()
        VP = skia.FontArguments.VariationPosition
        a.setVariationDesignPosition(VP(VP.Coordinates([VP.Coordinate(0x77676874, float(wght))])))
        t = t.makeClone(a)
    return t


@lru_cache(None)
def face(kind):
    return {"cap": lambda: _face("Cutive-Regular.ttf"),
            "it": lambda: _face("Baskervville-Italic_wght.ttf", 470),
            "itb": lambda: _face("Baskervville-Italic_wght.ttf", 640),
            "mark": lambda: _face("JosefinSans_wght.ttf", 400)}[kind]()


@lru_cache(512)
def font(kind, size):
    f = skia.Font(face(kind), size)
    f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); f.setHinting(skia.FontHinting.kNone)
    if kind == "cap":
        f.setScaleX(0.9)
    return f


@lru_cache(8192)
def text_w(kind, size, s):
    return font(kind, size).measureText(s)


# ------------------------------------------------------------------ maths
_TEX = {}
TEXC = ROOT / "engine" / "tex" / "cache"


def svg_path(d):
    """Minimal SVG path parser: the commands MathJax emits."""
    p = skia.Path(); x = y = sx = sy = cx = cy = 0.0; prev = ""
    for cmd, args in re.findall(r"([MmLlHhVvQqTtCcSsZz])([^MmLlHhVvQqTtCcSsZz]*)", d):
        v = [float(n) for n in re.findall(r"-?\d*\.?\d+(?:e-?\d+)?", args)]; rel = cmd.islower(); C = cmd.upper()
        if C == "Z": p.close(); x, y = sx, sy; prev = C; continue
        k = {"M": 2, "L": 2, "H": 1, "V": 1, "Q": 4, "T": 2, "C": 6, "S": 4}[C]
        for i in range(0, len(v), k):
            a = v[i:i + k]; ox, oy = (x, y) if rel else (0, 0)
            if C == "M" and i == 0: x, y = a[0] + ox, a[1] + oy; sx, sy = x, y; p.moveTo(x, y)
            elif C in "ML": x, y = a[0] + ox, a[1] + oy; p.lineTo(x, y)
            elif C == "H": x = a[0] + ox; p.lineTo(x, y)
            elif C == "V": y = a[0] + oy; p.lineTo(x, y)
            elif C == "Q": cx, cy = a[0] + ox, a[1] + oy; x, y = a[2] + ox, a[3] + oy; p.quadTo(cx, cy, x, y)
            elif C == "T":
                cx, cy = (2 * x - cx, 2 * y - cy) if prev in "QT" else (x, y); x, y = a[0] + ox, a[1] + oy; p.quadTo(cx, cy, x, y)
            elif C == "C": c1 = (a[0] + ox, a[1] + oy); cx, cy = a[2] + ox, a[3] + oy; x, y = a[4] + ox, a[5] + oy; p.cubicTo(*c1, cx, cy, x, y)
            elif C == "S":
                c1 = (2 * x - cx, 2 * y - cy) if prev in "CS" else (x, y); cx, cy = a[0] + ox, a[1] + oy; x, y = a[2] + ox, a[3] + oy; p.cubicTo(*c1, cx, cy, x, y)
            prev = C
    return p


def tex_glyphs(tex):
    if tex in _TEX:
        return _TEX[tex]
    TEXC.mkdir(parents=True, exist_ok=True)
    p = TEXC / (hashlib.md5(tex.encode()).hexdigest() + ".json")
    if not p.exists():
        r = subprocess.run(["node", str(ROOT / "engine/tex/tex.js")], input=json.dumps([tex]), capture_output=True, text=True, check=True)
        tmp = p.with_suffix(f".{np.random.randint(1e9)}"); tmp.write_text(json.dumps(json.loads(r.stdout)[0])); tmp.replace(p)
    out = []
    for g in json.loads(p.read_text()):
        path = svg_path(g["d"])
        a, b, c, d, e, f = g["m"]
        m = skia.Matrix.MakeAll(a, c, e, b, d, f, 0, 0, 1)
        q = skia.Path(); path.transform(m, q)
        out.append((q, q.computeTightBounds(), g["part"]))
    out.sort(key=lambda g: g[1].centerX())
    _TEX[tex] = out
    return out


def tex_box(tex, size=60):
    g = tex_glyphs(tex); k = size / 1000
    return min(b.left() for _, b, _ in g) * k, min(b.top() for _, b, _ in g) * k, max(b.right() for _, b, _ in g) * k, max(b.bottom() for _, b, _ in g) * k


def tex_part_box(tex, part, size=60):
    g = [b for _, b, p in tex_glyphs(tex) if p == part]; k = size / 1000; x0, _, x1, _ = tex_box(tex, size); mid = (x0 + x1) / 2
    return min(b.left() for b in g) * k - mid, min(b.top() for b in g) * k, max(b.right() for b in g) * k - mid, max(b.bottom() for b in g) * k


# ------------------------------------------------------------------ paths (all return Nx2 arrays)
def P_line(x0, y0, x1, y1, n=24):
    t = np.linspace(0, 1, n)[:, None]; return np.array([[x0, y0]]) * (1 - t) + np.array([[x1, y1]]) * t


def P_arc(cx, cy, r, a0=0, a1=360, n=64, ry=None):
    a = np.radians(np.linspace(a0, a1, n)); return np.c_[cx + r * np.cos(a), cy + (ry or r) * np.sin(a)]


def P_poly(pts, n_per=16, close=False):
    pts = list(pts) + ([pts[0]] if close else [])
    return np.concatenate([P_line(*a, *b, n_per) for a, b in zip(pts, pts[1:])])


def P_rect(x0, y0, x1, y1, n=20):
    return P_poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], n, True)


def P_curve(pts, n=20):
    """Catmull-Rom through points."""
    p = np.asarray(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(p[-2][None]); return np.concatenate(out)


def P_fn(fn, x0, x1, n=120):
    x = np.linspace(x0, x1, n); return np.c_[x, fn(x)]


def arclen(p):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]; return d


def along(p, u):
    """Point at fraction u of arc length."""
    d = arclen(p); s = clamp(u) * d[-1]; return np.array([np.interp(s, d, p[:, k]) for k in range(p.shape[1])])


def trim(p, u0=0.0, u1=1.0):
    d = arclen(p); L = d[-1]
    if L == 0 or u1 <= u0:
        return p[:1]
    a, b = u0 * L, u1 * L; keep = (d > a) & (d < b)
    ends = lambda s: np.array([[np.interp(s, d, p[:, k]) for k in range(p.shape[1])]])
    return np.vstack([ends(a), p[keep], ends(b)])


def skpath(p, close=False):
    path = skia.Path(); path.addPoly([skia.Point(float(x), float(y)) for x, y in p[:, :2]], close); return path


# ------------------------------------------------------------------ terrain
@nb.njit(cache=True, fastmath=True)
def _raymarch(buf, S, step, hm, tint, x0, y0, dx, dy, zmin, zmax, R, camx, camy, dist, D, cx, cy,
              lx, ly, lz, shade_k, ao_k, ao, grid, grid_a, gr, gg, gb, edge, solid, br, bg_, bb, haze):
    """Marches a height map and composites it straight into the RGBA buffer. Works on a coarse grid of `step` px, then upsamples."""
    HH, WW = buf.shape[0], buf.shape[1]
    h2, w2 = HH // step + 2, WW // step + 2
    out = np.zeros((h2, w2, 5), np.float32)          # shade, tr, tg, tb, ta
    cov = np.zeros((h2, w2), np.float32)
    ny, nx = hm.shape
    ox = -dist * R[2, 0]; oy = -dist * R[2, 1]; oz = dist * R[2, 2]
    for j in range(h2):
        for i in range(w2):
            sx = (i * step) / S; sy = (j * step) / S
            vx = (sx - cx) / D; vy = (sy - cy) / D
            # view -> sheet: R^T * v ; sheet z = -(view-ish z)
            ddx = R[0, 0] * vx + R[1, 0] * vy + R[2, 0]
            ddy = R[0, 1] * vx + R[1, 1] * vy + R[2, 1]
            ddz = -(R[0, 2] * vx + R[1, 2] * vy + R[2, 2])
            if ddz > -1e-4:
                continue
            t0 = (zmax - oz) / ddz; t1 = (zmin - oz) / ddz
            if t1 <= 0:
                continue
            if t0 < 0: t0 = 0.0
            n = 26
            dt = (t1 - t0) / n
            t = t0; hit = False; pt = t0; pd = 1e9
            hz = 0.0; u = 0.0; v = 0.0
            for k in range(n + 1):
                X = camx + ox + ddx * t; Y = camy + oy + ddy * t; Z = oz + ddz * t
                u = (X - x0) / dx; v = (Y - y0) / dy
                if u >= 0 and v >= 0 and u < nx - 1.001 and v < ny - 1.001:
                    iu = int(u); iv = int(v); fu = u - iu; fv = v - iv
                    hz = (hm[iv, iu] * (1 - fu) + hm[iv, iu + 1] * fu) * (1 - fv) + (hm[iv + 1, iu] * (1 - fu) + hm[iv + 1, iu + 1] * fu) * fv
                else:
                    hz = 0.0
                d = Z - hz
                if d <= 0:
                    if pd < 1e8:
                        tt = pt + (t - pt) * pd / (pd - d)
                    else:
                        tt = t
                    X = camx + ox + ddx * tt; Y = camy + oy + ddy * tt
                    u = (X - x0) / dx; v = (Y - y0) / dy
                    hit = True; t = tt
                    break
                pt = t; pd = d; t += dt
            if not hit:
                t = t1; X = camx + ox + ddx * t; Y = camy + oy + ddy * t; u = (X - x0) / dx; v = (Y - y0) / dy
            if not (u >= 1 and v >= 1 and u < nx - 2.001 and v < ny - 2.001):
                continue
            iu = int(u); iv = int(v); fu = u - iu; fv = v - iv
            w00 = (1 - fu) * (1 - fv); w10 = fu * (1 - fv); w01 = (1 - fu) * fv; w11 = fu * fv
            gx = (hm[iv, iu + 1] - hm[iv, iu - 1]) * w00 + (hm[iv, iu + 2] - hm[iv, iu]) * w10 + (hm[iv + 1, iu + 1] - hm[iv + 1, iu - 1]) * w01 + (hm[iv + 1, iu + 2] - hm[iv + 1, iu]) * w11
            gy = (hm[iv + 1, iu] - hm[iv - 1, iu]) * w00 + (hm[iv + 1, iu + 1] - hm[iv - 1, iu + 1]) * w10 + (hm[iv + 2, iu] - hm[iv, iu]) * w01 + (hm[iv + 2, iu + 1] - hm[iv, iu + 1]) * w11
            gx /= 2 * dx; gy /= 2 * dy
            nl = 1.0 / math.sqrt(gx * gx + gy * gy + 1)
            diff = (-gx * lx - gy * ly + lz) * nl / lz
            occ = ao[iv, iu] * w00 + ao[iv, iu + 1] * w10 + ao[iv + 1, iu] * w01 + ao[iv + 1, iu + 1] * w11
            sh = 1 + shade_k * (diff - 1) - ao_k * occ
            if sh < 0.25: sh = 0.25
            if sh > 1.35: sh = 1.35
            tr = tint[iv, iu, 0] * w00 + tint[iv, iu + 1, 0] * w10 + tint[iv + 1, iu, 0] * w01 + tint[iv + 1, iu + 1, 0] * w11
            tg = tint[iv, iu, 1] * w00 + tint[iv, iu + 1, 1] * w10 + tint[iv + 1, iu, 1] * w01 + tint[iv + 1, iu + 1, 1] * w11
            tb = tint[iv, iu, 2] * w00 + tint[iv, iu + 1, 2] * w10 + tint[iv + 1, iu, 2] * w01 + tint[iv + 1, iu + 1, 2] * w11
            ta = tint[iv, iu, 3] * w00 + tint[iv, iu + 1, 3] * w10 + tint[iv + 1, iu, 3] * w01 + tint[iv + 1, iu + 1, 3] * w11
            if grid > 0:
                foot = 1.0 * t / D * 1.15
                a = X / grid; a = abs(a - math.floor(a + 0.5)) * grid
                b = Y / grid; b = abs(b - math.floor(b + 0.5)) * grid
                ga = max(1 - a / foot, 1 - b / foot)
                fade = grid / (foot * 9); fade = fade if fade < 1 else 1.0
                if ga > 0:
                    ga *= grid_a * fade
                    na = ta + ga * (1 - ta)
                    if na > 1e-5:
                        tr = (tr * ta * (1 - ga) + gr * ga) / (ta * (1 - ga) + ga + 1e-9)
                        tg = (tg * ta * (1 - ga) + gg * ga) / (ta * (1 - ga) + ga + 1e-9)
                        tb = (tb * ta * (1 - ga) + gb * ga) / (ta * (1 - ga) + ga + 1e-9)
                        ta = na
            c = 1.0
            if edge > 0:
                e = min(min(u, nx - 1 - u) / nx, min(v, ny - 1 - v) / ny) / edge
                c = e if e < 1 else 1.0
                c = c * c * (3 - 2 * c)
            if haze > 0:
                hzf = math.exp(-max(0.0, t / dist - 1.0) * haze); c *= hzf
            out[j, i, 0] = sh; out[j, i, 1] = tr; out[j, i, 2] = tg; out[j, i, 3] = tb; out[j, i, 4] = ta
            cov[j, i] = c
    inv = 1.0 / step
    for y in range(HH):
        v = y * inv; j = int(v); fv = v - j
        for x in range(WW):
            u = x * inv; i = int(u); fu = u - i
            w00 = (1 - fu) * (1 - fv); w10 = fu * (1 - fv); w01 = (1 - fu) * fv; w11 = fu * fv
            c = cov[j, i] * w00 + cov[j, i + 1] * w10 + cov[j + 1, i] * w01 + cov[j + 1, i + 1] * w11
            if c <= 0.002: continue
            sh = out[j, i, 0] * w00 + out[j, i + 1, 0] * w10 + out[j + 1, i, 0] * w01 + out[j + 1, i + 1, 0] * w11
            ta = out[j, i, 4] * w00 + out[j, i + 1, 4] * w10 + out[j + 1, i, 4] * w01 + out[j + 1, i + 1, 4] * w11
            r0 = buf[y, x, 0]; g0 = buf[y, x, 1]; b0 = buf[y, x, 2]
            r = r0 * (1 - solid) + br * solid; g = g0 * (1 - solid) + bg_ * solid; b = b0 * (1 - solid) + bb * solid
            if ta > 0.002:
                q = 1.0 / (w00 + w10 + w01 + w11)
                tr = (out[j, i, 1] * w00 + out[j, i + 1, 1] * w10 + out[j + 1, i, 1] * w01 + out[j + 1, i + 1, 1] * w11) * q
                tg = (out[j, i, 2] * w00 + out[j, i + 1, 2] * w10 + out[j + 1, i, 2] * w01 + out[j + 1, i + 1, 2] * w11) * q
                tb = (out[j, i, 3] * w00 + out[j, i + 1, 3] * w10 + out[j + 1, i, 3] * w01 + out[j + 1, i + 1, 3] * w11) * q
                r = r * (1 - ta) + tr * ta; g = g * (1 - ta) + tg * ta; b = b * (1 - ta) + tb * ta
            r = r * sh; g = g * sh; b = b * sh
            r = r0 + (r - r0) * c; g = g0 + (g - g0) * c; b = b0 + (b - b0) * c
            q = 0.06711056 * x + 0.00583715 * y; q = q - math.floor(q); q = 52.9829189 * q; q = q - math.floor(q)   # dither, so dark gradients don't band
            r += q; g += q; b += q
            buf[y, x, 0] = 255 if r > 255 else (0 if r < 0 else int(r))
            buf[y, x, 1] = 255 if g > 255 else (0 if g < 0 else int(g))
            buf[y, x, 2] = 255 if b > 255 else (0 if b < 0 else int(b))


@nb.njit(cache=True, fastmath=True)
def _box_blur(a, r):
    ny, nx = a.shape; b = np.empty_like(a); o = np.empty_like(a); k = 1.0 / (2 * r + 1)
    for y in range(ny):
        s = 0.0
        for x in range(-r, r + 1): s += a[y, min(max(x, 0), nx - 1)]
        for x in range(nx):
            b[y, x] = s * k; s += a[y, min(x + r + 1, nx - 1)] - a[y, max(x - r, 0)]
    for x in range(nx):
        s = 0.0
        for y in range(-r, r + 1): s += b[min(max(y, 0), ny - 1), x]
        for y in range(ny):
            o[y, x] = s * k; s += b[min(y + r + 1, ny - 1), x] - b[max(y - r, 0), x]
    return o


# ------------------------------------------------------------------ backgrounds
@lru_cache(8)
def background(world, S):
    w, h = int(W * S), int(H * S)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); x = x / w - .5; y = y / h - .5
    rng = np.random.default_rng(7)

    def cloud(cells):
        g = rng.normal(size=(cells * 2 + 3, cells + 3)).astype(np.float32)
        im = skia.Image.fromarray(np.dstack([(g * 40 + 128).clip(0, 255).astype(np.uint8)] * 3 + [np.full(g.shape, 255, np.uint8)]))
        return im.resize(w, h, skia.SamplingOptions(skia.CubicResampler.Mitchell())).toarray()[..., 0].astype(np.float32) / 128 - 1
    if world == "paper":
        r = np.sqrt((x * 1.25) ** 2 + (y * .95) ** 2)
        v = 1 - .135 * np.clip((r - .12) / .62, 0, 1) ** 1.7
        base = np.array([245, 246, 243], np.float32)
        img = base * v[..., None] * (1 + .006 * cloud(5) + .0035 * cloud(40) + .0035 * rng.normal(size=(h, w)))[..., None]
        img[..., 2] *= 1 - .006 * np.clip(r * 2, 0, 1)
    elif world == "night":
        r = np.sqrt((x * 1.1) ** 2 + ((y - .1) * .9) ** 2)
        a, b = np.array([30, 66, 170], np.float32), np.array([5, 14, 52], np.float32)
        t = np.clip(r / .72, 0, 1) ** 1.2; t = np.maximum(t, np.clip((-y - .18) / .32, 0, 1) * .92)
        img = (a * (1 - t[..., None]) + b * t[..., None]) * (1 + .02 * cloud(4))[..., None]
    elif world == "ochre":
        r = np.sqrt((x * 1.2) ** 2 + (y * .95) ** 2)
        a, b = np.array([206, 163, 82], np.float32), np.array([164, 112, 34], np.float32)
        t = np.clip(r / .62, 0, 1) ** 1.4
        img = (a * (1 - t[..., None]) + b * t[..., None]) * (1 + .02 * cloud(4) + .006 * rng.normal(size=(h, w)))[..., None]
    else:  # archive: near black, for photographs
        r = np.sqrt(x ** 2 + y ** 2); img = np.array([26, 27, 30], np.float32) * (1 - .6 * np.clip(r / .7, 0, 1))[..., None]
    out = np.empty((h, w, 4), np.uint8); out[..., :3] = np.clip(img, 0, 255); out[..., 3] = 255
    return out


@lru_cache(6)
def load_image(path):
    im = skia.Image.open(str(path)); assert im, path
    return im.convert(alphaType=skia.kPremul_AlphaType) if im.alphaType() != skia.kPremul_AlphaType else im


LIN = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)


@lru_cache(5)
def mip_image(path):
    return load_image(path).withDefaultMipmaps()


# ------------------------------------------------------------------ frame
class Frame:
    """One frame of one shot. `t` is seconds since the shot began (may run slightly outside [0, dur] during transitions)."""

    def __init__(self, timed, t, scale=1.0, manifest=None):
        self.s, self.t, self.S = timed, t, scale
        self.w, self.h = int(W * scale), int(H * scale)
        self.world = timed.shot.world.value
        self.buf = background(self.world, scale).copy()
        self.surface = skia.Surface(self.buf, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
        self.c = self.surface.getCanvas(); self.c.scale(scale, scale)
        self.manifest = manifest or {}
        self.seed = int(hashlib.md5(timed.shot.id.encode()).hexdigest()[:6], 16)
        self.dark = self.world != "paper"
        self.credit_text = None
        self.after = []                 # drawn above focus blur

    # ---- time
    @property
    def dur(self): return self.s.duration

    def cue(self, word, beat=None, nth=0): return self.s.cue(word, beat, nth)

    def at(self, beat): return self.s.at(beat)

    def until(self, beat): return self.s.until(beat)

    def p(self, t0, d=0.6, ease=ease_out):
        """Progress 0..1 starting at shot second t0, lasting d."""
        return ease((self.t - t0) / d)

    def on(self, word, d=0.6, beat=None, nth=0, ease=ease_out, lead=0.1):
        """Progress starting as `word` is spoken."""
        return ease((self.t - self.cue(word, beat, nth) + lead) / d)

    def between(self, t0, t1, fade=0.3):
        """1 while t0<t<t1, with soft edges."""
        return min(ss(t0, t0 + fade, self.t), 1 - ss(t1 - fade, t1, self.t))

    # ---- camera
    def cam(self, *keys, drift=1.0, ease=ease_io):
        """keys: (time, Cam) ... Interpolates, then adds the slow hand-held drift that never stops."""
        t = self.t
        if len(keys) == 1:
            c = keys[0][1] if isinstance(keys[0], tuple) else keys[0]
        else:
            c = keys[0][1]
            for (ta, a), (tb, b) in zip(keys, keys[1:]):
                if t >= ta:
                    c = cam_mix(a, b, ease((t - ta) / max(tb - ta, 1e-6)))
        n = lambda k, sp: float(noise1(t * sp + 11.3 * k, self.seed + k))
        return replace(c, x=c.x + 9 * drift * n(1, .32) / c.zoom, y=c.y + 11 * drift * n(2, .29) / c.zoom,
                       roll=c.roll + .55 * drift * n(3, .22), yaw=c.yaw + .7 * drift * n(4, .2) * (c.tilt > 3),
                       tilt=c.tilt + .8 * drift * n(5, .25) * (c.tilt > 3), zoom=c.zoom * (1 + .012 * drift * n(6, .25)))

    @contextmanager
    def sheet(self, cam, z=0.0):
        self.c.save(); self.c.concat(cam.matrix(z))
        try: yield self.c
        finally: self.c.restore()

    @contextmanager
    def upright(self, cam, x, y, z=0.0):
        """Draw facing the viewer at a 3D point; local origin is that point."""
        self.c.save(); self.c.concat(cam.billboard(x, y, z))
        try: yield self.c
        finally: self.c.restore()

    @contextmanager
    def fade(self, a):
        """Everything drawn inside is multiplied by opacity a. Check `if a > 0` yourself if drawing is expensive."""
        self.c.saveLayerAlpha(None, int(255 * clamp(a)))
        try: yield
        finally: self.c.restore()

    # ---- ink
    def ink3(self, cam, P3, col=None, w=4.0, p=1.0, a=1.0, wob=.8, seed=0, u0=0.0):
        """Stroke along 3D points (Nx3, z up from the sheet). Drawn in screen space, thicker when closer."""
        q, s = cam.project(np.asarray(P3, float))
        if len(q) == 2: q = P_line(*q[0], *q[1], 12)
        self.ink(q, col, w * float(s.mean()), p, a, wob, seed, u0)

    def poly3(self, cam, P3, col, a=1.0, blur=0.0):
        q, _ = cam.project(np.asarray(P3, float)); self.fill(q, col, a, blur)

    def ink(self, pts, col=None, w=4.0, p=1.0, a=1.0, wob=1.0, seed=0, u0=0.0, dash=None, taper=True):
        """Hand-drawn stroke along Nx2 pts; p in 0..1 draws it on. dash=(on, off) in units."""
        if p <= 0 or a <= 0: return
        col = col or (WHITE if self.dark else INK)
        pts = np.asarray(pts, float)
        L = arclen(pts)[-1]
        if L < 1e-6: return
        n = int(clamp(L / 9, 6, 400)); full = np.linspace(0, L, n); d = arclen(pts)
        q = np.c_[np.interp(full, d, pts[:, 0]), np.interp(full, d, pts[:, 1])]
        boil = int(self.t * 5) * 17
        amp = wob * min(2.2, .35 + L / 500)
        q[:, 0] += amp * (noise1(full / 95, seed + 3) + .22 * noise1(full / 40, seed + boil))
        q[:, 1] += amp * (noise1(full / 95, seed + 4) + .22 * noise1(full / 40, seed + boil + 1))
        ww = w * (1 + .16 * noise1(full / 60, seed + 5))
        if taper:
            ww = ww * np.minimum(1, .55 + full / (6 * w)) * np.minimum(1, .55 + (L - full) / (6 * w))
        a0, a1 = u0 * L, p * L
        if dash:
            on, off = dash; s = a0
            while s < a1:
                self._ribbon(q, full, ww, s, min(s + on, a1), col, a); s += on + off
        else:
            self._ribbon(q, full, ww, a0, a1, col, a)

    def _ribbon(self, q, full, ww, a, b, col, alpha):
        if b - a < .3: return
        k = (full > a) & (full < b)
        s = np.r_[a, full[k], b]
        x, y, w = np.interp(s, full, q[:, 0]), np.interp(s, full, q[:, 1]), np.interp(s, full, ww) / 2
        tx, ty = np.gradient(x), np.gradient(y); m = np.hypot(tx, ty) + 1e-9; nx, ny = -ty / m * w, tx / m * w
        poly = np.r_[np.c_[x + nx, y + ny], np.c_[x - nx, y - ny][::-1]]
        path = skpath(poly, True); cc = skia.PathDirection.kCCW; path.addCircle(x[0], y[0], w[0], cc); path.addCircle(x[-1], y[-1], w[-1], cc)      # same way round as poly, or the overlap cancels to a hole
        path.setFillType(skia.PathFillType.kWinding)
        self.c.drawPath(path, skia.Paint(AntiAlias=True, Color=rgba(col, alpha)))

    def arrow(self, x0, y0, x1, y1, col=None, w=4.0, p=1.0, head=20, a=1.0, bend=0.0, seed=0, dash=None):
        if p <= 0: return
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2; dx, dy = x1 - x0, y1 - y0
        pts = P_curve([(x0, y0), (mx - dy * bend, my + dx * bend), (x1, y1)], 24) if bend else P_line(x0, y0, x1, y1)
        self.ink(pts, col, w, p, a, seed=seed, dash=dash, wob=.7)
        e, b = along(pts, p), along(pts, max(0, p - .04)); ang = math.atan2(e[1] - b[1], e[0] - b[0]); h = head * min(1, p * 4)
        for s in (1, -1):
            self.ink(P_line(e[0], e[1], e[0] - h * math.cos(ang + s * .45), e[1] - h * math.sin(ang + s * .45), 8), col, w, 1, a, wob=.3, seed=seed + s, taper=False)

    def strike(self, x0, y0, x1, y1, p, w=6, col=None, a=1.0):
        self.ink(P_line(x0, y0, x1, y1), col or (L_RED if self.dark else RED), w, p, a, wob=1.4, seed=91)

    def cross(self, x, y, r, p, w=6, col=None):
        self.ink(P_line(x - r, y - r, x + r, y + r), col or RED, w, clamp(p * 2), seed=5); self.ink(P_line(x + r, y - r, x - r, y + r), col or RED, w, clamp(p * 2 - 1), seed=6)

    def tick(self, x, y, r, p, w=6, col=None):
        self.ink(P_poly([(x - r, y), (x - r * .25, y + r * .75), (x + r * 1.1, y - r * .9)], 10), col or GREEN, w, p, seed=8)

    def dot(self, x, y, r, col=None, a=1.0):
        if r > 0 and a > 0: self.c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color=rgba(col or BLUE, a)))

    def ring(self, x, y, r, col, w=10, a=1.0, blur=6.0):
        """Soft pulse ring on the sheet."""
        if a <= 0 or r <= 0: return
        pt = skia.Paint(AntiAlias=True, Color=rgba(col, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w)
        if blur: pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        self.c.drawCircle(x, y, r, pt)

    def pulse(self, x, y, t0, r0=20, r1=800, d=1.5, col=None, w=22, a=.5):
        """A ring that starts at shot second t0 and runs outward once: the film's 'something landed' gesture."""
        u = (self.t - t0) / d
        if 0 < u < 1:
            e = ease_out(u, 2.2); self.ring(x, y, r0 + (r1 - r0) * e, col or (L_BLUE if self.dark else BLUE), w * (1 - u) + 3, a * (1 - u), 10)

    def fill(self, pts, col, a=1.0, blur=0.0):
        pt = skia.Paint(AntiAlias=True, Color=rgba(col, a))
        if blur: pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        self.c.drawPath(skpath(np.asarray(pts, float), True), pt)

    # ---- type
    def text(self, s, x, y, size=54, col=None, kind="it", align="c", p=1.0, a=1.0, halo=0.0):
        """One line of type. p<1 writes it on, left to right with a soft edge. y is the baseline."""
        if p <= 0 or a <= 0 or not s: return 0
        col = col or (WHITE if self.dark else INK)
        w = text_w(kind, size, s); x0 = x - (w / 2 if align == "c" else w if align == "r" else 0); f = font(kind, size)
        blob = skia.TextBlob.MakeFromString(s, f)
        if halo:
            hp = skia.Paint(AntiAlias=True, Color=rgba((0, 0, 0) if self.dark else (244, 245, 242), halo), Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=size * .35)
            hp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, size * .16)); self.c.drawTextBlob(blob, x0, y, hp)
        pt = skia.Paint(AntiAlias=True, Color=rgba(col, a))
        if p < 1:
            e = size * 1.2; edge = x0 + (w + e) * p
            pt.setShader(skia.GradientShader.MakeLinear([skia.Point(edge - e, 0), skia.Point(edge, 0)], [rgba(col, a), rgba(col, 0)]))
        self.c.drawTextBlob(blob, x0, y, pt)
        return w

    def typed(self, s, x, y, size=44, col=None, n=None, a=1.0, align="l", kind="cap", cursor=False):
        """Typewriter text: shows the first n characters."""
        n = len(s) if n is None else int(clamp(n, 0, len(s)))
        x0 = x - (text_w(kind, size, s) / 2 if align == "c" else 0)
        if n > 0: self.text(s[:n], x0, y, size, col, kind, "l", 1, a)
        if cursor and (self.t * 1.8) % 1 < .55:
            cx = x0 + text_w(kind, size, s[:n]) + 4
            self.c.drawRect(skia.Rect(cx, y - size * .72, cx + size * .5, y + size * .12), skia.Paint(Color=rgba(cursor if isinstance(cursor, tuple) else BLUE, .85 * a)))
        return x0 + text_w(kind, size, s[:n])

    def math(self, tex, x, y, size=60, col=None, p=1.0, a=1.0, parts=None, cols=None, align="c"):
        """TeX in Computer Modern. Tag pieces with \\class{name}{...}; parts={name: progress}, cols={name: colour}. y is the baseline."""
        g = tex_glyphs(tex); k = size / 1000; col = col or (WHITE if self.dark else INK)
        x0, _, x1, _ = tex_box(tex, size)
        off = {"c": x - (x0 + x1) / 2, "l": x - x0, "r": x - x1}[align]
        groups = {}
        for i, (_, _, part) in enumerate(g): groups.setdefault(part, []).append(i)
        self.c.save(); self.c.translate(off, y); self.c.scale(k, k)
        for part, idx in groups.items():
            pp = (parts or {}).get(part, p); cc = (cols or {}).get(part, col); n = len(idx)
            if pp <= 0: continue
            for j, i in enumerate(idx):
                al = clamp(pp * (n + 2) - j) if pp < 1 else 1
                if al > 0: self.c.drawPath(g[i][0], skia.Paint(AntiAlias=True, Color=rgba(cc, a * al)))
        self.c.restore()

    def brace(self, x0, x1, y, col, label="", p=1.0, size=38, up=False, a=1.0):
        """Thin line under (or over) part of a formula, with an italic label."""
        if p <= 0: return
        d = -1 if up else 1
        self.ink(P_line(x0, y, x1, y), col, 2.6, p, a * .8, wob=.5, seed=int(x0) + 7)
        if label: self.text(label, (x0 + x1) / 2, y + d * (size * 1.05 if not up else size * .45), size, col, p=clamp(p * 1.5 - .5), a=a)

    # ---- solids
    def ball(self, cam, x, y, z, r, col=BLUE, a=1.0, shadow=.3, sh_scale=1.0):
        """A shaded sphere resting at height z (centre), with a soft shadow on the sheet."""
        if a <= 0 or r <= 0: return
        if shadow:
            off = (z + r * .15) * .75
            with self.sheet(cam):
                pt = skia.Paint(AntiAlias=True, Color=rgba((10, 12, 20), shadow * a)); pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(2, r * .14 + z * .06)))
                self.c.drawOval(skia.Rect.MakeXYWH(x + off - r * sh_scale, y + off * .8 - r * sh_scale, 2 * r * sh_scale, 2 * r * sh_scale), pt)
        px, py, s = cam.pt(x, y, z); R = r * s
        hi, lo = mixc(col, (255, 255, 255), .42), mixc(col, (0, 0, 20), .38)
        sh = skia.GradientShader.MakeTwoPointConical(skia.Point(px - R * .35, py - R * .42), R * .05, skia.Point(px, py), R * 1.02, [rgba(hi, a), rgba(col, a), rgba(lo, a)], [0, .45, 1])
        self.c.drawCircle(px, py, R, skia.Paint(AntiAlias=True, Shader=sh))

    def box(self, cam, x0, y0, x1, y1, z0, z1, col, a=1.0, top=None, shadow=.25, edge=None):
        """An upright block on the sheet (a bar, a card, a board)."""
        if a <= 0: return
        if shadow:
            d = z0 * .8 + (z1 - z0) * .55; b = 5 + z0 * .12 + (z1 - z0) * .05
            with self.sheet(cam):
                pt = skia.Paint(AntiAlias=True, Color=rgba((10, 12, 20), shadow * a)); pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, b))
                self.c.drawPath(skpath(np.array([[x0, y0], [x1, y0], [x1 + d, y0 + d * .7], [x1 + d, y1 + d * .7], [x0 + d, y1 + d * .7], [x0, y1]]), True), pt)
        C = np.array([[x, y, z] for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], float)
        q, _ = cam.project(C); V = cam.to_view(C)
        faces = [((0, 1, 5, 4), .72), ((1, 2, 6, 5), .62), ((2, 3, 7, 6), .84), ((3, 0, 4, 7), .9), ((4, 5, 6, 7), 1.0)]
        for idx, sh in faces:
            pts = q[list(idx)]; area = sum(pts[i][0] * pts[(i + 1) % 4][1] - pts[(i + 1) % 4][0] * pts[i][1] for i in range(4))
            if area <= 0 and idx != (4, 5, 6, 7): continue
            c = top if (top and sh == 1.0) else mixc((0, 0, 14), col, sh)
            pt = skia.Paint(AntiAlias=True, Color=rgba(c, a)); self.c.drawPath(skpath(pts, True), pt)
            if edge: self.c.drawPath(skpath(pts, True), skia.Paint(AntiAlias=True, Color=rgba(edge, a * .7), Style=skia.Paint.kStroke_Style, StrokeWidth=1.6))

    @contextmanager
    def card(self, cam, x, y, w, h, z=0.0, rot=0.0, col=(252, 252, 249), a=1.0, shadow=.3, thick=5):
        """A sheet of paper lying (or floating at height z) on the page. Inside, draw in card units, origin at its centre."""
        c = self.c
        with self.sheet(cam):
            if shadow:
                d = 6 + z * .8
                c.save(); c.translate(x + d, y + d * .8); c.rotate(rot)
                pt = skia.Paint(AntiAlias=True, Color=rgba((10, 12, 20), shadow * a)); pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6 + z * .14))
                c.drawRect(skia.Rect(-w / 2, -h / 2, w / 2, h / 2), pt); c.restore()
        c.save(); c.concat(cam.matrix(z)); c.translate(x, y); c.rotate(rot)
        if thick: c.drawRect(skia.Rect(-w / 2, -h / 2 + thick, w / 2, h / 2 + thick), skia.Paint(AntiAlias=True, Color=rgba(mixc(col, (0, 0, 0), .24), a)))
        c.drawRect(skia.Rect(-w / 2, -h / 2, w / 2, h / 2), skia.Paint(AntiAlias=True, Color=rgba(col, a)))
        try: yield c
        finally: c.restore()

    # ---- archive
    def artifact(self, key):
        return self.manifest[key]

    def page(self, cam, key, x=0, y=0, w=900, rot=0.0, z=0.0, hl=None, a=1.0, hl_col=(255, 158, 40), credit=True, shadow=.35, tint=(250, 243, 220)):
        """A real page from the manifest lying on the sheet. hl = {highlight_name: progress}."""
        m = self.manifest[key]; pw, ph = m["size"]; k = w / pw; h = ph * k; c = self.c
        img = mip_image(ROOT / m["path"])
        with self.card(cam, x, y, w, h, z, rot, tint, a, shadow):
            pt = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kMultiply); pt.setAlphaf(clamp(a))
            c.drawImageRect(img, skia.Rect(-w / 2, -h / 2, w / 2, h / 2), LIN, pt)
            for name, p in (hl or {}).items():
                boxes = m["highlights"][name]; tot = sum(b[2] - b[0] for b in boxes); done = clamp(p) * tot
                for i, (bx0, by0, bx1, by1) in enumerate(boxes):
                    if done <= 0: break
                    L = bx1 - bx0; q = min(1, done / L); done -= L; pad = (by1 - by0) * .12
                    X0, X1, Y0, Y1 = [v * k for v in (bx0 - 6, bx0 - 6 + (L + 12) * q, by0 - pad, by1 + pad)]
                    j = lambda s: float(noise1(i * 3.1 + s, 77)) * 2.5
                    poly = np.array([[X0 + j(1), Y0 + j(2)], [X1 + j(3), Y0 + j(4)], [X1 + j(5), Y1 + j(6)], [X0 + j(7), Y1 + j(8)]]) + [-w / 2, -h / 2]
                    c.drawPath(skpath(poly, True), skia.Paint(AntiAlias=True, Color=rgba(hl_col, .72 * a), BlendMode=skia.BlendMode.kMultiply))
        if credit and a > .3: self.credit(m["provenance"]["credit"])
        return k

    def page_xy(self, key, bx, by, x=0, y=0, w=900, rot=0.0):
        """Sheet position of a pixel on a page placed with page(...). Use it to aim the camera."""
        pw, ph = self.manifest[key]["size"]; k = w / pw; h = ph * k; u, v = bx * k - w / 2, by * k - h / 2; r = math.radians(rot)
        return x + u * math.cos(r) - v * math.sin(r), y + u * math.sin(r) + v * math.cos(r)

    def photo(self, path, focus=(.5, .4), zoom=(1.05, 1.16), a=1.0, tint=None, credit=None, dim=.0):
        """Full-bleed archival photograph with a slow push-in."""
        img = mip_image(ROOT / path); iw, ih = img.width(), img.height(); u = smooth(self.t / max(self.dur, .1))
        k = max(W / iw, H / ih) * lerp(zoom[0], zoom[1], u); w, h = iw * k, ih * k
        x = clamp(W / 2 - focus[0] * w, W - w, 0); y = clamp(H * .42 - focus[1] * h, H - h, 0)
        pt = skia.Paint(AntiAlias=True); pt.setAlphaf(a)
        self.c.drawImageRect(img, skia.Rect.MakeXYWH(x, y, w, h), LIN, pt)
        g = skia.GradientShader.MakeLinear([skia.Point(0, H * .5), skia.Point(0, H)], [rgba((0, 0, 0), dim), rgba((8, 8, 10), .88)])
        self.c.drawRect(skia.Rect(0, H * .5, W, H), skia.Paint(Shader=g))
        if credit: self.credit(credit)

    def name(self, who, what, x=90, y=1190, p=1.0):
        """Name and date, bottom left of a photo."""
        self.text(who, x, y, 66, WHITE, "it", "l", p, halo=.35 if self.dark else 0); self.text(what, x, y + 44, 31, L_ORANGE if self.dark else ORANGE, "cap", "l", clamp(p * 1.6 - .6))

    def credit(self, s): self.credit_text = s

    # ---- terrain
    def terrain(self, cam, height, tint=None, extent=(-900, -900, 900, 900), n=300, shade=.55, ao=.9, ao_r=9, grid=0, grid_a=.16, grid_col=None,
                edge=.08, step=1, solid=0.0, solid_col=(250, 250, 247), light=(-.45, -.55, .75), haze=0.0):
        """Raised relief in the sheet itself. height(X, Y)->Z, tint(X, Y, Z)->(r,g,b,a) arrays (0..255, 0..1). All in sheet units.
        Call it before drawing with skia. Pixels outside the extent are untouched."""
        x0, y0, x1, y1 = extent; asp = (y1 - y0) / (x1 - x0); nx = n; ny = max(24, int(n * asp))
        X, Y = np.meshgrid(np.linspace(x0, x1, nx, dtype=np.float32), np.linspace(y0, y1, ny, dtype=np.float32))
        Z = np.asarray(height(X, Y), np.float32) * np.ones_like(X)
        T = np.zeros((ny, nx, 4), np.float32)
        if tint is not None:
            for i, v in enumerate(tint(X, Y, Z)): T[..., i] = v
        dx, dy = (x1 - x0) / (nx - 1), (y1 - y0) / (ny - 1)
        occ = np.clip((_box_blur(Z, ao_r) - Z) / (ao_r * dx * 1.2), 0, 1).astype(np.float32) if ao else np.zeros_like(Z)
        l = np.array(light, float); l /= np.linalg.norm(l); gc = grid_col or ((210, 220, 255) if self.dark else (60, 66, 80)); sc = solid_col
        self.surface.notifyContentWillChange(skia.Surface.kRetain_ContentChangeMode)
        _raymarch(self.buf, float(self.S), step, Z, T, float(x0), float(y0), float(dx), float(dy), float(min(Z.min(), 0) - 1), float(max(Z.max(), 0) + 1), cam.R(), float(cam.x), float(cam.y),
                  float(cam.D / cam.zoom), float(cam.D), W / 2, H / 2 + cam.cy, l[0], l[1], l[2], float(shade), float(ao), occ, float(grid), float(grid_a), float(gc[0]), float(gc[1]), float(gc[2]),
                  float(edge), float(solid), float(sc[0]), float(sc[1]), float(sc[2]), float(haze))

    # ---- focus
    def dof(self, y0, y1, far=9.0, near=9.0, soft=420):
        """Shallow focus: sharp between screen heights y0..y1 (px), blurring towards the top (far) and bottom (near)."""
        snap = self.surface.makeImageSnapshot(); c = self.c
        for amt, a, b in ((far, y0, y0 - soft), (near, y1, y1 + soft)):
            if amt <= 0: continue
            c.save(); c.resetMatrix(); c.scale(self.S, self.S)
            top, bot = (0, max(0, y0)) if b < a else (min(H, y1), H)
            r = skia.Rect(0, top, W, bot); c.clipRect(r); c.saveLayer(r)
            c.save(); c.scale(1 / self.S, 1 / self.S)
            c.drawImage(snap, 0, 0, skia.SamplingOptions(), skia.Paint(ImageFilter=skia.ImageFilters.Blur(amt * self.S, amt * self.S, skia.TileMode.kClamp))); c.restore()
            g = skia.GradientShader.MakeLinear([skia.Point(0, a), skia.Point(0, b)], [rgba((0, 0, 0), 0), rgba((0, 0, 0), 1)])
            c.drawRect(r, skia.Paint(Shader=g, BlendMode=skia.BlendMode.kDstIn)); c.restore(); c.restore()

    # ---- finishing
    def image(self):
        return self.surface.makeImageSnapshot()


SHOTS = {}


def shot(fn):
    """Registers a draw function under its own name, which must be a Shot.id."""
    SHOTS[fn.__name__] = fn; return fn
