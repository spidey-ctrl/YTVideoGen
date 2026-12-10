# 07: First full Short

**What to build:** an approved script becomes an animatic (Approval Stop 2) and then a finished Short with a title and description (Approval Stop 3).

**Blocked by:** 04 Revisions, 05 Critic and measured checks, 06 Approved script.

**Status:** done

- [x] Director writes the Shot list and the list of missing assets
- [x] Builder makes the assets and adds them to the Asset Library index
- [x] Animatic approved before the full render
- [x] Music and effects added, each licence logged, mix at -14 LUFS stereo
- [x] All spec checks pass
- [x] The human approves, after any Revisions they ask for

## Comments

2026-12-09: stopped under rule 4, waiting for the human.

Done: Voiceover (64.1 s, 3.56 words per second), Shot plan of 34 Shots (`shorts/story_01/shot_plan.json`), renderer for Shots that place assets, `studio.still`, and the first 3 of 10 assets (field, Otto, copper hemispheres) with Shots s01 and s02.

The Critic judged those stills three times (first try and two retries). The third time 4 of 5 checks pass and `contact` fails: in s02 the collar is drawn over the pointing forearm, so the hand seems to come out of the collar. Frame: `out/story_01/stills_review/slice1c/s02_0006.png`.

Not started: 7 assets, 32 Shots, animatic and its approval step, music and effects, title and description, full render. The full test suite has not run since the renderer changed.

2026-12-09: the human answered "1" (one more fix, then continue). The collar fix passed: the Critic (fresh) passed all five checks on 10 frames of s01 and s02 (`out/story_01/stills_review/slice1d/`). Open, minor: s02's first 1.5 s barely changes (spec: a visible pose or expression change at least every 1.5 s), the fingertip is slightly off the seam in two frames, and both Shots use a locked front camera.

2026-12-09: all assets built (field, Otto, copper hemispheres, scholar, child, horse, workshop, water barrel, pump, air marks) and all 34 Shots merged in `shorts/story_01/shots.json`. Fresh Critics judged every Shot (`out/story_01/stills_review/merged`, `recheck1`, `recheck2`). 32 of 34 pass. Stopped under rule 4, waiting for the human: s03 and s20 still fail after two retries.

- s03 ("then had sixteen horses try to"): only one team of 5-6 horses shows, the other is a cropped head, and the camera is near ground level where the plan wants a high wide shot.
- s20 ("Now, pull! Hooves dug into the"): no hooves or lunge show, and Otto's arm, hand and expression are identical across the Shot.

Frames: `out/story_01/stills_review/recheck2/s03_m.png` and `s20_m.png`. Optional notes the Critic raised and nobody fixed: s17 hand on the tap, s11 wisps at the nozzle, s09 stroke size, s34 grip, s27 hand through the ring.


2026-12-09 (Mac): the human said "fix all open items". Two rounds on s03, s09, s11, s20, s27 (cameras, Otto and team placement, s27 hand grip and half-lift gap); fresh Critics judged 7 Shots each (`out/story_01/stills_review/final1`, `final2`, not in git). Round 2: only s27 passes. Stopped under rule 4, waiting for the human.

- s03: ball small at about 56% height; rope looks slack at both ends; the team is cut by the right edge.
- s20: Otto small in the mid-ground, face about 30% from the top; ball hangs without a visible rope; two horses cut at the right edge.
- s09: the water bucket is cut by the right edge. s11: Otto never grabs the pump lever, pump and barrel cut at the edges.
- s17 and s34 were not changed this round, yet they passed round 1 and failed round 2 (s17: pump base and hose cut at the left edge; s34: gloves hover over the bowls). The Critic is not steady on these.
- The Mac move: Blender, ffmpeg-full, venv; `shots.json` edits are not yet shown in an animatic.

2026-12-09 (Mac, later): the human chose "1+4". s09, s11, s17 and s34 were reverted to their earlier passing state; s27 keeps its passing fix. s03 and s20 were replanned (fewer horses, thick rope; `shot_plan.json` updated). Fresh Critic, round 3: both FAIL (s03: horses cut at the right edge, rope not visible along the team; s20: face at 40-45% from the top, no visible rope, second horse cut). A last attempt (s03 wide lens with 4 horses uncropped but small; s20 one horse) was not judged. Stopped under rule 4. Root cause: the nearest horse hides the rope in side view and horses are too wide for 9:16; needs a change in studio/blender/horse.py.

2026-12-09 (Mac, later still): the human chose the Builder change to the horse and rope. Tried a `front` setting in studio/blender/horse.py that moves the first rope run toward the camera across the flank. It had no visible effect: the horse's flank draws over the rope however far the rope is offset (draw order, not position). Reverted; nothing in horse.py changed. s03 and s20 still fail (rope not visible along the team; s20 face too low and a horse cut at the right edge). Stopped under rule 4. Next: find why the flank hides the rope (material or sort priority in `studio/blender/common.py`) and fix there.

2026-12-09 (Mac, later): root cause of the s03/s20 rope failure found: the ball's rope sat at the same depth as the horse's flank, so the flank hid it. Fix: ball placed 0.35 m toward the camera in s03 and s20 (no code change). s20 now shows one lead horse (plan text updated, human's decision on fewer horses). Fresh Critic (`out/story_01/stills_review/final5`, not in git): s03 and s20 PASS all five checks. Minor notes: rope thin not thick, no visible slack-to-taut change in s03, s20 face about 32-34% from the top at the start. s09, s11, s17, s34 reverted; s27 passes. Animatic remade next.

2026-12-09 (Mac): the human approved the animatic ("approve the animatic"; `shorts/story_01/animatic_approval.json`). Music and effects: the human chose to generate them locally. `studio/soundtrack.py` synthesises the score and 18 kinds of effect, cues in `shorts/story_01/sound.json`, wired into `studio.short` as the `audio` stage (mix.wav; -14.1 LUFS stereo measured on the 0.35 animatic). Licence logged in `docs/licences.md` (generated here, no third-party licence). Next: full-size render, `studio.check`, title and description, Approval Stop 3.

2026-12-09 (Mac): full-size render of story_01 made (`out/story_01/story_01.mp4`, 64.1 s). `studio.check`: all 15 checks PASS, including the fresh Critic's 8 (`out/story_01/review/ef934306eec3`). Title options, description and sources: `shorts/story_01/upload.md`. Full test suite: 38 tests OK. Waiting at Approval Stop 3 for the human's words. Open, minor: s03 shows 4 horses and s20 one (the Critic noted 6-8 horses at 3.5-5 s where the script says sixteen); weakest acting at 4-5 s, 6-6.5 s and 58.5-59.5 s; script lines n1 ("no glue and no screws") and n10 ("to test its grip") are looser than their claims.json sources.

2026-12-10: Approval Stop 3: the human said "approve story_01" (`shorts/story_01/final_approval.json`). Their open minor notes stay open: n1 and n10 looser than their sources; s03 shows 4 horses and s20 one; weakest acting at 4-5 s, 6-6.5 s and 58.5-59.5 s.
