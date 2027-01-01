"""The judge, in full: training a reward model, importance sampling, PPO, the KL leash, the perfect policy, DPO."""
from shots.mathkit import *

PALE = (128, 146, 190); N3, X3 = ("418", "398", "408"), (-290, 0, 290); sg = lambda v: 1 / (1 + np.exp(-v))


@shot
def a4_rmmath(f):
    t = [f.at(i) for i in range(8)]; sw, sub_, sq, one, pct, lo, rt, wr = f.cue("swap", 1), f.cue("subtract", 2), f.cue("S-curve,", 3) - .4, f.cue("one", 4), f.cue("73", 4), t[5], f.cue("right,", 6), f.cue("wrong,", 6)
    cam = f.cam((0, Cam(0, -260, 1.12, tilt=50, yaw=-16, cy=130)), (t[1], Cam(0, -300, 1.1, tilt=48, yaw=-10, cy=130)), (t[2] - .2, Cam(0, -330, 1.06, tilt=46, yaw=-6, cy=130)), (t[2] + .7, Cam(0, 830, 1.04, tilt=10, yaw=0, cy=0)), (t[7], Cam(0, 850, 1.03, tilt=8, cy=0)), (f.dur, Cam(0, 850, 1.07, tilt=6, roll=-1)))
    if f.t < t[2] + .6:
        k = f.p(sw - .1, .8, ease_io); stack(f, cam, 0, -260, n=9, w=460, d=300, z0=60, gap=42, p=f.p(-.2, 1.2), runs=[(sw + .9, 1.1)]); top = 60 + 9 * 42
        C = lambda dx, z: [(-230 + dx, -410, z), (230 + dx, -410, z), (230 + dx, -110, z), (-230 + dx, -110, z)]; f.poly3(cam, C(900 * k, top + 20 + 60 * k), (216, 196, 180), .7 * (1 - k)); f.ink3(cam, C(900 * k, top + 20 + 60 * k) + C(900 * k, top + 20 + 60 * k)[:1], RED, 3, 1, 1 - k, wob=.2)
        j = f.p(sw + .5, .6, overshoot); f.ball(cam, 0, -260, top + 60, 46 * j, ORANGE, shadow=0); x, y, _ = cam.pt(0, -260, top + 130); f.text("next word?" if k < .5 else "4.2", x, y - 10, 62, RED if k < .5 else ORANGE, a=abs(2 * k - 1))
    A = Axes(-400, 1100, 800, 640, (-4, 4), (0, 1.16)); d = 1.0
    if f.t > t[6] - .1: d = lerp(1.0, 3.2, f.p(rt - .5, .7, ease_io)); d = lerp(d, -2.4, f.p(wr - .4, .9, ease_io))
    if f.t < one: d = lerp(2.6, 1.0, f.p(one - .6, .8, ease_io))
    with f.sheet(cam):
        if f.t > t[2] - .3:
            for i, (s, c, v) in enumerate((("the one people picked", ORANGE, "r_w"), ("the one they didn't", GREY, "r_l"))):
                p = f.p(t[2] + .1 + i * .25, .5); y = 330 + i * 120; o = 1 - f.p(sq - .1, .4); scrawl(f, -420, y, 340, 31 + i, p, INK, 3, .55 * o); f.math(v, -10, y + 12, 84, c, p=p, a=o); f.text(s, 420, y + 10, 38, c, align="r", p=p, a=o); v = (2.4, 1.4)[i] * f.p(t[2] + .5 + i * .3, .9) + .05 * math.sin(f.t * 2.6 + i * 2); f.fill(P_rect(-420, y + 36, -420 + max(v, 0) * 170, y + 56), c, o)
            if f.t > sub_ + .2: u = f.p(sub_ + .3, .7); f.fill(P_rect(-420 + 1.4 * 170, 486, -420 + 1.4 * 170 + 170 * u, 506), ORANGE, .45 * (1 - f.p(sq - .1, .4))); f.text("the gap", -420 + 1.4 * 170 + 190, 508, 44, ORANGE, align="l", p=f.p(sub_ + .7, .5), a=1 - f.p(sq - .1, .4))
            f.ink(P_line(210, 380, 400, 380), INK, 3, 0)
        if f.t > sq - .3:
            A.frame(f, f.p(sq - .2, .8), "", "chance a person agrees", ycol=GREEN); f.text("gap in score", 0, 1210, 46, ORANGE, p=f.p(sq + .2, .5)); f.ink(P_line(*A.pt(-4, .5), *A.pt(4, .5)), GREY, 2, f.p(sq, .6), .4, dash=(10, 12)); f.ink(P_line(*A.pt(0, 0), *A.pt(0, 1)), GREY, 2, f.p(sq, .6), .4, dash=(10, 12)); A.plot(f, sg, GREEN, 9, f.p(sq + .1, 1.2))
            if f.t > one - .6:
                x, y = A.pt(d, sg(d)); xb, yb = A.pt(d, 0); f.ink(P_line(xb, yb, x, y), ORANGE, 4, f.p(one - .2, .5), .8, dash=(12, 10), wob=.1); f.ink(P_line(x, y, A.x0, y), GREEN, 4, f.p(one + .1, .6), .8, dash=(12, 10), wob=.1); f.dot(x, y, 17, GREEN, f.p(one - .2, .3)); f.text(f"{100 * sg(d):.0f}%", A.x0 + 14, y - 18, 58, GREEN, align="l", p=f.p(pct - .3, .5), halo=1); f.math(f"{d:+.1f}", xb, yb + 58, 46, ORANGE, p=f.p(one - .2, .4))
                g = (1 - sg(d))
                if f.t > t[6]: f.arrow(x, y - 26, x + 30 + 250 * g, y - 26 - 30 - 190 * g * .55, RED, 5 + 10 * g, f.p(t[6], .4), 22 + 16 * g); f.text("the push", x + 60 + 250 * g, y - 40 - 200 * g * .55, 46, RED, align="l" if d < 1.5 else "r", p=f.p(t[6] + .2, .5))
    f.dof(200, 1440, 4, 5)
    G = c_("R", "r_w") + r"\;-\;" + c_("l", "r_l"); SIG = r"P\;=\;" + c_("sig", r"\sigma(") + r"\," + c_("R", "r_w") + r"\;-\;" + c_("l", "r_l") + r"\," + c_("sig", ")"); LO = r"\text{loss}\;=\;" + c_("neg", r"-\log") + r"\;" + c_("sig", r"\sigma(") + r"\," + c_("R", "r_w") + r"\;-\;" + c_("l", "r_l") + r"\," + c_("sig", ")"); flow(f, [(sub_ - .2, G), (sq + .3, SIG), (lo, LO)], W / 2, 330, 96, cols={"l": GREY, "neg": RED})
    if f.t > f.cue("chance.", 5) - .1: f.math(r"-\log 0.73\;=\;0.31", W / 2, 440, 56, RED, p=f.p(f.cue("chance.", 5) - .1, .7), a=1 - f.p(t[6], .3))
    big(f, "how a judge is trained", 330, -.2, t[1] + .2, 88, INK); big(f, "a single number out", 330, f.cue("single", 1) - .1, t[2] - .2, 84, ORANGE); big(f, "Bradley and Terry, 1952", 440, f.cue("1952.", 7) - .3, 1e9, 54, ORANGE)


