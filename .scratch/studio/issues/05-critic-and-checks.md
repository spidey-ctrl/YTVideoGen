# 05: Critic and measured checks that can fail

**What to build:** a render is measured by script and judged by the Critic, and a bad one is stopped.

**Blocked by:** 03 One beat from script to finished clip.

**Status:** done

- [x] First prove the Critic can see images: it must correctly describe test frames it has never been told about. If it can't, stop and tell the human
- [x] The old video (`../jellyfish-stickman/out/final.mp4`) fails on findings A1, A2, V1 and P1 from `VideoReview/01-findings.md`
- [x] A Reference Video passes
- [x] Two retries, then the run stops and shows the failure
- [x] No check passes merely because a file exists or code contains a word

## Comments

2026-12-08: asked "do you approve ±1 LUFS, 60-75 s and the current Critic wording as ticket 05's pass marks?", the human answered "B and approve". The spec itself does not yet state the tolerance or the 60-75 s range.

Results (25 tests pass):

- Sight test: 3 of 3 correct. This is proven for a Claude Critic only; run `studio.sight` again for any other model.
- The old video fails every check. Measured: 147.5 s, 2.39 words per second, -16.5 LUFS, mono, 16.6% near-still.
- The Reference Video "Why Astronauts Can't Flush in Space 1080P" passes all measured and Critic checks. The other three References are 720p, so only the format check fails them.

Still open, not covered by this ticket's boxes:

- The Shot count of 30-45 is not checked.
- Caption style is not judged.
- A failed `studio.short` stage is not counted in the two-retry limit.
