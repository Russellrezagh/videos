"""The policy, in numbers: where the odds come from, and how likely a whole answer is."""
from shots.mathkit import *

PALE = (128, 146, 190); WD = ("loop", "string", "door")
SM = c_("pi", r"\pi_i") + r"\;=\;\frac{\class{z}{e^{\,z_i}}}{\class{Z}{\sum_j e^{\,z_j}}}"; SMT = c_("pi", r"\pi_i") + r"\;=\;\frac{e^{\,\class{z}{z_i}/\class{temp}{T}}}{\class{Z}{\sum_j e^{\,z_j/T}}}"


@shot
def a2_softmax(f):
    t = [f.at(i) for i in range(5)]; lg, ex, dv, so, lo, hi = f.cue("raw", 1) - .2, f.cue("Raise", 2), f.cue("Divide", 3), f.cue("softmax.", 3), f.cue("Low,", 4), f.cue("High,", 4); X = (-290, 0, 290); Z = MA.Z0; E = np.exp(Z); P = MA.softmax(Z)
    T = 1.0
    if f.t > t[4]: T = lerp(1, .28, f.p(lo - .1, .8, ease_io)); T = lerp(T, 3.2, f.p(hi - .1, .9, ease_io))
    q1, q2 = f.p(ex + .2, 1.0, ease_io), f.p(dv + .1, 1.0, ease_io); Pt = MA.softmax(Z / T); U = 190
    hs = [max(2, lerp(lerp(Z[i] * U, E[i] * U, q1), (Pt[i] if f.t > t[4] else P[i]) * 610, q2)) * f.p(lg + i * .15, .7, overshoot) for i in range(3)]
    cam = f.cam((0, Cam(0, -30, 1.12, tilt=50, yaw=-13, roll=-1, cy=110)), (t[2], Cam(0, -30, 1.0, tilt=48, yaw=-5, cy=130)), (t[4], Cam(0, -10, 1.0, tilt=47, yaw=3, cy=130)), (f.dur, Cam(0, -10, 1.02, tilt=49, yaw=11, roll=1, cy=130)))
    with f.sheet(cam):
        f.ink(P_line(-440, 118, 440, 118), INK, 4, f.p(-.1, .7))
        for i, x in enumerate(X): f.text(WD[i], x, 204, 70, BLUE if i == 0 else INK, p=f.p(.05 + i * .12, .5))
    columns(f, cam, X, hs, [BLUE, PALE, PALE])
    for i, x in enumerate(X):
        if hs[i] > 3: px, py, _ = cam.pt(x, -30, hs[i]); v = Z[i] if q1 < .5 else E[i] if q2 < .5 else (Pt[i] if f.t > t[4] else P[i]); f.text(f"{v:.1f}" if q1 < .5 else f"{v:.2f}", px, py - 22, 54, BLUE, a=f.p(lg + .4, .4) * abs(2 * (q1 if q2 <= 0 else q2) - 1) if 0 < q1 < 1 or 0 < q2 < 1 else f.p(lg + .4, .4))
    f.dof(430, 1440, 4, 5)
    big(f, "where do the odds come from?", 350, -.2, t[1] - .2, 78, INK); big(f, "a logit: any number at all", 350, f.cue("logit.", 1) - .2, t[2] - .2, 72, BLUE)
    K = {"temp": ORANGE}
    if f.t < t[4] - .1: eq(f, SM, W / 2, 360, 104, parts={"z": f.p(ex, .6), "pi": f.p(dv + .6, .5), "Z": f.p(dv, .7), "": f.p(dv, .7)}, cols=K)
    else: morph(f, SM, SMT, clamp((f.t - t[4]) / .8), W / 2, 360, 104, cols=K)
    big(f, "softmax", 590, so - .1, t[4] - .1, 80, GREEN)
    if f.t > dv + .9 and f.t < t[4] + .2: f.math(r"0.50+0.30+0.20\;=\;1", W / 2, 690, 54, GREEN, p=f.p(dv + 1.0, .7), a=1 - f.p(t[4] - .1, .3))
    if f.t > t[4]: rail(f, 250, 830, 610, clamp((math.log(T) - math.log(.28)) / math.log(3.2 / .28)), f.p(t[4] + .2, .5), ORANGE, "plays safe", "gambles", "T = %.1f" % T, size=38)


AW, AP = ("The", "answer", "is", "408."), (.8, .9, .6, .8)


