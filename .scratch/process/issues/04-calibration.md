# Calibrate the Critic and the Builder model

Status: ready-for-human
Blocked by: 02

## What to do
Judge Short 1's Shots with the checklist. Build three failing Short 3 Shots (a person, water, framing) with Opus, two fix rounds, and compare with Sonnet.

## Done when
The human has the results and has chosen the checklist and the Builder model.

## Comments

2026-12-14. Builder model, the human's words: "lets stay on sonnet for short 03, if its not working well, then we can try to change model". The Opus Builder was stopped before it finished, so there is no comparison.

Waiting on the human: the checklist.

**Short 1 (approved by the human) under the current checklist.** No Shot of 34 passes. Shots failed per check, Sonnet Critic / Opus Critic (both passed the sight test):
framing 29/27, no_cropping 24/24, contact 21/8, props_readable 21/13, shows_the_words 15/8, human_review 13/9, motion 8/7, look 6/4.
Marks failed of 272: 137/100. Every verdict is in `shorts/story_01/judge.json` (Sonnet) and `out/calibration/opus_story_01/` (Opus). Examples: `out/calibration/short1_examples.png`.

**Sonnet Builder, one fix round on three Short 3 Shots.** s10 (water) passes all eight. s11 (a person) fails framing and props_readable. s26 (framing) fails look. The second round was not run. The work is in `.scratch/process/calibration/story_03_sonnet_round1.patch` and is not applied to Short 3.

Limit: the three Shots were judged with each other as the comparison stills, not their real neighbours, so "two consecutive Shots look nearly the same" was not tested for them.
