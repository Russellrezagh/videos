"""
What plays where: the mood of the score for each Shot, and the cue sheet, both addressed by shot and spoken word,
never by raw seconds, so they follow the script when it moves.

    python sound/plan.py      prints the resolved plan and every cue that no longer matches the script
"""
from __future__ import annotations

import re
import sys

# ------------------------------------------------------------------------------------------- score
# Silence is part of the score: cold open, close-up explanations, and the breath before every big idea.
MOODS = {
    "a0_wait": "silence", "a0_page": "wonder", "a0_question": "wonder",
    "a1_box": "history", "a1_curve": "history", "a1_law": "night", "a1_turing": "history", "a1_samuel": "history",
    "a1_credit": "silence", "a1_loop": "build", "a1_games": "build", "a1_move37": "wonder",
    "a2_swap": "silence", "a2_odds": "wonder", "a2_tree": "wonder", "a2_copy": "reflect",
    "a3_dials": "build", "a3_hill": "night", "a3_problem": "tension", "a3_trick": "build", "a3_walk": "reveal",
    "a3_softmax": "silence", "a3_noise": "tension", "a3_baseline": "reflect",
    "a4_poem": "reflect", "a4_backflip": "history", "a4_rm": "history", "a4_instruct": "build", "a4_ppo": "tension",
    "a4_leash": "silence", "a4_boat": "build", "a4_sign": "tension", "a4_goodhart": "tension", "a4_dpo": "silence",
    "a5_cot": "wonder", "a5_why": "wonder", "a5_check": "reflect", "a5_o1": "history", "a5_r1": "silence",
    "a5_grpo": "build", "a5_zero": "build", "a5_count": "silence", "a5_wait": "night",
    "a6_same": "silence", "a6_attend": "wonder", "a6_search": "reflect", "a6_factory": "build", "a6_dial": "build",
    "a6_distill": "reflect",
    "a7_now": "wonder", "a7_limits": "tension", "a7_line": "reveal", "a7_home": "end",
}
BY_WORLD = {"paper": "wonder", "night": "night", "archive": "history", "ochre": "history"}
HOLD_BREATH = 1.1            # the music lets go this long before a RIPPLE

# ------------------------------------------------------------------------------------------ effects
# Cuts sound by themselves: WHIP -> whoosh, RIPPLE -> boom. Everything below is on top of that.
CUTS = {"whip": ("whoosh", -5.0), "ripple": ("boom", -1.0)}
MUTE_CUT = {"a5_wait", "a7_line"}      # these land on a word instead, see below

