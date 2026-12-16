# Critic verdict: one_beat test beat

**Overall: FAIL**

Judged: the three contact sheets, full frames, `words.json`, `script.json`, the two Reference Video sheets, and `one_beat.mp4` itself (frame extraction, ffprobe, ffmpeg measurements). No code read. Length, music and effects are out of scope.

## Picture

| Check | Result |
|---|---|
| 1080x1920, 30 fps | PASS |
| 2.5D Look (flat ink-outlined character in a 3D set) | PASS |
| New Shot every 1.5-2.5 s | **FAIL** |
| Visible pose or expression change at least every 1.5 s | PASS |
| Near-still frames under 5% | PASS (ffmpeg freezedetect, noise 0.003, 0.1 s: none found; not the project's measure script) |
| Captions: bold white, black outline, 1-3 words, about 70% down | PASS |
| Captions leave eyes and mouth clear | PASS |
| No placeholder or cut-off text | PASS |
| Holding hands touch the drill | PASS (hands follow the crank; arm drawing is judged below) |
| Mouth moves only during the Dialogue Line | PASS (every frame 3.00-4.27 s checked: moves about 3.20-4.03 s, line is 3.17-4.06 s) |
| Screen shows what is said | **FAIL** |
| No broken frames | **FAIL** |
| Not clearly worse than the Reference Video | **FAIL** |

## Voice and audio

| Check | Result |
|---|---|
| Stereo | PASS (2 channels) |
| Final mix -14 LUFS | **FAIL** |
| Male Narrator, different voice for the man, line quality | **FAIL** (not verified: I cannot listen. The human should hear it) |

Pace, for information: 21 words in 5.77 s is about 3.65 words per second, inside 3.3-3.7.

## Failures

1. **Loudness, whole clip.** Integrated loudness measures -21.8 LUFS; the target is -14. Fix: Builder (audio mix script).

2. **Last frame, 5.73 s.** The final frame (frame 172) has the whole set suddenly dark brown while the character and caption stay bright. It reads as a flash or glitch. Fix: Builder.

3. **Shot length, 3.17-4.17 s.** The Dialogue Shot lasts 1.00 s, under the 1.5 s floor. Cuts are at 1.53, 3.17 and 4.17 s, giving 1.53, 1.63, 1.00 and 1.60 s (average 1.44 s). Fix: Director.

4. **Screen does not show what is said.**
   - 0.00-1.53 s, "The enemy was one day away": no enemy, distance or time is shown, only the man drilling. The Reference Video cuts to the army when it mentions it (ref_cart_a, 3.8 s).
   - 4.17-5.77 s, "Nobody in the fort understood why": nobody else is on screen. The man is alone, so there is no one failing to understand. The Reference Video shows puzzled onlookers.
   Fix: Director (Shots), then Builder (extra characters or enemy).

5. **Worse than the Reference Video: close-up, 1.53-3.17 s.** The drill is a smooth black bent pipe, the same colour and thickness as the man's arms, so arms and tool merge into one tangle. The hands are huge flat white discs with no grip, and one covers much of the tool (2.50 s). The drill bit is tiny and sits in a hole that already exists, so no new hole is seen being made. The Reference close-up (ref_cart_a, 1.9 s) shows a long metal auger that reads at once. Fix: Builder.

6. **Worse than the Reference Video: arms, whole clip.** The black forearms cross and loop under each other like hoses (0.00 s, 3.25 s, 4.50 s, 5.25 s). The teal sleeves look pasted on the torso, with black lines starting at odd points (5.50 s: the far sleeve ends in a stub). It is hard to tell which arm goes to which hand. Fix: Builder.

The character's face, the expressions, the captions and the wide-shot set are close to the Reference Video.
