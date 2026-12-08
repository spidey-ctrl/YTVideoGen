Build a complete, production-ready Three.js (`WebGL + EffectComposer / postprocessing`) 9:16 vertical short generator (`1080x1920`, `30 fps`, target `138-150 s`, **HARD MAXIMUM `155.0 s`**) that reproduces, 1:1, the style, script structure, camera language, direction and acting of the reference video **"Jensen Huang Returns as NVIDIA CEO"** (provided as `ref/jensen_reference.mp4`, plus `ref_frames/` and `reference_stats.json`). The pipeline is called **"Flat Stickman Cast in a Textured 3D Diorama World"**.

The look in one sentence: **2D-reading, ink-outlined stickman characters with flat hand-drawn faces, performing in richly textured, ink-outlined 3D dioramas, filmed by a restless camera that pushes in almost constantly and hides every cut inside a whip, a push-through or a match-zoom, with a sarcastic second-person narrator, burned-in 1-3 word captions, and a stream of 3D HUD props (money towers, stock charts, quote cards, calendars, clocks, signs).**

INPUT TOPIC: `NVIDIA's board reinstates Jensen Huang as CEO on Nov 23, 2026, about 11 days after he resigned.` Narrate it as a sarcastic news explainer addressed to Huang as "you" (Section 2). Use the Reference Blueprint in Section 9 as the beat-for-beat skeleton; the user may supply their own script instead (Section 2.F).

Follow every numeric threshold and failure gate below strictly. Any silent fallback to painted 2D backdrops, photographs, realistic or smooth-shaded mannequin characters, untextured primitive props, missing ink outlines, narrator-driven lip-sync, parked static cameras, or a generic "corporate explainer" look FAILS acceptance.

================================================================
0. HOW TO USE THE REFERENCE (READ FIRST)
================================================================
- `ref/jensen_reference.mp4` is the ground truth. `ref_frames/` holds ~60 frames sampled about every 2.4 s. `reference_stats.json` holds the measured numbers quoted below. **When any sentence in this prompt conflicts with what the reference frames visibly show, the frames win**, and you must log the conflict in `ref_conflicts.md`.
- Before drafting anything, produce `REF_STUDY.md`: a table of every sampled reference frame with (a) set name, (b) shot size, (c) camera angle/height, (d) protagonist pose + face state, (e) on-screen prop/HUD element, (f) caption text visible. Do not skip frames.
- Copy **structure, style and numbers** from the reference. Never copy another creator's branding: replace the in-world channel placard ("Afterhour Theory" + red SUBSCRIBE pill) with the placeholder `[YOUR CHANNEL NAME]` (Section 5.D). Do not copy narration word-for-word; write a fresh script that obeys the structure.
- Measured reference numbers (720p source, my own implementation of each metric; treat as targets with the stated tolerance):
  | Metric | Reference value | Your tolerance |
  | Runtime | 144.9 s | 138-150 s |
  | Narration density | ~3.0 words/s, essentially no pauses (only 4 gaps >= 0.25 s in 145 s) | 2.8-3.2 wps (estimated total 410-450 words) |
  | Mean luma / mean HSV saturation | 0.41 / 0.42 | luma 0.36-0.46, sat 0.38-0.47 |
  | Highlights (> 0.75 luma) | 13.8% | 10-18% |
  | Dark crush (< 0.06 luma) | 4.2% (19% of frames exceed 8% locally) | <= 6% |
  | Frames pushing IN / pulling OUT | 41.3% / 10.3% (51.6% total zoom) | in 36-46%, out 6-14% |
  | Still frames | 7.5% | <= 12% |
  | Lateral-dominant motion | 2.3% | <= 8% |
  | Median camera flow | 1.16 px/frame (1080-eq), mean 7.2 | median 0.8-2.0 |
  | Whip / pop frames (> 25 px/frame) | ~9.6% of frames | 6-13% |
  | Sharpness (Laplacian variance at 1080x1920) | reference is 720p-upscaled, mean ~410 | >= 650 (you render native 1080p) |
  | Caption band | text centre ~70% of frame height | 66-74% |

================================================================
1. NON-NEGOTIABLE PRODUCTION STANDARDS
================================================================
  R1. LENGTH: `138-150 s` target, HARD MAX `155.0 s`; `TOTAL_FRAMES = ceil(audio_sec * 30)`. Script `380-470` spoken words, HARD MAX `500`. If the voiceover exceeds `155.0 s`, ABORT before assets or renders; never speed up narration.
  R2. ONE PROTAGONIST: the protagonist (Huang) is on screen in `>= 75%` of runtime. Secondary cast (President caricature, Elon-style caller, board members, staff, silhouette woman) appear only as short foils.
  R3. STICKMAN-IN-3D CAST (Section 3): flat-shaded, ink-outlined, noodle-limbed characters with a flat 2D hand-drawn face decal. **Zero realistic proportions, zero smooth PBR skin, zero photoreal faces.**
  R4. EVERYTHING ELSE IS TEXTURED 3D: every set, prop, sign and HUD object is real 3D geometry with a painted/procedural `>= 1024 px` texture (wood grain, carpet weave, checker tile, brick, plaster, brushed metal, circuit-board carpet, pixel grass). No flat colour boxes, no pasted 2D images as scenery.
  R5. INK EVERYWHERE: a screen-space/inverted-hull outline pass inks every 3D object and every character (`4-6 px` @ 1080x1920, characters `5-7 px`). Face-decal strokes are excluded from the ink pass (no double outlines inside eyes/mouths).
  R6. SARCASTIC SECOND-PERSON NARRATOR (Section 2). The narrator voice never drives character mouths (R7).
  R7. NO NARRATOR LIP-SYNC. Characters act with face-state swaps, posture and props. Quotes appear as on-screen quote cards. A talking-mouth loop (open/close on 2s) is allowed only on a character whose quoted line is being read, max `3` such moments per video.
  R8. CAMERA IS NEVER PARKED (Section 6): push-ins dominate; cuts are hidden by whips, push-throughs and match-zooms; one new camera set-up every `2.0-3.0 s`.
  R9. A VISUAL EVENT EVERY 3-7 WORDS: each clause of narration must trigger a visible change (a prop pops in, a number ticks, the camera pushes, the character changes face state or pose). Static holds > `1.5 s` with nothing animating FAIL.
  R10. HDR GLOW + DOF + MOTION BLUR + VIGNETTE active (Section 5.E), with neon-lime `#76b900`-family emissives and LED marquee bulbs.
  R11. USER-SUPPLIED VOICEOVER: never generate or alter audio (no TTS, music, SFX, gain, trim, re-encode). Complete Phase 0, get approval, then stop until `public/audio/voiceover.*` exists (Section 7).
  R12. REAL-PEOPLE & FACT DISCIPLINE (Section 8): every number, date and quote card needs a logged source; satire is aimed at the situation, never at inventing facts.