@shot
def a4_ratio(f):
    t = [f.at(i) for i in range(6)]; old, rw, tw, ex, dr, gi = f.cue("older", 2), f.cue("reweigh", 3), f.cue("Twice", 3), f.cue("exact.", 4), f.cue("drift", 5), f.cue("giant", 5)
    r = np.random.default_rng(6); xs = np.sort(np.clip(r.normal(0, 125, 30), -300, 300)); xs[-1] = 335; mv = 70 * f.p(f.cue("step,", 2) - .1, .9, ease_io) + 210 * f.p(dr - .1, 1.3, ease_io); S0 = 125.0; den = lambda x, m: np.exp(-(x - m) ** 2 / (2 * S0 * S0)); ratio = den(xs - 0, mv) / den(xs, 0); w = f.p(rw - .1, .8, ease_io); XX = np.linspace(-450, 450, 120); base = 0
    cam = f.cam((0, Cam(0, -70, 1.12, tilt=16, roll=-3)), (t[2], Cam(0, -80, 1.05, tilt=12, roll=-1)), (t[4], Cam(0, -50, 1.02, tilt=10, roll=1)), (f.dur, Cam(0, -45, 1.05, tilt=8, roll=-1)))
    with f.sheet(cam):
        f.ink(P_line(-460, base, 460, base), INK, 4, f.p(-.2, .7)); C = lambda m: np.c_[XX, base - 330 * den(XX, m)]; f.fill(np.vstack([C(0), [[450, base], [-450, base]]]), GREY, .12 * f.p(.2, .6)); f.ink(C(0), (120, 124, 132), 6, f.p(.0, 1.1), wob=.3)
        f.text("the old you", -210, -330, 50, GREY, p=f.p(.5, .6), a=1 - .4 * f.p(dr, .5))
        if f.t > old - 1.2: f.ink(C(mv), BLUE, 7, f.p(f.cue("step,", 2) - .1, 1.0), wob=.3); f.text("you, now", min(mv + 190, 345), -350, 54, BLUE, p=f.p(old, .5))
        for i, x in enumerate(xs):
            p = f.p(.5 + i * .035, .35); R0 = 11; R1 = R0 * lerp(1, min(float(ratio[i]), 60) ** .5, w); c = mixc(INK, ORANGE if ratio[i] > 1 else PALE, w); y = base + 64 + 34 * ((i * 7) % 3); big_ = ratio[i] > 12 and f.t > dr; f.dot(x, y + (R1 - R0) * .4, R1 * p, RED if big_ else c, .9 if not big_ else .85)
        f.text("answers already paid for", 0, base + 250, 46, INK, p=f.p(f.cue("costly", 0), .6), a=1 - f.p(rw - .3, .4))
        if tw - .2 < f.t < dr:                          # the sample that is now twice as likely
            i = int(np.argmin(abs(ratio - 2))); x = xs[i]; q = f.p(tw, .5); f.ink(P_line(x, base + 40, x, base - 330 * den(x, mv)), BLUE, 3.5, q, .8, dash=(9, 8), wob=.1); f.dot(x, base - 330 * den(x, 0), 10, GREY, q); f.dot(x, base - 330 * den(x, mv), 12, BLUE, q); f.text("× 2", x + 30, base + 210, 62, ORANGE, p=f.on("counts", .5, 3))
        if f.t > gi - .2: i = int(np.argmax(ratio)); f.text(f"× {ratio[i]:.0f}", xs[i] - 20, base + 262, 84, RED, p=f.p(gi - .1, .5))
    f.dof(200, 1440, 4, 5)
    IS = c_("E", r"\mathbb{E}_{\,\text{now}}[\,") + c_("A", "A") + c_("E", r"\,]") + r"\;=\;" + c_("E2", r"\mathbb{E}_{\,\text{old}}\big[") + r"\;" + c_("r", r"\frac{\pi_{\text{now}}}{\pi_{\text{old}}}") + r"\;" + c_("A", "A") + r"\;" + c_("E2", r"\big]")
    eq(f, IS, W / 2, 360, 84, parts={"E": f.p(t[3] + .1, .6), "A": f.p(t[3] + .2, .6), "": f.p(rw, .5), "E2": f.p(rw + .1, .6), "r": f.p(tw - .1, .7)}, cols={"E": BLUE, "E2": GREY}, focus={"r": f.between(gi - .2, f.dur + 2)} if f.t > gi - .2 else None)
    big(f, "answers are expensive", 360, f.cue("slow") - .2, t[1] + .5, 88, RED); big(f, "importance sampling", 505, f.cue("importance", 4) - .1, t[5] - .1, 70, GREEN); big(f, "the ratio", 505, gi, 1e9, 70, RED)


