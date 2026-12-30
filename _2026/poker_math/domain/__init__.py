"""The poker domain, independent of anything visual.

Read in this order; each module only depends on the ones above it:

    cards    Suit, Rank, Card, Deck              what exists on the table
    hands    HandCategory, HandValue             who wins at showdown
    chances  Draw (outs -> probability)          "how often do I win?"
    pricing  Bet, EV, bluffs                     "what am I being charged?"
    ranges   StartingHand, Range                 "what could they have?"
    games    RiverGame, BentCoin                 "what if they adapt?" / "for how long?"
    table    Hand, Street, Move                  the rules: whose turn, what's legal
"""
