# How to build a shot

1. One function per `Shot.id`, decorated `@shot`, in `shots/actN.py`, starting `from shots.cast import *`. Look at `shots/act0.py` and `shots/act1.py` first: they are the quality bar and show every idiom.
2. Pure function of `f.t`. No randomness without a fixed seed, no globals that change.
3. **Time by words, never by raw seconds**: `f.on("word", dur, beat)`, `f.cue("word", beat, nth)`, `f.at(beat)`, `f.until(beat)`. The voice will change; your shot must survive it. (`beat` counts from 0 within the shot.)
4. **Something is on screen and moving from the first frame.** Never an empty page for more than ~0.6 s. Camera keys always span the whole shot, `f.cam((0, Cam(...)), ..., (f.dur, Cam(...)))`: slow push, drift, small roll changes, a real move at each new idea.
5. **Safe area**: draw between screen y 200 and 1380. The caption sits at y 1430–1520. Mark is top left, credit bottom right. Keep 60 px side margins for text.
6. **Titles and any screen-space text go AFTER `f.dof(...)`**, or focus blur will smear them. `f.terrain(...)` goes FIRST, before any drawing.
7. Colour means something: BLUE policy/action, ORANGE reward, RED wrong, GREEN verified. Everything else INK or grey. Big ideas only in NIGHT.
8. Real pages: `f.page(cam, key, x, y, w, rot, hl={"highlight": progress})`, and aim the camera with `f.page_xy(key, px, py, w=...)`. Sweep the highlighter as the narrator says it. Credit appears by itself.
9. Helpers: `f.ink` (hand-drawn stroke, p draws it on), `f.arrow`, `f.strike`, `f.cross`, `f.tick`, `f.pulse` (ring when something lands), `f.text`, `f.typed`, `f.math` (tag parts with `\\class{name}{..}`), `f.brace`, `f.ball`, `f.box`, `with f.card(...)`, `with f.sheet(cam)`, `with f.upright(cam, x, y)`, `with f.fade(a)`, `forest()`, `cat`, `fish`, `crate`, `disc`, `stone`.
10. Check your work by eye: `render.py sheet a4_boat --n 8 --scale .3`, `render.py still a4_boat@fire, --scale .5`, then look at the PNG with Read. Compare with the reference sheets. Fix overlaps, clipped text, dead moments, things that arrive late. Expect two or three rounds per shot.
11. If you need a new general helper, put it in your own act file or `shots/cast.py` (append only). Don't edit `engine/core.py`, `film.py` or `script.py`: post a request on the board.
