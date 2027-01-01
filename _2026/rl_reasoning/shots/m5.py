"""Reasoning, in full: the verifier, how one mark trains hidden thought, marking steps, GRPO by hand, where the signal lives."""
from shots.mathkit import *
from shots.act5 import _fan

PALE = (128, 146, 190)


def gate(f, x, y, v, p, r=52):
    """The mark a verifier hands out: 1 or 0."""
    if p > 0: q = overshoot(p); f.dot(x, y, r * q, GREEN if v else RED); f.math("1" if v else "0", x, y + r * .36, r * 1.1 * max(q, .01), WHITE)


@shot
def a5_verifier(f):
    t = [f.at(i) for i in range(6)]; Y = (-560, 0, 560); half, pt5, code, tests, lean, every, ver, trick, still = f.cue("half,", 1), f.cue("zero", 1), t[2], f.cue("tests.", 2), t[3], f.cue("every", 3), f.cue("RL", 4), f.cue("tricked.", 5), f.cue("still", 5)
    cam = f.cam((0, Cam(0, 0, .8, tilt=20, roll=-3)), (t[1] - .1, Cam(0, -500, 1.06, tilt=13, roll=-2, cy=-180)), (t[2] - .2, Cam(0, -490, 1.1, tilt=10, roll=-1, cy=-180)), (t[2] + .6, Cam(0, 60, 1.08, tilt=10, roll=1, cy=-180)), (t[3] - .1, Cam(0, 65, 1.1, tilt=10, roll=1, cy=-180)), (t[3] + .6, Cam(0, 620, 1.08, tilt=10, roll=-1, cy=-180)), (t[4] - .1, Cam(0, 625, 1.1, tilt=10, roll=-1, cy=-180)), (t[4] + .9, Cam(0, 90, .63, tilt=10, roll=0)), (trick - .5, Cam(0, 90, .64, tilt=9)), (trick + .4, Cam(20, 60, 1.06, tilt=8, roll=1, cy=-120)), (f.dur, Cam(20, 60, 1.12, tilt=6, roll=-1, cy=-120)))
    with f.sheet(cam):
        on = [f.p(-.2, .6) * (1 - f.p(trick - .5, .4)), f.p(t[2] - .2, .5), f.p(t[3] - .2, .5) * (1 - f.p(trick - .5, .4))]
        for i, (nm, y) in enumerate(zip(("maths", "code", "proof"), Y)): o = on[i] if i < 2 else min(1, on[i]); f.text(nm, -430, y - 190, 78, GREEN, align="l", p=f.p(-.1 + i * .2, .6), a=max(o, 0) if f.t > t[1] - .3 else 1); f.ink(P_line(-430, y - 160, 430, y - 160), GREEN, 4, f.p(.1 + i * .2, .8), max(o, 0) if f.t > t[1] - .3 else 1)
    for i, y in enumerate(Y):
        if on[i] > 0:
            with f.card(cam, -70, y + 40, 700, 340, 6, (-1.2, .9, -.6)[i], (252, 252, 249), on[i]) as c: pass
    with f.sheet(cam, 6):
        y = Y[0]                                          # maths: the same number, however it is written
        scrawl(f, -380, y - 60, 560, 11, f.p(t[1], 1.0), INK, 3, .3 * on[0]); scrawl(f, -380, y - 10, 480, 12, f.p(t[1] + .3, 1.0), INK, 3, .3 * on[0]); f.math(r"\frac{1}{2}", -240, y + 120, 92, BLUE, p=f.p(half - .1, .5), a=on[0]); f.ink(P_rect(-310, y + 34, -170, y + 190), BLUE, 5, f.p(half - .9, .7), on[0]); f.math("=", -70, y + 124, 84, GREEN, p=f.p(pt5 - .1, .4), a=on[0]); f.math("0.5", 90, y + 124, 92, INK, p=f.p(pt5, .5), a=on[0]); gate(f, 370, y + 40, 1, f.p(pt5 + .7, .45) * on[0])
        y = Y[1]                                          # code: three tests, or the same test quietly emptied
        bad = f.p(trick - .1, .5); L = ["def solve(a, b):", "    return a * b", "", "assert solve(17, 24) == 408"]
        for i, s in enumerate(L): f.typed(s, -385, y - 70 + i * 50, 34, INK if i < 3 else BLUE, n=len(s) * f.p(code + i * .3, .5, clamp), a=1 if i < 3 or bad < .2 else 1 - bad)
        if bad > 0: f.strike(-395, y + 70, 230, y + 62, bad, 6); f.typed("assert True", -385, y + 134, 38, RED, n=11 * f.p(trick + .3, .6, clamp))
        for i in range(3): f.tick(-340 + i * 120, y + 160, 22, f.p(tests - .2 + i * .18, .35) * (1 - bad), 7)
        gate(f, 370, y + 40, 1, f.p(tests + .5, .45)); f.pulse(370, y + 40, still, 60, 500, 1.2, RED)
        y = Y[2]                                          # proof: every line, one by one
        for i, s in enumerate(("theorem two_mul (n : ℕ) :", "    2 * n = n + n := by", "  induction n with", "  | zero => rfl", "  | succ k ih => omega")):
            f.typed(s.replace("ℕ", "Nat"), -385, y - 78 + i * 52, 32, INK, n=len(s) * f.p(lean + i * .18, .5, clamp), a=min(1, on[2])); f.tick(218, y - 90 + i * 52, 15, f.p(every + i * .2, .3) * min(1, on[2]), 6)
        gate(f, 370, y + 40, 1, f.p(every + 1.2, .45) * min(1, on[2]))
    f.dof(260, 1440, 4, 5)
    o = f.between(t[4] + .1, trick - .2)
    if o > 0: g = skia.GradientShader.MakeLinear([skia.Point(0, 330), skia.Point(0, 560)], [rgba((240, 241, 238), .97 * o), rgba((240, 241, 238), 0)]); f.c.drawRect(skia.Rect(0, 0, W, 560), skia.Paint(Shader=g))
    f.text("RL with verifiable rewards", W / 2, 330, 84, ORANGE, p=f.p(ver - .1, .9), a=o); f.text("RLVR for short", W / 2, 400, 44, GREY, p=f.p(ver + .9, .6), a=o); big(f, "a verifier", 330, f.cue("verifier.", 0) - .3, t[1] - .1, 120, GREEN); big(f, "still says one", 330, still - .1, 1e9, 108, RED)


