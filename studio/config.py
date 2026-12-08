"""Shared Studio configuration and paths."""

from pathlib import Path
import shutil

REPO_ROOT = Path(__file__).resolve().parent.parent
SHORTS_DIR = REPO_ROOT / "shorts"
OUT_DIR = REPO_ROOT / "out"
REFERENCES_DIR = REPO_ROOT / "references"

CART_REFERENCE_VIDEO = (
    REFERENCES_DIR / "vidssave.com How One Cart Stopped an Entire Army 720P.mp4"
)

WIDTH = 1080
HEIGHT = 1920
FPS = 30

BLENDER_CANDIDATES = [
    Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"),
    Path(r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"),
    Path(r"C:\Program Files\Blender Foundation\Blender 5.0\blender.exe"),
]


def find_blender() -> Path:
    """Return the installed Blender executable path."""
    found = shutil.which("blender")
    if found:
        return Path(found)
    for candidate in BLENDER_CANDIDATES:
        if candidate.exists():
            return candidate
    raise FileNotFoundError("Blender executable not found on PATH or standard directories")


def find_ffmpeg() -> str:
    """Return the ffmpeg executable path."""
    found = shutil.which("ffmpeg")
    if not found:
        raise FileNotFoundError("ffmpeg not found on PATH")
    return found


def find_ffprobe() -> str:
    """Return the ffprobe executable path."""
    found = shutil.which("ffprobe")
    if not found:
        raise FileNotFoundError("ffprobe not found on PATH")
    return found
