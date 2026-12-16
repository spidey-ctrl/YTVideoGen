"""Headless Blender rendering and video encoding runner."""

import subprocess
import sys
import time
from pathlib import Path

from studio.config import FPS, HEIGHT, WIDTH, find_blender, find_ffmpeg


def run_blender_script(
    script_path: Path,
    extra_args: list[str] | None = None,
    log_path: Path | None = None,
) -> tuple[float, int]:
    """Run a Blender Python script headlessly and return (elapsed_seconds, returncode)."""
    blender = find_blender()
    cmd = [str(blender), "-b", "--python-exit-code", "1", "-P", str(script_path)]
    if extra_args:
        cmd.append("--")
        cmd.extend(extra_args)

    t0 = time.perf_counter()
    proc = subprocess.run(cmd, capture_output=True, text=True)
    elapsed = time.perf_counter() - t0

    if log_path is not None:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text(
            f"CMD: {' '.join(cmd)}\nRETURN: {proc.returncode}\n"
            f"ELAPSED_SEC: {elapsed:.2f}\n\n--- STDOUT ---\n{proc.stdout}\n"
            f"\n--- STDERR ---\n{proc.stderr}\n",
            encoding="utf-8",
        )
    if proc.returncode != 0:
        print(proc.stdout[-1500:], file=sys.stderr)
        print(proc.stderr[-1500:], file=sys.stderr)
    return elapsed, proc.returncode


def encode_frames_to_mp4(
    frames_pattern: str,
    output_mp4: Path,
    fps: int = FPS,
    crf: int = 16,
) -> None:
    """Encode a rendered PNG sequence into an H.264 MP4 video."""
    ffmpeg = find_ffmpeg()
    output_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg,
        "-y",
        "-framerate",
        str(fps),
        "-i",
        frames_pattern,
        "-vf",
        f"scale={WIDTH}:{HEIGHT}:flags=lanczos",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        str(crf),
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(output_mp4),
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
