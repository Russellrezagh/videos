"""The players: gumdrops with eyes. They show who is thinking, scheming or worried."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from manim import DOWN, LEFT, RIGHT, UP, Circle, Ellipse, Line, Succession, Transform, VGroup, VMobject, rate_functions as rf

from .theme import BLUE, GREEN, INK, PURPLE, RED


@dataclass(frozen=True)
class Face:
    eye: float = 1.0      # how open
    pupil: float = 1.0
    brow: float = 0.0     # tilt: positive is worried, negative is scheming
    lift: float = 0.0     # brow height
    smile: float = 0.35
    mouth: float = 1.0    # width
    slide: float = 0.0    # mouth pulled to one side
    look: tuple[float, float] = (0.0, 0.0)


FACES = {
    "calm": Face(),
    "happy": Face(eye=1.05, lift=0.05, smile=1.0, mouth=1.25),
    "thinking": Face(brow=0.1, lift=0.07, smile=-0.1, mouth=0.7, slide=0.12, look=(0.5, 0.9)),
    "sly": Face(eye=0.55, brow=-0.45, lift=-0.05, smile=0.55, mouth=1.0, slide=0.1),
    "worried": Face(eye=1.12, pupil=0.75, brow=0.5, lift=0.06, smile=-0.55),
    "sad": Face(eye=0.75, brow=0.5, smile=-0.8, look=(0, -0.7)),
    "shocked": Face(eye=1.35, pupil=0.6, lift=0.14, smile=0.0, mouth=0.45),
    "bored": Face(eye=0.45, smile=0.0, look=(0.6, -0.2)),
    "angry": Face(eye=0.75, brow=-0.6, lift=-0.06, smile=-0.8, mouth=1.1),
}
COLORS = {"Blue": BLUE, "Red": RED, "Green": GREEN, "Purple": PURPLE}


class Player(VGroup):
    """`Player("Red", "sly")`. Change expression with `player.feel("worried")`, an animation."""

    def __init__(self, who: str = "Blue", mood: str = "calm", height: float = 1.5, look=None, color: str | None = None):
        super().__init__()
        self.who, self.mood, self.look, self.h = who, mood, look, height
        self.shade = color or COLORS[who]
        f = FACES[mood]
        body = VMobject(stroke_width=0, fill_color=self.shade, fill_opacity=1)
        body.start_new_path(np.array([-0.62, -0.75, 0]))
        for points in ([[-0.78, -0.75], [-0.80, -0.62], [-0.78, -0.45]], [[-0.72, 0.35], [-0.5, 0.75], [0, 0.75]],
                       [[0.5, 0.75], [0.72, 0.35], [0.78, -0.45]], [[0.80, -0.62], [0.78, -0.75], [0.62, -0.75]],
                       [[0.2, -0.75], [-0.2, -0.75], [-0.62, -0.75]]):
            body.add_cubic_bezier_curve_to(*[np.array([x, y, 0]) for x, y in points])
        gaze = np.array(look if look is not None else f.look, dtype=float)
        whites, pupils, brows = VGroup(), VGroup(), VGroup()
        for side in (-1, 1):
            at = np.array([0.25 * side, 0.1, 0])
            whites.add(Ellipse(width=0.36, height=0.46 * f.eye, stroke_width=0, fill_color="#FFFFFF", fill_opacity=1).move_to(at))
            dot = Circle(radius=0.095 * f.pupil, stroke_width=0, fill_color="#111114", fill_opacity=1)
            pupils.add(dot.move_to(at + np.array([gaze[0] * 0.08, gaze[1] * 0.115 * f.eye, 0])))
            y = 0.1 + 0.23 * f.eye + 0.09 + f.lift
            tilt = 0.16 * f.brow
            brows.add(Line([side * 0.10, y + tilt, 0], [side * 0.40, y - tilt, 0], color=INK, stroke_width=4 * height / 1.5))
        w = 0.17 * f.mouth
        if mood == "shocked":
            mouth = Ellipse(width=0.16, height=0.2, stroke_width=0, fill_color=INK, fill_opacity=1).shift(DOWN * 0.42)
        else:
            mouth = VMobject(stroke_color=INK, stroke_width=4.5 * height / 1.5)
            y = -0.33
            mouth.start_new_path(np.array([-w + f.slide, y, 0]))
            mouth.add_cubic_bezier_curve_to(*[np.array([x + f.slide, y - d, 0]) for x, d in
                                              ((-w / 2, 0.2 * f.smile), (w / 2, 0.2 * f.smile), (w, 0))])
        self.body, self.whites, self.pupils, self.brows, self.mouth = body, whites, pupils, brows, mouth
        self.add(body, whites, pupils, brows, mouth)
        self.scale(height / 1.5)

    def _as(self, mood: str, look=None) -> "Player":
        """The same player, in the same place and at the same size, with another face."""
        new = Player(self.who, mood, self.h, look, self.shade)
        size = self.body.height / new.body.height
        return new.scale(size).shift(self.body.get_center() - new.body.get_center())

    def feel(self, mood: str | None = None, look=None, run_time: float = 0.45) -> Transform:
        self.mood = mood or self.mood
        self.look = look
        return Transform(self, self._as(self.mood, look), run_time=run_time, rate_func=rf.ease_out_cubic)

    def look_at(self, target, run_time: float = 0.35) -> Transform:
        point = target if isinstance(target, np.ndarray) else target.get_center()
        d = point - self.body.get_center()
        return self.feel(None, tuple((d / max(np.linalg.norm(d), 1e-6))[:2]), run_time)

    def blink(self) -> Succession:
        shut = self.copy()
        shut[1].stretch(0.08, 1)
        shut[2].stretch(0.08, 1)
        return Succession(Transform(self, shut, run_time=0.09), Transform(self, self.copy(), run_time=0.12))
