"""Studio command: the step-by-step way from a Story to an uploaded Short.

    .venv/bin/python -m studio.help                     the whole path, step by step
    .venv/bin/python -m studio.help shorts/<id>         the same, plus what is next for that Short

It only prints. It runs nothing and approves nothing.
"""

import argparse
import subprocess
import sys
from pathlib import Path

from studio.config import REPO_ROOT

PY = ".venv/bin/python -m"

STEPS = f"""\
HOW A SHORT IS MADE
 [you] = a human step    [agent] = a subagent, given exact input and output files
 [script] = a command that runs by itself

 STORY
  1. [agent] writer      three proposals in shorts/<id>/proposals.md. You pick one.
  2. [agent] writer      script.json and claims.json for the one you picked.
  3. [script] {PY} studio.script shorts/<id>
                         checks length, words and sources, and writes request.md.
  4. [agent] critic      reads that request.md, checks every claim, judges the script.
  5. [script] run step 3 again.  PASS -> the script and claim list are shown to you.

 APPROVAL STOP 1 - the script and claims
  6. [you]   {PY} studio.script shorts/<id> --approve "<your words>"
                         (or the green tick in the Studio UI). Changing script.json or
                         claims.json afterwards needs approval again.
  7. [agent] writer      approved script -> tts_script.json (Gemini voices, styles,
                         inline tags, phonetic spellings, pauses of 120-220 ms).

 BUILD
  8. [script] {PY} studio.gemini_tts shorts/<id> --dry-run
                         shows the Gemini plan and calls nothing.
  9. [script] {PY} studio.short shorts/<id> --voice
                         makes the Voiceover and word times (out/<id>/words.json).
                         Gemini by default; add --engine kokoro for the local fallback.
                         GEMINI_API_KEY comes from the environment or local .env.
                         Raw clips cache at shorts/<id>/vo_lines/<line>_raw.wav;
                         --force re-rolls all, --line <id> re-rolls one.
                         The master is shorts/<id>/vo_master.wav.
 10. [agent] director    approved script + words.json -> shot_plan.json (the Shot plan).
                         Each Shot lists its assets, so one asset change remakes only its Shots.
 11. [agent] builder     makes the assets and animation, turns the plan into shots.json.
                         Look at one frame: {PY} studio.still shorts/<id> <shot> --at 0.5

 APPROVAL STOP 2 - the animatic
 12. [script] {PY} studio.short shorts/<id> --scale 0.35
                         a quick low-size render. Show it to the human.
 13. [you]   {PY} studio.short shorts/<id> --approve-animatic "<your words>"

 RENDER AND CHECK
 14. [script] {PY} studio.short shorts/<id>
                         the full render. Voiceover, Shots, captions and video, each saved.
 15. [script] {PY} studio.check shorts/<id>
                         measures the video and writes request.md for the critic.
 16. [agent] critic      judges the rendered frames.
 17. [script] run step 15 again for the verdict.

 APPROVAL STOP 3 - the final Short
 18. [you]   watch it, approve it, upload it. Agents never approve.

 REVISIONS
  - Edit the script, Shot list or an asset, then:
      {PY} studio.short shorts/<id> --plan     what would be remade, show the human
      {PY} studio.short shorts/<id>            remake only that
  - {PY} studio.short shorts/<id> --versions   list earlier versions
  - {PY} studio.short shorts/<id> --restore N  put version N back

 WHERE AM I?
  - {PY} studio.short shorts/<id> --status     what is next for this Short
  - {PY} studio.help shorts/<id>               this page, plus that answer

 RULES THAT STOP A RUN
  - A failed check gets two retries, then it stops and shows you a frame or audio file.
  - A missing file or an unrun check is a FAIL.
  - Silence is not approval. No command an agent runs may write an approval.
  - Only the spec's pass marks count, and only you can change one.

 MORE: AGENTS.md (rules), CONTEXT.md (the words), .scratch/studio/spec.md (the numbers),
       docs/adr/ (decisions already made).
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("short", type=Path, nargs="?", help="a Short's folder, to also show what is next")
    args = parser.parse_args()
    print(STEPS)
    if args.short:
        result = subprocess.run([sys.executable, "-m", "studio.short", str(args.short), "--status"],
                                cwd=REPO_ROOT, capture_output=True, text=True)
        print(f"NEXT FOR {args.short}:")
        print((result.stdout + result.stderr).strip() or "(no answer from --status)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
