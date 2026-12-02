# Dungeons & Everything — Scripts Reference

Full syntax for all Python helper scripts. Read it by section, never whole: before a script's first use this session, read its section (`grep -n '^## '` lists them).

> **Path note:** All helper scripts are located in `${CLAUDE_SKILL_DIR}/scripts/` and can be invoked directly with the absolute commands shown below.

---

## Dice Script — `scripts/dice.py`

**MANDATORY.** Every die roll in play — player checks, NPC attacks, saves, damage, ability score gen, anything — must be produced by invoking this script via Bash. **Never sample dice mentally or with inline `random` calls.** The script routes rolls through a local physical-dice server that may surface them on the player's phone for them to cast; rolling in your head bypasses that and breaks the ritual. If the server isn't running the script falls back to local random — so there is no scenario where the script should be skipped.

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/dice.py d20+5
python3 ${CLAUDE_SKILL_DIR}/scripts/dice.py 2d6+3
python3 ${CLAUDE_SKILL_DIR}/scripts/dice.py 4d6kh3        # ability score roll
python3 ${CLAUDE_SKILL_DIR}/scripts/dice.py d20 adv       # advantage
python3 ${CLAUDE_SKILL_DIR}/scripts/dice.py d20+3 dis     # disadvantage + modifier
python3 ${CLAUDE_SKILL_DIR}/scripts/dice.py d20 --silent  # returns integer only

# Always pass --label so the phone HUD shows what the roll is for:
python3 ${CLAUDE_SKILL_DIR}/scripts/dice.py d20+4 --label "Perception check"
python3 ${CLAUDE_SKILL_DIR}/scripts/dice.py d20+6 adv --label "Attack — Goblin Boss vs Piper"
python3 ${CLAUDE_SKILL_DIR}/scripts/dice.py 2d8+3 --label "Greataxe damage"

# Player rolls — pass --player <pc-name> to route to that player's phone tab:
python3 ${CLAUDE_SKILL_DIR}/scripts/dice.py d20+4 --label "Perception" --player piper
python3 ${CLAUDE_SKILL_DIR}/scripts/dice.py d20+6 adv --label "Attack" --player piper
# NPC / monster / DM-side rolls — omit --player (routes to the DM channel,
# which auto-rolls server-side if the DM has no tab open).
python3 ${CLAUDE_SKILL_DIR}/scripts/dice.py d20+5 --label "Goblin attack"
```

**Routing rule:** if the roll is **for a player character**, pass `--player <pc-name>` (lowercase, matches whatever name the player used in the URL). If the roll is for an NPC/monster/anything the DM resolves, omit `--player` so it doesn't ring the players' phones.

**Etiquette rule (important):** when invoking with `--player`, the player is not staring at their phone — they're listening to you narrate. **Always prompt them out loud before invoking**, so they pick up the phone. Pattern:

> *"Piper — make a Perception check. Cast it."*

Then run the command. The Bash call will block while the player picks up the phone, sees the prompt, and casts; the result returns to you afterward. Without the verbal prompt the player won't know to look, and the call will sit waiting for ~3 minutes before timing out into an auto-roll.

**Say what a d20 is for.** `--vs check|save|attack|death` decides how a natural 20 or 1 is labelled: only `--vs attack` prints CRITICAL HIT / FUMBLE (and only those lines fire the display's crit flash); `--vs death` reports regaining 1 HP on a 20 and two failures on a 1; a check or save just notes the natural roll. Without `--vs` nothing is called a crit. `--dc N` appends `→ PASS` / `→ FAIL` by arithmetic (for an attack, N is the target's AC; a nat 20 hits and a nat 1 misses). `--effects <entity> -c <campaign>` adds the modifiers `tracker.py` holds for that entity on that kind of roll — Bless's +1d4 on an attack or save — and needs `--vs`:

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/dice.py d20+5 --vs save --dc 14 --label "DEX save vs Fireball"
python3 ${CLAUDE_SKILL_DIR}/scripts/dice.py d20+6 --vs attack --dc 15 --effects "Piper" -c $CAMP
```

If output contains `[auto]` the target's phone wasn't connected and the server rolled itself — no action needed, just narrate the result.

