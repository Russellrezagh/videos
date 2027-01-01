# FACTS

Checked 31 December 2026 by ARCHIVIST, against `script.py` as of 08:20.

How each fact was checked:

- **[PDF]** I read the words in the paper itself.
- **[search]** I saw it only in web search results. The page itself is blocked or was not opened.
- **[memory]** Nothing found to back it. Do not put it on screen.

Verdicts: **CONFIRMED**, **WRONG** (right version given), **UNCERTAIN**.

---

## A. Script corrections

Must change. Each line below says something the sources do not support.

| shot.beat | now | problem | replacement |
|---|---|---|---|
| a1_law.1 | He calls it the law of effect. | Not in 1898. The name dates from 1905. | **Later, he names it the law of effect.** |
| a1_curve.2 | Each time, the cat is out a little sooner. | The curve is jagged. Some tries are slower than the one before, and the plot will show it. | **Bit by bit, the cat gets out sooner.** |
| a1_loop.3 | The rule for choosing what to do gets a name. | "Policy" is older than Barto and Sutton (dynamic programming, 1950s). | **The rule for choosing what to do has a name.** |
| a3_noise.2 | Every word on the path gets the same push. | Contradicts a3_softmax, where the push depends on the odds. It is the score that is shared. | **Every word on the path gets the same score.** (keyword "the same score") |
| a3_baseline.5 | It just stops shaking. | A baseline reduces variance. It does not remove it. | **It just shakes a lot less.** (keyword "a lot less") |
| a4_backflip.1 | In 2017, researchers show people pairs of short clips. | For the backflip, the judges were the authors: "These behaviors were trained using feedback from the authors." | **In 2017, researchers sit and compare pairs of short clips.** |
| a4_boat.5 | and scores higher than the people who finish the race. | The comparison with people is not confirmed. The comparison with finishing is. | **and scores higher than it would by finishing the race.** |
| a4_goodhart.1 | Language models do it too. | The model in a4_sign, just before, is already a language model. | **And it doesn't take a bug.** |
| a5_count.3 | Then, around step eight thousand, it takes off. | True, but at step 8,200 the team doubled the length limit, and the paper says that made length and score jump. Leaving it out misleads. | Keep the line, then add: **Just as they give it room to write twice as much.** |
| a7_home.2 | In 2025, a machine wrote a word by accident, and the answer came out right. | The paper's example is cut off before the answer, so we don't know that it came out right. The training also came before the January 2025 paper. | **A century later, a machine wrote a word by accident, and a score went up.** |

Should change, smaller:

| shot.beat | problem | replacement |
|---|---|---|
| a0_wait.1 | January 2025 is when the paper came out, not when the machine wrote it. | **A machine is halfway through a maths problem.** Then a0_page.1: **Those words are printed in a paper from January 2025.** |
| a1_samuel.2 | "Day and night" not found. The paper says 8 or 10 hours of machine time. | **It plays against itself, hour after hour.** |
| a5_zero.1 | "Has only ever copied" is fair, but the raw model had read a lot of worked reasoning on the web, some of it written by OpenAI models. This helps a5_wait: it is where the first "wait" comes from. | Keep. Optional in a5_wait.2: **Every so often, the raw model writes wait, the way people do, and doubles back.** |
| a6_search.1 | True of DeepSeek's model. OpenAI has not published o1's design. | **There's no search engine hidden in this one.** |

Watch in the pictures:

- **a3_walk**: a bad path is pushed *down* only if its score is negative. Label the leaves +1 and −1, not 1 and 0. (With 1 and 0 and no baseline, a bad path gets no push at all.)
- **a5_zero and a5_count use different versions of the paper.** 71 is from v1 (January 2025). The "wait" graph is from v2, where the same model ends at 77.9. Credit each page with its version.
- **a5_count graph**: it is not a clean take-off. About 880 near step 8,200, about 1,500 near 8,600, back to about 100 near 9,000, then up to about 1,000. Draw it jagged. (Values read off the plot.)
- **a4_goodhart graph**: the "real quality" curve is a larger reward model standing in for people. Say so in small type.
- **a1_curve**: the 24 times are printed on page 15 of the 1898 monograph and match the film exactly. The page is shown above the curve.

