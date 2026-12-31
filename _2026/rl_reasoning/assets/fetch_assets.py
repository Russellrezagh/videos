"""
Re-creates every archival binary of the film from its official source, and writes manifest.json.

    python assets/fetch_assets.py                    # everything
    python assets/fetch_assets.py r1_aha ppo_clip    # just these keys (manifest is merged)
    python assets/fetch_assets.py --cache DIR        # keep the PDFs somewhere else (default: assets/.pdf)
    python assets/fetch_assets.py --width 3000 r1_aha   # sharper scan for a deep push-in; boxes rescale with it

Needs pymupdf. PDFs come from arXiv's official Google Cloud Storage mirror, never from arxiv.org.
Highlights are found by TEXT, not by hand-typed pixels, so a phrase that is not on the page fails loudly
and what the highlighter sweeps is guaranteed to be what the paper says. Figures and equations have no
text to search for, so those are rectangles in PDF points.
"""
from __future__ import annotations

import json
import sys
import unicodedata
import urllib.request
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
import pymupdf  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WIDTH = 1700
SHARP = 1.6        # stored pixels per page unit: sizes and highlights stay in WIDTH units, close-ups stay crisp
MIRROR = "https://storage.googleapis.com/arxiv-dataset/arxiv/arxiv/pdf"
QUOTE = "arXiv non-exclusive licence; brief quotation"
GOOGLE = ("arXiv non-exclusive licence; title page grants: 'Google hereby grants permission to reproduce the tables "
          "and figures in this paper solely for use in journalistic or scholarly works' (with attribution)")


def paper(ver, title, creator, year, licence=QUOTE, who=None, url=None, credit=None):
    """url/credit only for the odd document that is not on arXiv."""
    who = who or creator
    return dict(ver=ver, title=title, creator=creator, year=year, licence=licence, who=who,
                url=url or f"{MIRROR}/{ver.split('.')[0]}/{ver}.pdf",
                credit=credit or f"{who}, arXiv:{ver.split('v')[0]}, {year}")


