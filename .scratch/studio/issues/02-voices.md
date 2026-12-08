# 02: Choose the voices

**What to build:** the same short script, with narration and two Dialogue Lines, spoken locally by Kokoro in several voices, so the human can pick by ear.

**Blocked by:** None (can start immediately).

**Status:** done

- [x] Narrator samples in am_michael, am_fenrir, am_puck, bm_george and bm_fable
- [x] Samples of distinct male and female character voices
- [x] Pace adjustable to 3.3-3.7 words per second
- [x] Word timings produced alongside the audio
- [x] The human picks the Narrator and a set of character voices
- [x] Licence logged

## Comments

2026-12-08: samples made with `.venv/Scripts/python -m studio.voices`; listen at `out/voices/index.html`. All 13 are inside 3.3-3.7 words per second (`out/voices/report.json`). Licences are in `docs/licences.md`. Waiting for the human to pick the Narrator and the character voices.

Code review finding left open: `studio.voices` writes nothing until every voice is read, so an interrupted run (about 7 minutes) starts again. Ticket 03 covers resuming.

2026-12-08: the human picked **am_puck** as the Narrator (speed 1.102 at 3.5 words per second in the sample). Character voices not yet picked.

2026-12-08: the human approved the character voices: male **am_onyx** and **am_eric**, female **af_heart** and **af_bella**.