CL = c_("L", "L") + r"\;=\;" + c_("min", r"\min(") + r"\;" + c_("r", "r") + c_("A", "A") + c_("min", r"\,,\;") + c_("clip", r"\text{clip}(r,\,0.8,\,1.2)") + r"\," + c_("A2", "A") + c_("min", r"\;)")


@shot
def a4_clip(f):
    t = [f.at(i) for i in range(8)]; rat, ad, be, mi, gd, flat, bd, nof, ps, full = f.cue("ratio,", 1), f.cue("advantage.", 1), f.cue("Beside", 2), f.cue("smaller.", 3), t[4], f.cue("flat.", 4), t[5], f.cue("fence?", 5) if False else f.cue("no", 5), t[6], t[7]
    cam = f.cam((0, Cam(0, -200, 1.1, tilt=14, roll=-3)), (t[1], Cam(0, -200, 1.06, tilt=10, roll=-1)), (gd, Cam(0, -190, 1.02, tilt=9, roll=0)), (bd, Cam(0, -60, 1.02, tilt=8, roll=.5)), (ps, Cam(0, -50, 1.0, tilt=8, roll=0)), (f.dur, Cam(0, -50, 1.03, tilt=6, roll=-1))); K = {"A2": ORANGE, "L": INK}
    G1, G2 = Axes(-400, -225, 800, 290, (.5, 1.6), (.4, 1.5)), Axes(-400, 215, 800, 290, (.5, 1.6), (-1.7, -.4))
    with f.sheet(cam):
        for g, t0, name, col, fn in ((G1, gd - .2, "a good move", ORANGE, lambda r: np.minimum(r, np.clip(r, .8, 1.2))), (G2, bd - .2, "a bad move", RED, lambda r: np.minimum(-r, -np.clip(r, .8, 1.2)))):
            if f.t < t0: continue
            good = g is G1; g.frame(f, f.p(t0, .7), "ratio" if not good else "", "", xcol=BLUE); f.text(name, g.x0 + 24, g.y0 - g.h + 14, 52, col, align="l", p=f.p(t0 + .2, .5))
            f.math("A>0" if good else "A<0", g.x0 + 24, g.y0 - g.h + 76, 44, col, p=f.p(t0 + .4, .4), align="l")
            for v in (.8, 1.2): x, _ = g.pt(v, 0); act = (good and v > 1) or (not good and v < 1); f.ink(P_line(x, g.y0, x, g.y0 - g.h), BLUE, 6 if act else 3, f.p(t0 + .4, .6), 1 if act else .3, dash=None if act else (10, 12)); f.math(str(v), x, g.y0 + 46, 40, BLUE, p=f.p(t0 + .4, .5), a=1 if act else .5)
            g.plot(f, (lambda r: r) if good else (lambda r: -r), GREY, 3, f.p(t0 + .5, .6), .5, dash=(10, 10)); g.plot(f, fn, col, 9, f.p(t0 + .6, 1.0))
            w = lerp(.95, 1.45, ease_io(clamp((f.t - t0 - 1.3) / 1.7))) if good else lerp(1.0, 1.5, ease_io(clamp((f.t - t0 - 1.1) / 1.3))) - .55 * f.p(f.cue("pushed", 5), 1.4, ease_io); x, y = g.pt(w, fn(np.array(w)))
            if f.t > t0 + .9:
                f.dot(x, y, 18, INK); slope = (w < 1.2) if good else (w > .8)
                if slope: f.arrow(x, y - 34, x + (92 if good else -92), y - 34, col, 9, 1, 26)
                else: f.text("no push", x, y - 36, 48, BLUE, p=f.p(flat - .1, .4))
        if f.t > nof and f.t < full: f.text("no fence on this side", 220, -40, 42, RED, p=f.p(nof, .6), halo=1)
    f.dof(200, 1440, 4, 5)
    FULL = r"\class{L}{L}\;-\;c_1\,\class{V}{(V-R)^2}\;+\;c_2\,\class{H}{H[\pi]}"
    if f.t < full: fo = {"min": f.between(mi - .5, gd - .1)} if mi - .5 < f.t < gd else None; eq(f, CL, W / 2, 330, 84, parts={"L": f.p(t[1] - .2, .4), "": f.p(t[1] - .2, .4), "E": f.p(t[1], .5), "r": f.p(rat - .1, .4), "A": f.p(ad - .2, .4), "clip": f.p(be + .3, .9), "A2": f.p(be + .9, .4), "min": f.p(mi - .5, .5)}, cols=K, focus=fo)
    else: morph(f, CL, FULL, clamp((f.t - full) / .9), W / 2, 330, 84, W / 2, 330, 88, cols=K); f.text("the critic's error", 500, 405, 42, GREEN, p=f.on("critic,", .6, 7)); f.text("stay curious", 880, 405, 42, BLUE, p=f.on("curious,", .6, 7, lead=.5))
    drift(f, [c_("r", "r"), c_("A", "A"), c_("clip", r"\mathrm{clip}"), c_("min", r"\min"), c_("clip", "1.2"), c_("V", "V"), c_("beta", r"\varepsilon"), c_("clip", "0.8"), c_("H", "H")], t[1] - .1, (W / 2, 330), 5)
    big(f, "PPO, piece by piece", 340, -.1, t[1] - .3, 96, BLUE); s = f.between(be - .1, mi - .5); f.text("between 0.8 and 1.2, never outside", W / 2, 430, 46, BLUE, p=f.p(be + .9, .7), a=s); big(f, "whichever is smaller", 430, mi - .1, gd - .1, 62, RED); big(f, "a pessimist", 412, f.cue("pessimist.", 6) - .2, full - .1, 66, RED)
    if f.t < gd:                                        # the ratio on its rail, between the fences
        a = 1 - f.p(gd - .3, .3); v = 1 + .33 * math.sin((f.t - t[1]) * 1.25); u = lambda r: lerp(170, 910, (r - .5) / 1.1); p = f.p(t[1] + .2, .7); f.ink(P_line(170, 860, 910, 860), INK, 4, p, a); cl = v if f.t < be + .6 else clamp(v, .8, 1.2)
        for w in (.8, 1.2): q = f.p(be + .5, .5); f.ink(P_line(u(w), 740, u(w), 900), BLUE, 9, q, a); f.math(str(w), u(w), 980, 60, BLUE, p=q, a=a)
        f.dot(u(v), 860, 15, PALE, a * p); f.dot(u(cl), 860, 26, BLUE, a * p); f.text(f"ratio {v:.2f}", u(cl), 700, 52, BLUE, a=a * p, halo=1); f.text("half as likely", 170, 1060, 40, GREY, align="l", a=a * p); f.text("half again as likely", 910, 1060, 40, GREY, align="r", a=a * p)


