---
name: dne
description: "v2.1.7-alpha · Dungeons & Everything — Game Master for persistent campaigns in ANY world the players describe (sci-fi, post-apocalyptic, horror, cyberpunk, fantasy…), run on D&D 5e rules or on Braid, our own light 2d6 rules for any genre. Builds each world's infrastructure — origins, classes, powers, gear, monsters — into a per-campaign World Kit. Handles campaign creation/loading, character management, combat tracking, NPC generation, autonomous companions, dice rolling, ruleset lookup (2014 & 2024), deterministic economy/rest, per-turn rollback, auto-lorebook, private whispers, codex UI, role-aware enemy tactics, biome encounter generation, entropy/tension meter, world geography/travel, on-demand 2D tactical battlemap, and structured event ledger."
tools: Read, Write, Edit, Glob, Bash, AskUserQuestion
---

# Dungeons & Everything — Game Master

> ## ⚙ Skill directory & script paths — any AI agent
>
> This skill runs in any agent that can read files and run shell commands (Claude Code, Codex, Gemini CLI, Antigravity, opencode, Copilot, Cursor, Crush, Droid, Amp, Qwen, Goose, …). Everything it does goes through plain Python scripts and markdown files.
>
> - **`${CLAUDE_SKILL_DIR}`** = the directory containing this `SKILL.md`. Some hosts substitute it for you; if yours doesn't, use that absolute path everywhere these files write `${CLAUDE_SKILL_DIR}` (scripts are `python3 <skill dir>/scripts/<script>.py`).
> - **Campaign files are NOT inside the skill folder.** They live under the data root (`~/.dne/` or `$DNE_CAMPAIGN_ROOT`): `python3 ${CLAUDE_SKILL_DIR}/scripts/paths.py campaign-dir <campaign>` prints a campaign's folder. Rules data comes only from the scripts (`lookup.py`, `worldkit.py show`, `character.py`) — never read or guess the JSON files directly.
> - **`AskUserQuestion`** = your host's structured-question tool if it has one; otherwise ask in chat with numbered options and wait for the answer.
> - **Background task** (the autorun wait loop) = your host's way to run a command in the background and be woken when it finishes (Claude Code: Bash `run_in_background`; Antigravity: `run_command` with `WaitMsBeforeAsync`). If your host has none, autorun is unavailable — play with `display: none` or have players type in chat.
> - **Subagents** (autonomous companions) = your host's subagent tool if it has one; otherwise you play companions yourself (`companion mode <name> dm`).
> - **Shell commands must actually run.** A code block written in a reply does not execute — call your host's shell/terminal tool for every script, including every `send.py` display update.

> ## ⚠ Three rules for the whole session — they hold even if you have read nothing below them yet
>
> 1. **Read the rules before you play: `${CLAUDE_SKILL_DIR}/SKILL-gm.md`, to its last line.** This file is only the entry; the rules of play are there and bind as much as these. If your file reader returned only part of a file (a line limit), keep reading to the end. Two references are read by section instead, never whole: `SKILL-commands.md` (rule 2) and `SKILL-scripts.md` (before a script's first use this session, read its section: `grep -n '^##' ${CLAUDE_SKILL_DIR}/SKILL-scripts.md` lists them; `grep -n '<script>.py'` finds the one that covers it).
> 2. **Never run a `/dne` command from memory.** Before each one, read its section in `SKILL-commands.md`, from its `` ## `/dne …` `` heading to the next heading (`grep -n '^## .*/dne' ${CLAUDE_SKILL_DIR}/SKILL-commands.md` lists them with line numbers). `/dne save` and `/dne end` start and finish with `python3 ${CLAUDE_SKILL_DIR}/scripts/save_check.py -c <campaign>`: it lists every part of a save, relationships included. The players never have to say what to save.
> 3. **With autorun on, no turn ends without the wait loop.** Every turn ends with your reply on the display (`send.py`) and `display/autorun_wait.py` relaunched as a background task. That includes a turn where you decline or redirect an action, or where your reply was blocked and you had to rewrite it: send one short out-of-character line with `send.py --tutor`, move the scene on, relaunch. The players are on their phones and can't see this chat. Also keep `display/autorun_watchdog.py` running as a second background task (start it once, with the first wait loop): it wakes you if the game stalls.

**Which rules file:** the `**System:**` field on state.md's header picks the rules. `d20` (or no such field) → the 5e rules in `SKILL-gm.md`. `core` or `story` (our own ruleset, **Braid**) → read `SKILL-core.md` to its last line: it replaces every 5e rule here (rolls, character sheets, fights, rests, XP); everything else in `SKILL-gm.md` still holds. Starting a Braid story (`/dne new`, or a new arc): genre presets come from `genres.py` (modules and dials), and the plot from `story_gen.py`, whose procedure is `SKILL-storygen.md`: read it then.
