"""Rebuild move37.json: the board of Lee Sedol v AlphaGo, game 2, before and at move 37.

    python assets/make_move37.py            (needs raw.githubusercontent.com)
"""
import json
import re
import urllib.request
from pathlib import Path

SOURCE = ("https://raw.githubusercontent.com/yenw/computer-go-dataset/master/AI/AlphaGo/"
          "LS%20vs%20AG%20-%20G2%20-%20English.sgf")
OUT = Path(__file__).with_name("move37.json")
N, COLUMNS = 19, "ABCDEFGHJKLMNOPQRST"


def neighbours(x, y):
    return [(a, b) for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if 0 <= a < N and 0 <= b < N]


def has_liberty(board, start):
    seen, stack = {start}, [start]
    while stack:
        for q in neighbours(*stack.pop()):
            if q not in board:
                return True
            if board[q] == board[start] and q not in seen:
                seen.add(q)
                stack.append(q)
    return False


def main():
    text = urllib.request.urlopen(SOURCE, timeout=60).read().decode("utf-8")
    moves = [[c, ord(p[0]) - 97, ord(p[1]) - 97] for c, p in re.findall(r";([BW])\[([a-s]{2})\]", text)]
    board = {}
    for c, x, y in moves[:36]:
        board[x, y] = c
        # "position" is a plain list of stones, which is only right while nothing has been captured
        assert all(has_liberty(board, q) for q in neighbours(x, y) if board.get(q, c) != c), "a capture"
    move37 = moves[36]
    OUT.write_text(json.dumps({
        "game": "Lee Sedol vs AlphaGo, game 2, Google DeepMind Challenge Match, Four Seasons Hotel, Seoul",
        "date": "2016-03-10", "black": "AlphaGo", "white": "Lee Sedol 9p", "result": "B+Resign", "komi": 7.5,
        "total_moves": len(moves),
        "coords": "x = column 0-18 from the left, y = row 0-18 from the TOP (SGF convention)", "source": SOURCE,
        "note": "A game record is a list of facts. No captures before move 37, so position = the first 36 moves in order.",
        "position": moves[:36], "move37": move37, "move37_name": f"{COLUMNS[move37[1]]}{N - move37[2]}",
        "all_moves": moves}, separators=(",", ":")))
    print(OUT, len(moves), "moves; move 37 at", COLUMNS[move37[1]] + str(N - move37[2]))


if __name__ == "__main__":
    main()