@shot
def a2_chain(f):
    t = [f.at(i) for i in range(6)]; four, th, lgc, sm, small = f.cue("Four", 2), f.cue("thousand,", 3), f.cue("logarithm,", 4), f.cue("sum.", 4) - .3, f.cue("small", 3); X = (-330, -105, 115, 330); up = f.p(t[3], .8, ease_io); dn = f.p(t[4] - .1, .8, ease_io)
    cam = f.cam((0, Cam(0, -260, 1.2, tilt=16, roll=-3)), (t[1] + .5, Cam(0, -230, 1.1, tilt=12, roll=-1)), (t[3], Cam(0, -170, 1.05, tilt=10, roll=1)), (t[4], Cam(0, -170, 1.03, tilt=9, roll=0)), (f.dur, Cam(0, -150, 1.07, tilt=7, roll=-1)))
    with f.sheet(cam):
        for i, x in enumerate(X):
            f.text(AW[i], x, -430, 68, INK, "cap", "c", p=f.p(.0 + i * .18, .35)); q = f.p(f.cue("odds", 1) + i * .16 - .2, .5); f.math(f"{AP[i]}", x, -330, 64, BLUE, p=q)
            if i: f.math(r"\times", (X[i] + X[i - 1]) / 2, -332, 54, INK, p=f.p(f.cue("Multiply", 1) + i * .15, .4), a=1 - f.p(lgc - .2, .3)); f.math("+", (X[i] + X[i - 1]) / 2 - 8, -332 + 176, 60, INK, p=f.p(sm, .4))
            l = f.p(lgc - .1 + i * .15, .6)
            if l > 0: f.arrow(x, -306, x, -226, GREY, 3.5, l, 13); f.math(f"{math.log(AP[i]):.2f}", x - 8, -154, 58, BLUE, p=l)
        if f.t > four - .2 and f.t < t[4] + .1:          # the product, as a bar that keeps shrinking
            v = 1.0
            for i, pv in enumerate(AP): v *= lerp(1, pv, f.p(four + .2 + i * .42, .4, ease_io))
            n = 4 + 996 * f.p(t[3] + .1, max(.8, small - t[3]), ease_in) if f.t > t[3] else 4; lgv = v if n <= 4 else .3456 ** (n / 4); L = 800 * max(lgv, 0); a = f.p(four - .2, .5) * (1 - f.p(t[4] - .2, .3))
            f.fill(P_rect(-400, -60, 400, 10), (214, 218, 228), .8 * a); f.fill(P_rect(-400, -60, -400 + max(L, 1.5), 10), RED if f.t > small - .4 else BLUE, a)
            e = math.log10(max(lgv, 1e-300)) if n < 600 else n / 4 * math.log10(.3456); s = f"{lgv:.2f}" if n <= 4 else r"10^{%d}" % round(e); f.math(s, 0, 120, 92, RED if f.t > t[3] else BLUE, a=a); f.text(f"{int(n)} words", 0, 190, 46, GREY, a=a)
        if f.t > sm:                                    # logs laid head to tail
            x = 400
            for i, pv in enumerate(AP): q = f.p(sm + .3 + i * .25, .45); w = -math.log(pv) * 560; f.fill(P_rect(x - w * q, -60, x - 3, 10), (BLUE, (80, 120, 226), (43, 94, 221), (100, 138, 230))[i], ss(0, .2, q)); x -= w
            f.math(r"-1.06", 300, 110, 84, BLUE, p=f.p(sm + 1.2, .5)); f.text("every word, its own piece", -400, 104, 46, GREY, align="l", p=f.p(t[5], .8))
    f.dof(200, 1440, 4, 5)
    A = c_("pi", r"\pi(y\mid x)") + r"\;=\;" + c_("S", r"\prod_t") + r"\," + c_("pt", r"\pi(y_t\mid x,y_{<t})"); B = r"\log\," + c_("pi", r"\pi(y\mid x)") + r"\;=\;" + c_("S", r"\sum_t") + r"\,\log\," + c_("pt", r"\pi(y_t\mid x,y_{<t})"); flow(f, [(f.cue("given", 1) - .3, A), (lgc + .2, B)], W / 2, 330, 84, d=1.0, cols={"pt": BLUE})
    big(f, "how likely is all of it?", 330, -.1, t[1] + .1, 84, BLUE)
