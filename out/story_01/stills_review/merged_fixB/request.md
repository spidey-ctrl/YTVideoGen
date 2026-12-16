# Judge these stills

They are all 34 Shots of the Short, two frames each (`sNN_a.png` early, `sNN_b.png` late in the Shot): 68 frames. `reference_*.png` are frames
from a Reference Video, which is the quality bar. The assets are new: the set (a field outside 1650s
Magdeburg), the character (Otto, the mayor) and the Hero Object (two copper hemispheres).

Words spoken in each Shot (from shot_plan.json):
- s01: "He joined two copper bowls with"
- s02: "no glue and no screws,"
- s03: "then had sixteen horses try to"
- s04: "tear them apart. This was Otto,"
- s05: "a German mayor chasing something most"
- s06: "scholars rejected: empty space."
- s07: "Nature will never allow it!"
- s08: "Then let us ask nature."
- s09: "First, he pumped water out of a wooden barrel."
- s10: "But water and air crept in through the wood."
- s11: "So he started pumping out the air itself."
- s12: "His new pump used a piston to drag air out,"
- s13: "and little flaps to stop it coming back."
- s14: "To show off that pump, he designed a ball from two"
- s15: "copper halves, about twenty inches wide."
- s16: "He sealed the rims with waxed leather,"
- s17: "pumped out the air, and shut the valve."
- s18: "Finally, to test its grip, eight horses"
- s19: "lined up on one side, and eight on the other."
- s20: "Now, pull! Hooves dug into the"
- s21: "dirt, and the harnesses creaked."
- s22: "But the ball would not open. What is"
- s23: "holding it shut? The answer"
- s24: "surrounded them. Air is always"
- s25: "pushing on everything, from every side."
- s26: "Usually, air inside a ball pushes"
- s27: "back, so you never notice."
- s28: "But Otto had removed most of that inside air."
- s29: "With little left to push back, the"
- s30: "outside air squeezed the halves"
- s31: "together. Can I try? The child"
- s32: "twisted the valve, and air rushed back"
- s33: "in. What sixteen horses could not pull"
- s34: "apart, a child opened easily."

Open every image. Give a verdict per Shot (PASS or FAIL for each check, with the file name and what you saw):

- `shows_what_is_said`: the screen shows the words above happening.
- `hero_object`: the copper hemispheres read clearly as a ball in two halves.
- `contact`: hands really touch what they hold, and nothing floats or detaches.
- `captions_clear_of_face`: eyes and mouth are above the caption band at about 70% down.
- `reference_quality`: not clearly worse than the Reference frames.
- `acting_changes`: something changes (pose, face, camera, motion) between the a and b frame; nothing static for more than 1.5 s.

Judge what a viewer would notice at normal speed. Write `verdict.json` beside this file, with one entry per Shot id:
{"shots": {"s01": {"checks": {"<name>": {"verdict": "PASS or FAIL", "evidence": "..."}}, "fixes": ["most important first"]}}}
