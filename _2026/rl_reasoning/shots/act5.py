"""Act 5, "Wait": from chain-of-thought to the machine that taught itself to double back."""
import json

from shots.cast import *

CURVES = json.loads((ROOT / "assets" / "r1_curves.json").read_text())          # traced from DeepSeek's own figures, see assets/trace_curves.py


def veil(f, y1=800, p=1.0, y0=430):
    """Fades the top of the frame back to paper, so type can sit on it."""
    g = skia.GradientShader.MakeLinear([skia.Point(0, y0), skia.Point(0, y1)], [rgba((241, 242, 239), .97 * p), rgba((241, 242, 239), 0)]); f.c.drawRect(skia.Rect(0, 0, W, y1), skia.Paint(Shader=g))


def chip(f, x, y, s, size=60, col=INK, p=1.0, kind="it"):
    """A word on its own slip of paper, facing the viewer. Origin at its middle."""
    if p <= 0: return
    w = text_w(kind, size, s) + size * .8; h = size * 1.5; c = f.c; c.save(); c.translate(x, y); c.scale(p, p)
    b = skia.Paint(AntiAlias=True, Color=rgba((10, 12, 20), .22)); b.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9)); c.drawRect(skia.Rect(-w / 2 + 6, -h / 2 + 9, w / 2 + 8, h / 2 + 11), b)
    c.drawRect(skia.Rect(-w / 2, -h / 2, w / 2, h / 2), skia.Paint(AntiAlias=True, Color=rgba((253, 253, 250)))); f.text(s, 0, size * .32, size, col, kind); c.restore()


@shot
def a5_cot(f):
    k, pw = "cot", 1000; th, yr, wk = f.at(1), f.at(2), f.at(3); lo, hi = f.cue("18"), f.cue("57."); Y0 = 2300
    pt = lambda x, y: f.page_xy(k, x, y, 0, Y0, pw)
    tx, ty = pt(850, 300); wx, wy = pt(590, 1560); rx, ry = pt(1115, 1590); fx, fy = pt(850, 1560)
    cam = f.cam((0, Cam(0, -260, 1.2, tilt=17, roll=-4)), (th - .1, Cam(0, -180, 1.1, tilt=14, roll=-1)), (yr - .15, Cam(0, 0, 1.06, tilt=13, roll=0)), (yr + .75, Cam(tx, ty + 210, 1.34, tilt=20, roll=-3)), (wk - .1, Cam(tx, ty + 240, 1.42, tilt=18, roll=-1)), (wk + 1.0, Cam(rx - 30, ry + 60, 2.2, tilt=12, roll=1)), (lo - .5, Cam(rx - 20, ry + 60, 2.3, tilt=11, roll=1)), (lo + .3, Cam(fx, fy + 90, 1.42, tilt=9, roll=0)), (f.dur, Cam(fx, fy + 80, 1.5, tilt=7, roll=-1)))
    if f.t < yr + .9:
        with f.card(cam, -40, -420, 700, 200, 24, -1.5): f.text("“What a lovely question!", -310, -14, 58, BLUE, "it", "l", p=f.p(-.2, .9)); f.text("I'd be happy to help.”", -310, 58, 58, BLUE, "it", "l", p=f.p(.4, .9))
        with f.card(cam, 60, -90, 640, 190, 20, 1.2, a=f.p(th - .6, .3)): f.math(r"17\times 24\;=\;?", -270, 24, 78, INK, p=f.p(th - .4, .6), align="l")
        with f.sheet(cam): f.text("418", 40, 120, 150, RED, p=f.p(f.cue("thinking") - .1, .5)); f.cross(240, 70, 42, f.p(f.cue("thinking") + .4, .4), 10)
    if f.t > yr - .3:
        f.page(cam, k, 0, Y0, pw, hl={"title": f.p(yr + .7, 1.3, ease_io)})
        with f.sheet(cam):
            q = f.p(wk + .6, .5); b = f.artifact(k)["highlights"]["right"][0]; x0, y0 = pt(b[0] - 14, b[1] - 12); x1, y1 = pt(b[2] + 10, b[3] + 8); f.ink(P_rect(x0, y0, x1, y1), GREEN, 5, f.p(wk + .9, .9), wob=1.2)
            b = f.artifact(k)["highlights"]["wrong"][0]; x0, y0 = pt(b[0] - 6, b[1] - 12); x1, y1 = pt(b[2] - 10, b[3] - 20); f.ink(P_rect(x0, y0, x1, y1), RED, 5, f.p(lo - .3, .7), wob=1.2)
    f.dof(420, 1320, 7, 8)
    if yr - .1 < f.t < wk + .3: f.text("2022", 250, 372, 128, ORANGE, "it", p=f.p(yr + .2, .5), a=1 - f.p(wk - .1, .35))
    if f.t > lo - .6:
        veil(f, 900, f.p(lo - .5, .5), 640); u = f.p(hi - .75, 1.0, ease_io); v = lerp(18, 57, u)
        f.text("answer only", 250, 330, 50, INK, p=f.p(lo - .4, .5)); f.text("18%", 250, 500, 170, RED, p=f.p(lo - .1, .4)); f.text("with the working", 790, 330, 50, INK, p=f.p(hi - .9, .5))
        if u > 0: f.text(f"{v:.0f}%", 790, 510, 210, GREEN, a=ss(0, .15, u))
        f.arrow(420, 450, 580, 450, INK, 5, f.p(hi - .8, .5), 22)