================================================================
2. SCRIPT ENGINE: HOW THE SCRIPT IS BUILT FROM AN IDEA
================================================================
A. Voice & grammar (from the reference)
  - **Second person to the protagonist**: "you took your throne back", "you resign", "you post". Narrator is a deadpan, sarcastic news commentator. The protagonist is "you"; other people are named or titled in third person.
  - Present/past tense mix is allowed only as the reference does it (recap in past, live beats in present). Keep it consistent inside each beat.
  - Sentence rhythm: average `6-10` words; at least `10` one-to-three-word punches ("Ouch.", "Gone!", "Unanimously.", "Late.", "Coincidence?") and at least `4` rhetorical questions.
  - Captions keep punctuation and normal sentence case (commas and full stops appear in the caption chunks); they are not ALL CAPS.
  - Numbers are everything: `>= 12` hard figures (money, days, counts, percentages, times), each one **visualised** by a 3D HUD prop (Section 5.D).

B. Idea -> script algorithm (run for any topic, fill it for this one)
  1. **Hook (0-12%)**: protagonist at peak glory in an absurdly literal metaphor set (here: crowned, lounging on a throne built from GPU cards). One line of title + irony, then a one-line "but eleven days ago..." reversal.
  2. **The question (12-22%)**: ask the audience's burning question in `<= 14` words and visualise it (a giant "2 WEEKS" stopwatch on a seesaw on a game-show stage with a floating question mark).
  3. **How it started (22-40%)**: the scandal/cause as quick-fire vignettes. Each vignette = one set + one prop + one face state ("Ouch." X_X face). Use "If true," hedges where a claim is only reported.
  4. **Stakes in money (40-58%)**: "But who cares?" -> vault of gold -> board meeting at midnight (clock) -> resignation -> stock chart climbs to a peak number, crashes, a flip-calendar counts the daily loss.
  5. **Pressure builds (58-75%)**: arcade "GAME OVER", chained President & CEO door, Treasury-podium foil, the protagonist posts on his phone, a famous-name video call, a petition counter climbing to its figure.
  6. **Mechanism / the lesson (75-90%)**: ONE absurd teaching analogy in a physical set (here a classroom, "LESSON", "Be honest!"), then the board meeting, a "UNANIMOUS" sign, a date calendar, the press-release paper with the key phrase highlighted, a "NO NATIONAL SECURITY RISK" green check.
  7. **Payoff in numbers (90-96%)**: stock surfs a green candle, money tower grows to its final figure, a wall clock reads the time, a diner gag shows the day's gain.
  8. **Open question + loop (96-100%)**: two doors labelled with the two competing explanations (here "COINCIDENCE?" vs "MOST PROFITABLE SCANDAL IN HISTORY?"), tell-me-in-the-comments line, then return to the hook set (throne, crown) for the SUBSCRIBE pedestal gag (button -> "SUBSCRIBED"). Last word of narration lands on a hard noun.
  9. Word budget @ `~3.0 wps`: hook `35-50`, question `35-50`, cause `70-90`, money `70-90`, pressure `70-90`, lesson `60-80`, payoff `30-45`, close `30-40`. Total `380-470`.

C. Script outputs (Phase 0, before any asset or code)
  - `script.txt`: pure speakable narration only (`<break time="0.3s" />` allowed, max `6`).
  - `script_beats.json`: per sentence: `beat`, `startWord`, `endWord`, `setId`, `cast`, `props`, `faceArc` (list of face states with word indices), `pose`, `hud` (which counter/card fires on which word), `cameraCard` id, `transition`.
  - `quote_cards.json`: every on-screen quote with `text`, `attribution`, `sourceUrl`, `status` (`VERIFIED` / `DRAMATIZED` / `UNVERIFIED-REMOVE`).
  - `fact_check.md` (Section 8) and a `script_lint` table (word count, sentence lengths, punches, questions, numbers, second-person ratio `>= 90%` of protagonist references).

D. Hooks, jokes and transitions the reference uses (reuse the patterns, not the lines)
  - Literal metaphors (king on GPU throne; fishing-rod President "reeling" a CEO back; chain-locked door; arcade GAME OVER; surfing a green candle; diner stack of cash).
  - One-word reaction beats: "Ouch." (X_X teeth-grid face + head shake), "Gone!" (arms thrown up, tower shrinking), "Unanimously." (all board members smile).
  - Narration cues that trigger props: every figure triggers a counter; every date triggers a calendar flip; every time triggers a wall clock insert; every "reports say" triggers a paper/document insert.

E. Dialogue/quote handling
  - Quoted lines are shown as **quote cards** (dark navy rounded card, big opening/closing quote marks, white quote text, small attribution line) and as social-post cards (platform-style header). The speaker's mouth stays an expressive static shape (R7).

F. If the user supplies a script: treat it as ground truth, run the lint, report warnings, and trim only with explicit approval if over `500` words / `155.0 s`.

================================================================
3. CAST SYSTEM: FLAT STICKMAN IN A 3D WORLD (`src/cast.ts`, `src/faceTex.ts`)
================================================================
Characters must **read as 2D drawings** while standing, sitting, turning and being orbited by the camera inside 3D space.

