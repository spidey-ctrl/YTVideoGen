# Judge these stills

They are Shots of a Short, named `s05_*.png` to `s17_*.png` (Otto's workshop: flask, barrel with cut-away window, vacuum pump with cut-away piston and flap valves, drawing sheet, cord, leather seal) and `s24_*.png` to `s30_*.png` (the field with blue air marks: wisps, dots, push arrows, and the cut-away ball). `reference_*.png` are frames from a Reference Video, which is the quality bar. The new assets are the workshop set, the water barrel, the vacuum pump and the air marks. The scholar, the horses and the child are not built yet, so those Shots show only Otto, the ball and the marks; a missing figure is not a fault of these stills.

Words spoken per Shot are in `shorts/story_01/script.json` and `shot_plan.json` (the `words` and `action` of each Shot). Judge whether each Shot shows its action, whether the cut-aways (barrel window, pump cylinder and flaps, cut-away ball with dots and arrows) read at a glance on a phone, and whether hands touch what they hold.

Open every image. Give PASS or FAIL for each, with the file name and what you saw:

- `shows_what_is_said`: the screen shows the words above happening.
- `hero_object`: the copper hemispheres read clearly as a ball in two halves.
- `contact`: hands really touch what they hold, and nothing floats or detaches.
- `captions_clear_of_face`: eyes and mouth are above the caption band at about 70% down.
- `reference_quality`: not clearly worse than the Reference frames.

Judge what a viewer would notice at normal speed. Write `verdict.json` beside this file:
{"checks": {"<name>": {"verdict": "PASS or FAIL", "evidence": "..."}}, "fixes": ["most important first"]}
