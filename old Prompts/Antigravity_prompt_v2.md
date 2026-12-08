Build a complete, production-ready Three.js (`+ WebGL EffectComposer / postprocessing`) 9:16 vertical short generator (`1080x1920`, `30 fps`, target `50-62 s`, **HARD MAXIMUM `65.0 s`**) in an exact 1:1 **"Full 3D Rigged Characters with Stepped UV Face Texture inside Connected Stylized 3D Worlds"** pipeline. The agent never generates or modifies audio (the user supplies `public/audio/voiceover.*` after Phase 0 approval); every shot is planned via framing intent and solved against live 3D bounds; hero environments, props, and rigged `SkinnedMesh` characters are built in Blender via the Blender MCP server (`GLB + Draco`); facial expressions and dialogue lip-sync animate via discrete 2D `CanvasTexture` swaps mapped cleanly onto the front UV patch of each 3D head sphere.

INPUT TOPIC / IDEA: [YOUR IDEA / TOPIC]

Follow every numeric threshold, shader contract, and failure gate below strictly. Any silent fallback to untextured primitive props, 2D character billboard planes, purple face shadows, isolated 3-wall studio closets, narrator-driven lip-sync, disabled HDR bloom, or static parked cameras FAILS acceptance.

================================================================
0. NON-NEGOTIABLE PRODUCTION STANDARDS (HIGHEST PRIORITY)
================================================================
Every production must pass all twelve foundational mandates without exception:
  R1. HARD LENGTH & WORD CAPS: Total runtime MUST NOT exceed **65.0 seconds** (`ceil(audio_sec * 30)` frames) and `script.txt` MUST NOT exceed **180 spoken words** (recommended safe target: **140-165 words** / `50-62 s` at `~2.7-3.0 wps`). If `voiceover.* > 65.0 s`, ABORT immediately before assets or renders; never speed up narration or stretch holds.
  R2. SINGLE PROTAGONIST & CHARACTER PRESENCE: Anchor at least **80% of narrative scenes on ONE active human protagonist** driving the plot from setup to payoff (never fragment into disconnected mini-stories with unrelated actors). Visible white (`#fef9f6`) faces must appear in **>= 75% of shots**, with **`CLOSE-UP` (`head >= 20%`) on >= 25% of total runtime** and `WIDE` establishing shots capped at **`<= 15%`**.
  R3. DIALOGUE-ONLY LIP SYNC (NO NARRATOR MOUTH-FLAPPING): Third-person narrator audio (`MOUTH_ENV`) MUST NEVER drive character mouths. Lip-sync animates **strictly inside tagged quoted `dialogueCues`** `[startFrame..endFrame]` for the speaking role; everywhere else, characters perform silently through brows, half-lids, smirks, gasps, blinks, eye-lines, and 3D posture.
  R4. FULL 3D RIGGED CHARACTERS + STEPPED UV FACE TEXTURE: Build characters in Blender as articulated `SkinnedMesh` 3D bodies (`2.78-3.05 HH` proportions, thick `~0.088 HW` 3D limb tubes, 3D hair caps, protruding 3D eyewear casting soft shadows, tailored 3D clothes, rounded 3D shoes flush at `y = 0`) with stepped `2D` expression/viseme `CanvasTexture` mapped onto the front UV of the oblate 3D head sphere (`H/W = 0.85-0.91`)—zero 2D character billboard planes (`cast.ts` planes) and zero `InkPass` lines inside facial strokes (Section 2).
  R5. CONNECTED MULTI-ZONE WORLDS & REAL BACKDROP DEDUP: Build **2-4 interconnected architectural worlds** per short (`>= 8-14 m` room depth, decorated perimeters, open doorways/windows looking out onto real terrain/skyline, never bare 3-wall `1.7 m` closets or floating island planes). Physical set architecture repeats no more than **8.0 s** continuously (cloning identical rooms under renamed `location` IDs is forbidden).
  R6. KINETIC ENTHUSIASTIC CAMERA (`camera_moves` PROFILE): Every camera move serves story energy (`outCubic` `1.25-1.90x` push-ins, `1.25-1.80x` pull-outs, `30-95 deg` sweeping arcs, `10-45 deg` crane tilts, `3-6` whip transitions, subtle continuous breathing drift, `>= 30%` foreground-occluded/POV framing). Still frames stay **`<= 15%`** (target `<= 5-10%`), zooms cover `>= 30%`, and `camera.pos.y >= groundY + 0.25 m` above ground (Section 5).
  R7. CALIBRATED COLOUR, SKY & NEUTRAL WHITE FACES: Maintain natural stylized colour (`mean_sat = 0.38-0.50`, **HARD CEILING `<= 0.52` day / `<= 0.58` night**), clean bright highlights (`>= 8%`, target `10-20%` pixels `> 0.80` luma), upper-hemisphere sky gradient (`v = 0.50..1.00`), coherent motivated lighting per room, and pure neutral `#fef9f6` faces (`luma >= 0.88`, `max-min RGB spread <= 12`—zero purple/lilac face tint).
  R8. ACTIVE HDR GLOW, HAZE, DOF & MOTION BLUR (10-EFFECT PIPELINE): `UnrealBloomPass` threshold MUST sit inside **`0.98-1.08`** (`1.02` default, `strength 0.36-0.52`; values `> 1.15` hard FAIL `G9`), paired with true HDR emissives (`2.0-4.0`), `Haze` light cones/shafts, `ScreenEffectPass` radial glow haloes, shallow `LensBlurPass` bokeh (`8-18 px` blur across foreground `< focus` and deep `8-25 m` background layers), and velocity `MotionBlurPass` (Section 4.D).
  R9. SMOOTH-SHADED BLENDER HERO ASSETS: All curved/organic assets use **Smooth Shading (`use_smooth = True`)** with bevels/weighted normals/auto-smooth > `35 deg` (zero raw flat-faceted UV spheres), `>= 1024-2048 px` hand-painted/procedural textured atlases (`lapVar >= 650` @ 1080p equiv.), articulated `PART_*` joints, and `ANCHOR_*` empties (`Section 6`).
  R10. 3D CROWDS OR NO FILLER CROWDS: Default to **0 background crowds** unless dramatically required. When required, use muted palette-graded **3D character meshes** facing the focal event (`>= 6-15 m` deep in DOF blur, `castShadow = false` beyond foreground)—**2D oval sticker crowds (`crowd.ts` billboards) are strictly forbidden.**
  R11. MESH-ACCURATE CONTACT & ZERO PHASING: Enforce exact 3D colliders (`colliders.json`) and triangle-level `three-mesh-bvh` audits (`Section 7.F`, Gate `G11`): `<= 2 cm` non-declared overlap (`0` violations), grounded shoes (`+/- 0.5 cm`), `ANCHOR_grip_*` hand contact (`+/- 1 cm`).
  R12. USER-SUPPLIED VOICEOVER WORKFLOW: Never generate, synthesize, or alter audio (`no TTS APIs, SFX, music, or gain edits`). Complete Phase 0, obtain user approval, then halt until `public/audio/voiceover.*` arrives (Section 1).