# shot.beat  word (or ^ start, $ end) with optional +/- seconds, effect, dB, options
SHEET = """
a0_wait.0   ^-0.1            scribble    0   dur=3.1
a0_wait.1   stops            strike      0
a0_wait.2   wait,            tick        0
a0_wait.2   wait.            tick        0
a0_wait.2   Wait.#2          boom        0
a0_page.0   ^+0.25           paper      -3
a0_page.0   printed          highlighter 0   dur=0.9
a0_page.2   score.           chime      -4
a0_question.0 wait           pop        -2
a0_question.2 cat.           hit        -1

a1_box.0    box.+0.15        clunk       0
a1_box.1    fish.            chime      -7   note=76
a1_box.3    scratches.       pencil      3   dur=0.55
a1_box.3    bites.           pencil      1   dur=0.3
a1_box.3    squeezes         pencil     -1   dur=0.7
a1_box.4    loop.+0.25       clunk       2
a1_box.4    loop.+0.55       chime      -1
a1_curve.0  back.            clunk      -5
a1_curve.0  again.#1         clunk      -7
a1_curve.0  again.#2         clunk      -9
a1_curve.1  Bit              ink        -1   dur=2.0
a1_curve.2  insight          strike      0
a1_curve.4  stamped          hit         1
a1_curve.4  stamped+0.05     pulse      -3   dur=0.8
a1_law.2    more             boom       -1
a1_law.2    more+0.1         ripple      0
a1_turing.1 guesses.         pencil      0   dur=0.5
a1_turing.1 cancelled.       strike      0
a1_turing.1 cancelled.+0.3   wrong      -6
a1_turing.2 permanent.       ink         2   dur=0.8
a1_turing.2 permanent.+0.4   chime      -5
a1_samuel.0 checkers.        stone      -5
a1_samuel.1 plays            stone      -7
a1_samuel.1 itself,          stone      -8
a1_samuel.1 hour#1           stone      -9
a1_samuel.1 hour#2           stone     -10
a1_samuel.2 better           stone      -4
a1_credit.0 result.          chime      -5
a1_credit.1 which            pencil     -2   dur=1.2
a1_loop.1   acts.            pop         1   note=69
a1_loop.1   answers.         pop         1   note=64
a1_loop.1   reward           chime      -2
a1_loop.3   policy.          boom       -2
a1_games.1  Backgammon,      paper       0
a1_games.2  Atari,           paper       0
a1_games.3  Go,              paper       0
a1_games.3  Go,+0.35         stone      -4
a1_move37.0 thirty-seven.    stone       2
a1_move37.0 thirty-seven.+0.05 boom     -4
a1_move37.0 thirty-seven.+0.1  ripple    0

a2_swap.0   words.           typing     -4   dur=0.9
a2_swap.2   next?            tick        0
a2_odds.0   probability.-0.6 pencil     -2   dur=1.0
a2_odds.1   rolls-0.1        dice        1
a2_odds.2   policy.          hit        -2
a2_odds.3   state.           pop         0
a2_odds.3   action.          pop         2   note=81
a2_tree.0   forks.-0.9       pencil     -2   dur=1.3
a2_tree.2   home.            chime      -2
a2_copy.0   copies.          typing     -3   dur=1.0
a2_copy.3   write            typing     -4   dur=1.6
a2_copy.3   questions.+0.2   strike      0
a2_copy.5   reward.          hit         0
a2_copy.5   reward.          chime      -1

a3_dials.0  billions-0.2     typing     -9   dur=1.6 rate=22
a3_dials.1  theta.           hit        -2
a3_dials.2  shift            ripple     -2
a3_hill.4   gradient.        boom        0
a3_problem.0 problem.        wrong      -1
a3_problem.1 dice.-0.5       dice        1
a3_problem.2 slope           strike      0
a3_problem.4 jumps.          wrong      -1
a3_trick.0  Williams         paper      -3
a3_trick.1  reward           strike      0
a3_trick.2  odds             hit        -3
a3_trick.3  direction        ink         2   dur=1.6
a3_trick.4  Multiply         ink         2   dur=0.9
a3_trick.4  score.           chime      -2
a3_trick.5  Average          ink         2   dur=1.0
a3_trick.6  policy           boom        0
a3_walk.1   Score            chime      -6
a3_walk.1   Score+0.25       right      -6
a3_walk.1   Score+0.55       wrong      -7
a3_walk.2   every            pulse       0   dur=1.3
a3_walk.3   less.            wrong      -3
a3_walk.4   again,           pulse      -5   dur=0.7
a3_walk.4   million          pulse      -7   dur=0.45
a3_walk.5   box,             clunk      -4
a3_softmax.1 one             pencil     -1   dur=0.6
a3_softmax.2 dice            dice        0   dur=0.7
a3_softmax.2 right.          right      -1
a3_softmax.3 Up              chime      -1
a3_softmax.4 pushed          wrong      -4
a3_softmax.5 bigger          hit        -1
a3_noise.1  same             pop         0
a3_noise.2  comma.           tick        2
a3_noise.3  shakes.          pencil      2   dur=0.9
a3_baseline.0 subtract       pencil     -1   dur=0.9
a3_baseline.1 up.            chime      -4
a3_baseline.1 down.          wrong      -5
a3_baseline.2 advantage.     hit        -2
a3_baseline.4 lot            right      -1

a4_poem.0   wins.            stone      -4
a4_poem.1   poem?-0.8        typing     -4   dur=1.0
a4_poem.4   know             chime      -7
a4_backflip.0 pairs          paper      -3
a4_backflip.1 Which          tick       -1
a4_backflip.2 can            whoosh     -9   dur=0.7
a4_backflip.2 one.+0.1       right      -2
a4_rm.1     number,          ink         0   dur=0.7
a4_rm.2     reward           hit        -1
a4_rm.2     reward           chime      -4
a4_instruct.0 language       highlighter -1  dur=1.0
a4_instruct.1 People         paper      -4
a4_instruct.2 People         paper      -4
a4_instruct.3 Then           paper      -4
a4_instruct.4 hundred        hit        -4
a4_instruct.6 ChatGPT.       boom       -2
a4_ppo.1    fall             whoosh     -8   dur=1.1
a4_ppo.1    cliff.+0.15      wrong       0
a4_ppo.3    stops            clunk      -5
a4_leash.0  leash            pop         0
a4_leash.1  further          pencil     -2   dur=1.4
a4_boat.0   fooled.          wrong      -3
a4_boat.2   three            pop         1   note=71
a4_boat.2   three+0.18       pop         1   note=74
a4_boat.2   three+0.36       pop         1   note=78
a4_boat.3   round            chime      -7   note=76
a4_boat.3   round#2          chime      -7   note=76
a4_boat.3   crashing         wrong      -4
a4_boat.4   higher           chime      -4
a4_boat.5   Not              boom       -4
a4_sign.0   sign             strike      1
a4_sign.2   filthy           wrong       0
a4_sign.3   down.            boom       -3
a4_goodhart.1 climbing,      pulse      -8   dur=0.6
a4_goodhart.2 falls.         wrong      -1
a4_goodhart.3 right.         hit        -2
a4_dpo.0    DPO.             paper      -4
a4_dpo.1    judge            whoosh    -11   dur=0.6
a4_dpo.1    straight         ink         1   dur=0.8

a5_cot.1    thinking?        hit        -1
a5_cot.3    working          ink         1   dur=1.6
a5_cot.4    57.              right       0
a5_why.1    trip             riser      -9   dur=1.2
a5_why.3    writes           tick        0
a5_why.4    memory.          hit        -3
a5_why.5    small            pop         0
a5_check.1  don't.           hit         0
a5_check.2  Maths.           right      -4
a5_check.2  Code.            right      -4
a5_check.3  Let              scribble    1   dur=2.4
a5_check.5  Right,           right       1
a5_check.5  Wrong,           wrong       0
a5_o1.0     o1.              hit        -3
a5_o1.1     longer           ink         0   dur=1.6
a5_o1.2     longer           ink         0   dur=1.6
a5_o1.3     don't            strike      0
a5_r1.0     prints           paper       2
a5_r1.0     prints+0.05      boom       -5
a5_r1.0     recipe.          highlighter 0   dur=0.8
a5_grpo.1   sixteen          pencil      0   dur=1.2
a5_grpo.2   Mark             right      -4
a5_grpo.2   all.             wrong      -7
a5_grpo.3   average          ink         1   dur=0.8
a5_grpo.4   up.              chime      -3
a5_grpo.4   down.            wrong      -4
a5_grpo.5   judge.           hit         0
a5_zero.1   mark.            right      -5
a5_zero.2   starts           ink         0   dur=2.2
a5_zero.3   71.              right       0
a5_zero.4   answers          scribble    1   dur=2.0
a5_zero.6   wait.            boom       -2
a5_count.0  counted          typing     -5   dur=0.7
a5_count.1  hardly           ink        -1   dur=1.5
a5_count.2  takes-0.02       riser      -3   dur=2.0
a5_count.2  takes            hit         0
a5_wait.1   wait,            pop         2
a5_wait.2   right            right      -4
a5_wait.3   every            pulse       0   dur=1.2
a5_wait.4   Thousands        pulse      -5   dur=0.8
a5_wait.4   later,           pulse      -3   dur=0.6
a5_wait.5   stamped-0.02     riser      -6   dur=1.6
a5_wait.5   stamped          boom        1

a6_same.1   nothing.         wrong      -3
a6_same.2   transformer.     paper      -5
a6_same.4   thinking.        scribble    0   dur=1.8
a6_same.4   answer.          tick        0
a6_attend.0 looks            whoosh    -12   dur=0.7
a6_attend.1 mistakes.        wrong      -2
a6_attend.2 change           right      -1
a6_search.1 dropped          strike      1
a6_search.2 writing.         scribble    0   dur=1.3
a6_factory.1 write           typing     -3   dur=0.8
a6_factory.2 marks           right      -3
a6_factory.3 turns           clunk      -7
a6_factory.4 back            whoosh    -11   dur=0.8
a6_dial.0   dial             pencil      0   dur=0.7
a6_dial.1   longer.          scribble    0   dur=1.4
a6_dial.1   ten              dice       -5   dur=0.7
a6_dial.2   Better           right      -2
a6_distill.0 copied.         typing     -6   dur=0.7
a6_distill.1 small           pop         1
a6_distill.1 reason          chime      -4

a7_now.0    Paul             paper      -3
a7_now.1    print,           highlighter 0   dur=0.9
a7_now.4    right.           boom       -3
a7_now.4    right.           right      -1
a7_limits.0 dark.            hit        -3
a7_limits.2 hint,            paper      -7
a7_limits.3 change           strike      0
a7_limits.4 key.             wrong      -5
a7_line.0   one              boom        0
a7_line.1   cat.             clunk      -5
a7_line.1   player.          stone      -4
a7_line.1   chatbot.         typing     -5   dur=0.5
a7_line.1   wait.            tick        0
a7_line.2   Score            chime      -2
a7_line.2   Push.            pulse      -1   dur=0.9
a7_line.3   fish.            chime      -3   note=76
a7_home.0   loop             pencil     -3   dur=0.4
a7_home.0   door             clunk       1
a7_home.1   word             tick        1
a7_home.1   score            chime      -2
a7_home.3   stamped          boom        1
a7_home.3   in.+0.35         bell        2
"""


