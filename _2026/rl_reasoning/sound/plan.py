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
    "a1_box": "history", "a1_curve": "history", "a1_law": "night", "a1_turing": "silence", "a1_samuel": "history",
    "a1_credit": "silence", "a1_loop": "build", "a1_games": "build", "a1_move37": "silence",
    "a2_swap": "silence", "a2_odds": "wonder", "a2_softmax": "silence", "a2_tree": "wonder", "a2_chain": "silence", "a2_copy": "silence",
    "a3_dials": "silence", "a3_hill": "night", "a3_goal": "silence", "a3_problem": "tension", "a3_trick": "build", "a3_sum": "silence",
    "a3_proof": "silence", "a3_logwhy": "clock", "a3_walk": "reveal", "a3_slope": "silence", "a3_softmax": "silence", "a3_copy": "wonder",
    "a3_noise": "silence", "a3_baseline": "reflect", "a3_zero": "silence", "a3_simplex": "night", "a3_value": "wonder", "a3_gae": "silence",
    "a4_poem": "silence", "a4_backflip": "history", "a4_rm": "history", "a4_rmmath": "silence", "a4_instruct": "build", "a4_ppo": "silence",
    "a4_ratio": "tension", "a4_clip": "clock", "a4_leash": "silence", "a4_kl": "silence", "a4_tilt": "night", "a4_boat": "build",
    "a4_sign": "silence", "a4_goodhart": "tension", "a4_dpo": "silence", "a4_dpomath": "silence",
    "a5_cot": "wonder", "a5_why": "wonder", "a5_check": "silence", "a5_verifier": "clock", "a5_hidden": "silence", "a5_prm": "silence",
    "a5_rollout": "wonder", "a5_o1": "history", "a5_r1": "silence", "a5_grpo": "build", "a5_byhand": "silence", "a5_edge": "reflect",
    "a5_zero": "build", "a5_count": "silence", "a5_wait": "night",
    "a6_same": "silence", "a6_attend": "wonder", "a6_search": "silence", "a6_factory": "build", "a6_code": "silence", "a6_recipe": "history",
    "a6_cracks": "tension", "a6_gspo": "silence", "a6_tools": "build", "a6_genver": "clock", "a6_dial": "build", "a6_distill": "silence",
    "a6_opd": "reflect",
    "a7_models": "build", "a7_now": "wonder", "a7_limits": "tension", "a7_hide": "silence", "a7_map": "gather", "a7_line": "reveal",
    "a7_home": "end",
}
# A quiet shot where music enters for one thought only: shot -> (from, to, mood), in the cue sheet's words. Where a proof closes it is a
# lift: the score plays A D E F#, stops on the word, and the chime on that word (note=74) is the D that was missing.
SPANS = {
    "a3_proof": ("5 average.-1.2", "6 proof.", "lift"), "a3_zero": ("4 That's", "5 nothing", "lift"),
    "a4_dpomath": ("4 Subtract-1.6", "4 cancels.", "lift"), "a5_hidden": ("5 But", "6 it.", "lift"),
    "a3_gae": ("4 So", "6 $", "reflect"),
}
BY_WORLD = {"paper": "wonder", "night": "night", "archive": "history", "ochre": "history"}
HOLD_BREATH = 1.1            # the music lets go this long before a RIPPLE

# ------------------------------------------------------------------------------------------ effects
# Cuts sound by themselves: WHIP -> whoosh, RIPPLE -> boom. The sheet is on top of that.
CUTS = {"whip": (("whoosh", -5.0),), "ripple": (("boom", -1.0), ("ripple", -1.0))}
CUT_OVERRIDE = {"a5_wait": (("hit", -3.0), ("ripple", 0.0))}      # the boom there is saved for "stamped in"

