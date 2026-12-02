#!/usr/bin/env python3
"""
random_name.py — names built from word lists by dice, so a name is never the GM's favourite.

    random_name.py npc thai woman          one name: a pattern of the group, each {slot} filled from its word list
    random_name.py faction thai            any group of that set
    random_name.py town english -n 3       three, when the first clashes with a name already in the campaign
    random_name.py npc any woman           a set drawn too (a port, a station, a city of many peoples): "name  [set]"
    random_name.py npc                     the sets and groups of a kind, with how many names each can make
    random_name.py npc --merge more.json   add words (and new sets, groups, patterns) from a file of the same shape
    random_name.py npc thai --prompt       a prompt to paste into any AI: it answers with a file `--merge` takes

Kinds: npc (a person), alias (a byname), faction (a group), town (a settlement), venue (a shop, inn, school,
temple), land (a region, water, height or wild place), creature (a beast or a spirit), item (a relic, a vessel),
title (a quest, chapter, case or beat), deity (a god or a faith's figure), power (a technique or spell),
event (a festival or contest), calendar (a month or a weekday: `-n 12` for a year), people (a people, species
or folk). A new kind is a new file.

Words live in data/names/<kind>.json, one file per kind:

    {"<set>": {"patterns": {"<group>": ["{m_a}{m_b} {fam_a}{fam_b}"]},
               "words":    {"m_a": ["ธน", "กิตติ"], "m_b": ["พล", "วัฒน์"], ...}}}

A slot used twice in a pattern is drawn twice, and no word comes up twice in one name.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402,F401  (its import makes stdout UTF-8 under any locale)

DATA = Path(__file__).resolve().parent.parent / "data" / "names"
SLOT = re.compile(r"\{(\w+)\}")


def load(kind: str, base: "Path | None" = None) -> dict:
    return {k: v for k, v in json.loads(((base or DATA) / f"{kind}.json").read_text(encoding="utf-8")).items() if not k.startswith("_")}


def dump(kind: str, data: dict, base: "Path | None" = None) -> None:
    """One word list per line: a file a person can read and paste into."""
    out = ["{"]
    for si, (name, body) in enumerate(data.items()):
        out.append(f"  {json.dumps(name, ensure_ascii=False)}: {{")
        for key in ("patterns", "words"):
            rows = [f"      {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}" for k, v in body[key].items()]
            out.append(f"    \"{key}\": {{\n" + ",\n".join(rows) + "\n    }" + ("," if key == "patterns" else ""))
        out.append("  }" + ("," if si < len(data) - 1 else ""))
    ((base or DATA) / f"{kind}.json").write_text("\n".join(out) + "\n}\n", encoding="utf-8")


def problems(data: dict) -> list:
    """What would stop a draw: a pattern naming a list that is missing or empty."""
    bad = []
    for name, body in data.items():
        for group, patterns in (body.get("patterns") or {}).items():
            for pattern in patterns:
                for slot in SLOT.findall(pattern):
                    if not (body.get("words") or {}).get(slot):
                        bad.append(f"{name}/{group}: pattern {pattern!r} needs words.{slot}")
    return bad


def draw(body: dict, group: "str | None", rng) -> str:
    patterns = body["patterns"][group] if group else [p for ps in body["patterns"].values() for p in ps]
    pattern = rng.choice(patterns)
    for _ in range(50):                                   # no word twice in one name (ชัยชัย, Woodwood)
        words = [rng.choice(body["words"][slot]) for slot in SLOT.findall(pattern)]
        if len({w.casefold() for w in words}) == len(words):
            break
    it = iter(words)
    return SLOT.sub(lambda _m: next(it), pattern)


def rolled(kinds, name: str) -> bool:
    """Could these lists have made `name`? The reminder at `npc.py add` and at campaign creation asks this."""
    for kind in kinds:
        for body in load(kind).values():
            for pattern in {p for ps in body["patterns"].values() for p in ps}:
                parts = SLOT.split(pattern)               # literal, slot, literal, slot, …
                rx = "".join(re.escape(x) if i % 2 == 0 else
                             "(?:" + "|".join(sorted(map(re.escape, body["words"][x]), key=len, reverse=True)) + ")"
                             for i, x in enumerate(parts))
                if re.fullmatch(rx, name.strip()):
                    return True
    return False


REMINDER = ("{name!r} is not a name these dice make. A player's own name for it is fine; otherwise names come from "
            "`random_name.py {kind} <set>` (SKILL-gm: Names come from the dice), not from you.")


def count(body: dict, group: str) -> int:
    total = 0
    for pattern in dict.fromkeys(body["patterns"][group]):    # a pattern listed twice is only drawn more often
        n = 1
        for slot in SLOT.findall(pattern):
            n *= len(body["words"][slot])
        total += n
    return total


def prompt(kind: str, name: str, body: dict, more: int = 60) -> str:
    lists = "\n".join(f'- "{k}" (now {len(v)}), such as: {", ".join(v[:6])}' for k, v in body["words"].items())
    shape = json.dumps({name: {"words": {k: ["...", "..."] for k in body["words"]}}}, ensure_ascii=False)
    return f"""I am growing the word lists of a name generator for a tabletop role-playing game.
