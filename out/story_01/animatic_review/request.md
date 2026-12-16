# Judge this rough animatic

It is a 64.1 s Short, rendered quickly with its Voiceover and captions but with no music or sound effects yet, so
loudness is not judged. You cannot play it. You have:

- `sheet_1.jpg` to `sheet_4.jpg`: one frame per second, 16 frames per sheet in reading order (left to right, top
  to bottom). Sheet 1 is 0-15 s, sheet 2 is 16-31 s, sheet 3 is 32-47 s, sheet 4 is 48-63 s.
- `frame_3s.png`, `frame_11s.png`, ... `frame_61s.png`: eight full frames, so you can judge captions and detail.
- `reference_*.png`: frames from a Reference Video, the quality bar.

Measured by script (do not redo): 1080x1920 at 30 fps PASS; length 64.1 s PASS; pace 3.56 words/s PASS; stereo PASS;
near-still frames 1.8% PASS; captions never cover eyes or mouth, checked by script on every frame, PASS.

Shots (start-end in seconds, the words spoken):
  0.0-  1.6  s01: "He joined two copper bowls with"
  1.6-  3.3  s02: "no glue and no screws,"
  3.3-  5.0  s03: "then had sixteen horses try to"
  5.0-  6.7  s04: "tear them apart. This was Otto,"
  6.7-  8.6  s05: "a German mayor chasing something most"
  8.6- 10.9  s06: "scholars rejected: empty space."
 10.9- 12.6  s07: "Nature will never allow it!"
 12.6- 14.2  s08: "Then let us ask nature."
 14.2- 16.3  s09: "First, he pumped water out of a wooden barrel."
 16.3- 18.3  s10: "But water and air crept in through the wood."
 18.3- 20.2  s11: "So he started pumping out the air itself."
 20.2- 22.7  s12: "His new pump used a piston to drag air out,"
 22.7- 24.8  s13: "and little flaps to stop it coming back."
 24.8- 27.3  s14: "To show off that pump, he designed a ball from two"
 27.3- 29.7  s15: "copper halves, about twenty inches wide."
 29.7- 31.5  s16: "He sealed the rims with waxed leather,"
 31.5- 33.5  s17: "pumped out the air, and shut the valve."
 33.5- 35.6  s18: "Finally, to test its grip, eight horses"
 35.6- 38.0  s19: "lined up on one side, and eight on the other."
 38.0- 39.6  s20: "Now, pull! Hooves dug into the"
 39.6- 41.3  s21: "dirt, and the harnesses creaked."
 41.3- 43.0  s22: "But the ball would not open. What is"
 43.0- 44.5  s23: "holding it shut? The answer"
 44.5- 46.1  s24: "surrounded them. Air is always"
 46.1- 48.2  s25: "pushing on everything, from every side."
 48.2- 50.0  s26: "Usually, air inside a ball pushes"
 50.0- 51.5  s27: "back, so you never notice."
 51.5- 53.7  s28: "But Otto had removed most of that inside air."
 53.7- 55.2  s29: "With little left to push back, the"
 55.2- 56.7  s30: "outside air squeezed the halves"
 56.7- 58.5  s31: "together. Can I try? The child"
 58.5- 60.2  s32: "twisted the valve, and air rushed back"
 60.2- 62.1  s33: "in. What sixteen horses could not pull"
 62.1- 64.0  s34: "apart, a child opened easily."

Judge, as a viewer on a phone, with PASS or FAIL and the second or Shot for each FAIL:
- `hook`: does the first 3 seconds show something strange and clear that makes you keep watching?
- `story_flow`: does each Shot follow from the last; is it clear who is who (Otto, the scholar, the child, the horses)?
- `shows_what_is_said`: across the Short, does the picture show what is being said?
- `mechanism_clear`: do Shots 24-30 make the air-pressure idea understandable with pictures (not signs)?
- `payoff`: do the last Shots give the payoff (the child opens the ball easily)?
- `variety`: size and angle change from Shot to Shot, with visible acting at least every 1.5 s?
- `captions_legible`: captions are bold white, outlined, 1-3 words, readable on the frames you see.
- `reference_quality`: not clearly worse than the Reference frames.
Write `verdict.json` in this folder: {"checks": {"<name>": {"verdict": "PASS or FAIL", "evidence": "..."}}, "fixes": ["most important first, with the Shot id and which agent should fix it"]}.