@shot
def a5_why(f):
    one, hard, wr, mem, sm = f.at(1), f.at(2), f.at(3), f.at(4), f.at(5); ends = f.cue("ones.")
    cam = f.cam((0, Cam(0, 60, 1.0, tilt=62, yaw=-24, roll=-1, cy=200)), (one, Cam(0, 40, 1.0, tilt=60, yaw=-14, cy=180)), (hard, Cam(0, 40, 1.0, tilt=60, yaw=10, cy=180)), (wr + .2, Cam(0, 60, 1.0, tilt=57, yaw=3, cy=120)), (f.dur, Cam(0, 80, .97, tilt=56, yaw=-9, roll=1, cy=80)))
    d = .95; runs = [(.35, d), (one + .1, 1.2), (hard + .25, d), (hard + 1.55, d)]; toks = ["17×20", "= 340", "17×4", "= 68", "340+68", "= 408"]; T = [lerp(wr - .1, ends - .85, i / 5) for i in range(6)]
    runs += [(t, .75) for t in T]; tx, ty, tz = stack(f, cam, 0, -140, 12, 470, 330, 70, 42, f.p(-.55, 1.3, clamp), runs)
    top = cam.pt(tx, ty, tz)
    def fly(s, t0, X, Y, col, size=64, kind="it"):
        """A word leaves the top of the stack and lands on the page at (X, Y)."""
        u = f.p(t0, .5, ease_io)
        if f.t < t0: return
        gx, gy, _ = cam.pt(X, Y, 0); x = lerp(top[0], gx, u); y = lerp(top[1] - 30, gy, u) - 150 * math.sin(math.pi * u); chip(f, x, y, s, size, col, .35 + .65 * ss(0, .5, u), kind)
    qa = 1 - f.p(hard - .15, .3)
    if qa > 0:
        with f.fade(qa):
            x, y, _ = cam.pt(0, 200, 0); chip(f, x, y, "Why  would  writing  help", 58, INK, f.p(-.1, .4, overshoot)); fly("?", .35 + .85, 380, 200, BLUE)
            fly("one word", one + 1.2, 0, 390, BLUE, 70)
            for i in range(12): zx, zy, _ = cam.pt(265, 25, 70 + 42 * i); f.text(str(i + 1), zx + 34, zy + 10, 30, BLUE, "cap", a=ss(-.1, .1, (f.t - one - .1) / 1.2 - i / 13) * .9)
    ha = f.p(hard - .1, .3) * (1 - f.p(wr - .25, .3))
    if ha > 0:
        with f.fade(ha):
            x, y, _ = cam.pt(-90, 170, 0); chip(f, x, y, "2 + 2 =", 66, INK, f.p(hard - .05, .35, overshoot)); fly("4", hard + .25 + d - .1, 190, 170, GREEN, 70)
            x, y, _ = cam.pt(-90, 370, 0); chip(f, x, y, "17 × 24 =", 66, INK, f.p(hard + 1.25, .35, overshoot)); fly("418", hard + 1.55 + d - .1, 210, 370, RED, 70)
    if f.t > wr - .3:
        grid = [(-285, 330), (0, 330), (285, 330), (-285, 490), (0, 490), (285, 490)]; land = [t + .75 for t in T]
        for i, t in enumerate(T):                                   # everything written so far runs back in, before the next word comes out
            for j in range(i):
                u = (f.t - t + .12) / .55
                if 0 < u < 1.35:
                    X, Y = grid[j]; b = cam.pt(X, Y, 0); e = cam.pt(lerp(-200, 200, (j + .5) / max(i, 1)), 0, 60); m = ((b[0] + e[0]) / 2 + (b[0] - 540) * .35, (b[1] + e[1]) / 2 + 30); L = P_curve([b[:2], m, e[:2]], 14)
                    f.ink(L, BLUE, 4.5, clamp(u), .8 * (1 - ss(.9, 1.35, u)), wob=.3, seed=j)
        x, y, _ = cam.pt(0, 140, 0); chip(f, x, y, "17 × 24 = ?", 62, INK, f.p(wr - .25, .35, overshoot))
        for i, t in enumerate(land): fly(toks[i], t, *grid[i], GREEN if i == 5 else BLUE, 58)
        f.tick(*cam.pt(405, 500, 0)[:2], 34, f.p(land[5] + .5, .4), 10)
    f.dof(300, 1440, 5, 5)
    if f.t > mem - .2: veil(f, 460, f.p(mem - .1, .4), 250); f.text("the page is its memory", W / 2, 300, 84, BLUE, p=f.p(f.cue("page", 4) - .1, .9))