@lru_cache(1)
def thoughts():
    """Nine lines of thought from one question to an answer. (path, ends right?)"""
    r = np.random.default_rng(8); out = []
    for i in range(9):
        x = lerp(-380, 380, i / 8); k = [(0, 330), (x * .35 + r.normal() * 40, 170), (x * .8 + r.normal() * 60, -10), (x * 1.0 + r.normal() * 60, -190), (x * .8 + r.normal() * 50, -360), (x * .62, -500)]; out.append((P_curve(k, 18), i in (2, 5, 6)))
    return out


@shot
def a5_hidden(f):
    t = [f.at(i) for i in range(7)]; cc, aa, lg, sl, one, stg = f.cue("c,", 1), f.cue("a.", 1), f.cue("log,", 3), f.cue("slope,", 3), f.cue("one", 4), f.cue("stronger.", 5); T = thoughts()
    cam = f.cam((0, Cam(0, 60, 1.1, tilt=24, roll=-3)), (t[1], Cam(0, -30, 1.0, tilt=16, roll=-1)), (t[3], Cam(0, 0, .96, tilt=14, roll=0)), (t[5], Cam(0, 10, .97, tilt=14, roll=1)), (f.dur, Cam(0, -10, 1.02, tilt=12, roll=-1)))
    reps = max(0.0, (f.t - t[5] + .2) / 1.15); gain = ease_io(clamp(reps / 4))
    with f.sheet(cam):
        for i, (P, ok) in enumerate(T):
            p = f.p(.1 + i * .05, 1.1, smooth); w = (5 + 15 * gain) if ok else (5 - 3.2 * gain); c = BLUE if ok else mixc((120, 146, 214), (185, 188, 196), gain); f.ink(P, c, w, p, 1 if ok else .8 - .4 * gain, wob=.6, seed=i, taper=False)
            e = P[-1]; q = f.p(aa - .2 + i * .05, .4); f.dot(e[0], e[1], 17 * q, GREEN if ok else RED)
            for k in range(int(reps) + 1):                # the one score runs back down the whole path
                v = (f.t - (one + .1 if k == 0 and f.t < t[5] else t[5] - .2 + k * 1.15)) / 1.0
                if 0 < v < 1 and ok: z = along(P, 1 - v); f.dot(z[0], z[1], 15, ORANGE); f.ring(z[0], z[1], 30, ORANGE, 7, .4, 4)
        f.dot(0, 330, 22, INK, f.p(-.2, .4)); f.text("the question", 0, 392, 50, INK, p=f.p(.1, .6))
        v = f.p(cc - .2, .5); f.ink(P_curve([(-452, 200), (-476, -30), (-452, -380)], 20), BLUE, 5, v); f.text("c", -430, -60, 110, BLUE, p=v, halo=1); f.text("a", 372, -470, 110, GREEN, p=f.p(aa - .1, .5), halo=1)
    f.dof(430, 1440, 4, 5)
    X = W / 2; PP = c_("pi", r"\pi(c,a\mid x)") + r"\;=\;" + c_("c", r"\pi(c\mid x)") + r"\;" + c_("dot", r"\cdot") + r"\;" + c_("a", r"\pi(a\mid x,c)"); LP = r"\log\," + c_("pi", r"\pi(c,a\mid x)") + r"\;=\;" + r"\log\," + c_("c", r"\pi(c\mid x)") + r"\;" + c_("dot", "+") + r"\;\log\," + c_("a", r"\pi(a\mid x,c)"); GP = c_("R", "R") + r"\;\Big(\;\nabla\log\," + c_("c", r"\pi(c\mid x)") + r"\;" + c_("dot", "+") + r"\;\nabla\log\," + c_("a", r"\pi(a\mid x,c)") + r"\;\Big)"; G0 = r"\nabla\log\," + c_("c", r"\pi(c\mid x)") + r"\;" + c_("dot", "+") + r"\;\nabla\log\," + c_("a", r"\pi(a\mid x,c)"); K = {"dot": INK, "pi": INK}
    flow(f, [(t[2] - .1, PP), (lg - .1, LP), (sl - .1, G0), (t[4] - .1, GP)], X, 340, 90, cols=K)
    if f.t > t[4] + .5:
        for part, lab, col in (("c", "the thinking", BLUE), ("a", "the answer", GREEN)): b = part_box(GP, part, X, 340, 90); f.text(lab, (b[0] + b[2]) / 2, 430, 46, col, p=f.p(t[4] + .7, .6)); b0 = part_box(GP, "R", X, 340, 90); f.arrow((b0[0] + b0[2]) / 2, 272, (b[0] + b[2]) / 2, 268, ORANGE, 5, f.p(one + .1, .7), 20, 1 - f.p(t[5] + .8, .5), bend=-.25)
    big(f, "how does a mark at the end", 330, -.1, t[1] - .2, 72, INK); big(f, "teach the middle?", 410, .7, t[1] - .2, 72, BLUE)