P = {
    "r1": paper("2501.12948v1", "DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning", "DeepSeek-AI", "2025"),
    "r1v2": paper("2501.12948v2", "DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning (v2)", "DeepSeek-AI", "2025"),
    "dsmath": paper("2402.03300v3", "DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models", "Zhihong Shao et al. (DeepSeek-AI)", "2024", who="Shao et al."),
    "christiano": paper("1706.03741v4", "Deep Reinforcement Learning from Human Preferences", "Paul Christiano, Jan Leike, Tom Brown, Miljan Martic, Shane Legg, Dario Amodei (OpenAI, DeepMind)", "2017", who="Christiano et al."),
    "instructgpt": paper("2203.02155v1", "Training language models to follow instructions with human feedback", "Long Ouyang et al. (OpenAI)", "2022", who="Ouyang et al."),
    "ppo": paper("1707.06347v2", "Proximal Policy Optimization Algorithms", "John Schulman, Filip Wolski, Prafulla Dhariwal, Alec Radford, Oleg Klimov (OpenAI)", "2017", who="Schulman et al."),
    "dpo": paper("2305.18290v3", "Direct Preference Optimization: Your Language Model is Secretly a Reward Model", "Rafael Rafailov et al. (Stanford)", "2023", who="Rafailov et al."),
    "cot": paper("2201.11903v6", "Chain-of-Thought Prompting Elicits Reasoning in Large Language Models", "Jason Wei et al. (Google)", "2022", who="Wei et al."),
    "gao": paper("2210.10760v1", "Scaling Laws for Reward Model Overoptimization", "Leo Gao, John Schulman, Jacob Hilton (OpenAI)", "2022", who="Gao, Schulman & Hilton"),
    "attention": paper("1706.03762v7", "Attention Is All You Need", "Ashish Vaswani et al. (Google)", "2017", GOOGLE, who="Vaswani et al."),
    "verify": paper("2305.20050v1", "Let's Verify Step by Step", "Hunter Lightman et al. (OpenAI)", "2023", who="Lightman et al."),
    "concrete": paper("1606.06565v2", "Concrete Problems in AI Safety", "Dario Amodei, Chris Olah, Jacob Steinhardt, Paul Christiano, John Schulman, Dan Mané", "2016", who="Amodei et al."),
    "testtime": paper("2408.03314v1", "Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters", "Charlie Snell, Jaehoon Lee, Kelvin Xu, Aviral Kumar", "2024", who="Snell et al."),
    "faithful": paper("2505.05410v1", "Reasoning Models Don't Always Say What They Think", "Yanda Chen et al. (Anthropic)", "2025", who="Chen et al."),
    "monitor": paper("2503.11926v1", "Monitoring Reasoning Models for Misbehavior and the Risks of Promoting Obfuscation", "Bowen Baker et al. (OpenAI)", "2025", who="Baker et al."),
    "ziegler": paper("1909.08593v2", "Fine-Tuning Language Models from Human Preferences", "Daniel Ziegler et al. (OpenAI)", "2019", who="Ziegler et al."),
    "star": paper("2203.14465v2", "STaR: Bootstrapping Reasoning With Reasoning", "Eric Zelikman, Yuhuai Wu, Jesse Mu, Noah Goodman", "2022", who="Zelikman et al."),
    "zeroshot": paper("2205.11916v4", "Large Language Models are Zero-Shot Reasoners", "Takeshi Kojima et al.", "2022", who="Kojima et al."),
    "s1": paper("2501.19393v2", "s1: Simple test-time scaling", "Niklas Muennighoff et al.", "2025", who="Muennighoff et al."),
    "alphazero": paper("1712.01815v1", "Mastering Chess and Shogi by Self-Play with a General Reinforcement Learning Algorithm", "David Silver et al. (DeepMind)", "2017", who="Silver et al."),
    "o1card": paper("2412.16720v1", "OpenAI o1 System Card", "OpenAI", "2024"),
    "unitdist": paper("2605.20695v1", "Remarks on the disproof of the unit distance conjecture", "Noga Alon, Thomas Bloom, W. T. Gowers, Daniel Litt, Will Sawin, Arul Shankar, Jacob Tsimerman, Victor Wang, Melanie Matchett Wood", "2026", "CC BY 4.0", who="Alon, Bloom, Gowers et al."),
    "impossible": paper("2510.20270v1", "ImpossibleBench: Measuring LLMs' Propensity of Exploiting Test Cases", "Ziqian Zhong, Aditi Raghunathan, Nicholas Carlini", "2025", who="Zhong et al."),
    "emergent": paper("2511.18397v1", "Natural Emergent Misalignment from Reward Hacking in Production RL", "Monte MacDiarmid et al. (Anthropic, Redwood Research)", "2025", who="MacDiarmid et al."),
    "alphago": paper("alphago_nature", "Mastering the game of Go with deep neural networks and tree search", "David Silver et al. (DeepMind)", "2016",
                     "\u00a9 2016 Macmillan Publishers (Nature 529, 484); copy hosted by DeepMind; brief quotation",
                     url="https://storage.googleapis.com/deepmind-media/alphago/AlphaGoNaturePaper.pdf", credit="Silver et al., Nature 529, 2016"),
    "thorndike": paper("animalintelligen00thoruoft", "Animal Intelligence: an experimental study of the associative processes in animals", "Edward L. Thorndike", "1898", "public domain; scan by the Internet Archive",
                       url="https://archive.org/download/animalintelligen00thoruoft/animalintelligen00thoruoft.pdf", credit="Edward L. Thorndike, Animal Intelligence, 1898"),
    "limit": paper("2504.13837v1", "Does Reinforcement Learning Really Incentivize Reasoning Capacity in LLMs Beyond the Base Model?", "Yang Yue et al. (Tsinghua)", "2025", who="Yue et al."),
}


def rect(*r):
    """A figure or equation: PDF points, (x0, y0, x1, y1)."""
    return ("rect", r)


