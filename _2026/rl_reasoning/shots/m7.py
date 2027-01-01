"""The last maths: how fast it went, why you leave the thinking alone, and everything on one page."""
from shots.mathkit import *

DX = 185                                        # one month of the timeline
#          months after Sep 2024, name, date, note, colour, height of its stem
MODELS = ((0.0, "o1", "Sep 2024", "the first", INK, -330), (4.25, "DeepSeek-R1", "Jan 2025", "the open recipe", BLUE, 190), (5.4, "Claude 3.7", "Feb 2025", "fast or slow, you choose", INK, -230), (6.4, "Gemini 2.5", "Mar 2025", "", INK, 330), (7.15, "o3", "Apr 2025", "looks things up", INK, -410), (7.6, "Qwen3", "Apr 2025", "", INK, 150), (10.25, "Olympiad gold", "Jul 2025", "OpenAI and Google", ORANGE, -300), (10.9, "GPT-5", "Aug 2025", "", INK, 230), (13.8, "Kimi K2", "Nov 2025", "200 to 300 tool calls", BLUE, -330), (14.65, "DeepSeek-V3.2", "Dec 2025", "", INK, -560), (19.4, "DeepSeek-V4", "Apr 2026", "its own judge", GREEN, -330), (23.7, "GPT-6 Astra", "Sep 2026", "", INK, 190))


