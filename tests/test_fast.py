"""Fast mode (references/fast.md) and the Socratic pause rule (learning-design.md L17).

- brief.json `mode`: full (default) or fast; fast with depth deep is refused (E50).
- qc.py: a fast draft is verified without learn/ files, scores or a listen note, and its verdict
  says FAST DRAFT, never READY FOR APPROVAL.
- validate_script.py W22: a pause turn ends on its question.
"""
from __future__ import annotations

import json
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "podcast-explainer-video"
EVALS = SKILL / "evals" / "files"
sys.path.insert(0, str(SKILL / "scripts"))
sys.path.insert(0, str(ROOT))

import qc  # noqa: E402
import validate_script as vs  # noqa: E402
from tests.test_w8 import quiet, sample_script, sample_timing  # noqa: E402
from tests.test_w11a import TmpWs  # noqa: E402


class BriefMode(TmpWs):
    def brief(self, **over):
        b = {"version": 1, "id": "hash-maps", "concept": "How a hash map finds a key",
             "source": {"kind": "topic"}, "learner": {"name": "Priya", "knows": ["arrays"], "confusedBy": ["hashing"]},
             "coreMessage": "The key computes its own bucket.", "learnerOutcome": "Explain why lookup time stays flat.",
             "minutes": 6, "depth": "quick",
             "speakers": [{"id": "host", "name": "Nia", "voice": "Sulafat", "color": "#4F8CFF", "side": "left", "role": "learner"},
                          {"id": "guest", "name": "Theo", "voice": "Iapetus", "color": "#FFB020", "side": "right", "role": "expert"}]}
        b.update(over)
        return b

    def validate(self, brief):
        p = self.ep / "brief.json"
        p.write_text(json.dumps(brief))
        rv, out, err = quiet(vs.main, [str(p)])
        return rv, out + err

    def test_schema_lists_both_modes_and_defaults_to_full(self):
        schema = json.loads((SKILL / "schemas" / "brief.schema.json").read_text())
        self.assertEqual(schema["properties"]["mode"]["enum"], list(qc.MODES))
        self.assertEqual(schema["properties"]["mode"]["default"], "full")

    def test_fast_brief_validates(self):
        rv, text = self.validate(self.brief(mode="fast"))
        self.assertEqual(rv, 0, text)

    def test_unknown_mode_is_refused(self):
        rv, text = self.validate(self.brief(mode="turbo"))
        self.assertEqual(rv, 1, text)
        self.assertIn("mode", text)

    def test_fast_with_depth_deep_is_refused(self):
        rv, text = self.validate(self.brief(mode="fast", depth="deep", minutes=24))
        self.assertEqual(rv, 1, text)
        self.assertIn("E50", text)

    def test_read_mode(self):
        self.assertEqual(qc.read_mode(self.episode()), "full")          # no brief.json
        for value, want in (("fast", "fast"), ("full", "full"), ("turbo", "full")):
            (self.ep / "brief.json").write_text(json.dumps({"mode": value}))
            self.assertEqual(qc.read_mode(self.episode()), want)
        (self.ep / "brief.json").write_text("{not json")
        self.assertEqual(qc.read_mode(self.episode()), "full")