@shot
def a5_prm(f):
    t = [f.at(i) for i in range(4)]; wr, mk, prm, pg, n78 = f.cue("wrong", 0), f.cue("mark", 1), f.cue("process", 1), t[2], f.cue("78", 3); eh = f.cue("eight", 2); ST = ("17 × 24", "= 17 × 20 + 17 × 4", "= 340 + 78", "= 408")
    cam = f.cam((0, Cam(0, -190, 1.14, tilt=15, roll=-3)), (t[1], Cam(0, -170, 1.06, tilt=11, roll=-1)), (pg - .1, Cam(0, -170, 1.08, tilt=10, roll=0)), (pg + .9, Cam(*f.page_xy("prm_labels", 847, 530, 0, 1900, 1180), 1.4, tilt=12, roll=1.5, cy=-190)), (eh - .7, Cam(*f.page_xy("prm_labels", 847, 545, 0, 1900, 1180), 1.46, tilt=11, roll=1, cy=-190)), (eh + .2, Cam(*f.page_xy("prm_labels", 847, 1790, 0, 1900, 1180), 1.4, tilt=11, roll=-1, cy=-60)), (t[3] - .1, Cam(*f.page_xy("prm_labels", 847, 1800, 0, 1900, 1180), 1.45, tilt=10, roll=-1, cy=-60)), (t[3] + .9, Cam(0, 3880, 1.0, tilt=8, roll=0)), (f.dur, Cam(0, 3880, 1.05, tilt=6, roll=-1)))
    with f.sheet(cam):
        for i, s in enumerate(ST):
            y = -480 + i * 150; f.text(s, -400, y, 74, INK, align="l", p=f.p(.1 + i * .22, .5)); ok = i != 2; q = f.p(mk - .1 + i * .22, .4) if i else f.p(mk - .1, .4)
            if q > 0: f.dot(400, y - 22, 40 * q, GREEN if ok else RED); (f.tick if ok else f.cross)(400, y - 22, 17, q, 6, WHITE)
        y = -480 + 2 * 150; w = text_w("it", 74, "= 340 + "); w2 = text_w("it", 74, "78"); f.ink(P_arc(-400 + w + w2 / 2, y - 22, 66, 0, 360, ry=50), RED, 6, f.p(wr - .1, .6)); f.text("should be 68", -400 + w + w2 + 60, y + 54, 46, RED, align="l", p=f.p(wr + .2, .5)); f.tick(-100, -52, 30, f.p(f.cue("right", 0) - .1, .4), 9)
        f.text("a lucky right answer", -400, 80, 50, GREEN, align="l", p=f.p(f.cue("answer", 0), .6))
    if pg - .4 < f.t < t[3] + 1.2: f.page(cam, "prm_labels", 0, 1900, 1180, 1.5, 4, {"labels": f.p(eh + .1, .9)}, shadow=.3)
    with f.sheet(cam):
        if f.t > t[3] - .2:
            for i, (v, nm, c) in enumerate(((72.4, "marking the end", PALE), (78.2, "marking every step", GREEN))):
                x = -210 + i * 420; h = (v - 60) * 30 * f.p(t[3] + .5 + i * .35, .9); f.fill(P_rect(x - 110, 4190 - h, x + 110, 4190), c); f.text(f"{v:.1f}%", x, 4190 - h - 34, 92, c if i else INK, p=f.p((f.cue("72.", 3), n78)[i] - .2, .5)); f.text(nm, x, 4252, 48, INK, p=f.p(t[3] + .6 + i * .3, .6))
            f.ink(P_line(-400, 4190, 400, 4190), INK, 4.5, f.p(t[3] + .2, .7)); f.text("axis starts at 60%", 400, 3478, 34, GREY, align="r", p=f.p(t[3] + 1, .6)); f.text("maths problems solved, best of 1,860 tries", 0, 3420, 44, GREY, p=f.p(t[3] + .7, .8))
    f.dof(260, 1440, 5, 5)
    big(f, "process reward model", 330, prm - .1, pg - .2, 84, ORANGE)
    if f.t > t[3]: f.credit(f.manifest["prm_result"]["provenance"]["credit"])