To force-skip the physical roller (e.g. high-volume NPC rolls you don't want to surface): `--auto` flag, or `DNE_DICE_PHYSICAL=0 python3 ...`.

---

## Ability Scores Script — `scripts/ability-scores.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/ability-scores.py roll
python3 ${CLAUDE_SKILL_DIR}/scripts/ability-scores.py pointbuy
python3 ${CLAUDE_SKILL_DIR}/scripts/ability-scores.py pointbuy --check STR=15 DEX=10 CON=15 INT=8 WIS=11 CHA=12
python3 ${CLAUDE_SKILL_DIR}/scripts/ability-scores.py modifiers STR=15 DEX=10 CON=15 INT=8 WIS=11 CHA=12
```
Roll mode: generates 3 arrays (4d6kh3 × 6 each). Point buy mode: prints cost table; `--check` validates against the 27-point budget.

---

## XP Script — `scripts/xp.py`
Awards XP for combat and qualifying non-combat encounters. Reads character files from the campaign directory, updates XP, and pushes to the display sidebar. All tables (difficulty thresholds, CR→XP, monster multipliers, level advancement) are codified in the script — the DM only decides the difficulty tier or provides a monster list.

```bash
# Preview — no files modified:
python3 ${CLAUDE_SKILL_DIR}/scripts/xp.py calc -c <campaign> --level 3 --players 2 --difficulty hard --type combat
python3 ${CLAUDE_SKILL_DIR}/scripts/xp.py calc -c <campaign> --level 3 --players 2 --monsters "goblin:1/4:3,hobgoblin:1:1"
# (-c reads the campaign's ruleset; without it, or --ruleset 2014|2024, the preview uses 2014)

# Award after a combat encounter — difficulty-rated (use when full monster list is unavailable):
python3 ${CLAUDE_SKILL_DIR}/scripts/xp.py award \
  --campaign <name> --characters "Max of Thraxx,Ethros the 19th" --difficulty hard --type combat

# Award after a combat encounter — exact CR calculation (preferred for standard combats):
python3 ${CLAUDE_SKILL_DIR}/scripts/xp.py award \
  --campaign <name> --characters "Max of Thraxx,Ethros the 19th" \
  --monsters "goblin:1/4:3,hobgoblin:1:1" --event alley-ambush --note "Ambush in the alley"

# Award for a qualifying non-combat encounter:
python3 ${CLAUDE_SKILL_DIR}/scripts/xp.py award \
  --campaign <name> --characters "Max of Thraxx,Ethros the 19th" --difficulty medium --type noncombat \
  --note "guild informant interrogation"
# One award per encounter: --event <id> names it, and a repeat of the same id is skipped for everyone already
# paid (the engine's `reward` action shares the ids). Without --event nothing is guarded. --again pays a real repeat.
```

**Difficulty tiers:** 2014 `easy` `medium` `hard` `deadly`; 2024 `low` `moderate` `high` (`easy`/`medium`/`hard` are accepted and mapped; `deadly` becomes `high` with a note)
**Encounter types:** `combat` `noncombat` (both use the same difficulty threshold table)
**Monster CR formats:** `1/4`, `0.25`, `1/2`, `0.5`, `1/8`, `0.125`, or integer (`1`, `5`, `10`)
**Monster count:** omit for 1 (e.g. `"dragon:10"`); explicit for groups (e.g. `"goblin:1/4:3"`)
**Monster multiplier** (applied automatically): ×1 (1), ×1.5 (2), ×2 (3–6), ×2.5 (7–10), ×3 (11–14), ×4 (15+) — rates difficulty only (each PC is awarded raw monster XP ÷ party size). Parties of fewer than 3 use the next step up, 6+ the next step down (DMG). **2024 has no multiplier** — the per-character budget is a ceiling.

`award` updates the character file XP field, flags LEVEL UP PENDING if a threshold is crossed, and pushes XP to the display via `push_stats.py`. The `--note` label is printed and kept with the award in `xp-ledger.jsonl`.

---

## Combat Script — `scripts/combat.py`
```bash
# Roll initiative and print tracker
python3 ${CLAUDE_SKILL_DIR}/scripts/combat.py init '<JSON>'
# JSON: [{"name":"Flerb","dex_mod":0,"hp":12,"ac":16,"type":"pc"}, ...]
#   optional per entry: "roll": 14 (a player's own d20, roll_mode: players), "init_bonus": 2 (Alert etc.),
#   "max_hp": 24 (when current hp is below max)

# Reprint tracker from saved state
python3 ${CLAUDE_SKILL_DIR}/scripts/combat.py tracker '<JSON>' <round_num>

# Resolve a single attack
python3 ${CLAUDE_SKILL_DIR}/scripts/combat.py attack --atk 4 --ac 15 --dmg 2d6+2

# A player's own d20 (roll_mode: players); advantage/disadvantage takes both naturals; Champion crits on 19+
python3 ${CLAUDE_SKILL_DIR}/scripts/combat.py attack --atk 6 --ac 14 --dmg "1d10+4 piercing" --roll 17
python3 ${CLAUDE_SKILL_DIR}/scripts/combat.py attack --atk 6 --ac 14 --dmg 1d8+4 --roll 4,17 --adv --crit-range 19
# A natural roll inside the crit range is a critical hit and always hits (Sage Advice ruling), like a natural 20
# --dmg: dice/number terms joined by + or - (e.g. 1d6+5+1d4), optionally followed by a damage type word

# Target paralyzed or unconscious and within 5 ft: any hit is a critical hit
python3 ${CLAUDE_SKILL_DIR}/scripts/combat.py attack --atk 4 --ac 15 --dmg 2d6+2 --crit

# Add the attacker's tracked modifiers (Bless +1d4 to the attack roll)
python3 ${CLAUDE_SKILL_DIR}/scripts/combat.py attack --atk 4 --ac 15 --dmg 2d6+2 --effects "Flerb" -c $CAMP

# 2024 Topple: DC = 8 + attacker's ability mod + proficiency; the save uses the TARGET's CON save
python3 ${CLAUDE_SKILL_DIR}/scripts/combat.py attack --atk 5 --ac 13 --dmg 1d8+3 \
    --mastery topple --ability-mod 3 --prof 2 --target-con-save 1
```
`init` outputs `STATE_JSON:` line — store in `state.md` under `## Active Combat` between turns.

---

## World Kit Script — `scripts/worldkit.py`
```bash
# Validate a campaign's worldkit.json (or a path) — exit 0 "OK: …" (+ "warning: …" lines for
# step-7 counts / missing subclasses / currency), exit 1 + one error per line
python3 ${CLAUDE_SKILL_DIR}/scripts/worldkit.py validate <campaign | path/to/worldkit.json>

# Readable tour: origins + bonuses, classes → chassis + specialisations, backgrounds, powers per class,
# gear, threats by CR with role and biomes, lexicon, currency
python3 ${CLAUDE_SKILL_DIR}/scripts/worldkit.py show <campaign>
```
Every rules script below that takes `-c/--campaign` reads the campaign's `worldkit.json` ahead of the SRD:
`lookup.py --campaign <c>` (categories the kit defines replace the SRD unless `_meta.srd_fallback: true`; extra aliases `origin`, `class`, `background`, `power`/`protocol`), `character.py calc|levelup -c <c>` (world origins, classes via `chassis`, backgrounds, armor, renamed skills), `encounter_gen.py -c <c> --biome <world biome>` (only kit monsters; biome is free-form, matched against each monster's `biomes` — an unknown biome exits 2 and lists the kit's biomes). `lookup.py` exits 1 on "No match".

---

## Character Script — `scripts/character.py`
```bash
# Full stat block from raw scores
python3 ${CLAUDE_SKILL_DIR}/scripts/character.py calc --class fighter --level 1 \
    STR=15 DEX=10 CON=15 INT=9 WIS=11 CHA=14 \
    --proficient STR CON Athletics Intimidation Perception Survival

# 2024 rules: the background's ability increase (+2/+1 or +1/+1/+1 among its three abilities)
python3 ${CLAUDE_SKILL_DIR}/scripts/character.py calc --class fighter --level 1 \
    --background soldier --background-asi STR=2,CON=1 STR=15 DEX=13 CON=14 INT=8 WIS=12 CHA=10

# Armor Class from the SRD armor record (+ shield, + Defense fighting style; --armor none for unarmored)
python3 ${CLAUDE_SKILL_DIR}/scripts/character.py calc --class fighter ... --armor chain-mail --shield --fighting-style defense

# Rogue/bard expertise doubles proficiency; calc also prints Passive Perception and, for casters,
# spellcasting ability, save DC, spell attack and slots
python3 ${CLAUDE_SKILL_DIR}/scripts/character.py calc --class rogue ... --proficient Stealth Perception --expertise Stealth

# Hit Dice with the player's own rolls (one per die)
python3 ${CLAUDE_SKILL_DIR}/scripts/character.py hitdie --die d8 --con-mod 2 --hp 5 --max-hp 20 --remaining 3 --count 2 --roll 6,3

# Level-up HP and bonus calculation, plus the choices the level owes
# (ASI, subclass, invocations, pact boon, fighting style, retroactive CON HP)
python3 ${CLAUDE_SKILL_DIR}/scripts/character.py levelup --class fighter --from 1 --hp-roll 7 --con-mod 2 \
    [--con-mod-before 1] [--subclass champion] [--ruleset 2014|2024]

# World Kit campaign: origins, classes (→ chassis), backgrounds, armor and skill names come from worldkit.json
python3 ${CLAUDE_SKILL_DIR}/scripts/character.py calc -c <campaign> --class Soldier --race Tunnel-Born \
    --armor scrap-plate STR=15 DEX=13 CON=14 INT=8 WIS=12 CHA=10
python3 ${CLAUDE_SKILL_DIR}/scripts/character.py levelup -c <campaign> --class Infiltrator --from 2 --con-mod 2

# Short rest: spend Hit Dice (refuses at 0 HP or with none left)
python3 ${CLAUDE_SKILL_DIR}/scripts/character.py hitdie --die d10 --con-mod 2 --hp 9 --max-hp 20 --remaining 3 --count 2 -c $CAMP

# Long rest: what it restores (nothing for a character at 0 HP)
python3 ${CLAUDE_SKILL_DIR}/scripts/character.py rest long --level 5 --hd-remaining 1 --hp 9 --max-hp 38 --exhaustion 1 -c $CAMP

# XP tracking
python3 ${CLAUDE_SKILL_DIR}/scripts/character.py xp --level 1 --gained 150
```

---

## Theater dice — `scripts/theater.py`

For Theater mode (`theater: on`, SKILL-gm.md → Theater Mode): the GM lists what a PC might do, the dice choose.

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/theater.py -c $CAMP choices --pc "Mira" --drive "…" --flaw "…" --bond "…" --careful "…"   # after each beat's narration; `--other "…"` adds more
python3 ${CLAUDE_SKILL_DIR}/scripts/theater.py -c $CAMP pick --pc "Mira"                       # the viewer said "next": her action this beat
python3 ${CLAUDE_SKILL_DIR}/scripts/theater.py -c $CAMP pick --ask "the bridge is out" "go on by the ford" "turn back"   # a question the rules would put to a player
python3 ${CLAUDE_SKILL_DIR}/scripts/theater.py -c $CAMP play --pc "Mira" "<the viewer's text after play:>"   # the viewer plays this beat
python3 ${CLAUDE_SKILL_DIR}/scripts/theater.py -c $CAMP clear [--pc "Mira"]      # drop stored choices unrolled (`/dne theater off`, a PC who left the scene)
python3 ${CLAUDE_SKILL_DIR}/scripts/theater.py -c $CAMP status
```

`choices` needs three or more, one of them `--flaw`, and waits until every PC with stored choices has acted this beat. `choices`, `pick` and `play` refuse while `theater` is off. `oracle.py ask … --question "…"` adds its answer to the same record. With the world engine off, the first `pick` of a beat takes the undo point. Each list and each roll is logged in the campaign's `theater.json`, and a roll is made once (asking again in the same beat returns the same answer). `/dne undo` drops the undone beat's rolls and puts its choices back unrolled. Odds are even; a flaw counts twice while that PC's Braid `stress` track is at half or more. `pick` refuses choices stored less than ten seconds ago (a second beat in a reply the viewer has not read), says when no oracle question has been asked for three beats, and after a token question answered yes prints the `step_up` action to send.

---

## Save checklist — `scripts/save_check.py`

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/save_check.py -c $CAMP     # at the start and the end of /dne save and /dne end
```
✓ = written this session (file time after /dne load), ☐ = still to do or to justify. Lists the NPCs found in
this session's narration by name, first name or their npcs-full.md `**Aliases:**`.

## World version — `scripts/campaign_version.py`

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/campaign_version.py -c $CAMP stamp            # /dne new: record the engine version
python3 ${CLAUDE_SKILL_DIR}/scripts/campaign_version.py -c $CAMP check            # /dne load: up to date, or UPDATE AVAILABLE + what's new
python3 ${CLAUDE_SKILL_DIR}/scripts/campaign_version.py -c $CAMP audit            # checklist to bring the whole world up to the engine
python3 ${CLAUDE_SKILL_DIR}/scripts/campaign_version.py -c $CAMP mark [--declined] # after updating (or the players said no)
```
Stored in `<campaign>/dne-version.json` (created_with, world_version, declined, history). Procedure: SKILL-commands.md → "Update a world to the engine version".

## Table Rules Scripts — optional layers (`SKILL-table-rules.md`)

```bash
S=${CLAUDE_SKILL_DIR}/scripts
# Degree of success: --dc on a check or save prints PASS/FAIL plus
#   critical success · success · success at a cost (1–4 short) · failure · critical failure
python3 $S/dice.py d20+5 --vs check --dc 15

# Monster numbers by CR (from the SRD), before writing a World Kit monster
python3 $S/worldkit.py monster-stats --cr 3

# Reaction roll for an NPC met for the first time (2d6 + CHA mod + status difference)
python3 $S/reaction.py -c $CAMP --cha-mod 2 --status-diff -1 --npc "Vell" --apply

# Victory Points: chases, heists, persuading a council
python3 $S/subsystem.py -c $CAMP start "Rooftop chase" --goal 6 --limit 5
python3 $S/subsystem.py -c $CAMP check "Rooftop chase" --total 17 --dc 15
python3 $S/subsystem.py -c $CAMP status
python3 $S/subsystem.py -c $CAMP end "Rooftop chase"

# Treat Wounds (Medicine DC 15, once per patient per in-world hour) and the treasure budget
python3 $S/economy.py -c $CAMP treat --char "Mira" --total 18
python3 $S/economy.py -c $CAMP treasure --level 4 --party 4

# Hero Points (hero_points: on) and Focus Points
python3 $S/character.py hero reset|award|use|recover --char "Mira" -c $CAMP
python3 $S/character.py focus reset --max 2 --char "Mira" -c $CAMP    # then: use | refocus

# Valued conditions: a number that comes off d20 rolls and fades each turn
python3 $S/tracker.py -c $CAMP condition add "Mira" static 2 --decay --penalty check,save

# Faction turns (one per in-world week; safe at every /dne load: it says when none is due)
python3 $S/faction.py -c $CAMP add "Jade Guild" --force 2 --wealth 4 --influence 3 \
    --goal "Take the Khlong Toei docks" --clock 6 --goal-stat wealth --rivals "Iron Syndicate"
python3 $S/faction.py -c $CAMP turn                      # prints lines for ## Faction Moves
python3 $S/faction.py -c $CAMP adjust "Jade Guild" --stability -2 --progress -1   # the party's doing
python3 $S/faction.py -c $CAMP set "Jade Guild" --goal "…" --clock 4 --goal-stat influence
python3 $S/faction.py -c $CAMP act "Iron Syndicate" attack --target "Jade Guild"
python3 $S/faction.py -c $CAMP status

# Morale and Instinct for enemies (World Kit monsters may carry morale / instinct / instincts)
python3 $S/tracker.py -c $CAMP enemy set "Scav Raider" --kit "Scav Raider"      # or --morale-score 7 --instinct 4
python3 $S/tracker.py -c $CAMP enemy morale "Scav Raider" [--mod 1]             # 2d6 above morale = BREAKS
python3 $S/tracker.py -c $CAMP enemy instinct "Scav Raider"                     # d10 ≤ instinct = acts on instinct

# Place tags: a ready seed for a town, district, ruin or court (World Kit place_tags first)
python3 $S/tags.py -c $CAMP roll [--n 2] [--all]
python3 $S/tags.py -c $CAMP list | show "Old Debt"
```

Buying a World Kit item marked `rare` or `unique` needs `economy.py buy … --force` (the GM decided it's available). `economy.py rest` restores 1 Focus Point on a short rest and all on a long rest.

## Stats Display Script — `display/push_stats.py`
Pushes character and combat stats to the sidebar. Players merged by name; partial updates work.

```bash
# Full stats push (on /dne load — use --replace-players to clear stale characters):
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --replace-players --json '{
  "players": [{
    "name": "Flerb", "race": "Tiefling", "class": "Fighter", "level": 1, "background": "Soldier",
    "hp": {"current": 12, "max": 12, "temp": 0},
    "xp": {"current": 220, "next": 300},
    "ac": 16, "initiative": "+0", "speed": 30,
    "hit_dice": {"remaining": 1, "max": 1, "die": "d10"},
    "second_wind": true,
    "ability_scores": {
      "str": {"score": 15, "mod": "+2"}, "dex": {"score": 10, "mod": "+0"},
      "con": {"score": 15, "mod": "+2"}, "int": {"score": 9, "mod": "-1"},
      "wis": {"score": 11, "mod": "+0"}, "cha": {"score": 14, "mod": "+2"}
    },
    "sheet": {
      "attacks": [
        {"name": "Longsword", "bonus": "+4", "damage": "1d8+2", "type": "Slashing", "notes": "Versatile (1d10)"},
        {"name": "Handaxe",   "bonus": "+4", "damage": "1d6+2", "type": "Slashing", "notes": "Thrown 20/60 ft"}
      ],
      "spells": null,
      "features": [
        {"name": "Second Wind",  "text": "Bonus action: regain 1d10+level HP. Recharges on short/long rest."},
        {"name": "Action Surge", "text": "Once per rest: take an additional action on your turn."}
      ],
      "inventory": ["Longsword", "Handaxe ×2", "Chain Mail", "Shield", "Explorer'\''s Pack", "15 gp"]
    }
  }]
}'

