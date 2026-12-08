"""Measure a rendered video (the output only, never the source) against the spec's pass marks.

Started from VideoReview/evidence/measure.py. The pass marks are the spec's; only the human may
change one.
"""

import json
import re
import subprocess
from pathlib import Path

import cv2
import numpy as np

from studio.config import FPS, HEIGHT, PACE_MAX, PACE_MIN, WIDTH, find_ffmpeg, find_ffprobe

LENGTH_MIN_S, LENGTH_MAX_S = 60.0, 75.0
LOUDNESS_LUFS = -14.0
LOUDNESS_TOLERANCE = 1.0  # the spec names no tolerance; this is the usual one for EBU R128
NEAR_STILL_MAX_PCT = 5.0
SHOT_MIN_S, SHOT_MAX_S = 1.5, 2.5


def probe(video: Path) -> dict:
    done = subprocess.run([find_ffprobe(), "-v", "error", "-show_entries",
                           "format=duration:stream=codec_type,width,height,avg_frame_rate,channels,duration",
                           "-of", "json", str(video)], capture_output=True, text=True, check=True)
    data = json.loads(done.stdout)
    streams = {stream["codec_type"]: stream for stream in data["streams"]}
    seconds = float(data["format"]["duration"])
    # The sound can run on after the last frame.
    picture = float(streams.get("video", {}).get("duration", seconds))
    return {"seconds": seconds, "picture_seconds": min(seconds, picture), "video": streams.get("video", {}),
            "audio": streams.get("audio", {})}


def loudness(video: Path) -> float:
    done = subprocess.run([find_ffmpeg(), "-nostats", "-i", str(video), "-vn", "-af", "ebur128",
                           "-f", "null", "-"], capture_output=True, text=True, check=True)
    values = re.findall(r"I:\s+(-?[\d.]+) LUFS", done.stderr)
    if not values:
        raise RuntimeError("ffmpeg reported no loudness")
    return float(values[-1])


def near_still_pct(video: Path) -> float:
    """The share of frames that barely differ from the one before, ignoring the caption rows."""
    capture = cv2.VideoCapture(str(video))
    previous, changes = None, []
    while True:
        ok, frame = capture.read()
        if not ok:
            break
        gray = cv2.cvtColor(cv2.resize(frame, (180, 320)), cv2.COLOR_BGR2GRAY).astype(np.float32)
        gray = np.delete(gray, np.s_[200:250], 0)  # captions: a new word is not movement
        if previous is not None:
            changes.append(float(np.abs(gray - previous).mean()))
        previous = gray
    if not changes:
        raise RuntimeError(f"no frames could be read from {video}")
    return float((np.array(changes) < 1.0).mean() * 100)


def transcribe(video: Path) -> list:
    """The spoken words of a video whose script we do not have, with their times."""
    from faster_whisper import WhisperModel

    raw = subprocess.run([find_ffmpeg(), "-v", "error", "-i", str(video), "-ac", "1", "-ar", "16000",
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    model = WhisperModel("small.en", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(np.frombuffer(raw, np.float32).copy(), word_timestamps=True)
    return [{"word": w.word.strip(), "start": w.start, "end": w.end} for s in segments for w in s.words]


def _check(passed: bool, found: str, wanted: str) -> dict:
    return {"verdict": "PASS" if passed else "FAIL", "found": found, "wanted": wanted}


def measure(video: Path, words: list, shot_seconds: list = None) -> dict:
    """One result per check. shot_seconds is given for a Short, whose Shot list says where Shots fall."""
    info = probe(video)
    seconds = info["seconds"]
    size = (info["video"].get("width"), info["video"].get("height"))
    rate = info["video"].get("avg_frame_rate")
    pace = len(words) / seconds
    level = loudness(video)
    still = near_still_pct(video)
    results = {
        "format": _check(size == (WIDTH, HEIGHT) and rate == f"{FPS}/1", f"{size[0]}x{size[1]} at {rate}",
                         f"{WIDTH}x{HEIGHT} at {FPS} fps"),
        "length": _check(LENGTH_MIN_S <= seconds <= LENGTH_MAX_S, f"{seconds:.1f} s",
                         f"{LENGTH_MIN_S:.0f}-{LENGTH_MAX_S:.0f} s"),
        "pace": _check(PACE_MIN <= pace <= PACE_MAX, f"{pace:.2f} words/s", f"{PACE_MIN}-{PACE_MAX} words/s"),
        "loudness": _check(abs(level - LOUDNESS_LUFS) <= LOUDNESS_TOLERANCE, f"{level:.1f} LUFS",
                           f"{LOUDNESS_LUFS:.0f} LUFS"),
        "stereo": _check(info["audio"].get("channels") == 2, f"{info['audio'].get('channels')} channels",
                         "stereo"),
        "movement": _check(still < NEAR_STILL_MAX_PCT, f"{still:.1f}% near-still frames",
                           f"under {NEAR_STILL_MAX_PCT:.0f}%"),
    }
    if shot_seconds is not None:
        wrong = [(number, length) for number, length in enumerate(shot_seconds, 1)
                 if not SHOT_MIN_S - 1 / FPS <= length <= SHOT_MAX_S + 1 / FPS]
        found = ", ".join(f"Shot {n} lasts {length:.1f} s" for n, length in wrong[:5]) or "all within range"
        results["shot_length"] = _check(bool(shot_seconds) and not wrong, found,
                                        f"{SHOT_MIN_S}-{SHOT_MAX_S} s each")
    return results
