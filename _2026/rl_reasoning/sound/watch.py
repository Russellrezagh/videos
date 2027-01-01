"""
Watches the finished pictures and writes down when things happen in them, so effects land on what is really drawn.

    python sound/watch.py a0 a1 ...    (needs the picture venv)  prints  shot.beat word+offset  call  what

It draws each shot small, several times a second, and logs the first moment each drawing call becomes visible,
translated into "seconds after the nearest spoken word", which is how sound/plan.py addresses time.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import film  # noqa: E402
from engine.core import Frame  # noqa: E402

RATE, SCALE, SEEN = 8, 0.05, {}


def caller():
    f = sys._getframe(2)
    while f and "/shots/" not in f.f_code.co_filename:
        f = f.f_back
    return f"{Path(f.f_code.co_filename).stem}:{f.f_lineno}" if f else "?"


def note(kind, what, extra=""):
    SEEN.setdefault((caller(), kind, what), (NOW[0], extra))


NOW = [0.0]


def hook(name, watch):
    real = getattr(Frame, name)

    def wrapped(self, *a, **k):
        watch(self, *a, **k)
        return real(self, *a, **k)
    setattr(Frame, name, wrapped)


vis = lambda p, a=1.0: p > 0.03 and a > 0.03
hook("text", lambda s, txt, x, y, size=54, col=None, kind="it", align="c", p=1.0, a=1.0, halo=0.0: vis(p, a) and note("text", str(txt)))
hook("typed", lambda s, txt, x, y, size=44, col=None, n=None, a=1.0, *r, **k: (n is None or n > 0) and vis(1, a) and note("typed", str(txt)[:40]))
hook("math", lambda s, tex, x, y, size=60, col=None, p=1.0, a=1.0, *r, **k: vis(p, a) and note("math", tex[:50]))
hook("strike", lambda s, x0, y0, x1, y1, p, *r, **k: vis(p) and note("STRIKE", ""))
hook("cross", lambda s, x, y, r, p, *q, **k: vis(p) and note("CROSS", ""))
hook("tick", lambda s, x, y, r, p, *q, **k: vis(p) and note("TICK", ""))
hook("pulse", lambda s, x, y, t0, *r, **k: s.t >= t0 and note("PULSE", f"t0={t0:.2f}"))
hook("arrow", lambda s, x0, y0, x1, y1, col=None, w=4.0, p=1.0, *r, **k: vis(p) and note("arrow", ""))
hook("brace", lambda s, x0, x1, y, col, label="", p=1.0, *r, **k: vis(p) and note("brace", str(label)))
hook("page", lambda s, cam, key, *r, hl=None, a=1.0, **k: (vis(1, a) and note("PAGE", key), [note("HIGHLIGHT", h) for h, p in (hl or next((q for q in r if isinstance(q, dict)), {})).items() if p > 0.02]))
hook("card", lambda s, cam, x, y, w, h, *r, a=1.0, **k: note("card", ""))


def spy_on_maths():
    """The moving formulas of shots/mathkit.py: which Term is written when, when a line starts to change, when a box is drawn."""
    import shots.mathkit as mk
    eq, morph, box = mk.eq, mk.morph, mk.frame_box

    def eq_(f, tex, x, y, size=60, p=1.0, a=1.0, parts=None, **k):
        if a > 0.03:
            for part in dict.fromkeys(g[2] for g in mk.raw(tex)):
                if (parts or {}).get(part, p) > 0.03:
                    note("eq", f"<{part}> of {tex[:46]}" if parts else tex[:60])
        return eq(f, tex, x, y, size, p, a, parts, **k)

    def morph_(f, A, B, u, *r, **k):
        if 0.02 < u < 1:
            note("MORPH", B[:60])
        return morph(f, A, B, u, *r, **k)

    def box_(f, b, col, p, *r, **k):
        if p > 0.03:
            note("BOX", "")
        return box(f, b, col, p, *r, **k)
    mk.eq, mk.morph, mk.frame_box = eq_, morph_, box_


def place(ts, t):
    """-> '3 stamped+0.15' for a shot-local time."""
    best = None
    for i, tb in enumerate(ts.beats):
        for w in tb.words:
            d = t - (w.start - ts.start)
            if best is None or abs(d) < abs(best[0]):
                best = (d, i, w.text)
    return f"{best[1]} {best[2]}{best[0]:+.2f}"


def main():
    spy_on_maths()
    reg = film.load_shots()
    for ts in film.timeline().shots:
        if not any(ts.shot.id.startswith(a) for a in sys.argv[1:]) or ts.shot.id not in reg:
            continue
        SEEN.clear()
        for i in range(int(ts.duration * RATE)):
            NOW[0] = i / RATE
            reg[ts.shot.id](Frame(ts, NOW[0], SCALE, film.manifest()))
        print(f"\n## {ts.shot.id}  {ts.duration:.1f}s")
        shown = {}
        for (where, kind, what), (t, extra) in sorted(SEEN.items(), key=lambda kv: kv[1][0]):
            shown[where, kind] = shown.get((where, kind), 0) + 1             # counters and typing: first sights only
            if kind in ("text", "math", "typed") and shown[where, kind] > 3:
                continue
            if kind == "PULSE":
                t = float(what[3:])
            if t > 0.05 or kind in ("PAGE", "PULSE"):
                print(f"{t:6.2f}  {place(ts, t):28s} {kind:9s} {what}  [{where}]")


if __name__ == "__main__":
    main()
