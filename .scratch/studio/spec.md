# Studio: narrated story Shorts in the 2.5D Look

**Status:** ready-for-agent

## Problem Statement

Each video so far was generated as a new code project from one long prompt. It used a lot of model quota, one agent graded its own work, and the result fell well short of the Reference Videos (see `VideoReview/`).

## Solution

One reusable Studio, built and run in Google Antigravity with Gemini 4 Hydrogen. The human picks a Story, approves at set stops, asks for Revisions in plain words, and uploads the finished Short.

## User Stories

1. As the human, I want three Stories proposed, so that I only choose.
2. As the human, I want the script with a source for every claim, so that I can approve it with confidence.
3. As the human, I want the Voiceover made for me, so that I record and upload nothing.
4. As the human, I want a male Narrator and different voices for characters, so that dialogue is easy to follow.
5. As the human, I want to approve the art style on an 8-10 second test before anything else is built, so that no effort goes into a look I'd reject.
6. As the human, I want a quick rough animatic, so that I can fix direction before the full render.
7. As the human, I want to approve the final Short, so that nothing is published without me.
8. As the human, I want to say what to change and have only that part remade, so that a small fix is cheap.
9. As the human, I want a run to stop and show me what failed after two retries, so that it doesn't burn quota in a loop.
10. As the human, I want a run to resume after a usage limit resets, so that finished work isn't redone.
11. As the human, I want a title and description prepared, so that uploading is quick.
12. As the human, I want every music, effect and voice licence logged, so that I can monetise safely.
13. As the human, I want assets kept in a library, so that later Shorts cost less.
14. As a viewer, I want a hook I understand at once, so that I keep watching.
15. As a viewer, I want to see what is being said happen on screen, so that I can follow without effort.
16. As a viewer, I want the Mechanism shown, so that I understand the surprise after one watch.

## Implementation Decisions

### Flow

| Stage | Done by | Then |
|---|---|---|
| Story proposals | Writer | human picks one |
| Script and claim list | Writer | Critic, then **Approval Stop 1** |
| Voiceover and word timings | script | measured checks |
| Shot list | Director | |
| New assets | Builder | Critic judges stills |
| Rough animatic | script | Critic, then **Approval Stop 2** |
| Final render, captions, audio mix | script | measured checks and Critic |
| Final Short, title, description | script and Writer | **Approval Stop 3** |

The art style and characters are approved once, on the look test, before the first Short.

### Who controls the order

A script holds each Short's state and says what the next step is and whether the last one passed. The main Antigravity agent runs that script and hands creative steps to the named subagent. It does not decide the order or override a FAIL.

### Revisions

Each Dialogue Line, narration line and Shot is produced as its own file with a stable id, then joined. A file is remade only when something it depends on changed.

| Change | Remade |
|---|---|
| look of one Shot | that Shot |
| an asset | the asset and the Shots using it |
| one spoken line | its audio, captions and the Shots timed to it |

### Script

- 60-70 s, never over 75 s. About 3.3-3.7 spoken words per second.
- Third person, one Protagonist, plain words, each sentence causing the next, with short Dialogue Lines.
- Shape: hook, doubt, escalation in time steps, consequence, Mechanism, payoff. The payoff is the last line, with no call to action.

### Voice and audio

- Gemini 3.8 Flash TTS (`gemini-3.8-flash-tts`) is the default Voiceover engine, one line per
  request. Kokoro stays as the optional local fallback (`--engine kokoro`).
- `tts_script.json` holds the Gemini voices, styles, inline tags, phonetic spellings and tight
  120-220 ms pauses. Raw Gemini clips are cached in `shorts/<id>/vo_lines/`.
- Every Voiceover master (either engine): high-pass 80 Hz, +3 dB presence at 3 kHz, pink-noise
  room tone 18 dB under the voice (low-pass 8 kHz), two-pass loudnorm to -14 LUFS / -1.5 dBTP /
  LRA 7, 48 kHz.
- Very short lines are synthesised together with neighbouring text and then split, because Kokoro is weak on short input.
- Music and effects under the voice throughout, from libraries that allow commercial use. Effects land on actions.
- Final mix: stereo, 48 kHz, AAC 192 kbps, -14 LUFS.

### Picture

- 1080x1920, 30 fps.
- The 2.5D Look at Reference Video quality. Characters and costumes are our own.
- A new Shot every 1.5-2.5 s, about 30-45 per Short.
- A visible pose or expression change at least every 1.5 s. Near-still frames under 5%.
- Captions: bold white with black outline, 1-3 words, about 70% down the frame, never over eyes or mouth.
- No placeholder text, and no text cut off by the frame.

### Rendering method

Open until the look test. Candidates are code-driven web rendering and Blender (installed). The machine has Intel Arc graphics and 16 GB RAM, so don't rely on local AI image or video generation. Record the choice and the render time in a decision record.

## Testing Decisions

- One test seam: the Studio's commands. Give them a small fixture Short and check the files and verdicts that come out. Don't test internals.
- Revision tests check which files were remade and which were left alone.
- Measured checks (length, pace, loudness, near-still share, shot length) start from `VideoReview/evidence/measure.py`, with targets in `VideoReview/02-reference-bar.md`.
- Test the Critic before trusting it: it must fail the old video on the findings in `VideoReview/01-findings.md` and pass a Reference Video.

## Out of Scope

- Automatic uploading to YouTube or Instagram.
- Account switching or pooling.
- Paid voice, image or video services.
- Languages other than English.

## Further Notes

- The human estimates one video built the old way took 2-3 accounts' weekly limits. The Studio should use less, but this is unmeasured.
- Reference Videos are in `references/`. They are another creator's work: compare against them, never reuse their footage, audio or characters.