@shot
def a5_check(f):
    who, dont, ch, mid, end, r1, taste = f.cue("who"), f.cue("don't."), f.at(2), f.at(3), f.at(4), f.at(5), f.at(6); CX = 1500; BY = 5200; tk = 80
    cam = f.cam((0, Cam(-40, -200, 1.12, tilt=30, roll=-5, yaw=4)), (dont, Cam(0, -120, 1.04, tilt=24, roll=-2)), (ch - .2, Cam(20, -120, 1.05, tilt=22, roll=-1)), (ch + .7, Cam(CX, -60, 1.02, tilt=18, roll=1)), (mid - .25, Cam(CX, -40, 1.07, tilt=16, roll=0)), (mid + .45, Cam(0, 700, .96, tilt=36, roll=-2, yaw=-3)), (end + .1, Cam(0, BY - 700, .96, tilt=36, roll=2, yaw=3)), (end + 1.0, Cam(0, BY + 40, 1.2, tilt=16, roll=0)), (taste - .1, Cam(0, BY + 60, 1.12, tilt=13, roll=-1)), (taste + .6, Cam(0, BY + 560, 1.05, tilt=13, roll=-1)), (f.dur, Cam(0, BY + 560, 1.13, tilt=11, roll=1)))
    if f.t < ch + .8 or f.t > mid - .3:
        with f.sheet(cam):
            f.fill(P_rect(-398, -780, 422, BY + 270), (10, 12, 20), .2, 14); f.fill(P_rect(-410, -800, 410, BY + 250), (253, 253, 250)); vis = cam.y - 1500, cam.y + 900
            for i in range(int((BY + 560) / tk)):
                y = -700 + i * tk
                if vis[0] < y < vis[1] and y < BY - 150: scrawl(f, -350, y, 700 if (i * 7) % 5 else 420, 100 + i % 37, clamp(f.t * 3.2 + 6 - i) if y < 700 else 1, INK, 3.2, .62)
            w1 = 1 - f.p(ch - .1, .3)
            if f.t < ch + .5:
                q = f.p(who - .05, .45, overshoot); f.fill(P_arc(0, -190, 330 * q, ry=300 * q), (253, 253, 250), .93 * w1, 40); f.text("?", 0, 10, 560 * max(q, .01), RED, a=w1 * clamp(q * 3)); f.text("who marks it", 0, 170, 92, RED, p=f.p(who, .7), a=w1, halo=1)
                f.strike(-260, 60, 270, -400, f.p(dont, .28), 22, INK)
    if ch - .4 < f.t < mid + .6:
        m0, m1 = f.cue("Maths."), f.cue("Code.")
        with f.card(cam, CX - 30, -400, 720, 330, 26, -1.6, a=1): f.math(r"17\times 24\;=\;408", 0, 24, 98, INK, p=f.p(ch + .1, .8)); f.text("maths", -330, -112, 44, GREY, align="l", p=f.p(m0, .4))
        with f.sheet(cam, 30): f.tick(CX + 280, -290, 56, f.p(m0 + .1, .4), 14)
        with f.card(cam, CX + 30, 80, 720, 380, 22, 1.3, col=(247, 248, 250)):
            f.text("code", -330, -130, 44, GREY, align="l", p=f.p(m1, .4))
            for i, (s, c) in enumerate((("def square(x):", INK), ("    return x * x", INK), ("assert square(12) == 144", BLUE))): f.typed(s, -330 + (56 if s[0] == " " else 0), -40 + i * 66, 44, c, (f.t - ch - .5 - i * .25) * 38)
        with f.sheet(cam, 26): f.tick(CX + 330, 210, 56, f.p(m1 + .1, .4), 14)
    if f.t > end - .6:
        with f.sheet(cam):
            f.math(r"408", 0, BY + 42, 170, INK, p=f.p(end - .5, .1)); g = f.p(f.cue("end."), .7); f.ink(P_rect(-190, BY - 110, 190, BY + 80), GREEN, 9, g, wob=1.4); f.pulse(0, BY, f.cue("end.") + .2, 160, 900, 1.4, GREEN)
            f.arrow(-60, BY + 120, -60, BY + 262, GREEN, 8, f.p(r1 - .2, .35), 28); f.text("right", -150, BY + 220, 58, GREEN, align="r", p=f.p(r1, .4)); f.math("1", -60, BY + 420, 190, GREEN, p=f.p(f.cue("one."), .25)); z = f.cue("Wrong,"); f.text("wrong", 250, BY + 220, 58, RED, align="l", p=f.p(z, .4)); f.arrow(190, BY + 120, 190, BY + 262, RED, 8, f.p(z, .35), 28); f.math("0", 190, BY + 420, 190, RED, p=f.p(f.cue("zero."), .25))
        if f.t > taste - .5:
            q = f.p(taste - .1, .5); X = lerp(-1100, 0, q)
            with f.card(cam, X, BY + 610, 780, 270, 24, -1.4):
                f.text("“What a brilliant question!", 0, -50, 62, INK); f.text("The answer is surely 418.”", 0, 44, 62, INK); f.strike(-360, -70, 360, -66, f.p(f.cue("flatter."), .4), 9)
            with f.sheet(cam, 26): f.math("0", 0, BY + 920, 190, RED, p=f.p(f.cue("flatter.") + .15, .25))
    f.dof(420, 1340, 7, 7)


