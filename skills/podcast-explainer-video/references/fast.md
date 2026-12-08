# Fast mode: a rough episode for one-off learning

Load this file when the mode is `fast`. Its checklist replaces the 15-step checklist in SKILL.md. Every script, flag and rule that this file does not name works as in the full workflow.

## Contents

1. When to use it
2. What fast mode keeps and what it drops
3. Checklist
4. Rules per step
5. Time
6. The report to the learner
7. Upgrade a fast episode to a full one

## 1. When to use it

Fast mode is for a learner who wants the idea now and will watch the episode once. It trades polish and review for time. It does not trade the facts or the teaching moves.

- Use it when the request says `--fast`, "fast", "quick and dirty", "rough", "no polish", "on the spot" or "do not wait for me".
- "Quick" alone names the depth (`quick`, about 6 minutes), not the mode. When the request shows no mode, ask once (SKILL.md intake question 1).
- Do not use it for a `deep` series, for an episode the learner will publish or share, or when the learner says "properly". `validate_script.py` refuses `mode: fast` with `depth: deep` (E50). For several ideas, make several fast `quick` episodes, one concept each.

Record the choice in `brief.json` as `"mode": "fast"`. `qc.py` reads it, and every report then says FAST DRAFT.

## 2. What fast mode keeps and what it drops

| Part | Full mode | Fast mode |
|---|---|---|
| Human gates | 3 stops (outline, look, watch) | None. The request is the approval. Show the outline table in a progress update and go on |
| Intake questions | Up to 4 | None when the concept and the source are clear. Defaults: depth `quick`, level `familiar` |
| Sources | Per depth ([depth.md](depth.md) section 1) | One: the given document or URL. For a bare topic, at most 2 pages |
| `facts.json` and every-number-sourced | Yes | Yes, unchanged. A wrong episode costs more than a slow one |
| Depth | `quick`, `standard`, `deep` | `quick` unless the request names `standard`. Never `deep` |
| Teaching moves in the script | All | All. A prediction hold, a refuted misconception, a retrieval hold and learner-first turns cost no production time, and the validator still requires them |
| Script repair | Errors, W51, then cheap warnings | Errors and W51 (a host states a wrong answer), at most 3 repairs. Leave the other warnings |
| Scenes | A designed concept world, 3 hero stills, gate 2 | Built-in scene types, one small world, `--auto-chips`, no hero stills, no custom component, no route recall pass |
| Scratch voice draft | Optional | No |
| Audio | Gemini per turn, alignment, fidelity | The same. One retake for a failed turn, then rewrite the turn in plainer words |
| Transcript, captions, chapters, library record | Yes | Yes |
| `learn/` files | Yes | No |
| Judge, blind restater, fix rounds | Up to 3 rounds | None |
| QC runs | 3 (diagnostic, evidence, final) | 1: `qc.py all --final`, verdict FAST DRAFT |
| Listen note, self-test record | Yes | No |

