#!/usr/bin/env python3
"""
economy.py — Deterministic shop, currency, inventory & rest recovery engine.

Inspired by DungeonGPT-JS ("engine referees, LLM narrates") and DiceFrame
ADR-0002 (payer-confirmed offers) + ADR-0012 (authoritative resource recovery).

All gold deductions, purchases, sales, and Short/Long Rest recoveries execute
atomically on `characters/<name>.md` and record an auditable receipt in
`<campaign>/.economy_ledger.json` (which is also covered by turn_snapshot.py).

Usage:
    # Currency adjustment (refuses negative balance)
    python3 economy.py -c <campaign> gold --char <name> --delta -15gp --reason "Bribe guard"

    # Buy / Sell item (atomic gold + inventory update)
    python3 economy.py -c <campaign> buy  --char <name> --item "Healing Potion" --cost 50gp
    python3 economy.py -c <campaign> sell --char <name> --item "Rusty Dagger" --value 1gp

    # Deterministic 5e Rest (short or long)
    python3 economy.py -c <campaign> rest --type long --char all
    python3 economy.py -c <campaign> rest --type short --char <name> --hit-dice 2 --heal 11

    # Inspect ledger
    python3 economy.py -c <campaign> ledger [--limit 10]
"""

import argparse
import json
import os
import pathlib
import re
import sys
from datetime import datetime, timezone

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from paths import find_campaign, find_character_file, campaign_ruleset, campaign_system, norm_key

# Standard D&D 5e coin conversion to copper pieces (cp)
COIN_TO_CP = {"pp": 1000, "gp": 100, "ep": 50, "sp": 10, "cp": 1}


#: World Kit currency unit (abbr) for the campaign being worked on; None = classic gp/sp/cp.
#: 1 world coin = 1 gp mechanically (SKILL-gm.md → World Kit).
_WORLD_UNIT = None


def _use_world_currency(campaign: str) -> None:
    global _WORLD_UNIT
    _WORLD_UNIT = None
    try:
        import worldkit
        kit = worldkit.load(campaign)
    except (ImportError, ValueError):
        return
    cur = (kit or {}).get("currency") or {}
    _WORLD_UNIT = (cur.get("abbr") or cur.get("name") or "").strip() or None


def _units_pattern() -> str:
    units = "pp|gp|ep|sp|cp"
    if _WORLD_UNIT:
        units = re.escape(_WORLD_UNIT.lower()) + "|" + units
    return units


def _display_name(path: pathlib.Path) -> str:
    """The sheet's own name (its H1), so the ledger has one key per character."""
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("# ") and line[2:].strip():
            return line[2:].strip()
    return path.stem


def _find_char_file(campaign: str, char_name: str) -> pathlib.Path:
    _use_world_currency(campaign)
    return find_character_file(campaign, char_name)


def parse_coin_amount(spec: str) -> int:
    """Parse a coin string like '50gp', '-15gp', '2gp 5sp', '100' (defaults to gp) into cp."""
    s = spec.strip().lower()
    if not s:
        raise ValueError("Empty coin amount")
    sign = -1 if s.startswith("-") else 1
    if s[0] in "+-":
        s = s[1:].strip()
    tokens = re.findall(rf"(\d+(?:\.\d+)?)\s*({_units_pattern()})?", s)
    if not tokens:
        raise ValueError(f"Invalid coin amount: {spec!r}")
    total_cp = 0
    for num_s, unit in tokens:
        if not num_s:
            continue
        u = unit or "gp"
        total_cp += round(float(num_s) * COIN_TO_CP.get(u, 100))   # world unit = gp
    return sign * total_cp


def format_cp(total_cp: int) -> str:
    """Format copper pieces into canonical 'Xgp Ysp Zcp' string."""
    sign = "-" if total_cp < 0 else ""
    rem = abs(total_cp)
    if _WORLD_UNIT:
        whole, frac = divmod(rem, 100)
        return f"{sign}{whole}{'.%02d' % frac if frac else ''} {_WORLD_UNIT}"
    gp, rem = divmod(rem, 100)
    sp, cp = divmod(rem, 10)
    return f"{sign}{gp}gp {sp}sp {cp}cp"