@shot
def a7_models(f):
    t = [f.at(i) for i in range(6)]; o1, r1, lab, gold, tools, tt, own = f.cue("o1,", 1), f.cue("R1,", 1), f.cue("almost", 2), f.cue("gold", 3), f.cue("calling", 4), f.cue("Two", 4), f.cue("own", 5); xx = lambda m: (m - 12) * DX
    at = lambda m, y=-70, z=1.0, **k: Cam(xx(m), y, z, **{"tilt": 11, **k})
    cam = f.cam((0, Cam(xx(11.8), 300, .235, tilt=10, roll=-3)), (t[1] - .3, Cam(xx(11.8), 300, .245, tilt=9, roll=-2)), (t[1] + .5, at(.6, roll=-1)), (r1 - .5, at(.9)), (r1 + .5, at(4.3, roll=1)), (t[2] - .2, at(4.6)), (lab + .2, at(6.5, -80, .9, roll=-1)), (t[3] - .1, at(6.9, -80, .9)), (gold - .2, at(10.4, roll=1)), (t[4] - .1, at(10.6)), (t[4] + .9, at(13.9, roll=-1)), (t[5] - .1, at(14.2)), (t[5] + .9, at(19.3, roll=1)), (own + .5, at(19.4)), (max(own + 1.5, f.dur - .2), at(21.4, -60, .74, tilt=9, roll=0)), (f.dur + 1, at(21.5, -60, .74, tilt=8)))
    tm = [o1, r1, lab - .5, lab - .2, lab + .1, lab + .4, gold - .3, gold + .4, tools - .6, tools - .2, t[5] + .3, own + .5]; far = 1 - f.p(t[1] - .2, .6)
    with f.sheet(cam):
        f.ink(P_line(xx(-1.5), 0, xx(25), 0, 200), INK, lerp(5, 16, far), f.p(-.5, 2.0, clamp), 1, wob=.5)
        for m in range(25): x = xx(m); big_ = m in (4, 16); f.ink(P_line(x, -14 - 22 * big_, x, 14 + 22 * big_, 3), GREY, 3, f.p(.1 + m * .03, .3), .7, wob=0)
        for y, m in (("2025", 4), ("2026", 16)): f.text(y, xx(m) - 26 * (far < .5), -34 if far < .5 else 300, lerp(58, 210, far), GREY, align="r" if far < .5 else "c", a=.8)
        for (m, n, d, s, c, h), t0 in zip(MODELS, tm):
            p = f.p(t0 - .1, .6) if f.t > t[1] - .5 else f.p(.1 + m * .05, .4); x = xx(m); a = 1 if f.t > t[1] - .5 else 1 - f.p(t[1] - .6, .3); sg_ = -1 if h < 0 else 1; f.dot(x, 0, lerp(20, 54, far) * p, c, a)
            if f.t > t[1] - .3: f.ink(P_line(x, 20 * sg_, x, h - (0 if h < 0 else 62), 8), c, 4, p, .8 * (1 - far), wob=.3); yb = h - 18 if h < 0 else h; w = text_w("it", 84, n) / 2; f.text(n, x, yb, 84, c, p=p, halo=1, a=1 - far); f.text(d, x, yb - 84 if h < 0 else yb + 52, 42, GREY, p=p, a=1 - far); f.text(s, x, yb + 54 if h < 0 else yb + 104, 42, c, p=f.p(t0 + .4, .5), halo=1, a=1 - far)
        if gold - .5 < f.t < t[5] + 1:
            x = xx(10.25); q = f.p(gold - .1, .6, overshoot); f.dot(x + 300, -150, 74 * q, (228, 158, 40)); f.dot(x + 300, -150, 60 * q, (246, 190, 70)); f.math("35", x + 300, -128, 60 * max(q, .01), WHITE)
        if tools - .3 < f.t < t[5] + 1:                 # a tool call every step of the way
            n = int(300 * clamp((f.t - tools + .2) / max(.5, t[5] - tools - .6)))
            for i in range(n): f.fill(P_rect(xx(13.8) - 420 + (i % 30) * 28, 60 + (i // 30) * 25, xx(13.8) - 402 + (i % 30) * 28, 78 + (i // 30) * 25, 3), BLUE if i % 2 else (140, 166, 236), .9)
        if f.t > own - .5 and far < 1:                  # a model marking itself
            x, y = xx(19.4), 210; q = f.p(own - .2, .6, overshoot); f.dot(x, y, 78 * q, BLUE); f.ink(P_arc(x, y, 116, -50, 235, 60), GREEN, 9, f.p(own, .8)); f.arrow(x + 116 * math.cos(4.0), y + 116 * math.sin(4.0), x + 116 * math.cos(4.3), y + 116 * math.sin(4.3), GREEN, 9, f.p(own + .7, .25), 34); f.tick(x, y, 38, f.p(own + .5, .4), 12, WHITE)
    f.dof(200, 1440, 4, 5)
    big(f, "two years", 330, -.1, t[1] - .2, 130, BLUE)


@shot
def a7_hide(f):
    t = [f.at(i) for i in range(4)]; pn, dd, st, dn, end, lv = f.cue("punish", 0), f.cue("didn't", 1), f.cue("stopped", 2), f.cue("down.", 2), f.cue("end,", 3), f.cue("leave", 3); bad = 3; L = ("Read the task.", "The sum looks wrong.", "Try another way.", "I could just fake the test.", "Now tidy it up.")
    pc = f.page_xy("monitor_obfuscate", 850, 430, 0, 1900, 1120)
    cam = f.cam((0, Cam(0, -190, 1.14, tilt=18, roll=-3)), (t[1] - .2, Cam(0, -130, 1.02, tilt=12, roll=-1)), (t[1] + .5, Cam(*pc, 1.3, tilt=12, roll=1, cy=-150)), (t[2] - .25, Cam(pc[0] + 60, pc[1] + 10, 1.42, tilt=10, roll=.5, cy=-150)), (t[2] + .4, Cam(0, -130, 1.02, tilt=12, roll=1)), (f.dur, Cam(0, -130, 1.07, tilt=8, roll=-1)))
    sink = f.p(st - .1, .9, ease_io)
    with f.card(cam, 0, -190, 840, 590, 6, 0, a=f.p(-.4, .5)): pass
    with f.sheet(cam, 6):
        for i, s in enumerate(L):
            y = -405 + i * 106; p = f.p(-.2 + i * .22, .5)
            if i == bad: f.text(s, -350, y + 10 * sink, 60, RED, align="l", p=p, a=1 - .87 * sink); f.strike(-360, y - 14, 290, y - 24, f.p(pn - .1, .4) * (1 - sink), 8)
            else: yy = y - (112 * sink if i > bad else 0) * .0; f.text(s, -350, yy, 60, BLUE, align="l", p=p)
        q = f.p(pn + .1, .4); f.math("-1", 352, -405 + bad * 106, 76, RED, p=q, a=1 - sink)
        if sink > .5: f.text("still thinking it", 350, -405 + bad * 106 + 54, 38, GREY, align="r", p=f.p(dn - .1, .6), a=1 - f.p(t[3], .4))
    with f.sheet(cam):
        f.text("the test:", -400, 205, 54, INK, align="l", p=f.p(f.cue("tempting", 0), .5)); f.tick(-170, 187, 30, f.p(f.cue("tempting", 0) + .3, .4), 10); f.text("passes, unfairly", -110, 205, 54, RED, align="l", p=f.p(dn + .1, .6), a=1 - f.p(end - .3, .3)); q = f.p(end - .1, .5, overshoot); f.dot(370, 190, 54 * q, GREEN); f.math("1", 370, 214, 70 * max(q, .01), WHITE); f.text("mark this", -110, 205, 54, GREEN, align="l", p=f.p(end, .5)); f.ink(P_rect(-440, -505, 440, 125), BLUE, 7, f.p(lv - .1, 1.2), 1, wob=1)
    if t[1] - .3 < f.t < t[2] + .6: f.page(cam, "monitor_obfuscate", 0, 1900, 1120, -1, 4, {"not_caught": f.p(dd - .2, .7)}, shadow=.3)
    f.dof(200, 1440, 4, 5)
    big(f, "punish the bad thought?", 330, -.1, t[1] - .2, 88, RED); big(f, "it learns to hide it", 330, st, t[3] - .1, 96, RED); big(f, "leave this alone", 330, lv, 1e9, 108, BLUE); f.credit(f.manifest["monitor_obfuscate"]["provenance"]["credit"])


PSI = (("REINFORCE", "R", r"\class{R}{R}", ORANGE), ("advantage", "b", r"\class{R}{R}-\class{b}{b}", ORANGE), ("GAE", "gae", r"\textstyle\sum_l(\gamma\class{lam}{\lambda})^l\,\class{d}{\delta_{t+l}}", GREEN), ("PPO", "ppo", r"\class{min}{\min}(\class{r}{r}\class{A}{A},\,\class{clip}{\mathrm{clip}(r)}\class{A}{A})", BLUE), ("GRPO", "grpo", r"(\class{R}{r_i}-\class{mu}{\mathrm{mean}})/\class{sd}{\mathrm{std}}", BLUE), ("DPO", "dpo", r"1-\class{sig}{\sigma}(\,\class{R}{\text{gap}}\,)", BLUE), ("only copying", "one", r"\class{one}{1}", RED))


@shot
def a7_map(f):
    t = [f.at(i) for i in range(9)]; dr, tm, T0 = f.cue("direction", 1), f.cue("something.", 1), [t[3], t[4], t[5], f.cue("PPO.", 5) - .9, t[6], t[7], t[8]]; EQ = lambda s: r"\nabla J\;=\;\class{E}{\mathbb{E}}\big[\;" + s + r"\;\cdot\;\nabla\log\class{pi}{\pi(y\mid x)}\;\big]"; SL = r"\class{psi}{\Psi}"; YE, Y0, DY = -610, -428, 105; K = {"E": INK, "psi": ORANGE, "one": RED}
    cam = f.cam((0, Cam(0, -420, 1.25, tilt=20, roll=-4)), (t[1] + .5, Cam(0, -430, 1.16, tilt=12, roll=-1)), (t[2], Cam(0, -380, 1.1, tilt=10, roll=1)), (t[3] + .6, Cam(0, -165, 1.0, tilt=9, roll=0)), (t[7], Cam(0, -165, 1.0, tilt=8, roll=-.6)), (f.dur, Cam(0, -165, 1.035, tilt=6, roll=.4)))
    st = [(dr - .9, EQ(SL))] + [(T0[i], EQ(PSI[i][2])) for i in range(7)]
    with f.sheet(cam):
        cur = flow(f, [(a, b) for a, b in st], 0, YE, 78, d=.75, cols=K, focus=None); f.ink(P_line(-450, Y0 - 78, 450, Y0 - 78), INK, 4, f.p(t[3] - .1, .8))
        if tm - .2 < f.t < t[3]: b = part_box(EQ(SL), "psi", 0, YE, 78); frame_box(f, b, ORANGE, f.p(tm - .1, .6), 20, 6, 1 - f.p(t[3] - .3, .3)); f.text("only this changes", 0, YE + 190, 78, ORANGE, p=f.p(t[2] - .1, .7), a=1 - f.p(t[3] - .3, .3))
        if dr - .2 < f.t < t[2]: b = part_box(EQ(SL), "pi", 0, YE, 78); f.brace(b[0] - 290, b[2], YE + 66, BLUE, "makes this answer likelier", f.p(dr, .7), 48, a=1 - f.p(t[2] - .2, .3))
        for i, (n, _, tx, c) in enumerate(PSI):        # file it
            y = Y0 + i * DY; q = f.p(T0[i] + .55, .8, ease_io); fin = f.p(T0[6] + 1.2, .6)
            if q <= 0: continue
            hot = 1 - f.p(T0[i + 1] if i < 6 else 1e9, .5); f.fill(P_rect(-460, y - 62, -460 + 920 * q, y + 30), c, .10 * hot); f.text(n, -445, y + 6, 66, c, align="l", p=f.p(T0[i] + .5, .6), a=lerp(.75, 1, max(hot, fin))); w = raw(tx); s = fit(tx, 58, 520); w = (max(v[4].right() for v in w) - min(v[4].left() for v in w)) * s / 1000; eq(f, tx, lerp(-40, 448 - w / 2, q), lerp(YE, y + 2, q), lerp(78, s, q), a=clamp(q * 2) * lerp(.75, 1, max(hot, fin)), cols=K); f.ink(P_line(-450, y + 36, 450, y + 36), GREY, 2, q, .4, wob=.2)
    f.dof(170, 1440, 4, 5)
    drift(f, ["~REINFORCE", "~baseline", "~GAE", "~PPO", "~KL", "~DPO", "~GRPO", "~copying", "~verifier"], dr - .9, (W / 2, 540), 4, cols={"~REINFORCE": ORANGE, "~baseline": ORANGE, "~GAE": GREEN, "~copying": RED, "~KL": RED, "~verifier": GREEN})
    big(f, "everything, on one page", 330, -.2, dr - 1.1, 88, INK)
