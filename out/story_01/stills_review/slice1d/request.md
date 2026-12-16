# Judge these stills

They are the first two Shots of a Short: ten frames, `s01_*.png` and `s02_*.png`, from several moments of each Shot, so judge the arm in every frame. `reference_*.png` are frames
from a Reference Video, which is the quality bar. The assets are new: the set (a field outside 1650s
Magdeburg), the character (Otto, the mayor) and the Hero Object (two copper hemispheres).

Words spoken: s01 "He joined two copper bowls with", s02 "no glue and no screws,".
In s01 Otto should bring the two halves together; in s02 he shows that nothing holds the seam.

Open every image. Give PASS or FAIL for each, with the file name and what you saw:

- `shows_what_is_said`: the screen shows the words above happening.
- `hero_object`: the copper hemispheres read clearly as a ball in two halves.
- `contact`: hands really touch what they hold, and nothing floats or detaches.
- `captions_clear_of_face`: eyes and mouth are above the caption band at about 70% down.
- `reference_quality`: not clearly worse than the Reference frames.

Judge what a viewer would notice at normal speed. Write `verdict.json` beside this file:
{"checks": {"<name>": {"verdict": "PASS or FAIL", "evidence": "..."}}, "fixes": ["most important first"]}
