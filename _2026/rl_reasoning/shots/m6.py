"""The workshop, in full: the code, the recipe, the cracks in GRPO, GSPO, tools, judges that think, on-policy distillation."""
from shots.mathkit import *

PALE = (128, 146, 190)
CODE = ("for x in problems:", "    y   = policy.sample(x, n=16)", "    old = policy.logp(x, y)", "    r   = verify(x, y)", "    A   = (r - r.mean()) / r.std()", "    for _ in range(epochs):", "        new   = policy.logp(x, y)", "        ratio = exp(new - old)", "        free  = ratio * A", "        held  = clip(ratio, 0.8, 1.2) * A", "        gain  = min(free, held) - beta * kl(new, ref)", "        loss  = -gain.mean()", "        loss.backward(); opt.step(); opt.zero_grad()")


@shot
def a6_code(f):
    t = [f.at(i) for i in range(7)]; mk, sb, rd, mi, fe, sm, le, fl, st, ag = f.cue("Mark", 2), f.cue("Subtract", 2), f.cue("Read", 3), f.cue("minus", 3), f.cue("fences.", 4), f.cue("smaller", 4), f.cue("leash.", 4), f.cue("flip", 5), f.cue("step,", 5), f.cue("again.", 5); Y0, DY = -545, 57
    # which lines are lit, and when
    when = [(t[1] - .1, (0,), INK), (f.cue("write", 1) - .1, (1, 2), BLUE), (mk - .1, (3,), GREEN), (sb - .1, (4,), ORANGE), (rd - .1, (6,), BLUE), (mi - .2, (7,), BLUE), (t[4] - .1, (8, 9), BLUE), (sm - .2, (10,), RED), (fl - .2, (11,), ORANGE), (st - .2, (12,), ORANGE), (ag - .2, (0, 5), INK), (t[6], tuple(range(13)), GREEN)]
    cur = [w for w in when if f.t >= w[0]]; cur = cur[-1] if cur else (0, (), INK); yy = lambda k: Y0 + k * DY
    keys = [(0, Cam(0, -165, .98, tilt=22, roll=-4))] + [(w[0] + .5, Cam(0, lerp(-165, yy(np.mean(w[1])), .09), 1.0, tilt=9, roll=(-1) ** i * .7)) for i, w in enumerate(when)] + [(f.dur, Cam(0, -165, 1.04, tilt=7, roll=-1))]; cam = f.cam(*keys)
    with f.card(cam, 0, -192, 990, 860, 8, 0, (252, 252, 249), f.p(-.3, .7)): pass
    with f.sheet(cam, 8):
        for k, s in enumerate(CODE):
            lit = k in cur[1]; u = f.p(.1 + k * .07, .45, clamp); pr = [w for w in when if f.t >= w[0]]; was = k in pr[-2][1] if len(pr) > 1 else True; a = lerp(1 if was else .3, 1 if lit or not pr else .3, f.p(cur[0], .4) if pr else 1)
            if lit and f.t < t[6]: q = f.p(cur[0], .35); f.fill(P_rect(-478, yy(k) - 40, -478 + 956 * q, yy(k) + 18), cur[2], .13)
            lead = len(s) - len(s.lstrip()); f.typed(s.strip(), -460 + lead * 11, yy(k), 36, cur[2] if lit else INK, n=len(s) * u, a=a)
            if f.t > t[6]: f.tick(462, yy(k) - 12, 12, f.p(t[6] + .3 + k * .09, .25), 5)
        if f.t > ag - .2 and f.t < t[6] + .3: f.arrow(440, yy(12) - 40, 440, yy(0), ORANGE, 6, f.p(ag - .1, .8), 24, 1 - f.p(t[6], .3), bend=-.05)
    f.dof(200, 1440, 4, 5)
    AD = c_("A", "A") + r"\;=\;\frac{" + c_("R", "r") + r"\;-\;\class{mu}{\mathrm{mean}}}{\class{sd}{\mathrm{std}}}"; RT = c_("r", r"\text{ratio}") + r"\;=\;e^{\,\log\class{pi}{\pi}\,-\,\log\class{old}{\pi_{\mathrm{old}}}}"; FR = c_("r", "r") + c_("A", "A") + r"\quad\text{or}\quad\class{clip}{\mathrm{clip}(r)}\," + c_("A", "A"); G = c_("min", r"\min(") + c_("r", "r") + c_("A", "A") + r",\;\class{clip}{\mathrm{clip}(r)}\," + c_("A", "A") + c_("min", ")") + r"\;-\;\class{beta}{\beta}\,\class{kl}{\mathrm{KL}}"
    flow(f, [(t[1] + .2, r"y_1,\dots,y_{16}\;\sim\;\class{pi}{\pi}(\,\cdot\mid x)"), (sb, AD), (rd + .2, RT), (t[4], FR), (sm - .1, G), (fl - .1, r"\text{loss}\;=\;\class{neg}{-}\,J"), (st - .1, r"\theta\;\leftarrow\;\theta\;-\;\class{a}{\alpha}\,\nabla\,\text{loss}")], W / 2, 290, 84, a=1 - f.p(t[6] - .1, .4), cols={"old": GREY, "neg": ORANGE}); big(f, "the whole workshop, as code", 290, -.1, t[1] - .1, 76, INK); big(f, "you can read every line", 290, t[6] + .1, 1e9, 84, GREEN)


