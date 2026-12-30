# The Price of a Hand

A 14-minute narrated film about the mathematics of poker: what luck means, how to
count your chances, how to price a bet, why bluffing works, and how to use all of it
at a table. It ends with three hands to solve yourself and a one-page cheat sheet.

Everything hangs on one comparison: **your chance of winning against the price you
are being charged.** Chance is always blue on screen, price is always gold.

## The domain comes first

`domain/` knows poker and nothing about video. The scenes ask it for every number that
depends on a calculation, so the picture can't drift from the maths.

| Module    | Concepts                                   | Question it answers           |
|-----------|--------------------------------------------|-------------------------------|
| `cards`   | `Suit`, `Rank`, `Card`                     | What exists on the table?     |
| `hands`   | `HandCategory`, `equity`                   | Who wins at showdown?         |
| `chances` | `Draw`                                     | How often do I win?           |
| `pricing` | `Bet`                                      | What am I being charged?      |
| `ranges`  | `StartingHand`, `Range`                    | What could they have?         |
| `games`   | `RiverGame`, `BentCoin`                    | What if they adapt? How long? |

Equities are computed by dealing every possible board, not by sampling.
`python -m pytest tests` checks the domain, including a count of all 2,598,960 hands.

## The rest

| Path        | What it is                                                           |
|-------------|----------------------------------------------------------------------|
| `script.py` | The narration, and the best outline of the film                      |
| `scenes/`   | One Manim class per chapter                                          |
| `studio/`   | Cards, chips, colours, voice recording, score and sound effects      |
| `build.py`  | Turns all of it into one MP4                                         |

`{name}` in the script marks a spoken word. A scene waits for it with
`beat.until("name")`, so animation follows the voice even after a line is rewritten.

## Build

Needs Python 3.11+, ffmpeg, and Manim's system libraries (Cairo and Pango). No LaTeX.

```
pip install -r requirements.txt
python build.py                                      # everything
python build.py scenes Price && python build.py film # after editing one scene
```

Everything generated goes in `build/`, which is git-ignored. The film is
`build/the_price_of_a_hand.mp4`, with chapters and optional subtitles inside.

## Simplifications the film makes

- "Outs" are counted as cards that win. Real opponents sometimes improve too.
- The semi-bluff figure assumes the opponent calls or folds, and never raises.
- The bluffing surface is a one-bet game on the last card, with half your hands strong.
- How many hands to play from each seat is a rule of thumb, not a solved strategy.

## Credits

Voice: [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache 2.0), a synthetic
voice. Fonts: Fraunces and DM Sans (SIL OFL). The score is an original spy-lounge piece,
written and synthesised in `studio/music.py`; it uses no recording or melody from any
existing song. Sound effects are in `studio/sound.py`.
