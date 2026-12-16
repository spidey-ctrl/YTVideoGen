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

PACE_MIN, PACE_MAX = 3.3, 3.7  # spec: spoken words per second

# The voices the human chose in ticket 02, each with the speed that reads at about 3.5 words per second.
NARRATOR_VOICE = "am_puck"
CHARACTER_VOICES = ("am_onyx", "am_eric", "af_heart", "af_bella")
VOICE_SPEED = {"am_puck": 1.102, "am_onyx": 1.162, "am_eric": 1.023, "af_heart": 1.178, "af_bella": 1.221}

BLENDER_CANDIDATES = [
    Path("/Applications/Blender.app/Contents/MacOS/Blender"),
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
    keg = Path("/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg")  # macOS: plain brew ffmpeg lacks libass
    if keg.exists():
        return str(keg)
    found = shutil.which("ffmpeg")
    if not found:
        raise FileNotFoundError("ffmpeg not found on PATH")
    return found


def find_ffprobe() -> str:
    """Return the ffprobe executable path."""
    keg = Path("/opt/homebrew/opt/ffmpeg-full/bin/ffprobe")  # macOS: plain brew ffmpeg lacks libass
    if keg.exists():
        return str(keg)
    found = shutil.which("ffprobe")
    if not found:
        raise FileNotFoundError("ffprobe not found on PATH")
    return found
