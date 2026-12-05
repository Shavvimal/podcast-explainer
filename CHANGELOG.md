# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## 0.2.0 - 2026-12-05

### Added
- Fast mode for a rough one-off episode: `"mode": "fast"` in `brief.json`, the new
  `references/fast.md` (what it keeps and drops, the F0 to F9 checklist, scene rules, planning times, the
  report, the upgrade to a full episode). No human gates, no judge, no restater and no `learn/` files. The
  sourced facts, the validator, the audio fidelity check and the transcript stay.
- `qc.py all --final` reads the mode. A fast draft gets the verdict `FAST DRAFT` or `FAILED FAST DRAFT`,
  never `READY FOR APPROVAL`. The held-out question, the judge scores and the listen note are reported as
  `skip`, and `qc/report.json` carries `"mode"`.
- Six teaching rules adapted from a Socratic tutoring skill (`learning-design.md` L17 to L22, moves M10 to
  M12, `script.md` S21 to S26): a hold ends on its question, question forms vary, retrieval reaches back
  to an earlier segment, the expert narrows before telling, credit only what the learner said, and one
  challenge to a right answer.
- The self-test as a Socratic session (`learning-design.md` section 8.6): one question per message, strict
  grading, a narrower question before any answer, and a gap that closes only on a later day.
- A mode question and a "Place me" option (3 probe questions) at intake.
- `validate_script.py` E50: `mode: fast` with `depth: deep` is refused.
- Eval scenario `04-fast-mode.json` and `tests/test_fast.py` (13 tests).

### Changed
- `validate_script.py` W22 now also warns when a pause turn goes on after its question (a guess, a hint or
  the answer before the hold). The cold-open skeleton puts the learner host's prediction after the hold.

## 0.1.0 - 2026-11-03

First public release of the `podcast-explainer-video` skill as a Claude Code plugin.

### Added
- The skill: `SKILL.md` with the non-negotiables, the depth ladder (`quick`, `standard`, `deep`), the
  15-step checklist, three human gates, the command list, the file map and troubleshooting.
- References: script and pedagogy rules, learning design (rules L1 to L16, moves M1 to M9, judge rubric
  J1 to J11), depth, Gemini TTS, manifest, Remotion, visuals, memory palace, QC, library.
- Scripts: `preflight.py`, `validate_script.py`, `tts.py`, `align.mjs`, `fidelity.py`, `build_manifest.py`,
  `qc.py`, `transcript.py`, `learn.py`, `search.py`, `export_delivery.py`, `write_scores.py` and the shared
  `pe_common.py`. Standard library only on the Python side.
- JSON Schemas for brief, facts, outline, script, scenes, timing, episode, learn, library index and series.
- The Remotion template (Remotion 4.0.540, React 19) with the concept world, compare, matrix, code,
  equation, diagram and card scenes, speaker captions, pause cues, chapter labels and SVG sanitising.
- Three eval scenarios and sample files.
- 384 unit tests. The renderer tests run when `PE_REMOTION_DIR` names an installed Remotion project.
- The Gemini key is read from `GEMINI_API_KEY`, else from `PODCAST_EXPLAINER_ENV_FILE`, else from
  `$XDG_CONFIG_HOME/podcast-explainer/env`.
