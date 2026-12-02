#!/usr/bin/env python3
"""
story_dice.py — the parts of a new story that used to be the GM's habit: who stands in the way, the first
trouble, what is at stake, the first ally, what it ends on, and two genres nobody thought of.

    story_dice.py roll                      five lines, each built from word lists by the dice (and the seed that made them)
    story_dice.py roll --only ally          one line again, when it contradicts what a player said
    story_dice.py genres competition,noir   two more presets, drawn from those not matched
    story_dice.py words --prompt            a prompt for any AI: its JSON answer is what `words --merge FILE` takes

The lists are data/story/shape.json, in the shape random_name.py reads (patterns and words). Nothing here looks
at other campaigns: the variety is in the lists and the dice.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import random_name as rn  # noqa: E402

DATA = Path(__file__).resolve().parent.parent / "data"
PARTS = {"opposition": "In the way", "trouble": "First trouble", "stake": "At stake", "ally": "First ally",
         "ending": "Ends on"}
AFTER = ("These lines are fixed like the players' own words. Make the cast, the factions and the opening to fit them, "
         "in this world's own terms, and write them under `## Story Shape` in world.md. Whoever stands in the way is "
         "the story's opposition even when a louder villain would be easier. A line that contradicts what a player "
         "said: `roll --only <part>` for that line alone, never because you would rather have another.")


def roll(rng, only: "str | None" = None) -> dict:
    body = rn.load("shape", DATA / "story")["any"]
    return {part: rn.draw(body, part, rng) for part in PARTS if only in (None, part)}


def genres(matched: list, rng, n: int = 2) -> list:
    """Presets the GM did not match, from the kinds that change what happens (a setting would replace the world)."""
    pool = []
    for path in sorted((DATA / "genres").glob("*.json")):
        g = json.loads(path.read_text(encoding="utf-8"))
        if g.get("kind") in ("plot", "mood", "frame") and g["id"] not in matched:
            pool.append(g)
    return rng.sample(pool, min(n, len(pool)))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("roll")
    r.add_argument("--only", choices=list(PARTS))
    g = sub.add_parser("genres")
    g.add_argument("matched", nargs="?", default="", help="the ids already matched to the players' words, comma-separated")
    w = sub.add_parser("words")
    w.add_argument("--merge", metavar="FILE")
    w.add_argument("--prompt", action="store_true")
    for p in (r, g):
        p.add_argument("--seed", type=int)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "words":
            if a.merge:
                print("\n".join(rn.merge("shape", a.merge, DATA / "story")) or "nothing new in that file")
            else:
                print(rn.prompt("story shape", "any", rn.load("shape", DATA / "story")["any"], more=40))
            return 0
        seed = a.seed if a.seed is not None else random.SystemRandom().randrange(10 ** 9)
        rng = random.Random(seed)
        if a.cmd == "roll":
            for part, text in roll(rng, a.only).items():
                print(f"{PARTS[part] + ':':<15}{text}")
            print(f"(seed {seed})\n{AFTER}")
        else:
            matched = [m.strip() for m in a.matched.split(",") if m.strip()]
            for x in genres(matched, rng):
                fits = x.get("fits")
                print(f"{x['id']} — {x['name']}: {'; '.join(fits) if isinstance(fits, list) else fits or ''}")
            print("Offer these two beside your own reading, each in one line as it would look in the players' story, "
                  "in their language and without the ids. Keep only what they accept.")
    except (ValueError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
