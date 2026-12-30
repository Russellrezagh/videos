# What is poker, really?

A narrated film that teaches poker to someone who has never played: first what kind of
game it is and how a hand works, then the maths behind good decisions, then how to use it.

It asks 19 questions along the way. Each one goes up on a torn slip of paper, the music
drops back, and a line runs down while you think. Then the picture answers it.

## The domain comes first

`domain/` knows poker and nothing about video. The scenes ask it for every number that
depends on a calculation, so the picture can't drift from the maths.

| Module    | Concepts                      | Question it answers           |
|-----------|-------------------------------|-------------------------------|
| `cards`   | `Suit`, `Rank`, `Card`        | What exists on the table?     |
| `table`   | `Hand`, `Street`, `Move`      | Whose turn, and what's legal? |
| `hands`   | `HandCategory`, `equity`      | Who wins at showdown?         |
| `chances` | `Draw`                        | How often will I win?         |
| `pricing` | `Bet`                         | What am I paying?             |
| `ranges`  | `StartingHand`, `Range`       | What could they have?         |
| `games`   | `RiverGame`, `BentCoin`       | What if they adapt? How long? |

The example hand in the film is played on `table.Hand`: the chips on screen are whatever
the rules say they are, and an illegal move raises an error instead of being animated.
`python -m pytest tests` checks the domain, including a count of all 2,598,960 hands.

## The rest

| Path        | What it is                                                               |
|-------------|--------------------------------------------------------------------------|
| `script.py` | The narration, and the best outline of the film                          |
| `scenes/`   | One Manim class per chapter, plus `cheat_sheet.py`                       |
| `studio/`   | Characters, cards, chips, pictures, voice recording, score, sound effects |
| `build.py`  | Turns all of it into one MP4                                             |

`{name}` in the script marks a spoken word. A scene waits for it with
`beat.until("name")`, so animation follows the voice even after a line is rewritten.
`self.pose(...)` puts up a question and `self.think(seconds)` waits; the score reads those
pauses from the timeline and steps back by itself.

## Build

Needs Python 3.11+, ffmpeg, and Manim's system libraries (Cairo and Pango). No LaTeX.

```
pip install -r requirements.txt
python build.py                                      # everything
python build.py scenes Price && python build.py film # after editing one scene
```

Everything generated goes in `build/`, which is git-ignored. The film is
`build/what_is_poker.mp4`, with chapters and optional subtitles inside, and the summary is
`build/poker_on_one_page.png`.

## Simplifications the film makes

- "Outs" are counted as cards that win. Real opponents sometimes improve too.
- The picture of bluffing against calling is a one-bet game on the last card, with half
  your hands strong.
- The players in "luck or skill" win or lose a hundredth of a typical swing per hand.
- How many hands to play is a rule of thumb, not a solved strategy.

## Credits

Voice: [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache 2.0), a synthetic
voice. Fonts: Computer Modern and Kalam (both SIL OFL). The score is original lo-fi, written
and synthesised in `studio/music.py`, with no samples and no existing melodies. Sound
effects are in `studio/sound.py`. The look is inspired by 3Blue1Brown and Welch Labs; the
characters and everything else on screen are our own.