Kind of name: {kind}. Word set: {name}.

A name is built by filling a pattern with one random word from each list it names:
{json.dumps(body["patterns"], ensure_ascii=False)}

The lists, with a few of the words they hold now:
{lists}

Give me {more} NEW words for each list. Rules:
- Single words or name parts only, in the same language and the same kind as that list's examples. Never a whole name.
- Every word must still read as a name when joined with ANY word of the other lists in its pattern.
- Plain, concrete, varied words. None of the words dark fiction always reaches for: shadow, night, dark, blood,
  death, eternal, raven, crimson, whisper (เงา มืด ทมิฬ รัตติกาล โลหิต นิรันดร์ มรณะ อสูร).
- No word twice, and none of the examples above.
- A list that is short by nature (prepositions, numbers, forms of address) gets only as many as really exist.

Answer with JSON only, no comments, in exactly this shape (each value an array of strings):
{shape}"""


def merge(kind: str, path: str, base: "Path | None" = None) -> list:
    data, new = load(kind, base), json.loads(Path(path).read_text(encoding="utf-8"))
    said = []
    for name, body in new.items():
        if name.startswith("_"):
            continue
        mine = data.setdefault(name, {"patterns": {}, "words": {}})
        for key in ("patterns", "words"):
            for k, values in (body.get(key) or {}).items():
                if not isinstance(values, list) or not all(isinstance(v, str) for v in values):
                    raise ValueError(f"nothing written. {name} {key}.{k} must be a list of strings, one word each: "
                                     '["ธน", "กิตติ"], not "ธน กิตติ"')
                have = mine[key].setdefault(k, [])
                seen = {v.casefold() for v in have}
                fresh = [v.strip() for v in values if isinstance(v, str) and v.strip() and v.strip().casefold() not in seen]
                fresh = list(dict.fromkeys(fresh))
                have.extend(fresh)
                if fresh:
                    said.append(f"{name} {key}.{k}: +{len(fresh)} (now {len(have)})")
    bad = problems(data)
    if bad:
        raise ValueError("nothing written. " + "; ".join(bad))
    for name, body in data.items():                       # a misnamed list would be kept and never drawn
        used = {slot for ps in body["patterns"].values() for pt in ps for slot in SLOT.findall(pt)}
        idle = sorted(set(body["words"]) - used)
        if idle:
            raise ValueError(f"nothing written. {name}: no pattern uses words.{', words.'.join(idle)}. Lists in use: "
                             + ", ".join(sorted(used)))
    dump(kind, data, base)
    return said


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("kind", choices=sorted(p.stem for p in DATA.glob("*.json")))
    ap.add_argument("set", nargs="?", help="which word set (the world's language and culture)")
    ap.add_argument("group", nargs="?", help="which kind of name inside the set; any when left out")
    ap.add_argument("-n", type=int, default=1)
    ap.add_argument("--merge", metavar="FILE")
    ap.add_argument("--prompt", action="store_true", help="print a prompt that asks another model for more words of this set")
    ap.add_argument("--seed", type=int, help="tests only")
    a = ap.parse_args(argv)
    try:
        if a.merge:
            print("\n".join(merge(a.kind, a.merge)) or "nothing new in that file")
            return 0
        data = load(a.kind)
        if not a.set:
            for name, body in data.items():
                print(f"{name}: " + ", ".join(f"{g} ({count(body, g):,})" for g in body["patterns"]))
            return 0
        mixed = [n for n, body in data.items() if not a.group or a.group in body["patterns"]] if a.set == "any" else []
        if not mixed and (a.set not in data or (a.group and a.group not in data[a.set]["patterns"])):
            raise ValueError(f"no such set or group. {a.kind} has: " + "; ".join(
                f"{name} ({', '.join(body['patterns'])})" for name, body in data.items()))
        if a.prompt:
            print(prompt(a.kind, a.set, data[a.set]))
            return 0
        rng = random.Random(a.seed) if a.seed is not None else random.SystemRandom()
        seen = set()
        for _ in range(max(1, a.n)):
            for _try in range(20):                        # -n 12 for a year's months: no name twice in one call
                name = rng.choice(mixed) if mixed else a.set
                line = draw(data[name], a.group, rng) + (f"  [{name}]" if mixed else "")
                if line not in seen:
                    break
            seen.add(line)
            print(line)
    except (ValueError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
