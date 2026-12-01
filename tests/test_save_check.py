"""save_check.py: the /dne save checklist is worked out from file times and the session narration."""
from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time
import unittest

SCRIPTS = pathlib.Path(__file__).resolve().parent.parent / "skills" / "dne" / "scripts"


class SaveCheckTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self._tmp.name)
        self.camp = self.root / "campaigns" / "glitch"
        (self.camp / "characters").mkdir(parents=True)
        files = {
            "state.md": "# Campaign\n## Live State Flags\n- **NPC dispositions:** Rina: friendly\n## Session Flags\n",
            "session-log.md": "# Log\n",
            "npcs.md": "| Name | Role | Attitude |\n| ------ | --- | --- |\n| Rina Saelim | inventor | friendly |\n"
                       "| Kavin Techaporn | rival | neutral |\n",
            "npcs-full.md": "## Rina Saelim\n- **Aliases:** รินะ, Rina\n- **Role:** inventor\n## Kavin Techaporn\n- **Role:** rival\n",
            "graph.json": "{}",
            "characters/nox.md": "# Nox\n",
            "session_tail.json": json.dumps([{"text": "รินะยิ้มให้นอกซ์ แล้วจับมือไว้แน่น"}], ensure_ascii=False),
        }
        old = time.time() - 3600
        for name, body in files.items():
            p = self.camp / name
            p.write_text(body, encoding="utf-8")
            os.utime(p, (old, old))
        os.utime(self.camp / "session_tail.json", None)        # this session's tail (an older one is last session's)
        self.env = {**os.environ, "DNE_CAMPAIGN_ROOT": str(self.root), "DNE_RUNTIME_DIR": str(self.root / "rt")}
        self.since = time.strftime("%Y-%m-%d %H:%M", time.localtime(time.time() - 600))

    def tearDown(self):
        self._tmp.cleanup()

    def run_check(self):
        r = subprocess.run([sys.executable, str(SCRIPTS / "save_check.py"), "-c", "glitch", "--since", self.since],
                           capture_output=True, encoding="utf-8", env=self.env)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_untouched_files_and_npcs_seen_by_alias(self):
        out = self.run_check()
        self.assertIn("☐ session-log.md", out)
        self.assertIn("☐ characters/nox.md", out)
        self.assertIn("Relationships for NPCs in this session's narration: Rina Saelim (now: friendly)", out)
        self.assertIn("Other NPCs (didn't match the narration by name; check if they took part): Kavin Techaporn", out)
        self.assertIn("Every ☐ must be updated now", out)

    def test_written_files_tick(self):
        for name in ("session-log.md", "state.md", "npcs.md", "characters/nox.md", "graph.json"):
            os.utime(self.camp / name, None)                      # written now
        (self.camp / "session-tail.md").write_text("tail\n", encoding="utf-8")
        out = self.run_check()
        self.assertIn("✓ session-log.md", out)
        self.assertIn("☐ Relationships for NPCs", out)   # a touched npcs.md proves nothing: never auto-ticked
        self.assertIn("☐ Other NPCs", out)
        self.assertIn("✓ characters/nox.md", out)

    def test_session_log_row_needs_the_entry_for_the_header_count(self):
        today = time.strftime("%Y-%m-%d")
        (self.camp / "state.md").write_text(f"# C\n**Last session:** {today}  **Session count:** 3\n", encoding="utf-8")
        (self.camp / "session-log.md").write_text("# Log\n## Session 2 — old\n", encoding="utf-8")   # written now, wrong entry
        out = self.run_check()
        self.assertIn("✓ state.md header", out)
        self.assertIn("☐ session-log.md: a `## Session 3` entry", out)
        self.assertIn("Earlier sessions with no log entry: 1, 3", out)
        (self.camp / "session-log.md").write_text("# Log\n## Session 1\n## Session 2\n## Session 3 — now\n", encoding="utf-8")
        out = self.run_check()
        self.assertIn("✓ session-log.md: a `## Session 3` entry", out)
        self.assertNotIn("Earlier sessions", out)

    def test_the_header_waits_for_the_bump_and_faction_moves_are_listed(self):
        # playtest: a second session on the same day ticked the header before the count went up; Faction Moves had no row
        today = time.strftime("%Y-%m-%d")
        head = f"# C\n**Last session:** {today}  **Session count:** 3\n## Faction Moves\n*Updated at the end.*\n"
        (self.camp / "state.md").write_text(head, encoding="utf-8")
        (self.root / "rt").mkdir()
        (self.root / "rt" / "active-campaign.json").write_text(json.dumps({"name": "glitch", "session_count": 3}), encoding="utf-8")
        out = self.run_check()
        self.assertIn("☐ state.md header", out)
        self.assertIn("☐ session-log.md: a `## Session 4` entry", out)      # not last session's "Session 3"
        self.assertIn("☐ state.md → Faction Moves", out)
        (self.camp / "state.md").write_text(head.replace("count:** 3", "count:** 4") + "- The Tollmen shut the ford.\n",
                                            encoding="utf-8")
        out = self.run_check()
        self.assertIn("✓ state.md header", out)
        self.assertIn("✓ state.md → Faction Moves", out)

    def test_with_no_display_the_engine_narration_names_who_was_met(self):
        # playtest: with display none the tail was last session's, and today's NPCs fell under "didn't match"
        sys.path.insert(0, str(SCRIPTS))
        os.environ.update(DNE_CAMPAIGN_ROOT=self.env["DNE_CAMPAIGN_ROOT"], DNE_RUNTIME_DIR=self.env["DNE_RUNTIME_DIR"])
        try:
            import world_db
            with world_db.writer("glitch") as db:
                db.execute("INSERT INTO turns VALUES (?,?,?,?,?,?,?)",
                           ("turn-1", 1, "closed", 0, 0, "Kavin blocks the door.", time.time()))
        finally:
            for k in ("DNE_CAMPAIGN_ROOT", "DNE_RUNTIME_DIR"):
                os.environ.pop(k, None)
        self.assertIn("this session's narration: Rina Saelim (now: friendly); Kavin Techaporn", self.run_check())

    def test_a_file_the_load_wrote_is_not_ticked_until_the_save_changes_it(self):
        # playtests: graph.json and factions.json ticked from a load-time write, with nothing saved to them
        os.utime(self.camp / "graph.json", None)                       # written at load
        snap = self.camp / ".snapshots" / "turn_0001" / "campaign"
        snap.mkdir(parents=True)
        (snap / "graph.json").write_text("{}", encoding="utf-8")       # the first turn's snapshot has the same bytes
        self.assertIn("☐ graph.json", self.run_check())
        (self.camp / "graph.json").write_text('{"nodes": [{"id": "npc_new"}]}', encoding="utf-8")
        self.assertIn("☐ graph.json", self.run_check())                # a node `npc.py add` made is not an edge
        (self.camp / "graph.json").write_text('{"edges": [1]}', encoding="utf-8")
        self.assertIn("✓ graph.json", self.run_check())

    def test_last_sessions_tail_is_not_this_sessions_narration_nor_a_done_tail(self):
        # 5e playtest, no display: the row was built from last session's tail, and a fresh session-tail.md ticked
        # the tail row while verify_tail.sh said STALE
        old = time.time() - 3600
        os.utime(self.camp / "session_tail.json", (old, old))
        (self.camp / "session-tail.md").write_text("tail\n", encoding="utf-8")
        out = self.run_check()
        self.assertIn("☐ NPCs (no narration on record this session", out)
        self.assertNotIn("Add `- **Aliases:**", out)
        self.assertIn("☐ session tail", out)
        os.utime(self.camp / "session_tail.json", None)
        self.assertIn("✓ session tail", self.run_check())

    def test_bad_since_is_an_error(self):
        r = subprocess.run([sys.executable, str(SCRIPTS / "save_check.py"), "-c", "glitch", "--since", "yesterday"],
                           capture_output=True, encoding="utf-8", env=self.env)
        self.assertEqual(r.returncode, 1)
