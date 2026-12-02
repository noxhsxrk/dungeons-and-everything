"""random_name.py: names are a pattern filled from word lists, and the dice choose both."""
from __future__ import annotations

import io
import json
import pathlib
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

SCRIPTS = pathlib.Path(__file__).resolve().parent.parent / "skills" / "dne" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import random_name as rn  # noqa: E402


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = rn.main(list(argv))
    return code, out.getvalue(), err.getvalue()


class RandomNameTests(unittest.TestCase):
    def test_every_shipped_list_can_be_drawn_from(self):
        kinds = sorted(p.stem for p in rn.DATA.glob("*.json"))
        self.assertLessEqual({"npc", "alias", "faction", "town", "venue", "land", "creature", "item", "title", "deity",
                              "power", "event", "calendar", "people"}, set(kinds))
        for kind in kinds:
            data = rn.load(kind)
            self.assertEqual(rn.problems(data), [], kind)
            self.assertLessEqual({"thai", "english"}, set(data), kind)
            for name, body in data.items():
                for words in body["words"].values():
                    self.assertEqual(len(words), len({w.casefold() for w in words}), (kind, name))
                for group in body["patterns"]:
                    for seed in range(40):
                        code, out, err = run(kind, name, group, "--seed", str(seed))
                        self.assertEqual(code, 0, err)
                        self.assertNotRegex(out, r"[{}]")
                        self.assertTrue(out.strip())

    def test_the_dice_choose_and_no_word_comes_twice(self):
        body = {"patterns": {"any": ["{a}-{a}-{a}"]}, "words": {"a": ["Wood", "wood", "Ash", "Fen"]}}
        import random
        for seed in range(60):
            parts = rn.draw(body, None, random.Random(seed)).split("-")
            self.assertEqual(len({p.casefold() for p in parts}), 3, parts)
        names = {run("npc", "thai", "woman", "--seed", str(s))[1] for s in range(30)}
        self.assertGreater(len(names), 25)                      # thirty rolls, hardly a repeat
        self.assertEqual(run("npc", "thai", "woman", "--seed", "3")[1], run("npc", "thai", "woman", "--seed", "3")[1])

    def test_the_prompt_asks_for_what_merge_takes(self):
        code, out, _ = run("faction", "thai", "--prompt")
        self.assertEqual(code, 0)
        for slot in rn.load("faction")["thai"]["words"]:
            self.assertIn(f'"{slot}"', out)
        shape = json.loads(out.strip().splitlines()[-1])
        self.assertEqual(set(shape["thai"]["words"]), set(rn.load("faction")["thai"]["words"]))

    def test_a_year_of_months_has_no_name_twice(self):
        for seed in range(5):
            code, out, _ = run("calendar", "thai", "month", "-n", "12", "--seed", str(seed))
            self.assertEqual(0, code)
            self.assertEqual(12, len(set(out.split("\n")) - {""}))

    def test_any_draws_the_set_as_well(self):
        seen = set()
        for seed in range(60):
            code, out, err = run("npc", "any", "woman", "--seed", str(seed))
            self.assertEqual(code, 0, err)
            seen.add(out.strip().rsplit("[", 1)[1].rstrip("]"))
        self.assertGreater(len(seen), 8, seen)                       # many peoples, not one
        self.assertNotIn("orc", seen)                                # orc has no "woman" group: not drawn for it
        self.assertEqual(run("npc", "any", "nosuchgroup")[0], 2)

    def test_a_missing_set_lists_what_there_is(self):
        code, out, err = run("faction", "klingon")
        self.assertEqual(code, 2)
        self.assertIn("thai (old, modern)", err)
        code, out, _ = run("npc")
        self.assertEqual(code, 0)
        self.assertRegex(out, r"thai: man \([\d,]+\), woman")

    def test_merge_adds_words_once_and_refuses_a_pattern_without_its_list(self):
        real = rn.DATA
        with tempfile.TemporaryDirectory() as tmp:
            rn.DATA = pathlib.Path(tmp)
            try:
                rn.dump("town", {"x": {"patterns": {"any": ["{a}{b}"]}, "words": {"a": ["Salt"], "b": ["ford"]}}})
                more = pathlib.Path(tmp) / "more.json"
                more.write_text(json.dumps({"x": {"words": {"a": ["salt", "Pike", "Pike", " Elm "], "b": ["wick"]}},
                                            "y": {"patterns": {"any": ["{c}"]}, "words": {"c": ["Oss"]}}}), encoding="utf-8")
                said = rn.merge("town", str(more))
                data = rn.load("town")
                self.assertEqual(data["x"]["words"]["a"], ["Salt", "Pike", "Elm"])       # no twin, whatever its case
                self.assertEqual(data["y"]["words"]["c"], ["Oss"])
                self.assertIn("x words.a: +2 (now 3)", said)
                # what another model's answer gets wrong: a pattern without its list, words as one string,
                # a list under a name no pattern uses
                for wrong in ({"x": {"patterns": {"any": ["{a} {nope}"]}}}, {"x": {"words": {"a": "Oak Yew"}}},
                              {"x": {"words": {"starts": ["Oak"]}}}):
                    more.write_text(json.dumps(wrong), encoding="utf-8")
                    with self.assertRaises(ValueError, msg=wrong):
                        rn.merge("town", str(more))
                self.assertNotIn("starts", rn.load("town")["x"]["words"])
                self.assertEqual(rn.load("town")["x"]["patterns"]["any"], ["{a}{b}"])    # nothing written
            finally:
                rn.DATA = real


if __name__ == "__main__":
    unittest.main()