================================================================
PHASE 0. PRE-PRODUCTION & DIRECTOR PLANNING (RUN BEFORE ASSETS/CODE)
================================================================
Strict execution order:
`0.A` Reference Inspection -> `0.B-0.D` Script Generation & Linting -> `0.E` Director Stage Plans & Shot Cards -> `0.F` STOP for User Approval -> Wait for User Voiceover -> Retime from Real Audio (`scripts/audio_to_words.py`) -> Blender MCP Assets (`Section 6`) -> Collision/Camera Baking & Animatic (`Section 5 / 7.F`) -> Final Render & Mux (`out/final.mp4`) -> Gates `G1-G11`.

0.A Inspect References (Mandatory Before Drafting)
  - Inspect all clips and stills across `vid ref`, `sheets/`, `frames/`, and any user-provided character reference directory (`new character references`).
  - Run `python scripts/transcribe_refs.py "vid ref" --out refs_transcripts` (using `faster-whisper`; if unavailable, crop `65-76%` caption bands at 6 fps and OCR/read directly) to produce `<name>.txt`, `<name>.json`, and `refs_stats.json`.
  - Write `SCRIPT_ANALYSIS.md`: document hook, single protagonist goal, obsession/escalation, skeptic mockery, danger/mystery beat, pivot phrase, mechanism analogy, payoff callback, visual palette, camera kinetics, and factual verification baseline. Copy structural patterns only—never copy lines verbatim.

0.B Narrative Structure & Pacing DNA
  1. Subject & Protagonist: ONE counter-intuitive true story, curiosity, or science discovery driven by **ONE human protagonist** (`>= 80%` of shots anchored to their journey/experiments/stakes) and one explainable physical/causal principle.
  2. Length & Rhythm: Recommended **`140-165` words** (`50-62 s` at `~2.7-3.0` wps; **HARD MAX `180` words / `65.0 s`**). Keep average sentence length `5-13` words (`<= 22` max) and puncture long sentences with `2-4` word fragments (`>= 3` per short).
  3. Opening (Frame 0): Open Frame 0 mid-paradox/action in `10-16` words on a crisp hero composition (`never an empty floor/water wide`; no greetings, no `"did you know"`, no title cards).
  4. Voice, Tense & Dialogue Separation: Third-person deadpan narrator (zero `I/my/me`; `"You see,"` allowed at pivot; uniform tense). Tag **`1-3` short quoted spoken lines (`< 10` words each)** explicitly in `script_beats.json` (`dialogueCues`)—these are the **only** words where character mouths talk.
  5. Concrete Specifics & Drawability: Include `>= 3` exact numbers/measurements/props; every clause must describe a visible action, contact, prop, and location—zero abstract filler or stat dumps without physical objects on screen.
  6. Temporal Connectors & Escalation: Advance through `3-6` escalating beats (`"Then,"`, `"The next morning,"`, `"Later,"`, `"But"`, `"So"`, `"Now"`) with rule-of-three build-ups (`<= 6` distinct scenes / connected world areas).
  7. Mechanism Pivot (`65-88%` runtime): Triggered by `"You see,"` / `"Well,"` / `"Turns out"`, explaining the hidden physical chain via ONE everyday visual analogy structured for an `L -> R` cutaway/X-ray.
  8. Danger / Mystery Beat (`52-65%` runtime) & Ironic Payoff (`88-100%` runtime): Sudden reversal/catch near midpoint, closing with `1-2` punchy lines (`final sentence <= 14 words`) calling back to the hook and ending on the strongest noun or verb (`no morals, CTAs, emojis, or "follow for more"`).
  9. Pauses: Budget `0.3-0.6 s` pauses via `<break time="0.4s" />` (recognized directly by `script_lint.py` and stripped cleanly by `audio_to_words.py`) before the pivot and punchline, plus at most one `0.8-1.2 s` dead beat before the biggest reveal.

0.B2 Word-Budget Formula (Target `140-165` words @ `~2.85` wps, max `180`)
  | Beat | Position | Words (`~55-62 s`) | Words (`~35 s`) | Narrative Job |
  | 1 HOOK | `0-6%` | `11-15` | `10-13` | Paradox/stakes on Frame 0 showing protagonist + hero object |
  | 2 SETTING | `6-14%` | `16-22` | `11-14` | Protagonist, concrete numbers, immediate physical prop |
  | 3 ESCALATION | `14-52%` | `46-58` | `24-30` | `3-6` obsessive actions + quoted skeptic mockery + irony |
  | 4 DANGER / MYSTERY | `52-65%` | `14-18` | `9-12` | Sudden failure, catch, or impossible contradiction |
  | 5 MECHANISM PIVOT | `65-88%` | `30-38` | `18-22` | `"You see,"` + ONE physical analogy & `L->R` chain |
  | 6 IRONIC PAYOFF | `88-100%` | `12-16` | `8-11` | Hook callback ending cleanly on final word |

0.C Script Authoring, Source Truth & Fact Discipline
  - User-Supplied Script: Treat verbatim text as ground truth; run `script_lint.py`, list diagnostics, and trim via the priority ladder only with explicit approval if `> 180` words or `> 65.0 s`.
  - Topic-Generated Script: Draft `3` candidate hooks, select the strongest, verify every claim/year/comparison in a **Fact-Check Note** (preserve scientific comparisons verbatim, e.g., `"2x DNA repair genes vs. related jellyfish T. rubra"`; never inflate `"clues for cellular aging"` into `"cures human aging"`, never invent unverified historical quotes unless explicitly flagged as dramatized dialogue for user approval).
  - Bottom-Up Trim Priority Ladder: (1) Protected: Hook paradox, protagonist obsession, danger catch, mechanism + analogy, callback payoff. (2) Shorten: Mockery line, top `3` strongest numbers. (3) Cut first: Backstory, secondary dates/names, redundant jokes, extra subplots/roles. (4) Tighten clauses to stay `<= 165` words comfortably under `65.0 s`.
  - Required Outputs: `script.txt` (pure speakable narration + `<break time="0.4s" />` tags only) and `script_beats.json` (sentence list with beat name, word indices, timestamps, `setArchId`, location zone, cast on screen, props, silent expression arc, and explicit `dialogueCues: [{ speaker, quoteText, startWord, endWord }]`).

