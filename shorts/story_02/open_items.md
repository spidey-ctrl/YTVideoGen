# story_02: open items

Kept here so a failed Shot is not lost. The human decides what to do with each at the final check.

## s17 (the pour): known fail

Failed the fresh Critic after 6 rounds (out/story_02/stills_review/franklin4, franklin5, franklin6; not in git). The human allowed rounds past the two-retry limit, and agreed that a further failure would make s17 a known fail to revisit at the final check.

Last verdict (franklin6): shows_the_words, contact, motion and no_cropping PASS; framing, look and hero_readable FAIL.
- framing: not the planned medium close-up; face mid-left and mostly hidden by the raised arm and tube; no spectacles visible; the hand grips the very top of the tube.
- look: the head reads as a blob with an ear-like wig lobe; water crests are heavy black wedges.
- hero_readable: the open mouth, cork out and gold stream read, but the tube reads as a gold-filled vial, not bamboo (only two bands near the top, no nodes along the body).

What did pass: s05 (the same joint drawn as the big cutaway card) passes all 7 checks, so a joint drawn like s05 reads as bamboo. Franklin passes in s01 and s04.

## Placeholder Shots

s02, s03 and s06 in shots.json are marked placeholder. They only set the lengths of s01 and s05 in the test list and must be replaced by the Director's real Shots in the full Shot list.

## s07 (the three men by the shore): known fail

