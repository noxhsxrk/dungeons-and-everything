#!/usr/bin/env python3
"""
theater.py — the dice that play the protagonist in Theater mode (`theater: on`).

In Theater mode nobody plays the PCs: the user watches and types "next". So that the GM does not write
both the problem and the answer, the GM only lists what the character might do; these dice choose.

    theater.py -c <campaign> choices --pc "Mira" --drive "…" --flaw "…" --bond "…" --careful "…" [--other "…"]
        after each beat's narration: what Mira might do next, each from her own sheet. Kept, never shown.
    theater.py -c <campaign> pick --pc "Mira"
        when the viewer says "next": rolls one of the stored choices. That is her action this beat.
    theater.py -c <campaign> pick --ask "the bridge is out" "go on by the ford" "turn back" "wait for morning"
        any question the rules would put to a player (continue or turn back, a reaction, a campfire answer).
    theater.py -c <campaign> play --pc "Mira" "<what the viewer typed after play:>"
        the viewer plays this one beat: the stored choices are dropped, unrolled.
    theater.py -c <campaign> clear [--pc "Mira"]
        drop stored choices unrolled: at `/dne theater off`, or for a PC who has left the scene.
    theater.py -c <campaign> status

Every list and every roll is written to theater.json in the campaign folder, and a roll is made once: asking
again in the same beat returns the same answer. `/dne undo` takes a beat's rolls back and puts its choices back
unrolled (turn_snapshot.py calls after_undo), so the next "next" rolls afresh. A flaw gets a second ticket while
the character's Braid stress track is at half or more; nothing the GM passes changes the odds. `pick` refuses
choices stored a few seconds ago: that is the GM playing a second beat in the reply the viewer has not read yet.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402

KINDS = ("drive", "flaw", "bond", "careful", "other")
AFTER_PICK = ("This is {pc}'s declared action this beat: adjudicate it by the normal rules (world engine: "
              "`turn.py begin` with \"[{pc}]: <it>\"), let it fail if the dice say so. Do not show the choices. "
              "Open where the last beat stopped, on {pc} deciding this, so the viewer sees why; no header that gives "
              "the action or the roll away before the narration. Going somewhere "
              "else or letting hours pass is the whole beat: show it and stop on arrival. "
              "After your narration, store the next ones with `choices`.")
AFTER_CHOICES = ("Each is one thing they do here, in the next few minutes of this scene; a choice to leave says "
                 "where to, never what they do there.")
PAUSE = 10            # seconds; a viewer cannot read a beat and answer faster than this
QUIET = 3             # beats with no oracle question before `pick` says so
NO = ("no", "n", "ไม่", "ไม่ใช้")
YES_NO = {*NO, "yes", "y", "ใช่", "ใช้"}


def _file(campaign: str) -> Path:
    return paths.find_campaign(campaign) / "theater.json"


def load(campaign: str) -> dict:
    try:
        data = json.loads(_file(campaign).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    return {"beat": 1, "pending": {}, "asked": {}, "log": [], **(data if isinstance(data, dict) else {})}


def save(campaign: str, data: dict) -> None:
    data["log"] = data["log"][-200:]
    _file(campaign).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def stressed(campaign: str, pc: str) -> bool:
    """Braid: the PC's stress track is at half or more. No engine, no track, or 5e: False."""
    try:
        import world_db
        with world_db.reader(campaign) as db:
            rec = world_db.get(db, "track", f"{pc.strip().casefold()}/stress") if db is not None else None
        return bool(rec) and int(rec.get("value", 0)) * 2 >= int(rec.get("max", 6))
    except Exception:
        return False


def is_on(campaign: str) -> bool:
    return paths.session_flag(campaign, "theater", "off") == "on"


def _undo_point(campaign: str, data: dict) -> None:
    """With the world engine off nothing snapshots a beat (the engine does it at `begin`; a Stop hook, where the host
    has one, at the end of a turn). Take one before the first roll of a beat unless one was taken since the choices
    were stored, so `/dne undo` has a beat to go back to."""
    if paths.session_flag(campaign, "world_engine", "off") == "on":
        return
    try:
        import turn_snapshot
        snaps = turn_snapshot._list_snapshots(campaign)
        newest = max((Path(s["dir"]).stat().st_mtime for s in snaps), default=0)
        stored = data.get("stored_at")              # absent: choices stored by an older script
        if not snaps or stored is None or newest < float(stored):
            turn_snapshot.save_snapshot(campaign, f"theater beat {data['beat']}")
    except Exception:
        pass


