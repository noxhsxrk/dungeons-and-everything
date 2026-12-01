# Campaign: <name>
**Created:** <date>  **Last session:** —  **Session count:** 0  **Ruleset:** 2014  **System:** d20
**World Kit:** <worldkit.json | none — classic SRD fantasy>  **Party size:** <N>  **Starting level:** <N>

## Current Situation
- **Location:**
- **In-world date/time:**
- **Party:** <Name> — <Origin/Race> <Class> <Level> | HP X/X | AC X | <resources>
- **Party status:**

## Pinned Facts
*Soft facts the DM always keeps — canon the table never wants forgotten. Read at every /dne load alongside DM Style Notes and kept hot all session. Unlike Live State Flags (which track shifting state and are rewritten each save), pinned facts are stable and are only added or removed on request. Pin a promise made, a dead sibling's name, a running in-joke, a table house rule, a detail the player has said matters. Add/list/remove with `/dne pin`.*
*(none pinned yet)*

## DM Style Notes
*Table-specific calibration: what lands for this party, what to lean into, what to avoid. Read at every /dne load. A style request made mid-session is written here at once, replacing any earlier note it contradicts.*
*(none yet)*

## Glossary
*One translation per game term, for a table playing in a language other than English. Settle each term the first time it comes up and keep it — e.g. `Prone — Derribado`, `Short Rest — Descanso corto`. Read at every /dne load.*
*(none yet)*

## World State
- **In-world date:** <Day, Month, Year — canonical source; keep in sync above>
- **Season:** <current season>  **Weather:** <current conditions>
- **Threat arc stage:** 1 — Now
- **Faction states:**
  - <Faction Name>: <one-line current disposition and activity>
  - <Faction Name>: <one-line>

## Active Quests
*(none yet)*

## Open Threads & Rumours

## Faction Moves
*Updated at the end of each session — what each active faction did while the party was occupied.*
*(none yet)*

## Recent Events
*(Session 1 pending)*

## Active Combat
*(none)*

## Live State Flags
*Structured facts designed to survive context compaction. Re-read this section before any recap, status summary, or claim about cover, NPC stance, or faction standing. Update at every /dne save.*

**Cover:**
*(none established)*

**Faction stances** *(only list factions with non-neutral standing toward the party)*:
*(none established)*

**NPC dispositions** *(only list NPCs with changed or notable standing)*:
*(none established)*

