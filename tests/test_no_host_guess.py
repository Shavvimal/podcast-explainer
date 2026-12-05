"""No wrong answer in a host's voice (learning-design.md L23, script.md S27, validate_script.py W51).

A host does not guess or predict, and a misconception segment does not state the wrong belief as a
fact before a turn calls it wrong. The refutation stays (E44), and one turn can now name the wrong
idea and refute it.
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "podcast-explainer-video"
EVALS = SKILL / "evals" / "files"
sys.path.insert(0, str(SKILL / "scripts"))
sys.path.insert(0, str(ROOT))

import validate_script as vs  # noqa: E402
from tests.test_w8 import quiet, sample_script  # noqa: E402

OLD_HOOK = ("Here's something that bugs me. I can find one name in a dictionary with a million entries about as fast as "
            "in one with ten. How? My guess is it's just scanning really, really fast.")


def turn(script: dict, tid: str) -> dict:
    return next(t for s in script["segments"] for t in s["turns"] if t["id"] == tid)


class HostGuesses(unittest.TestCase):
    def w51(self, script):
        rep = vs.Report("script.json")
        vs.check_host_guesses(script["segments"], rep)
        return [(m["turn"], m["message"]) for m in rep.items if m["code"] == "W51"]

    def test_the_sample_script_has_no_host_guess(self):
        self.assertEqual(self.w51(sample_script()), [])

    def test_guess_words_warn(self):
        script = sample_script()
        turn(script, "t01")["text"] = OLD_HOOK
        got = self.w51(script)
        self.assertEqual([t for t, _ in got], ["t01"], got)
        self.assertIn("my guess", got[0][1].lower())

    def test_kind_prediction_warns(self):
        script = sample_script()
        turn(script, "t03")["kind"] = "prediction"
        got = self.w51(script)
        self.assertEqual([t for t, _ in got], ["t03"], got)
        self.assertIn("kind 'prediction'", got[0][1])

    def test_states_belief_needs_a_declarative_sentence(self):
        belief = "The hash gives every key its own slot, so keys never share a slot."
        self.assertTrue(vs.states_belief("It gives every key its own slot, so keys never share.", belief))
        self.assertFalse(vs.states_belief("Does the hash give every key its own slot, so keys never share?", belief))
        self.assertFalse(vs.states_belief("Then two keys share one bucket, so no key gets a private slot.", belief))
        self.assertFalse(vs.states_belief("The table starts with 16 buckets.", belief))


class MisconceptionSegment(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="no-guess-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def validate(self, script):
        p = self.tmp / "script.json"
        p.write_text(json.dumps(script))
        _, out, err = quiet(vs.main, [str(p), "--facts", str(EVALS / "sample-facts.json"), "--minutes", "6"])
        return out + err

    def test_the_sample_names_the_belief_as_a_question_and_calls_it_a_mistake(self):
        text = self.validate(sample_script())
        self.assertNotIn("W51", text)
        self.assertNotIn("E44", text)
        self.assertNotIn("E47", text)

    def test_a_belief_stated_as_a_fact_before_any_warning_warns(self):
        script = sample_script()
        turn(script, "t03")["text"] = "So the hash gives every key its own slot, and keys never share a slot."
        turn(script, "t04")["text"] = ("Try it. The table starts with 16 buckets, and there are far more possible keys than "
                                       "that. What happens when two keys land in the same bucket?")
        text = self.validate(script)
        line = next((ln for ln in text.splitlines() if "W51" in ln), "")
        self.assertIn("seg02/t03", line, text)
        self.assertIn("states the wrong belief", line)

    def test_one_turn_can_name_the_wrong_idea_and_refute_it(self):
        script = sample_script()
        turn(script, "t03")["text"] = "What goes wrong in that picture?"
        turn(script, "t04")["text"] = ("A common mistake is to think that the hash gives every key its own slot. That is "
                                       "wrong. The table starts with 16 buckets, and there are far more possible keys than "
                                       "that. What happens when two keys land in the same bucket?")
        turn(script, "t05")["text"] = "They share the bucket, so the bucket holds a short list. That's a collision."
        text = self.validate(script)
        self.assertNotIn("E44", text)
        self.assertNotIn("W51", text)

    def test_a_segment_with_no_refutation_still_fails(self):
        script = sample_script()
        turn(script, "t03")["text"] = "Does every key get its own private slot?"
        turn(script, "t04")["text"] = "Let us look at the 16 buckets."
        turn(script, "t05")["text"] = "Then the bucket holds a short list."
        self.assertIn("E44", self.validate(script))


if __name__ == "__main__":
    unittest.main()