def store(campaign: str, pc: str, choices: list) -> dict:
    """Keep what `pc` might do next. Needs three or more, a flaw among them: a list of sensible moves is the GM choosing."""
    kinds = [c["kind"] for c in choices]
    if len(choices) < 3 or "flaw" not in kinds:
        raise ValueError("give at least three choices, one of them --flaw (what gets this character in trouble)")
    data = load(campaign)
    if any(e["beat"] == data["beat"] and e["type"] in ("pick", "play") for e in data["log"]):
        waiting = [p for p in data["pending"] if p != pc]
        if waiting:                                        # two PCs: one resolved and re-stored before the other acted
            raise ValueError(f"{', '.join(waiting)} has not acted this beat: `pick` for them first (or `clear --pc` "
                             "for a PC who is not in this scene), then store the next choices")
        data["beat"] += 1                                  # that beat was played: these are for the next one
        data["asked"] = {}
    data["stored_at"] = time.time()
    data["pending"][pc] = choices
    data["log"].append({"type": "choices", "beat": data["beat"], "pc": pc, "of": choices})   # a rewrite shows here
    save(campaign, data)
    return {"stored": len(choices), "pc": pc, "beat": data["beat"]}


def pick(campaign: str, pc: str, rng: random.Random) -> dict:
    data = load(campaign)
    choices = data["pending"].get(pc)
    if not choices:
        last = next((e for e in reversed(data["log"]) if e.get("pc") == pc and e.get("type") in ("pick", "play")), None)
        if last and last["type"] == "pick" and last["beat"] == data["beat"]:   # asked twice: the same answer, no second roll
            return {**last, "again": True}
        if last and last["type"] == "play" and last["beat"] == data["beat"]:
            raise ValueError(f"the viewer played {pc} this beat (`play:`): no pick. Store the next `choices` after the narration")
        raise ValueError(f"nothing stored for {pc}: run `choices` after the narration, then `pick`")
    _undo_point(campaign, data)
    tickets = [c for c in choices for _ in range(2 if c["kind"] == "flaw" and stressed(campaign, pc) else 1)]
    got = rng.choice(tickets)
    entry = {"type": "pick", "beat": data["beat"], "pc": pc, "kind": got["kind"], "text": got["text"],
             "of": choices, "tickets": len(tickets)}
    del data["pending"][pc]
    data["log"].append(entry)
    save(campaign, data)
    return entry


def ask(campaign: str, question: str, options: list, rng: random.Random) -> dict:
    """One of `options`, for a question the rules would put to a player. Asked again this beat: the same answer."""
    if len(options) < 2:
        raise ValueError("--ask needs the question and at least two options")
    data = load(campaign)
    key = question.strip().casefold()
    if key in data["asked"]:
        return {**data["asked"][key], "again": True}
    twin = None if {o.strip().casefold() for o in options} <= YES_NO else next(    # push? and token? are both yes/no: different questions
        (e for e in data["asked"].values() if sorted(e["of"]) == sorted(options)), None)
    entry = {"type": "ask", "beat": data["beat"], "question": question, "text": rng.choice(options), "of": options,
             **({"like": f"{twin['question']} → {twin['text']}"} if twin else {})}
    data["asked"][key] = entry
    data["log"].append(entry)
    save(campaign, data)
    return entry


def played(campaign: str, pc: str, text: str) -> dict:
    data = load(campaign)
    _undo_point(campaign, data)
    dropped = data["pending"].pop(pc, None) or []
    entry = {"type": "play", "beat": data["beat"], "pc": pc, "text": text, "dropped": len(dropped), "of": dropped}
    data["log"].append(entry)
    save(campaign, data)
    return entry


def clear(campaign: str, pc: "str | None" = None) -> dict:
    data = load(campaign)
    gone = {p: ch for p, ch in data["pending"].items() if pc in (None, p)}
    for p, ch in gone.items():
        del data["pending"][p]
        data["log"].append({"type": "cleared", "beat": data["beat"], "pc": p, "of": ch})
    save(campaign, data)
    return {"cleared": sorted(gone)}