REFP, NEWP = np.array([.5, .3, .2]), np.array([.2, .2, .6])


@shot
def a4_kl(f):
    t = [f.at(i) for i in range(6)]; dv, lg, avg, kl, goal, beta = f.cue("divide", 1), f.cue("log.", 1), f.cue("average", 2), f.cue("KL", 3), t[4], t[5]; mv = f.p(.3, 1.4, ease_io); q = REFP * (1 - mv) + NEWP * mv; be = .5 + .45 * math.sin((f.t - beta) * 1.3) if f.t > beta else .5
    if f.t > beta: m2 = .5 - .5 * be * 1.05; q = MA.softmax(np.log(REFP) + np.array([.0, .0, 1.0]) / lerp(.28, 3.0, be))
    cam = f.cam((0, Cam(0, -10, 1.06, tilt=50, yaw=-13, roll=-1, cy=90)), (t[2], Cam(0, 20, 1.0, tilt=47, yaw=-4, cy=100)), (f.dur, Cam(0, 20, 1.02, tilt=49, yaw=11, roll=1, cy=100))); HT = 620
    with f.sheet(cam):
        f.ink(P_line(-440, 118, 440, 118), INK, 4, f.p(-.2, .7))
        for i, x in enumerate(X3): f.text(N3[i], x, 196, 66, INK, p=f.p(.0 + i * .1, .5))
    for i, x in enumerate(X3):
        s = f.p(.0 + i * .12, .6, overshoot); f.box(cam, x - 96, -30, x - 6, 90, 0, REFP[i] * HT * s, (176, 180, 188), top=(206, 209, 214)); f.box(cam, x + 6, -30, x + 96, 90, 0, max(2, q[i] * HT * s), BLUE, top=mixc(BLUE, (255, 255, 255), .25))
    if t[1] < f.t < beta + .3:
        o = 1 - f.p(beta - .2, .4); LR = np.log(NEWP / REFP)
        for i, x in enumerate(X3): px, py, _ = cam.pt(x, 250, 0); p = f.p(lg - .5 + i * .18, .5); f.math(f"{LR[i]:+.2f}", px, py + 46, 54, RED if LR[i] > 0 else GREY, p=p, a=o); w = f.p(f.cue("new", 2) + i * .15, .5); f.math(r"\times\,%.1f" % NEWP[i], px, py + 112, 46, BLUE, p=w, a=o)
    f.dof(430, 1440, 4, 5)
    K1 = r"\log\frac{" + c_("pi", r"\pi(y)") + "}{" + c_("ref", r"\pi_{\mathrm{ref}}(y)") + "}"; K2 = c_("S", r"\sum_y") + r"\," + c_("pi", r"\pi(y)") + r"\,\log\frac{" + c_("pi", r"\pi(y)") + "}{" + c_("ref", r"\pi_{\mathrm{ref}}(y)") + "}"; K3 = c_("kl", r"\mathrm{KL}") + r"\;=\;" + K2; J1 = c_("J", "J") + r"\;=\;" + c_("E", r"\mathbb{E}") + "[" + c_("R", "R") + r"]\;-\;" + c_("beta", r"\beta") + r"\,\cdot\," + c_("kl", r"\mathrm{KL}(\pi\,\|\,\pi_{\mathrm{ref}})")
    flow(f, [(dv - .2, K1), (avg - .2, K2), (kl - .3, K3), (goal + .1, J1)], W / 2, 350, 92, cols={"ref": GREY}, focus={"beta": f.between(beta - .1, f.dur + 2)} if f.t > beta + .1 else None)
    big(f, "how far has it strayed?", 350, -.1, t[1] + .1, 88, RED); f.math(r"\mathrm{KL}\;=\;0.40", W / 2, 540, 66, RED, p=f.p(kl + .5, .6), a=1 - f.p(goal - .1, .3)); px, py, _ = cam.pt(-380, -30, REFP[0] * HT); f.text("before", px + 40, py - 30, 44, GREY, p=f.p(.5, .5), a=1 - f.p(t[2], .4)); px, py, _ = cam.pt(330, -30, NEWP[2] * HT); f.text("now", px, py - 34, 48, BLUE, p=f.p(1.2, .5), a=1 - f.p(t[2], .4))
    if f.t > beta: rail(f, 250, 830, 560, be, f.p(beta, .5), RED, "long leash", "short leash", r"\beta", size=40)