0.D Automated Script Linting
  - Execute `python scripts/script_lint.py script.txt --target-sec <N>`. Resolve every `FAIL` (and clear sensible `WARN`s) until exit code `0`.

0.E Director's Stage Plans & Framing-Intent Cards (Before Assets or Code)
  Produce `stage_plans.json`, `scene_breakdown.md`, `shot_plan.md`, and `shot_cards.json` using initial `2.85 wps` timing until voiceover arrival:
  A. `stage_plans.json` (Connected World Layouts in Metres, `+Y` up, `+X` right, `+Z` toward camera):
     - Declare `setArchId` per physical architectural world (`2-4` connected worlds max, `>= 8-14 m` deep interiors with adjacent rooms/windows). **Never duplicate an identical room mesh under separate location IDs.**
     - List `setPieces` (`id, x, y, z, radius, height, facingDeg, hasSmoothShading`), `characters` (`id, x, z, facingDeg, poseState, eyeTarget`), `practicalLights` (lamps, windows, monitors, lanterns), `actionAxis` (`180-deg` rule), `foregroundDepthAnchors` (`0.8-2.2 m` camera proximity items for shallow DOF bokeh), `horizonLayers` (`skyDome`, clouds, distant terrain `15-150 m`), and named `cameraMarks` (`MASTER`, `LOW_HERO`, `CLOSE_FACE`, `POV_OCCLUDED`, `HIGH_OVERHEAD`, `TOP_DOWN`, `OTS_L/R`, `INSERT`).
  B. Per-Shot Fields in `shot_plan.md` & `shot_cards.json`:
     - Header (`SHOT nn | t0-t1 & frames | wordRange & exact text`), `Purpose`, `Location` (`LOC_ZONE` + `setArchId` + lighting mood + palette), `Characters` (3D pose, facing, silent expression arc or active `dialogueCue` speaker, eye-line), `Props` (`PART_*`/`ANCHOR_*` states + specular/emissive HDR glow roles), `Camera Intent` (size, `az/el` start->end, `fov` start->end, `headPct/propPct` start->end, `ease` [`outCubic`, `inOutCubic`, `inOutSine`, `linear`], `settleSec` [`0.10-0.20 s` active / `0.45-0.70 s` punchline], `move`, `subjects`, `must_show`, `key_frame`, `faceNdc`, `leadRoom`, `cInf` DOF aperture, `motionBlurShutter`, `motivation`), `Contacts & Clearances`, `Transition` (`CUT` or `WHIP` direction), `Assets`.
  C. Coverage, Variety & Pacing Rules:
     1. Each scene opens cleanly on protagonist/stakes (`ESTABLISH` at `<= 3.0 s` or punchy foreground-anchored `FULL/MEDIUM` showing surrounding connected space, never barren static void). `INSERT` macros (`<= 2.5 s`, `<= 2` in a row) always pair immediately with a protagonist reaction shot.
     2. Shot lengths: typical `1.4-3.2 s`, reactions `0.7-1.4 s`, **HARD MAX `4.2 s`**. Same `setArchId` architectural room never exceeds **`8.0 s` continuous runtime** (even across camera cuts or time-of-day changes).
     3. Consecutive shots in the same world change shot size by `>= 1` step OR azimuth by `>= 35 deg` OR shift elevation band (`LOW`, `EYE`, `HIGH`, `TOP-DOWN`). Include at least `>= 3` distinct elevation bands per short and `>= 30%` foreground-depth/POV framing.
     4. Mechanism beat (`EXPLAIN`) runs `>= 4` shots across `>= 3` sizes and `>= 2` visual bays/displays (`Origin L -> Destination R`), rendered inside a physical world bay (e.g., lab tank, backlit dial/monitor hall, workbench cutaway—NEVER a barren monochrome grid void) and framed as `Setup -> Contact/Mechanism -> Consequence + Protagonist Reaction`.

0.F Mandatory Approval Gate (STOP)
  - Present `script.txt`, `script_lint.py` table (`0 FAIL`), Fact-Check Note, Cast & 3D Design summary, Connected World `stage_plans.json` map, complete `shot_plan.md`, and `5.0 / 7.A` budget tally.
  - Ask for approval and **STOP cleanly**. Never invoke Blender, generate Three.js code, or render until user approval AND `public/audio/voiceover.*` arrival.

================================================================
1. AUDIO DIRECTION, VOICE-FIRST RETIMING & CAPTION RULES
================================================================
- Strict Audio-Generation Ban: Zero agent-created TTS, music, SFX, or edits (`no gain/EQ/trim/re-encode` on user audio).
- Wait State Handshake: After Phase 0 approval, reply strictly:
  `Waiting for your voiceover: save it as public/audio/voiceover.mp3 (or .wav) and tell me when it is there.`
- Voice-First Retiming Upon Arrival:
  1. Probe `public/audio/voiceover.*` via `ffprobe`; save `audio_report.json` (`duration_sec, integrated_lufs, true_peak_dbfs, channels`). Warn user if mono or `<-17 LUFS` (`recommend -14 to -16 LUFS stereo externally`), never edit audio yourself. **HARD ABORT if `duration_sec > 65.0 s`.**
  2. Run `python scripts/audio_to_words.py --audio public/audio/voiceover.mp3 --script script.txt --max-sec 65 --fps 30` (exits `1` if `> 65.0 s`; strips `<break>` tags cleanly and writes `src/words.json`). Offline fallback: `ffmpeg silencedetect` (`>= 0.20 s` pauses) aligning syllable-weighted words strictly onto real speech segments. Verify first word lands inside **frames `1-4`** and set `TOTAL_FRAMES = ceil(audio_sec * 30)`.
  3. Retime `shot_cards.json` and `dialogueCues` directly to `words.json` frames, verify `<= 4.2 s` shot max and `<= 8.0 s` `setArchId` continuous limit, logging adjustments in `retime_log.md`.
  4. Generate read-only `src/mouth_env.json` (`30 fps` normalized vocal amplitude) and `audio_cues.json` (contact/whip/impact/climax cue timestamps for external mixing).