## Campaign Arc
*(sandbox campaigns: set `type: sandbox` — no arc tracking)*
*(structured campaigns: populated by /dne import — use structured format)*
*(improvised campaigns: auto-generated at /dne new — use dynamic format)*
```yaml
# --- DYNAMIC ARC (improvised campaigns, auto-generated at /dne new) ---
type: dynamic
arc_number: 1          # increments each time /dne arc new generates a successor arc
generated: "<date>"
revised: null

theme: "<one sentence — what this story is ultimately about, not what happens but what it means>"
resolution: "<committed endpoint shape — not specific events, but the emotional/thematic truth if the party succeeds>"

acts:
  - act: 1
    title: "Setup"
    drive: "<what the party wants or needs at the start>"
    beats:
      - id: "1a"
        label: "<Inciting Incident>"
        what_changes: "<before vs. after — what's fundamentally different once this lands>"
        world_pressure: "<specific faction/NPC move that makes this beat feel inevitable>"
        status: current     # current | complete | skipped
      - id: "1b"
        label: "<Complication>"
        what_changes: "<what the party learns that makes the problem bigger or stranger than it first appeared>"
        world_pressure: "<what creates this pressure>"
        status: pending

  - act: 2
    title: "Confrontation"
    drive: "<what the party is now pursuing — may differ from act 1>"
    beats:
      - id: "2a"
        label: "<Midpoint Shift>"
        what_changes: "<the thing they thought was true / the goal they thought they had changes>"
        world_pressure: "<what forces this realization>"
        status: pending
      - id: "2b"
        label: "<All Is Lost>"
        what_changes: "<a genuine setback — something fails, is lost, or collapses>"
        world_pressure: "<what drives this failure>"
        status: pending

  - act: 3
    title: "Resolution"
    drive: "<what the party now understands and is fighting for>"
    beats:
      - id: "3a"
        label: "<Final Confrontation>"
        what_changes: "<the decisive moment the campaign turns on>"
        world_pressure: "<the escalated form of the original threat>"
        status: pending
      - id: "3b"
        label: "<Resolution>"
        what_changes: "<what's different about the world and the characters after>"
        world_pressure: "<what factions/NPCs do with the outcome>"
        status: pending

current_act: 1
current_beat: "1a"

outstanding_beats:
  - "1a"
  - "1b"
  - "2a"
  - "2b"
  - "3a"
  - "3b"

steering_notes: >
  <Active guidance — what world pressure to apply to reach the current beat without forcing it.
  Update at each /dne end when a beat advances or needs active steering.>

revision_log: []

# --- STRUCTURED ARC POINTER (imported campaigns, populated by /dne import) ---
# Structured campaigns keep only this lightweight window inline. The full
# act/chapter tree lives in arc.md so it stays out of the hot path at load.
# Read arc.md only when advancing chapters or answering a broad-arc question.
# type: structured
# source: "<title>"
# structure: linear      # linear | hub-and-spoke | faction-web
# arc_file: arc.md
# current_act: 1
# current_chapter: "1.1"
# current_chapter_detail:
#   id: "1.1"
#   title: "<chapter name>"
#   location: "<primary location>"
#   source_ref: "source/1.1.md"
#   key_beats: ["<beat>", "<beat>"]
#   telegraph_scene: "<setup scene>"
# next_chapter: "1.2"      # so the DM can foreshadow without loading arc.md
# outstanding_beats: ["<beat>"]
# steering_notes: >
#   <How to guide players toward outstanding beats without forcing.>
```

## Arc History
*(populated by /dne arc new when a completed arc is succeeded by a new one — one entry per completed arc)*
*(leave empty until the first arc completes)*

## Session Flags
- roll_mode: players
- display: none
- autorun: false
- autorun_interval: 60
- success_at_cost: on
- degrees: on
- hero_points: off
- when_down: saves
- modules: (none)
- claims: grounded
- content: standard
- romance: fade
- pacing: mixed
- companions: normal
- rolls: normal
- show_dc: on
- turn_end: open
- engine: full
- mode: full
- npc_growth: normal
- world_engine: off
- sparks: on
- style_guard: on
- storyteller: none
- lines: (none)
- veils: (none)
*(display: none|local|lan|ngrok — the mode chosen at /dne new or /dne load; autorun is only ever true with a display running. roll_mode: players|auto. theater: off|on (off; dice play the PCs, the user watches). tutor_mode, autorun, autorun_interval, tts_voice, sfx_languages, autosave — session-scoped flags set via /dne commands or by the display companion)*
*(Table rules — success_at_cost: on|off (on), degrees: on|off (on), hero_points: on|off (off), when_down: saves|choices (saves); see SKILL-table-rules.md. Braid — modules: a, b (none; modules.py list), claims: grounded|declare|open (grounded); see SKILL-gm.md → Table Dials.)*
*(content: standard|18|20 (standard) · romance: off|fade|open (fade; open needs 18/20) · pacing: adventure|mixed|slow (mixed) · companions: quiet|normal|chatty · rolls: few|normal|many · show_dc: on|off · turn_end: open|options · engine: full|light (full) · npc_growth: off|slow|normal|fast (normal) · sparks: on|off · style_guard: on|off · storyteller: none|pulp|noir|banter|dread · world_engine: off|on (off, experimental) · survival: off|on (off) · beat_policy: players_can_prevent|must_land · lines: things that never appear · veils: things kept off-screen — see SKILL-gm.md → Table Dials. A player can pause any scene with `x`.)*
*(autosave: on|off — default on. Governs the behind-the-scenes continuity checkpoint (Live State Flags + graph + session tail). Toggle with /dne autosave on|off.)*

## DM Notes (hidden from players)