@shot
def a5_rollout(f):
    t = [f.at(i) for i in range(5)]; eight, six, sev, tr, js = f.cue("eight", 1), f.cue("Six", 2), f.cue("zero", 2), f.cue("trying.", 3), t[4]; r = np.random.default_rng(3); ok = [1, 1, 0, 1, 1, 1, 0, 1]
    cam = f.cam((0, Cam(-40, 150, 1.14, tilt=16, roll=-3)), (t[1], Cam(0, 120, 1.02, tilt=12, roll=-1)), (six, Cam(0, 72, 1.0, tilt=11, roll=1)), (js - .1, Cam(0, 68, 1.0, tilt=10, roll=0)), (js + .8, Cam(*f.page_xy("r1_prm", 850, 1400, 0, 1900, 1180), 1.14, tilt=12, roll=-1.5, cy=-120)), (f.dur, Cam(*f.page_xy("r1_prm", 850, 1410, 0, 1900, 1180), 1.22, tilt=9, roll=-1, cy=-120)))
    with f.sheet(cam):
        for i in range(3): y = 420 - i * 105; f.ink(P_rect(-130, y - 38, 130, y + 38), BLUE if i == 2 else GREY, 5 if i == 2 else 3, f.p(-.1 + i * .2, .5), seed=i); f.text(f"step {i + 1}", 0, y + 14, 46, BLUE if i == 2 else GREY, p=f.p(.1 + i * .2, .4))
        for i in range(8):
            x = lerp(-400, 400, i / 7); k = [(0, 172), (x * .3 + r.normal() * 30, 40), (x * .75 + r.normal() * 40, -120), (x * .95 + r.normal() * 30, -280), (x, -420)]; p = f.p(eight - .6 + i * .08, 1.2, smooth); f.ink(P_curve(k, 16), mixc((90, 120, 205), GREEN if ok[i] else RED, f.p(six - .3 + i * .06, .4)), 6, p, .9, wob=.8, seed=i, taper=False); q = f.p(six - .3 + i * .06, .4, overshoot)
            if q > 0: f.dot(x, -446, 40 * q, GREEN if ok[i] else RED); (f.tick if ok[i] else f.cross)(x, -446, 16, clamp(q), 6, WHITE)
    if f.t > js - .3: f.page(cam, "r1_prm", 0, 1900, 1180, -1.2, 4, {"heading": f.p(js + .6, .6), "hacking": f.p(f.cue("fool.", 4) - .4, 1.0)}, shadow=.3)
    f.dof(260, 1440, 5, 5)
    big(f, "no people needed", 330, -.1, t[1] + .1, 96, INK); big(f, "eight endings", 300, eight - .1, six - .3, 96, BLUE); flow(f, [(six + .2, r"\class{V}{\frac{6}{8}}\;=\;0.75"), (f.cue("critic's", 3) - .2, c_("V", r"V(\text{step 3})") + r"\;\approx\;0.75")], W / 2, 275, 92, a=1 - f.p(js - .3, .3)); big(f, "value, by trying", 362, tr - .2, js - .3, 60, BLUE)
    if f.t < js: f.credit(f.manifest["mathshepherd"]["provenance"]["credit"])