- Final Deliverables: `out/video.mp4` (silent) AND `out/final.mp4` (`ffmpeg -y -i out/video.mp4 -i public/audio/voiceover.mp3 -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart out/final.mp4`).
- Non-Repeating Disjoint Captions Spec:
  - `1-3` crisp words per chunk in lower safe band (`72-82%` frame height), bold white sans-serif with thick `#0a0a0c` stroke, clean hard-swaps.
  - Pre-partition `WORDS` ONCE sequentially (`i += take`, clamp `chunk.endFrame < nextWord.startFrame`), grouping only adjacent words with `<= 4` frame gap fitting `86%` viewport width. Zero overlapping/repeating sliding words; `emitted_words === WORDS.length`.
  - Keep faces inside `12-58%` height and active hands/props inside `35-68%`; floating intro/title lower-thirds enter/exit cleanly with motion blur outside the `72-82%` caption band.

================================================================
2. FULL 3D RIGGED CHARACTER + STEPPED UV FACE TEXTURE SYSTEM
================================================================
Retire all 2D character billboard planes (`cardshade.ts`) and 2D stickman cards (`toon.ts` full-body billboards). Build every foreground cast member in Blender as a **true 3D articulated `SkinnedMesh` character** paired with a **high-res stepped `2D CanvasTexture` mapped onto the front spherical UV patch of the 3D head**.

A. Exact Canonical Character Proportions (`1.00 HH = Head Sphere Height`)
  Author every adult human rig to these exact proportional ratios (`total standing height = 2.78-3.05 HH`, target `~2.95 HH`, scaled `~1.55-1.68 m` world height; shorter youth/sidekicks keep same proportions scaled down slightly):
  - **Head (`1.00 HH`):** Oblate 3D sphere (`H/W = 0.85-0.91`, e.g., `scale = (1.00, 0.88, 0.95)`, Smooth Shaded), clean neutral off-white albedo (`#fef9f6` / `med RGB ~ [240, 240, 238]`, `luma >= 0.88`). Zero neck gap (`0.00 HH`)—chin tucks smoothly into a sculpted 3D collar bezel on top of the torso.
  - **Torso (`0.95-1.05 HH` tall, `0.82-0.88 HW` max width):** Sculpted 3D pear/egg capsule widest ~`60-65%` down from shoulder collar (`collar radius ~0.75 * maxTorsoW`), smooth rounded lower hip bowl. Dress directly with **real 3D sculpted clothes geometry**: folded white shirt collars, V-neck suit vests, blazer lapels, cylindrical buttons, chest pockets/badges/logo pins, hoodie kangaroo pockets, jacket zippers.
  - **Legs + 3D Shoes (`0.79-0.95 HH` combined):**
    - Legs: Real **3D smooth cylindrical tubes** (`diameter = 0.085-0.095 HW`, **never `< 0.075 HW` thin sticks**), spaced **`0.32-0.38 HW`** center-to-center, shaded with subtle specular highlight strip along the lit side.
    - Shoes: Real **3D half-ellipsoid dome loafers/clogs** (`height ~ 0.19 HW`, `length ~ 0.35 HW`, `width ~ 0.27 HW`), flat bottoms seated flush at local `y = 0.00` with crisp dark ankle/sole crease.
  - **Arms & Ball Hands:** Smooth 3D rigged capsule tubes (`diameter = 0.080-0.092 HW`) flexing naturally at elbows and shoulders into matte **3D spherical ball hands** (`diameter = 0.17-0.20 HW`, roughly `2x` arm tube width) gripping `ANCHOR_grip_*` prop sockets directly in 3D space.

B. 3D Hair, Hats & Protruding 3D Eyewear
  - **Hair & Headgear (Real 3D Meshes):** Sculpt distinct silhouettes sitting cleanly on the cranium: clustered matte Afro puff spheres (`25-50` merged/grouped puffs for `InkPass` bumpy edge), smooth parted domes with subtle brow seam, knit striped beanies with top pom, baseball caps, headsets with boom mics, crowns, robot ears/antennae (`use_smooth = True`, `castShadow = true`).
  - **Eyewear (`0.5-1.5 cm` proud of face sphere):** Build rectangular/round frames, nose bridges, brow bars, and side temples extending toward hair as **actual 3D geometry in front of the head UV** so glasses catch 3D rim highlights and cast soft natural micro-shadows across the white cheek.

C. Blender Skeletal Rig (`Armature` -> Three.js `SkinnedMesh` + IK)
  - Hierarchical bones: `hips -> spine -> chest -> head` (`neck zero-gap pivot`), `clavicle/shoulder_L/R -> upperArm_L/R -> forearm_L/R -> hand_L/R`, `thigh_L/R -> shin_L/R -> foot_L/R`.
  - Smooth weights (or rigid-segment + smooth elbow/knee blends) exported to Draco `.glb` with embedded socket empties (`ANCHOR_grip_L`, `ANCHOR_grip_R`, `ANCHOR_eyeFocus`, `ANCHOR_headTop`).
  - Animate 3D bones cleanly **on `1s` (`30 fps`)**: real walking stride cycles (`8-11f/step`, planted feet with zero skating, `3-6%` vertical hip drop, natural arm swing), sitting in 3D chairs, reclining in beds, leaning forward over counters, crouching, waving, pointing (`two-bone IK` locking gripped props cleanly inside `+/- 1 cm` of `ANCHOR_grip_*`).

D. Stepped 2D UV Face Texture (`src/faceTex.ts`) & Silent Acting vs. Dialogue Lip-Sync
  - Split character head/body into **two strict Blender material slots**: **`MAT_FaceUV`** (front spherical UV zone spanning `|azimuth| <= 58 deg`, `|elevation| <= 52 deg` so expressions never wrap onto ears/back cranium, bound exclusively to `faceTex` albedo) and **`MAT_BodyAtlas`** (torso, limbs, hair, glasses, shoes).
  - Paint a clean `1024x1024` dynamic `CanvasTexture` onto `MAT_FaceUV` with normalized feature layout centered at `x = 0.50` (brows `y ~ 0.33`, half-lidded eyes `y ~ 0.47` with `~0.28` spacing, mouth `y ~ 0.68`, flat diffuse albedo strokes excluded from internal `InkPass` edges so no messy double black ink borders form inside eyes or mouths).
  - **Crisp Stepped Animation Timing:** Switch facial texture states in discrete frames (**snapped `1-3f` blinks**, **`2s`/`3s` viseme swaps during speech**, instant comedic beat cuts like `^ ^` smiles, `star` eyes, wavy worry lines, tight teeth grids, half-lid deadpan stares, sweat drops) while 3D body limbs, 3D head orientation, and 3D glasses move smoothly every single frame (`30 fps`).
  - **Strict Dialogue-Only Mouth Rule:** `faceState.viseme` runs **ONLY during `dialogueCues` `[startFrame..endFrame]` for the tagged speaker**! When the narrator is talking over characters, set `viseme = "silent"` and animate **expressive silent acting** (`eyeLookX/Y` tracking props/speakers, brow furrow/raise transitions, deadpan half-lid squints, tight smirks, shocked `O` holds, wavy worry mouths, `1-3f` blinks every `0.8-2.4 s`).

