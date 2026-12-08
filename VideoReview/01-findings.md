# Findings

Severity: **B** = blocks publishing, **M** = major, **m** = minor. "Owner" is the agent that should catch it (see [04](04-multi-agent-feedback.md)). "Check" is written so it can become an acceptance criterion on a ticket.

## Story and script

| ID | Sev | When | Flaw | Owner | Check |
| :--- | :---: | :--- | :--- | :--- | :--- |
| S1 | B | 0-5 s | Hook is "You are Christian Sommer, king of an immortal empire". The viewer does not know the name and there is no empire. | Writer | First sentence names a concrete odd action and its stakes. A reader with no context can say what the mystery is. |
| S2 | B | whole | Second person points at the scientist while the story is about the jellyfish. "Your stressed jellyfish panics" plays on the human's face (54-57 s), as do the collapse beats (66-79 s). | Writer | For every sentence, the grammatical subject is the thing on screen. |
| S3 | M | 11, 42, 47, 134 s | Filler punches: "Gone.", "Ouch.", "Seriously.", "Before lunch! Unreal." "Gone." has nothing to refer to. | Writer | Delete each short sentence in turn; if nothing is lost, it fails. |
| S4 | M | 88-95 s | Dorm couch, harbour lights and "a glowing sphere sits pulsing" are never explained. | Writer | Every object introduced is paid off or removed. |
| S5 | M | 107-127 s | The mechanism arrives as a term ("transdifferentiation") with no picture or analogy. | Writer, Director | A viewer can explain the mechanism after one watch with sound off for that section. |
| S6 | m | 139-147 s | Two calls to action (comments, subscribe) and a sea-turtle aside after the climax. No reference does this. | Writer | Last line is the payoff. |

## Facts

| ID | Sev | When | Flaw | Owner | Check |
| :--- | :---: | :--- | :--- | :--- | :--- |
| F1 | B | 128-134 s | "0 back to 8 fresh tentacles in 36 hours" merges two stages. The project's own `fact_check.md` says 24-36 h is the change to a **polyp**; 8 tentacles belongs to newly released **young medusae**, which come later. | Fact checker | Each number is checked together with its subject and time span, as one claim. |
| F2 | M | 6-11, 31-41 s | Invented scenes stated as history: leaving the lab with a forgotten jar, a 1988 "lab screen alert", a scoffing advisor. Only the advisor card is marked dramatised. | Fact checker | Every narrated event is VERIFIED or visibly marked as dramatised. |
| F3 | M | 40-42 s | The "DRAMATIZED" label is cropped off frame ("DRAMATIZ"). | QA critic | Disclosure text is fully visible and readable. |
| F4 | m | 120-127 s | "Twice as many DNA repair genes" is a broad headline wording. Verify it against the paper's text. | Fact checker | Quoted wording matches the primary source. |
| F5 | m | n/a | Sources are search-redirect links, which are not durable. | Fact checker | Each source is a DOI or publisher URL. |
| F6 | m | 0-3 s | My transcription heard "Summer" for "Sommer"; `fact_check.md` had already flagged this risk. Please listen. | Audio | Names in a pronunciation list are verified on the voice track. |

## Visual storytelling

| ID | Sev | When | Flaw | Owner | Check |
| :--- | :---: | :--- | :--- | :--- | :--- |
| V1 | B | whole | The subject is barely visible: a crude dome-and-sticks jellyfish at about 48-53 s and a small polyp prop at about 116-120 s. The jar the code places on the bench never appears in the sampled frames of 21-31 s. | Director | The hero object is on screen and identifiable in at least half the shots, including the first and last. |
| V2 | B | 62-79 s | Cell death is shown as a stock chart and a cash tower. 90 tentacles collapsing is never drawn. | Director | Each verb in the narration (sinks, collapses, buds) happens on screen. |
| V3 | B | whole | Sets come from the NVIDIA template (throne, trading floor, boardroom, diner, arcade, game show). They do not belong to this story. | Director | Each set is justified by a sentence in the script. No sea scene exists in a sea story: fails. |
| V4 | M | whole | Same composition repeatedly: one character, centred, facing camera, medium size. See `evidence/ours_*.jpg`. | Director | No more than 2 consecutive shots share framing, subject position and size. |
| V5 | M | 120-127 s | A static paper fills the screen for about 7 s. Chalkboard and signs carry information elsewhere. | Director | No text-only shot longer than 2.5 s. |

