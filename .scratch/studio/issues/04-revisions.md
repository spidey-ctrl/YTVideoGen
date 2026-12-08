# 04: Revisions remake only what changed

**What to build:** the human says what to change in plain words, and only the affected files are remade.

**Blocked by:** 03 One beat from script to finished clip.

**Status:** done

- [x] Changing one Shot remakes only that Shot
- [x] Changing an asset remakes the Shots that use it
- [x] Changing one line remakes its audio, captions and timed Shots
- [x] Before remaking, the Studio lists what it will remake
- [x] The previous version can be recovered

## Comments

2026-12-08: see "Studio commands" in `AGENTS.md`. Limits worth knowing:

- A short line is spoken along with its neighbours. Changing a neighbour does not re-speak it, because its own words did not change.
- `--plan` cannot know the new pace. If an edit puts it outside 3.3-3.7, every line is spoken again.
- `--restore` puts back the video, script and Shot list. Asset code is not put back; the old copies are saved with the version.