@shot
def a5_o1(f):
    k = "o1_card"; b1, b2, b3 = f.at(1), f.at(2), f.at(3); X, Yc = f.page_xy(k, 850, 850, w=1080); PX, RX = 1900, 3700; ds = f.cue("don't")
    cam = f.cam((0, Cam(X - 40, Yc - 40, 1.12, tilt=30, roll=-6, yaw=5)), (b1 - .25, Cam(X, Yc - 50, 1.3, tilt=18, roll=-1)), (b1 + .5, Cam(PX, -430, 1.12, tilt=14, roll=1)), (b2 - .2, Cam(PX, -420, 1.16, tilt=12, roll=0)), (b2 + .6, Cam(PX, 330, 1.12, tilt=12, roll=-1)), (b3 - .2, Cam(PX, 330, 1.17, tilt=10, roll=-1)), (b3 + .5, Cam(RX, -80, 1.0, tilt=22, roll=3)), (f.dur, Cam(RX, -40, 1.06, tilt=16, roll=-1)))
    if f.t < b1 + .6: f.page(cam, k, 0, 0, 1080, hl={"rl": f.p(.7, 1.8, ease_io)})
    if b1 - .4 < f.t < b3 + .6:
        f.credit("drawn after OpenAI, “Learning to reason with LLMs”, 2024")
        with f.sheet(cam):
            for j, (oy, t0, lab, seed) in enumerate(((-150, b1, "time spent training", 4), (610, b2, "time spent thinking", 8))):
                r = np.random.default_rng(seed); x = np.linspace(-330, 330, 9); y = -40 - 430 * (np.linspace(.04, 1, 9) ** .9) + r.normal(size=9) * 20; x = x + r.normal(size=9) * 14
                f.ink(P_line(PX - 400, oy, PX + 400, oy), INK, 5, f.p(t0 - .3, .5)); f.ink(P_line(PX - 400, oy, PX - 400, oy - 520), INK, 5, f.p(t0 - .25, .5)); f.text(lab, PX + 400, oy + 66, 56, BLUE, align="r", p=f.p(t0 + .1, .7)); f.text("right answers", PX - 372, oy - 490, 50, GREEN, align="l", p=f.p(t0 + .2, .6))
                for i in range(9): q = f.p(t0 + .45 + i * .15, .35, overshoot); f.dot(PX + x[i], oy + y[i], 17 * max(q, 0), BLUE)
                f.ink(P_curve([(PX - 370, oy - 45), (PX, oy - 270), (PX + 380, oy - 490)], 20), ORANGE, 5, f.p(t0 + .9, 1.2), .8, dash=(20, 14)); 
                for i in range(1, 9): f.ink(P_line(PX - 400 + i * 96, oy - 8, PX - 400 + i * 96, oy + 10, 4), INK, 3, f.p(t0, .3), .6)
    if f.t > b3 - .4:
        with f.card(cam, RX, -90, 760, 930, 14, 1.5):
            f.text("How it's done", 0, -350, 84, INK, p=f.p(b3 - .1, .5)); r = np.random.default_rng(3)
            for i in range(10):
                y = -258 + i * 70; w = 640 if i % 4 != 3 else 380; scrawl(f, -320, y, w, 60 + i, 1, INK, 3.2, .7); q = f.p(ds - .15 + i * .07, .22)
                if q > 0: f.c.drawRect(skia.Rect(-334, y - 30, -334 + (w + 28) * q, y + 26), skia.Paint(AntiAlias=True, Color=rgba((18, 18, 22))))
    f.dof(420, 1340, 7, 7)
    if f.t < b1 + .2:
        veil(f, 935, 1 - f.p(b1 - .3, .3), 800); a = 1 - f.p(b1 - .3, .25); f.text("September 2024", W / 2, 320, 58, ORANGE, "cap", p=f.p(.1, .8), a=a); f.text("o1", W / 2, 540, 290, BLUE, "it", p=f.p(f.cue("o1.") - .1, .4), a=a)


@shot
def a5_r1(f):
    k = "r1_title"; hit = .55; u = clamp(f.t / hit); z = 1500 * (1 - u) ** 2 * (1 - u * .2); X, Y = f.page_xy(k, 850, 355, w=1020); rec = f.cue("prints"); sh = 14 * math.exp(-(f.t - hit) * 7) * math.sin((f.t - hit) * 60) if f.t > hit else 0
    cam = f.cam((0, Cam(X, Y + 330, .96, tilt=30, roll=3, yaw=-4)), (hit, Cam(X, Y + 300, 1.0, tilt=26, roll=1)), (rec, Cam(X, Y + 215, 1.18, tilt=18, roll=-2)), (f.dur, Cam(X, Y + 215, 1.32, tilt=12, roll=-1))); cam = replace(cam, y=cam.y + sh)
    with f.sheet(cam): f.pulse(0, Y + 200, hit, 560, 1500, 1.2, INK, 30, .3)
    f.page(cam, k, 0, 0, 1020, rot=(1 - u) * 9 + .4, z=max(z, 0), hl={"title": f.p(rec - .25, 1.3, ease_io)})
    f.dof(460, 1340, 8, 9)
    veil(f, 560, f.p(.2, .4), 330); f.text("January 2025", W / 2, 330, 74, ORANGE, "cap", p=f.p(.15, .7))


