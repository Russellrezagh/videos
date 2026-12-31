"""Act 2, "The policy": the board becomes a page, the moves become words, and the odds of the next word are the policy."""
import json

from shots.act1 import stone
from shots.act3 import tumble
from shots.act5 import chip, veil
from shots.cast import *

RAW = (150, 156, 168)                                   # a model that has only copied
SLIP = (252, 252, 249)
STORY = ("The box had one door.", "The cat was hungry.", "It scratched. It bit.", "The cat pulled the")


def pen(f, pts, w, col, a=1.0, p=1.0):
    """A thick, even pen line with round ends."""
    if p <= 0 or a <= 0: return
    f.c.drawPath(skpath(trim(np.asarray(pts, float), 0, p)), skia.Paint(AntiAlias=True, Color=rgba(col, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join))


def mark(f, x, y, r, p=1.0, w=10, col=ORANGE, a=1.0):
    pen(f, P_poly([(x - r, y), (x - r * .25, y + r * .75), (x + r * 1.1, y - r * .9)], 10), w, col, a, p)


def slot(f, x, y, w, h, a=1.0, blink=True):
    """The empty place where the next word goes: a pale blue box with a blinking cursor."""
    f.c.drawRoundRect(skia.Rect(x, y - h, x + w, y + h * .28), 8, 8, skia.Paint(AntiAlias=True, Color=rgba(BLUE, .13 * a)))
    if not blink or (f.t * 1.7) % 1 < .6: f.c.drawRect(skia.Rect(x + 10, y - h * .86, x + 20, y + h * .14), skia.Paint(AntiAlias=True, Color=rgba(BLUE, a)))


@lru_cache(4)
def story(size=70, x0=-410, y0=-300, dy=150):
    """-> [(word, left, baseline, width)] for STORY, and the place after its last word."""
    out = []; sp = text_w("cap", size, "a b") - text_w("cap", size, "ab")
    for j, line in enumerate(STORY):
        x = x0
        for w in line.split(): ww = text_w("cap", size, w); out.append((w, x, y0 + j * dy, ww)); x += ww + sp
    return out, (x, y0 + 3 * dy)


# ------------------------------------------------------------------ the board becomes a page
@shot
def a2_swap(f):
    pg, mv, b1, b2 = f.cue("page,") - .55, f.cue("moves") - .35, f.at(1), f.at(2); rd, ask, nx = f.cue("reads") - .1, f.cue("asks"), f.cue("next?")
    g, m = 62, 558; X = lambda i: -m + i * g; words, (sx, sy) = story(); n = len(words)
    cam = f.cam((0, Cam(248, 0, 1.6, tilt=52, yaw=14, roll=2, cy=170)), (pg + .2, Cam(170, 0, 1.18, tilt=48, yaw=9, roll=1, cy=110)), (b1 - .1, Cam(0, 60, 1.0, tilt=27, yaw=-2, roll=-1)), (b2 - .2, Cam(10, 50, 1.03, tilt=20, yaw=1, roll=0)), (f.dur, Cam(12, 60, 1.07, tilt=14, roll=1)))
    k = f.p(pg, 1.0, ease_io); z = lerp(46, 12, f.p(mv + .9, .9, ease_io)); hw, hh = lerp(606, 480, k), lerp(606, 540, k)
    f.box(cam, -hw, -hh, hw, hh, 0, z, mixc((196, 146, 82), (214, 214, 208), k), top=mixc((228, 188, 122), SLIP, k), shadow=.35)
    with f.sheet(cam, z + .5):
        if k < 1:
            for i in range(19):                                    # the grid is rubbed out, line by line
                q = 1 - f.p(pg + .1 + abs(i - 9) * .04, .5, smooth); s = lerp(1, 480 / 606, k)
                f.ink(P_line(X(i) * s, -m, X(i) * s, m), (78, 54, 28), 2.2, q, q, wob=.2, seed=i); f.ink(P_line(-m * s, X(i), m * s, X(i)), (78, 54, 28), 2.2, q, q, wob=.2, seed=40 + i)
    # stones: sixteen of them turn into words, the others sink into the paper, the blue one becomes the reader
    st = sorted(json.loads((ROOT / "assets/move37.json").read_text())["position"], key=lambda s: (s[2], s[1])); keep = {int(round(v)): i for i, v in enumerate(np.linspace(0, len(st) - 1, n))}; order = []
    for j, (c, a, b) in enumerate(st):
        i = keep.get(j); x, y = X(a), X(b)
        if i is None: order.append((c, x, y, z, 28 * (1 - f.p(pg + .15 + .5 * _r(j, 1), .45, smooth)), 1, None)); continue
        w, wx, wy, ww = words[i]; u = f.p(mv + i * .065, .75, ease_io); order.append((c, lerp(x, wx + ww / 2, u), lerp(y, wy - 20, u), z + 190 * math.sin(math.pi * u), 28 * (1 - ss(.72, 1, u)), 1, (i, u)))
    for c, x, y, zz, r, a, w in sorted(order, key=lambda s: -cam.to_view([[s[1], s[2], 46]])[0, 2]):
        if r > 5: stone(f, cam, x, y, zz, r, c, a)
    hop = lambda t: (rd + (ask - rd) * np.arange(n + 1) / n, np.searchsorted(rd + (ask - rd) * np.arange(n + 1) / n, t))
    T, h = hop(f.t); tops = [(wx + ww / 2, wy - 66) for _, wx, wy, ww in words] + [(sx + 92, sy - 30)]
    with f.sheet(cam, z + .5):
        for i, (w, wx, wy, ww) in enumerate(words):
            u = f.p(mv + i * .065 + .5, .4); lit = math.exp(-((f.t - T[i]) / .13) ** 2) if f.t < T[i] else math.exp(-(f.t - T[i]) / .25)
            f.text(w, wx, wy, 70, mixc(INK, BLUE, min(1, lit)), "cap", "l", p=u)
        slot(f, sx, sy, 185, 72, f.p(b1 - .5, .4))
        for i, (w, wx, wy, ww) in enumerate(words):                 # everything already written leans on the empty place
            q = f.p(ask - .15 + i * .045, .7, smooth); P = (wx + ww / 2, wy + 16), (sx + 92, sy + 26); mx = (P[0][0] + P[1][0]) / 2; dip = 90 + 14 * i
            f.ink(P_curve([P[0], (mx, max(P[0][1], P[1][1]) + dip * .8), P[1]], 24), BLUE, 3.4, q, .5 * (1 - .75 * f.p(nx + .3, .8)), wob=.4, seed=i)
        p = f.p(b2 - .05, .55, overshoot)
        if p > 0: f.c.save(); f.c.translate(sx + 92, sy - 10); f.c.scale(p, p); f.text("?", -6, 46, 250, BLUE, "it", halo=1); f.c.restore(); f.pulse(sx + 92, sy - 40, nx, 60, 900, 1.6, BLUE)
    # the blue stone: lifts off the board as a ball, reads by hopping from word to word, and waits at the gap
    bx, by = X(14), X(9); u = f.p(mv + .2, max(rd - mv - .3, .5), ease_io); melt = f.p(mv - .1, .5, smooth); q0 = (tops[0][0], tops[0][1])
    if f.t < rd: x, y, zz = lerp(bx, q0[0], u), lerp(by, q0[1], u), z + 22 + 260 * math.sin(math.pi * u)
    elif f.t < T[-1]: i = max(0, min(int(h) - 1, n - 1)); v = clamp((f.t - T[i]) / (T[i + 1] - T[i])); a, b = tops[i], tops[i + 1]; x, y, zz = lerp(a[0], b[0], v), lerp(a[1], b[1], v), z + 24 + (46 if abs(a[1] - b[1]) < 5 else 90) * 4 * v * (1 - v)
    else: d = f.t - T[-1]; x, y = tops[-1]; dot = f.p(b2 - .3, .5, ease_io); x, y = lerp(x, sx + 60, dot), lerp(y, sy + 21, dot); zz = z + 24 + 34 * abs(math.sin(d * 5.2)) * math.exp(-d * .5) * (1 - dot) + 130 * math.sin(math.pi * dot)   # and becomes the dot of the question
    if melt < 1: stone(f, cam, bx, by, z, 28, "*", 1 - melt); a, b, _ = cam.pt(bx, by, 60); f.text("37", a, b + 14, 44 * cam.zoom ** .5, WHITE, "itb", a=(1 - melt) * (1 - ss(.1, .6, f.t)))
    if melt > 0: f.ball(cam, x, y, zz, 26 * clamp(melt * 2), BLUE, melt, shadow=.25)
    f.dof(330, 1400, 6, 5)


def _r(a, b):
    return (math.sin(a * 127.1 + b * 311.7) * 43758.5453) % 1


# ------------------------------------------------------------------ the odds of every word
LEXICON = """lever floor latch wire fish rope bell wall bars moon chair bread river table window morning letter garden paper stone shoe cloud engine
sugar piano winter ticket button hammer ocean candle mirror pencil bridge summer copper violin blanket spoon ladder carpet thunder needle basket
harbour pepper saddle tunnel feather whistle lantern anchor cushion kettle turnip trumpet parcel glacier teapot cabbage walnut barrel compass
magnet pillow rocket sandal tulip velvet wagon yacht zebra acorn biscuit cactus domino easel fossil goblet helmet igloo jacket kitten lemon
marble napkin olive pocket quilt radish satchel thimble umbrella vinegar whisker yoghurt zipper almond bonnet cellar dagger ember falcon gravel
hollow insect jungle keyhole lobster meadow nugget orchid puddle quarry ribbon saucer tablet urchin valley walrus yonder zenith apron beetle""".split()
ODDS = (("loop", .46), ("string", .21), ("door", .12), ("handle", .08))         # an illustration, not a measurement


@shot
def a2_odds(f):
    b1, b2, b3 = f.at(1), f.at(2), f.at(3); ro, pol, sta, act = f.cue("rolls") - .1, f.cue("policy."), f.cue("state."), f.cue("action."); hit = f.cue("dice.") + .25; XS = (-370, -160, 50, 260); HT = 780; SY = 300
    cam = f.cam((0, Cam(-30, 90, .99, tilt=58, yaw=-9, roll=-2, cy=110)), (b1 - .2, Cam(24, 60, .97, tilt=55, yaw=-5, cy=80)), (b2 - .1, Cam(24, 70, .99, tilt=52, yaw=2, roll=.5, cy=70)), (b3, Cam(18, 80, .96, tilt=49, yaw=5, cy=60)), (f.dur, Cam(22, 90, .99, tilt=46, yaw=8, roll=1, cy=50)))
    grow = f.t * 1900 - 100; y0 = -260
    # the rest of the dictionary, running off into the distance: every word has some small chance
    r = np.random.default_rng(4); items = []
    for i, w in enumerate(LEXICON):
        row, col = divmod(i, 7); x = (col - 3) * 262 + (row % 2) * 110 + r.normal() * 14; y = y0 - row * 150 + r.normal() * 10; h = 4 + 26 * r.random() ** 3; items.append((y, x, w, h))
    with f.sheet(cam):
        for y, x, w, h in items: f.text(w, x, y, 46, GREY, "cap", a=.75 * ss(0, 300, grow - math.hypot(x, y)))
    for y, x, w, h in sorted(items):
        s = ss(0, 420, grow - math.hypot(x, y) - 160)
        if s > 0: f.box(cam, x - 30, y - 66, x + 30, y - 44, 0, h * s + .5, (150, 164, 200), top=(196, 206, 230), shadow=0)
    f.dof(620, 1500, 9, 0); veil(f, 660, f.p(pol - .5, .5), 480)
    size = 62; pre = STORY[3] + " "; w0 = text_w("cap", size, pre + "|") - text_w("cap", size, "|"); x0 = -(w0 + 190) / 2
    with f.sheet(cam):
        f.ink(P_line(-480, 62, 372, 62), INK, 4, f.p(.05, .7))
        f.text(pre, x0, SY, size, INK, "cap", "l"); done = f.p(hit + .55, .3); slot(f, x0 + w0, SY, 200, 62, 1 - done)
        for x, (w, _) in zip(XS, ODDS): f.text(w, x, 124, 58, mixc(INK, BLUE, f.p(hit, .3) if w == "string" else 0), "it", p=f.p(.25 + (x + 370) / 2400, .5))
    for i, (x, (w, v)) in enumerate(zip(XS, ODDS)):
        s = f.p(.35 + i * .14, .8, overshoot); hot = f.p(hit, .3) if w == "string" else 0; base = (128, 146, 190); c = mixc(base, BLUE, hot); h = max(2, v * HT * s); f.box(cam, x - 74, -70, x + 74, 44, 0, h, c, top=mixc(c, (255, 255, 255), .25))
        a, b, k = cam.pt(x, 44, h / 2 if h > 90 else h / 2); f.text(f"{v:.2f}", a, b + 16, 50 if h > 90 else 44, WHITE, "it", a=ss(.5, 1, s))
    tumble(f, cam, 425, 170, 96, ro - .35, hit - ro + .3, 460, final=(0, 0, .45), dx=-620)
    if f.t > hit - .1:                                             # the roll picks a word, and the word drops into the gap
        a, b, k = cam.pt(XS[1], -10, .21 * HT); u = f.p(hit + .05, .6, ease_io); gx, gy, gk = cam.pt(x0 + w0 + text_w("cap", size, "string") / 2, SY - 20, 0)
        with f.sheet(cam): f.pulse(XS[1], -10, hit, 70, 620, 1.2, BLUE); f.text("string", x0 + w0, SY, size, BLUE, "cap", "l", a=ss(.85, 1, u))
        if u < 1: chip(f, lerp(a, gx, u), lerp(b - 50, gy, u) - 130 * math.sin(math.pi * u), "string", 60, BLUE, lerp(.3, 1, clamp(u * 4)) * (1 - .15 * ss(.85, 1, u)), "cap")
    with f.sheet(cam):
        e = x0 + w0 - 12; f.brace(x0, e, SY + 34, INK, "", f.p(sta - .5, .5)); f.text("the state", (x0 + e) / 2, SY + 128, 70, INK, p=f.p(sta - .3, .6))
        e1 = x0 + w0 + text_w("cap", size, "string"); f.brace(x0 + w0 + 4, e1 + 6, SY + 34, BLUE, "", f.p(act - .5, .5)); f.text("the action", (x0 + w0 + e1) / 2 + 26, SY + 128, 70, BLUE, p=f.p(act - .3, .6))
    f.text("the policy", W / 2, 330, 140, BLUE, p=f.p(pol - .1, .6))
    f.math(r"\class{p}{\pi}(\,\class{a}{a}\mid\class{s}{s}\,)", W / 2, 488, 108, INK, parts={"p": f.p(pol + .35, .3), "a": f.p(pol + .45, .3), "s": f.p(pol + .55, .3)}, p=f.p(pol + .35, .5), cols={"p": BLUE, "a": BLUE, "s": INK})
    if f.t > sta - .2:
        b_ = tex_part_box(r"\class{p}{\pi}(\,\class{a}{a}\mid\class{s}{s}\,)", "s", 108); c_ = tex_part_box(r"\class{p}{\pi}(\,\class{a}{a}\mid\class{s}{s}\,)", "a", 108)
        for q, t0, col in ((b_, sta, INK), (c_, act, BLUE)): x = W / 2 + (q[0] + q[2]) / 2; y = 488 + (q[1] + q[3]) / 2; f.ink(P_arc(x, y, 45, -80, 285, 40), col, 6, f.p(t0 - .1, .5), wob=.7)


# ------------------------------------------------------------------ one path through a forest
SAID = ("string", "and", "the", "door", "fell", "open")
ELSE = (("loop", "door"), ("until", "but"), ("then", "it"), ("wire", "floor"), ("swung", "stayed"), ("shut", "down"))


@lru_cache(1)
def woods():
    """The forest, the path the ball takes first (as many forks as possible), the way home, and a thousand walks."""
    F = forest(5, 8, 250, 190, 16, 600); forks = lambda i: sum(len(F.kids[F.parent[k]]) > 1 for k in F.chain(i)[:6]); first = max((i for i in F.top if F.nodes[i][0] > 60), key=lambda i: (forks(i), -abs(F.nodes[i][0] - 230))); home = F.leaf_near(-300)
    r = np.random.default_rng(8); N = 230; leaves = [home if r.random() < .02 + .8 * (i / N) ** 1.7 else int(r.choice([t for t in F.top if t != home])) for i in range(N)]; return F, first, home, leaves


def house(f, k=1.0, p=1.0, lit=0.0):
    """A small house with a lit door. Origin at the middle of its foot."""
    f.c.save(); f.c.scale(k, k); f.fill(P_poly([(-52, 0), (-52, -66), (0, -116), (52, -66), (52, 0)], 6, True), SLIP, clamp(p * 2)); f.fill(P_rect(-17, -46, 17, 0), ORANGE, lit)
    if lit > 0: f.fill(P_arc(0, -24, 90, 0, 360, 30), ORANGE, .28 * lit, 30)
    f.ink(P_poly([(-52, 0), (-52, -66), (52, -66), (52, 0)], 10), INK, 6, p, wob=.5, seed=1); f.ink(P_poly([(-70, -52), (0, -118), (70, -52)], 10), INK, 7, p, wob=.5, seed=2); f.ink(P_rect(-17, -46, 17, 0), INK, 4.5, p, wob=.3, seed=3); f.ink(P_poly([(26, -96), (26, -124), (42, -124), (42, -80)], 5), INK, 5, p, wob=.3, seed=4); f.c.restore()


@shot
def a2_tree(f):
    F, first, home, leaves = woods(); b1, b2 = f.at(1), f.at(2); one, tho, hm = f.cue("one"), f.cue("thousand"), f.cue("home."); ch = F.chain(first); pl = F.polyline(first); hops = 4; t0, dt = .15, max(.42, (b1 - .35) / hops)
    arr = lambda L: t0 + L * dt if L <= hops else b1 + .1 + (L - hops) * .16                          # when the ball reaches layer L
    L = 0
    while L < len(ch) and f.t >= arr(L + 1): L += 1
    v = ease_io((f.t - arr(L)) / max(arr(L + 1) - arr(L), .01)) if L < len(ch) and f.t > arr(L) else 0
    a = np.array([0., 0.]) if L == 0 else F.nodes[ch[L - 1]]; pos = along(F.edges[ch[L]], v) if L < len(ch) and f.t > arr(0) else a
    P = [np.array([0., 0.])] + [F.nodes[i] for i in ch]; low = lambda i, z, **k: Cam(P[i][0] * .62, P[i][1] - 90, z, **k)
    cam = f.cam((0, replace(low(0, 1.48, tilt=58, yaw=-4, roll=-2, cy=-20), x=P[1][0] * .27)), *[(arr(i) + .12, low(i, 1.42, tilt=60, yaw=(-1) ** i * 5, roll=(-1) ** i * 1.2, cy=-20)) for i in range(1, hops + 1)], (b1 + 1.5, Cam(0, -960, .60, tilt=42, yaw=-4, roll=-1, cy=-95)), (b2 + .2, Cam(0, -960, .605, tilt=40, yaw=-1, cy=-90)), (f.dur, Cam(0, -950, .62, tilt=37, yaw=3, roll=1, cy=-98)), ease=smooth)
    onpath = set(ch); rise = b1 - .2; N = len(leaves); s0, s1 = b2 + .15, max(hm + .3, b2 + 2.4); start = lambda k: s0 + (s1 - s0) * (k / N) ** .75; D = 1.05
    walked = sum(1 for k in range(N) if start(k) + D < f.t); tohome = sum(1 for k in range(N) if leaves[k] == home and start(k) + D < f.t); hp = set(F.chain(home)); fat = 13 * (1 - math.exp(-tohome / 26)); fade1 = f.p(b2 - .1, .6)
    q, s = cam.project(F.nodes)
    with f.sheet(cam):
        for i, e in F.edges.items():
            j = F.parent[i]
            if max(q[i][1], q[j][1]) < -80 or min(q[i][1], q[j][1]) > H + 80: continue
            l = F.layer[i]; p = f.p(arr(l - 1) - .05, .42) if (j == 0 or j in onpath) else f.p(rise + .1 * l, .6)
            far = .20 * f.p(.05 * l - .3, .8)                       # the forest it has not reached yet, waiting in the distance
            if p < 1 and far > 0: f.ink(e, (150, 156, 170), 3.4, 1, far, wob=.8, seed=i, taper=False)
            if p <= 0: continue
            lit = i in onpath and l <= L; w, c, al = (3.4, (150, 156, 170), .6)
            f.ink(e, c, w, p, al, wob=.8, seed=i, taper=False); f.dot(*F.nodes[i], 6, c, al * float(p > .9))
            if i in onpath and (lit or l == L + 1): f.ink(e, BLUE, 9 if l <= hops else 8, 1 if lit else v, 1 - .75 * fade1, wob=.6, seed=i, taper=False)
            if fat > .2 and i in hp: f.ink(e, BLUE, 2 + fat, 1, .95, wob=.6, seed=i, taper=False)
        f.dot(0, 0, 15, INK)
        if f.t > b1: f.pulse(*F.nodes[first], arr(len(ch)) + .05, 30, 700, 1.3, BLUE)
    # the words at the forks
    lab = 1 - f.p(b1 + .1, .45)
    if lab > 0:
        with f.fade(lab):
            x, y, k = cam.pt(0, 74, 0); x = max(x, 60 + text_w("cap", 34 * k, STORY[3] + " …") / 2) if x > 0 else x; f.text(STORY[3] + " …", x, y + 20, 34 * k, INK, "cap", halo=.8, a=1 - ss(1270, 1390, y))
            for d in range(min(hops + 1, len(ch))):
                par = 0 if d == 0 else ch[d - 1]; alt = 0
                for c in F.kids[par]:
                    p = f.p(arr(d) + .22, .35, overshoot); sel = c == ch[d]; wd = SAID[d] if sel else ELSE[d][min(alt, 1)]; alt += not sel; x, y, k = cam.pt(*F.nodes[c], 0)
                    if p > 0 and -100 < x < W + 100 and 120 < y < H: 
                        with f.fade(1 - ss(1290, 1410, y)): chip(f, x, y - 78 * k, wd, 40 * k, BLUE if sel and L >= d + 1 else INK, p, "cap")
    if f.t > b2 - .3:                                              # a thousand walks, most of them to nowhere
        with f.sheet(cam):
            for k, leaf in enumerate(leaves):
                u = (f.t - start(k)) / D
                if u <= 0 or u > 1.5: continue
                Q = F.polyline(leaf); c = ORANGE if leaf == home else RED
                if u < 1: f.ink(trim(Q, max(0, u - .10), u), BLUE, 4, 1, .5, wob=.3); f.dot(*along(Q, u), 11, BLUE)
                elif leaf != home: e = (u - 1) / .5; f.ring(*F.nodes[leaf], 12 + 26 * e, RED, 6 * (1 - e) + 1, .8 * (1 - e), 2); f.dot(*F.nodes[leaf], 12 * (1 - e), RED)
            f.pulse(*F.nodes[home], hm, 40, 900, 1.6, ORANGE)
        with f.upright(cam, *F.nodes[home], 0): house(f, 1.55, f.p(b2 - .1, .6), max(.0, 1 - math.exp(-tohome / 9)))
    if f.t < b2 + .3: f.ball(cam, *pos, 22 + (60 * 4 * v * (1 - v) if L < hops else 0), 22, BLUE, 1 - f.p(b2 - .1, .4), shadow=.25)
    f.dof(330, 1400, 7, 6)
    if f.t > b2: f.text(f"× {max(1, int(round(1000 * clamp((f.t - s0) / (s1 + .25 - s0)) ** 1.6))):,}", W / 2 + 110, 290, 110, INK, p=f.p(b2 + .1, .3), halo=.8)


# ------------------------------------------------------------------ copying, and what it cannot do
KNOWN = (("Once upon a", "time"), ("Happy birthday to", "you"), ("To be, or not to", "be"))
EXAM = ("2.  What is 18 x 24?", "3.  What is 19 x 24?", "4.  What is 20 x 24?", "5.  Show your working.", "     [4 marks]", "     Please turn over.")


def sheetlet(f, kind, seed):
    """One page of the internet, seen from too far away to read. Drawn inside a 150 x 200 card."""
    r = np.random.default_rng(seed); L = lambda x0, y, x1, w=5, c=(176, 181, 190): f.ink(P_line(x0, y, x1, y, 5), c, w, wob=.2, seed=seed)
    if kind == 0: [L(-56, -70 + i * 22, -56 + 112 * r.uniform(.6, 1)) for i in range(8)]                                                          # prose
    elif kind == 1: L(-56, -72, 30, 8, (120, 126, 140)); f.fill(P_rect(-56, -52, 56, 10, 4), (206, 214, 232), 1); [L(-56, 32 + i * 20, -56 + 112 * r.uniform(.5, 1)) for i in range(3)]        # picture
    elif kind == 2: [L(-56 + 16 * (i % 3), -70 + i * 20, -56 + 16 * (i % 3) + 80 * r.uniform(.4, 1), 5, (140, 160, 205)) for i in range(8)]          # code
    else: [(f.dot(-46, -62 + i * 40, 9, (190, 196, 206)), L(-28, -66 + i * 40, 50 * r.uniform(.5, 1)), L(-28, -52 + i * 40, 40 * r.uniform(.3, 1), 4)) for i in range(4)]                       # chatter


@shot
def a2_copy(f):
    b1, b2, b3, b4, b5 = (f.at(i) for i in range(1, 6)); lrn, know, goal, may, rew = f.cue("learns"), f.cue("knowledge."), f.cue("goal."), f.cue("may"), f.cue("reward."); QY, AY = 2300, 4400
    cam = f.cam((0, Cam(-60, -90, 1.16, tilt=26, roll=-3)), (b1 - .3, Cam(30, -70, 1.05, tilt=24, roll=0)), (b1 + .5, Cam(0, -40, .92, tilt=36, roll=1, yaw=3)), (lrn - .2, Cam(0, -70, .95, tilt=33, roll=0, yaw=0)), (b2 - .2, Cam(0, -80, .98, tilt=30, roll=-1)), (b2 + .6, Cam(0, -10, 1.0, tilt=44, roll=1, yaw=-6)), (b3 - .35, Cam(0, -10, 1.05, tilt=42, roll=-1, yaw=3)), (b3 + .35, Cam(0, QY + 60, 1.02, tilt=16, roll=-2)), (b4 - .35, Cam(0, QY + 90, .98, tilt=11, roll=1)), (b4 + .4, Cam(0, AY + 40, 1.04, tilt=36, roll=-1, yaw=-5, cy=-60)), (b5 - .1, Cam(0, AY + 40, 1.06, tilt=34, roll=0, yaw=0, cy=-50)), (f.dur, Cam(20, AY + 20, 1.12, tilt=32, roll=1, yaw=4, cy=-10)))
    # one: a hand writes, and the ball traces it
    w = clamp((f.t + .35) / max(b1 - .1, .5)); gone = f.p(b1 - .15, .4); bx = lerp(-400, 400, clamp(w - .07)); by = 44
    if f.t < b1 + .4:
        with f.sheet(cam), f.fade(1 - gone):
            for i, y in enumerate((-300, -190)): scrawl(f, -400, y, 800, 31 + i, clamp(w * 2 - i), INK, 5, 1, 1.5)
            for i, y in enumerate((20, 130)): scrawl(f, -400, y, 800, 31 + i, clamp((w - .07) * 2 - i), (128, 134, 148), 5, 1, 1.5)
            f.text("a person", -400, -372, 58, INK, "it", "l", p=f.p(-.1, .6)); f.text("the model", -400, 262, 58, (112, 118, 132), "it", "l", p=f.p(.5, .6))
    # two: the internet, one page at a time
    if b1 - .3 < f.t < lrn + 1.2:
        r = np.random.default_rng(6); todo = []
        for i in range(120):
            a, R0, ph, kd, tw = r.uniform(0, 2 * math.pi), r.uniform(760, 1050), r.random(), int(r.integers(4)), r.normal() * 16; ts = b1 - .2 + max(lrn - b1 - .5, .5) * i / 120; u = (f.t - ts) / 1.2
            if 0 < u < 1: e = ease_in(u, 1.7); R = lerp(R0, 40, e); a2 = a + 1.1 * e; todo.append((R * math.cos(a2), R * .85 * math.sin(a2), 30 + 190 * math.sin(math.pi * u ** .8), lerp(1.15, .22, e), kd, tw + 60 * e, i, ss(0, .12, u)))
        for x, y, z, k, kd, tw, i, al in sorted(todo, key=lambda s: s[1]):
            sy2 = cam.pt(x, y, z)[1]; al *= 1 - .9 * float(ss(1300, 1440, sy2))
            if al < .02: continue
            with f.fade(al), f.card(cam, x, y, 150 * k, 200 * k, z, tw, shadow=.2, thick=3): f.c.scale(k, k); sheetlet(f, kd, i)
    g = f.p(b1 - .1, max(lrn - b1, .6), ease_io); r0 = lerp(lerp(46, 112, g), 80, f.p(b2 - .2, .6, ease_io)); mvv = f.p(b1 - .2, .6, ease_io); line = clamp((w - .07) * 2) if w < .57 else clamp((w - .07) * 2 - 1); BY = lerp(20 if w < .57 else 130, 60, mvv)
    if f.t < b3 + .5:
        x = lerp(lerp(-400, 400, line), 0, mvv); bump = 1 + .03 * math.sin(f.t * 17) * (b1 < f.t < lrn)
        if b2 - .3 < f.t:                                            # three: a compass with nowhere to point
            p = f.p(b2 - .1, .6); R = 370
            with f.sheet(cam):
                f.ink(P_arc(0, 60, R, -90, 270, 90), INK, 6, p, wob=.8); f.ink(P_arc(0, 60, R - 34, -90, 270, 90), (176, 181, 190), 2.5, p, wob=.5)
                for i in range(32): a = i * math.pi / 16; L = 34 if i % 8 == 0 else 20 if i % 4 == 0 else 12; f.ink(P_line(R * math.cos(a), 60 + R * math.sin(a), (R - L) * math.cos(a), 60 + (R - L) * math.sin(a), 4), INK, 6 if i % 8 == 0 else 3, f.p(b2 + i * .012, .3), wob=.2)
                t = f.t - b2; a = 3.1 * t + 2.6 * math.sin(1.7 * t) + 1.3 * math.sin(4.1 * t); d = np.array([math.cos(a), math.sin(a)]); nn = np.array([-d[1], d[0]]); C = np.array([0, 60]); q = f.p(b2 + .2, .5)
                for sgn, c in ((1, ORANGE), (-1, (176, 181, 190))): f.fill([C + sgn * d * 316 * q, C + nn * 34, C - nn * 34], c, q)
        f.ball(cam, x, BY, r0 * bump * .98, r0 * bump, RAW, shadow=.35)
    if lrn - .4 < f.t < b2 + .5:                                    # what people write next
        lift = f.p(b2 - .3, .5, ease_in)
        for i, (a, b) in enumerate(KNOWN):
            t0 = lrn + .0 + i * .40; u = f.p(t0, .4)
            if u <= 0: continue
            wa = text_w("cap", 54, a + " |") - text_w("cap", 54, "|"); tot = wa + text_w("cap", 54, b)
            with f.card(cam, 800 * (1 - u) * (-1) ** i, -560 + i * 128 - 700 * lift, tot + 70, 100, 40 + 14 * i, (-1) ** i * 1.0, a=u * (1 - lift), shadow=.22), f.fade(1 - lift): f.text(a, -tot / 2, 18, 54, INK, "cap", "l"); f.text(b, -tot / 2 + wa, 18, 54, BLUE, "cap", "l", p=f.p(t0 + .42, .3))
    # four: a question gets a page of questions
    if b3 - .6 < f.t < b4 + .6:
        with f.card(cam, 0, QY, 880, 1010, 8, -.8):
            f.text("you", 400, -396, 50, INK, "it", "r", p=f.p(b3 + .2, .4)); f.typed("1.  What is 17 x 24?", -390, -396, 58, INK, (f.t - b3 + .15) * 26); f.ink(P_line(-390, -340, 390, -340), PALE, 3, f.p(b3, .6), wob=.3)
            f.text("the model", 400, -256, 50, (112, 118, 132), "it", "r", p=f.p(may - .1, .4)); n = (f.t - may + .1) * max(26., sum(map(len, EXAM)) / max(b4 - .45 - may, 1)); ex = (-424, -256) if f.t > b3 + .9 else None
            for i, s in enumerate(EXAM):
                y = -256 + i * 118
                if n > 0: ex = (f.typed(s, -390, y, 58, (88, 94, 110), n), y)
                n -= len(s)
        if ex: m = 26 * abs(math.sin(f.t * 13)) if n < 0 or f.t < may - .1 else 0; th = math.radians(-.8); X, Y = ex[0] + 44, ex[1] - 20; f.ball(cam, X * math.cos(th) - Y * math.sin(th), QY + X * math.sin(th) + Y * math.cos(th), 34 + m, 27 * f.p(b3 + .9, .35, overshoot), RAW, shadow=.3)
    # five: three answers, no way to choose. Six: a way.
    if f.t > b4 - .5:
        XS = (-300, 0, 300); names = ("418", "398", "408"); land = rew + .05; won = f.p(land, .35)
        i = int((f.t - b4) / .30); cur = (0, 2, 1, 0, 1, 2)[i % 6]; dim = f.p(b5 - .1, .5)
        for j, x in enumerate(XS):
            hot = won if j == 2 else 0; up = 26 * hot
            with f.card(cam, x, AY - 60, 250, 300, 8 + up, (-3, 1.5, -1)[j], col=mixc(SLIP, (255, 236, 214), hot), a=f.p(b4 - .35 + j * .08, .4)):
                f.text(names[j], 0, 0, 104, mixc(INK, (170, 174, 182), dim * (j != 2)), "it"); f.ink(P_rect(-34, 50, 34, 118), mixc(INK, (190, 194, 202), dim * (1 - hot)), 4.5, wob=.3, seed=j)
                if j == cur and f.t < b5 - .1: mark(f, 0, 84, 30, f.p(b4 + i * .30, .12), 11, (140, 146, 160))
                if j == 2: mark(f, 0, 84, 34, f.p(land + .15, .35), 14)
                if hot > 0: f.ink(P_rect(-125, -150, 125, 150), ORANGE, 7, hot, wob=.6)
        u = (f.t - b4) * 1.25; tri = abs((u + .5) % 2 - 1) * 2 - 1; hold = f.p(b5 - .2, .6, ease_io); gx = lerp(-300 * tri, -300, hold); f.ball(cam, gx, AY + 250, 50, 50, RAW, f.p(b4 - .3, .3), shadow=.35)
        T = f.t - (land - .55)
        if T > 0:                                                  # it falls, bounces once, and stays on the right one
            z = 900 * (1 - (T / .55) ** 2) if T < .55 else 130 * max(0, 1 - ((T - .55 - .22) / .22) ** 2) if T < .99 else 0; X, Y = 300, AY - 196
            with f.sheet(cam, 36): f.pulse(X, Y, land, 40, 1000, 1.8, ORANGE, 26); f.fill(P_arc(X, Y, 150, 0, 360, 30), ORANGE, .30 * won, 46)
            f.ball(cam, X, Y, 56 + z, 46, ORANGE, shadow=.3 * float(ss(600, 120, z)))
    f.dof(330, 1400, 6, 6)
    # words on the glass
    for s, t0, y, ok in (("knowledge", know, 330, 1), ("a goal", goal, 470, 0)):
        a = f.p(b2 - .2, .3) * (1 - f.p(b3 - .35, .3))
        if a > 0:
            f.text(s, 330, y, 112, INK if ok else ORANGE, "it", "l", p=f.p(t0 - .3, .5), a=a, halo=.9)
            if ok: mark(f, 258, y - 34, 32, f.p(t0 + .15, .35), 13, GREEN, a)
            else: pen(f, P_line(228, y - 66, 288, y - 6), 13, RED, a, f.p(t0 + .15, .2)); pen(f, P_line(288, y - 66, 228, y - 6), 13, RED, a, f.p(t0 + .3, .2))
    f.text("a reward", W / 2, 430, 210, ORANGE, "it", p=f.p(rew, .7))