@shot
def a5_byhand(f):
    t = [f.at(i) for i in range(7)]; three, avg, spr, rt, wg, zero, fen = f.cue("Three", 1), f.cue("average", 2), f.cue("spread", 3), f.cue("plus", 4), f.cue("minus", 4), f.cue("zero.", 5), t[6]; R = np.array([0, 1, 0, 0, 1, 0, 1, 0.]); A = (R - R.mean()) / R.std(); X = np.linspace(-395, 395, 8); Yv = lambda v: 60 - 300 * v
    cam = f.cam((0, Cam(0, -120, 1.16, tilt=16, roll=-3)), (t[2], Cam(0, -100, 1.06, tilt=12, roll=-1)), (t[4], Cam(0, -60, 1.0, tilt=10, roll=1)), (fen, Cam(0, -50, 1.0, tilt=9, roll=0)), (f.dur, Cam(0, -50, 1.05, tilt=7, roll=-1)))
    m = f.p(t[4] - .1, .9, ease_io); mu = .375
    with f.sheet(cam):
        f.ink(P_line(-450, Yv(0), 450, Yv(0)), INK, 4, f.p(-.1, .7), 1 - m)
        for i, x in enumerate(X):
            good = R[i] > 0; y = Yv(R[i]); p = f.p(f.cue("Eight", 1) - .5 + i * .07, .4, overshoot); q = f.p(three - .1, .5); c = mixc(INK, GREEN if good else RED, q); yb = Yv(mu)
            if m <= 0: f.ink(P_line(x, Yv(0), x, y, 6), (176, 180, 188), 3, p, .8, wob=.2, seed=i)
            a = f.p((rt if good else wg) - .2 + i * .04, .55); yy = lerp(y, yb - A[i] * 190, m)
            if m > 0: f.arrow(x, yb, x, lerp(yb, yy, max(m, .01)), ORANGE if good else RED, 15, 1, 34) if abs(yy - yb) > 30 else None; f.math(f"{A[i]:+.2f}", x, yy + (-26 if good else 62), 40, ORANGE if good else RED, p=a, a=m)
            else: f.dot(x, y, 36 * p, c); f.math("1" if good else "0", x, y + 15, 46 * max(p, .01), WHITE)
        b = f.p(avg - .2, .8); f.ink(P_line(-450, Yv(mu), 450, Yv(mu)), BLUE, 6, b, dash=(24, 14), wob=.4); f.text("average 0.375", 450, Yv(mu) - 22, 46, BLUE, align="r", p=f.p(avg, .6), halo=1, a=1 - f.p(t[4], .4)); sd = .484 * 300
        if f.t > spr - .3: s = f.p(spr - .2, .7) * (1 - f.p(t[4] - .1, .4)); f.fill(P_rect(-450, Yv(mu) - sd, 450, Yv(mu) + sd), BLUE, .10 * s); f.arrow(-430, Yv(mu), -430, Yv(mu) - sd, BLUE, 5, s, 20); f.text("spread 0.48", -113, Yv(mu) - sd - 18, 46, BLUE, a=s)
        if f.t > t[5] - .1:                             # the pushes, laid end to end, cancel
            p = f.p(t[5], 1.0, ease_io); q = f.p(t[5] + .9, 1.0, ease_io); y = 285; L = 400; f.fill(P_rect(-L, y - 30, -L + 2 * L * .5 * p, y + 4), ORANGE); f.fill(P_rect(0, y - 30, L * q, y + 4), RED); [f.ink(P_line(-L + L * k / 3, y - 34, -L + L * k / 3, y + 8), WHITE, 4, p) for k in (1, 2)]; [f.ink(P_line(L * k / 5, y - 34, L * k / 5, y + 8), WHITE, 4, q) for k in range(1, 5)]; f.math(r"3\times 1.29", -200, y - 52, 46, ORANGE, p=f.p(t[5] + .2, .6)); f.math(r"5\times 0.77", 200, y - 52, 46, RED, p=f.p(t[5] + 1.0, .6))
    f.dof(260, 1440, 4, 5)
    X0 = W / 2; AD = c_("A", "A_i") + r"\;=\;\frac{" + c_("R", "r_i") + r"\;-\;" + c_("mu", r"\mathrm{mean}") + "}{" + c_("sd", r"\mathrm{std}") + "}"; N1 = r"\frac{\class{R}{1}-\class{mu}{0.375}}{\class{sd}{0.484}}\;=\;\class{A}{+1.29}"; N0 = r"\frac{\class{R}{0}-\class{mu}{0.375}}{\class{sd}{0.484}}\;=\;\class{A}{-0.77}"
    GR = r"\frac{1}{G}\sum_{i=1}^{G}\frac{1}{|o_i|}\sum_t\Big[\min\big(" + c_("r", "r_t") + c_("A", "A_i") + r",\,\class{clip}{\mathrm{clip}(r_t)}" + c_("A", "A_i") + r"\big)-\class{beta}{\beta}\,\class{kl}{\mathrm{KL}}\Big]"
    flow(f, [(avg - .5, AD), (rt - .7, N1), (wg - .7, N0, X0, 350, 88), (t[5] + .1, r"\textstyle\sum_i\,\class{A}{A_i}\;=\;\class{one}{0}", X0, 350, 104), (fen, GR, X0, 350, 96)], X0, 350, 88, cols={"one": GREEN}, p0=1.1)
    big(f, "GRPO, by hand", 350, -.1, avg - .6, 112, BLUE); big(f, "all of GRPO", 480, f.cue("all", 6) - .1, 1e9, 66, BLUE)