A. Proportions (`1.00 HH` = head height; approximations measured from reference frames, tolerance `+/-15%`; overlay a reference frame to verify before sign-off)
  - **Head `1.00 HH`**: slightly oblate rounded "dumpling/onion" shape (`H/W ~ 0.88-0.93`), clean white `#f6f6f3`, with a tiny top tuft/hair-curl and a thin dark hairline arc across the forehead for Huang. Shading: 2-band toon (lit / soft shade), no specular on skin, soft cool shade only.
  - **Torso `0.70-0.95 HH`**: small egg/pear capsule, charcoal `#1b1c1f` zip jacket for Huang (thin white zip line, small collar), cel-shaded with one soft highlight strip. Other characters get flat colour outfits (see 3.D).
  - **No neck**: head sits directly on the collar.
  - **Limbs**: **long noodle tubes**, diameter `0.09-0.13 HW`, black, each segment `1.3-1.7 HH` long for legs; arms `1.2-1.5 HH`. Total standing height `~3.3-3.8 HH` (long-legged, big-headed look).
  - **Hands**: round matte black **ball hands**, diameter `0.18-0.22 HW`. **Feet**: small dark dome shoes `~0.30 HW` long.
  - **Outline**: black, `5-7 px` @ 1080x1920 around the whole silhouette.

B. 2D face system (`faceTex.ts`)
  - Paint a `1024x1024` `CanvasTexture` mapped to the front UV patch of the head only (`|azimuth| <= 58 deg`). Flat strokes, no shading: brows, dot or half-lid eyes, thin rectangular glasses drawn **on the face decal**, mouth shapes.
  - **Stepped animation**: state swaps on `2s` or `3s` (`15 / 10 fps`), blinks `1-3 f` every `0.8-2.4 s`; body motion stays smooth at `30 fps`.
  - Required face-state library (names are API): `DEADPAN_HALFLID`, `SMUG_SMIRK`, `BIG_LAUGH_OPEN` (wide mouth, tongue), `HAPPY_CLOSED_^^`, `TEETH_GRID_GRIT`, `OUCH_X_X`, `WORRY_WAVY`, `SHOCK_O`, `SIDE_EYE`, `SUNGLASSES_COOL`, `ANGRY_BROWS`, `NERVOUS_SWEAT`, `BLANK_SILHOUETTE` (grey figure from behind), `TALK_LOOP` (open/close on 2s, quote moments only).
  - Facing: the face decal must never wrap onto ears/back; when the camera is behind a character show the plain back of the head.

C. Rig & acting (procedural in code is fine; Blender GLB optional)
  - Bones: `hips -> spine -> head`, `shoulder_L/R -> arm -> forearm -> hand`, `thigh -> shin -> foot`; two-bone IK for hands on `ANCHOR_grip_*` props and feet planted on ground.
  - Motion style: limited-animation feel. Eased body poses, **squash-and-stretch on head** for reactions (`+/-6-10%`), noodle arms with an extra half-beat of follow-through, and `3-6 f` anticipation before big gestures.
  - Required pose library (names are API): `STAND_IDLE_BREATH`, `ARMS_UP_CHEER`, `SMUG_LEAN`, `SHOCK_RECOIL`, `POINT_AT_PROP`, `HOLD_BOX_WALK_OUT` (carrying a cardboard box with desk items), `WALK_AWAY_FROM_CAMERA`, `SIT_THRONE_LEGS_SPRAWLED` (crowned, legs over the armrest), `LOUNGE_ON_COIN_PILE` (sunglasses), `ARMS_CROSSED_CHAIR`, `PODIUM_RANT`, `PHONE_ON_SOFA` (typing on a phone), `SURF_ON_GPU`, `SHRUG`, `FACEPALM`, `WAVE`, `SEATED_AT_DESK_TYPING`.
  - Walk cycles: `8-11 f` per step, planted feet, no skating, `3-6%` vertical hip drop.

D. Secondary cast (same rig, same flat style, different costume)
  - **President caricature**: blond swoop hair, navy suit, long red tie, big grin; holds a long fishing rod in the Oval Office gag, stands at a lectern in the classroom gag.
  - **Tech-mogul caller**: appears inside a phone/video-call frame (black shirt with an "X" logo), a thumbs-up / smug face.
  - **Staff & board extras**: round heads in flat tan / green / purple / brown / grey, some with hair caps, seated in rows at desks and along the boardroom table. Use `GPU instancing`, `12-24` extras per crowded set, palette-desaturated and facing the focal prop, `castShadow = false` beyond `6 m`. These extras use the **same flat-stickman rig** (not 2D sprites).
  - **Silhouette woman** (flat grey, floating heart) for the "IF TRUE" gag: no facial detail, no identifying features.
  - **Screen-head character** ("VIRAL" gag): a stickman whose torso is a CRT/phone-screen showing a looping parody clip placeholder (render your own animated stand-in; do not embed third-party footage).
  - **Crown** prop (gold, with a green logo gem) for the throne scenes.

E. Lighting on characters: the same `twoTone` toon shader as the world so characters sit in room light pools; keep face decal neutral white (`luma >= 0.88`, `max-min RGB spread <= 14`), add a `25-40 deg` camera-relative rim light so black jackets separate from dark sets.

================================================================
4. WORLD SYSTEM: TEXTURED 3D DIORAMAS (`src/world.ts`)
================================================================
A. Build rules
  - Every set is a **diorama**: floor + at least 3 walls or a stage backdrop, ceiling elements or truss/lighting rigs, `6-12 m` of readable depth, a dominant colour identity, 6-14 hero props with painted textures, and visible practical lights.
  - `>= 20` distinct sets across the video (the Set Kit lists 22); no set is reused for more than `~17 s` continuously; any set revisited later (trading floor, board room, throne hall) must change camera zone, lighting cue or props.
  - Smooth-shaded curved props with bevels (`use_smooth = true` equivalent), faceted only on deliberately angular objects (GPU cards, cash cubes, signage).
  - Textures: `>= 1024 px` canvas/procedural atlases per set; keep `lapVar >= 650` at 1080x1920 on set surfaces. Matte materials on paper/documents so text stays legible.
  - Hero-asset budget: `<= 40k` tris each, world sets `<= 60k` tris, extras `<= 1.2k` tris.