# sheet sub-keys: attacks, spells ({slots, save_dc, attack_bonus, cantrips, prepared} or null),
# features ([{name, text}]), inventory ([strings])
# sheet is optional — omit if you only need the stats sidebar without the full sheet modal

# Partial updates (use whenever values change mid-session):
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --player Flerb --hp 7 12
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --player Flerb --xp 220 300
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --player Flerb --second-wind false

# Temp HP (Symbiotic Entity, Aid, etc.):
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --player Flerb --temp-hp 8   # set
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --player Flerb --temp-hp 0   # clear

# Hit dice (short rest):
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --player Flerb --hit-dice-use          # spend one
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --player Flerb --hit-dice-restore 2    # restore N

# Conditions — full replace:
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --player Flerb --conditions "Poisoned,Frightened"
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --player Flerb --conditions ""          # clear all

# Conditions — granular (preferred mid-session):
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --player Flerb --conditions-add "Poisoned"
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --player Flerb --conditions-remove "Poisoned"

# Concentration:
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --player Flerb --concentrate "Bless"
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --player Flerb --concentrate ""        # clear

# Spell slots — full replace (on /dne load):
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --player Flerb \
  --spell-slots '{"1":{"used":1,"max":4},"2":{"used":0,"max":2}}'

# Spell slots — granular (preferred mid-session):
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --player Flerb --slot-use 1      # expend one 1st-level slot
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --player Flerb --slot-restore 2  # restore one 2nd-level slot

# Inventory — granular (preferred to full --sheet rewrite):
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --player Flerb --inventory-add "Iron key"
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --player Flerb --inventory-remove "Folded paper"

# Faction standings (party-wide — REQUIRED at /dne load to show faction panel):
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py \
  --factions '[{"name":"Pale Court","standing":"Allied"},{"name":"Watch","standing":"Neutral"}]'
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --factions '[]'   # clear all

# Combat turn order (on /dne combat start):
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --turn-order \
  '{"order":["Goblin 1","Flerb","Goblin 2"],"current":"Goblin 1","round":1}'

# Advance turn pointer:
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --turn-current "Flerb"

# New round:
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --turn-current "Goblin 1" --turn-round 2

# Combat ended:
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --turn-clear

# World time clock:
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --world-time \
  '{"date":"19 Ashveil 1312 AR","day_name":"Moonday","time":"morning","season":"Long Hollow","weather":"calm"}'

# Clear display (use push_stats.py, NOT curl — raw curl lacks the auth token in LAN mode):
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --clear

# Autorun cycle countdown (shown in party input panel):
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --autorun-waiting true --autorun-cycle 60
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --autorun-waiting false   # hide after turn resolves