def after_undo(campaign: str) -> "dict | None":
    """`/dne undo` just restored the campaign. If the record says the current beat was already played (its pick,
    its asks), that play is what was undone: drop those entries and put the beat's choices back, unrolled."""
    if not _file(campaign).is_file():
        return None
    data = load(campaign)
    beat = data["beat"]
    played_now = [e for e in data["log"] if e["beat"] == beat and e["type"] in ("pick", "play")]
    if not played_now:
        return None                                        # the snapshot was taken before this beat's roll
    for e in played_now:
        if e.get("of"):
            data["pending"][e["pc"]] = e["of"]
    data["log"] = [e for e in data["log"] if not (e["beat"] == beat and e["type"] in ("pick", "play", "ask", "oracle"))]
    data["asked"] = {}
    save(campaign, data)
    return {"beat": beat, "back": sorted(data["pending"])}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("-c", "--campaign", required=True)
    ap.add_argument("--seed", type=int, help="tests only")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("choices")
    c.add_argument("--pc", required=True)
    for kind in KINDS:
        c.add_argument(f"--{kind}", action="append", default=[])
    p = sub.add_parser("pick")
    p.add_argument("--pc")
    p.add_argument("--ask", nargs="+", metavar=("QUESTION", "OPTION"))
    y = sub.add_parser("play")
    y.add_argument("--pc", required=True)
    y.add_argument("text")
    x = sub.add_parser("clear")
    x.add_argument("--pc")
    sub.add_parser("status")
    a = ap.parse_args(argv)
    if not (paths.find_campaign(a.campaign) / "state.md").is_file():
        print(f"No campaign '{a.campaign}'.", file=sys.stderr)
        return 2
    rng = random.Random(a.seed) if a.seed is not None else random.SystemRandom()
    if a.cmd in ("choices", "pick", "play") and not is_on(a.campaign):
        print("Theater is off for this campaign (`theater: on` in state.md → ## Session Flags, `/dne theater on`): "
              "the players choose for their characters.", file=sys.stderr)
        return 2
    try:
        if a.cmd == "choices":
            out = store(a.campaign, a.pc, [{"kind": k, "text": t} for k in KINDS for t in getattr(a, k)])
            print(f"Stored {out['stored']} choices for {a.pc} (beat {out['beat']}). Keep them out of the narration and "
                  "off the display. End your reply here; when the viewer says to go on, run `pick`.")
            print(AFTER_CHOICES)
        elif a.cmd == "pick" and a.ask:
            out = ask(a.campaign, a.ask[0], a.ask[1:], rng)
            print(f"{a.ask[0]} → {out['text']}" + ("  (already rolled this beat: the same answer)" if out.get("again") else ""))
            if out.get("like") and not out.get("again"):
                print(f"Asked earlier this beat with the same options: {out['like']}. If this was that question in other "
                      "words, that answer stands and this roll does not count.")
            print("The dice answered for the character: play it. Do not ask the viewer.")
            if "token" in a.ask[0].casefold() and out["text"].strip().casefold() not in NO:
                print('Spend it now, before you narrate: {"action": "pool", "owner": "<PC>", "id": "tokens", '
                      '"step_up": true}. The check moves one step up and that result is the one you play. If the engine '
                      'refuses (a `position` roll is read at once and cannot be stepped up), the token stays and the result stands.')
        elif a.cmd == "pick":
            if not a.pc:
                raise ValueError("pick needs --pc <name> (or --ask <question> <options…>)")
            data = load(a.campaign)
            age = time.time() - data.get("stored_at", 0)
            if a.seed is None and a.pc in data["pending"] and 0 <= age < PAUSE:
                raise ValueError(f"{a.pc}'s choices were stored {int(age)} seconds ago: the viewer has not read that beat "
                                 "yet. One beat per message: end your reply now, and `pick` when they say to go on.")
            out = pick(a.campaign, a.pc, rng)
            print(f"{a.pc} ({out['kind']}): {out['text']}" + ("  (already rolled this beat: the same answer. A new beat? Store its `choices` first)" if out.get("again") else ""))
            print(AFTER_PICK.format(pc=a.pc))
            if out["kind"] == "flaw":
                print("This one is trouble by nature: it costs something this beat. If no roll with real stakes "
                      "comes of it, the scene makes them pay at once (a cost, a witness, a door closed).")
            asked = [e["beat"] for e in data["log"] if e["type"] == "oracle"]
            if out["beat"] - (asked[-1] if asked else 0) >= QUIET:
                print(f"No oracle question for {out['beat'] - (asked[-1] if asked else 0)} beats. A fact nobody has "
                      "settled goes to `oracle.py ask --question`; if this action is to wait, rest or watch, the "
                      "world's move comes from `oracle.py event`.")
        elif a.cmd == "play":
            out = played(a.campaign, a.pc, a.text)
            print(f"The viewer plays this beat: adjudicate \"[{a.pc}]: {a.text}\" as a player's own action "
                  f"({out['dropped']} stored choices dropped, unrolled). Theater goes on after it: store the next "
                  "choices after your narration.")
        elif a.cmd == "clear":
            out = clear(a.campaign, a.pc)
            print("Dropped, unrolled: " + (", ".join(out["cleared"]) or "nothing was stored") + ".")
        else:
            data = load(a.campaign)
            waiting = ", ".join(f"{pc} ({len(ch)})" for pc, ch in data["pending"].items()) or "none"
            rolls = sum(e["type"] in ("pick", "ask") for e in data["log"])
            oracle = sum(e["type"] == "oracle" for e in data["log"])
            print(f"beat {data['beat']}; choices waiting: {waiting}; rolls on record: {rolls}; oracle answers: {oracle}")
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