B. Set Kit Library (name = API, one per reference set)
  | setId | Look & hero props |
  | `THRONE_HALL` | Walls of black GPU-card bricks with neon-green strip lights, circuit-board green carpet, gold lamp-posts, scattered gold coins, throne stacked from GPU cards with visible fans, gold crown |
  | `NVIDIA_LOBBY` | Teal glass facade, huge grey "NVIDIA" letters, pixel-grass lawn, rounded hedges, yellow-banded bollards, floor calendar/badge sign, cardboard "packing" box |
  | `OVAL_OFFICE` | Yellow drapes, flag, blue presidential-seal rug, wooden desk, fishing rod gag |
  | `GAMESHOW_2WEEKS` | Magenta/purple LED wall, disco floor tiles, seesaw + giant "2 WEEKS" stopwatch, gold-post velvet ropes, floating cyan question mark, light truss |
  | `EXEC_OFFICE_NIGHT` | Night city window, wooden desk, framed couple photo, mug, monitor, wall calendar "ONE WEEK . NOV 2026", report papers |
  | `OPEN_OFFICE` | Rows of white desks and monitors, staff with coloured heads, wall screen "NEW MESSAGE FROM THE CEO" with email icon |
  | `IF_TRUE_STAGE` | Purple curved stage, marquee-bulb "IF TRUE" signs, truss ladder, neon floor lines, thrown red rose |
  | `VAULT` | Yellow-tile checker floor, shelves of gold bars, stacks of $ cash cubes, vent hood, coin mountain |
  | `BOARDROOM` | Mahogany walls, long table with green runner, pink flower arrangement, water glasses, laptops, name plates, LED "BOARD MEETING" sign, NVIDIA screen, wall clock |
  | `TRADING_FLOOR` | Navy grid-tile floor, huge "NVDA" marquee, giant lime-green line chart that peaks then crashes red, ticker strip, **cash-cube tower** with `$` coin faces, desks with monitors, staff seen from behind, flip-calendar `SCANDAL DAY n -$3B/DAY` |
  | `ARCADE` | Neon purple/cyan, arcade cabinet reading "GAME OVER / INSERT COIN", glyph-confetti floor |
  | `CHAINED_DOORS` | Mahogany double doors wrapped in chains with a gold padlock, desk plaque "JENSEN - PRESIDENT & CEO" |
  | `TREASURY_PODIUM` | Blue wall, seal, flag, wooden podium reading "U.S. TREASURY" |
  | `LIVING_ROOM` | Purple sofa, patterned rug, coffee table with fruit bowl, stacked books, candle |
  | `CITY_BALCONY_NIGHT` | Towers with lit-window textures, string lights, wooden deck + glass railing, floating X-post card, phone video-call frame |
  | `PETITION_STREET` | Road to vanishing point, banner "STAND WITH JENSEN", gantry counter "SIGNATURES 175,000+", crowd extras |
  | `CLASSROOM` | Green chalkboard "LESSON / Be honest!", paper-diamond garlands, wooden floor, school desks, round rug, teacher lectern |
  | `PRESS_RELEASE_DESK` | Top-down desk, press-release paper `NVIDIA Board Reinstates Jensen Huang as CEO`, highlight swipe, pen, name plate |
  | `DC_MALL` | Washington Monument + Capitol in clean stylised form, cherry blossoms, bright sky, giant green check + sign "NO NATIONAL SECURITY RISK" |
  | `DINER` | Red booths, black-white checker floor, burger + shake, neon "DINER" sign, cash-block stack |
  | `TEAL_ROOM` | Teal wall, potted plants, plain floor; used for the screen-torso "VIRAL" gag |
  | `COINCIDENCE_HALL` | Purple columns, velvet ropes, two glowing doors labelled "COINCIDENCE?" and "MOST PROFITABLE SCANDAL?" |

C. Sky/exterior: stylised sky dome gradient + low-poly textured skyline layers `15-150 m` deep; daytime sets use bright sky blue, night sets use cobalt/indigo with lit-window textures.

================================================================
5. LOOK, FX, HUD PROPS & GRADE
================================================================
A. Palette identity per set (examples; always one dominant hue + one neon accent): throne/trading = black + lime `#76b900`; boardroom = mahogany `#6b2a2a` + gold; game-show/arcade = magenta/purple + cyan; vault = amber/yellow; office = cool white + teal; DC = sky blue + white + patriotic accents.

B. Ink & shading: `src/ink.ts` skinning-aware outline pass (include `#include <skinning_*>` chunks); layer `NOINK` for sky dome, haze planes, bloom sprites, HUD glow cards. Ink tint `~25-30%` toward fog past `35 m`.

C. Lighting: coherent key per set; always visible practicals (ceiling lights, lamps, LED marquees, neon, monitor glow). Beat-driven `LIGHTING_CUES`: pulse emissives `1.2 -> 3.5` on reveals, dim ambient `-20 to -35%` on dread beats, flash `4-8 f` on impacts.

D. HUD/FX prop library (named, reusable, all 3D with ink)
  - `CASH_TOWER(count)`: stacked cube modules with `$` coin faces, lime emissive; grows/shrinks with ease while a flip-number marquee above it counts to the figure (`$151,000,000,000`, `-$38,000,000,000`, `$146,900,000,000`, `+$34,000,000,000`).
  - `STOCK_SCREEN`: wall-sized chart, lime line, red crash segment, volume bars, price axis, ticker strip under it.
  - `FLIP_NUMBER`: split-flap/LED digits with `4-6 f` tick animation.
  - `QUOTE_CARD`, `SOCIAL_POST_CARD`, `EMAIL_CARD`: dark navy rounded card, pop-in with `6-8 f` overshoot.
  - `PAPER_HIGHLIGHT`: document with a lime highlighter swipe (`12 f`) across the key phrase.
  - `CALENDAR(date)`: 3D flip calendar page (e.g. `NOV 23`).
  - `WALL_CLOCK(time)`: framed clock with logo, hands sweeping to the time; digital strip below (`11:00 AM`).
  - `GREEN_CHECK`: huge ✓ that scale-pops with overshoot beside a sign.
  - `MARQUEE_SIGN(text)`: bulbs chasing, bloom-lit (`IF TRUE`, `UNANIMOUS`, `BOARD MEETING`, `GAME OVER`).
  - `CHANNEL_PLACARD`: small in-world sign `[YOUR CHANNEL NAME]` + red SUBSCRIBE pill, placed in the set every `3-6 s`, never overlapping faces or captions.
  - `SUBSCRIBE_PEDESTAL`: end gag; red button -> "SUBSCRIBED" bell state.
  All HUD props enter by **pop-in** (scale `0 -> 1.12 -> 1.0`, `6-8 f`) or **slide-in with motion blur** (`0.2-0.3 s`) and leave the same way.

