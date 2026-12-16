# 01: Look test, 8-10 seconds

**What to build:** a recreation of the opening of the cart Reference Video (the man drilling holes) in the 2.5D Look, with a side-by-side comparison the human can judge. Test only; never published.

**Blocked by:** None (can start immediately).

**Status:** done

- [x] 8-10 s at 1080x1920, 30 fps, with the character, the Hero Object, one textured set and at least 4 Shots
- [x] Side-by-side video and still sheet against the Reference Video
- [x] The character performs the action and changes expression
- [x] Render time recorded
- [x] The human approves it. Three attempts at most; after that stop and propose a different rendering method
- [x] Decision record written for the chosen method

## Comments

2026-12-08: the human approved attempt 3. The Critic had failed it; the faults are listed in `docs/adr/0002-blender-for-the-2-5d-look.md`.

2026-12-13: redone look test rendered at 1080x1920 (`1002.4 s`, `3.71 s/frame`, `out/look_test/render_report.json`); fresh Critic review in `out/look_test/critic_verdict.md` passed deliverables, contacts/framing, and 2.5D visual quality with one cross-cut hole-index jump (Shot 4 -> Shot 5). Waiting for human approval of the updated side-by-side comparison.

2026-12-13: the human approved the redone 1080x1920 look test. Ticket marked done.

Code review findings left open, so that the committed code still renders the approved video:

- The drill bit keeps sinking during the brow wipe (Shot 4) and after the breakthrough (Shot 5).
- In Shot 1 the hole depth jumps in one frame after the drill moves to the next spot.
- The side-by-side plays Reference Video 0-9 s, so later Shots don't line up there. The still sheet pairs them correctly.
- Shot 2 lasts 1.1 s; the spec asks for a new Shot every 1.5-2.5 s.
- An interrupted render starts again from frame 1.
- `--stills` with `--out out/look_test` deletes the full render's frames.
- One test reads `shots.json` directly instead of going through a command.
- The expression list and the character's position are each written in two places.