# N-player threshold — auto-fire when N players (not all) are ready:
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --autorun-threshold 2   # fire when 2 ready
python3 ${CLAUDE_SKILL_DIR}/display/push_stats.py --autorun-threshold 0   # reset to player count
```

**Player input queue — `display/check_input.py`:**
```bash
# Called at the start of each turn BEFORE processing the player's message.
# Drains any actions queued from the display companion (e.g. iPad) and prints them.
# Output: "[Max of Thraxx]: I draw my rapier" — empty if nothing queued. Clears the display indicator.
python3 ${CLAUDE_SKILL_DIR}/display/check_input.py
```

If `check_input.py` returns output, prepend it to the player's terminal input when forming the turn:
- Only queued input: treat as the full player action this turn
- Queued input + terminal input: merge as `[Character]: <queued>\n[Character]: <terminal>`
- Empty queue: proceed as normal (use only terminal input)

---

**When to push stats:**
- `/dne load` → `--replace-players --json` (full stats) + `--spell-slots` + `--world-time` + `--factions`
- HP change → `--player NAME --hp <current> <max>`
- Temp HP gained/lost → `--player NAME --temp-hp N` (0 to clear)
- XP awarded → `--player NAME --xp <current> <next>`
- Second Wind used/recovered → `--player NAME --second-wind false/true`
- Hit die spent → `--player NAME --hit-dice-use`; restored → `--hit-dice-restore N`
- Spell slot used → `--player NAME --slot-use <level>`; restored → `--slot-restore <level>`
- Condition gained → `--player NAME --conditions-add "Name"`; removed → `--conditions-remove "Name"`
- Concentration started → `--player NAME --concentrate "Spell"`; ended → `--concentrate ""`
- Item picked up → `--player NAME --inventory-add "Item"`; dropped/used → `--inventory-remove "Item"`
- Timed effect starts → `--effect-start "NAME:SPELL:DURATION[:conc]"` bundled with narration send
- Timed effect ends → `--effect-end "NAME:SPELL"` bundled with narration send
- Faction standing changes → `--factions '[...]'` (full replace)
- Combat start → `--turn-order`; each turn → `--turn-current`; end → `--turn-clear`
- Level up → push updated full stats
- Long rest → restore HP, hit dice, spell slots, second wind; push `--world-time` with updated time
- Any rest or time advance → push `--world-time`

**Keep the clock honest.** The world clock is continuity, not decoration. Narrate consistently with the time you last pushed, and advance it *deliberately* when an action costs time — a brief exchange is a few minutes, a search or a shopping trip is longer, a rest or a journey longer still. Never let the time of day drift on its own or silently reset between scenes. If the clock and the fiction ever disagree, reconcile it to the truth with a fresh `--world-time` push rather than compounding the error; setting it *backward* to the correct time is fine and undoes nothing. Timed effects in `tracker.py` run on in-game time, never the wall clock: they move when a turn ticks, when `tracker.py effect advance <time>` runs, and when `calendar.py advance` or `rest` moves the date — so advance the calendar for a journey or a rest and the effects follow.

---

## Tracker Script — `scripts/tracker.py`
Tracks conditions, concentration, timed effects, and death saves. State persists at `${DNE_CAMPAIGN_ROOT:-$HOME/.dne}/campaigns/<name>/tracker.json`.

```bash
CAMP=my-campaign

# Timed effects — duration: 10r (rounds), 60m (minutes), 8h (hours), indef
# Append 'conc' to mark as concentration (auto-sets concentration field)
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP effect start "Max of Thraxx" "Web" 10r conc
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP effect start "Ethros the 19th" "Disguise Self" 1h
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP effect start "Ethros the 19th" "Hunter's Mark" indef
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP effect end   "Max of Thraxx" "Web"   # narrative end (broken/dispelled)
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP effect tick  "Max of Thraxx"         # call on actor's turn — decrements rounds, prints expiry
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP effect advance 90m                     # in-game time passes (90 / 90m / 8h / 10r) for everyone

# Typed modifier: Bless adds +1d4 to attacks and saves; dice.py / combat.py --effects apply it
# A concentration spell on someone else names its caster with --caster (one line per target): the caster
# concentrates, and when that ends (break, a new spell, unconscious, long rest, 0 HP) it ends on every target.
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP effect start "Piper" "Bless" 10r conc --mod +1d4 --on attack,save --caster "Brother Aldo"
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP effect start "Mira"  "Bless" 10r conc --mod +1d4 --on attack,save --caster "Brother Aldo"
# An effect placed on a target that lasts "until the start/end of the caster's next turn" counts down on the caster's turn:
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP effect start "Ghoul" "Vicious Mockery" 1r --until "Piper"

# Rests (when there is no calendar; calendar.py rest does this for you)
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP rest short   # +1 hour, effects keep running
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP rest long    # +8 hours, concentration ends, exhaustion -1

# Conditions
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP condition add "Ethros the 19th" poisoned
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP condition remove "Ethros the 19th" poisoned
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP condition clear "Ethros the 19th"
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP condition add "Ethros the 19th" exhausted   # one more level (6 = death)
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP condition remove "Ethros the 19th" exhausted  # one level less

# Concentration (auto-clears previous if switching spells)
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP concentrate "Max of Thraxx" "Bless"
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP concentrate "Max of Thraxx" break

# Death saves
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP saves "Ethros the 19th" success
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP saves "Ethros the 19th" failure
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP saves "Ethros the 19th" stable
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP saves "Ethros the 19th" reset

# Status / clear
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP status
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP status "Ethros the 19th"
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP clear           # end of encounter: conditions + round-long effects
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c $CAMP clear --all     # also resets death saves (never a dead PC's)
```

**When to run:** condition applied/removed; caster begins/loses concentration (immediately, not end of turn); PC drops to 0 HP; each death save rolled; end of encounter → `clear`. `clear` keeps minute/hour effects (Mage Armor outlasts the fight), exhaustion and petrification; it is not part of a rest.

---

## Calendar Script — `scripts/calendar.py`
```bash
# One-time setup (run during /dne new):
python3 ${CLAUDE_SKILL_DIR}/scripts/calendar.py -c $CAMP init \
    --date "15 Harvestmoon 1247" \
    --time "morning" \
    --months "Frostfall,Deepwinter,Thawmonth,Seedtime,Bloomtide,Highsun,Harvestmoon,Duskfall" \
    --month-length 30 \
    --day-names "Sunday,Moonday,Ironday,Windday,Earthday,Fireday,Starday"
# A table playing in Thai adds --lang th: time of day prints as "กลางคืน (22:00 น.)" and Thai time words are accepted.

# Time advancement
python3 ${CLAUDE_SKILL_DIR}/scripts/calendar.py -c $CAMP advance 8 hours
python3 ${CLAUDE_SKILL_DIR}/scripts/calendar.py -c $CAMP advance 2 days
python3 ${CLAUDE_SKILL_DIR}/scripts/calendar.py -c $CAMP advance 20 minutes
# Real-world settings: init --gregorian --date "14 September 2077" (real month lengths and weekdays);
# set an exact hour with: set "<date>" --hour 23
python3 ${CLAUDE_SKILL_DIR}/scripts/calendar.py -c $CAMP rest short   # +1 hour
python3 ${CLAUDE_SKILL_DIR}/scripts/calendar.py -c $CAMP rest long    # +8 hours
# advance and rest also run tracker.py's timed effects down by the same time

# Query / manual set
python3 ${CLAUDE_SKILL_DIR}/scripts/calendar.py -c $CAMP now
python3 ${CLAUDE_SKILL_DIR}/scripts/calendar.py -c $CAMP set "22 Harvestmoon 1247" evening
python3 ${CLAUDE_SKILL_DIR}/scripts/calendar.py -c $CAMP time night
python3 ${CLAUDE_SKILL_DIR}/scripts/calendar.py -c $CAMP events
```

**When to run:** after every rest; after significant travel or time skip; when manually updating `state.md` date — use `calendar.py set` to keep them in sync.

---

## Campaign Search — `scripts/campaign_search.py`
Keyword search across campaign files. Use this **before** loading full files into context when looking up a specific past event, NPC detail, or plot thread.

```bash
CAMP=my-campaign

# Search all default files (state, log, archive, world, npcs):
python3 ${CLAUDE_SKILL_DIR}/scripts/campaign_search.py -c $CAMP Lasswater

# Narrow to specific files:
python3 ${CLAUDE_SKILL_DIR}/scripts/campaign_search.py -c $CAMP "merchant letter" --files log,archive

# Multi-keyword AND search:
python3 ${CLAUDE_SKILL_DIR}/scripts/campaign_search.py -c $CAMP VARETH Kel

