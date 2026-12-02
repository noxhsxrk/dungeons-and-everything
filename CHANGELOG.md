# Changelog

All notable changes to Dungeons & Everything are documented here. The project follows [semantic versioning](https://semver.org/) — `MAJOR.MINOR.PATCH` where MAJOR breaks an existing campaign or workflow, MINOR adds significant new capability, and PATCH fixes bugs without changing behavior.

The installed version is in the `VERSION` file at the repo root. Run `/dne update --check` to compare your local copy against `origin/main`.

---

## [Unreleased]

## [2.1.7-alpha] — 2026-12-02 — More words

Two files of words written by other models, read line by line before they went in.

### Added
- Name lists: 12,523 more words across the twelve kinds there were (a person 2,220 → 7,839, a settlement 447 → 1,895, a group 370 → 993). Patterns are unchanged, so every set makes many more names and the same few come up far less often.
- Two more kinds of name: `calendar` (the months and weekdays of an invented calendar; `-n 12` gives a year with no name twice) and `people` (a people, species or folk). Thai, English and fantasy sets each.
- Story shape lists: 460 more lines; each of the nine lists goes from 20–36 lines to 68–93.

### Not taken from those files
- About 130 name parts that broke when joined: Celtic prefixes that need a space the pattern does not have (`NiAulay`), Slavic endings that start with a consonant or belong to the other sex (`Orlvich`), whole Norse names given as name parts, orc and goblin endings that read as `omg`, dwarf family names from animal parts, bodies of a court or an army in the modern Thai group list.
- Group names that read as a joke in a serious story: household things in the modern Thai lists (a "fan fund", a "microwave society"), kitchen things in the English ones (`Trust of the Mitten`), courts and army units as a kind of group, and playful describers in the fantasy ones (`The Bashful Legion`). The modern Thai list gains 46 things a real group forms around instead: a trade, a game, a route, a kind of member.
- 260 story lines tied to one setting (a ferry, a kiln, a flock, a village pump) or pointing at something no other line sets up. These lists are rolled for every genre.

### Fixed
- Five tests of `character.py` read the machine's own active campaign and failed wherever that campaign runs on Braid; they now run against an empty campaign folder.
- `random_name.py -n N` no longer prints the same name twice in one call.
- `test_verb_table` is skipped, not an error, on a machine without pyyaml.

## [2.1.6-alpha] — 2026-12-02 — Story shape by dice

Found by the first watched Theater session and by creating the same campaign six times (three on 2.1.4, three on this version): the old version gave a council as the opposition all three times, a registry or accounts office as the second faction, and the same surname twice; this one gave a company sold last week that does not know it is in the way, a retired champion who wants to be stopped, and a crowd that has already decided.

### Added
- `story_dice.py roll`: at `/dne new`, before any cast exists, the dice give who or what stands in the way, the first trouble, what is at stake, the first ally and what the story ends on (lists in `data/story/shape.json`, grown with `words --prompt` and `words --merge`). Written to world.md `## Story Shape` and fixed like the players' own words. Braid and d20 alike.
- `story_dice.py genres <matched>`: two presets the GM did not match, offered to the players beside its own reading. A genre the players did not accept is not in the campaign.

### Fixed
- A world.md left as the blank template is now said at load and on every turn until it is written (a campaign was built in a minute and played a whole session with it empty); so is a missing Story Shape in worlds made from this version on.
- `npc.py add`, `faction.py add`, `world_map.py add-place` and `campaign_init.py --check` say when a name is not one `random_name.py` makes. They never refuse: a player's own name is fine.
- `fact`: a `place` that is not on the map was filed at the party's place without a word, and `where` was ignored; the result now carries a note, and `where` is read.
- `turn.py finish` listed a refused action among the committed ones; it is now marked `refused`.
- Docs gave `modules.py check -c <campaign>`; the `-c` goes before `check` (four of six test GMs hit the error). `sheet.py new` now says to use `;` when a label holds a comma.
- Theater: a pick drawn as `flaw` that led to no roll cost the character nothing. The rules and `pick` now say it costs something that beat.

## [2.1.5-alpha] — 2026-12-02 — Names by dice

### Added
- `random_name.py <kind> <set> [group]`: names built by dice from word lists in `data/names/`, for people, bynames, groups, towns, venues, lands, creatures, items, titles, deities, powers and events (25 sets of people's names: elf, dwarf, orc, halfling, gnome, goblin, dragonborn, tiefling, japanese, chinese, korean, norse, arabic, latin, slavic, french, spanish, german, celtic, indian, greek, scifi, thai, english, fantasy; 11 for towns; `any` draws the set too; `--merge` adds words from a file, `--prompt` prints a request for more words to give another model). The GM names things with it instead of choosing: the same given names, surnames and title words kept coming back across campaigns.

Found by replaying six beats of that session under 2.1.4.

### Fixed
- Theater: the `step_up` line printed after a token "yes" did not say the engine refuses it after a `position` roll; the rules now say a token follows a `roll` only.
- Theater rules pointed at a clock in the turn's view (there is none: `calendar.py now`) and told the GM not to `travel` between rooms, which left the party's place stale; they now say to correct the map distance once.
- `pick`'s pause message could read "stored 10 seconds ago" while refusing.
- Theater: a beat no longer opens with a header giving the PC's action and the roll's result (seen in the watched session: "Beat 1 — …: 12, critical success" above the narration).

## [2.1.4-alpha] — 2026-12-02 — Theater pacing

Found by the first Theater session a person watched (24 beats, Braid, engine on): the story ran too fast to follow.

### Changed
- Theater pacing: a stored choice is one thing the PC does here, in the next minutes of the scene, not a plan ("goes to X and does Y"); a beat stays in one place and one stretch of time and opens on the PC deciding; going elsewhere, resting or waiting is a beat of its own that stops on arrival; nothing important happens off stage; one new thing a beat. `choices`, `pick` and the per-turn guide line say so each beat.
- `/dne theater on` shows the scene and stores choices, then stops: the first beat is the viewer's first "next" (it ran inside the opening reply).

### Added
- `{"action": "wait", "until": "19:00"}`: time passes up to the next time the clock reads that. With only hours to give, the GM guessed and the engine clock ran 7 to 12 hours off the narrated one.

### Fixed
- Theater: `pick` refuses choices stored less than ten seconds ago. Eight beats had begun within 23 to 41 seconds of the one before, in replies the viewer had not read.
- Theater: two yes/no questions in one beat (`push?`, then a token) were reported as the same question asked twice, next to "that answer stands"; the token the dice chose to spend was never spent. Yes/no questions are no longer compared, and a token question answered yes prints the `step_up` action.
- Theater: `pick` says when no oracle question has been asked for three beats (the oracle was used in beats 3 to 5 and never again, and `oracle.py event` not at all).
- `world_map.py connect` docs: rooms of one building need `--miles 0.05`; at a mile each, every walk down a corridor cost an hour of clock.

## [2.1.3-alpha] — 2026-12-01 — Third Theater playtest round

Found by two Theater playtests of 2.1.2 (Braid with the world engine on; 5e with two PCs and the engine off).

### Fixed
- `save_check.py`: the session-tail row ticked on a fresh `session-tail.md` while `verify_tail.sh` said STALE (it now judges `session_tail.json` itself); with no display and no engine it read last session's tail as this session's narration (an older tail is ignored, and the row says there is no narration on record); the state.md row ticked with only Current Situation written (Recent Events must have changed too); the graph row ticked on a node `npc.py add` made (it compares edges).
- A `track` read of a track that does not exist made a new 0/4 one with a PC's thresholds; it now answers `exists: false`.
- `turn.py finish` warned that an NPC "seems to speak" when the speech verb sat inside a noun (ถาม in คำถาม, ตอบ in คำตอบ, พูด in คำพูด).
- Short Thai names: a fitting word is now needed on both sides, so ดำรง in ดำรงชีวิต, ครืน in ฟ้าร้องครืน and the question particle ไหม are no longer taken for a character.
- Braid breaking point: a scar named in the table's language (`แผลใจ: …`) or any condition that clears at `milestone` settles what is owed; the owed scar is on every turn's view (`owed`), not only in the display's note.
- A new `fight` clears harm tracks of nameless enemies left by an earlier one (five new brothers started at "2/3"); every turn's note says when a fight is still open.
- Theater: `judge` on a 7–9 asks again in a `play:` beat (that PC is the viewer's); `pick` after a `play` says so; choices stored by an older script get their undo point; `undo` and `redo` say what they did to the dice; `oracle.py event` and `scene` take `--campaign --question` and go on the record; `status` counts oracle answers.

- `where` also gives the Location in `npcs.md` when it differs from the record's.
- A `roll` with `"secret": true` keeps its result with the GM (a faction's or an NPC's roll went out as "Party rolls …").
- `npc.py add` no longer writes an English "first met the party" sentence into a campaign in another language.
- Docs that sent GMs two ways: hidden rolls under `roll_mode: auto`; `label` (the roll's name) against `use_label` (a sheet label's +1); travel speed; what `audit` listing nothing means; the engine's harm, stress and tokens against the Party status line.

### Changed
- Theater rules: the careful move must still change the scene; 5e Inspiration is called before the roll; an Inspiration award does not name the list; a split party and a 5e round as one beat; a `play:` that cannot be done is said again in the same beat; at load, no dice question and no cold open; the oracle answers facts, not what an NPC wants.

## [2.1.2-alpha] — 2026-12-01 — Open bugs from the playtests

### Fixed
- A name was found by bare substring: ทอง "spoke" from ทองเหลือง, and เจ้าท่า was listed at every save because of a place called หอเจ้าท่า. Names are now matched with boundaries (a Latin name needs word edges; a name inside a longer known name is skipped; a short Thai name needs a boundary or a word that leads to or follows a person). A heuristic: `turn.py finish`'s speaker check, the turn context and `save_check.py` use it.
- Braid breaking point: the engine printed it and left stress at 6/6. It now sets stress back to 0 and keeps a scar owed, on every turn's note, until a condition named `Scar: …` is sent.
- `where` said "nowhere known" for an NPC with no structured day: it now returns the Schedule and Location lines written in their record.
- A fight's end (`end_when` or `fight` `end`) drops the harm tracks and conditions of enemies with no record; a named NPC's wound stays.
- `campaign_graph.py merge-node --keep --drop` joins two ids for one person (old campaigns).
- `theater.py pick --ask` says so when the same options were already asked this beat under other words.
- Session start: a turn played since the last mark makes it a new session, however soon (a new chat a few minutes later counted as the old one). Where the host names its conversation (Claude Code), the same conversation within 12 hours stays one session even after a save, so a start run again no longer resets it and un-ticks the save.
- `save_check.py`: before the header bump, the session-log row asked for last session's number.
- Tutor Mode: what to teach in a Braid campaign, where the note goes with no display, and that a note holds only what the character could know.

## [2.1.1-alpha] — 2026-12-01 — Theater mode, second playtest round

Found by two more Theater playtests: a 5e campaign with two PCs and the world engine off, and a Braid replay with undo, redo, Theater off and on, and `/dne end`.

### Fixed
- With the world engine off nothing took an undo point for a Theater beat: `theater.py pick` now takes it before a beat's first roll (unless a snapshot was taken since the choices were stored).
- `/dne theater off` left the stored choices, and a later `pick` rolled them into a scene long over. `choices`, `pick` and `play` now refuse while `theater` is off, and the command runs the new `theater.py clear`.
- Two PCs: storing one PC's next choices before the other had acted bumped the beat and gave the first a second pick. `choices` now waits until every PC with stored choices has acted (`clear --pc` drops a PC who left the scene).
- `judge` on a 7–9 sent "Accept the price?" to a party nobody plays: in Theater the cost is paid and the turn goes on. The 7–9 line of `roll` says the same.
- Oracle answers that became canon were logged nowhere: `oracle.py ask --question "…"` writes them to the Theater record.
- Session start in Theater said to store choices (overwriting a saved list) and to send `scene` "before the first turn" (refused: no open turn). It now keeps waiting choices, gives the recap and waits; the Braid checklist names the session `pool` refill.
- A `play:` typed on the display arrives as `[Name]: play: …`; the per-turn note says so.

### Changed
- Theater rules, from what the GMs had to guess: several PCs (pick for all, then resolve; an action left with nothing to act on still fails as itself); a 5e sheet with no flaw or bond (take them from the pillar and backstory, or ask the user once); a 7–9 cost is always paid; push, help, tokens and Inspiration only in a beat drawn as `drive` or `bond`; 5e slots and reactions; who answers the end-of-session questions; the audience is not told which kind was drawn; `redo` brings the beat back with its rolls.


## [2.1.0-alpha] — 2026-12-01 — Theater mode

### Added
- **Theater mode** (`/dne theater on|off`, `theater: on` in Session Flags): the user watches. The GM runs the game as usual, one beat per message (*"next"*, *"ต่อ"*); after each beat it lists what each PC might do from their own sheet (what they want, their flaw, a bond, the careful move) and `scripts/theater.py` rolls which one happens. The choices are never shown in the narration or on the display. Questions the rules would put to a player go to the same dice, unsettled facts to `oracle.py`, and the GM voices the PCs but decides nothing for them. `play: <what the character does>` lets the viewer play one beat. Every list and roll is logged in the campaign's `theater.json`; a roll is made once, and `/dne undo` drops the undone beat's rolls and puts its choices back unrolled.

### Fixed
- `save_check.py`: `graph.json`, `factions.json`, `calendar.json` and `world.md` were ticked by a write made at load (a faction turn). A row now ticks only when the file differs from the session's first snapshot.
- `sheet.py show` printed a usage die as `0/3`; it prints the die (`Sand d6`), or `gone`.
- `calendar.py`: 01:00–01:59 read "midnight"; it is "early morning".
- `campaign_graph.py add-node` refuses a second node for a name that already has one of that type (`npc.py add` had made `npc_<name>`, and a second id split the NPC's edges); `npc.py add` now prints the id it made.
- Session start says so when the engine's scene still lists last session's place and people.

## [2.0.6-alpha] — 2026-12-01 — Playtest fixes

### Changed
- `SKILL.md` is now a 5.6 KB entry (the three session rules and which file to read); the GM rules moved to `SKILL-gm.md`, which its rule 1 sends every agent to read whole. `SKILL-commands.md` and `SKILL-scripts.md` are read by section, never whole.

### Fixed
- `turn.py`: an intent missing a field (a `set` with no `thing`) crashed every `resolve` and `resume` and left the turn stuck for good. It is now refused with what is wrong, and the turn goes on.
- `turn.py resolve`: an intent sent again in the same turn (a second `where`) gave no result; it now gives its answer back, marked `repeat`.
- Braid tokens: the session refill filled them to 3; it now brings them back up to 1 and keeps any carried over (SKILL-core §1). A pool can set its own `refill_to`.
- `fact`: the place learned every fact as common knowledge, so a theft nobody saw was the whole inn's news. The place now hears of it only when no witnesses are named or with `"public": true`.
- `knows`: an NPC present in the scene also gets `common_here`, what everyone at that place has heard.
- `travel`: arriving moves the scene to the new place (no one recorded present) and says to send `scene`; later turns described the place the party had left.
- `search`, `accuse` and `make_the_case` find the case when there is only one; with more, the error lists their ids.
- A Braid fight could never end (no HP for `end_when`): `{"action": "fight", "end": "<what settled it>"}` closes any fight.
- A PC's 7–9 on a Braid `roll` (or a token step-up to it) now says to end the turn on the player's choice of cost.
- `save_check.py`: the header row waits for the session count to go up (a second session on the same day ticked it at once); a new row for `## Faction Moves`; with no display, the NPCs met are found in the engine's narration too, not only in last session's display tail.
- `tutor_mode` is session-scoped but stayed on into the next load; session start now turns it off. The second session mark of one `/dne load` (within 30 minutes) keeps the first one's start, baselines and tutor mode.

## [2.0.5-alpha] — 2026-11-26 — NPCs know only their own

### Fixed
- NPCs knew what only the player knew: an NPC quoted the grandfather's notebook from the PC's sheet (Braid), and a girlfriend appeared because a PC said so (5e). Each turn's context now lists, for every NPC in the scene, what they know of the PCs (their bond line, what they witnessed or were told) and that this is all they know; GM only. SKILL.md (both systems): a PC's sheet and past are the player's, and a character's word is a claim: what an NPC feels, agrees to or has done is hers, and no disposition, bond or graph edge changes from a PC's statement alone. The `claims` dial covers the world, never another character's mind.
- A Braid bond takes a `note` at character creation (SKILL-core), the one thing that NPC knows of the character's past.
- The campaign graph refuses a relationship that stands only on a PC's word: `add-edge` between a PC (typed `pc`, or named like a character sheet) or the `party` and a person or faction, and a `friendly` or `allied` stance, need `--anchor` (what the NPC said or did in play, or the sheet's bond line). The anchor is kept on the edge and shown as "because: …". Old graphs are left as they are.
- `turn.py finish` (and a plain `send.py` narration that closes a turn) answers with a `check` when a known NPC seems to speak in the narration but is not in the scene. A warning only, and only where the world engine runs.

## [2.0.4-alpha] — 2026-11-26 — Kit content for every genre

### Added
- **Genre-tagged kit content** (`data/content.json`, `content.py <genres>`): 73 labels, 34 pieces of gear and 69 threats, each tagged with the genres it fits. A mix draws from the union, the main genre first, with the era bans applied (`--mix-eras` keeps everything). `/dne new` step 7 (Braid) starts the World Kit from it.
- `story_gen.py skeleton --drives <genre>`: the thread that leads, when it is not the first plot genre.

### Fixed
- A horror, Thai ghost or kids' adventure world with `clues` was led by the mystery thread added for its case (since 2.0.2). `genres.py combine` now prints `--drives <genre>` on the story generator line, so the table's story leads and the case is a thread inside it.
- A 5e world set up while the campaign marker still named a Braid world: `lookup.py … --ruleset 2024` (step 7) was refused (since 2.0.3). An explicit `--ruleset` is a 5e question and passes.
- `{"action": "modules", "apply": true}` logs each change of the module set (`changed`: what was switched on and off; world.db, so undo takes it back).

### Changed (for developers)
- Module handlers declare their module with `@modules.requires(...)` instead of three lines each; `mechanics.error`, `done`, `key_of` and `log_entry` are public (were `_err`, `_done`, `_key`, `_log`); `story_gen.STRUCTURES` maps a genre to what it builds and checks.
- Tests renamed by what they test: `test_braid_drama_modules`, `test_braid_own_modules`, `test_braid_playtest_findings`, `test_braid_module_seams`, `test_braid_storygen`. New: one synthetic state.md per old save header (every format loads as d20), a `table_roll` resend test, and a spy on the 5e entry points of shared scripts (skirmish fights, rest, death saves, rest and treasure in economy).

## [2.0.3-alpha] — 2026-11-26 — Safer 5e seam

### Fixed
- In a Braid world the 5e-only scripts (`xp.py calc`, `encounter_gen.py`, `character.py`, `lookup.py`, `combat.py`) refuse even without `-c`: the campaign in play decides, as `combat.py` already did. A 5e world in play is unchanged.
- `economy.py buy` in a Braid world no longer sorts gear through the 5e SRD.
- One shared helper (`resolve.edge`, `ask`, `grade`) now prepares, asks for and grades every check in `stakes.py`, `table.py` and `story.py`; the requests and results are unchanged.

### Notes for 5e players (changes since 1.8.6 you can see)
- `save_check.py` marks ☐ on a state.md row that still holds the untouched template (it used to tick it).
- `calendar.py` accepts dusk, noon, sunrise and sunset (they used to be errors).
- `campaign_init.py` writes the `active-campaign.json` marker for every new world, the same one `/dne load` writes.
- The oracle's event-focus labels are reworded (`remote event` → `news from afar`), so one `--seed` gives the same roll with new label words.

## [2.0.2-alpha] — 2026-11-26 — Mix eras, fair clues

### Fixed
- A player who says **D&D** at `/dne new` gets classic 5e with no genre preset, as before 2.0; a 5e world never takes a preset's `when_down` (death saves stay 5e's).
- A story no preset fits writes its modules into the seed's flags (the World engine path), so they are no longer lost; a `/dne new` theme is the players' answer and is not asked again.
- `clues` without mystery in the mix (Thai ghost, thriller, kids' adventure, horror) now adds a mystery thread to the story generator, so the case it promises is built and checked.
- Era bans come from one shared vocabulary (`data/eras.json`: digital, motor, railway, firearm), match plurals, and no longer drop values over verbs like "train" or words like "electric": western and pirates now also drop tapes, recordings, data and neon.
- Players who want eras mixed on purpose (pirates with phones) get them: `story_gen.py skeleton --mix-eras` keeps every value.
- The Table Settings page no longer shows a genre menu; it keeps the modules field.
- `genres.py list` no longer crashes on a preset without `fits`, and a preset needs at least one fit.
- The kids' preset is renamed "Kids' adventure / coming of age", and a film title left the time-loop data.
- The GM's story-generator guide lists all 35 genres by kind and every genre with a ladder.

## [2.0.1-alpha] — 2026-11-26 — Any story, 35 genres

### Changed
- README: the hero says "Any story. Any genre. One engine."; a 35-genre board and a genre-mix image open the Any genre and Mix genres sections.
- `/dne new` no longer shows a genre menu. The players describe the story in their own words; the GM matches it to the presets, mixes them when the story is more than one thing, and pitches the result back in plain words (no preset ids, no plot/mood/setting/frame labels). A story no preset fits runs on plain Braid with the modules it needs.
- Every genre preset lists the stories it `fits` (creepypasta, first contact, documentary, isekai…); `genres.py list` prints them for the GM.

### Added
- 17 new genre presets (all marked early), each with its own story-generator table: survival, Thai ghost story / folk horror, psychological thriller / twist, spy, post-apocalypse, superheroes, western, kids' adventure / coming of age, court intrigue, pirates, kaiju / giant robots, crime family; and from an outside brainstorm, reviewed and normalised: portal fantasy, road trip, abyssal delve, urban occult, magic academy. Western and pirates drop era-breaking things (radios, phones, cars) from the genres they are mixed with. 35 presets in all; no new modules.
- `ANY_GENRE.md` / `ANY_GENRE.th.md`: how to prompt for the story you want, mixing genres, and every preset with example prompts.

## [2.0.0-alpha] — 2026-11-26 — Braid: any genre

First alpha of the Unrolled Engine 2.0 line: a campaign can now run on **Braid**, our own 2d6 rules for any genre, instead of 5e. Pick one to five genres at `/dne new` and the engine switches on the rules that genre needs. 5e campaigns play exactly as in 1.8.6 (pinned by `tests/test_d20_golden.py`). This release also folds in the unpublished `2.0.0-alpha.1` groundwork.

### Added
- **Braid** (`**System:** core`). Roll 2d6 plus an approach (Force, Finesse, Wits, Heart, Grit) and read a five-step ladder: critical failure, failure, success at a cost (7–9), success, critical success. The cost is named before the roll. Push for +1 at 1 stress, get +1 help through a bond, spend a token to step a result up. Harm 0–4 and stress 0–6 bring conditions; enemies have a threat 1–5 instead of stat blocks; XP comes from drives, flaws, misses and milestones, five XP buys an advance. Rules in `SKILL-core.md` (read only by Braid campaigns), numbers in `data/braid.json`, sheets made and checked by `sheet.py` (`templates/sheets/core.md`). Every check goes through one resolver, `resolve.py`.
- **Story mode** (`**System:** story`): no dice on the sheet. Every check asks the oracle (likely, 50/50, unlikely, with a chaos factor) and tokens move an answer one step.
- **Shared mechanics** as engine actions (`mechanics.py`; `turn.py help <action>`): tracks with thresholds, pools and usage dice, conditions, bonds, progress tracks and table rolls. Tracks, pools and progress show on the display's clocks panel.
- **23 modules**, switched on per campaign with the `modules` dial and `modules.py` (`list`, `show`, `check`, `rules`, `apply`). Each one is a small rule with a one-page rules text in `data/modules/<id>.md`, most with an engine action of their own:
  - investigation: `clues` (a fixed answer, checked so it stays solvable), `make_the_case` (no hidden answer: a well-argued theory becomes true);
  - fear: `composure`, `panic`, `doom`;
  - drama: `strings`, `emotions`, `labels`, `memories`;
  - jobs and fights: `position_effect`, `engagement`, `heat`, `mooks`, `gm_budget`;
  - the long road: `vows`, `usage_die`, `seasons`, `war_layer`, `contest`;
  - frames and worlds: `loop` (the same day again, rewound by the engine), `roles` (secret roles dealt under a seal anyone can check at the end), `realm` (cultivation stages and tribulations), `status_window` (a world that announces every change).
  `modules.py check` names what clashes or what a module needs; more than 8 at once is a warning.
- **18 genre presets** (`data/genres/`, `genres.py list | show | combine | apply`): mystery, heist, war, competition; cosmic horror, slasher, analog horror, romance, cozy, comedy; fantasy, hard sci-fi, space opera, wuxia, LitRPG, historical; time loop, traitor among us. Each preset lists its modules, optional modules, dials, GM moves and checks. **Mix** up to five: the first genre leads, every disagreement is named so the table can pick, two plot genres need `--drives`, and `--set key=value` is the players' change.
- **Story generator** (`story_gen.py`, `SKILL-storygen.md`): rolls a story skeleton for the chosen genres and remembers past stories so the next one differs. A mystery comes out checked: every place reachable, each conclusion backed by three or more clues in two or more places, and still solvable in at least 95% of 1000 trials that drop a third of the clues. The case goes straight to the engine (`{"action": "case", "skeleton": true}`).
- **Dials** `modules` and `claims` (`grounded`, `declare`, `open`: how much of what a player says about the world simply becomes true) in `state.md`, the Table Settings page (`setup.html`: genre ticks fill the modules box) and `campaign_version.py`.
- `/dne new` asks for genres first (step 1b), then the system: Braid unless the players ask for 5e.

### Changed
- 5e campaigns: same rules, same numbers. `/dne load` writes `**System:** d20` into an old save's header once, with a backup (`migrate_system.py`, `state.md.backup-pre-system-*`). 5e-only scripts (`character.py`, `xp.py`, `combat.py`, `encounter_gen.py`, `lookup.py`, rest and reward) refuse a Braid campaign and say what to use instead.
- `table.py case` takes a story skeleton; `search` says where a found clue points; `accuse` tells the GM who did it. A case without places is unchanged.
- `subsystem.py` runs contests (race, countdown, concession) and `upkeep` stocks usage dice, both only in a Braid campaign with that module on.
- The oracle's event-focus labels are in our own words (same table and odds; `remote event` now reads `news from afar`).
- `oracle.py scene` (`/dne oracle scene`) draws its two words from the Ironsworn Action and Theme oracles (CC BY 4.0, credited). The old word lists had no known source, so they are gone; the same `--seed` now gives different words.
- NOTICE and the SRD data files (`_meta.license_attribution`, written by `build_srd.py`) carry the official SRD 5.1 and SRD 5.2.1 attribution statements word for word. New `THIRD_PARTY.md` lists every outside source, its required credit, licence and files.
- Versions may carry a pre-release tag (`2.0.0-alpha`): `bump_version.py`, the version lockstep test, `campaign_version.py` and `/dne update --check` order them as semver does (`2.0.0-alpha` < `2.0.0-alpha.1` < `2.0.0-alpha.10` < `2.0.0`).

### Notes
- **Alpha.** Numbers marked *(default)* in the rules are our starting values, not tested at many tables; expect them to change before 2.0.0. Wuxia, LitRPG, analog horror and competition are marked **early**: their rules are our own design with the least play behind them.
- Braid's rules and every module are written in our own words. Mechanics borrowed from other games are credited in `THIRD_PARTY.md`; Braid claims compatibility with no other game.
- Not yet: a Braid sidebar on the display (harm, stress and tokens show on the clocks panel only); automatic token refill (the GM sends `pool refill`); a dial page for every preset dial (the page fills only `modules`).

## [1.8.6] — 2026-11-25 — Nothing left out of the log

### Fixed
- A session whose save only bumped `**Session count:**` lost everything that happened in it (a won S-rank gate, two level-ups, pacts), and the next GM argued with the player who remembered it. `/dne load` (`gm_guide.py start`) now opens with a **LOG GAP** step when the header counts a session that has no `## Session N` entry in `session-log.md` / `session-log-archive.md`; `save_check.py` ticks the session-log row only when the entry for the current count exists, checks the header's `**Last session:**`, and lists earlier sessions with no entry; `/dne end` finishes by running `save_check.py` again. SKILL.md: a player's memory of past play is evidence, not a claim to argue with.
- `campaign_graph.py scene-context` no longer fails when one `--present` name is missing from the graph: it warns with the `add-node` command and answers for the rest. `npc.py add` puts the new NPC in `graph.json` (when the graph is set up), and `npc.py check` names NPCs that are not in it.
- `economy.py rest` says the clock did not move and names the `calendar.py rest` command to run (the rest stays split: sheets in one script, the clock in the other).
- `character.py hero` accepts `--reason`.
- `verify_tail.sh` reports a tail written before this session's `/dne load` as STALE (exit 1), so last session's beats are not passed off as this one's.
- `calendar.py set --hour` takes minutes (`--hour 8:10`).

### Changed
- `npc_rename.py` draws from a larger name pool (120 first names, 100 surnames), so renamed NPCs repeat less.

## [1.8.5] — 2026-11-24 — Prompt improvements

### Changed
- School-age characters may have a children's-story crush by default: saying they like each other or are going out, blushing, walking home together, friends teasing. Never a kiss (cheek included), never holding hands or other romantic touch, never a word about their looks or bodies in that light, never with an adult; the `content` / `romance` dials never raise it. Everything else in the under-18 rule is unchanged.

## [1.8.4] — 2026-11-24 — Checked on Windows again

### Fixed
- `tests/test_living_world.py` closes the store after each query: on Windows an open `world.db` stopped the test's temporary folder from being deleted. CI gains `windows-check`, a Windows run started by hand (`gh workflow run windows-check -f ref=<tag>`), since Windows is no longer in the regular matrix; 1.8.1 and this release pass it.

## [1.8.3] — 2026-11-24 — The bridge playtest, by script

### Added
- The plan's section 7 playtest (the bridge at Millbridge) is played by script in `tests/test_playtest_bridge.py`: from one save, three rested days leave a held caravan and an empty market traced to the shut bridge; opening the bridge first gets the flour in at a lower price and the road's state becomes news; a split party waits for the player who has not said what they do, and their word reaches the Guild. The engine's numbers (`turn.py metrics`) come out as the playtest asks. What it cannot do is ask real players what they changed: that part stays for a real table (`docs/world-engine-playtest.md`).

## [1.8.2] — 2026-11-24 — Off-screen lives, tested end to end

### Fixed (1.8.1)
- The engine's block in `state.md` no longer resets the save reminders: the file keeps the modified time the GM gave it, so `SAVE DUE` still counts the turns since the GM last saved.
- "Coming up" in that block lists only what someone set in motion (events with text), not the world's own daily rhythm.
- CI: Windows jobs are dropped from the release matrix (they took about eight minutes); the ASCII-locale job keeps the encoding checks.

### Added — Living World plan, PR 5: the whole loop, tested end to end
- `tests/test_living_world.py` drives the normal way in, one new process per step as a fresh agent would: a seed through `campaign_init.py`, a turn that changes the world, a month passing, then the save read back (`status`, the engine's block in `state.md`, `turn.py log`). Two worlds of different shapes (a forge town with duties, a market and a caravan; Hollow-9) each run 30 days with no model call: nothing due is left behind, no material is used twice. From one save, a free run and one where the players shut the road differ, and the difference traces to the closure (a cancelled event with its reason, cancelled work naming the condition, less iron). A month stopped by a crash halfway through resumes to the same world; an undo takes the month back.


### Added — Living World plan, PR 4: NPCs and factions work and change plans off-screen
- **Duties.** An `agent` can have duties (`rules.py`): when free, they take the highest-priority one they can do now, as far as *they* know. A rule's `unless_known` facts are read from the agent's own beliefs (`knowledge.py`), so a false rumour changes a plan and the truth does not reach anyone who has not heard it. Work put on hold comes back before anything new.
- **Plans that change midway.** When the actor of a task under way learns one of those facts (`on_learn`) or is called away (`on_actor_gone`), the rule decides: postpone (materials back; it starts again when it can), cancel, or hand it over to someone free who can do it.
- **Appointments are commitments.** An agent with a place of work (`at`) is away from it whenever `routine.py` puts them elsewhere (an appointment, a schedule block): their work there waits or goes on without them, as its rule says. A fourth answer, `ask_help`, puts the work on hold until someone free who can do it comes to help.
- **Quiet and small over a long run.** Routine choices and finished routine work are not announced (only cancelled, postponed, handed over or stopped work is); a finished duty becomes a count on its agent (`done_count`), so a season of daily work stays a handful of records. A duty whose `cancel_if` holds is passed over with that reason instead of being started and cancelled again and again. `wait` says plainly when a busy world stopped at its batch, and how many minutes are left to run.
- **Seeds are checked for what the rules point at:** a rule spending from a store nobody creates, or a duty naming an undeclared rule, comes back with its place in the seed.
- **Reasons on record.** Every choice keeps what was chosen, why, and each duty passed over with its reason; a hand-over records who, to whom and why. A faction is an agent too (`holder: "faction:<name>"`), planning from its own beliefs. Any action that takes no time (a belief, a store filled, someone sent away) makes the agents look again.

## [1.8.1] — 2026-11-24 — A world that is ready to run, and runs its own work

### Added — Living World plan, PR 3: each campaign declares its own rules of work
- **`scripts/rules.py`.** A world says what work it has (`rule`: who may do it by skill or right, the conditions it needs, what it costs, how long it takes, what it gives or sets, what cancels it), who can do it (`agent`) and what there is to do it with (`store`). A `task` is that work under way: `blocked` while something is missing (and started by itself when it turns up), `started` with its materials *reserved*, `done` when its time is up and its conditions still hold (materials used once, gains added), or held `blocked` with its materials until they hold again; `cancelled` the moment a `cancel_if` is true, materials given back. Every change is logged with its reason and what caused it (a finished task that unblocks another is named as the cause). Tasks are looked at in a fixed order, and none changes status more than four times in one look, so rules cannot loop. Conditions are the scheduler's own, now with `at_least` / `at_most`. Tests run two worlds with different rules (a forge fed by a coal haul over a road that can close; a ferry that cannot land in a flood) on the one clock, and a month at once equals a month of days.

### Added — Living World plan, PR 2: a change to the world and its record are one command
- **`turn.finish` records what the narration stands on.** For a turn with engine actions it stores which actions ran and which events they applied (`things` kind `turn_record`, returned as `committed`), stages the engine's block in `state.md` in the same transaction, writes it, and only then sends the narration. A crash between the record and the file is finished by the next reader (crash point `after_commit_before_apply`), and the narration still goes out once. A turn with no engine action closes as before and writes nothing.
- **The engine's block in state.md.** Between `<!-- unrolled:world -->` and `<!-- /unrolled:world -->`: in-world time, what is coming up (GM only), shut roads, markets running low, each settlement's day, machines down, rota and pacts, and the last engine turn. It is rebuilt from world.db at every such finish; an edit inside it is replaced; every other line of state.md is the GM's and is never touched. `/dne undo` takes the store, the queue and the block back together.
- **Who owns what.** The docstring of `scripts/world_db.py` lists where each fact is written with the engine on (time, the queue, roads and markets, factions, character sheets, the story, state.md).

### Added — Living World plan, PR 1: `/dne new` makes a world that is ready to run
- **`scripts/campaign_init.py`: one seed, checked, then built.** The GM collects what `/dne new` decides (flags, ruleset, World Kit, calendar, map, NPCs, factions) and the world's starting state as engine actions (`setup`: roads, markets, settlements, appointments, what is already in motion) into one versioned seed (`seed_version: 1`). `--check` reports every problem with its place in the seed (`setup[1].between[1]: unknown place 'Atlantis'`, `npcs[1].cr`, `factions[0].rivals[0]`): duplicate names, broken references, actions the engine does not have, a system switched on without the data it needs. Building runs the same scripts the step-by-step path uses (templates, `calendar.py`, `faction.py`, `npc.py`, `campaign_version.py`, the turn runner) in a staging folder and moves the campaign into place only when every step worked: a failure leaves nothing behind and can be run again, and an existing campaign of that name is never touched. The result is plain Markdown and JSON plus `world.db`, and its days can be run at once by any agent that opens it.
- The build sends nothing to the table's screens and leaves no open turn, whatever display the seed chose; NPC names are recorded in the name registry; a flag the engine does not read, or a name another campaign uses, comes back as a warning.
- `/dne new` asks a fourth question, whether the world should live on its own; `No` keeps the classic path. `world_migrate.py register` creates the store for a campaign (shared by `enable` and `campaign_init.py`).

## [1.8.0] — 2026-11-24 — A community that keeps itself alive

The engine has a name now: the **Unrolled Engine**, DnE's d20 engine with a 5e SRD core (README).

### Added — the world engine (`world_engine: on`, experimental)
- **A community that keeps itself alive (`scripts/community.py`).** A settlement holds five kinds of state and nothing else: resources (stores and what people use a day), the condition of things (machines that wear with use, fail at zero, and have a backup), people and their skills (duties, who is away, who learns from whom) with offices that sit in an institution, not a person (the council seal, the workshop keys, each with a line of succession), work in progress (repairs, hours done, what blocks them), and agreements in force (a pact, a rota, a standing order). One event a day, no dice: the workers on rounds see what the machines they watch look like, a request goes to the council, the council rules by its written rules (or by the GM's ruling, `community_decide`), the person with the skill does the repair, or the next best at half speed while their own work goes undone, a less vital machine is stripped for parts in an emergency, a shortage brings carrying, a rota and households moving, a neighbour offers a pact. What the trouble made stays after it: the rota, the pact, an apprentice who learned, a parts buffer. Every notable change writes a chronicle row — who did what, why they could, what it left — and ordinary days write nothing. `community` reports a settlement and its chronicle; arriving at one, the `[[GM note]]` says what changed since the party was last there; with the party present the council stops the clock once to let them weigh in. Template `templates/community-hollow-9.json`: Hollow-9, seven people, two air filters, a water pump, a grow-house and a neighbour, Deepwell. Tests run it for 30 days three ways from one save: as it is, with the mechanic away, with spare parts stocked beforehand; and check a month at once equals thirty single days.
- `world_migrate.py disable` writes settlements and their chronicles into `world-export.md`.
- **Workers are NPCs.** A worker whose appointment, schedule or last known place puts them elsewhere is away from the settlement for that day (the chronicle says where and why, and the next in line takes their office); `where` answers for a worker routine knows nothing else about with their settlement.

- **Who takes over.** A machine whose watchers are all away is read by whoever present repairs best (and whose own work is least missed); an approved service stops the machine only once the parts and hands are ready, so it keeps running (and wearing) until then; a GM ruling on a matter is used once.

Known limits: one settlement's own economy; the neighbour is a record, not a second simulated community; workers are not created as `npcs-full.md` records; no link to a `trade` market at the same place; in a world with no map the party is never "at" a settlement, so there is no council stop and no arrival line (use `community` to read it).

## [1.7.1] — 2026-11-24 — Closing what 1.7.0 left open

### Fixed — the limits 1.7.0 listed (world engine)
- **Caravans trade on the way.** `caravan` takes `stops`: at each market on its road it sells and buys what that stop's plan says, against both sides' stock and coin, before going on (`caravan_stopped`).
- **Cones.** `area` takes `"shape": "cone"` from `at` toward `to`: as wide as it is far, the origin's own square left out, and a wall still shelters whoever is behind it.
- **Appointments can cost something.** `appointment` takes `"cost": {"payer": "<faction>", "wealth": 1}`: paid from the faction's stats when the NPC sets out; if it cannot pay, the NPC follows `otherwise` and the reason is on record.
- **Shadow mode compares.** After `shadow --intents`, resolve the same thing by hand and run `world_migrate.py -c <campaign> compare`: file by file, where the engine and the GM agree, differ (with the lines), or only one of them changed something. The record lives in the runtime folder; the campaign is not touched.
- **Time moved around the engine is caught.** On a host with no hooks the GM can move the calendar without the engine. The next engine turn's `[[GM note]]` says how far the clock moved outside it, that what was due meanwhile has not happened, and the fix: a zero-minute `wait` runs everything overdue without adding time; `calendar.py set` records a plain correction.

Still a limit: on a host with no hooks a GM that skips the scripts entirely is only caught when it moves the clock; other hand edits are its own.

## [1.7.0] — 2026-11-24 — A world that moves, a GM that listens

Two things in this release. The first is on for every campaign: the Game Master is told more by the scripts it already runs, and watched by a style guard. The second is the **world engine**, off unless a campaign opts in (`world_migrate.py -c <campaign> enable`), and experimental: it implements the twelve steps of the world plan.

### Added — for every campaign
- **Storytelling tools for every campaign (`scripts/story.py`).** The `[[GM note]]` now carries: a **style guard** (repeated openings and phrases in Thai or English, every turn ending on a question, a PC's feelings narrated for them, a line past the moment to stop, a phrase the world's `narrative_dna.taboo_cliches` bans); **what an NPC wants** when the input names one; a **creative spark** every few turns (two oracle words, a camera move, a paint-the-scene question, a devil's bargain, a strange rule for the place) that the GM is told it may drop; and a **pacing** nudge after three scenes of one tone (`send.py --tone`). New dials `sparks`, `style_guard`, `storyteller` (pulp, noir, banter, dread); `narrative_dna` in the world kit. `SKILL.md` gains "Telling it well".
- **Display: handouts, clocks, a voice per NPC.** `send.py --handout letter|news|poster|terminal|intercept|artifact --title …` shows a document as the object itself; `push_stats.py --clock "The alarm" 3 6` shows segmented progress clocks; an NPC's `**Voice:**` (picked and kept by `npc.py add`) is the voice the display reads their lines in.
- **NPCs are created for real and grow with time.** `scripts/npc.py add` gives a character a full record the turn they appear: the `npcs.md` row and an `npcs-full.md` entry with fair stats for their CR, aliases, and a `### History` (background, how they met); the GM writes the prose. `npc.py advance` grows an NPC who has been away: CR/Level, HP and AC go up (never down) and History gets a line about what they did. `npc.py check` lists records that are unfinished, incomplete or due to grow; `save_check.py` and the session-start checklist run it.
- **Two new dials** (Table Settings, Session Flags): `engine: full|light` (how much of play runs on the rules scripts) and `npc_growth: off|slow|normal|fast` (a step every 120 / 60 / 30 in-world days).
- **The in-world clock is checked.** `IN-WORLD CLOCK OUT OF STEP` when the date on the display is not the calendar's, with the command for each side: NPC growth and faction turns count from `calendar.json`.

Switches: `style_guard: off`, `sparks: off`, `engine: light`, `npc_growth: off` in Session Flags (or Table Settings).

### Added — the world engine (`world_engine: on`, experimental, opt-in)
- **World engine, opt-in (`world_engine: on`; world plan PR 2).** `scripts/turn.py` runs a turn as begin → resolve → wait → finish over a per-campaign SQLite store (`world.db`): the same input never opens a second turn, a roll is made once, a message reaches the display once (stable message ids), and `status` / `resume` pick up a turn after a crash or a compaction. The display's own scripts carry the lifecycle (`autorun_wait.py` and `check_input.py` begin the turn, a plain `send.py` narration closes it); chat mode waits on no background process. First actions: `roll` and `ask`. Off by default: nothing runs and no file is created.
- **Undo covers companions, and an undone turn cannot come back (world plan, PR 1).** `turn_snapshot.py` now captures, fingerprints and restores the whole `companions/` folder (a companion who joined after the snapshot is removed and returns on `redo`), `npc-timeline.json` and the session-log archive. Every undo and redo starts a new timeline (`timeline.json` in the runtime dir): queued player actions and open dice requests are dropped, and a late message or roll for them is refused with "The story was rewound". The script tells the GM which companion agents to restart. Snapshots from older versions still open and leave the table's companion sheets alone.
- **Scene context at the start of every engine turn (world plan PR 3).** `scripts/scene_context.py` gathers who the turn waits on, conditions in force, the place and who is present, who the input names (a nickname in any script finds the same record as the full name; "him again" resolves to the last person named, or the GM is told to ask), what just happened, the table's rules, then graph relationships and lore while the budget lasts. A player's view holds only what that character was told (another player's whisper is absent, not shortened); companions see public events. The whole `[[GM note]]` now has a length cap: what is due is never cut.
- **In-world time and a consequence queue (world plan PR 4).** `scripts/scheduler.py`: `advance` is the one way time passes in an engine campaign. Events carry a stable id, a due minute or a trigger (the party enters a place, a state becomes true), preconditions, a cause and an audience; a failed precondition cancels the event with the reason on record. Same-minute events run by priority then id and read the state the minute began with. Work is batched with nothing skipped. Faction weeks and timed effects ride the same clock, each event with its own seeded dice, so crossing 70 days in one step or in 70 gives the same world and no catch-up cap applies. `calendar.py advance` goes through it; `calendar.py set` is a correction that runs nothing. New actions: `wait`, `schedule`.
- **Rests and journeys the world can interrupt (world plan PR 5).** `scripts/journey.py` adds the engine actions `rest` and `travel`. Time passes once, through the world clock. An event queued with `"interrupt": true` or a closed road stops the party at that minute and the turn waits for a decision (rest: continue / restart / stop; travel: continue / back / stop), then the rest of the plan is worked out again. A rest grants its benefit only when complete (2014: an abandoned long rest gives nothing; 2024: an hour or more counts as a short rest); who rests and who keeps watch is explicit. A journey is walked leg by leg: a place is marked visited and becomes the party's location only on arrival, and events waiting at a place fire when the party enters.
- **A bridge, a caravan and a market (world plan PR 6).** `scripts/trade.py`: a route has an owner and is open, tolled or closed (`route`); a market has stock, a fair price, a target and what the town uses each day (`market`), with a price that states its reason (`5 cp base × 2.0 (5 in stock, 10 wanted)`); a caravan (`caravan`) leaves on time, travels the map's roads, learns of a closed stretch by reaching it, reroutes or waits and tries again, and sells into the market on arrival. Characters `buy` and `sell` against real stock and coin: the last item goes to one buyer. A faction's finished goal can change who holds a road (`on_success`), if it has the strength and pays the cost. What the party can see is addressed to them; the rest goes to the GM.
- **Witnesses, news and belief (world plan PR 7).** `scripts/knowledge.py` separates what happened (`fact`) from what each holder thinks happened (`belief`: holder, claim, source, when learned, confidence, and what they believed before). Only witnesses know a fact; `news` carries it to someone else by messenger, rumour, phone or radio (the last two only in a world whose kit has them), each line its own event that `intercept` can stop or delay without touching the others. `heat` is one faction's attention in one area and rises only on a fact that faction has heard of; it says when they may question people or seek an arrest. `knows` lists what a holder actually knows, with sources. The scene context shows what the place the party stands in has heard.
- **NPC routines and factions that decide (world plan PR 8).** `scripts/routine.py`: an NPC can have a structured day (`npc_schedule`, with exceptions; the prose Schedule stays until the GM sets one) and appointments (`appointment`): they leave in time to arrive, cannot be booked into two places they could not travel between, follow their `otherwise` plan when they know the road is shut, and walk into the closure and turn back when they do not. Arriving, they meet who is there: news passes and a relationship is written to the graph. `where` answers where an NPC is at any minute. A faction's week is chosen from its own brief (`faction_brief`): rest, defend, negotiate a truce, postpone or carry on, by rule or by a submitted `faction_intent` that the engine checks for legality; the choice and its reasons are stored and replayed. A route's state is now news: both ends know at once, everyone else has to hear of it.
- **Preparation and prevention change the story (world plan PR 9).** `scripts/stakes.py`: story beats can be registered with the conditions they need (`beat`); when the players remove one (`set`, or anything else that changes the world, time included) the beat closes with its cause on record: `prevented` under `beat_policy: players_can_prevent`, `needs_revision` under `must_land`. `situation` records what each side wants, what limits them, what they would trade and what happens if nobody acts; `judge` rules on a plan against those facts: no risk left means success with no roll, a remaining risk must name what changes on failure (and what a failure opens up), and "success at a cost" stops the turn until the player accepts or refuses the price. `reward` pays table XP once per encounter for the whole plan. New dial `beat_policy`.
- **Spotlight, cases and what the players gave meaning to (world plan PR 10).** `scripts/table.py`: the engine notes who drove each action and tells the GM when a character has gone several turns without one; `group` collects what each member does and waits for anyone who has not said. A `case` holds the truth and its clues: `search` finds what is plainly there without a roll (a roll changes how long it takes and how much more turns up) and sends it to that player alone, `tell` shares it, `accuse` records a theory without making it true. `notice` sends each character the detail their own expertise would catch, each to their own phone. `remember` keeps a promise, gift, in-joke, habit or personal goal with its owner, who knows it and where it belongs; when its person, place or time is in the scene the GM is offered it as an opening (warm ones are never clues), and `payoff` rests it so it is not worn out. Nothing is forced: an opening left alone stays open.
- **Fights that use the map and end when the scene is settled (world plan PR 11).** `scripts/skirmish.py`: a `fight` states its objective and what ends it (`end_when`: someone reaches a square or zone, goes down, a side is beaten, a round passes); it is over when that is true, whatever HP is left. Line of sight and cover come from the grid, or from named zones for a fight told in words. `advise` lists what an enemy can really see and reach (an attack that needs sight never picks someone behind a wall) with moves its orders and the objective suggest. `move` checks the path and speed and gives a reaction to whoever's reach is left, asking the player when it is theirs; `spend` enforces one action, bonus action and reaction a round and limited resources; `damage` applies immunity, resistance and vulnerability to HP and reports the concentration save and the morale check; `area` finds who is caught and who a wall shelters. Set pieces: `props` that work once and `round_triggers` that fire as rounds pass. `cover_rule: off` turns cover off.
- **Supplies, season and weather; a fuller market (world plan PR 12).** `scripts/upkeep.py`, on only with `survival: on`: the table chooses what to track (`upkeep`: food, water, fuel, coin for wages, anything with a daily rate; things spent by the piece go through `use`). Stores fall exactly as in-world time passes, the same for one long skip as for the days taken singly, and a journey or rest stops with a decision when a store reaches `warn_days` of supply and again when it is gone. `worldkit.json → climate` gives seasons, daylight and daily weather that lengthen journeys, shorten sight in a fight and change how fast supplies go (`conditions`); an overloaded party travels half as slow again. Markets can produce (`makes`), receive regular deliveries (`restock`), carry a transport surcharge on goods a caravan brought (shown in the price's reason), ration when stock is low and buy on credit when short of coin. Campaigns that never turn survival on are unchanged.
- **Engine actions for the table's own tricks:** `flashback` (preparation told when it is needed), `bargain` (advantage for a certain price, chosen before the roll), `place_rule` (a strange, testable rule of a place and every ruling made on it), `clock`. A finished `rest` offers a campfire question from the characters' own Bonds and Flaws. `turn.py metrics` gives playtest numbers; `turn.py log` / `replay` record and replay a session.
- **Bringing an existing save onto the world engine, and off it (world plan section 5).** `scripts/world_migrate.py`: `inspect` is a dry run that lists every character with a stable id (two NPCs of one name stay two; names in any script are aliases of one record), what is unclear (an alias two records share), NPC schedules still written in prose and waiting for the GM, and the three things enabling would change. `enable` copies the whole campaign to `.world-backups/` with a manifest before turning the engine on, and converts nothing. `enable --shadow` and `shadow --intents` let the engine be watched first: it logs the context it would have given and runs actions on a throwaway copy, so nothing is spent twice. `disable` finishes or parks the open turn, writes `world-export.md` (what is queued, markets, routes, beliefs, threads …) for playing on by hand, and keeps the store for later. `restore` says how many turns and in-world days would be lost before it goes back, and keeps the state it left as a new backup.

Known limits: caravans trade only at their destination; areas are spheres, cubes and lines (no cones); an NPC's appointment carries no cost; shadow mode runs actions on a copy and logs context, it does not diff the GM's own result. On a host with no hooks, a GM that answers without running the scripts skips the engine for that turn. Not yet verified by a playtest with real players (`docs/world-engine-playtest.md`).

### Fixed
- **Undo left the display on the undone turn.** Snapshots listed the display's files as `.stats.json` and `.log.json`, which never existed; they are `stats.json` and `text_log.json`, so the sidebar and feed are now restored with the turn.
- **A GM that reads no docs played without the engine.** In one session a GM ran 30 turns with only `send.py`, `push_stats.py` and `autorun_wait.py`: fights won by narration, XP typed onto the display, nothing written to disk, `/dne load` done from memory. The rules now travel in the output of those scripts (`scripts/gm_guide.py`), with real paths and line numbers:
  - **Fights:** every player action comes with how a fight is run (`combat.py init` so each enemy has HP and AC, `combat.py attack` per attack, a typed d20 passed as `--roll`).
  - **XP:** `XP NOT AWARDED BY THE ENGINE` when a PC's XP on the display or sheet is above what the sheet held at session start plus this session's `xp.py award` rows, with the command that fixes it.
  - **Saves:** `SAVE DUE` once 10 player turns (`DNE_AUTOSAVE_EVERY`) passed without `state.md` being written, repeated until it is. Agents without a Stop hook had no autosave at all.
  - **Load:** `push_stats.py --set-campaign` marks the campaign active itself (the marker was left stale, so `save_check.py` dated the session wrong) and prints a `SESSION START` checklist: what to read again and which scripts to run.
- **Player actions in a non-Latin script on a console that is not UTF-8.** `autorun_wait.py` now writes UTF-8 whatever the console's encoding.

## [1.6.4] — 2026-11-24 — The game keeps going

### Fixed
- **Autorun froze after a declined or blocked reply on agents without hooks (Antigravity).** A turn that ended in a chat-only reply left no wait loop, and only Claude Code had a backstop (the Stop hook). New `display/autorun_watchdog.py` runs as a second background task and wakes the GM with `AUTORUN STALLED` when a player action has waited 90 seconds (`DNE_AUTORUN_STALL_S`) with nothing listening. `autorun_wait.py` now ends its output with a `[[GM note …]]`: how to end the turn, and to start the watchdog when it isn't running.
- **`/dne save` skipped relationships unless the players asked.** `save_check.py` ticked the relationship rows as soon as `npcs.md` was touched for any reason. Those rows now never tick themselves: the GM answers them NPC by NPC, with each NPC's current attitude shown.
- **Display jumped to the start of the story after switching tabs on a phone.** Each reconnect appended the replayed log under the transcript already on screen and smooth-scrolled across it. A replay now replaces the transcript and lands on the latest text in one step (or where the reader had scrolled to).
- **Rules a GM never read.** An agent that read only the top of `SKILL.md` never saw the `/dne save` procedure, the relaunch rule or the adults-only rule. `SKILL.md` now opens with four rules for the whole session: read every file to the end, read a command's section before running it (`save_check.py` for saves), never end an autorun turn without the wait loop, and romance only between clearly adult characters.

## [1.6.3] — 2026-11-23 — Narration always reaches the display

### Fixed
- **Narration that never reached the display.** When the GM answered player actions only in its chat (no `send.py`), the players saw nothing. `autorun_wait.py` now notices, on its next launch, that no narration arrived since it handed out the last actions, and tells the GM at once to send it (`NOT ON THE DISPLAY`). It warns once per turn; the Status panel's `/doctor` reports `last_narration_at`.

## [1.6.2] — 2026-11-23 — Examples in Table Settings

### Changed
- **Table Settings shows an example for each choice:** one scene per setting, and what the GM does with it at the option you picked.

## [1.6.1] — 2026-11-23 — Table Settings in English

### Changed
- **Table Settings page is in English**, matching the rest of the display.

## [1.6.0] — 2026-11-23 — Set the table your way

### Added
- **Table Settings page.** `display/setup.html` (at `/setup` when the display runs, and under Settings → Table Settings): tick every dial, press copy and paste the text to the GM, who writes it to Session Flags. It works on phones and as a plain file, and takes current values as a query string.
- **Four new dials:** `companions` (quiet/normal/chatty), `rolls` (few/normal/many), `show_dc` (on/off) and `turn_end` (open/options).

### Changed
- **Pacing you can feel.** The `pacing` dial is now `adventure` | `mixed` | `slow` (old `downtime` = `slow`), with a concrete limit on how often unasked trouble arrives: every scene, once per scene, or at most once per in-world day. Standard 6 says outright that a turn which just answers the player is a complete turn. `/dne new` asks about pacing, players can say "slow down" mid-game, and the world update audit adds `pacing:` to old worlds.
- **Romance is for adult characters.** Romance and intimacy at every `romance` setting need characters who are clearly adults and characters of unclear age count as under 18. No romance between family members. The GM cuts away and keeps playing.

## [1.5.0] — 2026-11-23 — A table that keeps playing

### Changed
- **CI is quick on every push** (ubuntu + the ASCII-locale job, about a minute). macOS, Windows and
  Python 3.10 run on release tags (`v*`) and on manual runs, so every release is still tested on all
  of them.

- **Display text is faster, with a "Show all" button.** Typing runs at 14 ms a character by default
  (was 36); Settings → Type Speed cycles Normal / Fast / Instant / Slow and is remembered per browser.
  While a long passage is still typing, a **Show all** button above the input shows the rest at once.
- **Display, Plain look:** Codex and Bubbles are a quiet toolbar at the top of the reading column
  instead of boxed buttons floating across the sidebar's edge.
- **New icon set.** Every display icon (block badges, the 13 class icons, sheet sections, HP/XP, the
  corner logo, favicons and app icons) is redrawn as one family of thin-line SVGs in a slate tone that
  reads on light and dark; the old PNG artwork is gone (4 MB lighter).
- **Display on a phone (Plain):** the top bar is one row of icon buttons (party, Codex, Bubbles | dice,
  settings, DM help, phone) with the scene name below it; Settings and Dice open as solid bottom
  sheets; settings rows share one style. The desktop rail uses the same icons.
- **Suggested-action chips are gone**; they took room from the story and the input.
- **The Codex reads like a page, not a markdown file.** Entries render their markdown (lists, bold,
  `code`, tables) instead of showing `**` and `-`; NPCs show a name with the role beneath; empty tabs
  say what will appear there. In the Plain look it is a calm reading panel with underline tabs.

### Fixed
- `autorun_wait.py` on Windows left `.autorun-waiter.json` behind (deleted the file while it was
  still open), so the Status panel could report the GM as listening after the loop ended.
- **Running the tests no longer touches a live game.** Tests posted to the display at
  `localhost:5001` and wrote the runtime `stats.json`, so a test run during play put test characters
  (Aldric, Bob, Reaper…) into the real party, and a phone that picked one got "error 403". Scripts
  now take the display address from `DNE_DISPLAY_HOST`, and `tests/conftest.py` points it, the runtime
  dir and the data dir at a throwaway sandbox.
- A phone whose character isn't in the current party now says so instead of "error 403".
- **iPhone: text and buttons no longer run past the screen edge.** Closed drawers were parked just off
  the right edge, and iOS widened the page to include them; on phones they are now clipped in place.
- The input field re-measures once the Thai webfont loads, so it no longer keeps a blank extra line.
- **`/dne save` works from a checklist.** `save_check.py` lists every part of a save, ticks what was
  already written this session (file times since `/dne load`) and names the NPCs who appeared in this
  session's narration, so relationships (npcs.md Attitude, state.md NPC dispositions, the graph) are no
  longer the part that gets skipped. The save procedure runs it at the start and the end, and the save
  summary must explain every unticked item. NPC entries gain `**Aliases:**` (the names used in play,
  e.g. a Thai spelling) so the check recognises them.
- **The Codex updates live** while it is open (every few seconds, without losing your scroll), and the
  Game Master now writes relationship changes and new NPCs during play rather than only at save.
- **The game doesn't stop.** `autorun_wait.py` registers itself while it waits
  (`.autorun-waiter.json`). In Claude Code the Stop hook now refuses to end an autorun turn while the
  display is up and nothing is waiting for players, and tells the Game Master to relaunch the loop.
  On every agent, the display has a **Status** panel (Settings → Status; on a phone ⚙ → Status) that
  checks the display, campaign, party and whether the GM is listening, explains what to do, and
  **resends** actions that got stuck (`GET /doctor`, `POST /doctor/retry`). A phone whose sent action
  isn't being picked up now says so ("the GM isn't listening right now — tap for Status") instead of
  "sit tight" forever.
- **Autorun no longer stalls after a declined request.** The Game Master is told that every autorun
  turn ends by relaunching `autorun_wait.py`, and that a refusal or redirect goes to the display as one
  short out-of-character line (`send.py --tutor`) before the scene continues, never only to the chat
  the players can't see.
- Codex NPCs: a table's header and `| --- |` separator rows were listed as people (`------ — ------`),
  and player characters appeared among the NPCs. Long entries are cut at a line break, not mid-word.

## [1.4.0] — 2026-11-23 — Living worlds, table limits, world versions

### Added
- **Ideas from Worlds Without Number** (our own numbers and text; `SKILL-table-rules.md` §9–11):
  - **Faction turns** — `faction.py`: Force, Wealth and Influence (1–5), Stability, a goal on a 4/6/8
    clock and rivals. `faction.py turn` at `/dne load` plays one turn per in-world week since the last
    (at most 4): each faction regroups, strikes a rival or works on its goal, and the printed lines go
    into `## Faction Moves`. `adjust` applies what the party did; `factions.json` is snapshotted with
    the other campaign files.
  - **Morale and Instinct** — `tracker.py enemy morale` (2d6 above the creature's morale = it flees,
    surrenders or parleys; 12 never breaks) and `enemy instinct` (d10 at or under instinct = it acts on
    its nature this round). World Kit monsters can carry `morale`, `instinct` and `instincts`;
    `enemy set --kit` copies them. `enemy advise` now points at the morale roll.
  - **Place tags** — `tags.py roll`: two tags for a town, district, ruin or court, each with an enemy,
    a friend, a complication, a thing and a place. 20 generic tags ship in `data/place_tags.json`; a
    World Kit's own `place_tags` come first.

- **Every world knows its version.** `/dne new` writes `dne-version.json` with the engine version the
  world was built with. At `/dne load`, `campaign_version.py check` compares it with the running engine
  and, when the world is older, shows what's new and asks the players whether to update the whole world.
  `campaign_version.py audit` lists everything to bring it in line: missing sections in state.md,
  world.md and character sheets, new Session Flags, World Kit errors, warnings and new optional fields,
  untracked factions, calendar and graph. Worlds made before this release count as older. Saying no
  is remembered until a newer version arrives.
- **Content level and safety tools.** A `content` Table Dial chosen at `/dne new`: `standard`, `18` or
  `20` (graphic violence, gore, horror and dark themes on screen; the table confirms its age). Sex stays
  off-screen at every level and hard limits never move. `lines` (never appears) and `veils` (off-screen
  only) are asked at the same time, and any player can stop a scene with `x`. `SKILL-content.md`
  tells the Game Master how to run `18` and `20` at full strength: concrete, consequential violence and
  horror with no disclaimers or softening, and an in-fiction cut-away for any single detail it won't
  write instead of stopping the game.
- **Romance dial.** `romance: off | fade | open` (asked at `/dne new` with the content level). Romance,
  attraction, jealousy and relationships become story threads; with `fade` a sexual scene cuts away
  and picks up after, with `open` (18/20 tables only) it plays on screen in sensual, non-explicit
  terms. Adults only, every partner willing, and a player character is involved only when its player
  steers there.

### Changed
- **Display, Plain look: a chat-style input box.** On the shared screen the input is docked under the
  story and always open (no Party drawer). On a phone (`?char=`) the tabs sit at the top and the input at
  the bottom, like a messaging app. Character chips and suggested actions are one scrollable row each; the
  text field grows as you type; the round button sends. On a keyboard, Enter sends and Shift+Enter starts a
  new line (Ctrl/Cmd+Enter still works); on a touch screen Enter is a new line. Sending, retrying, waiting
  for approval and errors now show as a line under the field instead of replacing the button's label.
- Shared screen on a phone: the side buttons become a row of icons at the top right, so the story uses
  the full width and the scene name no longer hides behind Codex/Bubbles.

### Fixed
- **Autosave hook only in game sessions.** The Stop hook now checks this session's transcript for a
  real `/dne` command or dne skill call; a coding session no longer gets "continuity checkpoint"
  prompts because an old game left its campaign marker behind. `install_autosave_hook.py` replaces an
  entry whose path no longer exists (e.g. after the skill folder became a link) instead of saying
  "already installed".
- **Chained sequels keep their world.** `campaign_chain.py` now carries `worldkit.json`,
  `factions.json`, `calendar.json` and `dne-version.json` into the new campaign; before, a sequel in a
  custom world lost its classes, powers, gear and monsters.
- `tracker.py enemy set` reset the role to brute and the morale threshold to 25% whenever it was
  called again (e.g. to add spell slots); it now changes only the options passed.
- Phone controller in the Plain look filled only the bottom half of the screen.
- Phone controller, every look: the "Who are you playing?" picker and the settings button were hidden
  behind the input panel; Codex/Bubbles covered the tabs.
- The last lines of the story could sit under the input panel on phones (the space reserved for the
  panel was overridden).
- On a desktop, the Codex button sat on top of the corner logo; text scrolled under the top buttons.

## [1.3.0] — 2026-11-23 — Table rules and the DnE engine

**The DnE engine.** From this release the rules engine is our own: a d20 engine whose core is the 5e
SRD (5.1 and 5.2, still fully compatible — every new rule is optional and switched per campaign), with
table rules layered on top that come from other games' ideas and our own numbers.

### Added — Table rules (ideas from PbtA, GURPS and Pathfinder 2e, rebuilt on the 5e SRD core)
- **One roll, five outcomes.** `dice.py --dc` on a check or save now prints critical success · success ·
  **success at a cost** (1–4 short) · failure · critical failure; a natural 20/1 shifts it a step.
  Attacks and death saves keep their 5e rules. New DM Standard 15, *Every Roll Moves the Story*:
  soft and hard GM moves, prices for a close miss. Flags `success_at_cost` and `degrees` (on).
- **World Kit gets richer** (all optional, all validated): `_meta.tech_level` (0–12) and
  `status_levels`; `rarity`, `traits` and `tl` on gear (buying rare/unique needs `--force`);
  playbook **`moves`** per class (listed at creation and level-up, `lookup.py move`); a **`template`**
  quick build per class; **`disadvantages`** and quirks (`lookup.py disadvantage`); world
  **conditions** with values; **`focus`** powers. The example kit shows every field.
- **Monster stats by CR**, measured from the 334 SRD monsters (`data/monster_stats_by_cr.json`,
  `build_monster_table.py`): `worldkit.py monster-stats --cr 3` prints typical AC/HP/attack/DC/damage,
  and `validate` warns when a kit monster is far outside them.
- **Character creation:** Flaws & Quirks, a Quick build from the class template, and party **Bonds**
  (one question per other PC). New sheet sections: Moves, Bonds, Flaws & Quirks.
- **Hero Points** (`hero_points: on`, replaces Inspiration): `character.py hero reset|award|use|recover`.
  **Focus Points**: `character.py focus reset|use|refocus`; short rests restore 1, long rests all.
- **GM tools:** `reaction.py` (2d6 NPC reaction, writes the attitude to `npcs.md` with `--apply`),
  `subsystem.py` (Victory Points for chases, heists, influence; undo-safe), `economy.py treat`
  (Treat Wounds, once per patient per in-world hour), `economy.py treasure` (house treasure curve),
  valued conditions in `tracker.py` (`condition add X static 2 --decay --penalty check,save`).
- Rules reference: `skills/dne/SKILL-table-rules.md`. No rules text from those games is copied.

### Changed
- **Wording: the DnE engine.** The README now describes the rules as the DnE engine — a d20 engine
  with the 5e SRD at its core — instead of "plain D&D 5e"; the cover reads *Any world. One d20 engine.*
  The SRD credit (CC BY 4.0) is unchanged.
- **README:** new Table rules and Play together sections, World Kit rows for moves, quick builds,
  flaws and tech level, the Plain display, and five new images (the five play-tested worlds on the cover
  and in the strip, the Plain table display, a table-rules spread).
- **The display is plain by default.** A new **Plain** skin (Settings → Skin) is the default for new
  devices: quiet grey colours with a muted slate accent, one sans face (Noto Sans / Noto Sans Thai), no
  capitals, letter-spacing, shadows, background art or particles, in light and dark. Vellum and
  Editorial are still in the skin menu, and a device that already chose a skin keeps it. On phones the
  input stays a compact bottom bar; the controller textarea no longer runs past the panel edge.

### Fixed
- **`install.py` on Windows and non-UTF-8 consoles** no longer crashes printing `→` (cp1252 / ASCII);
  it writes UTF-8 like the skill's scripts. On Windows the rules block it writes now uses native paths
  (`D:\\…\\skills\\dne\\SKILL.md`) instead of mixing `\\` and `/`. CI: tests that need Thai file names or arguments skip only
  where the OS can't represent them (the ASCII-locale job); the rest still run there.
- **Thai on the display:** vowels and tone marks no longer float or sink. The fantasy faces (Cinzel,
  IM Fell, Syne, Newsreader) have no Thai, so every font stack now carries Noto Serif Thai / Noto Sans Thai
  for Thai text only (English keeps its fantasy face), and once Thai text appears the page turns
  `lang="th"` and drops letter-spacing, which broke Thai mark placement.

## [1.2.0] — 2026-11-23 — Any agent, Thai tables, polish

### Added
- **Thai tables, end to end:** `calendar.py init --lang th` prints the time of day in Thai
  (`กลางคืน (22:00 น.)`) and accepts Thai time words; the relationship graph's deterministic extractor
  reads Thai session logs (new Thai verb table: พบกับ, จับตาดู, ทรยศ, ทำงานให้ …) and Thai NPC/place names.
- `lookup.py subclass <name>` now finds SRD subclasses too (Champion, Life Domain …), with their features by level.
- Origin skills are automatic: `character.py calc` adds a skill an origin grants — from the origin's
  `skills` list or a trait that names one ("ชำนาญทักษะ Sleight of Hand", Elf Keen Senses, Half-Orc Menacing).
- `character.py levelup … --char <name>` leaves powers the character already knows out of the list to learn.
- **Works with any AI agent**, not just Claude: `python3 install.py` links the skill into every agent it finds
  (Claude Code, Codex, Gemini CLI, Antigravity, opencode, Copilot, Crush, Droid, dsh) or writes a pointer
  into rules-file agents (Cursor, Kiro, Cline, Continue, Kilo Code, Amp, Qwen, Goose, Kimi); `--list`,
  `--uninstall`. SKILL.md maps the host-specific bits (skill dir placeholder, question tool, background
  tasks, subagents) to whatever the host has, with plain fallbacks.

### Fixed
- 2024 campaigns: XP awards and `xp.py calc` use 2024 budgets with no group multiplier (`calc -c/--ruleset`);
  mixed-level parties sum each character's encounter budget; level-up lists 2024 features (Tactical Mind,
  Magical Cunning …); rogue weapon mastery; fighting styles and invocations look up inside a 2024 World Kit
  campaign.
- Level-up lists only the chosen subclass's features (a world subclass that re-skins a non-SRD subclass
  leaks none) and never option sub-features like Pact of the Chain.
- A character at 0 HP can't spend Hit Dice on a short rest; `tracker status` shows DEAD after three failed
  death saves; `scene-context` shows the party's stance toward factions it lists; `graph show` prints levels.
- Thai titles อาจารย์, แม่หมอ, พ่อหมอ, หมอ are stripped for duplicate checks; origin ability bonuses are labelled
  as 2014-only.
- Any-agent docs: procedures write the data root as `${DNE_CAMPAIGN_ROOT:-$HOME/.dne}` instead of a literal
  `~/.dne/`, and SKILL.md tells agents where campaign files live and to read rules data only via the scripts
  (found by an Antigravity CLI play-through, which otherwise ran with zero errors).
- Final replays: 2024 fighting styles look up their 2024 (feat) text; 2024 level-up owes Expertise at rogue 6 /
  bard 9; 2024 encounters and XP use Low/Moderate/High bands (the budget is a ceiling; no Deadly tier);
  a character at 0 HP gets nothing from any rest; a short rest can't heal past the Hit Dice left;
  `calendar.py init --gregorian` takes local month/day names (Thai); items written `- หอก (×2)` can be sold.
- Re-verification polish: sell `- 2× item` and `- item (note)` lines; characters resolve by any word of their
  name or without a Thai title (จ่า, สารวัตร, ผู้หมวด, ผู้การ added); the economy ledger records the sheet's own
  name; `lookup.py subclass <name> -c` shows a world subclass; long-rest reports count restored slots and
  cleared Temp HP; 0-HP characters stay down at combat end and gain nothing from `calendar.py rest long`;
  2024 exhaustion applies to death saves.
- `redo` refuses once play has continued after an undo (it used to roll the whole later session back);
  its message now says what it re-applied. Encounters label mixed-level parties by level (L4+L3).
- Display: Thai character names open their sheet on phone/TV; the player codex no longer shows DM prep
  (world.md's mystery answer and truths, Faction Moves, dm_only nodes) — locations and factions come from
  non-secret graph nodes; no SRD reference links in a World Kit campaign.
- Docs: tick effects at the start of a creature's turn; `--since 1` for pre-campaign graph facts; fixed step
  references; level-up updates the sheet's next-XP threshold; World Kit starting money.

## [1.1.0] — 2026-11-23 — Played, fixed, 2024-ready

### Added
- **Bundled 2024 (SRD 5.2) dataset** — feats, weapon mastery properties (on every weapon), species and
  backgrounds. `lookup.py feat|mastery|species`; 2024 lookups fall back to 2014 for invocations, pact
  boons and fighting styles.
- **2024 rules in play:** weapon mastery owed at level-up, origin feat on the sheet (Alert adds to
  initiative), −2 per exhaustion level on d20 tests, all Hit Dice back on a long rest, 2024 encounter
  budgets (per character, no group multiplier), `combat.py attack --mastery` with SRD 5.2 text.
- **Players roll their own dice:** `combat.py init` takes each player's `"roll"` (plus `init_bonus`,
  `max_hp`); `combat.py attack --roll N`, `--adv/--dis` with both naturals, `--crit-range 19`, compound
  damage (`1d6+5+1d4 piercing`); `character.py hitdie --roll`; `dice.py --player` marks local rolls.
- `turn_snapshot.py redo`; undo now covers the calendar, XP ledger, World Kit and session tail.
- `tracker.py effect start … --until <caster>` for "until your next turn" effects.
- `calendar.py init --gregorian` (real month lengths and weekdays), `advance N minutes`, `set --hour N`.
- `character.py calc`: spellcasting block (DC, attack, slots), `--expertise`, Passive Perception, owed
  subclass at creation; `levelup` lists new chassis features, spell/pact/cantrip progression, eligible
  kit powers, world pact boons and invocations.
- World Kit: world subclasses, `class_options` re-skins, `_meta.power`; much deeper `worldkit.py
  validate` (origin +3, background skills, chassis spell exists at the same level, casting classes have
  powers, monster role/biomes/hp, 2024 mastery/feat fields) plus warnings for step-7 counts;
  `worldkit.py show` is a readable tour. The example kit is a complete, warning-free world.

### Fixed
- `tracker.py clear` / `check reset` no longer corrupt the tracker; `check log` no longer crashes;
  `clear` keeps a dying PC unconscious and drops encounter enemies.
- XP: each PC gets raw monster XP ÷ party size (the multiplier only rates difficulty), per-character
  thresholds for mixed levels, small/large party multiplier steps; sheets found by display name.
- Economy: World Kit currency (`100 sc`, decimals); selling only touches the inventory; quantities
  instead of duplicate lines; weapons and armour filed under their own labels; rests follow the rules
  (0-HP gate, Temp HP cleared, warlock pact slots on a short rest).
- No SRD content leaks into a World Kit campaign (spells, magic items, monsters, classes) unless
  `srd_fallback` is on; rules (conditions, features) still merge.
- Thai: names keep vowels and tone marks in the name registry and graph ids; Thai and Ayutthaya-era
  titles are stripped for duplicate checks; readable Thai in lookup output and combat state.
- Calendar: bad dates and time labels are refused, weekdays run across months, display pushes work.
- 2014 class features in the bundled data are 2014 text again (and include the SRD subclass features).
- Encounters: an unknown world biome is an error, budgets are actually used, party size/level come from
  the character sheets, the difficulty label matches what was built.
- Session tail scripts honour `DNE_CAMPAIGN_ROOT`; `session_recap` no longer calls a level-up healing.

### Changed
- One rest procedure (`economy.py rest` writes sheets, `calendar.py rest` moves time), one NPC attitude
  scale (hostile → suspicious → neutral → friendly → allied), backups go to `<root>/.backups/`.
- The display/autorun choice made at `/dne new` or `/dne load` is respected (`display: none` works);
  `state.md` defaults to `roll_mode: players`.
- In a 2014 campaign a background grants skills only; `--background-asi` is a 2024 rule.

## [1.0.0] — 2026-11-22 — First release

### Any world, 5e rules
- **World Wizard.** `/dne new` asks the players to describe any world — sci-fi, post-apocalyptic, horror,
  cyberpunk, mystery, or classic fantasy — in their own words.
- **World Kit** (`<campaign>/worldkit.json`). The AI builds the world's infrastructure as legal D&D 5e content:
  origins (races), professions (classes on a 5e `chassis`) with their own subclasses, backgrounds, powers
  (re-skinned spells), gear, currency, a lexicon of renamed terms, renamed skills, and a bestiary of full 5e stat
  blocks with CR-correct XP and world biomes. Names may be in any script (Thai included).
- `scripts/worldkit.py validate | show` — every kit is checked before play.
- `lookup.py --campaign`, `character.py calc|levelup -c`, `encounter_gen.py -c` and the display's lookup read the
  kit ahead of the bundled SRD. World categories replace the SRD's; rules categories (conditions, features,
  class options) always merge. A campaign without a kit runs classic fantasy on the SRD.

### Game Master engine
- Persistent campaigns in plain markdown under `~/.dne/` (override with `DNE_CAMPAIGN_ROOT`): state, world,
  NPCs, session log, characters, and a global character roster.
- Improvised campaigns with a committed three-act dynamic arc, or structured campaigns imported from PDF,
  markdown, DOCX or text (`/dne import`).
- D&D 5e 2014 (SRD 5.1) and 2024 (SRD 5.2) rulesets, chosen per campaign.
- Scripts for dice, combat, initiative, conditions, character creation and level-up, XP, economy and rests,
  in-game calendar and timed effects, per-turn rollback, encounter generation, role-aware enemy tactics,
  tension meter, world map and travel, tactical battlemap, event ledger, relationship graph, lorebook,
  name registry, autosave checkpoints, and autonomous companions played by their own subagent.
- Cinematic display companion: typewriter narration, dice, live party sheets, TTS, SFX, private whispers,
  codex drawer, phone input, ngrok or LAN remote play, autorun turn loop, full Thai/Unicode support.
- Optional physical dice server.
- Runs in Google Antigravity (`/dne`) and Claude Code (plugin `dne`).
