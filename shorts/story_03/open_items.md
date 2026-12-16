# Builder retry of 18 Shots (s1, s3, s7, s9, s11, s18, s19, s20, s21, s39, s23, s24, s40, s27, s28, s29, s32, s42), not judged by a Critic

Each of the findings in judge.json was worked on; stills are in out/story_03/stills/. s27 and s28 have now had their last retry.

## Weak points (by my own look only)
- s1, s11: the tied neck-cloth ends read as a small white knot more than as cloth streaming in the wind.
- s9: foreground is still mostly rail, deck and sea; the splash ring is small.
- s27: the two reflected clouds in the lower half have crisp edges and may still read as patches.
- s39: the far hills' reflection is pale and even, with a straight lower edge.
- s40: the drop of oil is small and pale in the bowl.
- s42: the walking cane's tassel is mostly hidden behind the hand.

# story_03: open items (Builder retry 1, not judged by a Critic)

Stills for the Critic: out/story_03/stills/ (two per Shot, s<N>_<frame>.png, taken at 0.25 and 0.8, scale 0.35). Reference images in the same folder: franklin_mouth.png, costumes.png, ship_draw.png, franklin_wind.png, oil_vessel_draw.png (some may predate this round's drawing changes).

## Fixed this round (by my own look only)
- Oil is now a soft pale-gold translucent sheen (ship_at_sea, clapham_pond, teaspoon, bamboo_cane drops; side view of the water cutaway uses a thin gold edge via `soft`).
- Cuffs and visible fists on all Franklin/gentleman hands; far figures use `scale`; arms-only use `body: false`.
- Clapham pond wide sky is one curved sky with no seam; bank sectors taper; `bank_rise` earth bank (s14).
- Study room: light shaft and dust motes, candle on a stand with a teardrop flame (s23, s28).
- s24: plain wall (no tiles, `plain`), thin gold edge, 5 dots.
- Bishop and Dutch captain faces differ from Franklin (eye size, nose, beard, moustache).

## Shots I could not make right
- s2: the cane floats in the sky with no hand holding it (plan asks for a forearm and fist from the top right); the muddy right bank strip is not shown. Needs a hands-only Franklin entry.
- s24: the film is one thin gold line with a few dots; the back wall is a pale block, not a recognisable tank room; dots are not a perfectly even single row.
- s27: top-view film is still a flat tan disc with a thin outline on a plain blue field, not a recognisable pond (the top-view film code was not converted to the soft film).
- s32: the left arm is a long ribbon to the frame edge in the early still; the held cane is cut by the right edge.
- s29: the cane is thin against the oak trunk (readable but under the 14 px target at 0.35 scale).
- s31: the drop and ring are small; the cane crosses his chest.
- s5, s9: foam and the jar are small relative to the frame; s9 foam may still read as a band.
- s7: storm clouds are dark ellipses.
- s2/s14/s31: the bank wedge was fixed with `bank_rise` only in s14.
- s25, s26: not re-framed beyond the cuffs/fists work; check the spoon arm length (s25).

## Notes
- Short 2 shots.json untouched. New place options are opt-in. Docstrings for bank_rise, shaft, stand, scale, body, cuffs, soft are not yet written.
- Full-size renders not made (Approval Stop 2).

# Builder retry 2 (last), not judged by a Critic

Stills for the Critic: out/story_03/stills/ (two per changed Shot at 0.25 and 0.8, scale 0.35; older ones in stills_old, stills_old2).

## Done
- shots.json rewritten for the 25 failing Shots (s1, s5, s6, s8, s11, s12, s28 untouched). Chest-up Franklin Shots copy the s1/s11 camera recipe (35 mm, 1.5 m in front, chest height); s15, s21, s31 sit the whole figure 0.76 m lower so the thread lands on water inside the frame (the coat hem is cut by the waterline).
- Oil: new opt-in thin pale film (`thin_film` in clapham_pond, `film.thin` in ship_at_sea); water-slice and top views dropped in favour of low views of the pond (s2, s14, s24, s27). s24 has five gold dots (new `dots` option), plain pond water, no tank wall.
- New opt-in asset options: bamboo_cane `scale` and `dim`; clapham_pond `pond_at`, `thin_film`, `dots`, leaf `phase`. Defaults unchanged, so Short 2 and the frozen Shots look as before.
- s18 (d1): front-on, mouth open in s18_0021 (speaks), smile in s18_0065.

## Known weak points
- s9: deck and hull wall still fill about half the frame (sea about a third, not two thirds); two sleeves hold the jar. Both hands are on it, no head.
- s13: the leaf is behind his body in the middle of the Shot; it starts left and ends right.
- s15/s21/s31: cane is a shortened cane (scale 0.55); coat hem cut by the water line at the bottom; ring sits near the bottom edge.
- s17: sleeve is a plain brown forearm from the bottom; spoon about 40% of width, not 60%; near-bank band at the bottom.
- s29: oak is small (not 36% big); the cane is dark and thick but short against the lawn.
- s2, s14: bank is a large earth mass; the film is faint (a few streaks).
- s24/s27: film is faint; s27 shows streak lines. No Shot fell back to the plain-water fallback.

# Builder, 42-Shot build (Revision 2, hook), not judged by a Critic

Stills for the Critic: out/story_03/stills/ (two per Shot, s<N>_<frame>.png, early 0.25 and late 0.8, scale 0.35; earlier ones in stills_old, stills_old2, stills_old3). Made with `--out out/story_03/preview` (out/story_03/words.json is the old 63.5 s one).

## New this round
- Assets: numeral_board (boards 1/2/3, three squares, slate 1890, red cross that stamps with a thump and dust), lab_bench (plain 1890 lab, tray that takes the film, dropper with a falling drop), gentleman costume `rayleigh`, ship_at_sea option `flat` (flat sea of eight scrolling drawn swell cards, level ship, quay, deck with rail/barrel/coil, outer hull, glossy oil patch), clapham_pond option `mirror`. All opt-in; Short 2 defaults unchanged.
- Nobody stands in the pond: Franklin sides (s33, s34, s15, s21, s30) are on mud, path or pebble shore (Derwent shots moved to the pebble shore at x about -6).
- d1 (s18): front-on, mouth open and closed during the line.

## Shots I could not make right
- s37, s38, s40, s41: low pond views are mostly a pale mirror band with a mud edge; no leaves visible in s37, no visible hair-thin film line in s40, a hard vertical edge between film and open water in s38/s41.
- s35, s14: bank is a large earth mass; the film is faint.
- s7, s9: the sleeve and fist are small at the top of the frame; arms are plain sleeves; s9 jar is small.
- s2, s31: the forearm crosses the pond rim at the frame's right edge.
- s28, s29: the dropper reads like a glass blade; Rayleigh's hair reads like a cap; tray film is faint.
- s36: travellers use brownrigg and grey costumes (not hooded cloaks); the bishop is partly cut at the left.
- s39: four figures are tiny; s30, s41, s42: dusk tint is faint.
- s10: caps are inked white shapes; the oil patch is a glowing oval, not a true film.
- s27, s22, s23, s32, s17, s25, s12, s13: kept from the previous build with only timing changes.

## Builder retry 1 (revised 42-Shot plan), not judged by a Critic

Shared fixes: soft oil thread (opt-in `drop.soft`, tapering translucent gold, soft rings); tidy Franklin hair (`front_curl`, side view hem, no white wing); side-view placement with margins; reed rims instead of bank slabs (s14, s35, s37); no floating cork (cork_at off-screen or on the cane); dusk card now tints (view_layer.update fix). New options are opt-in; Short 2 defaults unchanged.

Shots I could not make right, and why:
- s6, s36, s7, s8, s9: the gentleman rig has only profile heads on a front body. Characters sit at the stated third with a profile head, never centred front-on, but bodies are front-on.
- s10: the calm patch is hidden behind near swell layers, so the whole sea is flattened (swell 1.0 to 0.3) instead. s5: sheen is a small soft patch, visible late.
- s9: jar over the rail; sleeve/hand reach and thread landing need a Critic check.
- s3, s4, s24, s19: numerals are 12-26% of frame height, not 250 px at 540 wide (board shape limit).
- s21: friends overlap the thread and sit at 55-70% of the width, not the right third (shore cannot hold them).
- s20: cork absent (plan wanted it twisting out). s42: cork cap barely distinguishable.
- s38, s40, s27, s41, s35, s14, s37: film and thread are faint or thin in low views; water is bland; s27 patch has a hard top edge; s41 leaf hard to see; s37 no rings visible.
- s13: leaf may be out of frame. s13, s15: wind not shown (side view has no streaming cloth).
- s31: Franklin tall, dusk strong. s22: hand at chin approximate. s32: cane not visible, candle large at the left edge.
- s2, s15, s31, s33, s34: thread lands near the pond rim.

# Builder, Revision (s36, s27, s28 as re-planned by the Director), not judged by a Critic

Built: s36 (flask slides along a broad cask from the bishop to the traveller, nod, smiles, glint, shadow; masts at the far edges), s27 (slanting mirror view with far bank, two oaks and their reflections, cloud reflections, reeds), s28 (room seen into a corner with bench, tray, dropper bottle and jar in front; Rayleigh's hair now covers the whole head).

Not made right:
- s36: no scrape sound; the Short has no sound.json and the Builder does not write it.
- s27: the oaks' crowns are above the frame and are seen only in the reflection.
- s28: the lamp's light does not show as a glint on the bottles beyond one star on the dropper bottle and one on a shelf flask.
- The Builder faults that judge.json names for other Shots (s1 s3 s7 s9 s11 s18 s19 s20 s21 s23 s24 s29 s32 s39 s40 s42) were not touched in this Revision.

# Builder, Revision (revision_request.md of 2026-12-14: s27 only), not judged by a Critic

s27 rebuilt: clouds, wavy strokes and reeds gone; soft sky gradient, long soft oak reflections to about 60% of the height, rainbow tint; leaf foreshortened with a contact line and no mirrored copy. Stills: out/story_03/stills/s27_0010.png and s27_0031.png. This replaces the earlier s27 notes above.

- s27: the camera still looks down about 25 degrees, not the plan's 35. At 35 the far bank and the whole oak crowns do not both fit as framed.
- s27: the oak reflections are painted about three times longer than a true mirror would show, to reach the plan's 60%.
- s27: the contact line runs into the leaf's ink outline and reads as a dark blue rim; the leaf's soft reflection below is faint.
- s27: the left oak's outer twigs sit about 40 px from the left edge at 540 wide (inside the 60 px margin), as before.

# Builder, Revision (s20 and s32 as re-planned by the Director on judge.json of 22:10), not judged by a Critic

Stills: out/story_03/stills/s20_0019.png, s20_0057.png, s32_0007.png, s32_0019.png. New asset options are opt-in; no CHANGED line for any passing Shot.

- s20: the cane is at about 75% of the width, not 60%, so that it clears his nose; he reads about 65% of the height, not 75%, to keep the left margin. The oil dome is small in the early still, and the dark hollow is a small sliver.
- s20: the near sleeve makes a sharp V at the elbow.
- s32: the bent head still looks toward us; it reads by the low brows, lowered lids and the head sunk over the collar, not by a true forward bend.
- s32: the sleeve is a short loop from the near shoulder, and its white cuff is barely visible; the mouth is partly lost against the neck-cloth; the plain desk top fills the lower 40%.
- s23, s39, s40 and s42 (Builder faults in the same judging) were not touched: this run was the Revision only.

# Builder, Revision (s32 re-planned) and the Builder faults of judge.json of 22:46 (s20, s23, s32, s39, s40, s42), not judged by a Critic

Stills: out/story_03/stills/ s20_0019, s20_0057, s23_0014, s23_0042, s32_0007, s32_0019, s39_0009, s39_0025, s40_0007, s40_0019, s42_0005, s42_0013. No CHANGED line for any passing Shot. New asset options are opt-in; two changes are to drawings only these Shots use (franklin facing bent, figure minister aghast mouth).

Weak points (my own look):
- s20: the dark hollow beside the cork is a small sliver; the dome is small in the early still.
- s32: the head reads as bent by the lowered lids more than by its pose; the writing arm's upper end still shows as a rounded shoulder over the coat; the hand covers part of the line above the nib.
- s39: the wooded islets are small and busy against the reflection; the reflected clouds have crisp edges; the lake fills about 40% to 82%, more than the planned 75%.
- s40: the stone, spoon and bead are a frame sprite that grows with the push-in, not a true 3D thing.
- s42: the foreground (path, fallen limb, rocks, ferns) is dressing I added; there is still open grass between the path and the limb.
