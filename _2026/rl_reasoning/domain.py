"""
The domain model of the film.  Everything else in this folder is a detail.

Ubiquitous language
-------------------
Film      An ordered list of Acts. The aggregate root.
Act       A chapter with one job in the argument ("the gradient", "the reward problem").
Beat      ONE spoken sentence, and therefore one caption. The atom of time.
Keyword   The few words of a Beat printed in coloured ink. At most one per Beat.
Shot      One continuous camera move over one World, covering one or more consecutive Beats.
World     What the shot is made of: PAPER, NIGHT, ARCHIVE, OCHRE.
Cut       How a Shot is entered: HARD, WHIP (motion-blurred pan), RIPPLE, MATCH, FADE.
Artifact  A real thing from history: a photo, a page of a paper. Always has Provenance.
Cue       A moment inside a shot, addressed by the word being spoken, never by a raw second.

Invariants (enforced by Film.validate and Timeline.validate)
------------------------------------------------------------
1. Narration owns time. Beats get their duration from the recorded voice; shots only inherit.
2. Shots tile the film: no gaps, no overlaps, every Beat belongs to exactly one Shot.
3. No Artifact without Provenance: if it is on screen, its credit is on screen.
4. A keyword must literally occur in its beat's text.
5. A frame is a pure function of (shot, time). No state between frames, so rendering is
   parallel, resumable, and any single frame can be inspected alone.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path


class Ink(str, Enum):
    """Colour carries meaning, consistently, for the whole film."""
    BLUE = "blue"      # the policy: the thing that acts
    ORANGE = "orange"  # reward: the thing that teaches
    RED = "red"        # failure, penalty, being wrong
    GREEN = "green"    # verified / correct


class World(str, Enum):
    PAPER = "paper"
    NIGHT = "night"
    ARCHIVE = "archive"
    OCHRE = "ochre"


class Cut(str, Enum):
    HARD = "hard"
    WHIP = "whip"
    RIPPLE = "ripple"
    MATCH = "match"
    FADE = "fade"


@dataclass(frozen=True)
class Beat:
    text: str                       # exactly what the caption shows
    keyword: str = ""               # substring of text
    ink: Ink = Ink.BLUE
    say: str = ""                   # pronunciation override for the voice, if it must differ
    pause: float = 0.70             # silence after the line, seconds
    caption: bool = True

    @property
    def spoken(self) -> str:
        return self.say or self.text


@dataclass(frozen=True)
class Shot:
    id: str                         # e.g. "a1_box"; also the name of its draw function
    beats: tuple[Beat, ...]
    world: World = World.PAPER
    cut: Cut = Cut.HARD
    brief: str = ""                 # what we should SEE, for whoever builds it
    artifacts: tuple[str, ...] = () # keys into assets/manifest.json
    lead: float = 0.0               # silent picture before the first word
    tail: float = 0.0               # silent picture after the last word


@dataclass(frozen=True)
class Act:
    id: str
    title: str
    job: str
    shots: tuple[Shot, ...]


@dataclass(frozen=True)
class Provenance:
    title: str
    creator: str
    year: str
    source_url: str
    licence: str
    credit: str                     # the exact line printed on screen


@dataclass(frozen=True)
class Artifact:
    key: str
    kind: str                       # "photo" | "page" | "figure"
    path: str
    provenance: Provenance


@dataclass(frozen=True)
class Film:
    title: str
    acts: tuple[Act, ...]

    @property
    def shots(self) -> list[Shot]:
        return [s for a in self.acts for s in a.shots]

    @property
    def beats(self) -> list[Beat]:
        return [b for s in self.shots for b in s.beats]

    def beat_ids(self) -> list[tuple[str, Beat]]:
        return [(f"{s.id}.{i}", b) for s in self.shots for i, b in enumerate(s.beats)]

    def validate(self, manifest: dict | None = None) -> list[str]:
        problems, seen = [], set()
        for s in self.shots:
            if s.id in seen:
                problems.append(f"duplicate shot id {s.id}")
            seen.add(s.id)
            if not s.beats and s.lead + s.tail <= 0:
                problems.append(f"{s.id}: shot has no duration")
            for b in s.beats:
                if b.keyword and b.keyword not in b.text:
                    problems.append(f"{s.id}: keyword {b.keyword!r} not in {b.text!r}")
            for k in s.artifacts:
                if manifest is not None and k not in manifest:
                    problems.append(f"{s.id}: artifact {k!r} has no provenance")
        return problems


# --------------------------------------------------------------------------- time


@dataclass(frozen=True)
class Word:
    text: str
    start: float                    # seconds, film time
    end: float


@dataclass(frozen=True)
class TimedBeat:
    id: str
    beat: Beat
    start: float                    # voice starts
    end: float                      # voice ends
    words: tuple[Word, ...] = ()


@dataclass
class TimedShot:
    shot: Shot
    start: float
    end: float
    beats: list[TimedBeat] = field(default_factory=list)

    @property
    def duration(self) -> float:
        return self.end - self.start

    def cue(self, word: str, beat: int | None = None, nth: int = 0) -> float:
        """Shot-local second at which `word` starts being spoken. The only way shots talk about time."""
        norm = lambda w: "".join(c for c in w.lower() if c.isalnum())
        want, hits = norm(word), []
        for i, tb in enumerate(self.beats):
            if beat is None or beat == i:
                hits += [w for w in tb.words if norm(w.text) == want]
        if len(hits) <= nth:
            raise KeyError(f"{self.shot.id}: no word {word!r} (nth={nth}, beat={beat})")
        return hits[nth].start - self.start

    def at(self, beat: int) -> float:
        """Shot-local second at which beat number `beat` starts."""
        return self.beats[beat].start - self.start

    def until(self, beat: int) -> float:
        return self.beats[beat].end - self.start


@dataclass
class Timeline:
    shots: list[TimedShot]

    @property
    def duration(self) -> float:
        return self.shots[-1].end

    def validate(self) -> list[str]:
        problems = []
        if abs(self.shots[0].start) > 1e-6:
            problems.append("film does not start at 0")
        for a, b in zip(self.shots, self.shots[1:]):
            if abs(a.end - b.start) > 1e-6:
                problems.append(f"gap or overlap between {a.shot.id} and {b.shot.id}")
        for s in self.shots:
            for tb in s.beats:
                if tb.start < s.start - 1e-6 or tb.end > s.end + 1e-6:
                    problems.append(f"beat {tb.id} leaks out of its shot")
        return problems

    @classmethod
    def build(cls, film: Film, voice: dict) -> "Timeline":
        """voice: {beat_id: {"duration": s, "words": [[text, start, end], ...]}} with beat-local times."""
        t, out = 0.0, []
        for s in film.shots:
            start, beats = t, []
            t += s.lead
            for i, b in enumerate(s.beats):
                bid = f"{s.id}.{i}"
                v = voice[bid]
                words = tuple(Word(w, t + a, t + z) for w, a, z in v["words"])
                beats.append(TimedBeat(bid, b, t, t + v["duration"], words))
                t += v["duration"] + b.pause
            t += s.tail
            out.append(TimedShot(s, start, t, beats))
        return cls(out)


HERE = Path(__file__).parent


def load_manifest() -> dict[str, Artifact]:
    p = HERE / "assets" / "manifest.json"
    if not p.exists():
        return {}
    raw = json.loads(p.read_text())
    return {k: Artifact(k, v["kind"], v["path"], Provenance(**v["provenance"])) for k, v in raw.items()}
