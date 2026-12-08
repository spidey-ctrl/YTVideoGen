# Feedback for the multi-agent system

This is a proposal to be challenged in a grilling session, not a finished design.

## Principles

1. **No agent grades its own work.**
2. **Judges see outputs, not code.** Critics get the video, frames, transcript and rubric only.
3. **Every handoff is a file** with a fixed schema, so any stage can be rerun alone.
4. **Cheap stages gate expensive ones:** script, then storyboard, then one still per set, then animatic, then render.
5. **Gates fail closed.** Missing evidence is a FAIL. An agent may not edit thresholds; only you can.
6. **A failed check goes back to its owner**, with the finding ID and timestamp, with a retry limit.

## Roles

| Agent | Reads | Writes | Judged by | Owns findings |
| :--- | :--- | :--- | :--- | :--- |
| Reference analyst (run once) | `vid ref/` | `style-bible.md`, measured targets | You | R1, R3 |
| Writer | topic, style bible | `script.md`, beat list | Story critic | S1-S6, P1 |
| Fact checker | script, primary sources | claim ledger | Rejects script on any unsupported claim | F1-F5 |
| Director | script, style bible | storyboard: per shot, subject, action, framing, hero object | Story critic | V1-V5, A4, P4 |
| Character and set builder (one per set, parallel) | storyboard, model sheet | set module and a still | Frame critic | A3, A7, A8 |
| Animator and renderer | storyboard, sets | animatic, then final | Frame critic | A5, A6, P3 |
| Audio and captions | script | voice, music, effects, word timings | Measured checks | P2, P5-P7, F6 |
| Story critic (independent) | script or animatic | PASS/FAIL per rubric line | You, by spot check | |
| Frame critic (independent) | rendered frames, reference frames | PASS/FAIL with timestamps | You, by spot check | A1, A2, A9, F3 |

The orchestrator should be ordinary code that runs the stages and reads PASS/FAIL, not another creative agent.

Do not build all nine first. Start with Writer, Director, one builder and Frame critic.

## Quality checks, in three kinds

| Kind | Examples | Rule |
| :--- | :--- | :--- |
| Measured from the render | length, words/s, loudness, quiet floor, near-still share | Start from `evidence/measure.py`; targets in [02](02-reference-bar.md) |
| Judged from frames by a separate agent | hero object visible, text cropped, placeholder text, action matches narration | One yes/no question per line, with a timestamp as evidence |
| Human approval | script, character model sheet, animatic | Three stops |

**Test the critics before trusting them.** Give them this video and the findings in [01](01-findings.md) as the answer key. A critic that passes A1, A2 or V1 is not ready. Then give it a reference video: if it fails it badly, it is too strict. This fits `tdd`: the failing case exists already.

## Order of work with Matt Pocock's skills

Skill names are from the repository README as read on 8 Dec 2026.

1. `/setup-matt-pocock-skills` once in `YTVideoGen` (local-file tickets are enough to start).
2. `/grill-with-docs` with this folder as input. Settle the open decisions below. It builds the glossary and decision records. Suggested terms: Beat, Shot, Set, Hero Object, Style Bible, Gate, Critic.
3. `prototype`: answer the biggest risk first. **Can your rendering approach reach the reference look?** Build one 8-10 s hook, one character and one hero object, and compare side by side. If it cannot, change approach before building any agents.
4. `/to-spec`, then `/to-tickets`. First ticket: a thin end-to-end slice (one beat from script to graded clip), not "build the Writer agent".
5. `/implement` per ticket, with `tdd` for measured gates and schemas, and `code-review` before commit.
6. `writing-for-agents` for each agent's instructions. Keep each one short and single-purpose.
7. `/retro` after each full video run, feeding new flaws back into the rubric.

## Open decisions for the grilling session

| Decision | My recommendation |
| :--- | :--- |
| Target: `vid ref/` or the NVIDIA video? | `vid ref/`, as you described the goal |
| Length | 60-70 s |
| Narration | Third-person story with short dialogue |
| Voice, music, effects: who supplies them? | Allow licensed music and effects with a logged source |
| Art method: procedural Three.js, generated images, or a reusable hand-approved asset library? | Decide from the prototype in step 3; I would expect a reusable asset library to matter more than more agents |
| Where do you approve? | Script, model sheet, animatic |

## A caution

More agents will not by themselves fix the look. Script, direction and checking problems respond well to splitting roles. Art quality (A7, A8) depends mostly on the rendering method and assets, so prove that first.