E. 3D Character Lighting & Neutral White Face Preservation
  - Characters use the exact unified world **`twoTone` shader** (`castShadow = true`, `receiveShadow = true`) so 3D faces, clothes, limbs, and hair integrate naturally into room light pools, shadows, and rim highlights—zero `cardShade` disparity.
  - Keep `#fef9f6` face shadow gradients clean neutral/warm (`no purple/indigo tint on faces`; keep `sideK >= 0.80` on faces and `max-min RGB spread <= 12` on `#fef9f6` cheek samples), paired with crisp contact AO at collars/cuffs/shoes and subtle soft floor blob shadow under shoes.

================================================================
3. CONNECTED 3D WORLDS, BLENDER ASSETS, 3D CROWDS & SCREEN-SPACE INK
================================================================
- Connected Multi-Zone World Architecture (Ban 3-Wall Mini Closets):
  - Build **2-4 rich, connected 3D worlds** per short (`>= 8-14 m` deep interiors with 4 bounded corners, decorated perimeter bookshelves/cabinets/charts/plants/lighting fixtures, ceiling beams/coffers, patterned rugs/tile floors, recessed doors & multi-pane windows overlooking continuous external streets/plazas/skyline).
  - Never build isolated `1.7 m` 3-wall flats floating in empty green planes or open voids behind open doors/windows. Never shoot one `setArchId` interior for `> 8.0 s` without transitioning across locations or moving through physical architectural space (`office desk -> glass partition -> corridor -> courtyard/lab`).
- Blender Asset Craft & Smooth Shading Mandate:
  - Build all heroes, set furniture, vehicles, signage, creatures, and props in Blender (`GLB + Draco`, `<= 40k` tris hero, `2048 px` atlases).
  - **Smooth Shading Rule:** Set **`use_smooth = True`** on all rounded, spherical, organic, cylindrical, curved, and character meshes (paired with Bevel modifiers `0.5-1.5 cm` + Auto-Smooth / Edge Split `> 35 deg` on sharp architectural edges). Global `use_smooth = False` creating faceted quad blocks is strictly forbidden.
  - **Surface Micro-Detail:** Paint genuine surface texture (`wood plank grain, carpet weaves, plaster stipple, brushed metal, edge wear, subtle crevice AO <= 25%`) into `2048 px` diffuse atlases (matte `MeshLambertMaterial` on documents/ledgers/posters `>= 1024 px` so overhead lights never blow out legible text), keeping render `lapVar >= 350` (`650+` target).
- 3D Crowd Policy (`src/crowd.ts` Rewrite — Ban 2D Bean Stickers):
  - **Default:** `0` background crowd extras unless script action specifically calls for a crowd/audience/commuters/meeting.
  - **When required:** Instance/clone **`4-6` low-poly 3D character meshes** (`~600-1,200` tris matching hero `~2.8-3.05 HH` silhouette, harmonized desaturated palette, varied hair/glasses/jackets, seated in chairs or staggered non-overlapping depth lanes), rotated toward the focal action (`never blankly staring at camera`), placed **`>= 6-15 m` deep** inside DOF background blur, with `castShadow = false` on far instanced extras so zero stray shadow smudges bleed onto walls or vehicles.
- Skinning-Aware World `InkPass` (`src/ink.ts` Upgrade):
  - Add Three.js `#include <skinning_pars_vertex>`, `#include <skinbase_vertex>`, `#include <skinnormal_vertex>`, `#include <skinning_vertex>` (and morph chunks if used) to `NORMAL_VERT` & `DEPTH_VERT` so animated `SkinnedMesh` limbs, coats, hair, and props outline accurately every frame.
  - Layer `0` (inked): 3D environment, furniture, props, and 3D rigged characters/hair/glasses. Layer `NOINK`: sky dome, volumetric haze planes, wispy sub-`1.5 cm` hair strands/tentacles (`never let 5px ink crush white filaments black!`), glowing particles, 2D callout icons (`Zzz`, hearts, sparks), and HUD graphics.
  - Scale silhouette/crease ink width cleanly (`~4.5-6.5 px` @ `1080x1920`, `0` crease gain on smooth wall-floor corners), tinted `~25-30%` toward distance fog past `35 m`.

================================================================
4. LIGHTING, SKY DOME, HDR BLOOM, DOF, MOTION BLUR & COLOUR GRADE
================================================================
A. `twoTone` Shader Calibration & Anti-Double-Saturation Contract
  - Sample `directionalLights[0]` shadow `sunVis` and blend warm key light (`litCol`) to cool lifted ambient shadow (`shadeCol` + `shadeLift`).
  - **No Double Saturation:** Keep `uSat` inside **`0.96-1.05`** in `shade.ts` AND keep `gradeSat` inside **`[1.00-1.10, 1.04-1.12, 1.08-1.16]`** in `grade.ts` (values `> 1.15` fail). Raise `litCol` into **`[1.45-1.60]`** and set `gradeKy` upper knots cleanly (`0.78, 0.94, 1.0`) so bright whites and highlights (`> 0.80` luma) consistently cover **`10-20%`** (`>= 8%` hard minimum) while mean HSV saturation stays inside **`0.38-0.50`** (`<= 0.52` day / `<= 0.58` night).

B. `SkyDome` Hemisphere Orientation Fix
  - Map `skyColors` strictly onto the **upper hemisphere (`v = 0.50..1.00`, `0 deg` horizon -> `90 deg` zenith)** or use a world-ray shader `normalize(vWorldDir).y` (`horizon fog color` wraps `v = 0.00..0.52`), preventing dark zenith navy from dropping to horizon level. Keep daytime `GradePass` vignette subtle (`vig: [0.06-0.12, 0.78-0.86]`).

