"""story_dice.py: the shape of a new story comes from word lists and dice, before any cast exists."""
from __future__ import annotations

import io
import json
import pathlib
import sys
from contextlib import redirect_stderr, redirect_stdout

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _engine_case import EngineCase, SCRIPTS  # noqa: E402

sys.path.insert(0, str(SCRIPTS))
import random_name as rn  # noqa: E402
import story_dice  # noqa: E402


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = story_dice.main(list(argv))
    return code, out.getvalue(), err.getvalue()


class StoryDiceTests(EngineCase):
    def test_a_roll_gives_the_five_lines_and_can_be_replayed(self):
        code, out, _ = run("roll", "--seed", "11")
        self.assertEqual(code, 0)
        for label in story_dice.PARTS.values():
            self.assertIn(label + ":", out)
        self.assertNotRegex(out, r"[{}]")
        self.assertEqual(out, run("roll", "--seed", "11")[1])
        self.assertIn("(seed 11)", out)
        ways = {run("roll", "--seed", str(s))[1].splitlines()[0] for s in range(30)}
        self.assertGreater(len(ways), 25)                               # thirty stories, hardly one opposition twice
        one = run("roll", "--only", "ally", "--seed", "3")[1]
        self.assertIn("First ally:", one)
        self.assertNotIn("In the way:", one)

    def test_genres_draws_two_the_gm_did_not_match_and_no_setting(self):
        kinds = {p.stem: json.loads(p.read_text(encoding="utf-8"))["kind"] for p in (story_dice.DATA / "genres").glob("*.json")}
        for seed in range(25):
            code, out, _ = run("genres", "court-intrigue,competition", "--seed", str(seed))
            ids = [line.split(" — ")[0] for line in out.splitlines()[:2]]
            self.assertEqual(len(set(ids)), 2, out)
            for gid in ids:
                self.assertNotIn(gid, ("court-intrigue", "competition"))
                self.assertIn(kinds[gid], ("plot", "mood", "frame"), gid)

    def test_the_lists_hold_and_a_name_is_known_as_rolled_or_not(self):
        self.assertEqual(rn.problems(rn.load("shape", story_dice.DATA / "story")), [])
        self.assertIn('"opp"', run("words", "--prompt")[1])
        import random
        name = rn.draw(rn.load("npc")["norse"], "woman", random.Random(4))
        self.assertTrue(rn.rolled(("npc", "alias"), name), name)
        self.assertFalse(rn.rolled(("npc", "alias"), "Vexia Shadowmere"))

    def test_a_blank_world_and_a_missing_story_shape_are_said(self):
        import gm_guide
        template = (SCRIPTS.parent / "templates" / "world.md").read_text(encoding="utf-8")
        (self.camp / "world.md").write_text(template, encoding="utf-8")
        gaps = gm_guide.world_gaps(self.camp)
        self.assertTrue(any("blank template" in g for g in gaps), gaps)
        self.assertFalse(any("Story Shape" in g for g in gaps))          # an older world is not asked for one
        (self.camp / "dne-version.json").write_text(json.dumps({"created_with": "2.1.6-alpha"}), encoding="utf-8")
        (self.camp / "world.md").write_text("# World\n## Campaign Tone & Genre\n- **Premise:** a mill town\n", encoding="utf-8")
        gaps = gm_guide.world_gaps(self.camp)
        self.assertEqual(len(gaps), 1)
        self.assertIn("story_dice.py", gaps[0])
        self.assertTrue(any("Story Shape" in line for _p, line in gm_guide.turn_parts("oldworld", count=False)))
        (self.camp / "world.md").write_text("# World\n## Story Shape\n- **In the way:** a landlord\n", encoding="utf-8")
        self.assertEqual(gm_guide.world_gaps(self.camp), [])

    def test_a_fact_at_a_place_off_the_map_says_where_it_went(self):
        # replay: facts given a corridor that was not on the map were filed at the rooftop without a word
        out = self.do("[Mira]: in the corridor", {"action": "fact", "text": "The door was open.", "place": "Fourth-floor corridor"},
                      {"action": "fact", "text": "The bell rang.", "where": "The Ford"},
                      {"action": "fact", "text": "Rain."})
        first, second, third = (r["data"] for r in out["results"])
        self.assertEqual(first["place"], "millbridge")
        self.assertIn("not a place on the map", first["note"])
        self.assertEqual(second["place"], "ford")                        # `where` is read too
        self.assertNotIn("note", second)
        self.assertNotIn("note", third)

    def test_a_refused_action_is_not_reported_as_plainly_committed(self):
        self.do("[Mira]: wait", {"action": "wait", "until": "dusk"}, {"action": "wait", "minutes": 5})
        view = self.turn.finish("oldworld", "Five minutes pass.")
        acts = view["committed"]["actions"]
        self.assertIn("HH:MM", acts[0]["refused"])
        self.assertNotIn("refused", acts[1])


if __name__ == "__main__":
    import unittest
    unittest.main()