E. Post stack (HalfFloat, scale by `height/1920`), strict order: `World+Ink -> Fog -> Haze (light shafts, neon glow cards) -> Depth of Field (LensBlurPass, shallow bokeh 8-18 px, focus on lead eyes or key prop) -> Motion Blur (camera velocity with a <2 px/frame deadzone so faces stay sharp; 0.85-1.0 shutter on whips; per-object blur on fast props/UI) -> Bloom (UnrealBloomPass threshold 0.98-1.08, strength 0.36-0.55, radius 0.5-0.62; HDR emissives 2.0-4.0) -> Screen glow haloes -> Characters sharp -> Particles (coins, confetti, sparks, NOINK) -> Colour grade (NeutralToneMapping + 7-knot monotone curve, vignette 0.08-0.16 / 0.76-0.86)`.
  Target stats: mean luma `0.36-0.46`, saturation `0.38-0.47` (hard ceiling `0.55`), highlights `10-18%`, dark crush `<= 6%`.

================================================================
6. CAMERA & DIRECTION SYSTEM (`src/camera/solver.ts`)
================================================================
The reference camera is almost never still: **51.6% of frames are zooming (41.3% push-in, 10.3% pull-out), only 7.5% are still, lateral dollies are ~2%, and ~10% of frames are fast whip/pop motion.** Cuts are mostly hidden inside continuous moves, so a naive "shot list with hard cuts" will look wrong.

A. Move vocabulary (all `outCubic`-front-loaded unless stated; names are API)
  | Move | Parameters | Used for |
  | `BASE_PUSH` | `+4% to +13% per second`, `3-7 s`, ease `inOutSine` or `outCubic`, settle `0.10-0.20 s` | the default for every narration beat |
  | `PUNCH_IN` | `+39% to +48% per second`, `0.5-1.6 s`, then hold `0.45-0.70 s` | reaction faces, number reveals, "Ouch." / "Gone!" beats |
  | `PULL_OUT` | `-3% to -10% per second`, `2-4 s` | consequence, reveal of crowd/room scale |
  | `ARC` | `25-70 deg` orbit, `3-5 s` | introducing a new set, circling the protagonist or hero prop |
  | `CRANE` | elevation change `+10 to +45 deg` | tall props (cash tower, buildings, signs) |
  | `TOP_DOWN` | `el 65-88 deg`, slow drift | documents, desk inserts, press release |
  | `OTS_BEHIND` | over the shoulder or behind-head framing | staff watching the stock screen, protagonist walking away |
  | `LOW_HERO` | camera `0.4-0.9 m` above ground looking up | throne, crown, chart tower |
  | `WHIP` | `6-8 f`, shutter `0.85-1.0`, direction matches the next set, lands with `settleSec 0.45` | set changes |
  | `PUSH_THROUGH` | camera flies through a door/prop that fills the frame with a dark or green blur, then emerges in the new set | set changes (>= 4 uses) |
  | `MATCH_ZOOM` | zoom into a clock/calendar/screen/stopwatch insert, then zoom out in the next set | time/date beats (>= 4 uses) |
  | `LIVING_DRIFT` | `~0.015 m` dual-sine float on every held frame | never fully static |

B. Rules
  - Cadence: a **new camera set-up every `2.0-3.0 s`** (estimated `55-70` set-ups in `145 s`). Beats of one narration sentence usually contain 1-2 set-ups.
  - Shot-size mix (visual estimate from the reference, tolerance `+/-10`): wide/establishing `~30%` (each wide `<= 3.0 s` before a push begins), medium `~35%`, close-up on the protagonist's face (head `>= 20%` of frame) `~20%`, prop/screen/document/clock inserts `~15%`.
  - Elevation bands: `LOW`, `EYE`, `HIGH` (`el 25-45 deg`), `TOP_DOWN`: all four present.
  - `>= 30%` of shots frame past a foreground occluder (desk corner, monitor bezel, chair back, arcade frame, podium edge, character shoulder).
  - Consecutive shots in one set differ by `>= 1` size step OR `>= 35 deg` azimuth OR elevation band.
  - Any insert (`<= 2.5 s`) is followed by a protagonist reaction face within `0.7-1.4 s`.
  - `camera.pos.y >= groundY + 0.25 m` always; raycast camera -> target with `>= 0.6 m` clearance; zero `size_widened` silent crops; `camera_check.json` clean.