def _norm(w):
    return "".join(c for c in w.lower() if c.isalnum())


def _resolve(ts, beat, where):
    """'word#2+0.3' -> film seconds. '^' is the start of the beat, '$' its end."""
    m = re.fullmatch(r"(.+?)(?:#(\d+))?([+-][\d.]+)?", where)
    word, nth, off = m[1], int(m[2] or 1), float(m[3] or 0)
    tb = ts.beats[beat]
    if word == "^":
        return tb.start + off
    if word == "$":
        return tb.end + off
    hits = [w for w in tb.words if _norm(w.text) == _norm(word)]
    return hits[nth - 1].start + off


def cues(timeline, problems=None) -> list[dict]:
    out, problems = [], [] if problems is None else problems
    shots = {t.shot.id: t for t in timeline.shots}
    for i, t in enumerate(timeline.shots):
        if t.shot.cut.value in CUTS and t.shot.id not in MUTE_CUT and i:
            name, gain = CUTS[t.shot.cut.value]
            out.append({"t": t.start, "sfx": name, "gain": gain, "why": f"cut to {t.shot.id}"})
    for line in SHEET.strip().splitlines():
        if not line.strip():
            continue
        ref, where, name, gain, *opts = line.split()
        shot, beat = ref.split(".")
        try:
            t = _resolve(shots[shot], int(beat), where)
        except (KeyError, IndexError):
            problems.append(f"cue lost: {line.strip()}")
            continue
        out.append({"t": round(t, 3), "sfx": name, "gain": float(gain), "why": f"{ref} {where}", **{k: float(v) for k, v in (o.split("=") for o in opts)}})
    for c in out:
        if "steps" in c:
            c["steps"] = int(c["steps"])
    return sorted(out, key=lambda c: c["t"])


