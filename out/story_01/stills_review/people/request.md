# Judge these stills

They are ten Shots of a Short that show two new characters: `s06_*`, `s07_*`, `s22_*` to `s25_*` and `s31_*` to `s34_*`, three frames each. `reference_*.png` are frames
from a Reference Video, which is the quality bar. The characters are new: the scholar (an older man in a long black gown, white ruff, skull cap, spectacles and a thick book) and the child (a small girl in a 17th-century dress, apron and linen cap with long loose hair). Otto, the ball and the field are older assets; in s06 and s07 the field is only a stand-in for the workshop, which does not exist yet. Horses, air marks, ropes and the bench are not built yet and are missing.

Words spoken: s06 "scholars rejected: empty space." s07 "Nature will never allow it!" (scholar speaks) s22 "But the ball would not open. What is" (scholar asks at the end) s23 "holding it shut? The answer" s24 "surrounded them. Air is always" s25 "pushing on everything, from every side." s31 "together. Can I try? The child" (child speaks) s32 "twisted the valve, and air rushed back" s33 "in. What sixteen horses could not pull" s34 "apart, a child opened easily."
Look for: the scholar and the child look like clearly different people from Otto and each other; the child is much smaller; hands touch what they hold (book, tap, copper halves); faces differ from frame to frame; eyes and mouth stay above the caption band.

Open every image. Give PASS or FAIL for each, with the file name and what you saw:

- `shows_what_is_said`: the screen shows the words above happening.
- `hero_object`: the copper hemispheres read clearly as a ball in two halves.
- `contact`: hands really touch what they hold, and nothing floats or detaches.
- `captions_clear_of_face`: eyes and mouth are above the caption band at about 70% down.
- `reference_quality`: not clearly worse than the Reference frames.

Judge what a viewer would notice at normal speed. Write `verdict.json` beside this file:
{"checks": {"<name>": {"verdict": "PASS or FAIL", "evidence": "..."}}, "fixes": ["most important first"]}