def _fan():
    """Sixteen different ways to walk from the question to an answer."""
    r = np.random.default_rng(14); X = np.linspace(-430, 430, 16); out = []
    for i, x in enumerate(X):
        pts = [(0, 330)] + [(lerp(0, x, v) * (1 + .0 * v) + r.normal() * 34 * math.sin(math.pi * v), 330 - 560 * v) for v in (.2, .42, .64, .84)] + [(x, -250)]; out.append(P_curve(pts, 12))
    return X, out


@shot
def a5_grpo(f):
    six, mk, avg, up, dn, no = f.cue("write"), f.at(2), f.at(3), f.cue("Beat"), f.cue("Fall"), f.at(5); k = "deepseekmath_grpo"; PY_ = -2300; hx, hy = f.page_xy(k, 1000, 1520, 0, PY_, 1080); b1 = f.at(1)
    good = np.zeros(16, bool); good[[2, 6, 7, 11, 14]] = True; m = good.mean(); X, fan = _fan(); ya = lambda v: -250 - 380 * v
    cam = f.cam((0, Cam(hx - 40, hy - 40, 1.3, tilt=28, roll=-5)), (b1 - .2, Cam(hx, hy, 1.55, tilt=16, roll=-1)), (b1 + .6, Cam(0, 90, 1.15, tilt=26, roll=1, cy=-120)), (mk, Cam(0, 10, 1.03, tilt=22, roll=-1, cy=-90)), (avg, Cam(0, -150, .92, tilt=15, roll=0, cy=-120)), (no - .3, Cam(0, -150, .94, tilt=12, roll=1, cy=-120)), (no + .7, Cam(0, -185, .8, tilt=11, roll=0, cy=-30)), (f.dur, Cam(0, -185, .84, tilt=9, roll=-1, cy=-30)))
    if f.t < b1 + .7: f.page(cam, k, 0, PY_, 1080, hl={"name": f.p(f.cue("GRPO.") - .5, 1.0, ease_io)})
    if f.t > b1 - .4:
        lift = f.p(avg - .1, .7, ease_io); Y = [lerp(-250, ya(g), lift) for g in good]; mean = ya(m); ql = f.p(f.cue("average") - .1, .7)
        with f.sheet(cam):
            f.dot(0, 330, 26, INK, f.p(b1 - .2, .3)); f.math(r"17\times 24 = ?", 0, 420, 70, INK, p=f.p(b1, .6), a=1 - f.p(up - .3, .3))
            for i in range(16):
                p = f.p(six - .1 + i * .055, .95, smooth); q = f.p(mk + .05 + i * .05, .3, overshoot); c = mixc(BLUE, GREEN if good[i] else RED, clamp(q)); hot = f.p(up + .3, .6) if good[i] else 0; cold = f.p(dn + .3, .6) if not good[i] else 0
                f.ink(fan[i], mixc(BLUE, (170, 176, 190), .7 * cold), 4.5 + 6 * hot - 2.4 * cold, p, .85 - .45 * cold, wob=.7, seed=i, taper=False)
                if p > .97:
                    if lift > 0: f.ink(P_line(X[i], -250, X[i], Y[i], 6), c, 2.5, 1, .35 * lift * (abs(Y[i] + 250) > 6), wob=.2)
                    f.dot(X[i], Y[i], 15 + 7 * clamp(q), c)
                    if q > .3: (f.tick(X[i], Y[i] + 1, 10, q, 4.5, WHITE) if good[i] else [f.ink(P_line(X[i] - 7 * s, Y[i] - 7, X[i] + 7 * s, Y[i] + 7, 4), WHITE, 4, q, wob=.1) for s in (1, -1)])
                if p > .97 and ql > 0:
                    e = f.p((up if good[i] else dn) + .05 + (i % 5) * .05, .5)
                    if e > 0: L = (150 if good[i] else 84) * e; s = -1 if good[i] else 1; f.arrow(X[i], Y[i] + s * 32, X[i], Y[i] + s * (32 + L), ORANGE if good[i] else RED, 9 if good[i] else 6, 1, 24 if good[i] else 17)
                    v = (f.t - (up if good[i] else dn) - .3 - .04 * i) / .8
                    if 0 < v < 1: z = along(fan[i], 1 - v); f.dot(z[0], z[1], 13, ORANGE if good[i] else RED); f.ring(z[0], z[1], 26, ORANGE if good[i] else RED, 6, .4, 4)
            f.ink(P_line(-480, mean, 480, mean), BLUE, 7, ql, dash=(28, 17), wob=.3); f.text("the group's average", -470, mean - 22, 48, BLUE, align="l", p=f.p(f.cue("average") + .2, .6), halo=1)
            if f.t > no - .2: f.pulse(0, mean, f.cue("group", 5), 300, 1000, 1.5, BLUE)
    f.dof(330, 1420, 5, 6)
    if f.t > no - .3: veil(f, 520, f.p(no - .2, .4), 330); f.math(r"\class{A}{A_i}\;=\;\frac{\class{R}{r_i}-\class{m}{\text{mean}(r)}}{\class{s}{\text{std}(r)}}", W / 2, 330, 72, INK, p=f.p(no - .1, 1.0), cols={"A": ORANGE, "R": ORANGE, "m": BLUE, "s": INK})


