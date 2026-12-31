# Stamped In

A 14-minute vertical explainer (1080×1920, 30 fps) on reinforcement learning for language models: from Thorndike's cat in 1898, through the policy gradient and RLHF, to reasoning models that learned to write "wait". Its look and rhythm follow a "Physics in History" reel on quantum field theory (measured in `STYLE.md`).

## The domain, first

`domain.py` defines the words everything else uses. A **Film** has **Acts**, an Act has **Shots**, a Shot has spoken **Beats**. One rule drives the design: *narration owns time*. The voice is made first, each Beat gets its real length, and pictures ask "when is this word said?" (`f.cue("wait")`) instead of naming a second. Change a line, re-read it, and the pictures follow.

| File | Owns |
|---|---|
| `domain.py` | Film, Act, Shot, Beat, World, Cut, Artifact, Timeline, and the rules they must satisfy |
| `script.py` | every spoken line, with its colour, pause, world and cut |
| `engine/core.py` | the drawing engine: paper camera, ink, type, maths, solids, terrain, focus |
| `shots/actN.py` | one pure function per shot: `(shot, time) -> frame` |
| `film.py`, `render.py` | captions, transitions and credits; stills, sheets, clips and the cached parallel render |
| `sound/` | voice, effects, score, mix and mastering |
| `assets/` | paper scans with highlights and sources (`manifest.json`), curves traced from DeepSeek's figures |
| `FACTS.md` | what was checked, against what, and what could not be checked |
| `board/` | the message board the director and the two sub-agents worked from |

## Build it

```bash
./setup.sh                                          # packages, MathJax, fonts, paper scans
.venv/bin/python script.py                          # check the script against the domain rules
KOKORO_DIR=/path/to/kokoro python sound/narrate.py  # the voice -> sound/build/voice.json
.venv/bin/python render.py times                    # when each shot starts, and the total length
.venv/bin/python render.py sheet a5_wait            # look at a shot
.venv/bin/python render.py film --jobs 4            # all pictures; only changed shots are redrawn
python sound/mix.py                                 # voice + effects + score -> sound/build/mix.wav
.venv/bin/python render.py mux                      # picture + sound -> render/stamped_in.mp4
```

The voice is [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache 2.0). Without `voice.json`, timing falls back to estimates, so the pictures can be worked on without it.

## What is real and what is drawn

- Pages and highlights are scans of the real papers, credited on screen. The accuracy, answer-length and "wait" curves in act 5 are traced from DeepSeek's own figures by `assets/trace_curves.py`.
- Thorndike's learning curve is his own data for cat 12 in box A, and the box, the times and the "stamped in" sentence are clippings from the 1898 monograph (public domain, Internet Archive).
- Drawn as illustrations, not data: the o1 scaling plots, the landscapes, the probabilities for 17 × 24, and the point pattern in the unit-distance shot.
