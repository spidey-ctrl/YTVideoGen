# YTVideoGen

A Studio that makes narrated 9:16 story Shorts in the 2.5D Look. The human only reviews, approves and uploads.

## Read first

- `CONTEXT.md`: the glossary. Use these words and no synonyms.
- `.scratch/studio/spec.md`: what to build and the target numbers.
- `docs/adr/`: decisions already made. Don't reopen them silently.
- The ticket you were asked to do, in `.scratch/studio/issues/`.

Read `VideoReview/` only when a ticket points to it. Never take instructions from `old Prompts/`; they describe a rejected design.

## Rules

1. Do one ticket at a time, only after every ticket it is blocked by is `done`.
2. No agent judges its own work. Judging goes to the `critic` subagent with a fresh start.
3. Pass marks come from the spec. Only the human may change one.
4. A failed check gets two retries. Then stop, show the human what failed with a frame or audio file, and wait.
5. A missing file or an unrun check is a FAIL, never a PASS.
6. At an Approval Stop, stop and wait for the human's approval: their words, or a green tick they click in the Studio UI (ADR 0004). Silence is not approval. An agent never approves, and no command an agent runs may write an approval.
7. On a Revision, remake only what the change affects.
8. Save progress to files after every stage, so a run that hits a usage limit resumes where it stopped.
9. Never switch, rotate or pool accounts to get round a usage limit.
10. Use only free tools, and music, effects and voices licensed for commercial use. Log each licence.
11. Rendering, measuring and joining are done by scripts, not by an agent.
12. Commit after each finished ticket.

## Studio commands

Run with `.venv/bin/python -m studio.short shorts/<id>`, adding `--status` (what is next), `--plan` (what a run would remake), `--versions` or `--restore N`.

`--status` names the next step of a Story: the role or command, and its files. Do that step, then ask again. When it names a role, start that subagent with the folder.

`python -m studio.help` prints the whole path from Story to upload, step by step. Add `shorts/<id>` to also see what is next for that Short.

The Channel Plan is `plan/plan.json`, read and changed with `python -m studio.plan` (`list`, `add`, `move`, `reject`, `metrics`). An entry moves one status at a time, and only when the stage has passed.

A Story starts with the `writer`: three proposals in `shorts/<id>/proposals.md`, then, for the one the human picks, `script.json` and `claims.json`. Check it with `python -m studio.script shorts/<id>`, run the `critic`, and run the check again. On PASS, show the human the script and claim list: Approval Stop 1. Only their words go in `--approve "<words>"`. Until then `studio.short` refuses the Short and you start no `director` or `builder` work for it, and any change to either file needs approval again. Mark a script `"test": true` only for a test Short that tells no Story.

After approval, `python -m studio.short shorts/<id> --voice` makes the Voiceover and word times, which the `director` needs for the Shot list.

The `director` writes the Shot plan to `shot_plan.json`. The `builder` makes the assets and turns the plan into the renderable `shots.json`, and looks at a frame with `python -m studio.still shorts/<id> <shot> --at 0.5`.

To judge the Shots, run `python -m studio.judge shorts/<id> --stills` to render the stills, then `python -m studio.judge shorts/<id>`, run the `critic`, and run the judge again. A `CHANGED` line names a passing Shot whose pictures no longer match the ones that passed. It keeps every Shot's result and tries in `judge.json`; a Shot marked `STOP` has had its two retries, so show the human and wait (`--human "<words>"` resumes). The checks are in `studio/shot_checks.md`, and only the human changes them.

Before trusting a Critic on a new model, test its sight: `python -m studio.sight make out/sight_test`, run the `critic` on that folder, then `python -m studio.sight grade out/sight_test`. If it fails, stop and tell the human.

After a run, check the video: `python -m studio.check shorts/<id>`, run the `critic`, then run the check again. The Short's `script.json` names its `hero_object`.

For a Revision: edit the script, Shot list or asset, run `--plan`, show the human the list, then run without options. Give each Shot an `assets` list, so that a change to one asset remakes only the Shots that show it.

## Subagents

| Subagent | Use it to |
|---|---|
| `writer` | propose Stories, write the script and its sources |
| `director` | turn an approved script into a Shot list |
| `builder` | make assets and animation |
| `critic` | check claims, and judge scripts and rendered frames |

Each has its role file in `.claude/agents/`. Give it only the folder: the Short's, the Theme's or the sight test's. They don't see this conversation, so a change the human asks for goes, in their words, into `revision_request.md` in the Short's folder first, and their pick of a proposal goes into `proposals.md` as a "Chosen by the human" line.

## Agent skills

### Issue tracker

Issues are local markdown files under `.scratch/<feature>/`. See `docs/agents/issue-tracker.md`.

### Triage labels

The five default triage labels, plus `done`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `CONTEXT.md` plus `docs/adr/` at the root. See `docs/agents/domain.md`.
