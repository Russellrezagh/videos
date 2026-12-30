"""Scenes that are timed by the narration, and that stop to let the viewer think."""
from __future__ import annotations

import json
from contextlib import contextmanager

import numpy as np
from manim import (
    DOWN, LEFT, ORIGIN, RIGHT, UP, Create, FadeIn, FadeOut, LaggedStart, Line, MovingCameraScene, Transform, VGroup,
    config, rate_functions as rf,
)

from script import BEATS, CHAPTERS

from . import voice
from .mobjects import QuestionSlip
from .paths import TIMELINE
from .theme import BLACK, FAINT, bold

config.background_color = BLACK
TITLES = {c.scene: c.title for c in CHAPTERS}


class Spoken:
    """One narrated beat while it is being filmed."""

    def __init__(self, scene, beat, start: float):
        self.scene, self.start = scene, start
        self.recording = voice.load(beat)

    def at(self, mark: str) -> float:
        return self.start + self.recording.marks[mark]

    def until(self, mark: str, lead: float = 0.12) -> None:
        """Hold until just before the marked word is spoken."""
        self.scene.hold(self.at(mark) - lead - self.scene.now)

    def left_until(self, mark: str, least: float = 0.4, most: float = 9.0) -> float:
        """Seconds available before a mark; use as an animation's run_time."""
        return float(np.clip(self.at(mark) - self.scene.now, least, most))

    @property
    def left(self) -> float:
        return self.start + self.recording.duration - self.scene.now


class NarratedScene(MovingCameraScene):
    def setup(self):
        super().setup()
        self.events: list[dict] = []

    @property
    def now(self) -> float:
        return self.renderer.time

    def hold(self, seconds: float) -> None:
        if seconds > 1.5 / config.frame_rate:
            self.wait(seconds)

    @contextmanager
    def say(self, beat_id: str, gap: float = 0.45):
        spoken = Spoken(self, BEATS[beat_id], self.now)
        self.events.append({"kind": "voice", "id": beat_id, "t": self.now})
        yield spoken
        overrun = -spoken.left
        if overrun > 0.6:
            print(f"[pace] {type(self).__name__}.{beat_id} runs {overrun:.1f}s past its narration", flush=True)
        self.hold(spoken.left + gap)

    def sfx(self, name: str, gain: float = 1.0, delay: float = 0.0) -> None:
        self.events.append({"kind": "sfx", "id": name, "t": self.now + delay, "gain": gain})

    # --- questions: pose one, give the viewer time, then clear it away -----------
    def pose(self, *rows: str, at=None, size: float = 40, run_time: float = 0.55) -> QuestionSlip:
        slip = QuestionSlip(*rows, size=size)
        slip.move_to(at if at is not None else UP * 3)
        side = np.sign(slip.get_center()[1]) or 1
        self.sfx("paper", 0.8)
        self.play(FadeIn(slip, shift=DOWN * 1.2 * side, rate_func=rf.ease_out_back), run_time=run_time)
        self.slip = slip
        return slip

    def think(self, seconds: float = 5.0, *meanwhile) -> None:
        """Silence, with a pencil line running out. The music knows about these too."""
        self.events.append({"kind": "think", "t": self.now, "duration": seconds})
        line, left = self.slip.timer, self.slip.timer.get_start()
        spent = Line(left, left + RIGHT * 0.01, color=line.get_color(), stroke_width=6).set_z_index(20)
        self.play(Transform(line, spent, rate_func=rf.linear, run_time=seconds), *meanwhile)
        self.sfx("reveal", 0.7)
        side = np.sign(self.slip.get_center()[1]) or 1
        self.play(FadeOut(self.slip, shift=UP * 1.0 * side), run_time=0.35)

    # --- staging -------------------------------------------------------------------
    def chapter(self) -> None:
        """The chapter's question, on its own for a moment."""
        title = bold(TITLES[type(self).__name__], 60)
        rule = Line(LEFT, RIGHT, color=FAINT, stroke_width=3).set_width(title.width).next_to(title, DOWN, buff=0.3)
        self.sfx("page", 0.7)
        self.play(FadeIn(title, shift=UP * 0.15), Create(rule), run_time=0.8)
        self.wait(1.1)
        self.play(FadeOut(VGroup(title, rule)), run_time=0.5)

    def deal(self, *mobs, start=None, lag: float = 0.12, run_time: float | None = None) -> None:
        """Cards slide in from the dealer, one flick each."""
        start = start if start is not None else UP * 4 + RIGHT * 3
        n = len(mobs)
        for i in range(n):
            self.sfx("card", 0.8, delay=lag * i + 0.1)
        self.play(LaggedStart(*[FadeIn(m, shift=(m.get_center() - start) * 0.3, rate_func=rf.ease_out_cubic) for m in mobs],
                              lag_ratio=lag / 0.5 if n > 1 else 0), run_time=run_time or 0.5 + lag * (n - 1))

    def slide_chips(self, stack: VGroup, target, run_time: float = 0.6, gain: float = 0.8, **kwargs) -> None:
        """Chips slide across the felt, a few at a time."""
        self.sfx("chips", gain, delay=run_time * 0.55)
        shift = np.asarray(target) - stack.get_center()
        self.play(LaggedStart(*[c.animate.shift(shift) for c in stack], lag_ratio=0.25 / max(1, len(stack))), run_time=run_time, **kwargs)

    def clear_all(self, run_time: float = 0.5, keep=()) -> None:
        gone = [m for m in self.mobjects if m not in keep and m is not self.camera.frame]
        if gone:
            self.play(*[FadeOut(m) for m in gone], run_time=run_time)

    def zoom(self, target, width: float = 8, run_time: float = 1.2, **kwargs):
        point = target if isinstance(target, np.ndarray) else target.get_center()
        return self.camera.frame.animate(run_time=run_time, rate_func=rf.ease_in_out_cubic, **kwargs).set(width=width).move_to(point)

    def pull_back(self, run_time: float = 1.2):
        return self.zoom(ORIGIN, config.frame_width, run_time)

    def tear_down(self):
        super().tear_down()
        TIMELINE.mkdir(parents=True, exist_ok=True)
        (TIMELINE / f"{type(self).__name__}.json").write_text(
            json.dumps({"duration": self.now, "events": self.events}, indent=1))
