from shots.cast import *


@shot
def a0_wait(f):
    stop = f.cue("stops."); w = f.at(2)
    cam = f.cam((0, Cam(0, -330, 1.18, tilt=14, roll=-3)), (stop, Cam(10, -60, 1.12, tilt=12, roll=-1.6)), (w - .1, Cam(0, 60, 1.18, tilt=8, roll=-1)), (w + 1.0, Cam(0, 150, 1.0, tilt=3, roll=-1)), (f.dur, Cam(0, 170, 1.12, tilt=3, roll=.6)))
    lines = [(r"\sqrt{a-\sqrt{a+x}}\;=\;x", -480, 78), (r"a-\sqrt{a+x}\;=\;x^2", -330, 66), (r"(a-x^2)^2\;=\;a+x", -205, 66), (r"x^4-2ax^2-x+(a^2-a)\;=\;0", -80, 60)]
    dim = 1 - .62 * f.p(w - .2, .8, smooth)
    with f.sheet(cam):
        for i, (tex, y, sz) in enumerate(lines):
            f.math(tex, -400, y, sz, INK, p=f.p(.35 + i * .86, .95, clamp), a=dim, align="l")
        y = 60
        if f.t > 3.6 and f.t < w + .2 and (f.t * 1.7) % 1 < .55: f.c.drawRect(skia.Rect(-398, y - 48, -372, y + 6), skia.Paint(Color=rgba(BLUE, .9)))
        a = f.cue("Wait,"); b = f.cue("wait."); c = f.cue("Wait.", nth=2)
        f.text("Wait,", -400, 140, 150, BLUE, "it", "l", p=f.p(a - .05, .35)); f.text("wait.", 10, 140, 150, BLUE, "it", "l", p=f.p(b - .05, .35))
        f.text("Wait.", 0, 350, 250, BLUE, "it", p=f.p(c - .05, .45))
        f.pulse(0, 280, c + .1, 120, 900, 1.6, BLUE, 26, .4)
    f.dof(420, 1330, 7, 5)


@shot
def a0_page(f):
    k = "r1_aha"; hl = f.p(.55, 1.5, ease_io)
    x, y = f.page_xy(k, 840, 575, w=1000); X2, Y2 = f.page_xy(k, 840, 640, w=1000)
    qx, qy = f.page_xy(k, 672, 596, w=1000); cam = f.cam((-.3, Cam(x, y + 190, 1.05, tilt=34, roll=-7, yaw=5)), (f.at(1), Cam(qx + 40, qy + 70, 1.7, tilt=20, roll=-4, yaw=2)), (f.dur + .3, Cam(qx + 4, qy + 40, 2.12, tilt=11, roll=-1.5)))
    f.page(cam, k, 0, 0, 1000, hl={"quote": hl}, tint=(250, 244, 226))
    f.dof(620, 1250, 9, 9, 380)


@shot
def a0_question(f):
    F = forest(11, 13, 270, 150, 13, 820); leaf = F.leaf_near(60); pl = F.polyline(leaf); tx, ty = F.nodes[leaf]
    go = f.at(1) - .2; land = f.cue("cat.") - .35
    u = ease_io((f.t - go) / (land - go)); p = along(pl, 1 - u)
    cam = f.cam(Cam(lerp(tx, 0, ss(.0, 1, u)) * .55 + p[0] * .45 * (1 - u), p[1] - lerp(-60, 60, u), lerp(1.45, 1.0, ss(0, .25, u)) * lerp(1, 1.12, ss(.8, 1, u)), tilt=lerp(24, 52, ss(0, .3, u)) - 4 * ss(.8, 1, u), roll=-3 + 5 * u, cy=lerp(-60, 130, u)))
    with f.sheet(cam):
        F.draw(f, cam, a=.55)
        f.ink(pl, BLUE, 8, 1, 1, wob=.5, seed=2)
        for i in F.chain(leaf): f.dot(*F.nodes[i], 10, BLUE)
        r = 26 + 3 * math.sin(f.t * 4); f.dot(tx, ty, r, BLUE); f.ring(tx, ty, r + 60 * ((f.t * .8) % 1), BLUE, 6, .4 * (1 - (f.t * .8) % 1), 3)
        f.text("wait", tx, ty - 60, 96, BLUE, "it", p=f.on("wait", .5))
        f.dot(p[0], p[1], 15 * ss(.02, .06, u), ORANGE)
        f.pulse(0, 0, land, 60, 760, 1.6, ORANGE)
    s = f.p(land - .35, .6, overshoot)
    if f.t > land - .35:
        with f.sheet(cam): f.fill(P_arc(42, 26, 110 * s, ry=44 * s), (10, 12, 20), .22, 14)
        with f.upright(cam, 0, 10): cat(f, 1.15 * s, tail=f.t * 2.4, blink=1.0 < (f.t - land) < 1.12)
    f.dof(520, 1300, 8, 7)
