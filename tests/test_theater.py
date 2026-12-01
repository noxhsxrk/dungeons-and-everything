"""Theater mode: the GM lists what the protagonist might do, the dice choose, and nothing is rolled twice."""
from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = pathlib.Path(__file__).resolve().parent.parent / "skills" / "dne" / "scripts"
CHOICES = ("choices", "--pc", "Mira", "--drive", "follow the ledger", "--flaw", "pick the captain's pocket",
           "--bond", "warn Bren first", "--careful", "watch from the roof")


class TheaterTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.camp = pathlib.Path(self._tmp.name) / "campaigns" / "stage"
        self.camp.mkdir(parents=True)
        (self.camp / "state.md").write_text("# Campaign: stage\n## Session Flags\n- theater: on\n", encoding="utf-8")
        self.env = {**os.environ, "DNE_CAMPAIGN_ROOT": self._tmp.name, "DNE_RUNTIME_DIR": str(pathlib.Path(self._tmp.name) / "rt")}

    def tearDown(self):
        self._tmp.cleanup()

    def run_py(self, *args, code=0, seed="7"):
        r = subprocess.run([sys.executable, str(SCRIPTS / "theater.py"), "-c", "stage", "--seed", seed, *args],
                           capture_output=True, encoding="utf-8", env=self.env, timeout=60)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def log(self):
        return json.loads((self.camp / "theater.json").read_text(encoding="utf-8"))

    def test_the_dice_choose_once_from_what_was_stored(self):
        self.assertIn("nothing stored", self.run_py("pick", "--pc", "Mira", code=2))
        self.assertIn("Stored 4 choices", self.run_py(*CHOICES))
        first = self.run_py("pick", "--pc", "Mira")
        self.assertIn("declared action this beat", first)
        picked = self.log()["log"][-1]
        self.assertIn(picked["text"], [CHOICES[i] for i in (4, 6, 8, 10)])
        again = self.run_py("pick", "--pc", "Mira", seed="99")          # a second ask is not a second roll
        self.assertIn(picked["text"], again)
        self.assertIn("already rolled", again)
        data = self.log()
        self.assertEqual([e["type"] for e in data["log"]], ["choices", "pick"])
        self.assertEqual(len(picked["of"]), 4)                          # the options not drawn stay on record
        self.run_py("pick", "--ask", "push?", "yes", "no")
        self.run_py(*CHOICES)                                           # the next beat's list
        self.assertEqual([(e["type"], e["beat"]) for e in self.log()["log"]],
                         [("choices", 1), ("pick", 1), ("ask", 1), ("choices", 2)])

    def test_a_list_without_a_flaw_is_refused(self):
        out = self.run_py("choices", "--pc", "Mira", "--drive", "a", "--bond", "b", "--careful", "c", code=2)
        self.assertIn("--flaw", out)
        self.assertIn("at least three", self.run_py("choices", "--pc", "Mira", "--drive", "a", "--flaw", "b", code=2))

    def test_a_question_for_the_player_is_answered_once(self):
        ask = ("pick", "--ask", "the price of the 7-9", "pay the guard", "take the worse position")
        first = self.run_py(*ask)
        self.assertIn("Do not ask the viewer", first)
        self.assertEqual(first.splitlines()[0], self.run_py(*ask, seed="1").splitlines()[0].split("  (")[0])
        self.assertEqual(len(self.log()["log"]), 1)

    def test_undo_puts_the_beats_choices_back_unrolled(self):
        # playtest: /dne undo left the pick and its asks in the record, and the next "next" replayed a stale action
        sys.path.insert(0, str(SCRIPTS))
        os.environ.update(DNE_CAMPAIGN_ROOT=self.env["DNE_CAMPAIGN_ROOT"], DNE_RUNTIME_DIR=self.env["DNE_RUNTIME_DIR"])
        try:
            import theater
            import turn_snapshot
            self.run_py(*CHOICES)
            self.assertIsNone(theater.after_undo("stage"))             # nothing rolled yet: nothing to take back
            self.run_py("pick", "--pc", "Mira")
            turn_snapshot.save_snapshot("stage", "beat 1")              # the engine's undo point: after the pick
            self.run_py("pick", "--ask", "push?", "yes", "no")
            self.run_py(*CHOICES)
            self.run_py("pick", "--pc", "Mira")                         # beat 2, then the viewer undoes back to beat 1
            turn_snapshot.undo_snapshot("stage", notify_display=False)
        finally:
            for k in ("DNE_CAMPAIGN_ROOT", "DNE_RUNTIME_DIR"):
                os.environ.pop(k, None)
        data = self.log()
        self.assertEqual((data["beat"], len(data["pending"]["Mira"])), (1, 4))
        self.assertEqual([e["type"] for e in data["log"]], ["choices"])
        self.assertIn("declared action", self.run_py("pick", "--pc", "Mira", seed="3"))   # a fresh roll

    def test_play_takes_the_beat_and_drops_the_stored_choices_unrolled(self):
        self.run_py(*CHOICES)
        out = self.run_py("play", "--pc", "Mira", "walks out the front door")
        self.assertIn("[Mira]: walks out the front door", out)
        data = self.log()
        self.assertEqual((data["pending"], data["log"][-1]["type"], data["log"][-1]["dropped"]), ({}, "play", 4))
        self.assertIn("rolls on record: 0", self.run_py("status"))
        self.assertIn("nothing stored", self.run_py("pick", "--pc", "Mira", code=2))

    def test_a_strained_character_leans_on_their_flaw(self):
        # Braid: stress at half or more gives the flaw a second ticket; nothing the GM passes can do that
        sys.path.insert(0, str(SCRIPTS))
        os.environ.update(DNE_CAMPAIGN_ROOT=self.env["DNE_CAMPAIGN_ROOT"], DNE_RUNTIME_DIR=self.env["DNE_RUNTIME_DIR"])
        try:
            import world_db
            with world_db.writer("stage") as db:
                world_db.put(db, "track", "mira/stress", {"owner": "Mira", "id": "stress", "value": 3, "max": 6})
        finally:
            for k in ("DNE_CAMPAIGN_ROOT", "DNE_RUNTIME_DIR"):
                os.environ.pop(k, None)
        self.run_py(*CHOICES)
        self.run_py("pick", "--pc", "Mira")
        self.assertEqual(self.log()["log"][-1]["tickets"], 5)

    def test_a_7_to_9_is_not_put_to_a_player_who_is_not_there(self):
        # the engine's 7-9 line said "Wait for the player", against the Theater rule; the GM follows the script
        sys.path.insert(0, str(SCRIPTS))
        os.environ.update(DNE_CAMPAIGN_ROOT=self.env["DNE_CAMPAIGN_ROOT"], DNE_RUNTIME_DIR=self.env["DNE_RUNTIME_DIR"])
        try:
            import turn
            self.assertIn("the character pays it", turn.cost_choice("stage"))
            self.assertNotIn("Wait for the player", turn.cost_choice("stage"))
            (self.camp / "state.md").write_text("# Campaign: stage\n## Session Flags\n- theater: off\n", encoding="utf-8")
            self.assertIn("Wait for the player", turn.cost_choice("stage"))
        finally:
            for k in ("DNE_CAMPAIGN_ROOT", "DNE_RUNTIME_DIR"):
                os.environ.pop(k, None)


if __name__ == "__main__":
    unittest.main()
