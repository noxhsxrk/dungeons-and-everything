#!/usr/bin/env python3
"""
save_check.py — the /dne save checklist, worked out from the files themselves.

A save touches many files (state.md, the session log, characters, NPCs, the
graph, factions, calendar, world.md). Written as prose, steps get skipped:
relationships especially, because they live in three places. This script
lists every part of the save, marks what was already written this session
(by file time; relationships are never marked, the GM answers them by name) and
names the NPCs who appeared in this session's narration,
so nothing is skipped and "no change" is a decision, not an omission.

Usage:
    save_check.py -c <campaign>            # run at the start and again at the end of /dne save
    save_check.py -c <campaign> --since "2026-11-23 14:00"   # override the session start

Session start = when /dne load (or campaign_init.py) marked this campaign active (runtime marker), else 12 hours ago.
A row ticks on the file time and, where a template could still be standing, on content: the template's own
placeholders never count, and a state.md section the engine's snapshot shows unchanged since the session's first
turn does not tick (the engine rewrites its own block of state.md every turn).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import find_campaign, runtime_dir  # noqa: E402


def _marker(campaign: str | None) -> dict:
    """This campaign's active-campaign marker (written at session start), or {}."""
    try:
        m = json.loads((runtime_dir() / "active-campaign.json").read_text(encoding="utf-8"))
        return m if isinstance(m, dict) and (not campaign or m.get("name") == campaign) else {}
    except (OSError, ValueError):
        return {}


def session_start(since: str | None, campaign: str | None = None) -> float:
    if since:
        # no strptime: it imports the stdlib calendar, which scripts/calendar.py shadows
        m = re.fullmatch(r"\s*(\d{4})-(\d{1,2})-(\d{1,2})[ T](\d{1,2}):(\d{2})\s*", since)
        if not m:
            raise ValueError('--since must look like "2026-11-23 14:00"')
        return datetime(*map(int, m.groups())).timestamp()
    marker = runtime_dir() / "active-campaign.json"
    try:
        named = json.loads(marker.read_text(encoding="utf-8")).get("name")
        if campaign and named and named != campaign:      # another campaign's session: not this one's start
            raise OSError
        return marker.stat().st_mtime
    except (OSError, ValueError, AttributeError):
        return time.time() - 12 * 3600


#: Template text that means a section was never written.
PLACEHOLDERS = ("<Name> —", "<Origin/Race>", "<concept> |", "<Day, Month, Year", "*(none established)*")


def _unwritten(section: str) -> bool:
    return any(p in section for p in PLACEHOLDERS)


def _bare(section: str) -> str:
    """A section without the engine's own block, which it rewrites at every finish."""
    return re.sub(r"<!-- unrolled:world -->.*?<!-- /unrolled:world -->", "", section, flags=re.S)


def _unchanged_since(camp: Path, name: str, title: str, since: float, now: str) -> bool:
    """True when the engine's first snapshot this session holds the same `## title` section: the GM did not write it.
    No snapshot this session (no engine turns) → False; the file time decides alone."""
    snaps = sorted(d for d in (camp / ".snapshots").glob("turn_*") if d.is_dir() and (_mtime(d) or 0) >= since)
    for d in snaps:
        try:
            return _bare(_section((d / "campaign" / name).read_text(encoding="utf-8"), title)) == _bare(_section(now, title))
        except OSError:
            continue
    return False


def _file_unchanged_since(camp: Path, name: str, since: float) -> bool:
    """True when this session's first snapshot holds the same bytes: the file was last written by the load
    (a faction turn, a calendar read), not by the save. No snapshot this session → False; the file time decides."""
    for d in sorted(d for d in (camp / ".snapshots").glob("turn_*") if d.is_dir() and (_mtime(d) or 0) >= since):
        try:
            then, now = (d / "campaign" / name).read_bytes(), (camp / name).read_bytes()
            if name == "graph.json":              # the row asks for edges: a node `npc.py add` made is not one
                return json.loads(then).get("edges") == json.loads(now).get("edges")
            return then == now
        except (OSError, ValueError):
            continue
    return False