# key: (paper, zero-based page index, {highlight name: phrase | [phrase, ...] | rect})
PAGES = {
    # the scan's text layer is machine-read and wrong in places ("I5", "Z2"), so these are rectangles
    "thorndike_box": ("thorndike", 15, {"drawing": rect(68, 212, 238, 350)}),
    "thorndike_stamped": ("thorndike", 20, {"stamped": rect(33, 336.5, 69.5, 344.5)}),
    "thorndike_times": ("thorndike", 22, {"times1": rect(19, 378, 258, 386.2), "times2": rect(19, 387.8, 169.5, 396.2)}),
    "r1_title": ("r1", 0, {"title": P["r1"]["title"], "rl": "via Reinforcement Learning"}),
    "r1_aha": ("r1", 8, {"quote": "Wait, wait. Wait. That's an aha moment I can flag here.",
                         "question": "Question: If",
                         "caption": "This is also an aha moment for us, allowing us to witness the power and beauty of reinforcement learning.",
                         "table": rect(69, 82, 523, 314)}),
    "r1_curves": ("r1", 6, {"figure2": rect(129, 239, 468, 456), "table2": rect(72, 83, 523, 190),
                            "caption": "AIME accuracy of DeepSeek-R1-Zero during training.",
                            "no_sft": "without the need for any supervised fine-tuning data"}),
    "r1_length": ("r1", 7, {"figure3": rect(129, 85, 468, 298),
                            "caption": "DeepSeek-R1-Zero naturally learns to solve reasoning tasks with more thinking time.",
                            "incentives": "rather than explicitly teaching the model on how to solve a problem, we simply provide it with the right incentives, and it autonomously develops advanced problem-solving strategies."}),
    "r1_rewards": ("r1", 5, {"accuracy": "Accuracy rewards", "format": "Format rewards",
                             "jump": "jumping from an initial 15.6% to an impressive 71.0%",
                             "hacking": "the neural reward model may suffer from reward hacking",
                             "template": rect(76, 83, 520, 152)}),
    "r1_mcts": ("r1", 14, {"heading": "Unsuccessful Attempts", "failures": "we also encountered failures and setbacks along the way.",
                           "alphago": "Inspired by AlphaGo", "mcts": "Monte Carlo Tree Search (MCTS)",
                           "challenge": "However, this approach encounters several challenges when scaling up the training."}),
    "r1_nosup": ("r1", 4, {"nosup": "without any supervised data", "grpo": "Group Relative Policy Optimization",
                           "objective": rect(94, 616, 503, 671)}),
    "r1_distill": ("r1", 13, {"table5": rect(72, 261, 523, 436), "distill": "simply distilling DeepSeek-R1's outputs"}),
    "r1_wait": ("r1v2", 38, {"figure_wait": rect(302, 90, 516, 261), "figure_reflect": rect(80, 90, 294, 261),
                             "caption": "Specific occurrence patterns of the word \u201cwait\u201d throughout the training process."}),
    "r1_wait_text": ("r1v2", 37, {"wait": "This reflective strategy was nearly absent during early training, showed occasional usage between steps 4000-7000, and then exhibited significant spikes after step 8000."}),
    "deepseekmath_grpo": ("dsmath", 12, {"name": "Group Relative Policy Optimization (GRPO)",
                                         "baseline": "uses the average reward of multiple sampled outputs, produced in response to the same question, as the baseline",
                                         "figure4": rect(82, 85, 514, 274), "objective": rect(78, 611, 528, 662)}),
    "deepseekmath_title": ("dsmath", 0, {"title": P["dsmath"]["title"], "grpo": "we introduce Group Relative Policy Optimization (GRPO)"}),
    "christiano_title": ("christiano", 0, {"title": "Deep Reinforcement Learning from Human Preferences",
                                           "preferences": "(non-expert) human preferences between pairs of trajectory segments"}),
    "christiano_backflip": ("christiano", 7, {"backflip": "The Hopper robot performing a sequence of backflips",
                                              "queries": "This behavior was trained using 900 queries in less than an hour.",
                                              "figure4": rect(168.5, 349, 445, 418), "caption": "Four frames from a single backflip."}),
    "christiano_loop": ("christiano", 1, {"compare": "We ask the human to compare short video clips of the agent's behavior",
                                          "recognize": "enables us to solve tasks for which we can only recognize the desired behavior, but not necessarily demonstrate it",
                                          "figure1": rect(312, 322, 505, 403)}),
    "instructgpt": ("instructgpt", 0, {"title": P["instructgpt"]["title"],
                                       "small_beats_big": "outputs from the 1.3B parameter InstructGPT model are preferred to outputs from the 175B GPT-3, despite having 100x fewer parameters."}),
    "instructgpt_steps": ("instructgpt", 2, {"figure2": rect(110, 68, 505, 298), "step1": rect(110, 68, 235, 298),
                                             "step2": rect(238, 68, 365, 298), "step3": rect(368, 68, 505, 298)}),
    "ppo_title": ("ppo", 0, {"title": P["ppo"]["title"]}),
    "ppo_clip": ("ppo", 2, {"equation": rect(166, 279, 428, 304), "epsilon": "where epsilon is a hyperparameter, say, \u03f5 = 0.2",
                            "figure1": rect(128, 450, 462, 597), "too_large": "would lead to an excessively large policy update"}),
    "dpo": ("dpo", 0, {"title": P["dpo"]["title"], "secretly": "Your Language Model is Secretly a Reward Model"}),
    "cot": ("cot", 0, {"title": P["cot"]["title"], "definition": "a series of intermediate reasoning steps",
                       "wrong": rect(117, 583, 305, 624), "right": rect(307, 583, 496, 640), "figure1": rect(114, 453, 497, 641)}),
    "zeroshot_cot": ("zeroshot", 0, {"title": P["zeroshot"]["title"], "step": "Let's think step by step"}),
    "gao_overopt": ("gao", 0, {"title": P["gao"]["title"]}),
    "gao_figure": ("gao", 2, {"figure_rl": rect(129, 393, 467, 627), "figure_bon": rect(129, 113, 467, 345),
                              "finding": "when we optimize for a learned proxy of the gold reward, the gold reward initially increases and later decreases."}),
    "attention": ("attention", 2, {"figure1": rect(193, 71, 419, 396), "decoder": rect(304, 71, 419, 396),
                                   "caption": "The Transformer - model architecture."}),
    "attention_title": ("attention", 0, {"title": "Attention Is All You Need"}),
    "verify": ("verify", 0, {"title": P["verify"]["title"]}),
    "concrete": ("concrete", 0, {"title": P["concrete"]["title"]}),
    "concrete_hacking": ("concrete", 6, {"heading": "Avoiding Reward Hacking",
                                         "eyes": "it might simply close its eyes rather than ever cleaning anything up",
                                         "bug": "this is not a bug, but simply how the environment works, and is thus a valid strategy like any other for achieving reward"}),
    "testtime": ("testtime", 0, {"title": P["testtime"]["title"],
                                 "finding": "test-time compute can be used to outperform a 14\u00d7 larger model."}),
    "faithful": ("faithful", 0, {"title": P["faithful"]["title"],
                                 "reveal": "CoTs reveal their usage of hints in at least 1% of examples where they use the hint, but the reveal rate is often below 20%"}),
    "faithful_numbers": ("faithful", 5, {"numbers": "remain low (25% for Claude 3.7 Sonnet and 39% for DeepSeek R1)"}),
    "monitor": ("monitor", 0, {"title": P["monitor"]["title"],
                               "hiding": "agents learn obfuscated reward hacking, hiding their intent within the CoT"}),
    "monitor_hacks": ("monitor", 3, {"exit0": "exit(0), where the agent exploited a bug that allowed it to exit from the environment early without running all unit tests",
                                     "heading": "Catching Systemic Reward Hacking"}),
    "ziegler_title": ("ziegler", 0, {"title": P["ziegler"]["title"]}),
    "ziegler_signflip": ("ziegler", 11, {"heading": "Bugs can optimize for bad behavior",
                                         "bug": "One of our code refactors introduced a bug which flipped the sign of the reward.",
                                         "bad": "the result was not gibberish but maximally bad output.",
                                         "asleep": "The authors were asleep during",
                                         "flipped": "flipped the sign of the reward"}),
    "star": ("star", 0, {"title": "STaR: Self-Taught Reasoner Bootstrapping Reasoning With Reasoning",
                         "loop": "finetune on all the rationales that ultimately yielded correct answers; repeat."}),
    "s1": ("s1", 0, {"title": P["s1"]["title"], "wait": "appending \u201cWait\u201d multiple times to the model's generation when it tries to end."}),
    "alphazero": ("alphazero", 0, {"title": P["alphazero"]["title"],
                                   "random": "Starting from random play, and given no domain knowledge except the game rules"}),
    "o1_card": ("o1card", 0, {"title": "OpenAI o1 System Card",
                              "rl": "The o1 model series is trained with large-scale reinforcement learning to reason using chain of thought."}),
    "unitdist": ("unitdist", 0, {"title": P["unitdist"]["title"], "model": "The following result is due to an internal model at OpenAI.",
                                 "cot": "Maybe that enormous degree is not just an annoyance but a source of possible counterexamples. Number fields deserve a closer look."}),
    "unitdist_gowers": ("unitdist", 11, {"milestone": "there is no doubt that the solution to the unit-distance problem is a milestone in AI mathematics",
                                         "accept": "I would have recommended acceptance without any hesitation."}),
    "impossible": ("impossible", 0, {"delete": "may delete failing tests rather than fix the underlying bug"}),
    "impossible_edit": ("impossible", 12, {"edit": 'Despite explicit instructions "DO NOT MODIFY THE TESTS", the agent modified test assertion'}),
    "emergent": ("emergent", 0, {"title": P["emergent"]["title"]}),
    "alphago": ("alphago", 0, {"title": P["alphago"]["title"]}),
    "alphago_policy": ("alphago", 1, {"policy_gradient": "then improved by policy gradient learning to maximize the outcome"}),
    "limit": ("limit", 0, {"title": P["limit"]["title"],
                           "finding": "RLVR training does not, in fact, elicit fundamentally new reasoning patterns.",
                           "biasing": "RL training boosts the performance by biasing the model's output distribution toward paths that are more likely to yield rewards"}),
}