@shot
def a5_zero(f):
    ex, b2, b3, b4, b5, b6 = f.at(1), f.at(2), f.at(3), f.at(4), f.at(5), f.at(6); lo, hi = f.cue("16"), f.cue("71."); k = "r1_curves"; PX, RY = 2300, 0; LX = 4600
    pt = lambda s, v: f.page_xy(k, 368 + (260 + .29612 * s) / 3, 683 + (303 + (.8 - v) * 2038) / 3, PX, 0, 1060); acc = np.array([pt(s, v) for s, v in CURVES["accuracy"]]); cx, cy_ = pt(4300, .5); sx, sy = acc[0]; ex_, ey_ = acc[-1]
    say = f.cue("say")
    cam = f.cam((0, Cam(0, 40, 1.2, tilt=52, roll=-3, yaw=-8, cy=40)), (ex, Cam(0, 0, 1.06, tilt=50, roll=0, yaw=2, cy=40)), (b2 - .2, Cam(0, -10, 1.02, tilt=48, roll=1, yaw=7, cy=40)), (b2 + .6, Cam(cx, cy_ + 60, 1.2, tilt=22, roll=-3)), (lo, Cam(sx + 170, sy - 60, 2.0, tilt=14, roll=-1)), (b3 + .1, Cam(sx + 190, sy - 60, 2.05, tilt=14, roll=-1)), (hi + .2, Cam(cx + 20, cy_ + 20, 1.5, tilt=9, roll=1)), (b4 - .2, Cam(cx + 20, cy_ + 20, 1.55, tilt=9, roll=1)), (b4 + .5, Cam(LX, -260, 1.0, tilt=18, roll=2)), (b5 - .1, Cam(LX, -130, 1.03, tilt=15, roll=0)), (b5 + .7, Cam(LX, 640, 1.06, tilt=13, roll=-1)), (b6, Cam(LX, 800, 1.06, tilt=12, roll=-1)), (say, Cam(LX, 900, 1.08, tilt=10, roll=0)), (f.dur, Cam(LX, 900, 1.18, tilt=8, roll=1)))
    if f.t < b2 + .7:                                               # the raw model: a grey ball that swallows text, then problems and marks around it
        r = np.random.default_rng(5); src = "the of and to in a is that it was for on as with he be at by had not are but from or have an they which one you were all her she there would their we him been has when who will no more if out so up said what its about than into them can only other".split()
        fx = 1 - f.p(ex - .2, .4)
        for i in range(46):
            a, R0 = r.uniform(0, 2 * math.pi), r.uniform(520, 900); u = ((f.t * .42 + r.random()) % 1); R1 = lerp(R0, 60, ease_in(u, 1.7)); x, y, s = cam.pt(R1 * math.cos(a), R1 * .8 * math.sin(a) - 40, 60 * math.sin(math.pi * u)); f.text(src[i % len(src)], x, y, 46 * s * lerp(1, .5, u), GREY, "cap", a=.85 * ss(0, .15, u) * (1 - ss(.86, .99, u)) * fx)
        if f.t > ex - .3:
            P = [(-300, -420), (290, -450), (-350, -60), (350, -110), (-280, 300), (300, 270)]; Q = [r"12+9", r"\sqrt{144}", r"7\times 13", r"2^{10}", r"x^2=81", r"\tfrac{3}{4}+\tfrac{1}{8}"]; ok = [1, 0, 0, 1, 0, 1]
            for i in range(6):
                p = f.p(f.cue("problems,") - .35 + i * .08, .4, overshoot)
                if p <= 0: continue
                with f.card(cam, *P[i], 230 * p, 150 * p, 8, (-1) ** i * 3): f.math(Q[i], 0, 18, 50 * p, INK)
                x, y, _ = cam.pt(P[i][0] + 105, P[i][1] + 30, 12); q = f.p(f.cue("mark.") - .2 + i * .05, .3); (f.tick(x, y, 30, q, 9) if ok[i] else f.cross(x, y, 24, q, 9))
        f.ball(cam, 0, -40, 105, 105 * f.p(-.3, .5, overshoot), (150, 156, 168), shadow=.4)
    if b2 - .4 < f.t < b4 + .6:
        f.page(cam, k, PX, 0, 1060); u = f.p(b3 - .05, max(hi - b3 + .1, .6), ease_io); u = .0 if f.t < b3 else u; tip = along(acc, u)
        with f.sheet(cam):
            f.pulse(sx, sy, lo + .1, 14, 260, 1.2, BLUE, 14); f.ink(trim(acc, 0, u), BLUE, 9, 1, wob=.2, taper=False) if u > 0 else None; f.dot(*tip, 15, ORANGE, f.p(b2 + .5, .3)); f.ring(*tip, 24, ORANGE, 5, .5, 3)
            f.text("16%", sx + 34, sy + 26, 74, BLUE, align="l", p=f.p(lo - .1, .4), halo=1); f.pulse(ex_, ey_, hi, 14, 420, 1.4, GREEN, 16); f.text("71%", ex_ - 10, ey_ + 118, 118, GREEN, align="r", p=f.p(hi - .1, .4), halo=1)
    if f.t > b4 - .3:
        f.credit("drawn from DeepSeek-R1, figure 3 · arXiv:2501.12948"); L = np.array(CURVES["length"], float); sm = np.convolve(np.pad(L[:, 1], 5, mode="edge"), np.ones(11) / 11, "valid")
        with f.sheet(cam):
            f.text("first day", -0 + LX - 420, -650, 44, GREY, align="l", p=f.p(b4 + .1, .5)) if 0 else f.text("early in training", LX - 420, -650, 46, GREY, align="l", p=f.p(b4 + .1, .5))
            for i in range(13): st = i * 700; w = 840 * float(np.interp(st, L[:, 0], sm)) / sm.max(); scrawl(f, LX - 420, -580 + i * 58, max(w, 60), 300 + i, f.p(b4 + .1 + i * .13, .8, smooth), mixc((130, 150, 205), BLUE, i / 12), 4.2, 1)
            f.text("late in training", LX + 420, 178, 46, BLUE, align="r", p=f.p(b4 + 1.7, .5))
            f.text("“Let me check that.”", LX - 420, 520, 84, INK, align="l", p=f.p(f.cue("checks") - .1, .8)); f.text("“Or, another way…”", LX + 420, 680, 84, INK, align="r", p=f.p(f.cue("tries") - .1, .8))
            q = f.on("wait.", .45, 6); f.text("Wait.", LX, 1010, 300, BLUE, p=q); f.pulse(LX, 920, f.cue("wait.", 6) + .05, 150, 1100, 1.7, BLUE, 26)
    f.dof(420, 1360, 6, 7)
    if f.t < b2 + .3: f.text("a raw model", W / 2, 330, 88, INK, p=f.p(-.1, .7), a=1 - f.p(ex - .2, .3)); f.text("problem in, mark out", W / 2, 330, 80, INK, p=f.p(ex, .8), a=1 - f.p(b2 - .1, .3))


