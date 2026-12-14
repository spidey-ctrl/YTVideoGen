"""Studio command: render one frame of one Shot, to look at an asset or a framing.

    .venv/bin/python -m studio.still shorts/<id> s07 [--at 0.5] [--scale 0.5]

The frame is timed from the Voiceover, so make that first (studio.short --voice). Stills go to
out/<id>/stills and touch nothing a run keeps.
"""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import soundfile

from studio import captions
from studio.config import FPS, OUT_DIR, find_ffmpeg
from studio.render import run_blender_script
from studio.short import SHOT_SCRIPT, Failed, Run, digest, read_json


def burn_text(frame: Path, shot: dict, second: float, folder: Path) -> None:
    """Draw the Shot's on-screen text on the frame, as the full render does, if it is up at that second."""
    up = [(0, 1, lines) for start, end, lines in captions.titles([shot]) if start <= second < end]
    if not up:
        return
    (folder / "text.ass").write_text(captions.ass([], up), encoding="utf-8")
    (folder / "fonts").mkdir(exist_ok=True)
    shutil.copy(captions.FONT_FILE, folder / "fonts")
    subprocess.run([find_ffmpeg(), "-y", "-i", frame.name, "-vf", "ass=text.ass:fontsdir=fonts", "titled.png"],
                   cwd=folder, check=True, capture_output=True)
    (folder / "titled.png").replace(frame)


def planned_shots(short: Path, out: Path, scale: float) -> tuple:
    """(the Run, {Shot id: (Shot, first frame, frames)}), timed from the Voiceover."""
    run = Run(short, out, scale)
    sound = soundfile.info(out / "voiceover.wav")
    run.seconds = sound.frames / sound.samplerate
    words = read_json(out / "words.json")
    return run, {shot["id"]: (shot, start, frames) for shot, start, frames in run.shot_frames(words)}


def still_index(at: float, frames: list) -> int:
    return round(min(1.0, max(0.0, at)) * (len(frames) - 1))


def still_name(shot_id: str, at: float, frames: list) -> str:
    return f"{shot_id}_{still_index(at, frames) + 1:04d}.png"


def still_key(run: Run, shot: dict, start: int, frames: list) -> str:
    """Everything a still of this Shot is made from."""
    text = shot.get("text")
    return digest(run.shot_key(run.job(shot, frames), run.textures()), text, start if text else None)


def stamp_still(target: Path, run: Run, shot: dict, start: int, frames: list) -> None:
    Path(f"{target}.key").write_text(still_key(run, shot, start, frames))


def is_current(target: Path, run: Run, shot: dict, start: int, frames: list) -> bool:
    """Whether the still is there and was made from what the Shot is now."""
    stamp = Path(f"{target}.key")
    return target.is_file() and stamp.is_file() and stamp.read_text() == still_key(run, shot, start, frames)


def render(run: Run, stills: Path, shot_id: str, shot: dict, start: int, frames: list, at: float) -> Path:
    """Render one still into stills, stamped with what it was made from."""
    index = still_index(at, frames)
    job = {**run.job(shot, frames), "only": [index]}
    stills.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        (folder / "job.json").write_text(json.dumps(job), encoding="utf-8")
        _, code = run_blender_script(SHOT_SCRIPT, ["--job", str(folder / "job.json"),
                                                   "--textures", str(run.textures())], log_path=stills / "render.log")
        frame = folder / f"frame_{index + 1:04d}.png"
        if code != 0 or not frame.is_file():
            raise Failed("shots", [f"the still of {shot_id} did not render; see {stills / 'render.log'}"])
        burn_text(frame, shot, (start + index) / FPS, folder)
        target = stills / still_name(shot_id, at, frames)
        shutil.copy(frame, target)
    stamp_still(target, run, shot, start, frames)
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("short", type=Path, help="the Short's folder")
    parser.add_argument("shot", help="the Shot's id")
    parser.add_argument("--at", type=float, default=0.5, help="share of the Shot gone by, 0 to 1")
    parser.add_argument("--out", type=Path, help="default: out/<name>")
    parser.add_argument("--scale", type=float, default=0.5)
    args = parser.parse_args()
    short = args.short.resolve()
    out = (args.out or OUT_DIR / short.name).resolve()
    if not (out / "words.json").is_file() or not (out / "voiceover.wav").is_file():
        print(f"FAIL: no Voiceover in {out}. Make it with python -m studio.short {short} --voice")
        return 1

    try:
        run, planned = planned_shots(short, out, args.scale)
        if args.shot not in planned:
            print(f"FAIL: no Shot {args.shot!r}")
            return 1
        print(render(run, out / "stills", args.shot, *planned[args.shot], args.at))
    except Failed as failure:
        print(failure)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