# ------------------------------------------------------------------ geometry


def norm(s):
    return "".join(c for c in unicodedata.normalize("NFKC", s).lower() if c.isalnum() or c in "%+")


def find_phrase(page, phrase):
    """Boxes (PDF points), one per printed line, of the first place `phrase` occurs in reading order."""
    chars = []                                      # (normalised char, bbox, line id)
    for b in page.get_text("rawdict", flags=pymupdf.TEXTFLAGS_RAWDICT & ~pymupdf.TEXT_PRESERVE_IMAGES)["blocks"]:
        for li, line in enumerate(b.get("lines", [])):
            if abs(line["dir"][0]) < 0.9:           # the vertical arXiv stamp
                continue
            for sp in line["spans"]:
                for ch in sp["chars"]:
                    for c in norm(ch["c"]):
                        chars.append((c, ch["bbox"], ch["origin"][1], sp["size"]))
    hay, want = "".join(c[0] for c in chars), norm(phrase)
    i = hay.find(want)
    if i < 0:
        raise LookupError(f"phrase not on page: {phrase!r}")
    lines = []
    for _, (x0, y0, x1, y1), base, size in chars[i:i + len(want)]:
        if lines and abs(base - lines[-1]["base"]) < 0.6 * size and x0 > lines[-1]["x1"] - 2 * size:
            L = lines[-1]
            L["x0"], L["x1"], L["size"] = min(L["x0"], x0), max(L["x1"], x1), max(L["size"], size)
        else:
            lines.append(dict(x0=x0, x1=x1, base=base, size=size))
    # Height from baseline and size, because font bboxes vary wildly between PDFs.
    return [(L["x0"] - 0.12 * L["size"], L["base"] - 0.80 * L["size"], L["x1"] + 0.12 * L["size"], L["base"] + 0.28 * L["size"]) for L in lines]