def _read_currency_cp(text: str) -> tuple[int, "re.Match | None"]:
    m = re.search(r"(\*\*Currency:\*\*\s*)(.+)", text)
    if not m:
        return 0, None
    raw = m.group(2).strip()
    total_cp = 0
    low = raw.lower()
    for num_s, unit in re.findall(r"(\d+)\s*(pp|gp|ep|sp|cp)\b", low):
        total_cp += int(num_s) * COIN_TO_CP[unit]
    if _WORLD_UNIT and not total_cp:
        # "120 sc", "12.50 sc" or a bare number in a World Kit campaign
        m2 = re.search(rf"(\d+(?:\.\d{{1,2}})?)\s*(?:{re.escape(_WORLD_UNIT.lower())})?", low)
        if m2:
            total_cp = round(float(m2.group(1)) * 100)
    return total_cp, m


def _write_currency_cp(text: str, new_cp: int) -> str:
    formatted = format_cp(new_cp)
    m = re.search(r"(\*\*Currency:\*\*\s*)(.+)", text)
    if m:
        return text[: m.start()] + f"{m.group(1)}{formatted}" + text[m.end() :]
    # Append under Equipment & Inventory if missing
    if "## Equipment & Inventory" in text:
        return text.replace(
            "## Equipment & Inventory",
            f"## Equipment & Inventory\n**Currency:** {formatted}",
            1,
        )
    return text.rstrip() + f"\n\n**Currency:** {formatted}\n"


def _inventory_span(text: str):
    return re.search(r"^## Equipment & Inventory[^\n]*\n(?:(?!^## ).)*", text, re.M | re.S)


def _item_lines(text: str, item: str):
    span = _inventory_span(text)
    if not span:
        return []
    pattern = (r"^[ \t]*[-*][ \t]+(?:(?P<pre>\d+)[ \t]*[×x][ \t]*)?" + re.escape(item.strip())
               + r"(?:[ \t]*\(?[×x][ \t]*(?P<post>\d+)\)?)?(?:[ \t]*\([^)\n]*\))?[ \t]*(?:\n|$)")
    return list(re.finditer(pattern, text[span.start():span.end()], re.M | re.I))


def _add_inventory_item(text: str, item: str, section: str) -> str:
    span = _inventory_span(text)
    marker = f"**{section}:**"
    if span:
        body = span.group()
        matches = _item_lines(text, item)
        count = 1 + sum(int(m.group("pre") or m.group("post") or 1) for m in matches)
        entry = f"- {item}" + (f" ×{count}" if count > 1 else "")
        for m in reversed(matches):
            body = body[:m.start()] + body[m.end():]
        heading = re.search(r"^" + re.escape(marker) + r"[ \t]*$", body, re.M | re.I)
        if heading:
            body = body[:heading.end()] + f"\n{entry}" + body[heading.end():]
        else:
            body = body.rstrip() + f"\n\n{marker}\n{entry}\n\n"
        return text[:span.start()] + body + text[span.end():]
    return text.rstrip() + f"\n\n## Equipment & Inventory\n{marker}\n- {item}\n"


def _inventory_section(campaign: str, item: str) -> str:
    from lookup import lookup_record

    key = norm_key(item)
    if campaign_system(campaign) != "d20":       # Braid gear has no armour/weapon category; the SRD is 5e content
        return "Adventuring Gear"
    for source in ({"campaign": campaign}, {"ruleset": campaign_ruleset(campaign)}):
        record = lookup_record(item, "equipment", **source)
        if not record or key not in (norm_key(record.get("name")), norm_key(record.get("index"))):
            continue
        category = norm_key(record.get("category"))
        if category in ("armor", "armour") or (not category and record.get("ac")):
            return "Armour"
        if category == "weapon" or (not category and record.get("damage")):
            return "Weapons"
        break
    return "Adventuring Gear"