C. Motivated Lighting Presets & Beat-Driven `LIGHTING_CUES`
  - Lock **one coherent base key temperature per physical location/time-of-day** across cuts inside that room (shift base mood only across explicit time-of-day jumps with visible motivated sunbeams/lamps/city windows).
  - Always place visible practical light sources (ceiling spots, desk lamps, frosted pendant globes, sunlit windows, streetlamps, neon marquees, underwater bioluminescence) casting localized pools onto nearby geometry.
  - **Dynamic `LIGHTING_CUES` (Synced to `words.json` Beats):** Animate lights dynamically during story events rather than freezing static room presets:
    - *Discovery / Obsession Tightening:* Dim ambient fill `-20 to -35%` while tightening overhead spotlight beam + `Haze` cone onto hero/prop during tense or late-night focus beats.
    - *Screen / Dial / UI Reveal Pulse:* Ramp emissive displays (`1.2 -> 3.5` HDR) + tinted localized `PointLight` spilling onto the character's nearby white cheek and chest on big reveals.
    - *Impact / Spark Flash:* Pulse localized orange/cyan `PointLight` + emissive burst (`4–8` frames) on physical impacts, explosions, sparks, or alarms.
    - *Camera-Relative Rim Tracking:* Recompute `25–40 deg` back-rim light opposite key light per cut so dark suits/hair always separate crisply from backgrounds even across `90 deg` orbits.
  - Presets: **DAY EXTERIOR** (`az 55-75`, `el 48-55`, `lit [1.55, 1.48, 1.35]`, bright horizon `#b8d0ec -> #6a9fe0 -> #3373cc`), **WARM STUDIO / OFFICE INTERIOR** (`overhead practical cones + sunlit/night window fill`, `#f2c6a0` walls with soft bounce), **GOLDEN / DAWN** (`az 8-22`, `el 8-15`, violet-blue shadows, `#ffcf9e` sun glow), **NIGHT / NEON / UNDERWATER** (`cobalt #1f4287 -> #3e6cb8`, amber/cyan HDR practicals `2.0-4.0`, crisp neutral white `#fef9f6` character faces kept unstained).

D. Strict 10-Effect Render & Post-Processing Order (`HalfFloat`, `height / 1920` scaled)
  1. `World` (`twoTone` geometry & `SkinnedMesh` cast + pre-bloom `InkPass`).
  2. `Fog` (`distance atmospheric blend` matched to sky horizon).
  3. `Haze` (**REQUIRED atmospheric light cones, window sun shafts, underwater rays, horizon glow cards** between background layers and subjects).
  4. `Depth of Field` (`LensBlurPass`: 16 pre + 64 Vogel main + 32 near gather; `cInf = 12-18 px` on close/medium/POV shots focused on lead eyes; requires deep `8-25 m` backgrounds + foreground bokeh anchors `0.8-2.2 m` ahead of lens so physical CoC hits `>= 6-14 px`, `0` only on full landscapes).
  5. `Motion Blur` (**REQUIRED Dual-Velocity `MotionBlurPass` right after DOF:** combine **(a) camera velocity** via `prevViewProjectionMatrix * worldPos` with a **`< 2.0 px/frame` deadzone** so calm faces/eyes stay sharp (`0.35-0.55` shutter on `2-12 px/frame` `outCubic` pushes/arcs; `0.85-1.0` on `> 12 px` `WHIP` sweeps) AND **(b) per-object / UI velocity** via `prevModelMatrix` velocity buffer or directional blur on fast-moving props (`swings, falls, lunges > 0.025 * frameW/frame`) and sliding UI/nameplate tweens (`0.2-0.3 s` entry/exit). Exclude `72-82%` captions cleanly).
  6. `Bloom` (`UnrealBloomPass`: **threshold `0.98-1.08` (`1.02` default — NEVER exceed `1.15`), `strength 0.36-0.52`, `radius 0.48-0.62`, `6` mips**. Drive lamps, glowing signs, monitors, sun discs, stars, and bioluminescence at **`2.0-4.0` HDR radiance** so glow pops cleanly while `#fef9f6` faces stay `<= 0.94`).
  7. `Screen` (`ScreenEffectPass`: active warm/cyan optical flare haloes on illuminated fixtures/cores/monitors, `intensity 0.14-0.32`).
  8. `Characters` (sharp focused 3D cast reading effortlessly over blurred/hazy backgrounds).
  9. `Particles` (`NOINK` crisp HDR sparks, bubbles, confetti, dust).
  10. `Colour Grade` (`NeutralToneMapping` + 7-knot monotone `GradePass` without black crush or double saturation).

================================================================
5. KINETIC SOLVER CAMERA SYSTEM (`src/camera/solver.ts`)
================================================================
5.0 Port & Harden `camera_solver.mjs`
  - Port `scripts/camera_solver.mjs` to `src/camera/solver.ts` and keep `--selftest` passing, making two required upgrades cleanly:
    1. Add `outCubic: (t) => 1 - Math.pow(1 - t, 3)` to `EASE` alongside `inOutCubic`, `inOutSine`, and `linear`.
    2. Fix the `settle === 0` `NaN` edge case in `bakeShot` (`const tail = settle > 1 && poses.length >= settle ? sc[n - 1] / sc[n - settle] - 1 : 0`) and support **`settleSec = 0.10-0.20 s`** on continuous motion cuts cleanly.
  - **Enforce World Ground Clearance:** Clamp & assert `camera.pos.y >= groundY + 0.25 m` on every above-ground frame (`0` underground solves!). Also raycast camera -> target (`>= 0.6 m` near-plane clearance) and audit `camera_check.json` with zero silent `size_widened` cropping.

