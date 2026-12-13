# Blender with flat drawn cards for the 2.5D Look

The Studio renders with Blender (EEVEE, headless). Sets and props are 3D models; characters, soldiers, trees and distant hills are flat drawings made by script and placed in that 3D space, with limbs as tubes. This gives real camera moves around a drawn-looking character using only free tools. The human approved the third look test on 2026-12-08.

Godot with ready-made free scenery was proposed as the alternative and not tried.

## Render time

On the development machine (Intel Arc, 16 GB RAM), 1080x1920 at 30 fps:

- Attempt 2: 1414 s for 270 frames, 5.2 s per frame. At that pace a 60-75 s Short takes about 2.6-3.3 hours.
- Attempt 3: 12810 s for 270 frames, 47 s per frame. Most frames took 4-6 s; the total includes long stalls whose cause is unknown.
- Redone look test (2026-12-13): 1002.4 s for 270 frames, 3.71 s per frame (`out/look_test/render_report.json`). At that pace a 60-75 s Short takes about 1.9-2.3 hours.

## Consequences

- The approval is of the method. On the redone look test (`out/look_test/critic_verdict.md`), independent Critic review passed **Technical Deliverables**, **Contact & Framing Integrity**, and **Visual Quality vs Reference Video** (fixing Attempt 3's dark valley slab, absent litter bearers, hand/sleeve contact faults, drill close-up clarity, and breakthrough framing), and added `--resume` support and isolated `--stills` previews.
- Remaining items noted by the Critic for future Shorts (`out/look_test/critic_verdict.md`):
  - **Motion & Shot Continuity (`FAIL`):** keep Hero Object progression continuous across direct cuts within the same set (Shot 4 -> Shot 5 cut jumped directly from drilling Column 5 to Column 6).
  - **Polish notes:** crisper cel-painted distant mountains/hill contours, deeper shadowed tunnel inside the courtyard archway, softer gravel road cell variation, and closer 1:1 timestamp pairing for Shot 3 in `still_sheet.jpg`.
