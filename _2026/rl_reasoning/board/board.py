#!/usr/bin/env python3
"""A tiny append-only message board shared by the director and the two sub-agents.

    board.py post <who> <topic> "message"        # topics: brief, assets, facts, sound, shots, review, blocker, done
    board.py read [--since N] [--topic T]        # read messages after number N
Writes board.jsonl (truth) and BOARD.md (readable copy).
"""
import argparse, fcntl, json, time
from pathlib import Path

HERE = Path(__file__).parent
LOG, MD = HERE / "board.jsonl", HERE / "BOARD.md"


def load():
    return [json.loads(l) for l in LOG.read_text().splitlines()] if LOG.exists() else []


def post(who, topic, text):
    with open(HERE / ".lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        msgs = load()
        m = dict(n=len(msgs) + 1, at=time.strftime("%H:%M", time.gmtime()), who=who, topic=topic, text=text)
        with LOG.open("a") as f:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")
        MD.write_text("# Message board\n\n" + "\n\n".join(
            f"**#{x['n']} · {x['who']} · {x['topic']}** ({x['at']} UTC)  \n{x['text']}" for x in msgs + [m]) + "\n")
    print(f"posted #{m['n']}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(); s = p.add_subparsers(dest="cmd", required=True)
    a = s.add_parser("post"); a.add_argument("who"); a.add_argument("topic"); a.add_argument("text")
    r = s.add_parser("read"); r.add_argument("--since", type=int, default=0); r.add_argument("--topic")
    o = p.parse_args()
    if o.cmd == "post":
        post(o.who, o.topic, o.text)
    else:
        for m in load():
            if m["n"] > o.since and (not o.topic or m["topic"] == o.topic):
                print(f"#{m['n']} [{m['at']}] {m['who']} / {m['topic']}: {m['text']}\n")