@shot
def a5_edge(f):
    t = [f.at(i) for i in range(5)]; A = Axes(-400, 40, 800, 500, (0, 1), (0, .28)); fn = lambda p: p * (1 - p); keys = [(0, .375), (t[1] - .1, .375), (t[1] + 1.0, .985), (t[2] - .1, .985), (t[2] + 1.0, .015), (t[3] - .1, .015), (t[3] + 1.6, .5), (1e9, .5)]; v = .375
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if f.t >= a: v = lerp(x, y, ease_io(clamp((f.t - a) / (b - a)))) if b < 1e8 else y
    n = v * 8; cam = f.cam((0, Cam(0, -40, 1.12, tilt=15, roll=-3)), (t[1], Cam(60, -60, 1.05, tilt=11, roll=-1)), (t[2] + .5, Cam(-60, -60, 1.05, tilt=10, roll=1)), (t[3] + .8, Cam(0, -60, 1.0, tilt=9, roll=0)), (f.dur, Cam(0, -60, 1.06, tilt=7, roll=-1)))
    with f.sheet(cam):
        A.frame(f, f.p(-.2, .8), "", "how much it learns", ycol=ORANGE); f.text("always wrong", A.x0, 98, 44, RED, align="l", p=f.p(.3, .5)); f.text("always right", 400, 98, 44, GREEN, align="r", p=f.p(.4, .5)); C = A.curve(fn); f.fill(np.vstack([C, [A.pt(1, 0), A.pt(0, 0)]]), ORANGE, .10 * f.p(.4, .8)); f.ink(C, ORANGE, 9, f.p(.1, 1.2), wob=.3)
        x, y = A.pt(v, fn(v)); f.ink(P_line(x, A.y0, x, y), ORANGE, 4, 1, .7, dash=(10, 10), wob=.1); f.dot(x, y, 22, INK); g = fn(v) * 4; f.pulse(x, y, t[3] + 1.5, 30, 500, 1.3, GREEN)
        for i in range(8):                             # the group of eight, and its pushes
            q = clamp(n - i + .0) if v > .05 else 0; q = 1 if q > .5 else 0; px = -350 + i * 100; c = GREEN if q else RED; sd = max(math.sqrt(max(v * (1 - v), 0)), .05); L = clamp(abs(q - v) / sd * 1.0, 0, 1.3) * f.p(.7 + i * .05, .5) * 48 * min(1, g * 3.5); f.dot(px, 215, 25, c, f.p(.3 + i * .05, .3))
            if L > 9: f.arrow(px, 215 - 32 if q else 215 + 32, px, 215 - 34 - L if q else 215 + 34 + L, ORANGE if q else RED, 7, 1, 18)
    f.dof(260, 1440, 4, 5)
    eq(f, r"\class{sd}{\mathrm{spread}^2}\;=\;\class{pi}{p}\,(1-\class{pi}{p})", W / 2, 350, 88, f.p(.3, 1.0), 1 - f.p(t[4] - .2, .3)); s = f.between(t[1] + .9, t[3] - .1); f.text("no push at all", W / 2, 450, 62, RED, a=s); big(f, "just hard enough", 350, f.cue("only", 4) - .2, 1e9, 108, GREEN)
