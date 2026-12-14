# Art is approved before it is planned with

Status: needs-triage
Blocked by: 03, 04

## What to do
Keep a catalogue of compositions that have passed. The Director plans from it. Anything new is built and judged as an asset, with two retries, before a Shot plan may use it.

## Done when
studio.short refuses a Shot plan that uses an unapproved composition.

## Asset lines
No Short has checks of its own. A rule about an object or set belongs to its asset.

- Each asset in `assets/index.json` carries a few "must look like" lines, written when the asset is made.
- The human approves the art and its lines together.
- `studio.judge` gives the Critic, for each Shot, the lines of the assets it shows, along with `studio/shot_checks.md`. They only add checks, and changing one judges those Shots again.
- Start with these, taken out of the shared checklist: a cane is never much fatter than the hand or body suggests, and is never indoors or unheld; oil is a thin film, never a solid slab, blob, outlined ring, teardrop sticker or orange triangle; water and shorelines have no wedge that looks cut out; no black wave or crack strokes on cobblestones.