@shot
def a4_tilt(f):
    t = [f.at(i) for i in range(7)]; old, mu, sh, bo, sm, lar, cant = t[1], f.cue("e,", 2) - .3, t[3], f.cue("Boltzmann's", 4), f.cue("small", 5), f.cue("large", 5), f.cue("total", 6); n = 25; X = np.linspace(-430, 430, n); ref = np.exp(-((X + 150) / 190) ** 2) + .35 * np.exp(-((X - 250) / 120) ** 2); ref /= ref.sum(); rew = .5 + .5 * np.tanh((X - 130) / 150)
    b = .55
    if f.t > sm - .3: b = math.exp(lerp(math.log(.55), math.log(.1), f.p(sm - .2, .9, ease_io))); b = math.exp(lerp(math.log(b), math.log(5), f.p(lar - .2, 1.2, ease_io)))
    tl = ref * np.exp(rew / b); norm = tl / tl.sum(); k1, k2 = f.p(mu + .2, 1.1, ease_io), f.p(sh + .1, 1.0, ease_io); h = ref * (1 - k1) + ref * np.exp(rew / .55) * k1; h = h * (1 - k2) + norm * k2
    cam = f.cam((0, Cam(0, 0, .9, tilt=58, yaw=-20, cy=90)), (old, Cam(0, 0, .92, tilt=52, yaw=-9, cy=100)), (sh, Cam(0, 0, .9, tilt=50, yaw=0, cy=105)), (f.dur, Cam(0, 0, .92, tilt=52, yaw=10, cy=95)))
    sc = 2500
    with f.sheet(cam): f.ink(P_line(-480, 100, 480, 100), L_BLUE, 3, f.p(-.2, .8), .7)
    for i in range(n):
        hh = min(h[i] * sc, 1150) * f.p(old - .6 + i * .02 if f.t < old + 2 else -1, .6) if f.t > old - .7 else 0
        if hh > 1: c = mixc(L_BLUE, L_ORANGE, float(rew[i]) * k1); f.box(cam, X[i] - 15, 10, X[i] + 15, 70, 0, hh, c, .95, top=mixc(c, (255, 255, 255), .4), shadow=0)
        if k1 > 0 and i % 1 == 0: r0 = ref[i] * sc; f.ink3(cam, [(X[i] - 15, 72, r0), (X[i] + 15, 72, r0)], WHITE, 2.4, 1, .55 * k1, wob=0)
    with f.sheet(cam):
        P = np.c_[X, 320 - 130 * rew]; f.ink(P, L_ORANGE, 6, f.p(mu - .2, 1.0), wob=.2); f.text("the score", 440, 385, 54, L_ORANGE, align="r", p=f.p(mu, .6)); f.text("every possible answer", -460, 385, 44, WHITE, align="l", p=f.p(old, .7), a=.8)
    if f.t < old + 1.2:                                 # where it should end up, before we know how to get there
        G = ref * np.exp(rew / .55); G = G / G.sum() * sc; q = f.p(.0, 2.6, smooth); g3 = [(x, 40, h) for x, h in zip(X, G)]; f.ink3(cam, g3, L_GREEN, 7, q, 1 - f.p(old, .9), wob=.3); e = g3[min(n - 1, int(q * (n - 1)))]; px, py, _ = cam.pt(*e); f.dot(px, py, 13, L_GREEN, 1 - f.p(old, .9)); f.pulse(px, py, 2.4, 20, 420, 1.3, L_GREEN)
    f.dof(430, 1440, 4, 5)
    T1 = c_("ref", r"\pi_{\mathrm{ref}}(y)"); T2 = T1 + r"\;" + c_("R", r"e^{\,r(y)/\beta}"); T3 = c_("pi", r"\pi^{*}(y)") + r"\;=\;\frac{" + c_("one", "1") + "}{" + c_("Z", "Z") + r"}\," + T2
    flow(f, [(old, T1), (mu, T2), (sh + .1, T3)], W / 2, 350, 104, d=.9, cols={"ref": WHITE}, focus={"Z": f.between(cant - .3, f.dur + 2)} if f.t > cant - .2 else None)
    big(f, "the perfect policy", 350, .1, old - .2, 104, L_GREEN); big(f, "Boltzmann's law", 530, bo - .1, t[5] - .2, 76, L_ORANGE); eq(f, c_("Z", r"Z\;=\;\sum_y") + r"\;" + c_("ref", r"\pi_{\mathrm{ref}}(y)") + r"\,e^{\,r(y)/\beta}", W / 2, 560, 74, f.p(cant - .1, .9))
    if t[5] - .1 < f.t < t[6]: rail(f, 250, 830, 560, clamp(math.log(b / .1) / math.log(50)), f.p(t[5], .5) , L_RED, "grabs the best", "barely moves", r"\beta", a=1 - f.p(t[6] - .3, .3))


