# 03: One beat from script to finished clip

**What to build:** a few lines of script go in, and a captioned, voiced clip comes out, with the state script saying what happens next.

**Blocked by:** 01 Look test, 02 Choose the voices.

**Status:** done

- [x] Narration and one Dialogue Line, in the chosen voices
- [x] Mouth moves only during the Dialogue Line
- [x] Captions match the spoken words and timing
- [x] Each line and Shot is its own file with a stable id
- [x] Running again with no changes remakes nothing
- [x] An interrupted run resumes

## Comments

2026-12-08: `.venv/Scripts/python -m studio.short shorts/one_beat` makes `out/one_beat/one_beat.mp4`; `--status` says what is next.

The Critic FAILED the first render of this beat (`out/one_beat/critic_verdict.md`). None of the ticket's boxes depends on it, and no pass mark has changed. Left for later tickets:

- Loudness is -21.8 LUFS, target -14 (ticket 07, with music and effects).
- The Dialogue Line Shot lasts 1.0 s; the spec asks for 1.5-2.5 s.
- The picture does not show the enemy or the onlookers that are spoken about.
- The drill close-up is hard to read, and the arms loop and tangle (also listed in ADR 0002).

Rendering faults seen on this machine, for ticket 05 to check:

- One frame came out with the sunlight missing (`out/one_beat/critic/s04_frame_0048_dark.png`). A second full render had none.
- Blender 5.3 crashed four times (four of the five tries that day on the last Shot). The command resumes from the saved frames and retries twice.

