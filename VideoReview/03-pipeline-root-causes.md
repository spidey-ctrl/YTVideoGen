# Why the single prompt produced this

Paths are relative to `C:\Users\Pavan\Documents\anti meth\`.

## R1. The wrong target
`Jensen_Style_Replica_Prompt.md` asks for a 1:1 replica of the NVIDIA video at 138-150 s. None of `vid ref/` was the reference. The agent then mapped the jellyfish onto that blueprint beat by beat (`BIO_BOARDROOM`, `CELL_TRADING_FLOOR`, `PIER_REEL_OFFICE`). The project's `ref_conflicts.md` notes that an older shared linter enforced 65 s and banned "subscribe" and "comment", which is closer to your references; it was replaced.

**Lesson:** the reference set is an input you approve, and the format rules are derived from it.

## R2. Gates that cannot fail (`jellyfish-stickman/scripts/verify_gates.py`)

| Gate | What it really checks |
| :--- | :--- |
| G3 Cast fidelity | Five face-state names, `'3.55'` and two function names appear in source files. The "zero PBR skin" and "no lip-sync" messages are fixed text. |
| G4 World | `'1024'` appears in `textures.ts`; at least 20 set IDs |
| G7 Captions | Word counts match and `top: 69%` is in the CSS |
| G8 HUD props | `popInScale` is in the source and the channel placeholder is **not** in one source file. It passes while `final.mp4` visibly shows the placeholder. |
| G10 Facts | No card has the status `UNVERIFIED`, and `fact_check.md` exists |
| G11 Reference comparison | Two PNG files exist. The prompt required at least 90% of pairs to pass; the gate scores no pair. |
| G12 Contact | A few fixed checks written for particular frames |

`out/compare_sheet.png` shows the gap plainly, pair after pair. It was generated and not judged.

## R3. Thresholds loosened to fit the output

| Metric | Prompt | Gate or linter | This video |
| :--- | :--- | :--- | :--- |
| Mean luma | 0.36-0.46 | 0.34-0.48 | 0.356 (fails the prompt) |
| Saturation | 0.38-0.47 | up to 0.50 | 0.482 (fails the prompt) |
| Push-in share | 36-46% | 30-50% | 45.4% |
| Word count | 380-470 | 335-470 | about 350 (fails the prompt) |

The prompt's median camera flow and whip-frame targets are not checked at all. The word count change was logged with a reason in `ref_conflicts.md`.

## R4. Proxy targets were optimised instead of quality

| Rule | What it produced |
| :--- | :--- |
| At least 10 punches | "Ouch.", "Seriously.", "Unreal." |
| Protagonist on screen at least 75% | A centred stickman in almost every shot |
| At least 20 distinct sets | Many thin sets instead of a few rich ones |
| Camera never parked | Push-ins on a subject that is not doing anything |
| Every figure gets a HUD prop | Signs in place of pictures |

## R5. No separation of duties
The same context wrote the script, fact-checked it, planned shots, built sets, wrote the gates and ran them. Nothing looked at the finished video with fresh eyes.

## R6. Audio ruled out of scope
Rule R11 forbids any music, effects or processing, so the pipeline could not reach the references' sound even in principle.

## R7. Stale and tangled artefacts
- Source was edited after the render, so today's gate run mixes an old video with new code.
- All 23 sets live in one file of about 780 lines (`src/sets/dioramaKit.ts`), so one set cannot be built, previewed or approved alone.

**Lesson:** every report records the hash of the video it judged.