C. Story-cue -> camera/FX matrix (from the reference's behaviour)
  | Cue | Camera | FX |
  | Hook / glory pose | `LOW_HERO` + `BASE_PUSH` `+7%/s` then `PUNCH_IN` onto the laugh | crown glint, neon strips pulse |
  | Reversal ("but...") | `WHIP` toward next set, `PUSH_THROUGH` or box-carry walk-away | motion blur 0.85-1.0 |
  | Question beat | `ARC` around the big question prop, then slow `PULL_OUT` | emissive stopwatch pulse |
  | Scandal vignettes | quick `PUNCH_IN` on face-state change ("Ouch." X_X) | screen shake `<= 4 px`, `4-8 f` flash |
  | Numbers / money | `CRANE` up the tower or `OTS_BEHIND` toward the chart screen | counter ticks, tower grows, bloom on lime emissives |
  | Time / date | `MATCH_ZOOM` into clock or calendar | hands sweep, page flips |
  | Pressure builds | alternating `ARC` / `PUNCH_IN` on foils (President, caller), petition street `PULL_OUT` along the road | counter climbs, crowd extras cheer |
  | Lesson / mechanism | fixed-ish `BASE_PUSH` from the pupil's desk toward the lectern, then `TOP_DOWN` on the paper | highlight swipe, green check pop |
  | Payoff | `LOW_HERO` surfing shot, `PULL_OUT` over diner stack | candle grows, +30% sign |
  | Open question | symmetric wide of the two doors, `BASE_PUSH` into the protagonist's grin | door glow pulses |
  | Loop / CTA | return to `THRONE_HALL`, `PUNCH_IN` on the SUBSCRIBE pedestal | pedestal -> "SUBSCRIBED" |

D. Previs: render `out/animatic.mp4` (`270x480 @ 15 fps`, captions + safe zones burned in) first and fix cards (max 3 loops) before the 1080p render. Compare the animatic's contact sheet against `ref_frames/` side by side.

================================================================
7. AUDIO, CAPTIONS, PIPELINE & FILES
================================================================
A. Audio (strict)
  - Never generate, synthesize or edit audio. After Phase 0 approval reply exactly: `Waiting for your voiceover: save it as public/audio/voiceover.mp3 (or .wav) and tell me when it is there.`
  - On arrival: `ffprobe` it, write `audio_report.json` (`duration_sec, integrated_lufs, true_peak_dbfs, channels`), warn if mono or `< -17 LUFS` (recommend `-14 to -16 LUFS` stereo, done externally), **HARD ABORT if `> 155.0 s`**. Retime `shot_cards.json`, HUD triggers and face arcs to real word times (`audio_to_words.py` / `ffmpeg silencedetect` fallback). First word on frames `1-4`; `TOTAL_FRAMES = ceil(audio_sec * 30)`.
  - Deliver `out/video.mp4` (silent) and `out/final.mp4` (`-c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart`, audio byte-for-byte what the user supplied).

B. Captions (exact style)
  - `1-3` words per chunk (max `4`), **sentence case with punctuation kept**, bold white geometric sans (ExtraBold), thick black stroke (`~8-10 px` @ 1080 wide), hard swaps (no fades/sliding), centred horizontally, text centre at `66-74%` of frame height (reference `~70%`), max width `<= 90%` of frame.
  - Pre-partition words once, sequentially; chunk end frame < next word start frame; `emitted_words === WORDS.length`; zero repeats/overlaps.
  - Faces stay inside `12-58%` height; HUD props and floating signs avoid the caption band while captions render.

C. Rendering determinism: frame-locked timeline (no wall-clock time); render via headless Chromium + Playwright frame capture at fixed `1/30 s` steps, pipe to `ffmpeg` (`libx264`, `yuv420p`, `-crf 16` or `-b:v 10M`, `+faststart`). Zero console/WebGL errors.

D. Source layout (modular Three.js)
  `src/cast.ts` (flat stickman rig, poses, IK), `src/faceTex.ts` (state atlas + stepped swaps), `src/world.ts` + `src/sets/*.ts` (set kit), `src/props/*.ts` (HUD library), `src/ink.ts` (skinning-aware), `src/shade.ts` (`twoTone` toon shader), `src/lights.ts`, `src/haze.ts`, `src/lensblur.ts`, `src/motionblur.ts`, `src/screenPass.ts`, `src/grade.ts`, `src/crowd.ts` (instanced flat-stickman extras), `src/camera/solver.ts`, `src/captions.ts`, `src/timeline.ts` (`SHOTS, CAMS, KICKS, DOF, LIGHTING_CUES, CHARACTER_BEATS, HUD_CUES`), `src/SceneRenderer.ts`.

================================================================
8. FACT, QUOTE & REAL-PEOPLE DISCIPLINE
================================================================
  - Verified anchors you may use (cite in `fact_check.md`): the NVIDIA board **voted unanimously** on **Nov 23, 2026** to reinstate Huang as President, CEO and director, **11 days** after his resignation; the release cites input from **senior levels of the US government** and says reinstatement poses **no national security risk**; the stock rose **nearly 30%** at the open; Huang said he would be "honored to answer these calls and return as CEO"; the board's independent investigation continues; Colette Kress stays CFO, Harvey Jones stays chair. Re-verify every figure (`$151B`, `$113B`, `-$38B`, `175,000+` signatures, `$146.9B`, `+$34B`, "by 11 a.m.") against sources before it appears on screen; if a figure cannot be sourced, drop it or label it approximate.
  - The reference's "all-hands email" quote card contains a personal-conduct confession attributed to Huang that I could not confirm as an actual quote. **Mark it `UNVERIFIED`**: replace it with a sourced, reported fact (e.g. "Reports: extramarital affairs, incl. one with a woman US officials suspected of intelligence ties" with attribution), or label it clearly as dramatization. Same rule for any line put in the President-caricature's or the caller's mouth.
  - Real people are depicted only as stylised caricatures in the flat-stickman style. Never invent quotes without a visible `DRAMATIZED` tag. Do not depict private individuals (the silhouette woman stays an anonymous grey figure). Do not embed third-party footage or logos beyond generic in-world signage; use `[YOUR CHANNEL NAME]` for your own branding.
  - Present the `fact_check.md` and `quote_cards.json` at the Phase 0 approval gate.

================================================================
9. REFERENCE BLUEPRINT (BEAT-FOR-BEAT SKELETON, TIMES FROM THE REFERENCE, +/- 2 s)
================================================================
Narration jobs are paraphrased; the on-screen text shown is what appears on the signs/cards. Write your own wording and keep each beat's job, set, action and camera.

| Time (ref.) | Set | Narration job | Protagonist action / face | HUD / on-screen | Camera |
| 0:00-0:07 | `THRONE_HALL` | Hook: you are king of the AI gold rush and just took your throne back | stands arms out, then sits crowned on the GPU throne, legs sprawled; `BIG_LAUGH_OPEN` | crown, coin cart, gold coins | `LOW_HERO` + `BASE_PUSH`, `PUNCH_IN` on the laugh |
| 0:07-0:11 | `NVIDIA_LOBBY` | Reversal: not long ago you had to quit your own company over a personal scandal | `HOLD_BOX_WALK_OUT`, `DEADPAN_HALFLID` | giant "NVIDIA" letters, badge/calendar sign | `WHIP` in from the throne, `BASE_PUSH` to the letters |
| 0:11-0:16 | `OVAL_OFFICE` | The President publicly wants you back | President caricature reels a fishing rod; protagonist `ARMS_UP_CHEER` | flag, seal rug | `ARC` around the rod gag |
| 0:16-0:21 | `GAMESHOW_2WEEKS` | The question: how do you go from resigned to reinstated in two weeks? | `SMUG_LEAN` on the seesaw | giant `2 WEEKS` stopwatch, question mark | `ARC`, then `PULL_OUT` to show the stage |
| 0:21-0:24 | `EXEC_OFFICE_NIGHT` | Anchor the date | `SEATED_AT_DESK_TYPING` | wall calendar `ONE WEEK . NOV 2026` | `PUSH_THROUGH` / `MATCH_ZOOM` into the calendar |
| 0:24-0:29 | `OPEN_OFFICE` | The scandal lands inside the company | staff stare at the screen | `EMAIL_CARD "NEW MESSAGE FROM THE CEO"`, then a quote card (see Section 8) | `BASE_PUSH` from behind rows of staff |
| 0:29-0:38 | `EXEC_OFFICE_NIGHT` | "Ouch." Reports pile up fast | `OUCH_X_X`, head shake; `DEADPAN_HALFLID` at the report | framed photo, `REPORT #n` papers | `PUNCH_IN` on face, `TOP_DOWN` on papers |
| 0:38-0:43 | `IF_TRUE_STAGE` | "If true..." (hedged claim) | stands under the marquee; anonymous grey silhouette + heart | `MARQUEE_SIGN IF TRUE` x2 | slow `ARC`, `LOW_HERO` |
| 0:43-0:46 | `VAULT` | "But who cares? You are rich." | `LOUNGE_ON_COIN_PILE`, sunglasses | gold bars, cash cubes | `BASE_PUSH` from a low angle |
| 0:46-0:50 | `BOARDROOM` + `WALL_CLOCK` | The board meets late at night | `ARMS_CROSSED_CHAIR`, `SHOCK_O` | `BOARD MEETING` sign, clock near 12 | `MATCH_ZOOM` into the clock, `OTS_BEHIND` |
| 0:50-1:04 | `TRADING_FLOOR` | You resign; your fortune peaks, crashes, and the loss is counted daily | `ARMS_UP_CHEER`, then `FACEPALM` / `SHOCK_RECOIL` | `CASH_TOWER` to `$151,000,000,000`, then `$113,000,000,000`, `-$38,000,000,000`, flip calendar `SCANDAL DAY n -$3B/DAY` | `CRANE` up the tower, `OTS_BEHIND` toward the chart |
| 1:04-1:09 | `ARCADE` | Game over... or is it? | `SIDE_EYE`, thinking pose | `GAME OVER / INSERT COIN` | `PUNCH_IN` to the arcade screen |
| 1:09-1:14 | `CHAINED_DOORS` + `TREASURY_PODIUM` | The door to your old job is chained; officials weigh in | protagonist at the plaque; foil `PODIUM_RANT` | `JENSEN - PRESIDENT & CEO` plaque, `U.S. TREASURY` | `BASE_PUSH` to the padlock, `ARC` around the podium |
| 1:14-1:22 | `LIVING_ROOM` -> `CITY_BALCONY_NIGHT` | So you post that you would be honored to return | `PHONE_ON_SOFA`, then `WAVE` on the balcony | `SOCIAL_POST_CARD` with the sourced post text | `PUNCH_IN` on the phone, `PULL_OUT` to the skyline |
| 1:22-1:27 | video call -> `PETITION_STREET` | A famous caller backs you; the petition explodes | caller in a phone frame; protagonist `ARMS_UP_CHEER` | video-call frame, `SIGNATURES 175,000+`, `STAND WITH JENSEN` banner | `OTS_BEHIND` extras, `BASE_PUSH` along the road |
| 1:27-1:31 | `CLASSROOM` | The lesson: be honest with the board | protagonist as pupil; teacher caricature `BIG_LAUGH_OPEN` | `LESSON`, `Be honest!` | `BASE_PUSH` from the desk, `PUNCH_IN` on the teacher |
| 1:31-1:40 | `BOARDROOM` | The board votes: Nov 23, unanimous | all extras smile in unison | `CALENDAR NOV 23`, `UNANIMOUS` sign | `PUSH_THROUGH` calendar -> wide, `PULL_OUT` |
| 1:40-1:45 | `TEAL_ROOM` (screen-head gag) | Viral parody clip reacts | screen-torso character, crown | `VIRAL / AI PARODY` label | `BASE_PUSH` on the screen |
| 1:45-1:53 | `PRESS_RELEASE_DESK` -> `DC_MALL` | The release: "senior levels of the US government"; no national security risk | none (document + landmark) | `PAPER_HIGHLIGHT`, `GREEN_CHECK`, sign `NO NATIONAL SECURITY RISK` | `TOP_DOWN` on paper, `PULL_OUT` to Washington |
| 1:53-1:57 | `TRADING_FLOOR` | Markets react | `SURF_ON_GPU` on a green candle | `+30%` marquee, chart climbs | `LOW_HERO` surf shot |
| 1:57-2:05 | `TRADING_FLOOR` + `WALL_CLOCK` + `DINER` | Fortune back up to `$146.9B` by `11:00 AM`; `+$34B` before lunch | `ARMS_UP_CHEER`, then a grin in the diner | `CASH_TOWER`, `$146,900,000,000`, `11:00 AM`, `+$34,000,000,000` | `CRANE`, `MATCH_ZOOM` on the clock, `PULL_OUT` |
| 2:05-2:16 | `COINCIDENCE_HALL` | Coincidence, or the most profitable scandal in history? Tell me in the comments | `SMUG_SMIRK`, glasses push | two doors with labels | symmetric wide -> `BASE_PUSH` into the grin, `PUSH_THROUGH` to a green blur |
| 2:16-2:25 | `THRONE_HALL` | Loop back: reports, throne, subscribe | crowned, pressing the pedestal | `SUBSCRIBE_PEDESTAL` -> "SUBSCRIBED" | `PUNCH_IN`, then a final `BASE_PUSH` |

Timeline proportions to preserve if your voiceover length differs: hook `0-5%`, question `~7-20%`, scandal `~20-33%`, money `~33-44%`, pressure `~44-60%`, lesson `~60-78%`, payoff `~78-86%`, open question + loop `~86-100%`.

================================================================
10. PHASE PLAN & APPROVAL GATE
================================================================
Order: `0.A REF_STUDY.md` -> `0.B Script (Section 2) + lint + fact_check + quote_cards` -> `0.C stage_plans.json, scene_breakdown.md, shot_plan.md, shot_cards.json` -> **`0.D STOP for user approval`** -> wait for voiceover -> retime from real audio -> build assets/sets/rig -> camera bake + animatic -> final render + mux -> gates.
  - `stage_plans.json`: per set `setId`, dimensions, `setPieces` (`id, x, y, z, radius, height, facingDeg`), `characters` (`id, x, z, facingDeg, pose, eyeTarget`), `practicalLights`, `foregroundDepthAnchors` (`0.8-2.2 m`), `cameraMarks` (`MASTER, LOW_HERO, CLOSE_FACE, OTS_BEHIND, TOP_DOWN, INSERT`).
  - `shot_cards.json` per shot: `t0,t1,frames, wordRange, text, purpose, setId, cast+pose+faceArc, props/HUD, camera {move, size, az/el start->end, fov start->end, headPct, ease, settleSec, subjects, must_show, key_frame}, transition {CUT|WHIP|PUSH_THROUGH|MATCH_ZOOM}, motionBlurShutter, dofFocus`.
  - At the gate present: `script.txt`, lint table, `fact_check.md`, `quote_cards.json`, cast sheet (stickman spec + face-state grid), set map, full `shot_plan.md`, set-up count and move tally. Ask for approval and **STOP**. Do not build or render before approval AND the voiceover file exists.

================================================================
11. ACCEPTANCE GATES (BUILD-FAILING, print measured values in a PASS/FAIL table)
================================================================
  G1  Format: `1080x1920`, `30 fps`, `h264 High`, `yuv420p`, `>= 8 Mbps`, `+faststart`, `138-150 s` (hard `<= 155.0 s`), `frames = ceil(audio_sec*30)`, both `video.mp4` and unchanged-audio `final.mp4`.
  G2  Script: `380-470` words (max `500`), `>= 10` punches, `>= 4` questions, `>= 12` figures each tied to a HUD prop, `>= 90%` second-person protagonist references, every quote card status logged.
  G3  Cast fidelity: flat toon head + decal face, noodle limbs `0.09-0.13 HW`, ball hands, `3.3-3.8 HH` total, ink `5-7 px`; **zero** photoreal/PBR skin, zero face-decal double outlines; face-state library complete; no narrator lip-sync (talk loops only inside quoted lines, `<= 3`).
  G4  World fidelity: `>= 20` distinct sets from the Set Kit, each with `>= 1024 px` textures, ink on all geometry, `lapVar >= 650`, `<= 17 s` continuous per set, `>= 3` visible practical lights per set, zero void leakage.
  G5  Camera audit (`camera_audit.py` on `out/video.mp4`): zoom-in `36-46%`, zoom-out `6-14%`, still `<= 12%`, lateral `<= 8%`, median flow `0.8-2.0 px/frame`, whip/pop frames `6-13%`, `>= 12` whips, `>= 4` push-throughs, `>= 4` match-zooms, `>= 8` punch-ins, set-up cadence `2.0-3.0 s`, `>= 30%` foreground-occluded shots, 4 elevation bands, ground clearance `>= 0.25 m`, `0` solver/raycast violations.
  G6  Colour/glow: mean luma `0.36-0.46`, sat `0.38-0.47` (ceiling `0.55`), highlights `10-18%`, dark crush `<= 6%`, bloom threshold `0.98-1.08` (never `> 1.15`), DOF + motion blur + haze + vignette verified on logged frames.
  G7  Captions: band `66-74%`, `1-3` words (max `4`), sentence case + punctuation, `emitted === WORDS.length`, no overlap with faces or HUD.
  G8  HUD props: every figure, date, time, quote and document in the script triggers its named HUD prop on the right word frame (`+/- 3 f`); pop-in overshoot `6-8 f`; channel placard `[YOUR CHANNEL NAME]` appears every `3-6 s`.
  G9  Audio hygiene: user audio byte-identical in `final.mp4`, first word frames `1-4`, zero agent-made audio.
  G10 Fact gate: `fact_check.md` complete, no `UNVERIFIED` quote on screen, real people only as stylised caricatures.
  G11 Reference comparison: produce `out/compare_sheet.png` (your frame vs the nearest `ref_frames/` frame for `>= 24` evenly spaced moments), and `ref_conflicts.md`. For each pair list `PASS / NEEDS FIX` on: set identity, palette, character style, camera angle, HUD props, caption placement. Up to `3` fix passes; ship only when `>= 90%` of pairs PASS.
  G12 Collision/contact: `three-mesh-bvh` audit, `0` violations `> 2 cm`, feet flush `+/- 0.5 cm`, grips within `+/- 1 cm` of `ANCHOR_grip_*`.

================================================================
12. DELIVERABLES
================================================================
0. Phase 0: `REF_STUDY.md`, `script.txt`, `script_beats.json`, `quote_cards.json`, `fact_check.md`, lint table, `stage_plans.json`, `scene_breakdown.md`, `shot_plan.md`, `shot_cards.json`.
0b. Post-voiceover: `audio_report.json`, `src/words.json`, `retime_log.md`, `camera_baked.json`, `camera_check.json`, `out/animatic.mp4`.
1. Code: all modules in Section 7.D, the Set Kit (`src/sets/*`), HUD library (`src/props/*`), cast and face-state atlas.
2. Renders: `out/video.mp4`, `out/final.mp4`, `out/sheet.png` (9x3 contact sheet), `out/compare_sheet.png`.
3. Reports: the `G1-G12` PASS/FAIL table with measured values and the tuned-constant table (bloom, haze, DOF, motion blur, FOV, ink width, vignette).
