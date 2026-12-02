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
        again = self.run_py("pick", "--ask", "what does the 7-9 cost her", "take the worse position", "pay the guard")
        self.assertIn("Asked earlier this beat with the same options: the price of the 7-9", again)   # reworded: said so

    def test_a_second_beat_in_the_same_reply_is_refused(self):
        # playtest: eight beats began within 23-41 seconds of the one before; nobody read them in between
        self.run_py(*CHOICES)
        r = subprocess.run([sys.executable, str(SCRIPTS / "theater.py"), "-c", "stage", "pick", "--pc", "Mira"],
                           capture_output=True, encoding="utf-8", env=self.env, timeout=60)
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("One beat per message", r.stderr)
        self.assertEqual(self.log()["pending"]["Mira"][0]["text"], "follow the ledger")    # still unrolled
        data = self.log()
        data["stored_at"] -= 60                                         # the viewer read it and said to go on
        (self.camp / "theater.json").write_text(json.dumps(data), encoding="utf-8")
        r = subprocess.run([sys.executable, str(SCRIPTS / "theater.py"), "-c", "stage", "pick", "--pc", "Mira"],
                           capture_output=True, encoding="utf-8", env=self.env, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("stop on arrival", r.stdout)

    def test_yes_and_no_questions_are_not_taken_for_each_other(self):
        # playtest: "token? -> yes" came with "push? -> no ... that answer stands", and the token was never spent
        self.run_py("pick", "--ask", "push?", "yes", "no")
        out = self.run_py("pick", "--ask", "spend a token to step up?", "yes", "no", seed="1")
        self.assertNotIn("Asked earlier", out)
        answer = self.log()["log"][-1]["text"]
        self.assertEqual('"step_up": true' in out, answer == "yes", out)
        # and the other answer, on a new question
        for seed in range(2, 40):
            out = self.run_py("pick", "--ask", f"use a token {seed}?", "yes", "no", seed=str(seed))
            if self.log()["log"][-1]["text"] != answer:
                break
        self.assertEqual('"step_up": true' in out, self.log()["log"][-1]["text"] == "yes", out)

    def test_a_flaw_pick_is_told_it_must_cost_something(self):
        seen = set()
        for seed in range(40):
            self.run_py(*CHOICES)
            out = self.run_py("pick", "--pc", "Mira", seed=str(seed))
            kind = self.log()["log"][-1]["kind"]
            self.assertEqual("costs something this beat" in out, kind == "flaw", out)
            seen.add(kind)
        self.assertIn("flaw", seen)

    def test_pick_says_when_the_oracle_has_been_quiet(self):
        for beat in (1, 2, 3):
            self.run_py(*CHOICES)
            out = self.run_py("pick", "--pc", "Mira")
            self.assertEqual("No oracle question for" in out, beat == 3, out)
        data = self.log()
        data["log"].append({"type": "oracle", "beat": 3, "question": "is the guard awake", "text": "NO"})
        (self.camp / "theater.json").write_text(json.dumps(data), encoding="utf-8")
        self.run_py(*CHOICES)
        self.assertNotIn("No oracle question for", self.run_py("pick", "--pc", "Mira"))

    def test_undo_puts_the_beats_choices_back_unrolled(self):
        # playtest: /dne undo left the pick and its asks in the record, and the next "next" replayed a stale action
        sys.path.insert(0, str(SCRIPTS))
        os.environ.update(DNE_CAMPAIGN_ROOT=self.env["DNE_CAMPAIGN_ROOT"], DNE_RUNTIME_DIR=self.env["DNE_RUNTIME_DIR"])
        try:
            import theater
            import turn_snapshot
            (self.camp / "state.md").write_text("# Campaign: stage\n## Session Flags\n- theater: on\n- world_engine: on\n",
                                                encoding="utf-8")     # the engine snapshots at `begin`, after the pick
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
        self.assertIn("the viewer played Mira this beat", self.run_py("pick", "--pc", "Mira", code=2))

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

    def test_with_the_engine_off_the_pick_takes_the_undo_point_itself(self):
        # 5e playtest: with world_engine off nothing snapshotted a Theater beat, so /dne undo had nowhere to go
        sys.path.insert(0, str(SCRIPTS))
        os.environ.update(DNE_CAMPAIGN_ROOT=self.env["DNE_CAMPAIGN_ROOT"], DNE_RUNTIME_DIR=self.env["DNE_RUNTIME_DIR"])
        try:
            import turn_snapshot
            self.run_py(*CHOICES)
            self.run_py("pick", "--pc", "Mira")
            self.run_py(*CHOICES)
            self.run_py("pick", "--pc", "Mira")                         # beat 2
            self.assertEqual(len(turn_snapshot._list_snapshots("stage")), 2)
            turn_snapshot.undo_snapshot("stage", notify_display=False)
        finally:
            for k in ("DNE_CAMPAIGN_ROOT", "DNE_RUNTIME_DIR"):
                os.environ.pop(k, None)
        data = self.log()
        self.assertEqual((data["beat"], len(data["pending"]["Mira"])), (2, 4))      # beat 2 is back, unrolled
        self.assertEqual([(e["type"], e["beat"]) for e in data["log"]], [("choices", 1), ("pick", 1), ("choices", 2)])

    def test_two_pcs_act_in_one_beat_and_theater_off_stops_the_dice(self):
        second = ("choices", "--pc", "Theo", "--drive", "a", "--flaw", "b", "--careful", "c")
        self.run_py(*CHOICES)
        self.run_py(*second)
        self.run_py("pick", "--pc", "Mira")
        # 5e playtest: storing Mira's next list before Theo had acted bumped the beat and gave her a second pick
        self.assertIn("Theo has not acted this beat", self.run_py(*CHOICES, code=2))
        self.run_py("pick", "--pc", "Theo")
        self.run_py(*CHOICES)
        self.run_py(*second)
        self.assertEqual(self.log()["beat"], 2)
        self.assertIn("Dropped, unrolled: Theo", self.run_py("clear", "--pc", "Theo"))
        (self.camp / "state.md").write_text("# Campaign: stage\n## Session Flags\n- theater: off\n", encoding="utf-8")
        self.assertIn("Theater is off", self.run_py("pick", "--pc", "Mira", code=2))   # stale choices were still rolled
        self.assertIn("Dropped, unrolled: Mira", self.run_py("clear"))

    def test_an_oracle_answer_goes_on_the_record(self):
        # 5e playtest: sixteen oracle answers became canon and were logged nowhere
        r = subprocess.run([sys.executable, str(SCRIPTS / "oracle.py"), "ask", "--likelihood", "likely", "--campaign", "stage",
                            "--seed", "4", "--question", "is the guard awake"], capture_output=True, encoding="utf-8",
                           env=self.env, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        entry = self.log()["log"][-1]
        self.assertEqual((entry["type"], entry["question"]), ("oracle", "is the guard awake"))
        self.assertIn(entry["text"], r.stdout)

    def test_choices_stored_by_an_older_script_still_get_their_undo_point(self):
        # 5e playtest: with no `stored_at` on the record and a snapshot already there, the pick took none
        sys.path.insert(0, str(SCRIPTS))
        os.environ.update(DNE_CAMPAIGN_ROOT=self.env["DNE_CAMPAIGN_ROOT"], DNE_RUNTIME_DIR=self.env["DNE_RUNTIME_DIR"])
        try:
            import turn_snapshot
            turn_snapshot.save_snapshot("stage", "an older turn")
            self.run_py(*CHOICES)
            data = self.log()
            del data["stored_at"]
            (self.camp / "theater.json").write_text(json.dumps(data), encoding="utf-8")
            self.run_py("pick", "--pc", "Mira")
            self.assertEqual(len(turn_snapshot._list_snapshots("stage")), 2)
        finally:
            for k in ("DNE_CAMPAIGN_ROOT", "DNE_RUNTIME_DIR"):
                os.environ.pop(k, None)

    def test_event_and_scene_draws_go_on_the_record_too(self):
        for cmd in ("event", "scene"):
            r = subprocess.run([sys.executable, str(SCRIPTS / "oracle.py"), cmd, "--campaign", "stage", "--seed", "2",
                                "--question", "what the world does while she waits"], capture_output=True, encoding="utf-8",
                               env=self.env, timeout=60)
            self.assertEqual(r.returncode, 0, r.stderr)
        kinds = [e["text"].split(":")[0] for e in self.log()["log"] if e["type"] == "oracle"]
        self.assertEqual(kinds, ["event focus", "scene meaning"])
        self.assertIn("oracle answers: 2", self.run_py("status"))


if __name__ == "__main__":
    unittest.main()