@shot
def a5_count(f):
    k = "r1_wait"; b1, b2, b3 = f.at(1), f.at(2), f.at(3); ev, off = f.cue("hardly"), f.cue("takes"); CX = 2600; D = np.array(CURVES["wait"], float); X = lambda s: CX - 420 + s / 10400 * 840; Y = lambda v: 260 - v / 1500 * 780; C = np.c_[X(D[:, 0]), Y(D[:, 1])]
    px, py = f.page_xy(k, 1168, 510, w=1060); i0 = int(np.argmax(D[:, 0] >= 7800)); sL = arclen(C); u0 = float(sL[i0] / sL[-1])
    u = lerp(0, u0, f.p(b1 + .55, max(off - b1 - .6, .5), clamp)) if f.t < off else lerp(u0, 1, f.p(off, 1.9, ease_io)); tip = along(C, u)
    cam = f.cam((0, Cam(px - 160, py + 60, 1.25, tilt=30, roll=-5)), (b1 - .3, Cam(px, py + 20, 1.75, tilt=15, roll=-1)), (b1 + .5, Cam(CX - 200, 180, 1.55, tilt=20, roll=1)), (off - .1, Cam(CX + 90, 170, 1.55, tilt=20, roll=-1)), (off + 1.0, Cam(CX + 20, -90, 1.03, tilt=10, roll=1, cy=-110)), (f.dur, Cam(CX + 10, -90, 1.08, tilt=7, roll=-1, cy=-120)))
    if f.t < b1 + .6: f.page(cam, k, 0, 0, 1060, hl={"caption": f.p(.4, 1.2, ease_io)})
    if f.t > b1 - .4:
        f.credit("redrawn from DeepSeek-R1, figure 9(b) · arXiv:2501.12948v2")
        with f.sheet(cam):
            f.ink(P_line(CX - 440, 262, CX + 440, 262), INK, 5, f.p(b1 - .3, .7)); f.ink(P_line(CX - 440, 262, CX - 440, -560), INK, 5, f.p(b1 - .3, .7)); f.text("how often it writes “wait”", CX - 416, -520, 54, BLUE, align="l", p=f.p(b2 - .1, .8))
            for s in range(0, 10001, 2000): f.ink(P_line(X(s), 256, X(s), 276, 4), INK, 4, f.p(b1 + s / 12000, .2)); f.text(f"{s:,}", X(s), 318, 34, INK, "cap", p=f.p(b1 + s / 12000, .3))
            f.text("steps of training", CX + 440, 386, 50, INK, align="r", p=f.p(b1 + .8, .6)); f.text("hardly ever", CX - 170, 200, 62, RED, p=f.p(ev - .1, .6), a=1 - .6 * f.p(b3, .4))
            q = f.p(b3 - .05, .7)
            if q > 0: f.ink(P_line(X(8200), 262, X(8200), -500), ORANGE, 5, q, dash=(22, 15), wob=.3); f.text("room for longer", X(8200) - 24, -330, 54, ORANGE, align="r", p=f.p(b3 + .2, .6)); f.text("answers", X(8200) - 24, -268, 54, ORANGE, align="r", p=f.p(b3 + .5, .5))
            f.ink(trim(C, 0, max(u, 1e-3)), BLUE, 8, 1, wob=.3, taper=False); [f.dot(*c, 8, BLUE) for c, s in zip(C, sL / sL[-1]) if s <= u]; f.dot(*tip, 15, BLUE); f.ring(*tip, 26, BLUE, 6, .4, 4)
            f.pulse(X(8600), Y(1499), off + .75, 20, 700, 1.5, BLUE)
    f.dof(400, 1370, 6, 6)