def sections(timeline) -> list[tuple[float, float, str]]:
    out = []
    for i, t in enumerate(timeline.shots):
        mood = MOODS.get(t.shot.id) or BY_WORLD.get(t.shot.world.value, "wonder")
        nxt = timeline.shots[i + 1] if i + 1 < len(timeline.shots) else None
        end = t.end - (HOLD_BREATH if nxt and nxt.shot.cut.value == "ripple" else 0)
        if out and out[-1][2] == mood and abs(out[-1][1] - t.start) < 1e-3:
            out[-1] = (out[-1][0], end, mood)
        else:
            out.append((t.start, end, mood))
    return out


if __name__ == "__main__":
    import json
    from pathlib import Path
    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(here.parent))
    from domain import Timeline
    from script import FILM
    tl = Timeline.build(FILM, json.loads((here / "build" / "voice.json").read_text()))
    bad: list[str] = []
    cs = cues(tl, bad)
    for a, z, m in sections(tl):
        print(f"{int(a // 60)}:{a % 60:04.1f} - {int(z // 60)}:{z % 60:04.1f}  {m}")
    print(f"{len(cs)} cues")
    print("\n".join(bad + [f"no mood for {t.shot.id}" for t in tl.shots if t.shot.id not in MOODS]) or "every cue resolves")