# More context lines around each match:
python3 ${CLAUDE_SKILL_DIR}/scripts/campaign_search.py -c $CAMP Harwick -C 6
```

File keys: `state`, `log`, `archive`, `world`, `seeds`, `npcs`, `npcsfull`
Default files searched: state, log, archive, world, npcs

**When to use:** Any time a player asks about a past event, NPC detail, location, or plot thread that may not be in active context. Run this first — only escalate to a full `Read` if the search returns insufficient context.

---

## Session Recap — `scripts/session_recap.py`

Deterministic state-diff between two character snapshots. Computes the mechanical change set (HP/temp/level/hit dice/death saves/conditions/concentration/exhaustion/inspiration/spell slots) from data so narration never recomputes it — recaps are the single thing an LLM is most likely to hallucinate. Reads `<campaign>/characters/*.md` and merges live `tracker.json` conditions/concentration. Zero LLM calls.

```bash
CAMP=my-campaign

# Snapshot the party now — sets the baseline (writes to <campaign>/.recap/,
# rolling last → prev). Run this at session START (e.g. /dne load) so there
# is a baseline to diff against later.
python3 ${CLAUDE_SKILL_DIR}/scripts/session_recap.py snapshot --campaign $CAMP

# Diff the baseline against current state → one-paragraph summary, then ADVANCE
# the baseline to "now" so the next diff chains from here. Run at /dne save
# (end of session) for a since-start recap, or each turn for a since-last-turn
# recap — either way it advances, so consecutive diffs never re-report old deltas.
python3 ${CLAUDE_SKILL_DIR}/scripts/session_recap.py diff --campaign $CAMP
# → "Aldric: took 18 damage (30→12 HP); gained Poisoned; spent 2 level 1 slots."

# Same comparison without moving the baseline (ad-hoc "what changed so far?"):
python3 ${CLAUDE_SKILL_DIR}/scripts/session_recap.py diff --campaign $CAMP --no-roll

# Structured change list instead of prose:
python3 ${CLAUDE_SKILL_DIR}/scripts/session_recap.py diff --campaign $CAMP --json

# Diff two snapshot files directly (no campaign lookup):
python3 ${CLAUDE_SKILL_DIR}/scripts/session_recap.py diff-files before.json after.json
```

---

## Oracle — `scripts/oracle.py`

Dice-driven solo/improv oracles (chaos factor, Ironsworn-shaped yes/no, event focus, scene-meaning word pairs). Keeps pacing transparent and rollable instead of invented. Rolls are stdlib-random and seedable (`--seed N`). The chaos factor persists in `state.md → ## Session Flags` as `chaos_factor: N`. Zero LLM calls.

```bash
CAMP=my-campaign

# Chaos factor (1-9): show / set / adjust (persisted to state.md)
python3 ${CLAUDE_SKILL_DIR}/scripts/oracle.py chaos --campaign $CAMP
python3 ${CLAUDE_SKILL_DIR}/scripts/oracle.py chaos set --campaign $CAMP --value 7
python3 ${CLAUDE_SKILL_DIR}/scripts/oracle.py chaos adjust --campaign $CAMP --pc-lost

# Yes/no oracle — likelihood + chaos modifier → verdict + d100
python3 ${CLAUDE_SKILL_DIR}/scripts/oracle.py ask --likelihood likely --campaign $CAMP
# → "NO-BUT  (d100=82, likelihood=likely, chaos=8)"

# Event focus (d100 → direction label)
python3 ${CLAUDE_SKILL_DIR}/scripts/oracle.py event

# Scene-meaning word pair (action / subject)
python3 ${CLAUDE_SKILL_DIR}/scripts/oracle.py scene
```

Likelihoods: `sure-thing`, `likely`, `50/50`, `unlikely`, `no-way`. Verdict suffixes: `-and` (extreme, on doubles), `-but` (qualified, near threshold).

---

## Deterministic Graph Extraction — `scripts/graph_extract_deterministic.py`

Zero-LLM relationship extractor. Pattern-matches session-log sentences against the bundled verb-table seed (`data/graph/verb_table_seed.yaml`) and emits typed edge proposals in the exact shape `campaign_graph.py` consumes. ~50% recall (clean subject-verb-object only), ~95% precision, no Claude API call. Usually driven through `campaign_graph.py extract --deterministic` rather than directly:

```bash
CAMP=my-campaign

# Propose edges (stdout), no writes:
python3 ${CLAUDE_SKILL_DIR}/scripts/campaign_graph.py extract --campaign $CAMP --deterministic

# One-shot auto-apply high-confidence proposals into graph.json (idempotent):
python3 ${CLAUDE_SKILL_DIR}/scripts/campaign_graph.py extract --campaign $CAMP \
    --deterministic --apply --min-confidence high
```

---

## Data Commands — `scripts/sync_srd.py`, `scripts/build_srd.py`, and `scripts/lookup.py`

Dataset is bundled at `${CLAUDE_SKILL_DIR}/data/dnd5e_srd.json`. No runtime download required.

```bash
# Check / rebuild dataset (only needed when upstream sources update):
python3 ${CLAUDE_SKILL_DIR}/scripts/sync_srd.py             # rebuild if 5e-bits or FoundryVTT has new commits
python3 ${CLAUDE_SKILL_DIR}/scripts/sync_srd.py --check     # check upstream SHAs, don't rebuild
python3 ${CLAUDE_SKILL_DIR}/scripts/sync_srd.py --force     # always rebuild
python3 ${CLAUDE_SKILL_DIR}/scripts/build_srd.py --status   # show current dataset metadata

# Lookup during play (CLI):
python3 ${CLAUDE_SKILL_DIR}/scripts/lookup.py spell "fireball"
python3 ${CLAUDE_SKILL_DIR}/scripts/lookup.py item "cloak of protection"
python3 ${CLAUDE_SKILL_DIR}/scripts/lookup.py feature "sneak attack"
python3 ${CLAUDE_SKILL_DIR}/scripts/lookup.py condition "poisoned"
python3 ${CLAUDE_SKILL_DIR}/scripts/lookup.py monster "goblin"
python3 ${CLAUDE_SKILL_DIR}/scripts/lookup.py monster "dragon" --all   # all fuzzy matches
python3 ${CLAUDE_SKILL_DIR}/scripts/lookup.py invocation "agonizing blast"  # also fighting-style, pact-boon

# Programmatic (used by display companion /srd-lookup endpoint):
from lookup import lookup, lookup_record, lookup_with_level, suggest
lookup("fireball", category="spell")                  # → formatted string
lookup_with_level("sneak attack", category="feature", level=3)  # → level-resolved string
suggest("poisonned", category="condition")            # → [("Poisoned", "conditions"), ...]
```

**Did-you-mean recovery.** A mistyped name doesn't dead-end. When a lookup misses, the CLI prints a `Did you mean: …?` line and the display's SRD modal offers tappable near-miss chips — both powered by `suggest()`, which fuzzy-matches the query against real names (`poisonned` → Poisoned, `fireballl` → Fireball, `gobblin` → Goblin). Suggestions respect the category when one is given, and search all categories otherwise. Use the suggested name rather than guessing at a spelling.

**When to use:** combat (monster stat blocks before using them); spellcasting (range, components, duration, at-higher-levels); conditions (rule text before applying); loot and equipment; NPC generation (monster stat block as mechanical base). The display companion's character sheet modal handles lookups automatically during play — these CLI calls are for DM reference outside the UI.

---

## Display Companion Setup (one-time)

```bash
cd ${CLAUDE_SKILL_DIR}/display
pip3 install -r requirements.txt
```

```
Terminal (run claude directly — no wrapper needed)
    ↓ send.py calls per narration block / dice roll / stat change
Flask on https://localhost:5001 (dne-display-app.py — HTTPS, self-signed cert)
    ↓ Server-Sent Events
Browser tab → Chromecast → TV
```

**Start the display:**
```bash
bash ${CLAUDE_SKILL_DIR}/display/start-display.sh          # localhost
bash ${CLAUDE_SKILL_DIR}/display/start-display.sh --lan    # LAN mode (phones, tablets)
open https://localhost:5001                                  # open browser before /dne load
```

`start-display.sh` always force-kills any previous instance before starting — no manual pre-kill needed.

**Load a campaign:**
```
/dne load <campaign-name>   # skill auto-detects running display, pushes party stats
```

The DM skill sends each narration block, dice result, and stat update via `send.py` calls (see Active DM Mode in SKILL-gm.md for full send sequence and stat flag reference).

Open the browser tab and Chromecast it *before* running `/dne load` so the browser is connected when the opening narration streams in. The display buffers the last 60 chunks and replays them to reconnecting browsers.

**Scene detection:** server scans narration for keywords and shifts background gradient + particle type (17 scenes: tavern, dungeon, forest, crypt, arcane, ocean, etc.). Crossfades over ~2.5 s.

**Audio (Python-side):** `audio.py` auto-imported by `dne-display-app.py`. Two toggles: Ambient (looping soundscape) and Effects (one-shot SFX). Both default off. Scene changes crossfade the ambient loop. All synthesis via numpy — no audio files needed.

---

## Continuity Autosave — `scripts/autosave_checkpoint.py`, `scripts/install_autosave_hook.py`

Behind-the-scenes continuity checkpoint for long sessions, so a context compaction never loses the player's place. Two layers; see the *Continuity micro-save* rule in SKILL-gm.md and the `/dne autosave` command.

```bash
# Opt-in, Claude Code only: register the Stop hook (writes ~/.claude/settings.json, idempotent).
# Other hosts: autosave still runs at scene boundaries per SKILL-gm.md; there is no per-turn hook.
python3 ${CLAUDE_SKILL_DIR}/scripts/install_autosave_hook.py
python3 ${CLAUDE_SKILL_DIR}/scripts/install_autosave_hook.py --uninstall
python3 ${CLAUDE_SKILL_DIR}/scripts/install_autosave_hook.py --status

# The hook target (also runnable by hand to force a snapshot or inspect state)
python3 ${CLAUDE_SKILL_DIR}/scripts/autosave_checkpoint.py --status
python3 ${CLAUDE_SKILL_DIR}/scripts/autosave_checkpoint.py --campaign <name> --snapshot-only
```

`autosave_checkpoint.py` runs as a Claude Code **Stop hook** (after each turn). It reads the active campaign from `<runtime-dir>/active-campaign.json` (written at `/dne load`) and the `autosave` flag from that campaign's `state.md`. It **no-ops** when no campaign is active (e.g. a non-D&D session), when `autosave: off`, or when already inside a hook-driven continuation. Every turn it snapshots `state.md` to the runtime dir; every N turns (default 10, `DNE_AUTOSAVE_EVERY` to override) it emits a Stop-hook `block` decision that prompts the DM to flush continuity before yielding. The hook is **opt-in** — the in-model micro-save cadence works without it.

**When to use:** offer `install_autosave_hook.py` to players running long imported modules who hit compaction mid-session. The flag toggle (`/dne autosave on|off`) is the in-session control.

## Lazy Corpus — `scripts/corpus_check.py`

Imported (structured) campaigns keep the full module text as a lazily-loaded reference layer instead of inlining it. Layout:

```
<campaign>/
  world.md           # load-time core (Foundations, Three Truths, factions)
  world-nodes.md     # lazy: full Quest Seed Bank + Adventure Nodes (per-act read)
  arc.md             # lazy: full act/chapter tree (state.md holds current+next only)
  source-index.md    # chapter-id -> source file -> one-line scope
  source/<id>.md     # lazy: one file per chapter, the module's source text
```

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/corpus_check.py --campaign <name>
```

Validates that every chapter id in `source-index.md` has a matching `source/<id>.md` (and vice-versa) and that `arc.md` exists. Run it at the end of `/dne import`. A campaign with no `source/` layer (dynamic, sandbox, or an older import) is reported as a clean no-op — nothing to validate, and its load path is unchanged.

---

## Autorun & Network Tools — `display/`

### Autorun Wait Loop — `display/autorun_wait.py`
Blocks until player input is queued from the web/mobile companion, session invalidates, or 9 minutes timeout:
```bash
# Launch as a background task (Antigravity: run_command, WaitMsBeforeAsync: 500; Claude Code: Bash run_in_background)
python3 ${CLAUDE_SKILL_DIR}/display/autorun_wait.py
```
When player input arrives in `.input_queue`, prints the sanitized action and exits, which wakes the host session (Antigravity system message / Claude Code task notification).
The output ends with a `[[GM note …]]` line (not a player action): how to end the turn, and whether the watchdog needs starting.

### World Engine — `scripts/turn.py`, `scripts/world_db.py`
Only for campaigns with `world_engine: on`. `world_db.py` holds the store (`<campaign>/world.db`) and, in its docstring, the contract every engine module keeps.
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/turn.py -c <campaign> begin --text "<input>" [--input-id ID]
python3 ${CLAUDE_SKILL_DIR}/scripts/turn.py -c <campaign> resolve --intents '<JSON list>'
python3 ${CLAUDE_SKILL_DIR}/scripts/turn.py -c <campaign> answer --request <id> --value <n>
python3 ${CLAUDE_SKILL_DIR}/scripts/turn.py -c <campaign> status | resume
python3 ${CLAUDE_SKILL_DIR}/scripts/turn.py -c <campaign> finish < narration.txt
python3 ${CLAUDE_SKILL_DIR}/scripts/turn.py -c <campaign> help [action]
```
Every command prints one JSON object: `turn_id`, `status` (`open`, `waiting_for_player`, `finished`, `idle`), `completed`, `pending`, `next_input`, `waiting`, `revision`. `send.py --message-id <id>` gives a message a stable id: the display shows a repeated id once.

### Storytelling — `scripts/story.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/story.py -c <campaign> guard       # what the last narrations repeat or over-explain
python3 ${CLAUDE_SKILL_DIR}/scripts/story.py -c <campaign> spark       # one creative prompt (use it or drop it)
python3 ${CLAUDE_SKILL_DIR}/scripts/story.py -c <campaign> campfire    # a question for a rest, from the PCs' Bonds and Flaws
python3 ${CLAUDE_SKILL_DIR}/scripts/story.py -c <campaign> tone <tone> # note a scene's tone (send.py --tone does it)
```
Runs for every campaign; its lines reach the GM through the `[[GM note]]`. Display additions: `send.py --handout <kind> [--title T]`, `send.py --npc N [--voice V]`, `send.py --tone T`, `push_stats.py --clock NAME FILLED SIZE | --clock-remove NAME | --clocks-json '[…]'`. Engine actions: `flashback`, `bargain`, `place_rule`, `clock`. `turn.py -c <campaign> metrics` prints playtest numbers; `turn.py … log` / `replay` record and replay a session's engine turns.

### Mechanics (Braid building blocks) — `scripts/mechanics.py`
Engine actions, any system, meant for `core`/`story`: `track` (numbered track per owner, e.g. stress, harm, composure; thresholds fire on crossing and can roll a table), `pool` (points refilled by `{"action": "pool", "refill": "scene|session|rest|day"}`, which also clears conditions with that `clears`; usage dice d12→d4→gone on a 1–2; `step_up: true` spends a token to move the actor's last check one step up), `condition` (−N to listed approaches until it clears), `bond` (shared value 0–5, points per side), `progress` (10 boxes by rank; `roll: true` is a normal check with the boxes as modifier), `table_roll`. On a Braid `roll`, `judge`, `flashback`, `bargain` or `search`: `"approach"` (conditions apply; with no spec, 2d6 + that approach from the sheet), `"push": true` (+1, marks 1 stress), `"help": "<name>"` (+1 with a bond). Under Braid, `harm` (0–4) and `stress` (0–6) start with the rules' thresholds, and a threshold's `condition` (Wounded, Badly hurt) comes and goes with the track. Full manual: `turn.py -c <campaign> help <action>`. Tracks, pools and progress show in the display's clock panel and in state.md's engine block.

### Modules (Braid optional rules) — `scripts/modules.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/modules.py list                       # every module: id, name, when to use it
python3 ${CLAUDE_SKILL_DIR}/scripts/modules.py show <id>                  # its data and rules text
python3 ${CLAUDE_SKILL_DIR}/scripts/modules.py [-c <campaign>] check [<id> …]   # requires, conflicts, unknown ids, >8 on (`-c` goes before `check`)
python3 ${CLAUDE_SKILL_DIR}/scripts/modules.py -c <campaign> rules        # the rules of the campaign's modules only
```
The campaign's list is the Session Flag `- modules: a, b`. A module is `data/modules/<id>.json` (tracks, pools, thresholds, tables, numbers, requires/conflicts) + `<id>.md` (its rules, ≤40 lines) + optionally `scripts/mod_<id>.py` (its own engine action, e.g. `fright`, `doom`, `make_the_case`). Engine: `{"action": "modules", "apply": true}` gives every PC the declared tracks (repeatable; never resets a track). `case` takes `"skeleton": true` (the mystery in `story-skeleton.json`) and refuses a case that carries places but cannot be solved.

### Genre presets — `scripts/genres.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/genres.py list                                  # every preset (the stories it fits, modules, "early"): for the GM, never shown as a menu
python3 ${CLAUDE_SKILL_DIR}/scripts/genres.py combine mystery,horror [--drives <plot id>] [--set key=value …]   # the mix + every conflict; exit 1 = cannot be played as is
python3 ${CLAUDE_SKILL_DIR}/scripts/genres.py apply mystery,horror [--drives …] [--set …] --seed seed.json   # write modules, claims and dials into a new world's seed
python3 ${CLAUDE_SKILL_DIR}/scripts/genres.py apply mystery,horror -c <campaign>     # print the Session Flags lines for an existing world
```
A preset is `data/genres/<id>.json` (id = its `data/story_axes` id): kind (plot, mood, setting, frame), modules, optional modules, dials, suggestions (content, romance: asked, never written), GM moves, content tags, checks. First genre primary; lists are joined, single values come from the first, conflicts are listed; two plot genres need `--drives`.

### Genre-tagged kit content — `scripts/content.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/content.py western,horror [--kind labels|equipment|threats] [--mix-eras]   # kit-shaped JSON for the mix
```
`data/content.json`: labels, equipment and threats, each tagged with the genres it fits (several tags allowed). A mix draws from the union, the main genre first, with the era bans of `story_gen.py` (`--mix-eras` keeps everything). A starting point for the Braid World Kit (step 7): copy what fits, rewrite it for the world.

### Story generator — `scripts/story_gen.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/story_gen.py -c <campaign> seed "<fact>" "genre.axis=value"
python3 ${CLAUDE_SKILL_DIR}/scripts/story_gen.py -c <campaign> skeleton --genre <ids, driving plot first> [--seed N] [--drives <id>] [--mix-eras]
python3 ${CLAUDE_SKILL_DIR}/scripts/story_gen.py -c <campaign> flesh --slot premise|clue:<id> [--candidates '<5 JSON>']
python3 ${CLAUDE_SKILL_DIR}/scripts/story_gen.py -c <campaign> check      # exit 0 = ready to play
```
Procedure: `SKILL-storygen.md`. The skeleton is `<campaign>/story-skeleton.json`; the history every campaign shares is `<campaign root>/story-history.jsonl`. A mystery thread goes to the engine as `{"action": "case", "skeleton": true}`.

### Braid character sheets — `scripts/sheet.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/sheet.py -c <campaign> new --name "<Name>" --concept "…" --drive "…" --flaw "…" --approaches "wits=2,finesse=1,heart=1,force=0,grit=-1" --labels "<label>,<label>" [--gear "a,b"] [--bonds "Name: why"]
python3 ${CLAUDE_SKILL_DIR}/scripts/sheet.py -c <campaign> check [<name>]      # every sheet against templates/sheets/core.md and the rules
python3 ${CLAUDE_SKILL_DIR}/scripts/sheet.py -c <campaign> show <name>         # with harm, stress, conditions from the engine
python3 ${CLAUDE_SKILL_DIR}/scripts/sheet.py -c <campaign> xp <name> --why "…" --event <id> [--mark N]   # one id is paid once
python3 ${CLAUDE_SKILL_DIR}/scripts/sheet.py -c <campaign> advance <name> --raise <approach> | --label "…" | --move "…"   # 5 XP
```
Braid campaigns only (`**System:** core|story`); rules in `SKILL-core.md`, numbers in `data/braid.json`. The sheet holds XP and advances; harm and stress are engine tracks only. `npc.py add --threat 1-5` writes a Braid NPC's line.

### World Engine Migration — `scripts/world_migrate.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/campaign_init.py --seed <seed.json | -> [--check]   # a new campaign from one checked seed (/dne new, world engine path)
python3 ${CLAUDE_SKILL_DIR}/scripts/world_migrate.py -c <campaign> inspect
python3 ${CLAUDE_SKILL_DIR}/scripts/world_migrate.py -c <campaign> enable [--shadow]
python3 ${CLAUDE_SKILL_DIR}/scripts/world_migrate.py -c <campaign> shadow --intents '<JSON list>'
python3 ${CLAUDE_SKILL_DIR}/scripts/world_migrate.py -c <campaign> compare
python3 ${CLAUDE_SKILL_DIR}/scripts/world_migrate.py -c <campaign> disable
python3 ${CLAUDE_SKILL_DIR}/scripts/world_migrate.py -c <campaign> backups
python3 ${CLAUDE_SKILL_DIR}/scripts/world_migrate.py -c <campaign> restore [--backup <stamp>] [--yes]
```

### Engine actions by module
`turn.py -c <campaign> help` lists them all; each action's manual is `help <action>`. `journey.py` rest, travel · `trade.py` route, market, caravan, buy, sell · `knowledge.py` fact, news, intercept, belief, knows, heat · `routine.py` npc_schedule, appointment, where, faction_brief, faction_intent · `stakes.py` beat, set, situation, judge, reward · `table.py` group, case, search, tell, accuse, notice, remember, payoff · `skirmish.py` fight, combatant, advise, move, spend, damage, area, prop, round · `upkeep.py` upkeep, supply, use, conditions · `community.py` settlement, community, community_decide · `rules.py` rule, agent, store, task, tasks.

### World Clock & Consequences — `scripts/scheduler.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/scheduler.py -c <campaign> list
python3 ${CLAUDE_SKILL_DIR}/scripts/scheduler.py -c <campaign> advance --minutes N | --days N [--batch 200]
python3 ${CLAUDE_SKILL_DIR}/scripts/scheduler.py -c <campaign> correct --minutes ±N
```
Engine campaigns only. In play use the actions `{"action": "wait", "hours": 6}` (or `"until": "19:00"`: up to the next time the clock reads that) and `{"action": "schedule", "in_minutes": 240, "text": "…", "cause": "…", "event_id": "…"}` (`turn.py help schedule`). The module docstring states the ordering, batching and randomness rules.

### Scene Context — `scripts/scene_context.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/scene_context.py -c <campaign> [--text "<input>"] [--for dm|player:<Name>|companion:<Name>] [--budget 1800] [--json]
```
What a turn starts from, filtered by who may know it. The engine builds it at `begin`; run it yourself after a compaction to see who the turn is waiting on. Set the scene with the engine action `{"action": "scene", "place": "…", "present": ["…"]}`.

### Story shape — `scripts/story_dice.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/story_dice.py roll                    # in the way, first trouble, at stake, first ally, ends on
python3 ${CLAUDE_SKILL_DIR}/scripts/story_dice.py roll --only ally        # one line again, when it contradicts a player's words
python3 ${CLAUDE_SKILL_DIR}/scripts/story_dice.py genres court-intrigue,competition   # two presets not matched, to offer the players
python3 ${CLAUDE_SKILL_DIR}/scripts/story_dice.py words --prompt          # a prompt for any AI; `words --merge FILE` takes its answer
```
At `/dne new`, before the cast and the factions are made (steps 1c and 6b), for Braid and d20 alike. Each line is a pattern filled from the lists in `data/story/shape.json`. Nothing looks at other campaigns.

### Names — `scripts/random_name.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/random_name.py npc norse woman     # one name; sets are peoples and tongues (elf, dwarf, japanese, arabic, thai…)
python3 ${CLAUDE_SKILL_DIR}/scripts/random_name.py npc any             # the set is drawn too: "name  [set]"
python3 ${CLAUDE_SKILL_DIR}/scripts/random_name.py faction thai modern # a group, a company, a gang; thai groups: old, modern
python3 ${CLAUDE_SKILL_DIR}/scripts/random_name.py town english -n 3   # -n only when the first is already taken in this campaign
python3 ${CLAUDE_SKILL_DIR}/scripts/random_name.py calendar fantasy month -n 12   # a year's months, no name twice; `day -n 7` for the week
python3 ${CLAUDE_SKILL_DIR}/scripts/random_name.py people fantasy     # a people, species or folk
python3 ${CLAUDE_SKILL_DIR}/scripts/random_name.py npc                 # the sets and groups of a kind
python3 ${CLAUDE_SKILL_DIR}/scripts/random_name.py npc --merge more.json   # add words, sets or patterns from a file of the same shape
python3 ${CLAUDE_SKILL_DIR}/scripts/random_name.py title thai --prompt     # a prompt for any AI; its JSON answer is what --merge takes
```
A name is a pattern (`"{m_a}{m_b} {fam_a}{fam_b}"`) with each slot filled from its word list in `data/names/<kind>.json`; the dice choose both. Kinds: `npc`, `alias`, `faction`, `town`, `venue`, `land`, `creature`, `item`, `title`, `deity`, `power`, `event` (a new kind is a new file). Sets: 25 for people and 11 for towns (fantasy peoples and real tongues); `thai` and `english` for every kind. The lists hold words only, so adding twenty words to a list adds thousands of names.

### NPC Records — `scripts/npc.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/npc.py -c <campaign> add --name "<Name>" --role "<role>" --cr <CR> --aliases "<names used in play>"
python3 ${CLAUDE_SKILL_DIR}/scripts/npc.py -c <campaign> check      # unfinished, incomplete or due to grow; exit 1 if any
python3 ${CLAUDE_SKILL_DIR}/scripts/npc.py -c <campaign> advance "<Name>" --what "<what they did meanwhile>" [--levels N]
```
`add` takes typical HP, AC, attack, damage and save DC for the CR from the SRD table and leaves the prose as `<fill: …>` marks. Growth counts in-world days from `calendar.json` (`npc-timeline.json` holds each NPC's last growth); the step size is the `npc_growth` dial. Aliases are how the scripts find an NPC in narration: list the names the table actually uses, three characters or longer.

### GM Guide — `scripts/gm_guide.py`
What the scripts tell the GM, worked out from the files with real paths (for agents that read little of these docs and have no hooks).
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/gm_guide.py -c <campaign> start   # session start: marks the campaign active, lists what a load needs (push_stats.py --set-campaign prints it)
python3 ${CLAUDE_SKILL_DIR}/scripts/gm_guide.py -c <campaign> turn    # the lines autorun_wait.py appends to each player action
```
Turn lines: a new character gets a record (`npc.py add`), `NPC RECORDS UNFINISHED`, `NPC GROWTH DUE` for NPCs named in the scene, `IN-WORLD CLOCK OUT OF STEP` when the display's date is not the calendar's; with `engine: full` also how a fight and a rest are run (`combat.py`, line numbers of the procedures); `XP NOT AWARDED BY THE ENGINE` when a PC's XP on the display or sheet is above the sheet's XP at session start plus this session's `xp.py award` rows; `SAVE DUE` once `DNE_AUTOSAVE_EVERY` (default 10) player turns passed without `state.md` being written (not with `autosave: off`).

### Autorun Watchdog — `display/autorun_watchdog.py`
Second background task, started once per session with the first wait loop. Silent while the game runs; exits with `AUTORUN STALLED: …` (waking the host session) when a player action has waited 90 seconds (`DNE_AUTORUN_STALL_S`) with no `autorun_wait.py` running, autorun on and the display up. A newer watchdog replaces an older one; it ends by itself after 4 hours.
```bash
python3 ${CLAUDE_SKILL_DIR}/display/autorun_watchdog.py
```

### Check Input Queue — `display/check_input.py`
Non-blocking check to inspect and drain any queued player inputs from `.input_queue`:
```bash
python3 ${CLAUDE_SKILL_DIR}/display/check_input.py
```

### Remote / Internet Tunnel — `display/start-ngrok.sh` / `display/stop-ngrok.sh`
Forward the companion display (port 5001) over the internet via secure ngrok HTTPS tunnel:
```bash
# Start display companion with ngrok tunnel:
bash ${CLAUDE_SKILL_DIR}/display/start-display.sh --ngrok

# Or start / stop ngrok tunnel independently:
bash ${CLAUDE_SKILL_DIR}/display/start-ngrok.sh
bash ${CLAUDE_SKILL_DIR}/display/stop-ngrok.sh
```
Public URL is saved to `${CLAUDE_SKILL_DIR}/display/.ngrok_url`.


---

## Engine-Referee Scripts & Display Flags

### Per-Turn Snapshot & Rollback — `scripts/turn_snapshot.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/turn_snapshot.py -c <campaign> save --label "Before ambush"
python3 ${CLAUDE_SKILL_DIR}/scripts/turn_snapshot.py -c <campaign> list
python3 ${CLAUDE_SKILL_DIR}/scripts/turn_snapshot.py -c <campaign> undo [--to N] [--dry-run]
python3 ${CLAUDE_SKILL_DIR}/scripts/turn_snapshot.py -c <campaign> redo    # re-apply what the last undo rolled back
```

### Deterministic Economy & Rest — `scripts/economy.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/economy.py -c <campaign> gold --char "<Name>" --delta -15gp --reason "Bribe"
python3 ${CLAUDE_SKILL_DIR}/scripts/economy.py -c <campaign> buy  --char "<Name>" --item "Healing Potion" --cost 50   # gp-equivalent; "50gp" or "50 <kit currency>" also accepted
python3 ${CLAUDE_SKILL_DIR}/scripts/economy.py -c <campaign> sell --char "<Name>" --item "Dagger" --value 1gp
python3 ${CLAUDE_SKILL_DIR}/scripts/economy.py -c <campaign> rest --type long --char all
python3 ${CLAUDE_SKILL_DIR}/scripts/economy.py -c <campaign> rest --type short --char "<Name>" --hit-dice 2 --heal 11
python3 ${CLAUDE_SKILL_DIR}/scripts/economy.py -c <campaign> ledger --limit 10
```

### Auto-Lorebook & Card Import/Export — `scripts/lorebook.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/lorebook.py -c <campaign> scan --text "<action>" --budget 1400
python3 ${CLAUDE_SKILL_DIR}/scripts/lorebook.py -c <campaign> add --name "<Title>" --keys "k1,k2" --content "..." [--dm-only]
python3 ${CLAUDE_SKILL_DIR}/scripts/lorebook.py -c <campaign> import-lorebook <file.json> [--dry-run]
python3 ${CLAUDE_SKILL_DIR}/scripts/lorebook.py -c <campaign> export-lorebook <out.json>
python3 ${CLAUDE_SKILL_DIR}/scripts/lorebook.py -c <campaign> import-card <card.json>
python3 ${CLAUDE_SKILL_DIR}/scripts/lorebook.py -c <campaign> export-card --char "<Name>" <out.json>
```

### Campaign Chaining — `scripts/campaign_chain.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/campaign_chain.py --from <old> --to <new> [--title "..."] [--no-heal]
```

### Per-Round Check Deduplication — `scripts/tracker.py check`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c <campaign> check seen "<Actor>" "Perception"
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c <campaign> check log  "<Actor>" "Perception" --dc 15 --result "18 (pass)"
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c <campaign> check list
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c <campaign> check reset
```

### Hybrid Entity-Tag Search & Stale-Fact Warnings — `scripts/campaign_search.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/campaign_search.py -c <campaign> <keyword> --entity npc:Aldon
```

### Display Companion Flags (`display/send.py`)
```bash
# Private whisper (visible only on target character's phone)
python3 ${CLAUDE_SKILL_DIR}/display/send.py --to "เนียม" << 'DNDEND'
คุณสังเกตเห็นรอยสักของกลุ่มเงาใต้แขนเสื้อพ่อค้า
DNDEND

# Structured NPC dialogue with concealed identity / portrait
python3 ${CLAUDE_SKILL_DIR}/display/send.py --npc "ชายสวมฮู้ด" --speaker-id "npc_aldon" --concealed << 'DNDEND'
"อย่าเอ่ยชื่อข้าที่นี่"
DNDEND

# Push custom quick-action chips above the player input bar
python3 ${CLAUDE_SKILL_DIR}/display/send.py --suggestions "เจรจาต่อรอง|ชักอาวุธ|แอบสะกดรอย" << 'DNDEND'
ชายสวมฮู้ดวางถุงเหรียญลงบนโต๊ะ...
DNDEND
```

---

## Tactics, World & Tension Scripts

### Role-Aware Enemy Tactics & Resources — `scripts/tracker.py enemy`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c <camp> enemy set "Goblin Shaman" --role caster --slots "1:3,2:1" --morale 30
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c <camp> enemy spend "Goblin Shaman" --slot 1
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c <camp> enemy recharge "Young Dragon" --ability "Fire Breath"
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c <camp> enemy advise "Goblin Shaman" --hp-pct 40 --distance-ft 25
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c <camp> enemy morale "Goblin Shaman" [--mod N]
python3 ${CLAUDE_SKILL_DIR}/scripts/tracker.py -c <camp> enemy instinct "Goblin Shaman"
```
`--morale 30` is the HP % at which `advise` says a morale check is due; `--morale-score` (2–12) and
`--instinct` (0–10) are what `enemy morale` / `enemy instinct` roll against (SKILL-table-rules.md §10).
`set` changes only the options you pass.

### Biome-Aware CR Encounter Generator — `scripts/encounter_gen.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/encounter_gen.py --biome forest --party-level 3 --party-size 4 --difficulty medium [--seed 42]
```

### Entropy / Tension & Noise Meter — `scripts/entropy.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/entropy.py -c <camp> add --delta 15 --reason "Kicked down door"
python3 ${CLAUDE_SKILL_DIR}/scripts/entropy.py -c <camp> status
python3 ${CLAUDE_SKILL_DIR}/scripts/entropy.py -c <camp> reset
```

### World Geography & Travel Calculator — `scripts/world_map.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/world_map.py -c <camp> add-place --name "Oakhaven" --x 0 --y 0 --biome forest --kind town
python3 ${CLAUDE_SKILL_DIR}/scripts/world_map.py -c <camp> connect --a "Oakhaven" --b "Iron Mine"   # --miles 0.05 for rooms of one building: a mile on foot is an hour of clock
python3 ${CLAUDE_SKILL_DIR}/scripts/world_map.py -c <camp> near --radius 60
python3 ${CLAUDE_SKILL_DIR}/scripts/world_map.py -c <camp> route --to "Iron Mine" --mode horse
python3 ${CLAUDE_SKILL_DIR}/scripts/world_map.py -c <camp> travel --to "Iron Mine" --mode horse
```

### On-Demand 2D Tactical Battlemap — `scripts/battlemap.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/battlemap.py -c <camp> init --width 12 --height 10 --title "Bridge Ambush"
python3 ${CLAUDE_SKILL_DIR}/scripts/battlemap.py -c <camp> terrain --kind difficult --cells 5,4 5,5
python3 ${CLAUDE_SKILL_DIR}/scripts/battlemap.py -c <camp> place --name "เนียม" --x 1 --y 5 --kind pc --hp 20/20
python3 ${CLAUDE_SKILL_DIR}/scripts/battlemap.py -c <camp> move --name "เนียม" --x 4 --y 5 --speed 30
python3 ${CLAUDE_SKILL_DIR}/scripts/battlemap.py -c <camp> distance --a "เนียม" --b "Goblin Shaman"
python3 ${CLAUDE_SKILL_DIR}/scripts/battlemap.py -c <camp> clear
```

### Structured Turn Event Ledger — `scripts/event_ledger.py`
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/event_ledger.py -c <camp> log --type combat --actor "เนียม" --summary "Defeated Goblin Shaman"
python3 ${CLAUDE_SKILL_DIR}/scripts/event_ledger.py -c <camp> tail --limit 10
python3 ${CLAUDE_SKILL_DIR}/scripts/event_ledger.py -c <camp> stats
```
