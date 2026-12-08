# One reusable Studio instead of a new project per Short

Until now each video was generated as its own code project from one long prompt, which spent most of the model quota rebuilding the same renderer, rig and sets, and let quality drift between videos. We will build one Studio with a growing Asset Library, so a new Short needs only a script, a shot list and the few assets that don't exist yet.

## Consequences

- The Studio costs much more up front than a single video, and the first Shorts will need many new assets.
- A change to the shared renderer or rig can alter how earlier Shorts render.
