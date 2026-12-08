# Video review: `jellyfish-stickman/out/final.mp4`

Reviewed 8 Dec 2026 against the four videos in `vid ref/`.

## Verdict

**Not at the reference bar. Do not publish this cut.** It is a competent technical render (1080x1920, captions in sync, consistent character), but it is a talking-head slideshow where the references are illustrated stories. The jellyfish, which is the subject, is barely on screen.

| Area | Score /10 | One-line reason |
| :--- | :---: | :--- |
| Hook | 3 | Opens on an unknown name on a throne, with no concrete mystery |
| Script | 3 | Disconnected punch lines; hard to follow what happened to whom |
| Factual accuracy | 4 | Main sources logged, but invented scenes and one conflated timeline |
| Visual storytelling | 2 | Narration says one thing, screen shows a stickman standing |
| Art and sets | 4 | Clean but flat, empty and reused from a business-news template |
| Character acting | 3 | Front-facing, centred, little interaction with anything |
| Camera and transitions | 4 | Constant push-ins on a static subject |
| Captions | 7 | Synced and readable; slightly small and wordier than references |
| Audio | 3 | Voice only, silent gaps, slow pace |

Scores are my judgement, not measurements.

## The five things that matter most

1. **The pipeline copied the wrong reference.** It replicated `ref/jensen_reference.mp4` (145 s, NVIDIA business satire). Your goal folder `vid ref/` holds 61-67 s story videos with a different narration, structure and art direction.
2. **All 12 quality gates pass.** I re-ran `verify_gates.py` on 8 Dec: 12/12 PASS. Several gates only search the source code for a string or check that a file exists.
3. **The story is not shown.** Jellyfish, jar, cyst, polyp and cell reversal are told in captions and signs, not drawn.
4. **The script is built to satisfy counters** (at least 10 punches, 12 numbers, 4 questions), not to be understood.
5. **One agent planned, built and graded its own work.** That is the first thing the multi-agent design must break.

## Files

| File | Use it for |
| :--- | :--- |
| [01-findings.md](01-findings.md) | Every flaw, with timestamp, owning agent and pass/fail check |
| [02-reference-bar.md](02-reference-bar.md) | What `vid ref/` actually does: the target specification |
| [03-pipeline-root-causes.md](03-pipeline-root-causes.md) | Why a single prompt produced these flaws |
| [04-multi-agent-feedback.md](04-multi-agent-feedback.md) | Agent roles, handoffs, build order with Matt Pocock's skills |
| `evidence/` | Contact sheets, side-by-sides, and `measure.py` |

## How this was reviewed, and what it cannot tell you

- Frames sampled every 2 s from your video and every 1.7-1.9 s from the references, plus short close sequences.
- Audio transcribed with Whisper; loudness, pauses, motion and cuts measured with ffmpeg and OpenCV.
- I did **not** watch in real time or listen. Voice delivery, motion smoothness and music quality are not judged. Please add your own notes on those.
- Facts were checked against the project's own `fact_check.md`, not re-researched from primary sources.
- `final.mp4` (7 Dec 00:54) is **older than the source code** (edited 7 Dec 19:55-20:50). `out/spot_grid.png` suggests the placeholder sign and costume were since changed. The composition problems remain in those newer stills.