class FastDraftChecks(TmpWs):
    """A fast draft has a transcript and a library record, and no learn.json."""

    def setUp(self):
        super().setUp()
        script = sample_script()
        (self.ep / "script.json").write_text(json.dumps(script))
        (self.ep / "timing.json").write_text(json.dumps(sample_timing(script)))
        shutil.copy(EVALS / "sample-facts.json", self.ep / "facts.json")
        (self.ep / "brief.json").write_text(json.dumps({"mode": "fast"}))
        (self.ep / "out").mkdir()
        (self.ep / "out" / "episode.mp4").write_bytes(b"not a real mp4")

    def transcript(self):
        import transcript
        rv, _, err = quiet(transcript.main, ["--workspace", str(self.ws), "--slug", "hash-maps", "--date", "2026-12-05"])
        self.assertEqual(rv, 0, err)

    def by_id(self, fast):
        return {c["id"]: c for c in qc.final_checks(self.episode(), {"id": "abc123"}, fast)}

    def test_fast_draft_passes_without_learn_files_or_scores(self):
        self.transcript()
        got = self.by_id(fast=True)
        self.assertEqual(got["final.artefacts"]["status"], "pass", got["final.artefacts"]["detail"])
        self.assertIn("no learn/ files", got["final.artefacts"]["detail"])
        self.assertEqual(got["judge.scores"]["status"], "skip")
        self.assertEqual(got["audio.listen"]["status"], "skip")
        self.assertTrue(got["judge.scores"]["detail"].startswith(qc.FAST_SKIP))

    def test_the_same_episode_fails_the_full_check(self):
        self.transcript()
        got = self.by_id(fast=False)
        self.assertEqual(got["final.artefacts"]["status"], "fail")
        self.assertIn("learn.json", got["final.artefacts"]["detail"])
        self.assertEqual(got["judge.scores"]["status"], "fail")

    def test_fast_draft_without_a_transcript_fails(self):
        got = self.by_id(fast=True)
        self.assertEqual(got["final.artefacts"]["status"], "fail")
        self.assertIn("transcript.md", got["final.artefacts"]["detail"])
        self.assertIn("transcript.py", got["final.artefacts"]["fix"])

    def test_fast_draft_with_a_stale_transcript_fails(self):
        self.transcript()
        (self.ep / "transcript.md").write_text("# edited by hand\n")
        got = self.by_id(fast=True)
        self.assertEqual(got["final.artefacts"]["status"], "fail")

    def test_verdict_names_the_fast_draft(self):
        ep = self.episode()
        ok = [qc.check("probe.spec", "pass", "ok"), qc.check("judge.scores", "skip", "fast")]
        rep = qc.write_reports(ep, ok, {"id": "abc123"}, False, True)
        self.assertEqual(rep["verdict"], qc.FAST_VERDICT_PASS)
        self.assertEqual(rep["mode"], "fast")
        self.assertNotIn("READY", rep["verdict"])
        self.assertIn("no gate and no judge", (ep.qc / "report.md").read_text())
        bad = ok + [qc.check("audio.fidelity", "fail", "t07 says 9 for 8")]
        rep = qc.write_reports(ep, bad, {"id": "abc123"}, False, True)
        self.assertEqual(rep["verdict"], qc.FAST_VERDICT_FAIL)
        self.assertEqual(rep["result"], "FAIL")

    def test_full_mode_verdicts_are_unchanged(self):
        ep = self.episode()
        ok = [qc.check("probe.spec", "pass", "ok")]
        rep = qc.write_reports(ep, ok, {"id": "abc123"}, True)
        self.assertEqual(rep["verdict"], "READY FOR APPROVAL")
        self.assertEqual(rep["mode"], "full")
        self.assertIn("Any FAIL blocks gate 3", (ep.qc / "report.md").read_text())


class PauseEndsOnQuestion(unittest.TestCase):
    def test_ends_on_question(self):
        for text in ("Which keys move?", "Which keys move? ", 'She asked, "which keys move?"', "Which keys move? [short pause]"):
            self.assertTrue(vs.ends_on_question(text), text)
        for text in ("Which keys move? My guess is all of them.", "Which keys move? Think about the ring.", "Keys move."):
            self.assertFalse(vs.ends_on_question(text), text)

    def w22(self, text):
        script = sample_script()
        turn = next(t for s in script["segments"] for t in s["turns"] if t.get("pause", {}).get("kind") == "retrieve")
        turn["text"] = text
        rep = vs.Report("script.json")
        vs.check_pauses(script, script["segments"], {sp["id"]: sp["role"] for sp in script["speakers"]}, None, rep)
        return [m["message"] for m in rep.items if m["code"] == "W22" and m.get("turn") == turn["id"]]

    def test_w22_warns_on_words_after_the_question(self):
        self.assertEqual(self.w22("A table gets 100 keys with one hash. Does doubling the table help?"), [])
        got = self.w22("Does doubling the table help? Think about where the keys land.")
        self.assertEqual(len(got), 1, got)
        self.assertIn("goes on after its question", got[0])
        got = self.w22("Doubling the table does not help here.")
        self.assertEqual(len(got), 1, got)
        self.assertIn("should end on the question", got[0])


if __name__ == "__main__":
    unittest.main()