## Art, animation and layout

| ID | Sev | When | Flaw | Owner | Check |
| :--- | :---: | :--- | :--- | :--- | :--- |
| A1 | B | 0-4, 16, 48-52, 142-147 s | **`[YOUR CHANNEL NAME]` placeholder is visible in the render.** | QA critic | No bracketed or placeholder text in any frame. |
| A2 | M | 0-4, 32-36, 102-106, 116, 130-132, 138-140 s | Signs are cut off: "RITOPSIS DOHRNII", "NEW SPECIMEN ALER", "BALLAST WATE", "INCIDENCE?", "HUMAN HEA". | QA critic | All on-screen text is inside the frame for its whole readable duration. |
| A3 | M | 52, 88, 108-115 s | Seated poses float with no seat; legs and ball hands cross each other. | Set builder | Every seated character has visible support; no limb overlap at the key frame. |
| A4 | M | 22-31, 134-137 s | Desk or table hides the body, leaving a head floating over a slab. | Director | Character reads as a whole figure, or the crop is a deliberate close-up. |
| A5 | M | 72-79 s | Hand covers an eye and part of the face during reaction beats. | Animator | Face is unobstructed on reaction beats. |
| A6 | M | 110-115 s | Face and pose barely change for about 4 s (`evidence/acting_ours.jpg` against `acting_ref.jpg`). | Animator | A visible pose or expression change at least every 1.5 s. |
| A7 | M | whole | Flat single-colour walls and floors, little depth, no weather or effects, crowds are identical mannequins. | Set builder | Side-by-side with a reference frame, a blind judge cannot rank it clearly lower. |
| A8 | M | whole | Character reads as a 3D mannequin (glossy teardrop torso, tube limbs, bead hair), not the thick-ink illustrated figure of the references (`evidence/side_by_side.jpg`). | Character designer | Approved model sheet before any shot is built. |
| A9 | m | 0-5, 142-147 s | Green glow washes out the character in the opening and closing shots. | QA critic | Character keeps its own colours in every set. |

## Pacing, camera, captions, audio

| ID | Sev | Measured: ours vs references | Flaw | Owner | Check |
| :--- | :---: | :--- | :--- | :--- | :--- |
| P1 | B | 147 s vs 61-67 s | More than twice the length of the target. | Writer | 60-70 s. |
| P2 | M | 2.39 vs 3.33-3.67 words/s; 59 vs 9-15 pauses of 0.25 s or more | Narration drags. | Audio | 3.3-3.7 words/s. |
| P3 | M | frame change 5.1 vs 9.5-12.2; near-still frames 16.6% vs 0.2-4.3% | Less on-screen movement. The project's own audit reports 3.5% still with a different method. | Animator | Near-still under 5% by `measure.py`. |
| P4 | M | 38 vs 0-10 hard cuts detected | References mostly flow between scenes. The detector is colour-based, so treat the count as indicative. | Director | Scene changes are motivated by a prop, move or dissolve. |
| P5 | M | quiet-floor -86 dB vs -29 to -32 dB | Pauses are digital silence. The references have something under the voice throughout (music or effects; I did not listen). | Audio | Music bed and effects present; effects land on actions. |
| P6 | m | -16.5 LUFS mono vs -14 LUFS stereo | Quieter than the references. | Audio | -14 LUFS, stereo. |
| P7 | m | 1-3 words vs mostly 1 (up to 3) | Captions slightly smaller and denser, and often cross the character's neck or face. | Captioner | Match reference size; captions never cover the eyes or mouth. |