@shot
def a4_dpomath(f):
    t = [f.at(i) for i in range(7)]; tu, se, im, two, su, can, pu, end = f.cue("turn", 1), f.cue("secretly", 2), f.cue("impossible", 3), f.cue("two", 3), f.cue("Subtract", 4), f.cue("cancels.", 4), t[5], t[6]
    PW, PL = r"\pi^{*}(%s)", r"\pi_{\mathrm{ref}}(%s)"; A0 = c_("pi", PW % "y") + r"\;=\;\frac{1}{" + c_("Z", "Z") + r"}\," + c_("ref", PL % "y") + r"\;e^{\," + c_("R", "r(y)") + "/" + c_("beta", r"\beta") + "}"
    A1 = lambda y: c_("R", "r(%s)" % y) + r"\;=\;" + c_("beta", r"\beta") + r"\log\frac{" + c_("pi", PW % y) + "}{" + c_("ref", PL % y) + r"}\;+\;" + c_("beta", r"\beta") + r"\log " + c_("Z", "Z")
    DF = c_("R", r"r(w)-r(l)") + r"\;=\;" + c_("beta", r"\beta") + r"\log\frac{" + c_("pi", r"\pi(w)") + "}{" + c_("ref", PL % "w") + r"}\;-\;" + c_("beta", r"\beta") + r"\log\frac{" + c_("pi", r"\pi(l)") + "}{" + c_("ref", PL % "l") + "}"
    LD = r"\text{loss}\;=\;" + c_("neg", r"-\log") + r"\;" + c_("sig", r"\sigma\Big(") + c_("beta", r"\beta") + r"\log\frac{" + c_("pi", r"\pi(w)") + "}{" + c_("ref", PL % "w") + r"}\;-\;" + c_("beta", r"\beta") + r"\log\frac{" + c_("pi", r"\pi(l)") + "}{" + c_("ref", PL % "l") + "}" + c_("sig", r"\Big)"); K = {"ref": GREY, "beta": INK, "neg": RED}
    cam = f.cam((0, Cam(0, -300, 1.14, tilt=15, roll=-3)), (t[1] + .5, Cam(0, -330, 1.1, tilt=11, roll=-1)), (t[3], Cam(0, -260, 1.03, tilt=9, roll=0)), (pu, Cam(0, -60, 1.0, tilt=8, roll=1)), (f.dur, Cam(0, -25, 1.05, tilt=6, roll=-1)))
    sp = f.p(two - .5, .9, ease_io)
    with f.sheet(cam):
        d1 = 1 - .62 * f.p(su + 1.2, .6)
        if f.t < tu - .05: eq(f, A0, 0, -470, 88, f.p(t[1] - .2, .9), cols=K)
        elif sp <= 0: morph(f, A0, A1("y"), clamp((f.t - tu + .05) / 1.1), 0, -470, 88, 0, -470, 86, cols=K)
        else:
            for y, yy in (("w", -610), ("l", -370)): morph(f, A1("y"), A1(y), sp, 0, -470, 86, 0, yy, 78, d1, cols=K); f.text("the one they picked" if y == "w" else "the one they didn't", 0, yy + 104, 34, ORANGE if y == "w" else GREY, p=f.p(two + .2, .5), a=d1)
            f.math("-", -428, -474, 80, INK, p=f.p(su - .1, .3), a=d1); f.ink(P_line(-440, -220, 440, -220), INK, 4, f.p(su, .6), d1)
            for yy, y in ((-610, "w"), (-370, "l")):
                b = part_box(A1(y), "Z", 0, yy, 78); o = b[2] - 200; f.strike(b[0] - 130, b[3] + 14, b[2] + 14, b[1] - 12, f.p(can - .35, .45), 9, GREEN)
        if f.t > im - .2 and f.t < can: b = part_box(A1("y"), "Z", 0, -470, 86) if sp <= 0 else part_box(A1("w"), "Z", 0, lerp(-470, -610, sp), lerp(86, 78, sp)); frame_box(f, b, RED, f.p(im - .1, .5), 16, 5, 1 - f.p(two - .6, .3))
        if f.t > can + .1: eq(f, DF, 0, -80, 80, f.p(can + .15, 1.0), cols=K, a=1 - .6 * f.p(pu + 1.2, .6))
        if f.t > pu: morph(f, DF, LD, clamp((f.t - pu - .1) / 1.1), 0, -80, 80, 0, 170, 80, cols=K); b = (-448, 92, 448, 248); frame_box(f, b, BLUE, f.p(end, .9), 22, 6); f.pulse(0, 170, end + .2, 200, 1100, 1.7, BLUE)
        f.text("direct preference optimisation", 0, 332, 54, BLUE, p=f.p(end + .4, .9))
    f.dof(200, 1440, 4, 5)
    drift(f, [c_("pi", r"\pi^{*}"), c_("R", "r"), c_("ref", r"\pi_{\mathrm{ref}}"), c_("beta", r"\beta"), r"\log", c_("Z", "Z")], t[1], (W / 2, 560), 8, cols=K)
    big(f, "a lovely trick", 480, -.1, t[1] - .25, 120, ORANGE); big(f, "every policy is secretly a reward model", 940, se - .5, im - .3, 60, ORANGE)