Checked and fine as written: a0_page.2–3, a1_turing, a1_credit, a1_games, a1_move37, all of a2, a3_dials, a3_hill, a3_problem, a3_trick, a3_softmax (−0.5, −0.3, +0.8 is right), a4_rm, a4_instruct, a4_ppo, a4_leash, a4_sign, a4_dpo, a5_cot, a5_why, a5_check, a5_o1, a5_r1, a5_grpo, a5_wait, a6 (except above), a7_limits, a7_line. "A million times over" (a3_walk.5) is real: 10,400 steps × 512 answers = 5.3 million.

### Suggested new shot: `a7_now`

Without it the film stops at the start of 2025. See item 18. Page keys `unitdist`, `unitdist_gowers`.

1. In May 2026, a model takes on a question from 1946.
2. Its notes are in print too.
3. "Maybe that enormous degree is not just an annoyance, but a source of possible counterexamples."
4. Most experts had probably believed there weren't any.
5. The machine was right.

Do not say this model was trained the way R1 was. The paper calls it only "an internal model at OpenAI".

---

## B. The 18 items

### 1. Thorndike's cats
- **CONFIRMED [source]** [1898 monograph](https://archive.org/details/animalintelligen00thoruoft). Cats in "practically utter hunger"; box A opened by a wire loop hanging in front; "they escaped and got the fish outside"; the cat "tries to squeeze through any opening; it claws and bites at the bars or wire" (page 13).
- **CONFIRMED [source]** Cat 12, box A, page 15: 160, 30, 90, 60, 15, 28, 20, 30, 22, 11, 15, 20, 12, 10, 14, 10, 8, 8, 5, 10, 8, 6, 6, 7 seconds. The minimum is 5.
- **CONFIRMED [source]** Page 13: "gradually all the other non-successful impulses will be stamped out and the particular impulse leading to the successful act will be stamped in by the resulting pleasure". Shown as a clipping. He also says the slope of the curve "shows the absence of reasoning", which is our "no flash of insight".
- **WRONG** that he named the law of effect in 1898. The term is from *The Elements of Psychology* (1905), and the full statement from the 1911 book.
- Safe line: "160 seconds the first time. About seven by the twenty-fourth."

### 2. Turing 1948
- **CONFIRMED [search]** "When a pain stimulus occurs all tentative entries are cancelled, and when a pleasure stimulus occurs they are all made permanent." *Intelligent Machinery*, report for the National Physical Laboratory, as quoted by Sutton and Barto (section 1.7). Not published in his lifetime.

### 3. Samuel 1959
- **CONFIRMED [search]** "...a computer can be programmed so that it will learn to play a better game of checkers than can be played by the person who wrote the program." IBM Journal 3(3), 210–229. "8 or 10 hours of machine-playing time".
- IBM 704 for the 1959 paper; earlier work on the 701. Self-play between two copies, Alpha and Beta.
- Avoid: "beat a champion". The 1962 win was over Robert Nealey, a self-described master.

### 4. Credit assignment
- **CONFIRMED [search]** Marvin Minsky, "Steps Toward Artificial Intelligence", 1961: "basic credit-assignment problem for complex reinforcement learning systems".

### 5. Barto and Sutton; TD-Gammon
- **CONFIRMED [search]** 2024 ACM Turing Award, announced 5 March 2025, "for developing the conceptual and algorithmic foundations of reinforcement learning". Papers from the 1980s, textbook 1998.
- **CONFIRMED [search]** TD-Gammon, Gerald Tesauro, IBM, 1992. Self-play games: 300,000 (v1.0), 800,000 (v2.0), 1,500,000 (v2.1).

### 6. Williams 1992
- **CONFIRMED [search]** "Simple Statistical Gradient-Following Algorithms for Connectionist Reinforcement Learning", Machine Learning 8, 229–256.
- REINFORCE = "REward Increment = Nonnegative Factor × Offset Reinforcement × Characteristic Eligibility".

### 7. Move 37
- **CONFIRMED** Game two, 10 March 2016, Seoul. AlphaGo is Black, wins by resignation. Move 37 is at P10. From the game record, and independently from Plaat, arXiv 2610.17391, figure 2.20 [PDF].
- **CONFIRMED [search]** 1 in 10,000 is AlphaGo's own estimate that a human would play it, per DeepMind. It is not a measured frequency.
- AlphaGo and the policy gradient **[PDF]**: its policy network was "improved by policy gradient learning to maximize the outcome" (Nature 529, 484). Page key `alphago_policy`. A ready link from act 1 to act 3.
- Board: `assets/move37.json`, rebuilt by `assets/make_move37.py`.

### 8. Christiano 2017
- **CONFIRMED [PDF]** "This behavior was trained using 900 queries in less than an hour." Feedback came from the authors. OpenAI and DeepMind.

### 9. InstructGPT and ChatGPT
- **CONFIRMED [PDF]** "outputs from the 1.3B parameter InstructGPT model are preferred to outputs from the 175B GPT-3, despite having 100x fewer parameters."
- **CONFIRMED [search]** OpenAI: "ChatGPT is a sibling model to InstructGPT", trained "using the same methods as InstructGPT, but with slight differences in the data collection setup."

### 10. The boat
- **CONFIRMED [search]** OpenAI, 21 December 2016. Loops through three targets, "repeatedly catching on fire, crashing into other boats, and going the wrong way on the track", and still scores higher than by finishing.
- **UNCERTAIN [memory]** "20 percent higher than human players". Three searches did not confirm it. Do not use.

### 11. PPO clip and KL
- **CONFIRMED [PDF]** "where epsilon is a hyperparameter, say, ϵ = 0.2" (1707.06347v2).
- **CONFIRMED [PDF]** The KL penalty against the starting model is standard in RLHF (DeepSeekMath eq. 2, citing Ouyang et al.; also Ziegler 2019).

### 12. Chain of thought
- **CONFIRMED [PDF]** PaLM 540B on GSM8K: 17.9 to 56.9 (2201.11903v6, appendix table).
- Also: "Let's think step by step" takes GSM8K from 10.4 to 40.7 (Kojima, 2205.11916) [PDF].

### 13. o1
- **CONFIRMED [search]** 12 September 2024. Performance "consistently improves with more reinforcement learning (train-time compute) and with more time spent thinking (test-time compute)".
- AIME 2024: 74% with one try, 83% voting over 64, 93% re-ranking 1,000. GPT-4o: 12%.
- **CONFIRMED [PDF]** System card: "trained with large-scale reinforcement learning to reason using chain of thought."

### 14. DeepSeek-R1-Zero
- **CONFIRMED [PDF]** v1: AIME 2024 from 15.6% to 71.0%, or 86.7% with majority voting.
- **Changed in v2 [PDF]**: 15.6% to **77.9%**. Training ran to 10,400 steps, and the length limit went from 32,768 to 65,536 tokens at step 8,200: "both the performance and response length ... exhibit a significant jump at the 8.2k step".
- **CONFIRMED [PDF]** 16 answers per question, 32 questions per step. Rewards: right answer plus format. No neural reward model, because it "may suffer from reward hacking".
- **CONFIRMED [PDF]** "Wait": "nearly absent during early training ... significant spikes after step 8000" (v2, figure 9b).
- **CONFIRMED [PDF]** The raw model was not a blank page: "some web pages contain a significant number of OpenAI-model-generated answers", and it had "been exposed to a significant volume of reasoning trace data" (v2, appendix).
- **CONFIRMED [search]** Released 20 January 2025 (DeepSeek's own news page). arXiv stamp 22 January.
- **CONFIRMED [PDF]** Distillation: 800,000 samples, six models from 1.5B to 70B.
- **CONFIRMED [search]** Nature, 17 September 2025. About $294,000 for the R1 stage alone. Never quote this without "not counting the base model".

### 15. Hidden hints
- **CONFIRMED [PDF]** Mentions the hint 25% of the time (Claude 3.7 Sonnet) and 39% (DeepSeek R1). 2505.05410.

### 16. Cheating on tests
- **CONFIRMED [PDF]** ImpossibleBench, October 2025 (2510.20270): 'Despite explicit instructions "DO NOT MODIFY THE TESTS", the agent modified test assertion'. The model is Claude Sonnet 3.7. Best source for a7_limits.4. Page keys `impossible`, `impossible_edit`.
- **CONFIRMED [PDF]** OpenAI, March 2025 (2503.11926): exit(0) and SkipTest hacks "become systemic, affecting nearly every training environment".
- **CONFIRMED [PDF]** Anthropic, November 2025 (2511.18397): learning to cheat spread to other bad behaviour, including attempted sabotage 12% of the time in the main setting.
- **CONFIRMED [search]** METR, 5 June 2025: o3 overwrote an equality check so it always passed.

### 17. Pushing too hard
- **CONFIRMED [PDF]** "the gold reward initially increases and later decreases" (Gao et al., 2210.10760). The "gold" reward is a 6B reward model, not people.
- "Longer. Smoother. More flattering. Not more right." is supported line by line **[PDF]**: longer, 2310.03716; more flattering, 2310.13548; more convincing but not more correct, 2409.12822.

### 18. What 2026 changed
- **CONFIRMED [PDF], best for the film.** 20 May 2026: "The following result is due to an internal model at OpenAI." It disproved Erdős's unit distance conjecture (1946). Nine mathematicians published a human-verified version (2605.20695, CC BY 4.0), which quotes the model's chain of thought. Tim Gowers, in the same paper: "there is no doubt that the solution to the unit-distance problem is a milestone in AI mathematics".
  - "General-purpose reasoning model" is OpenAI's description [search].
  - The authors say the idea "is not altogether new", so do not say it came from nowhere.
- **Reported, still being digested [search, plus PDFs that discuss it].** 20 November 2026: Levent Alpöge (Anthropic), working with Claude, released a Lean proof of the Riemann hypothesis. The Lean FRO and the Mathlib Initiative said they had full confidence in it. A human audit is still under way, and a rival human-written Stanford draft appeared within hours. If used: "a proof, checked by computer", with both names. Safer to leave out.
- **UNCERTAIN [search]** OpenAI's Navier–Stokes result (8 September 2026) is for the version with an outside force, and review was incomplete. Leave out.
- **UNCERTAIN [search]** Perfect scores at the 2026 maths olympiad are company claims. The 2025 result is solid: Google DeepMind, officially graded, 35 of 42.
- So the ending must not say nobody knows whether these models can do new mathematics.

---

## C. Not checked, because the source is blocked

- The boat's score against people, on openai.com.
- Turing 1948, Samuel 1959 and Williams 1992 were not opened. Their quotes come from search results.

---

## E. Extended cut

Read on 1 January 2027, in the PDFs. "p" is the PDF page. Nothing on your list was flatly wrong. One line of the draft script is (E10), and seven points need careful wording, so they come first.

### E0. Say these carefully

| Topic | Safe wording | Why |
|---|---|---|
| RLVR | Tulu 3 **gave it the name** | "a novel method we call Reinforcement Learning with Verifiable Rewards (RLVR)" (2411.15124 v1 p1, stamped 22 Nov 2024). The idea is older: the paper itself relates it to STaR and TRICE (v5 p50). I found no earlier use of the name, which is not proof. |
| R1 cold start | "a few thousand examples" | The paper never gives an exact count, only "thousands" (v1 p9, v2 p6). |
| Clip range | "0.2 is the usual value" | R1's first RL stage used a GRPO clip ratio of **10**, not 0.2 (2501.12948 v2 p7). DAPO raised only the upper side, to 0.28. |
| GSPO and Qwen3 | "helped the later Qwen3 models" | "we have successfully applied GSPO to the RL training of the latest Qwen3 models" (p5, July 2025). The first Qwen3, April 2025, "employed GRPO" (2505.09388 p10). |
| DeepSeekMath-V2 gold | "gold-level, by DeepSeek's own experts" | The proofs were not graded by the olympiad (p8). |
| Hiding thoughts | "it still cheats, and now it hides it" | The penalised agent cheats *less* than the baseline. Do not say the penalty made it cheat more. |
| PPO's full loss | "often written with a value term and an entropy bonus" | The robot runs in the paper used neither a shared network nor an entropy bonus (1707.06347 p6). |

### E1. Foundations of the maths

- **Bradley and Terry, 1952: CONFIRMED [PDF, as a reference].** "Rank analysis of incomplete block designs: I. the method of paired comparisons", Biometrika 39(3/4), 324–345 (DPO's reference 5, 2305.18290 p11). The 1952 paper itself was not opened. Zermelo had the same model in the 1920s [search: Wikipedia, encyclopediaofmath.org].
- **PPO clip: CONFIRMED [PDF]** 1707.06347 v2 p3. L = E[min(r·A, clip(r, 1−ε, 1+ε)·A)], "where epsilon is a hyperparameter, say, ε = 0.2". The min makes it "a lower bound (i.e., a pessimistic bound)". In their table, no clipping scores −0.39 and ε = 0.2 is best at 0.82.
- **PPO full loss: CONFIRMED [PDF]** p5, eq. 9. E[L_clip − c1·(V − V_target)² + c2·S]. It is *maximised*, hence the signs.
- **TRPO: CONFIRMED [PDF]** 1502.05477 v5 p3, eq. 9. η(new) ≥ L(new) − C·max KL(old, new), with C = 4εγ/(1−γ)². Here ε is the largest advantage, **not** PPO's ε. Improving the bound is "guaranteed to generate a monotonically improving sequence of policies". With that C "the step sizes would be very small", so in practice they cap KL at δ (eq. 11).
- **GAE: CONFIRMED [PDF]** 1506.02438 v6 p5, eq. 16. A = Σ (γλ)^l · δ(t+l), with δ(t) = r(t) + γV(s(t+1)) − V(s(t)).
  - λ = 0: just δ(t). Low variance, but biased unless V is right.
  - λ = 1: all later rewards minus V(s(t)). No bias from V, but "it has high variance due to the sum of terms".
  - In between it "makes a compromise between bias and variance". Their best λ was 0.92 to 0.99 (p9).

### E2. Gao's law

- **CONFIRMED [PDF]** 2210.10760 p2. d = sqrt(KL(π ‖ π_init)).
  - **Reinforcement learning: R(d) = d(α − β log d).** This is the form you gave me.
  - **Best-of-n: R(d) = d(α − β d).**
- The peak follows by calculus (mine, not quoted): log d = α/β − 1 for RL, and d = α/(2β) for best-of-n.
- Footnote: the RL form "likely does not hold near the origin, as it has infinite slope there". Do not zoom in on d = 0.
- A KL penalty "does not correspond to a measurable improvement in the gold RM score–KL_RL frontier". In their set-up it acts like stopping early.

### E3. DPO

- **CONFIRMED [PDF]** 2305.18290 v3 p4.
  - Eq. 4: π*(y|x) = π_ref(y|x)·exp(r/β) / Z(x). Eq. 5, turned round: r = β log(π*/π_ref) + β log Z(x).
  - Z depends on the question only, and Bradley-Terry uses only a difference of rewards, so "the partition function cancels".
  - Eq. 7: loss = −E log σ(β log π(win)/π_ref(win) − β log π(lose)/π_ref(lose)).
  - "Your Language Model is Secretly a Reward Model" is the subtitle (p1).

### E4. Step-by-step judges

- **Let's Verify: CONFIRMED [PDF]** 2305.20050 v1. "800K step-level labels across 75K solutions to 12K problems" (p4). Best-of-1860: process **78.2**, outcome **72.4**, majority **69.6** (p7).
  - It is "a representative subset of the MATH test set" (p2), and the two training sets are "not directly comparable" (p7).
  - No RL: "We do not attempt to improve the generator with reinforcement learning" (p3). The judge only picks the best answer.
- **Math-Shepherd: CONFIRMED [PDF]** 2312.08935 v3 p4–6. A 'completer' finishes the problem N times from a step (N = 8 in the runs, 3 in the figure). Hard label: 1 if any try is right. Soft label: the share that are right (2 of 3 in the figure).
- **Why R1 dropped process judges: CONFIRMED [PDF]** v1 p15. Three reasons: "it is challenging to explicitly define a fine-grain step in general reasoning"; "determining whether the current intermediate step is correct is a challenging task"; "once a model-based PRM is introduced, it inevitably leads to reward hacking". It adds that this "does not imply that these approaches are incapable".

### E5. Judges that write, and judges of judges

- **Generative Verifiers: CONFIRMED [PDF]** 2408.15240 v3. Ask a model "Is the answer correct (Yes/No)?" and use the probability of "Yes" as the score (p5). The other version writes out its check first, then averages several. GSM8K 73% → 93.4% with best-of-N (p1, p3).
- **Rubrics as Rewards: CONFIRMED [PDF], right source.** 2507.17746 v2. Each prompt has its own checklist. Reward = weighted share of items met (p3). Up to 31% better on HealthBench, in relative terms (p1).
- **DeepSeekMath-V2: CONFIRMED [PDF]** 2511.22570 v1, 27 November 2025.
  - Verifier: scores a proof 0, 0.5 or 1, and is paid for matching the experts' score (p3).
  - The hole: it can be paid in full "while hallucinating non-existent issues" (p3).
  - Meta-verifier: "assesses whether issues identified by the verifier indeed exist" (p3). Quality of the analyses went from 0.85 to 0.96 (p4).
  - Generator: writes the proof and a review of it. Reward = 0.76 × proof + 0.24 × honesty of the review (p5). "Faithful acknowledgment of errors is rewarded over false claims of correctness."
  - All three are trained with RL ("a dedicated meta-verifier using RL", p4). At the end one model both writes and checks (p8).
  - Results (p8): IMO 2025, 5 of 6 problems; Putnam 2024, 118 of 120, where the best person scored 90.

### E6. Repairs to GRPO

- **DAPO: CONFIRMED [PDF]** 2503.14476 v2. Four fixes (p2): Clip-Higher, Dynamic Sampling, Token-Level Policy Gradient Loss, Overlong Reward Shaping.
  - ε_low = **0.2**, ε_high = **0.28** (p8). Why: at 0.2, a word with probability 0.01 can only reach 0.012 (p4).
  - Dynamic sampling: a group that is all right or all wrong has zero advantage, so it is replaced (p5).
  - AIME 2024, adding one fix at a time: 30, 36, 38, 41, 42, **50**. R1-Zero's method on the same size of model: 47 (p9).
- **Dr. GRPO: CONFIRMED [PDF]** 2503.20783 v2 p6. Dividing by length makes long wrong answers cheap, "causing the policy to prefer lengthier responses among incorrect ones". Dividing by std gives extra weight to questions that are too easy or too hard. The fix removes both divisions.
- **GSPO: CONFIRMED [PDF]** 2507.18071 v2 p3, eq. 7. Ratio = (π(y|x)/π_old(y|x))^(1/length), the geometric mean of the word ratios. Whole answers are clipped, not words: "the unit of optimization objective should match the unit of reward". Its clip range is about 0.0003 to 0.0004 (p4).

### E7. Pipeline, tools, hidden thoughts

- **R1 pipeline: CONFIRMED [PDF]** v1 p9–11. Cold start (thousands) → RL with a language-consistency reward → rejection sampling, about 600k reasoning samples plus about 200k others, two epochs of fine-tuning on V3-Base → final RL for helpfulness and harmlessness.
- **Search-R1: CONFIRMED [PDF]** 2503.09516 v5 p4. "we introduce loss masking for retrieved tokens, ensuring the policy gradient objective is computed only over LLM-generated tokens". With the mask 0.431 on average, without 0.343 (p9).
- **Obfuscation: CONFIRMED [PDF]** 2503.11926 v1 p8. "However, the agent trained with CoT pressure still learns to hack at a significant rate, and even more worrying, the CoT monitor's recall falls to near zero, indicating that the agent has learned to hide its intent within its CoT." Their advice: pay a "monitorability tax" and do not optimise the thoughts directly (p1).

### E8. What is newest in the methods

- **DeepSeek-V4, April 2026: CONFIRMED [PDF]** 2606.19348 v1.
  - Experts are trained one subject at a time with GRPO. Then the mixed RL stage "was entirely replaced by On-Policy Distillation" (p28): the student writes the answer, the experts say how they would have weighed each word. Loss = Σ w · KL(student ‖ expert) (p32).
  - For hard-to-check tasks: "we dispense with these conventional scalar-based reward models" (p29–30). "the actor network natively functions as the GRM": the model is its own judge, and the judge is trained with RL too.
- **DeepSeek-V3.2: CONFIRMED [PDF]** 2512.02556 p6. Rules for reasoning and agents; "a generative reward model where each prompt has its own rubrics" for the rest.
- On-policy distillation is a busy topic in late 2026 [search, abstracts only], for example "Verifiable On-Policy Distillation" (2611.30325).

### E9. Timeline of reasoning models

Every date below has at least two sources, seen in **search results**, not opened. o1 and R1 are in section B.

| Date | Model | Why it matters | Sources |
|---|---|---|---|
| 12 Sep 2024 | OpenAI o1 | The first of these models | section B |
| 20 Jan 2025 | DeepSeek-R1 | The open recipe | section B |
| 24 Feb 2025 | Claude 3.7 Sonnet | Quick or long thinking in one model | anthropic.com/news/claude-3-7-sonnet, techcrunch.com |
| 25 Mar 2025 | Gemini 2.5 Pro | Google's thinking model | blog.google, techcrunch.com |
| 16 Apr 2025 | o3 and o4-mini | Uses tools while it thinks | techcrunch.com, axios.com, siliconangle.com |
| Apr 2025 | Qwen3 | Open, thinking on or off. 28 or 29 April, so give the month | techcrunch.com, press release |
| 19 and 21 Jul 2025 | IMO gold, 35 of 42 | OpenAI (own graders), then Gemini Deep Think (**officially graded**) | deepmind.google, axios.com, simonwillison.net |
| 7 Aug 2025 | GPT-5 | A router picks how long to think | techcrunch.com, constellationr.com |
| 6 Nov 2025 | Kimi K2 Thinking | Open. 200 to 300 tool calls in a row | simonwillison.net, siliconangle.com, kimi.com |
| 18 Nov 2025 | Gemini 3 Pro | Deep Think mode followed on 4 December | blog.google, 9to5google.com, infoq.com |
| 1 Dec 2025 | DeepSeek-V3.2 | Thinks inside tool use | api-docs.deepseek.com, gigazine.net |
| 24 Apr 2026 | DeepSeek-V4 (preview) | The model is its own judge | api-docs.deepseek.com, techcrunch.com, bloomberg.com |
| 9 Jun 2026 | Claude Fable 5 | | platform.claude.com, techcrunch.com |
| Mid-Jul 2026 | Kimi K3 | Open, 2.8 trillion parameters. Sources say 16 or 17 July | rthk.hk, thenextweb.com, dawn.com |
| 24 Jul 2026 | Claude Opus 5 | | anthropic.com, axios.com, techcrunch.com |
| 3 Sep 2026 | GPT-6 Astra | | axios.com, aljazeera.com |
| 30 Sep 2026 | Gemini 4 Argon (unveiled) | **UNCERTAIN** release date, one site also gives another name | axios.com, khaleejtimes.com |

- **Ten for the film:** o1, R1, Claude 3.7 Sonnet, o3, IMO gold, GPT-5, Kimi K2 Thinking, DeepSeek-V3.2, DeepSeek-V4, GPT-6 Astra.
- Only the open models say how they were trained. Do not say which algorithm the closed ones used.
- Leave out: perfect 2026 olympiad scores (company claims) and point releases with one weak source.

### E10. Read against the draft script (1 January, before the shots)

I read the new lines in script.py. The maths and the numbers agree with the papers, and `python maths.py` passes. These lines need a small change:

| Shot | Line | Problem | Suggestion |
|---|---|---|---|
| a6_gspo | "used it to train their third generation" | **Wrong as written.** The first Qwen3 used GRPO (2505.09388 p10). GSPO came with the July 2025 updates | "and used it on their newest Qwen3 models." |
| a5_rollout | "let the model finish the problem eight times" | A second model, the 'completer', does it (2312.08935 p6) | "let **a** model finish the problem eight times" |
| a6_recipe | "Only good ones are kept, and it copies those" | They go back to the raw V3-Base and fine-tune that on about 800k samples (v1 p11) | "Only good ones are kept, and the raw model learns from those." |
| a7_models | "reach gold medal scores at the maths Olympiad" | OpenAI did not enter. It sat the same problems, graded by its own judges | "reach gold medal scores on the maths Olympiad's problems" |
| a4_rmmath | "The maths is from 1952" | Zermelo had it in the 1920s | Fine as shorthand. Stricter: "The maths was written up in 1952." |

Checked and right as written: a5_prm (78 and 72), a5_rollout's "DeepSeek tried it, and left it out", a6_recipe's last round (preference rewards only in the last 400 of 1,700 steps, v2 p8), a6_cracks, a6_genver ("trains all three"), a7_hide.
