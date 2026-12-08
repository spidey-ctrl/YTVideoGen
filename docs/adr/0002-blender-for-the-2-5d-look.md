# Blender with flat drawn cards for the 2.5D Look

The Studio renders with Blender (EEVEE, headless). Sets and props are 3D models; characters, soldiers, trees and distant hills are flat drawings made by script and placed in that 3D space, with limbs as tubes. This gives real camera moves around a drawn-looking character using only free tools. The human approved the third look test on 2026-12-08.

Godot with ready-made free scenery was proposed as the alternative and not tried.

## Render time

On the development machine (Intel Arc, 16 GB RAM), 1080x1920 at 30 fps:

- Attempt 2: 1414 s for 270 frames, 5.2 s per frame. At that pace a 60-75 s Short takes about 2.6-3.3 hours.
- Attempt 3: 12810 s for 270 frames, 47 s per frame. Most frames took 4-6 s; the total includes long stalls whose cause is unknown.

## Consequences

- The approval is of the method. The Critic failed all three attempts, and no pass mark has changed, so these faults in attempt 3 still have to be fixed before a Short can pass:
  - the flyover has a flat dark slab, a stretch of empty field and an army cut off at the edge
  - the distant landscape and the lighting are clearly below the Reference Video
  - the commander's litter has no bearers
  - hands do not stay on the crank, and sleeves look detached from arms
  - the drill close-up is hard to read, and the breakthrough happens at the edge of the frame
- A render cannot resume: an interrupted one starts again from frame 1. At Short length that has to be fixed.