5.1 Kinetic Framing Grammar (No Boring Parked Slideshows)
  - Use **`outCubic`** front-loaded curves for energetic `PUSH` (`1.25x-1.90x`), `PULL` (`1.25x-1.80x`), and sweeping `ARC` (`30-95 deg`) moves; use `CRANE` (`el +10 to +45 deg` including `HIGH` corner views and `TOP-DOWN el 65-88 deg` beats) for dynamic spatial reveals; use **`3-6` `WHIP` cuts (`6-8 frames` blurred sweep landing cleanly on impact)** between scenes.
  - **`settleSec` Discipline:** Keep `settleSec` short (`0.10-0.20 s`) on active setup/action moves so visual momentum stays alive; reserve longer `0.45-0.70 s` settles **exclusively** for comedic beats, dialogue punchlines, reveals, and post-whip hard stops. Add subtle continuous living camera float (`~0.015 m` dual-sine `sin(t*4.59)*.5 + sin(t*8.61)*.3`) during held moments so frames feel alive.
  - **Intentional Framing Diversity (`9:16`, FOV `24-34 deg`):**
    | Size | Head % Height | Target Mix | Vertical FOV |
    | `WIDE` / `MASTER` | `3.5-6%` | **`<= 15%`** runtime | `30-35 deg` |
    | `FULL` | `7-11%` | `25-35%` | `28-32 deg` |
    | `MEDIUM` | `12-18%` | `25-35%` | `26-30 deg` |
    | `CLOSE-UP` | `20-34%` | **`>= 25%`** runtime | `23-27 deg` |
    | `INSERT` / `POV` | Prop `55-90%` | `10-18%` | `20-26 deg` |
  - **Deterministic Story-Cue Trigger Matrix (How Every Shot Selects Dynamics):**
    | Script Cue Type | Camera Move & Angle | Dynamic Lighting & `MotionBlur` Trigger |
    | **Hook / Paradox (`0-4 s`)** | `1.4-1.8x outCubic PUSH` onto protagonist + hero object (`settleSec 0.15 s`) | Directional blur on entering nameplate/UI card (`0.25 s` slide); practical spot on hero prop |
    | **Escalation / Numbers / Claim** | Snap `+35-60 deg` angle jump + `1.3-1.9x outCubic PUSH` (or rising `CRANE` up charts/bars) | Spot cone `Haze` tightens; glowing charts/dials ramp HDR `emissive` + spill light onto face |
    | **New Machine / Complex Setup / Crowd** | Sweeping `35-90 deg ARC` (`cInf 12-16` bokeh) or `HIGH` (`el 25-45`) / `TOP-DOWN` (`el 65-88`) | Camera-relative rim tracks `25-40 deg` opposite key; kinetic `0.35-0.5` camera velocity blur |
    | **Strike / Failure / Sudden Action** | Pre-action `2-6f` anticipation, `6-8f` impact shake (`<= 4 px`), immediate `0-6f` cut to `CLOSE-UP` | Per-object velocity blur (`prevModelMatrix`) on swinging/falling prop + `4-8f` `PointLight` flash |
    | **Consequence / World Fallout** | `1.3-1.8x PULL-OUT` (`FOLLOW` if subject walks `>= 2 m`) showing room/crowd context | Background `Fog` + distant `Haze` separation; room ambient opens cleanly |
    | **Location / Time Shift** | `6-8f WHIP` transition aligned to travel direction (`settleSec 0.45 s` hard stop at B) | Full `0.85-1.0` directional whip blur; motivated new time-of-day light/window preset |
    | **Skeptic Joke / Final Punchline** | Tight `CLOSE-UP` (`24-34%` head), `settleSec 0.45-0.70 s` + dual-sine living float | Velocity deadzone (`< 2 px -> 0 blur`) keeps eyes/glasses crisp; stepped `1-3f` blink + smirk |
  - **Boring-Shot Ban:** Zero consecutive cuts with matching shot size & `< 35 deg` angle delta; zero unmotivated pure-sideways dollies (`lateral-dominant frames <= 18%`); **`>= 30%` of shots frame past a foreground depth occluder** (desk corner, railing, glass jar edge, monitor, character shoulder) or use bold `LOW_HERO`/`HIGH`/`TOP-DOWN` elevations.
  - **Previs Animatic Loop:** Render `out/animatic.mp4` (`270x480 @ 15 fps`) + `/qa/animatic/` first/key/last strips with captions, safe zone, and `must_show` markers burned in; run `camera_check.json` and refine cards (max 3 loops) before full 1080p render.

================================================================
6. BLENDER MCP ASSET & RIGGING PIPELINE
================================================================
Blender builds all hero characters, articulated props, creatures, and multi-room world kits; Three.js renders all final passes.
  A. Connection Check: Run `get_scene_info` first; halt and prompt user if MCP server is offline (`never silently replace hero models with raw code boxes`).
  B. Asset Manifest (`assets.json`): Extract every cast character, connected room world, prop, and mechanism part. Budgets: Hero Rig/Prop `<= 40k` tris (`2048 px`), Connected World Set `<= 60k` tris (`2048 px` atlases), Prop `<= 8k` tris (`1024 px`).
  C. Blender Authoring (`execute_blender_code`):
     - Units metres, `+Y` up export, origin at base-center `y = 0.00`, scale/rotation applied.
     - **`use_smooth = True` on all curved/organic/character meshes** with `Bevel` (`0.5-1.5 cm`, 2 segs) + sharp edges split `> 35 deg`.
     - Character GLBs export a rigged `Armature` (`>= 16-24` radial tube segments for smooth limbs) with separated **`MAT_FaceUV`** (front hemisphere `[0..1]` UV mapped strictly to `|lon| <= 58 deg`) and **`MAT_BodyAtlas`** material slots, plus separate `3D glasses`, `3D hair`, and clothing sub-parts (`ANCHOR_grip_L/R` sockets exact).
     - Moving prop joints (`PART_*`) sit at true hinge origins cleanly separated from parent hierarchy offsets (never apply world Y inside child local offsets).
     - Bake clean textured diffuse + subtle AO (`<= 25%`, matte surface variation `lapVar`-rich—never flat solid colors or baked glow/shadows).
  D. Asset Visual QA (`/qa/assets/<id>.png`): Inspect 3 angles via `get_viewport_screenshot` (up to 3 fix passes), verify smooth shading + painted texture detail + proportions, save QA stills, then verify inside Three.js under actual shot lighting presets.

================================================================
7. CONTACT & COLLISION INTEGRITY (`7.F` — ZERO PHASING)
================================================================
- Maintain `colliders.json` (2 limb/torso capsules per rigged 3D character + 5%-shrunk prop OBB/capsules) and explicit per-beat allowed contact tags (`grip`, `strike <= 3f`, `stand`, `carry`, `rest`).
- Sweep dynamic paths (`>= 5 cm` non-target clearance, `+/- 0.5 cm` flush feet/resting bases, `>= 6 cm` held tool clearance around chest/head, `>= 0.35 m` between standing actor capsules).
- Run triangle-accurate **`three-mesh-bvh`** narrow-phase checks every frame into `collision_report.json` (`0` violations `> 2 cm`; `/qa/contacts/` wireframe & beauty stills at frames `-3, 0, +3` inspected before final render).

