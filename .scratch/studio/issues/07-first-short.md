# 07: First full Short

**What to build:** an approved script becomes an animatic (Approval Stop 2) and then a finished Short with a title and description (Approval Stop 3).

**Blocked by:** 04 Revisions, 05 Critic and measured checks, 06 Approved script.

**Status:** ready-for-agent

- [ ] Director writes the Shot list and the list of missing assets
- [ ] Builder makes the assets and adds them to the Asset Library index
- [ ] Animatic approved before the full render
- [ ] Music and effects added, each licence logged, mix at -14 LUFS stereo
- [ ] All spec checks pass
- [ ] The human approves, after any Revisions they ask for

## Comments

2026-12-09: stopped under rule 4, waiting for the human.

Done: Voiceover (64.1 s, 3.56 words per second), Shot plan of 34 Shots (`shorts/story_01/shot_plan.json`), renderer for Shots that place assets, `studio.still`, and the first 3 of 10 assets (field, Otto, copper hemispheres) with Shots s01 and s02.

The Critic judged those stills three times (first try and two retries). The third time 4 of 5 checks pass and `contact` fails: in s02 the collar is drawn over the pointing forearm, so the hand seems to come out of the collar. Frame: `out/story_01/stills_review/slice1c/s02_0006.png`.

Not started: 7 assets, 32 Shots, animatic and its approval step, music and effects, title and description, full render. The full test suite has not run since the renderer changed.

2026-12-09: the human answered "1" (one more fix, then continue). The collar fix passed: the Critic (fresh) passed all five checks on 10 frames of s01 and s02 (`out/story_01/stills_review/slice1d/`). Open, minor: s02's first 1.5 s barely changes (spec: a visible pose or expression change at least every 1.5 s), the fingertip is slightly off the seam in two frames, and both Shots use a locked front camera.