def _remove_inventory_item(text: str, item: str) -> tuple[str, bool]:
    span = _inventory_span(text)
    matches = _item_lines(text, item)
    if not matches:
        return text, False
    m = matches[0]
    count = int(m.group("pre") or m.group("post") or 1)
    replacement = f"- {item} ×{count - 1}\n" if count > 1 else ""
    return text[:span.start() + m.start()] + replacement + text[span.start() + m.end():], True


def _ledger_path(campaign: str) -> pathlib.Path:
    cdir = find_campaign(campaign)
    cdir.mkdir(parents=True, exist_ok=True)
    return cdir / ".economy_ledger.json"


def _append_ledger(campaign: str, entry: dict) -> None:
    lp = _ledger_path(campaign)
    entries = []
    if lp.exists():
        try:
            entries = json.loads(lp.read_text(encoding="utf-8"))
        except Exception:
            entries = []
    entry.setdefault("timestamp", datetime.now(timezone.utc).isoformat())
    entries.append(entry)
    lp.write_text(json.dumps(entries, indent=2, ensure_ascii=False), encoding="utf-8")


def adjust_gold(campaign: str, char_name: str, delta_spec: str, reason: str = "") -> dict:
    cf = _find_char_file(campaign, char_name)
    text = cf.read_text(encoding="utf-8")
    cur_cp, _ = _read_currency_cp(text)
    delta_cp = parse_coin_amount(delta_spec)
    new_cp = cur_cp + delta_cp
    if new_cp < 0:
        raise ValueError(
            f"Insufficient funds for {char_name}: has {format_cp(cur_cp)}, "
            f"attempted delta {format_cp(delta_cp)}"
        )
    cf.write_text(_write_currency_cp(text, new_cp), encoding="utf-8")
    rec = {
        "type": "gold",
        "character": _display_name(cf),
        "before": format_cp(cur_cp),
        "delta": format_cp(delta_cp),
        "after": format_cp(new_cp),
        "reason": reason,
    }
    _append_ledger(campaign, rec)
    return rec


def _kit_rarity(campaign: str, item: str):
    """The World Kit rarity of a bought item, if the kit gives one."""
    try:
        import worldkit
        kit = worldkit.load(campaign)
    except (ValueError, OSError):
        return None
    record = worldkit.find(kit, "equipment", item) if kit else None
    return record.get("rarity") if record else None


def buy_item(campaign: str, char_name: str, item: str, cost_spec: str, force: bool = False) -> dict:
    rarity = _kit_rarity(campaign, item)
    if rarity in ("rare", "unique") and not force:
        raise ValueError(f"'{item}' is {rarity} in this world: it isn't on sale. If the GM decides "
                         "a seller has one, buy it with --force")
    cf = _find_char_file(campaign, char_name)
    text = cf.read_text(encoding="utf-8")
    cur_cp, _ = _read_currency_cp(text)
    cost_cp = abs(parse_coin_amount(cost_spec))
    if cur_cp < cost_cp:
        raise ValueError(
            f"Insufficient funds for {char_name} to buy '{item}': "
            f"has {format_cp(cur_cp)}, needs {format_cp(cost_cp)}"
        )
    new_cp = cur_cp - cost_cp
    text = _write_currency_cp(text, new_cp)
    text = _add_inventory_item(text, item, _inventory_section(campaign, item))
    cf.write_text(text, encoding="utf-8")
    rec = {
        "type": "buy",
        "character": _display_name(cf),
        "item": item,
        "cost": format_cp(cost_cp),
        "before": format_cp(cur_cp),
        "after": format_cp(new_cp),
    }
    _append_ledger(campaign, rec)
    return rec


def sell_item(campaign: str, char_name: str, item: str, value_spec: str) -> dict:
    cf = _find_char_file(campaign, char_name)
    text = cf.read_text(encoding="utf-8")
    new_text, removed = _remove_inventory_item(text, item)
    if not removed:
        raise ValueError(f"Item '{item}' not found in {char_name}'s inventory.")
    cur_cp, _ = _read_currency_cp(new_text)
    val_cp = abs(parse_coin_amount(value_spec))
    new_cp = cur_cp + val_cp
    new_text = _write_currency_cp(new_text, new_cp)
    cf.write_text(new_text, encoding="utf-8")
    rec = {
        "type": "sell",
        "character": _display_name(cf),
        "item": item,
        "value": format_cp(val_cp),
        "before": format_cp(cur_cp),
        "after": format_cp(new_cp),
    }
    _append_ledger(campaign, rec)
    return rec