# shot.beat  word (or ^ start, $ end) with optional +/- seconds, effect, dB, options
SHEET = """
# --- act 0
a0_wait.0   A-0.10           ink         1   dur=0.75
a0_wait.0   is               ink         1   dur=0.8
a0_wait.0   through+0.2      ink         1   dur=0.8
a0_wait.0   problem.+0.1     scribble    1   dur=0.9
a0_wait.1   stops.           strike     -2
a0_wait.2   Wait,            tick        1
a0_wait.2   wait.#2          tick        1
a0_wait.2   Wait.#3          boom        0
a0_page.0   ^+0.12           paper      -3
a0_page.0   printed-0.1      highlighter 0   dur=1.1
a0_page.2   score.           chime      -5
a0_question.0 wait           pop         0
a0_question.2 cat.-0.3       hit         0

# --- act 1
a1_box.0    ^+1.95           paper      -2
a1_box.0    ^+2.10           ink        -2   dur=1.2
a1_box.1    fish.            chime      -8   note=76
a1_box.2    loop             pencil     -3   dur=0.5
a1_box.3    scratches.       pencil      4   dur=0.55
a1_box.3    bites.           pencil      1   dur=0.28
a1_box.3    squeezes         pencil     -1   dur=0.7
a1_box.4    loop.+0.25       clunk       2
a1_box.4    loop.+0.55       chime      -1
a1_curve.0  ^+0.38           paper      -4
a1_curve.0  back.            clunk      -6
a1_curve.0  again.#1         clunk      -8
a1_curve.0  again.#2         clunk     -10
a1_curve.1  Bit              ink        -1   dur=2.0
a1_curve.2  insight          strike      0
a1_curve.4  ^+0.42           paper      -2
a1_curve.4  stamped+0.15     hit         1
a1_curve.4  stamped+0.2      pulse      -4   dur=0.8
a1_law.1    Try              ripple      1
a1_law.2    more             boom        0
a1_law.2    more+0.1         ripple      0
a1_turing.0 Alan-0.35        pencil     -2   dur=0.9
a1_turing.1 guesses.         pencil      1   dur=0.5
a1_turing.1 cancelled.       strike      0
a1_turing.1 cancelled.+0.25  wrong      -5
a1_turing.2 permanent.-0.1   ink         2   dur=0.7
a1_turing.2 permanent.+0.05  chime      -3
a1_samuel.0 checkers.        stone      -5
a1_samuel.1 plays            stone      -7
a1_samuel.1 itself,          stone      -8
a1_samuel.1 hour#1           stone      -9
a1_samuel.1 hour#2           stone     -10
a1_samuel.2 better           stone      -4
a1_credit.0 result.          chime      -2
a1_credit.1 which            pencil     -2   dur=1.2
a1_loop.1   acts.+0.1        ink         1   dur=0.5
a1_loop.1   answers.         ink         1   dur=0.5
a1_loop.1   reward           chime      -2
a1_loop.3   policy.-0.1      boom       -1
a1_games.1  Backgammon,+0.15 paper       1
a1_games.2  Atari,+0.13      paper       1
a1_games.3  Go,              paper       1
a1_games.3  Go,+0.05         hit        -6
a1_move37.0 move+0.1         stone       3
a1_move37.0 move+0.12        boom       -3
a1_move37.0 move+0.2         ripple      0
a1_move37.1 one              tick       -2

# --- act 2
a2_swap.0   for-0.1          typing     -4   dur=0.9
a2_swap.2   next?            hit        -4
a2_odds.0   every-0.05       pencil     -2   dur=0.9
a2_odds.1   dice.+0.25       dice        2
a2_odds.1   dice.+0.3        pop         0
a2_odds.2   policy.          hit         0
a2_odds.3   state.           pencil     -3   dur=0.35
a2_odds.3   action.          pencil     -2   dur=0.35
a2_softmax.1 raw-0.1         stone      -7
a2_softmax.2 Raise+0.3       whoosh    -12   dur=1.0
a2_softmax.3 Divide+0.1      glide       2
a2_softmax.3 one.            right      -5
a2_softmax.3 softmax.        hit        -4
a2_softmax.4 Low,            stone      -5
a2_softmax.4 High,           dice       -4   dur=0.8
a2_tree.0   word             pencil     -2   dur=1.6
a2_tree.1   is+0.05          pulse      -8   dur=0.9
a2_tree.2   home.            chime      -1
a2_chain.1  Multiply         pencil     -3   dur=0.5
a2_chain.1  given-0.3        ink         0   dur=0.9
a2_chain.2  Four+0.25        pop         2   note=78
a2_chain.2  Four+0.67        pop         2   note=74
a2_chain.2  Four+1.10        pop         2   note=71
a2_chain.2  Four+1.52        pop         2   note=64
a2_chain.3  small            wrong      -5
a2_chain.4  logarithm,+0.2   glide       2
a2_chain.4  sum.             chime      -4   note=74
a2_copy.1   learns           paper      -5
a2_copy.2   goal.            wrong      -7
a2_copy.3   Ask-0.5          paper      -5
a2_copy.3   Ask              typing     -4   dur=2.6
a2_copy.4   Copying-0.45     paper      -5
a2_copy.5   reward.+0.05     hit         0
a2_copy.5   reward.+0.05     chime      -1

# --- act 3
a3_dials.0  billions-0.2     typing     -9   dur=1.6 rate=20
a3_dials.1  theta.           hit        -2
a3_dials.2  shift            ripple     -1
a3_hill.4   way              boom        0
a3_goal.1   answer           stone      -8
a3_goal.2   score            pop         2
a3_goal.3   Add              ink         0   dur=0.7
a3_goal.3   expected         hit        -6
a3_goal.5   climbs.-0.5      chime      -4
a3_goal.6   Make+0.05        whoosh    -12   dur=0.7
a3_goal.6   J                hit        -2
a3_problem.0 problem.        wrong      -2
a3_problem.1 dice.           dice        1
a3_problem.2 slope-0.25      strike      0
a3_problem.4 jumps.          wrong      -1
a3_trick.0  Williams+0.25    paper      -3
a3_trick.1  reward+0.14      strike      0
a3_trick.2  odds             hit        -3
a3_trick.3  Take             ink         2   dur=1.6
a3_trick.4  score.+0.05      chime      -1
a3_trick.5  over             ink         2   dur=0.8
a3_trick.6  is-0.08          boom        0
a3_sum.0    prove            pencil     -1   dur=0.7
a3_sum.1    Start            ink        -1   dur=0.9
a3_sum.3    passes-0.15      glide       2
a3_sum.4    stuck.-0.05      wrong       1
a3_sum.4    sum              pencil      0   dur=0.7
a3_sum.5    ten              typing     -6   dur=2.6 rate=9
a3_sum.5    forty-seven      hit        -2
a3_sum.6    sample.          dice       -3   dur=0.8
a3_proof.1  multiply-0.1     glide       2
a3_proof.1  Nothing          right      -5
a3_proof.2  piece.-0.25      pencil      0   dur=0.7
a3_proof.3  slope-0.1        ink        -1   dur=0.8
a3_proof.4  Swap-0.05        glide       2
a3_proof.5  average.-0.7     glide       2
a3_proof.6  proof.-0.3       pencil      0   dur=0.8
a3_proof.6  proof.           bell       -4   dur=4
a3_logwhy.1 nine+0.1         typing     -5   dur=1.5 rate=6.2
a3_logwhy.1 other,+0.2       stone      -6
a3_logwhy.2 wins             wrong      -6
a3_logwhy.3 divide           whoosh    -11   dur=1.2
a3_logwhy.4 strong.          hit        -4
a3_logwhy.4 fair.            right      -2
a3_logwhy.5 all              ink         0   dur=1.3
a3_walk.1   Score+0.17       wrong      -6
a3_walk.1   each-0.05        right      -4
a3_walk.2   every            pulse       0   dur=1.3
a3_walk.3   less.            wrong      -3
a3_walk.4   Then+0.1         pulse      -5   dur=0.6
a3_walk.4   again,+0.17      pulse      -6   dur=0.45
a3_walk.4   million          pulse      -8   dur=0.35
a3_walk.5   box,             clunk      -4
a3_walk.5   calculus.        hit        -2
a3_slope.1  log              ink        -1   dur=0.7
a3_slope.1  splits           tick       -2
a3_slope.2  Nudge            pencil     -3   dur=0.6
a3_slope.3  one,             stone      -5
a3_slope.3  Otherwise,       pop         0   note=62
a3_slope.4  word's+0.15      glide       1
a3_slope.5  minus            pencil      0   dur=0.7
a3_slope.5  odds.            hit        -4
a3_softmax.1 one             pencil     -1   dur=0.6
a3_softmax.2 dice            dice        0   dur=0.7
a3_softmax.2 right.          right       0
a3_softmax.3 Up              chime      -1
a3_softmax.4 pushed+0.1      wrong      -4
a3_softmax.5 bigger          hit        -1
a3_copy.1   Ordinary         paper      -4
a3_copy.1   pushes           chime      -7   note=74
a3_copy.2   Reinforcement    paper      -4
a3_copy.2   pushes           chime      -5
a3_copy.3   same             hit        -3
a3_copy.3   one.             chime      -3   note=74
a3_noise.1  word             pencil      0   dur=0.7
a3_noise.2  comma.           tick        2
a3_noise.3  shakes.          pencil      2   dur=0.9
a3_baseline.0 what           pencil     -1   dur=0.9
a3_baseline.1 up.            chime      -4
a3_baseline.1 down.          wrong      -5
a3_baseline.2 advantage.     hit         0
a3_baseline.4 lot            right      -1
a3_zero.1   Look             ink         0   dur=0.9
a3_zero.2   backwards,-0.3   glide       2
a3_zero.2   cancel.-0.48     strike     -1
a3_zero.2   cancel.-0.28     strike     -3
a3_zero.3   Pull+0.05        glide       2
a3_zero.4   one.             right      -5
a3_zero.5   nothing          chime       1   note=74
a3_zero.6   peek             wrong      -7
a3_simplex.1 certain.-0.1    stone      -7
a3_simplex.2 arrows          whoosh    -12   dur=1.4
a3_simplex.3 dice.           dice        0
a3_simplex.4 Without         scribble   -3   dur=2.4
a3_simplex.4 wrong.          wrong      -1
a3_simplex.5 average         scribble   -5   dur=2.0
a3_simplex.5 home.           chime       0
a3_value.1  second           pencil     -1   dur=0.9
a3_value.1  guess            pop         1
a3_value.2  critic.          hit        -3
a3_value.3  climbs.          chime      -6   note=78
a3_value.3  drops.           wrong      -3
a3_value.4  jump+0.25        pop         2   note=71
a3_value.4  jump+0.50        pop         2   note=74
a3_value.4  jump+0.75        pop         2   note=78
a3_value.4  TD               hit        -5
a3_value.5  brilliant        chime      -3
a3_value.5  comma            tick        0
a3_gae.1    Count            ink         0   dur=0.6
a3_gae.2    all-0.2          glide       1
a3_gae.2    cancel.-0.4      strike     -1
a3_gae.2    cancel.-0.15     strike     -3
a3_gae.3    real-0.5         glide       2
a3_gae.4    blend            glide       1
a3_gae.5    Zero             clunk      -8
a3_gae.5    One              dice       -5   dur=0.8
a3_gae.6    GAE.             hit        -2

# --- act 4
a4_poem.0   wins.-0.05       stone      -2
a4_poem.1   what's           typing     -4   dur=1.7
a4_poem.2   Or               typing     -5   dur=1.2
a4_poem.3   down.-0.08       strike      0
a4_poem.4   see+0.1          chime      -4
a4_backflip.0 2017,          highlighter -1  dur=0.8
a4_backflip.0 researchers    paper      -3
a4_backflip.1 backflip?      right      -4
a4_backflip.2 After          typing    -10   dur=1.7 rate=16
a4_backflip.2 can            whoosh     -9   dur=0.7
a4_backflip.2 one.+0.19      wrong      -5
a4_backflip.2 one.+0.22      chime      -4
a4_rm.1     higher.-0.07     chime      -3
a4_rm.2     reward           hit         0
a4_rm.3     Human            ink         1   dur=1.0
a4_rmmath.1 swap             paper      -4
a4_rmmath.1 single+0.1       pop         2
a4_rmmath.2 subtract-0.2     glide       1
a4_rmmath.3 S-curve,-0.3     ink         0   dur=1.2
a4_rmmath.4 73               right      -5
a4_rmmath.5 loss             glide       2
a4_rmmath.6 right,           pop         1   note=62
a4_rmmath.6 wrong,           wrong      -1
a4_rmmath.7 chess            stone      -5
a4_instruct.0 OpenAI         highlighter -1  dur=1.0
a4_instruct.1 People-0.19    paper      -4
a4_instruct.2 People-0.29    paper      -4
a4_instruct.3 Then-0.28      paper      -4
a4_instruct.3 score.         chime      -6
a4_instruct.4 to-0.05        hit        -3
a4_instruct.5 sibling        typing     -6   dur=1.0
a4_instruct.6 ChatGPT.       boom       -1
a4_ppo.0    gentle.          pop         0
a4_ppo.1    fall             whoosh     -8   dur=1.1
a4_ppo.1    cliff.+0.1       wrong       1
a4_ppo.2    compares         ink         1   dur=1.0
a4_ppo.3    fifth,+0.05      clunk      -4
a4_ratio.0  slow             typing     -6   dur=1.6 rate=5
a4_ratio.2  step,            whoosh    -12   dur=0.9
a4_ratio.3  reweigh          glide       1
a4_ratio.3  counts           chime      -5   note=74
a4_ratio.4  importance       hit        -4
a4_ratio.5  giant            riser      -7   dur=1.6
a4_ratio.5  giant            boom       -3
a4_clip.1   ratio,           ink        -1   dur=0.4
a4_clip.1   advantage.       ink        -1   dur=0.4
a4_clip.2   Beside+0.5       clunk      -3
a4_clip.3   smaller.         hit        -5
a4_clip.4   good             pencil     -2   dur=1.0
a4_clip.4   flat.            clunk      -5
a4_clip.5   bad              pencil     -2   dur=1.0
a4_clip.5   pushed           whoosh    -11   dur=1.0
a4_clip.7   Add              glide       1
a4_clip.7   PPO.             hit        -2
a4_leash.0  leash            pencil     -1   dur=0.6
a4_leash.1  strays           pencil     -3   dur=1.2
a4_leash.1  pays.            wrong      -3
a4_kl.1     divide-0.1       ink         0   dur=0.9
a4_kl.1     log.-0.4         typing     -7   dur=0.5 rate=6
a4_kl.2     average-0.15     glide       1
a4_kl.3     divergence.      hit        -4
a4_kl.4     goal+0.1         glide       1
a4_kl.5     bigger           pencil     -4   dur=0.7
a4_kl.5     shorter          clunk      -7
a4_tilt.1   Take             whoosh    -12   dur=0.9
a4_tilt.2   e,+1.0           riser      -8   dur=1.3
a4_tilt.3   shrink           glide       1
a4_tilt.3   one              right      -5
a4_tilt.4   Boltzmann's      hit        -2
a4_tilt.5   small            stone      -4
a4_tilt.5   large            whoosh    -11   dur=1.1
a4_tilt.6   total            ink         0   dur=0.9
a4_tilt.7   back.            chime      -7   note=69
a4_boat.2   three            pop         1   note=71
a4_boat.2   three+0.18       pop         1   note=74
a4_boat.2   three+0.36       pop         1   note=78
a4_boat.3   round+0.12       chime      -8   note=76
a4_boat.3   round,+0.26      chime      -8   note=76
a4_boat.3   on               chime      -8   note=76
a4_boat.4   higher+0.14      chime      -6   note=76
a4_boat.5   Not              boom       -3
a4_sign.0   bug              highlighter -1  dur=0.8
a4_sign.0   the#1            strike      2
a4_sign.1   are-0.17         highlighter -3  dur=0.7
a4_sign.2   fluent,-0.04     typing     -4   dur=1.3
a4_sign.2   filthy           wrong       0
a4_sign.3   perfectly.       right      -4
a4_sign.3   down.-0.2        boom       -2
a4_goodhart.0 it             highlighter -2  dur=0.8
a4_goodhart.1 score          ink         1   dur=1.6
a4_goodhart.2 falls.         wrong      -1
a4_goodhart.3 Longer.        typing     -5   dur=2.9
a4_goodhart.3 more+0.1       strike      0
a4_dpo.0    2023+0.27        highlighter -1  dur=0.8
a4_dpo.1    No-0.8           paper      -4
a4_dpo.1    from             pulse      -7   dur=0.6
a4_dpo.2    the#1            hit        -4
a4_dpomath.1 turn            glide       2
a4_dpomath.2 secretly        hit        -5
a4_dpomath.3 impossible      pencil      0   dur=0.7
a4_dpomath.3 two-0.4         glide       1
a4_dpomath.4 Subtract        tick        0
a4_dpomath.4 cancels.-0.3    strike      0
a4_dpomath.4 cancels.        chime       1   note=74
a4_dpomath.5 Put+0.1         glide       1
a4_dpomath.6 No              pencil      0   dur=0.9
a4_dpomath.6 line,           hit        -2

# --- act 5
a5_cot.1    thinking?+0.47   wrong      -3
a5_cot.2    a-0.49           highlighter -1  dur=0.9
a5_cot.4    57.              right       0
a5_why.0    help?+0.32       pop         0
a5_why.1    Each             pop         1   note=69
a5_why.1    word             pop         1   note=71
a5_why.1    one              pop         1   note=74
a5_why.4    memory.          hit        -2
a5_why.5    ones.+0.53       right      -3
a5_check.1  don't.+0.06      strike      1
a5_check.2  you-0.19         typing     -6   dur=0.8
a5_check.2  Maths.+0.17      right      -4
a5_check.2  Code.+0.15       right      -4
a5_check.3  Let              scribble    2   dur=2.4
a5_check.4  end.+0.2         hit        -3
a5_check.5  one.             right       1
a5_check.5  zero.            wrong       0
a5_check.6  flatter.+0.06    strike      0
a5_verifier.0 verifier.      hit        -4
a5_verifier.1 half,-0.1      pencil     -2   dur=0.5
a5_verifier.1 five.          right      -2
a5_verifier.2 code,          typing     -5   dur=0.9
a5_verifier.2 tests.         right      -4
a5_verifier.3 every          pencil     -3   dur=1.0
a5_verifier.3 line.          right      -4
a5_verifier.4 verifiable     ink        -1   dur=0.9
a5_verifier.5 tricked.-0.1   strike      0
a5_verifier.5 tricked.+0.35  typing     -4   dur=0.6
a5_verifier.5 still          wrong       0
a5_hidden.1 c,               pencil     -1   dur=0.6
a5_hidden.1 a.               pop         2
a5_hidden.3 log,             glide       2
a5_hidden.4 one+0.1          pulse      -4   dur=1.0
a5_hidden.5 Nobody+0.95      pulse      -9   dur=0.9
a5_hidden.5 Nobody+2.10      pulse      -7   dur=0.9
a5_hidden.5 Nobody+3.25      pulse      -5   dur=0.9
a5_hidden.6 it.              chime       0   note=74
a5_prm.0    right            right      -6
a5_prm.0    wrong            pencil      0   dur=0.6
a5_prm.1    every            wrong      -5
a5_prm.1    process          hit        -6
a5_prm.2    2023,            paper      -2
a5_prm.2    eight            highlighter 0   dur=0.9
a5_prm.3    78               chime      -3
a5_prm.3    72.              stone      -7
a5_rollout.1 eight-0.5       scribble   -2   dur=1.6
a5_rollout.2 Six             right      -4
a5_rollout.2 Six+0.3         wrong      -8
a5_rollout.2 zero            ink         0   dur=0.7
a5_rollout.3 trying.         dice       -4   dur=0.8
a5_rollout.4 But-0.15        paper      -2
a5_rollout.4 fool.-0.4       highlighter 0   dur=1.0
a5_o1.0     2024,+0.48       highlighter -1  dur=0.8
a5_o1.0     o1.              hit        -3
a5_o1.1     longer           ink         1   dur=1.6
a5_o1.2     longer           ink         1   dur=1.6
a5_o1.3     say              highlighter 1   dur=0.5
a5_r1.0     later,           boom       -3
a5_r1.0     later,+0.02      paper       3
a5_r1.0     prints           highlighter 0   dur=1.0
a5_grpo.0   GRPO.-0.2        highlighter 0   dur=0.7
a5_grpo.1   sixteen          pencil      0   dur=1.3
a5_grpo.2   them-0.07        right      -5
a5_grpo.2   all.             wrong      -8
a5_grpo.3   average+0.2      ink         2   dur=0.7
a5_grpo.4   up.              chime      -3
a5_grpo.4   down.            wrong      -4
a5_grpo.5   group            hit         1
a5_byhand.1 Eight-0.45       typing     -7   dur=0.6 rate=13
a5_byhand.1 Three            right      -5
a5_byhand.2 average          pencil      0   dur=0.8
a5_byhand.3 spread           pencil     -2   dur=0.6
a5_byhand.4 plus             chime      -4
a5_byhand.4 minus            wrong      -4
a5_byhand.5 Add              stone      -7
a5_byhand.5 zero.            chime       0   note=74
a5_byhand.6 fences,          clunk      -5
a5_byhand.6 GRPO.            hit        -2
a5_edge.0   watch            pencil     -1   dur=1.1
a5_edge.1   Nothing          clunk      -6
a5_edge.2   nothing.         clunk      -6
a5_edge.3   when-0.16        chime      -1
a5_edge.4   only             hit        -4
a5_zero.1   and              right      -5
a5_zero.1   the              wrong      -7
a5_zero.2   16+0.1           pop         2
a5_zero.2   percent.         ink         1   dur=1.8
a5_zero.3   71.              right       1
a5_zero.4   answers          scribble    2   dur=2.0
a5_zero.6   wait.+0.05       boom       -1
a5_count.0  counted          highlighter 0   dur=0.9
a5_count.1  of-0.1           ink        -1   dur=2.0
a5_count.2  off.+0.4         riser      -4   dur=1.6
a5_count.2  off.+0.42        hit         1
a5_wait.1   wait,            hit        -4
a5_wait.2   right            right      -4
a5_wait.3   every            pulse       0   dur=1.2
a5_wait.4   Thousands+0.09   pulse      -5   dur=0.8
a5_wait.4   later,+0.05      pulse      -4   dur=0.6
a5_wait.5   stamped          riser      -5   dur=1.5
a5_wait.5   stamped          boom        2
a5_wait.5   stamped+0.22     ripple      1

# --- act 6
a6_same.1   nothing.         wrong      -4
a6_same.2   The#1-0.35       paper      -4
a6_same.4   First,           scribble    1   dur=2.2
a6_same.4   answer.          tick        1
a6_attend.0 looks            whoosh    -13   dur=0.7
a6_attend.1 mistakes.        wrong      -2
a6_attend.2 change           strike     -2
a6_attend.2 mind.+0.51       right       0
a6_search.0 engine           strike      0
a6_search.1 DeepSeek-0.3     paper      -4
a6_search.1 tried            highlighter -1  dur=0.9
a6_search.1 dropped          highlighter 0   dur=0.7
a6_search.2 writing.+0.41    hit        -2
a6_factory.0 looks           ripple     -3
a6_factory.1 write           typing     -4   dur=0.9
a6_factory.2 marks           right      -3
a6_factory.3 turns           clunk      -8
a6_factory.4 numbers         pulse      -4   dur=0.8
a6_code.0   Here's           typing     -5   dur=1.2 rate=18
a6_code.1   write            scribble   -4   dur=1.2
a6_code.2   Mark             right      -5
a6_code.2   Subtract         glide       1
a6_code.3   Read+0.2         glide       1
a6_code.4   fences.          clunk      -5
a6_code.5   flip-0.05        glide       2
a6_code.5   step,            glide       1
a6_code.5   again.           whoosh    -12   dur=0.8
a6_code.6   about+0.1        typing     -7   dur=1.2 rate=11
a6_code.6   every            hit        -5
a6_recipe.1 First,+0.7       paper      -5
a6_recipe.1 worked           paper      -7
a6_recipe.2 Then+0.2         whoosh    -10   dur=0.8
a6_recipe.2 program          right      -6
a6_recipe.3 Then+0.2         whoosh    -10   dur=0.8
a6_recipe.3 kept,            right      -4
a6_recipe.3 raw+0.3          paper      -5
a6_recipe.4 Then+0.2         whoosh    -10   dur=0.8
a6_recipe.4 true,            chime      -7   note=74
a6_recipe.4 helpful.         chime      -5   note=78
a6_cracks.0 cracks           wrong      -4
a6_cracks.1 length.          pencil     -1   dur=0.5
a6_cracks.2 lost,            scribble    0   dur=2.0
a6_cracks.3 spread           pencil      0   dur=1.1
a6_cracks.3 loudest.         wrong      -3
a6_cracks.4 One              paper      -2
a6_cracks.4 takes+0.05       strike      0
a6_cracks.4 takes+0.40       strike     -2
a6_cracks.5 raises           clunk      -4
a6_cracks.5 grow.-0.1        chime      -3   note=78
a6_cracks.6 skips+0.25       strike     -2
a6_gspo.1   strange-0.1      whoosh    -10   dur=0.6
a6_gspo.1   strange          hit         0
a6_gspo.2   one-0.3          glide       2
a6_gspo.2   averaged         whoosh    -12   dur=1.2
a6_gspo.2   length.          right      -5
a6_gspo.3   The-0.2          paper      -2
a6_gspo.3   Qwen3-0.2        highlighter 0   dur=0.9
a6_tools.0  act.             stone      -3
a6_tools.1  web,             whoosh     -7   dur=0.7
a6_tools.1  read-0.2         whoosh    -10   dur=0.6
a6_tools.3  Zero-0.1         typing     -4   dur=0.4 rate=9
a6_tools.3  one-0.1          typing     -4   dur=0.6 rate=9
a6_tools.4  Act.             ink         0   dur=0.4
a6_tools.4  Look.            ink         0   dur=0.4
a6_tools.4  Score.           chime      -3
a6_tools.4  word.            hit        -4
a6_genver.0 No               wrong      -3
a6_genver.2 writes           scribble    0   dur=1.9
a6_genver.2 reasoning+0.15   strike     -1
a6_genver.2 verdict.         wrong      -2
a6_genver.3 Each+0.15        right      -6
a6_genver.3 Each+0.90        wrong      -8
a6_genver.4 checker?         hit        -2
a6_genver.5 One              stone      -7
a6_genver.5 one#2            stone      -6
a6_genver.5 one#3            stone      -5
a6_genver.6 own              strike      0
a6_genver.6 first.           right      -3
a6_dial.0   dial             pencil      1   dur=0.7
a6_dial.1   times,           dice       -5   dur=0.7
a6_dial.1   vote.+0.4        right      -2
a6_dial.2   Better           hit        -5
a6_distill.1 small           pop         1
a6_distill.1 learns          chime      -3
a6_opd.1    The-0.3          ink         0   dur=1.3
a6_opd.1    big              pencil     -1   dur=1.0
a6_opd.2    minus            pulse      -5   dur=0.8 steps=5
a6_opd.3    lesson           chime      -4   note=74
a6_opd.4    called           paper      -2
a6_opd.4    distillation.-0.4 highlighter 0  dur=1.0

# --- act 7
a7_models.0 Look             pencil     -2   dur=1.6
a7_models.1 o1,+0.1          whoosh     -8   dur=0.8
a7_models.1 o1,+0.15         hit        -4
a7_models.1 R1,              hit        -3
a7_models.2 almost-0.45      pop         2   note=69
a7_models.2 almost-0.15      pop         2   note=71
a7_models.2 almost+0.15      pop         2   note=74
a7_models.2 almost+0.45      pop         2   note=76
a7_models.3 gold             chime       0
a7_models.4 calling          typing     -6   dur=2.6 rate=20
a7_models.5 own              pencil     -1   dur=0.7
a7_models.5 judge.+0.2       right      -1
a7_now.0    1946.-0.6        pencil     -2   dur=1.1
a7_now.1    Its-0.33         paper      -3
a7_now.1    is               highlighter -1  dur=0.8
a7_now.2    enormous         highlighter 0   dur=2.2
a7_now.4    right.           boom       -2
a7_now.4    right.           right      -1
a7_limits.1 What-0.3         paper      -4
a7_limits.1 isn't-0.25       highlighter -1  dur=1.0
a7_limits.2 and              highlighter -2  dur=0.9
a7_limits.3 Ask-0.3          paper      -4
a7_limits.3 a                highlighter -1  dur=1.0
a7_limits.4 key.             wrong      -6
a7_hide.0   punish-0.1       strike      0
a7_hide.0   punish+0.15      wrong      -2
a7_hide.1   OpenAI-0.2       paper      -2
a7_hide.1   didn't-0.2       highlighter 0   dur=0.8
a7_hide.2   stopped          whoosh    -11   dur=1.0
a7_hide.2   down.            wrong      -3
a7_hide.3   end,             right      -2
a7_hide.3   alone.           hit        -4
a7_map.1    push.            ink         0   dur=1.4
a7_map.1    direction        pencil     -1   dur=0.7
a7_map.1    something.       pencil      0   dur=0.7
a7_map.2    something        hit        -4
a7_map.3    REINFORCE.       chime      -4   note=69
a7_map.4    advantage.       chime      -4   note=74
a7_map.5    GAE.             chime      -3   note=76
a7_map.5    PPO.             chime      -3   note=78
a7_map.6    GRPO.            chime      -2   note=81
a7_map.7    DPO.             chime      -2   note=83
a7_map.8    copying.         chime      -1   note=86
a7_map.8    copying.         hit        -1
a7_line.1   cat.             clunk      -5
a7_line.1   player.          stone      -4
a7_line.1   chatbot.         typing     -5   dur=0.5
a7_line.1   wait.            pop         1
a7_line.2   something.       tick        0
a7_line.2   Score            chime      -2
a7_line.2   Push.            pulse      -1   dur=0.9
a7_line.3   fish.+0.15       chime      -1   note=76
a7_home.0   loop             pencil     -3   dur=0.4
a7_home.0   opened.          clunk       1
a7_home.1   word             tick        1
a7_home.1   score            chime       0
a7_home.3   stamped          boom        2
a7_home.3   stamped+0.1      ripple      1
a7_home.3   in.+0.6          bell        3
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
        if i:
            for name, gain in CUT_OVERRIDE.get(t.shot.id, CUTS.get(t.shot.cut.value, ())):
                out.append({"t": t.start, "sfx": name, "gain": gain, "why": f"cut to {t.shot.id}"})
    for line in SHEET.strip().splitlines():
        if not line.strip() or line.startswith("#"):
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


def sections(timeline, problems=None) -> list[tuple[float, float, str]]:
    out, problems = [], [] if problems is None else problems

    def play(a, z, mood):
        if out and out[-1][2] == mood and abs(out[-1][1] - a) < 1e-3:
            out[-1] = (out[-1][0], z, mood)
        elif z - a > 1e-3:
            out.append((a, z, mood))
    for i, t in enumerate(timeline.shots):
        mood = MOODS.get(t.shot.id) or BY_WORLD.get(t.shot.world.value, "wonder")
        nxt = timeline.shots[i + 1] if i + 1 < len(timeline.shots) else None
        end = t.end - (HOLD_BREATH if nxt and nxt.shot.cut.value == "ripple" else 0)
        if t.shot.id in SPANS:
            *ends, inner = SPANS[t.shot.id]
            try:
                a, z = (_resolve(t, int(b), w) for b, w in (e.split() for e in ends))
                play(t.start, a, mood), play(a, min(z, end), inner), play(min(z, end), end, mood)
                continue
            except (KeyError, IndexError):
                problems.append(f"span lost: {t.shot.id} {SPANS[t.shot.id]}")
        play(t.start, end, mood)
    a, _, mood = out[-1]
    spoken = max(b.end for t in timeline.shots for b in t.beats)
    out[-1] = (a, max(a + 2.0, min(out[-1][1], spoken + 0.6)), mood)         # the last chord is struck with the last word, then rings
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
    for a, z, m in sections(tl, bad):
        print(f"{int(a // 60)}:{a % 60:04.1f} - {int(z // 60)}:{z % 60:04.1f}  {m}")
    print(f"{len(cs)} cues")
    print("\n".join(bad + [f"no mood for {t.shot.id}" for t in tl.shots if t.shot.id not in MOODS]) or "every cue resolves")