@shot
def a5_wait(f):
    F = forest(8, 6, 250, 190, 13, 470); leaf = F.leaf_near(150); ch = F.chain(leaf); fork = ch[2]                                 # where the good path leaves the bad one
    alt = [i for i in F.kids[fork] if i != ch[3]] or [i for i in F.kids[ch[1]] if i != fork]; bad = alt[0]; bn = F.parent[bad]; P_up = np.concatenate([F.polyline(bad)]); e = F.edges[bad]; back = e[::-1] + np.c_[14 * np.sin(np.linspace(0, math.pi, len(e))), 0 * np.linspace(0, 1, len(e))]
    rest = np.concatenate([F.edges[i] for i in ch if F.layer[i] > F.layer[bn]]); full = np.concatenate([P_up, back, rest]); wx, wy = F.nodes[bad]; lx, ly = F.nodes[leaf]; s = arclen(full); uw = float(arclen(P_up)[-1] / s[-1])
    b1, b2, b3, b4, b5 = (f.at(i) for i in range(1, 6)); wt = f.cue("wait,"); st = f.cue("stamped"); dbl = f.cue("doubles")
    cam = f.cam((0, Cam(0, -700, .74, tilt=36, roll=-4, yaw=6, cy=-60)), (b1, Cam(0, -640, .84, tilt=32, roll=-2, cy=-60)), (wt, Cam(wx * .6, wy + 60, 1.28, tilt=26, roll=1, cy=-60)), (dbl + .5, Cam(wx * .5, wy + 40, 1.24, tilt=26, roll=1, cy=-60)), (b2 + .7, Cam(lx * .5, ly + 330, 1.0, tilt=24, roll=0, cy=-60)), (b3, Cam(0, -700, .82, tilt=30, roll=-1, cy=-60)), (b4, Cam(0, -720, .80, tilt=30, roll=1, cy=-60)), (b5 - .2, Cam(0, -700, .84, tilt=34, roll=2, cy=-60)), (f.dur, Cam(0, -640, .74, tilt=46, roll=-2, yaw=-8, cy=40)))
    u = lerp(0, uw, f.p(b1 - .3, max(wt - b1 + .2, .4), ease_io)) if f.t < dbl - .1 else lerp(uw, 1, f.p(dbl - .1, max(b2 + 1.0 - dbl, .8), ease_io))
    first = f.p(b3, .9, smooth); R = ease_in((f.t - b4) / max(st - b4, .1), 1.5) * 12 if f.t > b4 else 0; heat = clamp(.12 * first + R / 12); 
    with f.sheet(cam):
        F.draw(f, cam, a=.5, grow=f.p(-.4, 1.0, clamp)); hot = f.p(st - .05, .35)
        col = mixc(mixc((110, 140, 235), (150, 185, 255), heat), L_ORANGE, hot); w = 5 + 15 * heat + 8 * hot
        if heat > .05 or hot > 0:
            glow_path(f, trim(full, 0, u), col, w * (2.4 + hot), .55 * clamp(heat + hot), 16 + 14 * hot)
        f.ink(trim(full, 0, u), col, w, 1, 1, wob=.4, seed=3, taper=False)
        tip = along(full, u); f.dot(*tip, 15 + 4 * heat, WHITE, 1 - .0 * hot); f.ring(*tip, 30, L_BLUE, 8, .6, 5)
        f.pulse(wx, wy, wt, 30, 420, 1.3, L_BLUE, 16, .7)
        g = f.p(f.cue("right", 2) - .1, .4, overshoot); f.dot(lx, ly, 34 * g, L_ORANGE); f.tick(lx, ly + 2, 17, g, 7, WHITE) if g > .4 else None
        for j in range(int(R) + 2):
            t0 = b3 + .1 if j == 0 else b4 + (st - b4) * ((j - .3) / 12) ** (1 / 1.5); v = (f.t - t0) / (1.0 if j == 0 else .6)
            if 0 < v < 1 and t0 < st: q = along(full, 1 - v); f.dot(q[0], q[1], 18, L_ORANGE); f.ring(q[0], q[1], 40, L_ORANGE, 12, .7, 7)
        for d_, r1 in ((0, 1500), (.22, 1100), (.5, 800)): f.pulse(lerp(wx, 0, .5), -620, st + d_, 60, r1, 2.2, L_ORANGE, 34, .8)
    with f.upright(cam, wx, wy): f.text("wait", -20, -44, 104, mixc(L_BLUE, WHITE, .4), align="c", p=f.p(wt - .1, .4), halo=.7)
    f.dof(420, 1400, 6, 6)
    if R > 0 and f.t < st: f.text("× " + f"{int(10 ** (min(R, 12) / 12 * 3.7)):,}", W / 2, 300, 100, WHITE, a=1 - f.p(st - .3, .3))
    if f.t > st - .2: f.text("stamped in", W / 2, 420, 176, L_ORANGE, p=f.p(st - .05, .45), halo=.5)