def _apply_rest_to_sheet(text: str, rest_type: str, hit_dice_spent: int = 0, heal: int = 0, ruleset: str = "2014") -> tuple[str, dict]:
    """Deterministically apply 5e Short or Long Rest to a character sheet markdown."""
    changes = {}

    # Parse HP: **HP:** current / max
    hp_pat = re.compile(r"(\*\*HP:\*\*\s*)(\d+)\s*/\s*(\d+)")
    hp_m = hp_pat.search(text)
    if hp_m:
        cur_hp, max_hp = int(hp_m.group(2)), int(hp_m.group(3))
        if cur_hp == 0:
            # RAW: at 0 HP a creature gets nothing from a rest (no HP, no Hit Dice, no slots).
            return text, {"benefit": "no benefit at 0 HP"}
        hd_now = re.search(r"\*\*Hit Dice:\*\*\s*\d+d\d+\s*\(remaining:\s*(\d+)\)", text)
        if rest_type == "short" and hd_now and hit_dice_spent > int(hd_now.group(1)):
            # Healing comes from the dice spent — no dice left, no healing.
            return text, {"error": f"only {hd_now.group(1)} Hit Dice left; nothing changed"}
        if rest_type == "long":
            new_hp = max_hp
        else:
            new_hp = min(max_hp, cur_hp + max(0, heal))
        if new_hp != cur_hp:
            text = hp_pat.sub(rf"\g<1>{new_hp} / {max_hp}", text, count=1)
            changes["hp"] = f"{cur_hp}->{new_hp}/{max_hp}"

    # Parse Hit Dice: **Hit Dice:** XdY (remaining: R)
    hd_pat = re.compile(r"(\*\*Hit Dice:\*\*\s*)(\d+)(d\d+)\s*\(remaining:\s*(\d+)\)")
    hd_m = hd_pat.search(text)
    if hd_m:
        total_hd, die_s, rem_hd = int(hd_m.group(2)), hd_m.group(3), int(hd_m.group(4))
        if rest_type == "long":
            # 5e rule: regain up to half total hit dice (minimum 1)
            regain = total_hd if ruleset == "2024" else max(1, total_hd // 2)
            new_rem = min(total_hd, rem_hd + regain)
        else:
            spend = max(0, min(rem_hd, hit_dice_spent))
            new_rem = rem_hd - spend
        if new_rem != rem_hd:
            text = hd_pat.sub(rf"\g<1>{total_hd}{die_s} (remaining: {new_rem})", text, count=1)
            changes["hit_dice"] = f"{rem_hd}->{new_rem}/{total_hd}"

    # Long rest restores all spell slots (Used -> 0) and resets death saves
    pact = bool(re.search(r"\*\*Class:\*\*[^\n|]*warlock|^##[^\n]*Pact", text, re.I | re.M))
    if rest_type == "long" or pact:
        def _reset_slot_row(m):
            return f"| {m.group(1)} | {m.group(2)} | 0 |"

        slot_sections = re.compile(r"^##[^\n]*(?:Spell Slots|Pact)[^\n]*\n(?:(?!^## ).)*", re.M | re.S | re.I)
        n_slots = 0
        def reset_section(section):
            nonlocal n_slots
            def reset_row(m):
                nonlocal n_slots
                n_slots += int(m.group(3))          # slots restored, not rows touched
                return _reset_slot_row(m)
            return re.sub(
                r"\|[ \t]*(\d+(?:st|nd|rd|th)[^|\n]*?)[ \t]*\|\s*(\d+)\s*\|\s*([1-9]\d*)\s*\|",
                reset_row, section.group())
        text = slot_sections.sub(reset_section, text)
        if n_slots:
            changes["spell_slots_restored"] = n_slots

    if rest_type == "long":
        tmp = re.search(r"\*\*Temp HP:\*\*\s*(\d+)", text)
        if tmp and int(tmp.group(1)):
            changes["temp_hp"] = f"{tmp.group(1)}->0"
        text = re.sub(r"(\*\*Temp HP:\*\*\s*)\d+", r"\g<1>0", text)
        ds_pat = re.compile(r"(\*\*Death Saves:\*\*\s*)Successes:\s*\d+\s*\|\s*Failures:\s*\d+")
        if ds_pat.search(text):
            text = ds_pat.sub(r"\g<1>Successes: 0 | Failures: 0", text, count=1)

    # Focus Points: a short rest (refocus) restores 1, a long rest all.
    fp = re.search(r"(\*\*Focus Points:\*\*\s*)(\d+)\s*/\s*(\d+)", text)
    if fp:
        cur, top = int(fp.group(2)), int(fp.group(3))
        new = top if rest_type == "long" else min(top, cur + 1)
        if new != cur:
            text = text[:fp.start()] + f"{fp.group(1)}{new} / {top}" + text[fp.end():]
            changes["focus_points"] = f"{cur}->{new}/{top}"

    return text, changes


def apply_rest(
    campaign: str,
    rest_type: str,
    char_name: str = "all",
    hit_dice: int = 0,
    heal: int = 0,
) -> list[dict]:
    cdir = find_campaign(campaign) / "characters"
    if char_name.lower() == "all":
        files = sorted(cdir.glob("*.md"))
    else:
        files = [_find_char_file(campaign, char_name)]
    if not files:
        raise FileNotFoundError(f"No character sheets found in {cdir}")

    results = []
    for cf in files:
        text = cf.read_text(encoding="utf-8")
        new_text, changes = _apply_rest_to_sheet(text, rest_type, hit_dice_spent=hit_dice, heal=heal, ruleset=campaign_ruleset(campaign))
        if "error" in changes:
            raise ValueError(f"{cf.stem}: {changes['error']}")
        if new_text != text:
            cf.write_text(new_text, encoding="utf-8")
        cname = cf.stem
        first_line = text.splitlines()[0] if text.splitlines() else ""
        if first_line.startswith("#"):
            cname = first_line.lstrip("#").strip() or cname
        rec = {"type": f"rest_{rest_type}", "character": cname, "changes": changes}
        _append_ledger(campaign, rec)
        results.append(rec)
    return results


# ── Treat Wounds ───────────────────────────────────────────────────────────

TREAT_DICE = {"critical success": 4, "success": 2, "success at a cost": 2}


def _calendar_minutes(campaign: str):
    """Absolute in-world minutes from calendar.json, or None without a calendar."""
    path = find_campaign(campaign) / "calendar.json"
    try:
        cal = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not cal:
        return None
    year, month, day = int(cal.get("year", 1)), int(cal.get("month", 1)), int(cal.get("day", 1))
    if cal.get("gregorian"):
        days = datetime(year, month, day).toordinal()
    else:
        per_year = max(1, len(cal.get("months") or [])) * int(cal.get("month_length", 30))
        days = year * per_year + (month - 1) * int(cal.get("month_length", 30)) + day - 1
    return days * 1440 + int(cal.get("hour", 0)) * 60 + int(cal.get("minute", 0))


def treat_wounds(campaign: str, char_name: str, total: int, dc: int = 15, natural=None,
                 heal=None, force: bool = False) -> dict:
    """Medicine check outside combat: heal by degree, once per patient per in-world hour."""
    import random
    from dice import degree
    cf = _find_char_file(campaign, char_name)
    text = cf.read_text(encoding="utf-8")
    hp_pat = re.compile(r"(\*\*HP:\*\*\s*)(\d+)\s*/\s*(\d+)")
    hp_m = hp_pat.search(text)
    if not hp_m:
        raise ValueError(f"No **HP:** line on {cf.name}")
    cur, top = int(hp_m.group(2)), int(hp_m.group(3))
    if cur == 0:
        raise ValueError(f"{_display_name(cf)} is at 0 HP: stabilise them first; Treat Wounds needs a living patient")
    now = _calendar_minutes(campaign)
    last_pat = re.compile(r"(\*\*Last Treated:\*\*\s*)(\d+)")
    last = last_pat.search(text)
    if now is not None and last and not force and now - int(last.group(2)) < 60:
        raise ValueError(f"{_display_name(cf)} was treated less than an hour ago (in-world); "
                         "wait an hour or pass --force")
    result = degree(natural or 10, total, dc, "check")
    if result in TREAT_DICE:
        amount = heal if heal is not None else sum(random.randint(1, 8) for _ in range(TREAT_DICE[result]))
    elif result == "critical failure":
        amount = -(heal if heal is not None else random.randint(1, 8))
    else:
        amount = 0
    new = max(0, min(top, cur + amount))
    text = hp_pat.sub(rf"\g<1>{new} / {top}", text, count=1)
    if now is not None:
        if last:
            text = last_pat.sub(rf"\g<1>{now}", text, count=1)
        else:
            line_end = text.find("\n", hp_pat.search(text).end())
            line_end = len(text) if line_end == -1 else line_end
            text = text[:line_end] + f"\n- **Last Treated:** {now}" + text[line_end:]
    cf.write_text(text, encoding="utf-8")
    rec = {"type": "treat_wounds", "character": _display_name(cf), "degree": result,
           "hp": f"{cur}->{new}/{top}", "calendar": now is not None}
    _append_ledger(campaign, rec)
    return rec


# ── Treasure (house curve) ─────────────────────────────────────────────────

# House table, our own numbers: expected wealth (gp = world coin) of ONE character
# at the start of each level 1–20. Smooth and strictly increasing.
WEALTH_BY_LEVEL = [50, 150, 300, 550, 900, 1400, 2100, 3000, 4200, 5800,
                   7800, 10300, 13400, 17200, 21800, 27400, 34200, 42500, 52500, 70000]


def treasure_budget(level: int, party: int = 4, encounters: int = 7) -> dict:
    """Treasure the party should find while at `level` (house curve)."""
    level = max(1, min(20, int(level)))
    here = WEALTH_BY_LEVEL[level - 1]
    nxt = WEALTH_BY_LEVEL[level] if level < 20 else int(here * 1.3)
    per_level_party = (nxt - here) * max(1, party)
    return {"wealth_per_char": here, "per_level_party": per_level_party,
            "per_encounter": max(1, round(per_level_party / max(1, encounters)))}


def main() -> None:
    parser = argparse.ArgumentParser(description="Deterministic D&D economy & rest recovery engine.")
    parser.add_argument("-c", "--campaign", required=True, help="Campaign name")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_gold = sub.add_parser("gold", help="Adjust character currency atomically")
    p_gold.add_argument("--char", required=True)
    p_gold.add_argument("--delta", required=True, help="e.g. -15gp, +25gp, 5sp")
    p_gold.add_argument("--reason", default="")

    p_buy = sub.add_parser("buy", help="Buy an item (atomic gold + inventory)")
    p_buy.add_argument("--char", required=True)
    p_buy.add_argument("--item", required=True)
    p_buy.add_argument("--cost", required=True, help="e.g. 50gp")
    p_buy.add_argument("--force", action="store_true", help="Buy a rare/unique World Kit item anyway")

    p_sell = sub.add_parser("sell", help="Sell an item (atomic inventory + gold)")
    p_sell.add_argument("--char", required=True)
    p_sell.add_argument("--item", required=True)
    p_sell.add_argument("--value", required=True, help="e.g. 5gp")

    p_rest = sub.add_parser("rest", help="Apply deterministic 5e short or long rest")
    p_rest.add_argument("--type", choices=["short", "long"], required=True)
    p_rest.add_argument("--char", default="all", help="Character name or 'all'")
    p_rest.add_argument("--hit-dice", type=int, default=0, help="Hit dice spent (short rest)")
    p_rest.add_argument("--heal", type=int, default=0, help="HP healed from hit dice (short rest)")

    p_tw = sub.add_parser("treat", help="Treat Wounds: Medicine check heals by degree, once per in-world hour")
    p_tw.add_argument("--char", required=True, help="The patient")
    p_tw.add_argument("--total", type=int, required=True, help="Medicine check total")
    p_tw.add_argument("--dc", type=int, default=15)
    p_tw.add_argument("--natural", type=int, help="The natural d20 (20/1 shift the outcome)")
    p_tw.add_argument("--heal", type=int, help="Use this amount instead of rolling the d8s")
    p_tw.add_argument("--force", action="store_true", help="Skip the once-per-hour check")

    p_tr = sub.add_parser("treasure", help="House treasure budget for a level")
    p_tr.add_argument("--level", type=int, required=True)
    p_tr.add_argument("--party", type=int, default=4)
    p_tr.add_argument("--encounters", type=int, default=7, help="Encounters expected this level")

    p_led = sub.add_parser("ledger", help="Show recent economy & rest ledger entries")
    p_led.add_argument("--limit", type=int, default=15)

    args = parser.parse_args()
    if args.cmd in ("rest", "treat", "treasure"):
        from paths import refuse_unless_d20
        refuse_unless_d20(["-c", args.campaign], f"economy.py {args.cmd}")
    if args.cmd == "rest" and args.char.lower() == "all" and any(
        a.split("=", 1)[0] in ("--heal", "--hit-dice") for a in sys.argv[1:]
    ):
        parser.error("--heal and --hit-dice are per character; cannot use --char all")
    try:
        if args.cmd == "gold":
            rec = adjust_gold(args.campaign, args.char, args.delta, args.reason)
            print(f"{rec['character']}: {rec['before']} → {rec['after']} ({rec['delta']})"
                  + (f" — {rec['reason']}" if rec["reason"] else ""))
        elif args.cmd == "buy":
            rec = buy_item(args.campaign, args.char, args.item, args.cost, args.force)
            print(f"{rec['character']} bought '{rec['item']}' for {rec['cost']} (balance: {rec['after']})")
        elif args.cmd == "sell":
            rec = sell_item(args.campaign, args.char, args.item, args.value)
            print(f"{rec['character']} sold '{rec['item']}' for {rec['value']} (balance: {rec['after']})")
        elif args.cmd == "rest":
            results = apply_rest(args.campaign, args.type, args.char, args.hit_dice, args.heal)
            for r in results:
                ch = ", ".join(f"{k}={v}" for k, v in r["changes"].items()) or "already full"
                print(f"[{args.type.upper()} REST] {r['character']}: {ch}")
            if (find_campaign(args.campaign) / "calendar.json").exists():
                print(f"  Clock not moved (this writes the sheets only): now run "
                      f"`calendar.py -c {args.campaign} rest {args.type}`.")
        elif args.cmd == "treat":
            rec = treat_wounds(args.campaign, args.char, args.total, args.dc, args.natural, args.heal, args.force)
            print(f"[TREAT WOUNDS] {rec['character']}: {rec['degree']} — HP {rec['hp']}")
            if rec["degree"] == "success at a cost":
                print("  Cost: it takes an extra hour or uses extra supplies — the GM names which.")
            if not rec["calendar"]:
                print("  (no calendar: the once-per-hour limit is not checked)")
        elif args.cmd == "treasure":
            _use_world_currency(args.campaign)
            b = treasure_budget(args.level, args.party, args.encounters)
            money = lambda gp: format_cp(gp * 100)
            print(f"Treasure (house table) — level {args.level}, party of {args.party}:")
            print(f"  Typical wealth per character: {money(b['wealth_per_char'])}")
            print(f"  Party treasure this level:    {money(b['per_level_party'])}")
            print(f"  Per encounter (~{args.encounters}/level): {money(b['per_encounter'])}")
        elif args.cmd == "ledger":
            lp = _ledger_path(args.campaign)
            if not lp.exists():
                print("No ledger entries yet.")
                return
            entries = json.loads(lp.read_text(encoding="utf-8"))
            for e in entries[-args.limit :]:
                print(json.dumps(e, ensure_ascii=False))
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
