"""
The domain model of the film's mathematics: what is claimed, in which order, and why each step is allowed.

Ubiquitous language
-------------------
Term        One named piece of a formula ("odds", "score"), with its colour and its meaning in plain words.
Formula     TeX whose pieces are tagged with Terms, so the camera and the narrator can point at one of them.
Step        A Formula plus the reason it follows from the one before.
Derivation  An ordered list of Steps. It ends where the claim is proved.
Check       A number or an identity the film puts on screen, recomputed here.

Invariants (python maths.py)
----------------------------
1. Every tagged piece of a Formula is a known Term. No symbol appears that the film cannot name.
2. Consecutive Steps of a Derivation are equal: each has a numeric form, and the values must agree.
3. Every number spoken or printed in a worked example comes out of a Check.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable

import numpy as np

from domain import Ink


@dataclass(frozen=True)
class Term:
    name: str
    means: str
    ink: Ink | None = None


TERMS = {t.name: t for t in (
    Term("pi", "the odds the model gives: its policy", Ink.BLUE),
    Term("g", "the direction that makes this answer more likely", Ink.BLUE),
    Term("R", "the score", Ink.ORANGE),
    Term("A", "the advantage: better or worse than expected", Ink.ORANGE),
    Term("b", "what you expected to get", Ink.BLUE),
    Term("V", "the critic's guess of how it will end", Ink.GREEN),
    Term("d", "one jump in the critic's guess", Ink.ORANGE),
    Term("lam", "how much each later jump still counts", Ink.BLUE),
    Term("E", "the average over many tries"),
    Term("S", "a sum over every possible answer"),
    Term("J", "the goal: the expected reward"),
    Term("z", "a raw score, or logit", Ink.BLUE),
    Term("Z", "the total that makes the odds add up to one", Ink.RED),
    Term("ref", "the model it started from"),
    Term("beta", "how short the leash is", Ink.RED),
    Term("kl", "how far the policy has strayed", Ink.RED),
    Term("r", "new odds over old odds", Ink.BLUE),
    Term("clip", "the ratio, held between two fences", Ink.BLUE),
    Term("min", "whichever is smaller"),
    Term("sig", "the S-curve: a gap in score becomes a chance", Ink.GREEN),
    Term("c", "the thinking", Ink.BLUE),
    Term("a", "the final answer", Ink.GREEN),
    Term("H", "a bonus for staying curious", Ink.BLUE),
    Term("m", "one for the model's own words, zero for the world's", Ink.RED),
    Term("psi", "what the push is multiplied by", Ink.ORANGE),
    Term("mu", "the average of the group", Ink.BLUE),
    Term("sd", "the spread of the group", Ink.BLUE),
    Term("one", "one"), Term("eq", "equals"), Term("x", "the question"),
)}


@dataclass(frozen=True)
class Step:
    tex: str
    why: str = ""
    value: Callable[[], np.ndarray] | None = None      # the same quantity, computed the way this line says


@dataclass(frozen=True)
class Derivation:
    id: str
    claim: str
    steps: tuple[Step, ...]

    def validate(self) -> list[str]:
        out = [f"{self.id}: unknown term {n!r}" for s in self.steps for n in re.findall(r"\\class\{(\w+)\}", s.tex) if n not in TERMS]
        vals = [(i, np.asarray(s.value(), float)) for i, s in enumerate(self.steps) if s.value]
        for (i, a), (j, b) in zip(vals, vals[1:]):
            if not np.allclose(a, b, atol=1e-6): out.append(f"{self.id}: line {j + 1} is not equal to line {i + 1}: {b} against {a}")
        return out


# ---------------------------------------------------------------- the toy policy every proof is checked on
Z0 = np.array([1.0, 0.5, 0.1]); REW = np.array([0.0, 0.0, 1.0]); EPS = 1e-6
softmax = lambda z: np.exp(z - z.max()) / np.exp(z - z.max()).sum()


def slope(fn, z=Z0):
    """Numeric gradient, so no proof is used to check itself."""
    return np.array([(fn(z + EPS * e) - fn(z - EPS * e)) / (2 * EPS) for e in np.eye(len(z))])


P0 = softmax(Z0); dP = slope(softmax).T; dlog = slope(lambda z: np.log(softmax(z))).T      # [answer, parameter]
c = lambda n, s: rf"\class{{{n}}}{{{s}}}"
PI, GPI, GLOG = c("pi", r"\pi_\theta(y)"), r"\nabla_\theta\," + c("pi", r"\pi_\theta(y)"), c("g", r"\nabla_\theta\log\pi_\theta(y)")
SUM, RY, EQ = c("S", r"\sum_y"), c("R", r"R(y)"), c("eq", "=") + r"\;"

POLICY_GRADIENT = Derivation("policy_gradient", "the slope of the average reward is an average you can sample", (
    Step(c("J", r"\nabla_\theta J") + r"\;" + EQ + r"\nabla_\theta" + SUM + r"\," + PI + r"\," + RY, "the slope of the goal", lambda: slope(lambda z: softmax(z) @ REW)),
    Step(EQ + SUM + r"\," + GPI + r"\," + RY, "only the odds depend on theta", lambda: REW @ dP),
    Step(EQ + SUM + r"\," + PI + r"\,\frac{" + GPI + "}{" + PI + r"}\," + RY, "multiply and divide by the odds", lambda: (P0 * REW) @ (dP / P0[:, None])),
    Step(EQ + SUM + r"\," + PI + r"\," + GLOG + r"\," + RY, "a change over the thing itself is the slope of its log", lambda: (P0 * REW) @ dlog),
    Step(EQ + c("E", r"\mathbb{E}\big[") + r"\," + RY + r"\," + GLOG + r"\," + c("E", r"\big]"), "a sum weighted by the odds is an average", lambda: (P0 * REW) @ dlog),
))

GB = 0.7
BASELINE = Derivation("baseline", "subtracting a baseline changes nothing on average", (
    Step(c("E", r"\mathbb{E}\big[") + r"\," + c("b", "b") + r"\," + GLOG + r"\," + c("E", r"\big]"), "what the baseline adds", lambda: GB * P0 @ dlog),
    Step(EQ + c("b", "b") + SUM + r"\," + PI + r"\,\frac{" + GPI + "}{" + PI + "}", "the trick, backwards", lambda: GB * P0 @ (dP / P0[:, None])),
    Step(EQ + c("b", "b") + SUM + r"\," + GPI, "the odds cancel", lambda: GB * dP.sum(0)),
    Step(EQ + c("b", "b") + r"\,\nabla_\theta" + SUM + r"\," + PI, "the slope of a sum", lambda: GB * slope(lambda z: softmax(z).sum())),
    Step(EQ + c("b", "b") + r"\,\nabla_\theta\," + c("one", "1") + r"\;" + EQ + c("one", "0"), "odds always add up to one", lambda: np.zeros(3)),
))

LOG_SOFTMAX = Derivation("log_softmax", "the push on each raw score is one, minus its odds", (
    Step(r"\log\," + c("pi", r"\pi_a") + r"\;" + EQ + c("z", "z_a") + r"\;-\;\log" + c("S", r"\sum_j") + r"e^{\," + c("z", "z_j") + "}", "the log of softmax splits in two", lambda: np.log(P0)[2]),
    Step(r"\log\," + c("pi", r"\pi_a"), "", lambda: Z0[2] - np.log(np.exp(Z0).sum())),
))

BETA, PREF, RW = 0.5, np.array([0.5, 0.3, 0.2]), np.array([0.2, 0.0, 1.0])
TILT = PREF * np.exp(RW / BETA); ZT = TILT.sum(); PSTAR = TILT / ZT
PW, PREFY = c("pi", r"\pi^{*}(y)"), c("ref", r"\pi_{\mathrm{ref}}(y)")
DPO = Derivation("dpo", "a policy is secretly a reward model", (
    Step(c("R", "r(y)") + r"\;" + EQ + c("beta", r"\beta") + r"\log\frac{" + PW + "}{" + PREFY + r"}\;+\;" + c("beta", r"\beta") + r"\log " + c("Z", "Z"), "solve the perfect policy for the reward", lambda: BETA * np.log(PSTAR / PREF) + BETA * np.log(ZT)),
    Step("r(y)", "", lambda: RW),
))
DERIVATIONS = (POLICY_GRADIENT, BASELINE, LOG_SOFTMAX, DPO)


# ---------------------------------------------------------------- numbers that appear in the film
def checks() -> dict[str, tuple[float, float, float]]:
    """name: (printed, computed, tolerance)."""
    sg = lambda v: 1 / (1 + np.exp(-v)); w = np.array([.8, .9, .6, .8]); g8 = np.array([1, 1, 1, 0, 0, 0, 0, 0.]); adv = (g8 - g8.mean()) / g8.std()
    q = np.array([.2, .2, .6]); rt = np.array([1.1, .9, 1.0, 3.2, 1.0]); V = VALUE; d = np.diff(np.r_[V, 1.0])
    return {
        "softmax .50": (.50, P0[0], .005), "softmax .30": (.30, P0[1], .005), "softmax .20": (.20, P0[2], .005), "e^1": (2.72, np.e, .005), "e^.5": (1.65, np.exp(.5), .005), "e^.1": (1.11, np.exp(.1), .006), "total": (5.47, np.exp(Z0).sum(), .005),
        "four words": (.35, w.prod(), .005), "log of four words": (-1.06, np.log(w).sum(), .005), **{f"log {v}": (r, np.log(v), .005) for v, r in zip((.8, .9, .6), (-.22, -.11, -.51))},
        "J": (.2, np.array([.5, .3, .2]) @ REW, 1e-9), "ten words of 50,000: power of ten": (47, 10 * np.log10(50000), .05),
        "push common": (10, 9 / .9, 1e-9), "push rare": (10, 1 / .1, 1e-9), "nine times as strong": (9, (1 / .1) / (1 / .9), 1e-9),
        "slope, chosen": (.8, dlog[2, 2], .005), "slope, others a": (-.5, dlog[2, 0], .005), "slope, others b": (-.3, dlog[2, 1], .005),
        "jumps telescope": (1 - V[0], d.sum(), 1e-9), "gap of one": (.73, sg(1.0), .005), "its loss": (.31, -np.log(sg(1.0)), .005),
        "KL": (.40, (q * np.log(q / PREF)).sum(), .006),
        "GRPO mean": (.375, g8.mean(), 1e-9), "GRPO spread": (.48, g8.std(), .005), "GRPO right": (1.29, adv[0], .005), "GRPO wrong": (-.77, adv[-1], .005), "GRPO total": (0, adv.sum(), 1e-9),
        "signal peaks at half": (.5, np.linspace(0, 1, 101)[np.argmax((lambda p: p * (1 - p))(np.linspace(0, 1, 101)))], 1e-9),
        "seventeen times 24": (408, 20 * 24 - 72, 1e-9), "sequence ratio": (1.26, np.exp(np.log(rt).mean()), .005), "six of eight": (.75, 6 / 8, 1e-9),
        "vote of 15 at 60%": (.79, sum(float(__import__("math").comb(15, k)) * .6 ** k * .4 ** (15 - k) for k in range(8, 16)), .005),
    }


# a critic's guess before the first word and after each word of one answer (an illustration, not a measurement)
ANSWER = ("Twenty", "times", "24", "is", "480.", "Add", "72.", "Wait,", "subtract", "72:", "408.")
VALUE = np.array([.50, .52, .55, .66, .68, .80, .42, .34, .58, .80, .86, .97])


def validate() -> list[str]:
    bad = [p for d in DERIVATIONS for p in d.validate()]
    bad += [f"{k}: the film says {a}, it is {b:.4f}" for k, (a, b, tol) in checks().items() if abs(a - b) > tol]
    a, b = BETA * np.log(PSTAR / PREF), RW                                           # DPO: the total cancels in every difference
    if not np.allclose(np.subtract.outer(a, a), np.subtract.outer(b, b)): bad.append("dpo: the total does not cancel")
    best = max((np.random.default_rng(i).dirichlet(np.ones(3)) for i in range(4000)), key=lambda p: p @ RW - BETA * (p * np.log(p / PREF)).sum())
    if (PSTAR @ RW - BETA * (PSTAR * np.log(PSTAR / PREF)).sum()) < best @ RW - BETA * (best * np.log(best / PREF)).sum(): bad.append("tilt: a random policy beats the perfect one")
    r = np.random.default_rng(0); new, old, A = softmax(Z0 + [.1, -.2, .3]), P0, np.array([.3, -1., 2.])            # importance sampling
    if not np.isclose(new @ A, old @ (new / old * A)): bad.append("importance sampling is not exact")
    return bad


if __name__ == "__main__":
    bad = validate(); print(f"{len(DERIVATIONS)} derivations, {sum(len(d.steps) for d in DERIVATIONS)} steps, {len(checks())} numbers"); print("\n".join(bad) or "all agree")
