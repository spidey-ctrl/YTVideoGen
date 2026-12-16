# Critic verdict: look test (ticket 01)

**Overall: FAIL.** The style direction works (flat ink character in a 3D set; the opening medium shot is close to the Reference Video), but there are visible defects and it is clearly weaker than the reference from 2.6 s on.

Captions and audio were not judged. They are left out on purpose.

## Ticket checks

| Check | Verdict | Evidence |
|---|---|---|
| 9 s, 1080x1920, 30 fps | PASS | 270 frames |
| Character, Hero Object, one textured set, at least 4 Shots | PASS | 5 Shots, cuts at 1.5, 2.6, 4.7, 6.8 s |
| Side-by-side video and still sheet | PASS | Both present; the video is 9 s |
| Character performs the action and changes expression | PASS | Cranking at 0-1.5 and 4.8-6.8 s; deadpan, grimace, surprise, laugh |
| Render time recorded | PASS | 3664.6 s, 13.57 s/frame. At that rate a 70 s Short takes about 8 hours |
| Human approval | Not judged | The human's to give |
| Decision record for the method | FAIL | `docs/adr/` holds only 0001. It may be intended to follow approval |

## Frame checks

| Check | Verdict |
|---|---|
| All elements properly framed | FAIL |
| Character drawn cleanly | FAIL |
| Character holds the tool | PASS |
| Action reads, especially in close-up | FAIL |
| Character lighting | FAIL |
| Motion and acting | FAIL |
| Set quality and depth | FAIL |
| Not clearly worse than the reference | FAIL |
| No placeholder or cut-off text | PASS (there is no text) |

### FAILs (Builder fixes unless noted)

1. **Framing, 2.6-3.4 s:** the top of the character's head sticks into the bottom right corner of the fort Shot, a large cut-off white disc and headband. It looks like a mistake. At about 1.0-1.5 s the head is also clipped by the left edge.
2. **Rig, 0-9 s:** arms are loose strokes laid on the torso. At 0.2 s the near arm starts with a blunt square end in mid-chest and the far arm starts inside the chest. At 8.5 s one arm starts with a notch beside the shoulder and its tip pokes into the hand disc. Belt ends stick out as loops past the body.
3. **Close-up, 1.5-2.6 s:** the hands are big brown discs on glossy black tubes, the same shape and colour family as the brace, so hand and tool merge. The board is already a full regular pegboard, so no new hole appears and drilling has no result. The wall behind is a soft beige blur.
4. **Lighting, 4.7-6.8 s:** the white face turns flat grey and the character, board, cart and wall sink into one muddy brown. In the reference's corner Shot (8.4 s) the face stays bright, with rim light and long grass shadows.
5. **Motion, 6.8-7.2 s:** the crank and hands do not turn; he is posed as drilling but only bobs. At 7.5-8.0 and 8.2-9.0 s the surprise and laugh are held poses with a slight bob. Nothing on screen causes either, so they read as an expression demo (Director). Surprise to laugh switches with no build.
6. **Set, 2.6-4.7 s and gateway Shots:** the view through the arch is a flat painted card (two triangle hills and a trapezoid road). The pavilion is smooth untextured red. The sky and fort have no distance.
7. **Against the reference, 2.6-4.7 s:** the reference (about 2.0-3.5 s) flies past the gate, over the wall and out to a valley. Ours is a slow tilt up a flat wall that ends on a pavilion and sky, with no character, event or reveal (Director).

## Five most valuable improvements, in order

1. Make the fort Shot a real camera move through 3D depth, ending on a modelled landscape in place of the painted card, and keep the stray head out of it.
2. Clean up the character rig: arms joined at the shoulders, no stroke ends over torso or hands, hands that read as hands gripping the brace.
3. Keep the character's face bright in every lighting setup, and add rim light and a contact shadow to separate it from the set.
4. Make drilling produce something visible: a mostly blank board, a new hole opening, chips, body weight pushing in, and the crank turning whenever he is posed to drill.
5. Give the reaction a cause and better acting: something that startles him, anticipation, then larger head and body movement instead of held poses.

Extra frames used are in `out/look_test/critic/`.