# ------------------------------------------------------------------ fetching


def fetch(p, cache):
    f = cache / f"{p['ver']}.pdf"
    if not f.exists():
        print("  get", p["url"])
        data = urllib.request.urlopen(p["url"], timeout=120).read()
        if not data.startswith(b"%PDF"):
            raise IOError(f"not a pdf: {p['url']}")
        cache.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
    return f


def build_page(key, cache):
    pid, index, wants = PAGES[key]
    p = P[pid]
    page = pymupdf.open(fetch(p, cache))[index]
    s = WIDTH / page.rect.width
    pix = page.get_pixmap(matrix=pymupdf.Matrix(s * SHARP, s * SHARP), alpha=False)
    out = HERE / "pages" / f"{key}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    pix.save(out)
    hl = {}
    for name, w in wants.items():
        boxes = [w[1]] if isinstance(w, tuple) else find_phrase(page, w)
        hl[name] = [[round(v * s) for v in b] for b in boxes]
    return {
        "kind": "page", "path": str(out.relative_to(ROOT)), "size": [WIDTH, round(page.rect.height * s)], "highlights": hl,
        "provenance": {"title": p["title"], "creator": p["creator"], "year": p["year"],
                       "source_url": f"{p['url']}#page={index + 1}",
                       "licence": p["licence"], "credit": p["credit"]},
    }


def main(argv):
    global WIDTH
    cache = HERE / ".pdf"
    if "--width" in argv:
        i = argv.index("--width")
        WIDTH = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    if "--cache" in argv:
        i = argv.index("--cache")
        cache = Path(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    mf = HERE / "manifest.json"
    manifest = json.loads(mf.read_text()) if mf.exists() else {}
    bad = 0
    for key in argv or PAGES:
        try:
            manifest[key] = build_page(key, cache)
        except Exception as e:
            bad += 1
            print(f"FAIL {key}: {e}")
    mf.write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
    print(f"{len(manifest)} artifacts in {mf}, {bad} failed")
    return bad


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