def _mtime(p: Path) -> float | None:
    try:
        return p.stat().st_mtime
    except OSError:
        return None


def _section(text: str, title: str) -> str:
    m = re.search(rf"^## {re.escape(title)}[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def session_count(camp: Path) -> int | None:
    """`**Session count:** N` from the state.md header, or None."""
    try:
        m = re.search(r"\*\*Session count:\*\*\s*(\d+)", (camp / "state.md").read_text(encoding="utf-8"))
    except OSError:
        return None
    return int(m.group(1)) if m else None


def logged_sessions(camp: Path) -> set[int]:
    """Session numbers with a `## Session N` entry in session-log.md or session-log-archive.md."""
    found: set[int] = set()
    for name in ("session-log.md", "session-log-archive.md"):
        try:
            text = (camp / name).read_text(encoding="utf-8")
        except OSError:
            continue
        found.update(int(n) for n in re.findall(r"^## Session (\d+)\b", text, re.M))
    return found


def missing_sessions(camp: Path) -> list[int]:
    """Sessions the header counts that have no log entry: what a save that skipped the log leaves behind."""
    count = session_count(camp) or 0
    logged = logged_sessions(camp)
    return [n for n in range(1, count + 1) if n not in logged]


def npc_index(camp: Path) -> list[dict]:
    """NPCs from npcs.md (name, attitude) plus any `**Aliases:**` from npcs-full.md."""
    npcs = []
    try:
        rows = (camp / "npcs.md").read_text(encoding="utf-8").splitlines()
    except OSError:
        rows = []
    header = None
    for line in rows:
        if not line.strip().startswith("|"):
            continue
        cols = [re.sub(r"\*\*|`", "", c).strip() for c in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cols if c):
            continue
        if header is None:
            header = [c.lower() for c in cols]
            continue
        rec = dict(zip(header, cols))
        name = cols[0]
        if name:
            npcs.append({"name": name, "attitude": rec.get("attitude", ""), "aliases": []})
    try:
        full = (camp / "npcs-full.md").read_text(encoding="utf-8")
    except OSError:
        full = ""
    for n in npcs:
        body = _section(full, n["name"])
        m = re.search(r"\*\*(?:Aliases|Also called|ชื่อเรียก)\s*:?\*\*\s*:?\s*(.+)", body)
        if m:
            n["aliases"] = [a.strip() for a in re.split(r"[,/、]", m.group(1)) if a.strip()]
    return npcs


def session_text(camp: Path, since: float = 0.0) -> str:
    """This session's narration: the display's tail and, with the world engine, every turn finished since `since`
    (with no display the tail is the last session's, and the NPCs met today were missed)."""
    try:
        tail = json.loads((camp / "session_tail.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        tail = []
    if (_mtime(camp / "session_tail.json") or 0) < since:
        tail = []                                  # written before this session: those are last session's people
    parts = [str(e.get("text", "")) for e in tail if isinstance(e, dict)]
    if (camp / "world.db").is_file():
        try:
            import world_db
            with world_db.reader(camp.name) as db:
                if db is not None:
                    parts += [r["narration"] or "" for r in db.execute(
                        "SELECT narration FROM turns WHERE wall >= ? ORDER BY seq", (since,)).fetchall()]
        except Exception:
            pass
    return "\n".join(parts)


def appeared(npc: dict, text: str, longer: tuple = ()) -> bool:
    """The narration names this NPC (scene_context.name_at: not a bare substring, so ทอง is not found in ทองเหลือง
    nor เจ้าท่า in a place called หอเจ้าท่า)."""
    import scene_context
    names = [npc["name"], npc["name"].split()[0]] + npc["aliases"]
    low = text.casefold()
    return any(n and len(n) >= 2 and scene_context.name_at(low, n, longer) != -1 for n in names)


def checklist(campaign: str, since: float) -> list[tuple[bool, str]]:
    camp = find_campaign(campaign)
    if not camp.is_dir():
        raise ValueError(f"no campaign folder {camp}")
    done = lambda name: (_mtime(camp / name) or 0) >= since  # noqa: E731
    items: list[tuple[bool, str]] = []
    count = session_count(camp)
    today = datetime.now().strftime("%Y-%m-%d")
    try:
        header_today = f"**Last session:** {today}" in (camp / "state.md").read_text(encoding="utf-8")
    except OSError:
        header_today = False
    opened_at = _marker(campaign).get("session_count")
    if header_today and isinstance(opened_at, int):   # a second session on the same day: today's date is not the bump
        header_today = (count or 0) > opened_at
    items.append((header_today, f"state.md header: on the first save of a session, `**Session count:**` +1 and "
                                f"`**Last session:** {today}`"))
    if count:
        # A header bumped with no `## Session N` entry is how a whole session's events got lost: tick on the entry, not the file time.
        # Before the bump the header still shows last session's number: this session's entry is the next one.
        this = count + 1 if isinstance(opened_at, int) and count == opened_at else count
        items.append((done("session-log.md") and this in logged_sessions(camp),
                      f"session-log.md: a `## Session {this}` entry for this session (Session count is {count}) with "
                      "Recap, Key Events, XP, Loot, Open Threads. Every win, level-up, pact and item that matters "
                      "later also goes to state.md → ## Pinned Facts"))
    else:
        try:
            log = (camp / "session-log.md").read_text(encoding="utf-8")
        except OSError:
            log = ""
        items.append((done("session-log.md") and ("No sessions yet" not in log or bool(logged_sessions(camp))),
                      "session-log.md: this session's entry (events, rolls that changed things, open threads)"))
    state = (camp / "state.md").read_text(encoding="utf-8") if (camp / "state.md").exists() else ""
    braid = bool(re.search(r"\*\*System:\*\*\s*(core|story)\b", state.split("\n## ", 1)[0]))
    situation = _section(state, "Current Situation")
    items.append((done("state.md") and not _unwritten(situation)
                  and not _unchanged_since(camp, "state.md", "Current Situation", since, state)
                  and not _unchanged_since(camp, "state.md", "Recent Events", since, state),   # ticked on the situation alone
                  "state.md: Current Situation (location, time, "
                  + ("harm, stress, tokens and other tracks" if braid else "party HP/resources, Inspiration")
                  + "), Recent Events, Active Quests, Open Threads"))
    flags = _section(state, "Live State Flags")
    text = session_text(camp, since)
    npcs = npc_index(camp)
    try:
        import scene_context
        longer = scene_context._longer(scene_context.entities(campaign))
    except Exception:
        longer = ()
    seen = [n for n in npcs if text and appeared(n, text, longer)]
    others = [n for n in npcs if n not in seen]
    # Never ticked by file time: a touched npcs.md says nothing about whether *these* relationships
    # were written (one edited row used to tick the whole item, and the save skipped the rest).
    now = lambda ns: "; ".join(f"{n['name']} (now: {n['attitude'] or '?'})" for n in ns)  # noqa: E731
    how = (". This row never ticks itself. For each one that changed (toward the party or another NPC, romance "
           "and grudges included): update the Attitude column in npcs.md, `NPC dispositions` in state.md → Live "
           "State Flags, and a graph edge (`campaign_graph.py set-disposition` / add-edge, with --anchor quoting what "
           "the NPC said or did; a PC's claim alone changes nothing). Then name every NPC "
           "here in your save summary with its change, or 'no change'")
    if seen:
        items.append((False, "Relationships for NPCs in this session's narration: " + now(seen) + how))
    if others and not text.strip():               # no display tail and no engine turns this session: nothing to match
        items.append((False, "NPCs (no narration on record this session, so go through all of them; who took part?): "
                      + now(others) + how))
    elif others:
        items.append((False, "Other NPCs (didn't match the narration by name; check if they took part): "
                      + now(others) + how
                      + ". Add `- **Aliases:** <names used in play>` to their npcs-full.md entry so this check finds them"))
    try:
        import npc
        open_records = {**npc.backlog(camp), **{n: ["unfinished"] for n in npc.unfinished(camp)}}
        growing = [n for n, _d, _s in npc.due(campaign)]
        label = "NPC records: every character the story named has a full entry (stats, background, aliases) and has grown with time"
        if open_records or growing:
            label += (" — still open: " + "; ".join(f"{n} ({', '.join(m)})" for n, m in list(open_records.items())[:8])
                      + ("; due to grow: " + ", ".join(growing[:8]) if growing else "")
                      + f". Run `npc.py -c {campaign} check`; add anyone met this session with `npc.py add`")
        items.append((not open_records and not growing, label))
    except Exception:
        pass
    moves = _section(state, "Faction Moves")
    lines = [l for l in _bare(moves).splitlines() if l.strip() and not re.fullmatch(r"\*[^*].*\*", l.strip())]
    items.append((done("state.md") and bool(lines)                # the template's italic lines are not moves
                  and not _unchanged_since(camp, "state.md", "Faction Moves", since, state),
                  "state.md → Faction Moves: one line per active faction, what they did while the party was busy "
                  "(`faction.py turn` lines from the load, plus what the party's acts this session set moving)"))
    items.append((("Faction stances" in flags or "NPC dispositions" in flags)
                  and flags.count("*(none established)*") < 3
                  and not _unchanged_since(camp, "state.md", "Live State Flags", since, state),
                  "state.md → Live State Flags: Cover, Faction stances, NPC dispositions present and current"))
    chars = sorted((camp / "characters").glob("*.md")) if (camp / "characters").is_dir() else []
    for c in chars:
        items.append((done(f"characters/{c.name}"),
                      f"characters/{c.name}: " + ("XP (sheet.py xp), labels, gear, bonds, advances; harm and stress "
                                                  "live in the engine" if braid else
                                                  "HP, XP, slots/resources, inventory, money, conditions, bonds")))
    for name, what in (("calendar.json", "in-world time advanced (`calendar.py advance`)"),
                       ("factions.json", "faction numbers: `faction.py adjust` for what the party did to them"),
                       ("graph.json", "relationship edges opened/closed this session"),
                       ("world.md", "threat stage, faction attitudes, settlement facts that changed")):
        if (camp / name).exists():
            items.append((done(name) and not _file_unchanged_since(camp, name, since), f"{name}: {what}"))
    # as verify_tail.sh judges it: session_tail.json itself, written this session (a fresh session-tail.md ticked
    # the row while the json was still last session's and verify_tail.sh said STALE)
    items.append((done("session_tail.json"),
                  "session tail: `verify_tail.sh` / `write_canonical_tail.py` (SKILL-commands → /dne save)"))
    return items


def main() -> int:
    p = argparse.ArgumentParser(description="Checklist for /dne save.")
    p.add_argument("-c", "--campaign", required=True)
    p.add_argument("--since", help='session start, "YYYY-MM-DD HH:MM" (default: when /dne load ran)')
    args = p.parse_args()
    try:
        since = session_start(args.since, args.campaign)
        items = checklist(args.campaign, since)
    except (OSError, ValueError) as exc:
        print(f"save_check.py: {exc}", file=sys.stderr)
        return 1
    todo = sum(1 for ok, _ in items if not ok)
    print(f"Save checklist for {args.campaign} (session since {datetime.fromtimestamp(since):%Y-%m-%d %H:%M}): "
          f"{len(items) - todo} done, {todo} to do")
    for ok, label in items:
        print(f"{'✓' if ok else '☐'} {label}")
    gaps = missing_sessions(find_campaign(args.campaign))
    if gaps:
        print(f"\n☐ Earlier sessions with no log entry: {', '.join(map(str, gaps))}. Write them now (ask the players what happened).")
    if todo:
        print("\nEvery ☐ must be updated now, or named in your save summary with the reason it didn't change. "
              "/dne end is not finished while the session-log row is ☐.")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
