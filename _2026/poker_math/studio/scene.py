"""Scenes that are timed by the narration instead of by hand."""
from __future__ import annotations

import json
from contextlib import contextmanager

import numpy as np
from manim import (
    DOWN, LEFT, ORIGIN, RIGHT, UP, FadeIn, FadeOut, Group, LaggedStart, MovingCameraScene, ThreeDScene, VGroup,
    config, rate_functions as rf,
)

from domain.cards import Suit
from script import BEATS, CHAPTERS

from . import voice
from .mobjects import suit_shape
from .paths import TIMELINE
from .theme import IVORY, MUTED, NIGHT, PRICE, felt_background, lines, serif, words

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


class Narrated:
    """Mixin: narration, sound cues, chapter openings, and a timeline for the sound mix."""

    def setup(self):
        super().setup()
        self.camera.background_image = felt_background()
        self.camera.init_background()
        self.events: list[dict] = []

    @property
    def now(self) -> float:
        return self.renderer.time

    def hold(self, seconds: float) -> None:
        if seconds > 1.5 / config.frame_rate:
            self.wait(seconds)

    @contextmanager
    def say(self, beat_id: str, gap: float = 0.35):
        spoken = Spoken(self, BEATS[beat_id], self.now)
        self.events.append({"kind": "voice", "id": beat_id, "t": self.now})
        yield spoken
        overrun = -spoken.left
        if overrun > 0.6:
            print(f"[pace] {type(self).__name__}.{beat_id} runs {overrun:.1f}s past its narration", flush=True)
        self.hold(spoken.left + gap)

    def sfx(self, name: str, gain: float = 1.0, delay: float = 0.0) -> None:
        self.events.append({"kind": "sfx", "id": name, "t": self.now + delay, "gain": gain})

    def deal(self, *mobs, start=None, lag: float = 0.12, run_time: float | None = None, **kwargs) -> None:
        """Cards slide in from off-table, one flick each."""
        start = start if start is not None else UP * 5 + RIGHT * 6
        n = len(mobs)
        run_time = run_time or 0.55 + lag * (n - 1)
        for i in range(n):
            self.sfx("card", 0.8, delay=lag * i + 0.12)
        self.play(LaggedStart(*[
            FadeIn(m, shift=(m.get_center() - start) * 0.35, rate_func=rf.ease_out_cubic) for m in mobs
        ], lag_ratio=lag / 0.55 if n > 1 else 0), run_time=run_time, **kwargs)

    def clear_table(self, run_time: float = 0.5, keep=()) -> None:
        gone = [m for m in self.mobjects if m not in keep and m is not getattr(self.camera, "frame", None)]
        if gone:
            self.play(*[FadeOut(m) for m in gone], run_time=run_time)

    def open_chapter(self, number: str, suit: Suit) -> None:
        """A suit swells to fill the frame and carries the chapter's question."""
        shape = suit_shape(suit, 0.05, color="#0A211A")
        rows = _wrap(TITLES[type(self).__name__])
        title = lines(*rows, size=74, make=serif, buff=0.3)
        if title.width > 12:
            title.scale_to_fit_width(12)
        kicker = words(number, 28, PRICE, weight="BOLD").next_to(title, UP, buff=0.55)
        card = VGroup(kicker, title).move_to(ORIGIN)
        self.sfx("whoosh", 0.55)
        self.play(shape.animate(rate_func=rf.ease_in_cubic).scale_to_fit_height(46), run_time=0.75)
        self.play(FadeIn(kicker, shift=UP * 0.2), LaggedStart(*[FadeIn(r, shift=UP * 0.3) for r in title],
                                                             lag_ratio=0.25), run_time=0.7)
        self.wait(1.15)
        self.play(FadeOut(card, shift=UP * 0.4), FadeOut(shape), run_time=0.55)

    def tear_down(self):
        super().tear_down()
        TIMELINE.mkdir(parents=True, exist_ok=True)
        name = type(self).__name__
        (TIMELINE / f"{name}.json").write_text(json.dumps({"duration": self.now, "events": self.events}, indent=1))


class NarratedScene(Narrated, MovingCameraScene):
    def zoom(self, target, width: float | None = None, run_time: float = 1.2, **kwargs):
        """The camera as narrator: push in on what is being talked about."""
        frame = self.camera.frame
        point = target if isinstance(target, np.ndarray) else target.get_center()
        width = width or max(target.width * 1.6, 5)
        return frame.animate(run_time=run_time, rate_func=rf.ease_in_out_cubic, **kwargs).set(width=width).move_to(point)

    def pull_back(self, run_time: float = 1.2):
        return self.zoom(ORIGIN, config.frame_width, run_time)


class NarratedScene3D(Narrated, ThreeDScene):
    pass


def _wrap(title: str, limit: int = 26) -> list[str]:
    if ": " in title:
        head, tail = title.split(": ")
        title = tail[0].upper() + tail[1:]
    rows, row = [], ""
    for word in title.split():
        if len(row) + len(word) + 1 > limit and row:
            rows.append(row)
            row = word
        else:
            row = f"{row} {word}".strip()
    return rows + [row]