Non-negotiables in fast mode. Rules 1 (key), 2 (fail loudly), 4 (sourced), 5 (transcript; without `learn/`), 6 (measured audio), 7 (understanding), 10 (model) and 12 (no wrong answer in a host's voice) hold. Rule 3 keeps only "no paid TTS before a validator PASS". Rule 8 loosens to the scene rules in section 4. Rules 9 and 11 do not apply, and the report says so.

## 3. Checklist

Copy this checklist into the first reply and tick it as you go.

```text
Fast episode <slug> progress
- [ ] F0 Preflight passes (--warm-whisper)
- [ ] F1 brief.json with "mode": "fast", and facts.json from one source; both validated
- [ ] F2 outline.json valid (shown in a progress update, no stop)
- [ ] F3 script.json; validate_script.py exits 0 (errors and W51 fixed, other warnings left)
- [ ] F4 audio started: tts.py --dry-run, tts.py, align.mjs (fidelity: no unresolved fail)
- [ ] F5 scenes.json written while the audio runs
- [ ] F6 build_manifest.py --auto-chips, render
- [ ] F7 transcript.py --embed-chapters
- [ ] F8 qc.py all --final -> FAST DRAFT; one contact sheet read; at most one fix pass
- [ ] F9 Report to the learner (section 6)
```

## 4. Rules per step

**F0 to F2.** As steps 0 to 3 of SKILL.md, with one source and no gate. Use the `quick` skeleton ([learning-design.md](learning-design.md) section 5). Tell the learner the time estimate from section 5 in the first reply.

**F3, script.** Write the dialogue as in step 4, with every rule of [script.md](script.md) section 3. Run `validate_script.py`. Repair the errors and every W51 (a host states a wrong answer or a guess, rule L23), and leave the other warnings. The length gate (E39) still blocks paid audio.

**F4 and F5, audio and scenes at the same time.** The audio needs only `script.json`, so start it as soon as the validator passes and write `scenes.json` while it runs:

```bash
cd "$PROJECT" && python3 "$SKILL/scripts/tts.py" explainers/<slug> --dry-run && python3 "$SKILL/scripts/tts.py" explainers/<slug> && cd "$PROJECT/explainers/remotion" && node "$SKILL/scripts/align.mjs" <slug> --workspace ..
```

A fidelity failure: retake that turn once (`tts.py --only tNN --retake`, then `align.mjs --only tNN`). If it fails again, rewrite the turn in plainer words, validate, and run both again. Never write an accept entry without a listen, and never ship a turn that says a wrong number.

Scene rules for fast mode ([visuals.md](visuals.md) holds the props):

- One `world` scene carries the mechanism, with at most 6 nodes. Give each mechanism step one state change at its word. Do not choreograph the rest.
- Cards only for the title, the check and the recap. Use `compare`, `matrix`, `code` or `equation` only where the script already speaks one.
- No custom component, no camera moves, no route recall pass, no hero stills.
- A number or an answer still appears only when it is spoken ([visuals.md](visuals.md) section 4).
- Let `--auto-chips` show every `onScreen` term that has no visual event.

**F6 to F8, one chain.** After `align.mjs` exits 0 and `scenes.json` is written, run the rest as one command. It stops at the first script that fails:

```bash
cd "$PROJECT" && python3 "$SKILL/scripts/build_manifest.py" --workspace explainers --slug <slug> --auto-chips && cd "$PROJECT/explainers/remotion" && npx remotion render Episode ../<slug>/out/episode.mp4 --props='{"slug":"<slug>"}' --codec=h264 --crf=18 --image-format=jpeg --concurrency=16 && cd "$PROJECT" && python3 "$SKILL/scripts/transcript.py" --workspace explainers --slug <slug> --embed-chapters && python3 "$SKILL/scripts/qc.py" all --workspace explainers --slug <slug> --final
```

`build_manifest.py` errors name the scene and quote the turn: fix `scenes.json` and run the chain again. `qc.py` reads `"mode": "fast"` from the brief. It runs every automated check with diagnostic strictness, verifies the transcript, captions and library copy, and reports the held-out question, the judge scores and the listen note as skipped. Its verdict is `FAST DRAFT` when no check fails and `FAILED FAST DRAFT` otherwise.

Then read one contact sheet (`qc/contact-sheet-720-01.png`) to catch a broken layout. Make at most one fix pass:

- Always fix: `audio.fidelity`, a missing or silent turn, a wrong fact, `build.fresh`, `final.artefacts`. Each has a command in the SKILL.md troubleshooting table.
- Fix when the fix is one edit: an overlap, a label that shows a number early.
- Otherwise leave the fail, and name it in the report. Do not start a second pass.

## 5. Time

Fast mode has no end-to-end measurement yet. The planning numbers come from one `quick` episode built on 29 Nov 2026 with a single judge round:

| Step | Minutes on that run | In fast mode |
|---|---|---|
| `facts.json` with repairs | 9 | Kept |
| Brief and outline | 2 | Kept |
| Dialogue with repairs | 14 | Kept, errors only |
| `scenes.json` | 9 | Kept, simpler |
| TTS and alignment | 3.5 | Kept, in parallel with the scenes |
| Manifest, render and one QC run | 3.5 (the QC run took up to 15 under load) | Kept |
| Transcript | 1 | Kept |
| `learn.json` and `learn.py` | 4.5 | Dropped |
| Restater and judge, one round | 13 | Dropped |
| Second and third QC runs | 1 to 30 | Dropped |

The kept steps add up to about 42 minutes. Plan 30 to 45 minutes for a fast `quick` episode on an idle machine, and tell the learner that number at the start. Measure the first fast run and replace this table.

Two things made the same episodes slow in the past, and fast mode removes both. The human gates wait for a person who is often away. The judge was the longest single step, and each fix round repeats the render, both QC runs and the judge.

Do not build many episodes at once on one machine. On 29 Nov 2026, 19 `quick` episodes built at the same time took 48 to 310 minutes each (median 150), because the renders, whisper and the QC stills shared the processor.

## 6. The report to the learner

Fast mode has no gate 3. End with a report, not a question:

- The mp4 path, the duration, the transcript path and the chapters with mm:ss.
- The verdict line from `qc.py`, word for word.
- "Not checked: no judge, no restater, no listen note, no self-test files."
- Known flaws: every remaining `fail` and the warnings that a viewer would see or hear.
- One line the learner can act on: "To test yourself, answer the last question of the episode aloud. To get the self-test files and a judged build, ask for the full version."

Never present a fast draft as a finished episode, and never write `qc/listen.json` or `qc/scores.json` for it.

## 7. Upgrade a fast episode to a full one

A fast draft is the first part of a full run, not a separate product. The script, the audio and the video stay.

1. Set `brief.json` `mode` to `full`.
2. Run SKILL.md step 12 (`learn.json`, `learn.py`, `transcript.py --embed-chapters`).
3. Run steps 13 and 14 (`qc.py all`, restater, judge, `qc.py all --final`), then gate 3.
4. A fix that changes a turn or a scene follows the redo loop of step 15. Only then does new audio cost money.