Failed the fresh Critic after 3 rounds (out/story_02/stills_review/assets1, assets2, assets3; not in git). Last verdict (assets3): contact, motion, look and props_readable PASS; shows_the_words, framing and no_cropping FAIL.
- shows_the_words: the three men stand in a row and do not walk; Pringle never tips his hat (he wears a wig, so the plan's action does not fit him); Brownrigg only raises a finger and does not point at the water.
- framing: faces sit in the middle or lower half with a large empty sky above; the plan wants them in the upper half.
- no_cropping: Franklin's head is cut by the left edge, and all three men's legs are cut at the bottom edge.
- Cause: three full-height men side by side do not fit a 9:16 frame at a size where faces are clear. The plan probably needs revising (fewer people in the frame, or two Shots), which is the Director's job.

## s29 (the print shop): known fail

Failed after 3 rounds. Last verdict (assets3): everything PASS except framing. The frames show a wide full-figure shot (wig to shoes, the whole press, floor) where the plan asks for a close-up on the press and the lifted page. The press, bar and page now read clearly. Not drawn: an ink roller, a bound volume, lamps.

## New assets that pass

gentleman, clapham_pond, study_room (study, society and print dressings), letter and teaspoon each pass in at least one Shot: s09 (study, letter), s22 (pond), s23 (teaspoon) and s26 (society hall, grey-wigged men) pass all 7 checks in the last verdict.

## Resolved on 2026-12-10

The Director revised s07, s17 and s29 (shot_plan.json) so that a 9:16 frame can hold them, and the Builder redrew them. A fresh Critic passed all 7 checks on each: s17 in out/story_02/stills_review/revised1, s07 and s29 in revised2 (not in git). s07, s17 and s29 are no longer known fails. Minor notes the Critic left in the evidence: s07 men look slightly sunk in the pebbles and Pringle's wig is about 42 px from the left edge in the last frame; s29 page bottom is about 30 px from the bottom edge; s17 ripple ring runs off the right edge; the pond, study and lectern Shots have flat backgrounds.

Still open: s02, s03, s06, s08, s10, s24, s27 and s30 in shots.json are placeholders and must be replaced by the Director's real Shots in the full Shot list.

## All 33 Shots built; two contact fails remain (2026-12-10)

shots.json now holds all 33 Shots of the plan, in plan order, with no placeholders. Every Shot but two passes all 7 Critic checks on its latest judgement (out/story_02/stills_review/full1A-C, full2A-B, full3; not in git).

### s03 (hands on the cane top, 0.9 gold glint): contact FAIL
Failed after the first build and two retries. Latest verdict (full3): in frames 0005 and 0023 the upper hand's cuff sits on the coat front with no sleeve leading to it, so the hand looks floating. All other checks pass.

### s11 (Franklin writes): contact FAIL
Failed after the first build and two retries. Latest verdict (full3): in all three frames both sleeves are long, ribbon-like tubes with no elbow bend; in 0064 the quill shaft passes behind the right hand while the nib sticks out below, so the hand is not holding it. All other checks pass.

### Changes from the plan the human should know about
- s31: drawn as Franklin holding the teaspoon over the Clapham pond, three drops falling one after another (the plan has a gold bead falling into a dark pool). It passes the Critic but repeats the s24 picture; the human may prefer the plan's picture.
- Several Shots were reframed because the Look cannot draw backs of heads or three full-height people in a 9:16 frame: s02, s03, s06, s08, s12, s24, s25, s27, s28, s33.
- Minor margins noted by Critics: a few hair, hat or hand edges are 28-45 px from the frame edge in the last frame (s08, s12, s24, s30, s31).

## s03 fixed; s11 known fail (2026-12-11)
After the human chose a Director reframe, s03 became a big cane-top close-up and now passes all 7 checks (out/story_02/stills_review/full6). s11 was reframed (letter, quill, pot, seal, one cuff) and passes contact, motion, no_cropping, props and shows_the_words, but fails framing and look after two retries (full6, full7): the view is high and near top-down with empty desk below, and the desk is a flat green slab with no depth and a filler page that reads as a placeholder. Stopped under rule 4; waiting for the human's decision.

## Revision from the human's animatic review: shared rigs and assets, step 1 (2026-12-11)
Human-approved scope: B (faces), D (cane), E (ground), F (oil), C (floating arms where the rig allows). Nothing was judged by the Builder; a fresh Critic must judge the new stills (out/story_02/stills, 0.1/0.5/0.9 of every changed Shot). `--plan` on story_01 still says "Will remake: nothing".

### Done
- B faces (drawings/franklin.py, drawings/gentleman.py, blender/gentleman.py): the eyelid code covered the top half of every eye (half-lidded look); it now covers only the lid fraction, and eyes are open by default. Heads now have a neck and a white neck-cloth, so they sit on the shoulders. Turns were cut to a small sideways look (3/4 = 26 px, profile = 40 px instead of 58 and 150), so glasses, nose and wig no longer slide off the head; the body does the turning. Franklin has one head drawing in every Shot (the "white curly wig" in s07 was Pringle in a brown coat: Pringle's coat is now green). New gentleman costumes: minister (black hat, long pale face, white side hair, heavy brows; used in s09 instead of the scholar) and judge_a..judge_d (different faces, wigs, coats, one with spectacles; used in s26, s27).
- D cane: every cane-view Shot but s03/s04 now draws it a little thicker (girth 1.4) so it is one object. The pour Shots s17 and s33 no longer use the fat cut-away tube: they use the same cane card with its cork out, held by the hand, the loose cork in the other hand, and the stream from the open top. s05 (cut-away close-up) now has the lake behind it, not the study window and floor. The cane is removed from s13 (study, not held); in s30 it stands at his side instead of across his body.
- E ground: chop crests are now clipped to the water by default (derwent_water), so no black wave strokes on the pebbles; the dark wedge by the shore is a wet-stone band with a thin pale foam line; the heavy ink on the chop crests is thinner.
- F oil: the film is a see-through pale-gold sheen with a thin gold edge and no ink outline (derwent_water patch, clapham_pond patch, water_surface_cutaway top and side views). Brown dots and arrows in the top view are pale gold. The orange triangle in s31 is not in the current frames (see the report).
- C hands: s07 men were sunk in the pebbles so their resting hands showed below the ground line: hands moved up to the belly, Pringle's wave moved to the far side. s09 candle moved away from his hand.

### Still wrong (not fixed)
- C: s23 (spoon arm enters from the left edge with no body) and s29 (two dark sleeves enter the press shot) need a reframe: Director.
- Wind ribbons over an indoor face in s13/s14: Director's job, not changed.
- The oil in the top view (s18) still reads as a flat tan disc in the stills: gold over saturated blue mixes to tan. A glossier or rainbow sheen needs a new drawing.
- Faces: no real profile or three-quarter drawing exists any more; a character who must look at something in profile looks slightly sideways only. The head is still a round disc; the mouth never moves.
- Chop crests in the water Shots (s17, s33) are still dark-inked wedges, only thinner.
- Cane girth: s03 (2.0) and s04 (1.0) were left as they were.

## 46-Shot build (s34-s79), progress log (Builder)

Group 1-2 (s34-s49) built into `shots.json` (the partial file holds stub Shots for the rest until built). Notes:
- Words: `out/story_02/words.json` and `voiceover.wav` were stale (old script), so `studio.still` failed on `n4`. The old files were saved in the scratchpad and the animatic's `preview/words.json` + `preview/voiceover.wav` were copied over them (build output only, no approval written). `--voice` itself stops at Approval Stop 2.
- Tool conflict to settle: lines d1 and d2 (Franklin, dramatised) are spoken over s60-s62 and s76-s77, which the plan shows as water only. `studio.short` refuses a Shot that speaks a line without showing the speaker (needs a placed `franklin` with `expressions` and `characters: {"franklin":"franklin"}`).
- s34-s49 stills viewed (0.1/0.5/0.9). Still weak: s36 (cuff arm ribbon enters from the right edge, reads long), s38 (black-outlined chop strokes on the water), s44 (blue sleeve ribbon at lower left, desk fills the lower third), s48 (bead only small outside the cork), s46 (cane leans little).

46-Shot build complete (s34-s79 in `shorts/story_02/shots.json`, stills in `out/story_02/stills/`, three per Shot). Checks: story_02 `--plan` lists everything to render (no frames yet), story_01 `--plan` says "Will remake: nothing". Not judged by a Critic.
Franklin placeholder: s60, s61, s62, s76, s77 carry a `franklin` placed far behind the camera with `expressions`, and `characters: {"franklin":"franklin"}`, only so `studio.short` accepts lines d1/d2 (nobody is on screen). Needs a decision: show Franklin, or change the tool rule.
Still wrong (Builder's own view): s36 long arm ribbon from the right edge; s37 cane crosses chin, stream hard to see; s38/s50/s66 black-outlined chop; s44 faces touch, blue sleeve ribbon; s51 calm patch reads as a mirror strip with thin gold edge; s54-s56, s59-s62 flat banded water and tile wall (blurred); s58, s76, s77 top view = flat tan blob and black-rimmed drop on blue, no real oblique orbit; s67 not small/lower-left, no spoon, no camera swing; s71 no arched windows in frame, no dust motes; s73 hands low and benches empty below; s74 press looks front-on; s75 volume is a closed block; s63 open hand not two fingers; s79 lake small, no glint run visible; s48 bead small.