@shot
def a6_recipe(f):
    t = [f.at(i) for i in range(5)]; few, good, raw_, tr, hp = f.cue("thousand", 1), f.cue("good", 3), f.cue("raw", 3), f.cue("true,", 4), f.cue("helpful.", 4); X = [0, 1000, 2000, 3000]; z = lambda i, dz=0: Cam(X[i] + (0 if i < 3 else 20), -20, 1.0 + dz, tilt=50, yaw=(-10, 9, -8, 10)[i], roll=(-1, 1, -1, 1)[i], cy=40)
    cam = f.cam((0, Cam(1350, 60, .3, tilt=40, yaw=-12)), (t[1] - .5, Cam(1480, 60, .31, tilt=42, yaw=-6)), (t[1] + .5, z(0)), (t[2] - .2, z(0, .05)), (t[2] + .6, z(1)), (t[3] - .2, z(1, .05)), (t[3] + .6, z(2, -.02)), (t[4] - .2, z(2, .03)), (t[4] + .6, z(3, -.02)), (f.dur, z(3, .06)))
    far = f.t < t[1]; NM = ("cold start", "reinforcement learning", "write, sort, learn", "one last round"); CO = (BLUE, ORANGE, GREEN, ORANGE)
    with f.sheet(cam):
        f.ink(P_line(-500, 0, 3500, 0, 90), INK, 7 if far else 4, f.p(-.3, 1.6, clamp), 1, wob=.6)
        for i, x in enumerate(X): o = 1 - f.p(t[1] - .1, .5); f.dot(x, 0, 90, CO[i], o * f.p(.2 + i * .25, .4)); f.text(str(i + 1), x, 340, 300, CO[i], p=f.p(.3 + i * .25, .5), a=o)
        if t[2] - .4 < f.t < t[3] + .5:                 # the loop: try, mark, change
            x = X[1]; q = f.p(t[2], .9); R = 250; f.ink(P_arc(x, 0, R, -200, 140, 80), ORANGE, 8, q); a = math.radians(140); f.arrow(x + R * math.cos(a) + 30, -(-R * math.sin(a)) + 26, x + R * math.cos(a) - 4, R * math.sin(a) - 4, ORANGE, 8, q, 34)
    def col(u): return mixc((170, 174, 184), BLUE, u)
    if not far:
        b = f.p(few - .2, 1.2); x = X[0]; n = 14
        if f.t < t[2] + .5:
            for i in range(n):                          # a few worked examples settle on the raw model
                a = i * 2.4; u = f.p(t[1] + .1 + i * .11, .9, ease_io); r0 = 330 * (1 - u) + 40 * u; hx, hy = x + r0 * math.cos(a), r0 * .8 * math.sin(a)
                if u < 1:
                    with f.card(cam, hx, hy, 130, 90, 40 + 260 * math.sin(math.pi * u), a * 20 % 30 - 15, a=(1 - ss(.8, 1, u)) * f.p(t[1] - .2, .4)): [f.ink(P_line(-45, -22 + 20 * k, 45 - 18 * (k == 2), -22 + 20 * k, 5), BLUE, 5, 1, 1, wob=.5) for k in range(3)]
            f.ball(cam, x, 0, 84, 84, col(.55 * b))
        if t[2] - .4 < f.t < t[3] + .5:
            x = X[1]; v = clamp((f.t - t[2]) / (t[3] - t[2])); f.ball(cam, x, 0, 84 + 16 * v, 84 + 16 * v, col(.55 + .45 * v))
            for k in range(9):
                a = math.radians(-190 + ((f.t - t[2]) * 95 + k * 40) % 330); ok = (k * 7 % 9) / 9 < .3 + .6 * v; px, py, kk = cam.pt(x + 250 * math.cos(a), 250 * math.sin(a), 26); f.dot(px, py, 30 * kk, GREEN if ok else RED, f.p(t[2] + .2, .5)); (f.tick if ok else f.cross)(px, py, 12 * kk, f.p(t[2] + .2, .5), 5, WHITE)
        if t[3] - .4 < f.t < t[4] + .5:
            x = X[2]; f.ball(cam, x - 330, 30, 90, 90, BLUE); L = f.p(raw_ - .1, 1.6); f.ball(cam, x + 340, 30, 84, 84, col(.9 * L)); px, py, _ = cam.pt(x + 340, 30, 210); f.text("the raw model", px - 20, py, 44, INK, p=f.p(raw_ - .2, .5), halo=1)
            for i in range(20):
                u = f.p(t[3] + .2 + i * .09, .7, ease_io); gx, gy = x - 120 + (i % 4) * 82, -210 + (i // 4) * 108; ok = (i * 7) % 20 not in (0, 3, 5, 9, 12, 16); cx, cy = lerp(x - 330, gx, u), lerp(30, gy, u); m = f.p(good - .7 + i * .035, .3); gz, al = 20 + 160 * math.sin(math.pi * u), min(1, u * 4)
                if ok: v = f.p(raw_ - .2 + i * .05, .7, ease_io); cx, cy, gz = lerp(cx, x + 340, v), lerp(cy, 30, v), gz + 190 * math.sin(math.pi * v); al *= 1 - ss(.85, 1, v)
                else: al *= 1 - .85 * m
                if al > .01:
                    with f.card(cam, cx, cy, 70, 92, gz, (i * 37) % 9 - 4, a=al, shadow=.2): [f.ink(P_line(-24, -28 + 15 * k, 24, -28 + 15 * k, 4), BLUE, 3.5, 1, .8, wob=.4) for k in range(3)]; (f.tick if ok else f.cross)(6, 20, 17, m, 7)
        if f.t > t[4] - .4:
            x = X[3]; u = f.p(t[4] + .3, max(.8, hp + .6 - t[4]), ease_io); bx = lerp(x - 400, x + 330, u); gs = [(x - 130, GREEN, "what's true", tr), (x + 130, ORANGE, "what's helpful", hp)]
            for gx, c, lab, t0 in gs: f.box(cam, gx - 22, -190, gx + 22, -130, 0, 300, c, f.p(t[4], .5), shadow=.2)
            f.ball(cam, bx, 0, 92, 92, BLUE)
            for gx, c, lab, t0 in gs: f.box(cam, gx - 22, 130, gx + 22, 190, 0, 300, c, f.p(t[4], .5), shadow=.2); f.box(cam, gx - 26, -195, gx + 26, 195, 300, 340, c, f.p(t[4], .5), shadow=0); px, py, _ = cam.pt(gx, 0, 380); f.text(lab, px + (-90 if c == GREEN else 90), py - 14 - (0 if c == GREEN else 70), 52, c, p=f.p(t0 - .3, .5), halo=1)
    f.dof(330, 1440, 5, 5)
    big(f, "four stages", 360, -.2, t[1] - .2, 120, ORANGE)
    for i in range(4): a1 = t[i + 2] - .15 if i < 3 else 1e9; big(f, f"{i + 1}. {NM[i]}", 330, t[i + 1], a1, 84, CO[i]); big(f, ("a few thousand worked examples", "only on problems a program can check", "the good ones are kept", "verifiers and reward models")[i], 405, t[i + 1] + .6, a1, 48, GREY)


@shot
def a6_cracks(f):
    t = [f.at(i) for i in range(7)]; ln, lg, ra, sp, lo, tk, fe, sk = f.cue("length.", 1), f.cue("long", 1), f.cue("ramble.", 2), f.cue("spread", 3), f.cue("shout", 3), f.cue("takes", 4), f.cue("raises", 5), f.cue("skips", 6)
    F1 = r"\frac{1}{G}\sum_i\;\class{len}{\frac{1}{|o_i|}}\;\sum_t\;\min\big(\class{r}{r_t}\class{A}{A_i},\;\class{clip}{\mathrm{clip}(r_t,\,0.8,\,1.2)}\,\class{A}{A_i}\big)"; F2 = r"\class{A}{A_i}\;=\;\frac{\class{R}{r_i}-\class{mu}{\mathrm{mean}}}{\class{sd}{\mathrm{std}}}"; X0 = W / 2
    cam = f.cam((0, Cam(0, -40, 1.14, tilt=16, roll=-3)), (t[1], Cam(0, -80, 1.06, tilt=12, roll=-1)), (t[2], Cam(0, -60, 1.0, tilt=11, roll=1)), (t[3], Cam(0, -60, 1.02, tilt=10, roll=0)), (t[4] - .1, Cam(0, -60, 1.04, tilt=9, roll=-.5)), (t[4] + .7, Cam(0, -40, 1.0, tilt=10, roll=1)), (t[5] - .1, Cam(0, -40, 1.05, tilt=9, roll=1)), (t[5] + .6, Cam(0, -60, 1.0, tilt=9, roll=-1)), (f.dur, Cam(0, -60, 1.06, tilt=7, roll=0)))
    with f.sheet(cam):
        o = f.between(t[1] - .1, t[2] + .2)
        if f.t < t[1] + .2: [scrawl(f, -380, -220 + i * 62, 760 - 260 * (i == 6), 50 + i, f.p(-.2 + i * .16, 1.1), INK, 3.4, .5 * (1 - f.p(t[1] - .1, .3))) for i in range(7)]
        if o > 0:                                       # the same mistake, short and long: the push per word
            for j, (n, y, lab) in enumerate(((8, -235, "a short wrong answer"), (64, 95, "a long wrong answer"))):
                p0 = (t[1] + .1, lg - .3)[j]; f.text(lab, -420, y - 66, 52, INK, align="l", p=f.p(p0, .5), a=o); per = 16; gap = 840 / per; h = 165 * 8 / n
                for i in range(n): x, yy = -420 + (i % per) * gap, y + (i // per) * 62; q = f.p(p0 + .15 + i * .012, .3); f.fill(P_rect(x, yy - 26, x + (gap - 12) * q, yy), BLUE, .35 * o if q > 0 else 0); w = f.p((ln if j == 0 else lg + .2) + i * .012, .4); f.arrow(x + gap / 2 - 6, yy + 4, x + gap / 2 - 6, yy + 4 + max(h, 14), RED, 9 if j == 0 else 3, w, 22 if j == 0 else 9, o)
                f.text(("÷ 8 words", "÷ 64 words")[j], 420, y - 66, 48, RED, align="r", p=f.p((ln, lg + .5)[j], .5), a=o)
        o = f.between(t[2], t[3] + .1)
        if o > 0:                                       # rambling
            f.ball(cam, 0, 0, 0, 1, a=0); k = int(clamp((f.t - t[2]) / max(.1, t[3] - t[2] - .4)) * 15) + 1; [scrawl(f, -420, -330 + i * 44, 840, 90 + i, f.p(t[2] - .1 + i * .15, .5), mixc(INK, RED, i / 14), 3.2, .75 * o) for i in range(min(k, 15))]; f.text("and another thing…", 380, 335, 64, RED, align="r", p=f.p(ra - .3, .7), a=o)
        o = f.between(t[3], t[4])
        if o > 0:                                       # 1/spread against the share that's right
            A = Axes(-400, 210, 800, 480, (0, 1), (0, 4.4)); A.frame(f, f.p(t[3], .7) * min(1, o * 1.2), "", "how loud the group is", ycol=RED); fn = lambda p: 1 / np.sqrt(np.maximum(p * (1 - p), 1e-4)); C = np.array([A.pt(p, fn(p)) for p in np.linspace(.0585, .9415, 120)]); f.ink(C, RED, 9, f.p(t[3] + .3, 1.1), o, wob=.3); f.text("the hardest", -400, 272, 48, INK, align="l", p=f.p(f.cue("hardest", 3) - .2, .5), a=o); f.text("the easiest", 400, 272, 48, INK, align="r", p=f.p(f.cue("easiest", 3) - .2, .5), a=o)
            v = .5 + .44 * math.sin((f.t - lo) * 2.0 + .2) if f.t > lo - .1 else .5; x, y = A.pt(v, fn(v)); f.dot(x, y, 22, INK, o * f.p(t[3] + 1.2, .4)); f.ink(P_line(x, A.y0, x, y), RED, 4, 1, .5 * o, dash=(10, 10), wob=.1)
        o = f.p(t[5] + .1, .5)
        if o > 0:                                       # the upper fence climbs
            up = f.p(fe - .1, .9, ease_io); hi = lerp(1.2, 1.28, up); u = lambda r: -400 + 800 * (r - .7) / .7; g = 1 - f.p(t[6] - .1, .4); y = 120; f.ink(P_line(-430, y, 430, y), INK, 4, o, g); f.text("odds then", u(1), y + 64, 42, GREY, p=o, a=g); f.ink(P_line(u(1), y - 14, u(1), y + 14), GREY, 5, o, g)
            for r, c in ((.8, BLUE), (hi, ORANGE)): f.ink(P_line(u(r), y - 270, u(r), y + 30), c, 11, o, g); f.math(f"{r:.2f}" if c == ORANGE else "0.8", u(r), y - 296, 76, c, a=g * o)
            if up > 0: f.ink(P_line(u(1.2), y - 270, u(1.2), y + 30), GREY, 4, 1, .5 * g, dash=(12, 12)); f.fill(P_rect(u(1.2), y - 250, u(hi), y), ORANGE, .14 * g)
            grow = lerp(1.0, hi, f.p(t[5] + .5, 1.2, ease_io)); f.dot(u(grow), y - 110, 30, BLUE, g * o); f.text("a rare word", u(grow) - 46, y - 96, 50, BLUE, align="r", a=g * o, halo=1); f.pulse(u(1.28), y - 110, f.cue("grow.", 5) - .1, 30, 400, 1.1, ORANGE)
        if f.t > t[6] - .1:
            for j, v in enumerate((1, 0)):
                y = -170 + j * 260; xs = [-350 + i * 100 for i in range(8)]; [(f.dot(x, y, 38 * f.p(t[6] + i * .04 + j * .2, .35, overshoot), GREEN if v else RED), f.math(str(v), x, y + 17, 50, WHITE, p=f.p(t[6] + .1 + i * .04 + j * .2, .3))) for i, x in enumerate(xs)]; f.strike(-420, y + 40, 420, y - 40, f.p(sk + .2 + j * .35, .5), 9, INK); f.text("skip", 420, y + 100, 60, INK, align="r", p=f.p(sk + .3 + j * .35, .4))
    if t[4] - .2 < f.t < t[5] + .2: f.page(cam, "drgrpo_title", 0, 185, 820, -1, 4, {"title": f.p(t[4] + .2, .8), "drgrpo": f.p(tk + .6, .8)}, a=f.between(t[4], t[5] - .1, .35), shadow=.3)
    f.dof(200, 1440, 4, 5)
    if t[4] - .2 < f.t < t[5] + .2: o = f.between(t[4], t[5] - .1, .3); g = skia.GradientShader.MakeLinear([skia.Point(0, 560), skia.Point(0, 660)], [rgba((240, 241, 238), o), rgba((240, 241, 238), 0)]); f.c.drawRect(skia.Rect(0, 0, W, 660), skia.Paint(Shader=g))
    fo = {"len": max(f.between(ln - .3, t[3] - .2), f.between(tk - .2, t[5] - .2) if f.t > tk - .3 else 0), "clip": f.between(t[5] + .1, t[6])} if f.t > ln - .3 else None
    if fo and max(fo.values()) <= 0: fo = None
    sd = max(f.between(sp - .3, t[4] - .2), f.between(tk - .2, t[5] - .2)); K = {"len": RED if f.t > ln - .3 else INK, "sd": RED if f.t > sp - .3 else BLUE}; eq(f, F1, X0, 310, 92, f.p(f.cue("cracks") - .6, 1.1), cols=K, focus=fo); eq(f, F2, X0, 470, 72, f.p(f.cue("GRPO.") - .2, .8), cols=K, focus={"sd": sd} if sd > 0 else None, a=1 - f.p(t[5] - .1, .3))
    if f.t > tk - .2:
        for F, part, y, s, d in ((F1, "len", 310, 92, 0), (F2, "sd", 470, 72, .35)): b = part_box(F, part, X0, y, s); f.strike(b[0] - 14, b[3] + 10, b[2] + 14, b[1] - 10, f.p(tk + d, .45), 8, GREEN, 1 - (f.p(t[5] - .1, .3) if part == "sd" else 0))


@shot
def a6_gspo(f):
    t = [f.at(i) for i in range(4)]; st, one, av = f.cue("strange", 1), f.cue("one", 2), f.cue("averaged", 2); WS, RR = ("so", "it", "is", "hence", "408"), np.array([1.1, .9, 1.0, 3.2, 1.0]); G = float(np.exp(np.log(RR).mean())); X = np.linspace(-360, 360, 5); u = f.p(av - .2, 1.3, ease_io)
    j = lambda i: 1 + .09 * math.sin(f.t * (5 + i) + i * 2) * (1 - f.p(st - .3, .4)); v = np.array([lerp(j(i), RR[i], f.p(st - .25 + (i != 3) * .1, .55, overshoot)) for i in range(5)]); h = (v * (1 - u) + G * u) * 190
    cam = f.cam((0, Cam(0, -10, 1.06, tilt=50, yaw=-14, roll=-1, cy=150)), (t[1], Cam(0, -10, 1.0, tilt=47, yaw=-6, cy=170)), (t[2], Cam(0, -10, 1.0, tilt=46, yaw=3, cy=170)), (t[3] - .1, Cam(0, -10, 1.02, tilt=47, yaw=9, cy=170)), (t[3] + .8, Cam(*f.page_xy("gspo_title", 850, 560, 0, 1900, 1100), 1.16, tilt=12, roll=1, cy=-120)), (f.dur, Cam(*f.page_xy("gspo_title", 850, 590, 0, 1900, 1100), 1.24, tilt=9, roll=.5, cy=-120)))
    with f.sheet(cam): f.ink(P_line(-460, 118, 460, 118), INK, 4, f.p(-.2, .7)); [f.text(w, x, 200, 56, RED if i == 3 and f.t > st else INK, p=f.p(.0 + i * .1, .5)) for i, (w, x) in enumerate(zip(WS, X))]
    if f.t < t[3] + .7:
        columns(f, cam, X, h * f.p(.0, .7), [mixc(BLUE, RED, f.p(st - .2, .4) * (1 - u)) if i == 3 else mixc(PALE, BLUE, u) for i in range(5)], 58)
        for i, x in enumerate(X): px, py, _ = cam.pt(x, -30, h[i]); f.text(f"{h[i] / 190:.1f}" if u < .5 else f"{h[i] / 190:.2f}", px, py - 20, 58 if i == 3 and u < .5 else 46, RED if i == 3 and f.t > st and u < .5 else BLUE, a=f.p(.5, .4) * abs(2 * u - 1))
    if f.t > t[3] - .3: f.page(cam, "gspo_title", 0, 1900, 1100, 1, 4, {"title": f.p(t[3] + .4, .8), "qwen3": f.p(f.cue("Qwen3", 3) - .3, .9)}, shadow=.3)
    f.dof(430, 1440, 4, 5)
    A = r"\class{r}{r_t}\;=\;\frac{\class{pi}{\pi(y_t)}}{\class{old}{\pi_{\mathrm{old}}(y_t)}}"; B = r"\class{s}{s}\;=\;\bigg(\frac{\class{pi}{\pi(y)}}{\class{old}{\pi_{\mathrm{old}}(y)}}\bigg)^{\class{len}{1/|y|}}"; flow(f, [(t[1] - .2, A), (one - .3, B)], W / 2, 330, 96, a=1 - f.p(t[3] - .2, .3), cols={"old": GREY, "s": BLUE, "len": GREEN}); big(f, "the last crack", 330, -.2, t[1] - .4, 110, RED); big(f, "one ratio for the whole answer", 480, av - .1, t[3] - .2, 54, GREEN)


TOK = (("I'll", 1), ("look", 1), ("it up.", 1), ("Everest:", 0), ("8,849", 0), ("metres", 0), ("So:", 1), ("8,849.", 1))


@shot
def a6_tools(f):
    t = [f.at(i) for i in range(5)]; web, rd, wor, zero, one_, loop = f.cue("web,", 1), f.cue("read", 1), f.cue("world", 2), f.cue("Zero", 3), f.cue("one", 3), t[4]; POS = [(-330, -330), (-170, -330), (20, -330), (-300, -60), (-85, -60), (130, -60), (-330, 210), (-140, 210)]; T0 = [.2, .6, 1.0, rd - .2, rd + .05, rd + .3, rd + 1.0, rd + 1.3]
    cam = f.cam((0, Cam(-80, -230, 1.2, tilt=18, roll=-3)), (t[1], Cam(0, -170, 1.06, tilt=13, roll=-1)), (t[2], Cam(0, -90, 1.0, tilt=12, roll=1)), (loop - .2, Cam(0, -80, 1.02, tilt=10, roll=0)), (loop + .7, Cam(0, 1500, 1.0, tilt=12, roll=-1)), (f.dur, Cam(0, 1500, 1.06, tilt=9, roll=1)))
    ms = f.p(t[3] - .1, .5)
    if f.t < loop + .7:
        z = f.p(f.cue("act.", 0) - .2, .6, overshoot); f.box(cam, 300, -200, 450, -40, 0, 150 * z, (120, 126, 138), min(1, z), top=(178, 184, 196)); px, py, k = cam.pt(372, 40, 0); f.text("the world", px - 8, py + 6, 50, GREY, p=f.p(f.cue("act.", 0), .5), halo=1)
        with f.sheet(cam):
            for i, (s, m) in enumerate(TOK):
                x, y = POS[i]; w = text_w("cap", 52, s) + 34; p = f.p(T0[i], .45); c = BLUE if m else mixc(GREY, RED, f.p(wor, .5) * .8)
                if p > 0: f.fill(P_rect(x - w / 2, y - 50, x - w / 2 + w * p, y + 22), c, .13 if m else .16); f.text(s, x, y, 52, c, "cap", p=p); q = f.p((one_ if m else zero) - .1 + i * .05, .4); f.math(str(m), x, y + 92, 66, GREEN if m else RED, p=q)
            f.arrow(110, -338, 350, -212, BLUE, 6, f.p(web - .2, .6), 24, bend=-.2); f.arrow(330, -60, 215, -74, GREY, 6, f.p(rd - .4, .5), 24)
    if f.t > loop - .3:
        with f.sheet(cam):
            R = 300; wd = (("Act.", -90, BLUE), ("Look.", 30, INK), ("Score.", 150, ORANGE)); f.ink(P_arc(0, 1500, R, -60, 270, 110), GREY, 5, f.p(loop, 1.2, smooth), .5)
            for i, (s, a, c) in enumerate(wd): t0 = f.cue(s, 4); x, y = R * math.cos(math.radians(a)), 1500 + R * math.sin(math.radians(a)); f.dot(x, y, 104 * f.p(t0 - .15, .45, overshoot), (246, 247, 245)); f.text(s, x, y + 26, 100, c, p=f.p(t0 - .15, .45)); a0 = a + 26; f.arrow(R * math.cos(math.radians(a + 52)), 1500 + R * math.sin(math.radians(a + 52)), R * math.cos(math.radians(a + 66)), 1500 + R * math.sin(math.radians(a + 66)), INK, 7, f.p(t0 + .2, .4), 30)
            a = math.radians(-90 + (f.t - f.cue("Score.", 4)) * 110); g = f.p(f.cue("Score.", 4), .4); f.dot(1.0 * (R - 0) * math.cos(a), 1500 + R * math.sin(a), 20 * g, ORANGE)
    f.dof(200, 1440, 4, 5)
    M = r"\nabla J\;=\;\class{S}{\sum_t}\;\class{m}{m_t}\;\class{A}{A_t}\;\nabla\log\,\class{pi}{\pi(y_t)}"; eq(f, M, W / 2, 330, 92, f.p(t[3] - .1, .9), 1 - f.p(loop - .1, .3), cols={"m": RED, "S": INK}, focus={"m": f.between(zero - .2, one_ + 1.0)} if zero - .2 < f.t < one_ + 1.3 else None); big(f, "thinking, then acting", 330, -.1, t[1] - .1, 92, BLUE); big(f, "the world wrote these", 330, wor - .2, t[3] - .2, 88, RED); big(f, "every action is a word", 330, f.cue("every", 4) - .2, 1e9, 92, BLUE)


@shot
def a6_genver(f):
    t = [f.at(i) for i in range(7)]; no, th, gv, wr, vd, chk, rub, each, who, w1, w2, w3, own = f.cue("No", 0), f.cue("think,", 1), f.cue("generative", 2), f.cue("writes", 2), f.cue("verdict.", 2), f.cue("checklist,", 3), f.cue("rubric.", 3), f.cue("Each", 3), t[4], f.cue("One", 5), f.cue("one", 5), f.cue("one", 5, 1), f.cue("own", 6)
    cam = f.cam((0, Cam(0, -120, 1.14, tilt=18, roll=-3)), (t[1], Cam(0, -90, 1.03, tilt=13, roll=-1)), (t[3] - .2, Cam(0, -80, 1.03, tilt=11, roll=1)), (t[3] + .6, Cam(1400, -80, 1.0, tilt=12, roll=-1)), (who - .2, Cam(1400, -80, 1.04, tilt=10, roll=0)), (who + .7, Cam(2800, 0, .94, tilt=50, yaw=-16, cy=60)), (t[6] - .1, Cam(2800, 0, 1.0, tilt=50, yaw=12, cy=60)), (t[6] + .7, Cam(4200, -90, 1.02, tilt=12, roll=1)), (f.dur, Cam(4200, -90, 1.08, tilt=9, roll=-1)))
    TH = ("Step one holds.", "Step two divides by x.", "But x could be zero here.", "So the proof breaks.")
    if f.t < t[3] + .7:
        with f.card(cam, -250, -60, 380, 620, 6, -1.5, a=f.p(-.3, .5)): f.text("Proof.", -160, -240, 56, INK, align="l", p=f.p(.0, .5)); [scrawl(f, -160, -180 + i * 48, 320 - 90 * (i % 4 == 3), 200 + i, f.p(.1 + i * .12, .8), INK, 3.2, .7) for i in range(9)]; f.math(r"\blacksquare", 140, 270, 44, INK, p=f.p(1.4, .4))
        f.ball(cam, 230, -300, 70, 70 * f.p(.2, .6, overshoot), mixc((150, 154, 164), GREEN, f.p(t[1], .6)))
        with f.sheet(cam):
            f.text("?", 230, 60, 260, RED, p=f.p(no - .1, .5), a=1 - f.p(t[1] - .1, .4))
            for i, s in enumerate(TH): q = f.p((th - .1, wr, wr + .6, wr + 1.2)[i], .6); f.text(s, 10, -150 + i * 74, 42, RED if i == 2 else GREEN, align="l", p=q)
            f.strike(-420, 10, -90, 2, f.p(wr + .8, .5), 6); q = f.p(vd - .2, .5, overshoot); f.dot(230, 200, 66 * q, RED); f.math("0", 230, 228, 84 * max(q, .01), WHITE)
    if t[3] - .3 < f.t < who + .7:
        RB = ("answers what was asked", "gives its sources", "makes nothing up", "easy to follow"); OK = (1, 1, 0, 1); n = 0
        with f.card(cam, 1400, -150, 820, 600, 6, 1, a=f.p(t[3] - .2, .5)):
            f.text("Rubric", -360, -220, 88, GREEN, align="l", p=f.p(chk - .2, .6)); f.ink(P_line(-360, -190, 360, -190), GREEN, 4, f.p(chk, .6))
            for i, s in enumerate(RB): y = -100 + i * 100; f.ink(P_rect(-360, y - 44, -304, y + 12), INK, 4, f.p(chk + .1 + i * .15, .4), seed=i); f.text(s, -270, y, 54, INK, align="l", p=f.p(chk + .2 + i * .15, .5)); t1 = each + .1 + i * .38; (f.tick if OK[i] else f.cross)(-332, y - 16, 26, f.p(t1, .3), 9); n += OK[i] * (f.t > t1)
        with f.sheet(cam): f.ink(P_rect(1040, 215, 1760, 255), INK, 3, f.p(rub, .6)); L = sum(.25 * ok * f.p(each + .15 + i * .38, .4) for i, ok in enumerate(OK)); f.fill(P_rect(1044, 219, 1044 + 712 * L, 251), ORANGE, 1 if L > 0 else 0)
    if who - .3 < f.t < t[6] + .7:
        R = 250; B = (("writes proofs", 90, BLUE, w1), ("marks them", 210, GREEN, w2), ("marks the marking", 330, ORANGE, w3)); P = [(2800 + R * math.cos(math.radians(a + (f.t - who) * 9)), R * math.sin(math.radians(a + (f.t - who) * 9))) for _, a, _, _ in B]
        with f.sheet(cam):
            f.ink(P_arc(2800, 0, R, 0, 360, 120), GREY, 4, f.p(who, .9), .6)
            for i, (b, pt) in enumerate(zip(B, P)):
                q = P[(i - 1) % 3]; d = np.array(q) - pt; L = np.linalg.norm(d); d = d / L
                if i: f.arrow(*(np.array(pt) + d * 105), *(np.array(pt) + d * (L - 115)), b[2], 8, f.p(b[3] + .1, .6), 32)
        for i in sorted(range(3), key=lambda i: P[i][1]):
            s, _, c, t0 = B[i]; g = f.p(who + i * .15, .6, overshoot); l = f.p(t0 - .1, .4); f.ball(cam, *P[i], 84, 84 * g, mixc((150, 154, 164), c, l))
        for i in range(3): px, py, _ = cam.pt(*P[i], 200); f.text(B[i][0], clamp(px, 250, 830), py, 54, B[i][2], p=f.p(B[i][3] - .1, .5), halo=1)
        f.credit(f.manifest["dsmath2"]["provenance"]["credit"]) if f.t > t[5] else None
    if f.t > t[6] - .3:
        f.ball(cam, 3880, -360, 64, 64, BLUE)
        with f.card(cam, 4230, -80, 700, 620, 6, -.8, a=f.p(t[6] - .2, .5)):
            for i in range(8): y = -230 + i * 62; bad = i == 4; scrawl(f, -300, y, 600 - 120 * (i % 3 == 2), 300 + i, f.p(t[6] + i * .09, .6), RED if bad and f.t > own - .2 else INK, 3.6, 1 if bad else .6)
            f.strike(-310, 24, 250, 12, f.p(own, .5), 8); f.text("no: x could be zero", -290, 284, 54, BLUE, align="l", p=f.p(own + .5, .7))
    f.dof(330, 1440, 5, 5)
    big(f, "no program can mark this", 330, no, t[1] - .1, 84, RED); big(f, "a judge that thinks", 330, t[1], gv - .2, 92, GREEN); big(f, "a generative verifier", 330, gv - .1, t[3] - .2, 92, GREEN); eq(f, r"\class{R}{r}\;=\;\class{S}{\sum_k}\;\class{w}{w_k}\cdot\class{b}{[\,\text{box }k\text{ ticked}\,]}", W / 2, 320, 84, f.p(each - .5, .9), 1 - f.p(who - .2, .3), cols={"S": INK, "w": BLUE, "b": GREEN}); big(f, "who checks the checker?", 340, who + .1, t[5] - .1, 88, RED); big(f, "train all three", 340, t[5], t[6] - .2, 96, INK); big(f, "finds its own mistakes", 330, own - .2, 1e9, 88, BLUE)


OW, OT, OS = ("340", "plus", "78", "is", "418"), np.array([.6, .9, .05, .8, .9]), np.array([.5, .8, .5, .72, .9])


@shot
def a6_opd(f):
    t = [f.at(i) for i in range(5)]; big1, ev, tl, mn, les, one, op, ds = f.cue("big", 1), f.cue("every", 1), f.cue("teacher's", 2), f.cue("minus", 2), t[3], f.cue("one", 3), f.cue("on-policy", 4), f.cue("DeepSeek's", 4); X = np.linspace(-360, 360, 5); G = np.log(OT / OS); HT = 330
    cam = f.cam((0, Cam(0, 40, 1.12, tilt=18, roll=-3)), (t[1], Cam(0, -30, 1.03, tilt=13, roll=-1)), (t[2], Cam(0, -60, 1.0, tilt=11, roll=1)), (op - .2, Cam(0, -60, 1.03, tilt=9, roll=0)), (op + .8, Cam(*f.page_xy("dsv4_distill", 850, 1850, 0, 2300, 1180), 1.12, tilt=12, roll=-1, cy=-120)), (f.dur, Cam(*f.page_xy("dsv4_distill", 850, 1920, 0, 2300, 1180), 1.2, tilt=9, roll=-.5, cy=-120)))
    if f.t < t[1] + .5:                                 # the two ideas: a big teacher, and learning by doing
        o = 1 - f.p(t[1] - .45, .8, ease_io); u = f.p(.1, max(1.0, t[1] - .3), ease_io)
        if o > 0: bx, sx = lerp(330, 130, u), lerp(-360, -130, u); f.ball(cam, bx, -40, 150, 150 * o, ORANGE, 1, .3 * o); f.ball(cam, sx, -40, 62 + 46 * abs(math.sin(f.t * 3.6)) * (1 - u), 62 * o, BLUE, 1, .3 * o); px, py, _ = cam.pt(bx, -40, 320); f.text("a teacher", px, py - 130, 52, ORANGE, p=f.p(.3, .6), a=o); px, py, _ = cam.pt(sx, -40, 130); f.text("practice", px, py - 130, 52, BLUE, p=f.p(.6, .6), a=o)
    if f.t < op + .7:
        with f.sheet(cam):
            f.text("the student", -440, 290, 46, BLUE, align="l", p=f.p(t[1] - .1, .5)); base = 70; f.ink(P_line(-450, base, 450, base), INK, 4, f.p(t[1] - .1, .6))
            for i, x in enumerate(X):
                f.text(OW[i], x, 186, 72, RED if i == 2 and f.t > mn + .5 else BLUE, "cap", p=f.p(t[1] - .3 + i * .22, .35)); s, q = f.p(t[1] + .1 + i * .22, .5), f.p(ev - .5 + i * .15, .5); f.fill(P_rect(x - 58, base - OS[i] * HT * s, x - 4, base - 2), BLUE, 1 if s > 0 else 0); f.fill(P_rect(x + 4, base - OT[i] * HT * q, x + 58, base - 2), ORANGE, 1 if q > 0 else 0)
                w = f.p(mn - .1 + i * .14, .5); L = np.clip(G[i], -1.3, 1.3) * 130; y = -325
                if w > 0: f.math(f"{G[i]:+.1f}" if abs(G[i]) > .01 else "0", x, y - 110 if i != 2 else y - 40, 58, RED if G[i] < -.01 else GREEN if G[i] > .01 else GREY, p=w); f.arrow(x, y - 10 if i != 2 else y - 22, x, y - 10 - max(34, L) * 1.6 if False else (y - 78 if i != 2 else y + 150), GREEN if G[i] > .01 else GREY if i != 2 else RED, 6 if i != 2 else 14, w, 20 if i != 2 else 36) if abs(G[i]) > .01 else f.dot(x, y - 44, 9, GREY, w)
            f.text("the teacher reads along", 440, 290, 46, ORANGE, align="r", p=f.p(big1, .6))
    if f.t > op - .3: f.page(cam, "dsv4_distill", 0, 2300, 1180, -1, 4, {"opd": f.p(op + .6, 1.0), "loss": f.p(ds + .2, .8)}, shadow=.3)
    f.dof(200, 1440, 4, 5)
    O = r"\class{R}{r_t}\;=\;\log\,\class{T}{\pi_{\mathrm{teacher}}(y_t)}\;\class{neg}{-}\;\log\,\class{pi}{\pi_{\mathrm{student}}(y_t)}"; eq(f, O, W / 2, 330, 88, a=1 - f.p(op - .2, .3), parts={"R": f.p(t[2] - .2, .4), "": f.p(t[2] - .1, .5), "T": f.p(tl, .6), "neg": f.p(mn - .1, .4), "pi": f.p(f.cue("student's.", 2) - .2, .6)}, cols={"T": ORANGE, "neg": RED}); big(f, "two ideas, joined", 330, -.1, t[1] - .1, 100, INK); big(f, "the big one marks every word", 330, big1, t[2] - .3, 76, ORANGE); big(f, "a lesson in every word", 440, les, op - .3, 60, GREEN)