================================================================
8. ACCEPTANCE GATES & SELF-QA (BUILD-FAILING — `exit 1` ON ANY FAIL)
================================================================
Verify every gate on final outputs (`up to 3` fix passes) and print exact measured values in a PASS/FAIL table:
  G1  Format, Length & Mux: **`<= 65.0 s`** (`<= +/- 0.5 s` target if given), `<= 180` words (`140-165` target), `frames = ceil(audio_sec * 30)`, `1080x1920`, `30 fps`, `h264`, `yuv420p`, `>= 6 Mbps` (`CRF <= 18` / `-b:v 10M`), `faststart`; both `out/video.mp4` and voice-unchanged `out/final.mp4` delivered.
  G2  Contact Sheet, Backdrop Dedup & Framing Mix (`9x3`): Inspect `out/sheet.png`; `>= 75%` tiles show `#fef9f6` faces; **`>= 25%` runtime in `CLOSE-UP` (`head >= 20%`)**; **`WIDE <= 15%`**; **`<= 8.0 s` max continuous time per `setArchId` physical set** (`0` fake cloned location loops); `>= 3` elevation bands (`LOW`, `EYE`, `HIGH`/`TOP-DOWN`); `>= 30%` foreground-depth/POV shots.
  G3  Colour, Highlight & Neutral Face Purity: Run `python scripts/qa_video.py out/video.mp4` (`--night` for space/moonlit stories): verify `>= 80%` of 1s samples stay inside range (`0.16-0.72` luma, `<= 0.62` sat), overall **`mean_luma 0.34-0.56` day (`0.18-0.40` night)**, **`mean_sat <= 0.52` day (`<= 0.60` night)**, **`highlights (> 0.75 luma) >= 8%`** (`10-20%` target), dark crush `< 0.06` `<= 8%`, `blue_cast (B - R) <= 10` on bright patches, and cropped `#fef9f6` face cheek ROIs in `/qa/shots/` maintain `luma >= 0.88` with `max-min RGB spread <= 12`.
  G4  Disjoint Captions: Lower-band `72-82%` captions, `1-3` crisp words per chunk, `0` overlapping/repeating sliding words (`emitted === WORDS.length`).
  G5  Midpoint Playwright & Detail Inspection: Clean `1080x1920` `/qa/shots/` stills, `0` console/WebGL errors, textured surfaces (`lapVar >= 350`, `650+` target), zero void leakage outside windows/sets, exact grips & flush shoes.
  G6  3D Character, Smooth Asset & Crowd Hygiene: Blender-rigged `SkinnedMesh` characters (`~2.78-3.05 HH`, `MAT_FaceUV` stepped faces with `0` `InkPass` eye/mouth double-outlines, `#include <skinning_*>` active in `ink.ts`), `use_smooth = True` on all curved/organic meshes, `0` primitive hero boxes, **`0` 2D oval sprite crowds** (`crowd.ts` billboards banned; `0` crowd shadow smudges).
  G7  Audio & Narrator-Acting Hygiene: Zero agent-generated audio; `voiceover.*` byte-identical; first word frames `1-4`; **`faceState.viseme` mouth animation activates strictly inside tagged `dialogueCues` (`0` narrator-driven mouth flaps)**.
  G8  Caption-Safe Composition & Nameplates: Keep `#fef9f6` faces in `12-58%` frame height, active props/grips in `35-68%`, and floating intro cards/lower-thirds clear of the `72-82%` caption band whenever captions render.
  G9  Active Glow, Haze, Motion Blur & Spec-Compliance Table: Log every tuned constant explicitly (`UnrealBloomPass` threshold strictly **`0.98-1.08`** — `> 1.15` FAILS without exception — `Haze`, `ScreenEffectPass`, `MotionBlurPass`, FOV, ink width, vignette), with `>= 1` verified bloom/haze/blur shot frame.
  G10 Camera Kinetics & Safety (`camera_check.json` + `camera_audit.py`): `0` solver/margin/raycast violations; `camera.pos.y >= groundY + 0.25 m`; `python scripts/camera_audit.py out/video.mp4` MUST pass cleanly (**`still% <= 15%`**, **`zoom_total% >= 30%`**, **`flow_med >= 0.35`**, **`lat% <= 22%`**, `lat_longest_s <= 2.7 s`); `>= 3` `WHIP` cuts; `out/animatic.mp4` + `/qa/animatic/` verified.
  G11 Mesh Contact Audit (`three-mesh-bvh`): `collision_report.json` reports **`0` violations** (`<= 2 cm` max non-declared overlap); resting objects flush `+/- 0.5 cm`; `/qa/contacts/` stills at `-3, 0, +3` inspected.

OUTPUT DELIVERABLE FORMAT:
0. Phase 0 (Approved Before Voiceover Wait): `refs_transcripts/`, `refs_stats.json`, `SCRIPT_ANALYSIS.md`, `script.txt` (`<= 180` words), `script_beats.json` (with `dialogueCues`), lint table, Fact-Check Note, `stage_plans.json` (`setArchId` connected worlds), `scene_breakdown.md`, `shot_plan.md`, `shot_cards.json`.
0b. Post-Voiceover Package: `src/words.json`, `src/mouth_env.json`, `retime_log.md`, `src/camera/solver.ts` (`outCubic` + `settle > 1` fix + `--selftest` PASS), `camera_baked.json`, `camera_check.json`, `camera_review.md`, `out/animatic.mp4`, `/qa/animatic/`, `colliders.json`, `collision_report.json`, `/qa/contacts/`, `audio_report.json`, `audio_cues.json`, `out/video.mp4` (silent), AND `out/final.mp4` (user voiceover unchanged).
1. Frame-Locked Timeline Data: `SHOTS`, `CAMS`, `KICKS`, `DOF`, `LIGHTING` + `LIGHTING_CUES`, `DIALOGUE_CUES`, `CHARACTER_BEATS`, `AUDIO_CUES`.
2. Blender Pipeline Artifacts: `assets.json`, `blender_build/*.py`, `/public/assets/*.glb`, `assets.manifest.json`, `/qa/assets/*.png`, `CREDITS.md`.
3. Production Sheets: `CAST` (`~2.78-3.05 HH` specs), `PALETTES`, `Shot-Type & Kinetics Tally`, `G9` Config Table, and final `G1-G11` PASS/FAIL table + `out/sheet.png`.
4. Modular Three.js Code: `gltf.ts`, `crowd.ts` (3D extras only), `lights.ts`, `shade.ts`, `ink.ts` (skinning-aware), `lensblur.ts`, `motionblur.ts`, `haze.ts`, `screenPass.ts`, `grade.ts`, `faceTex.ts` (stepped UV expression & dialogue-only viseme mapper), `cast.ts` (`SkinnedMesh` rig + 3D IK), `world.ts`, `SceneRenderer.ts`, `src/camera/solver.ts`.
