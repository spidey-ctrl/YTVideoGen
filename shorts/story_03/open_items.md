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
