"""The Voiceover master chain every engine shares.

    master_voice(source.wav, target.wav) -> Path     48 kHz mono, -14 LUFS, -1.5 dBTP

High-pass at 80 Hz, +3 dB presence at 3 kHz, a quiet pink-noise room tone 18 dB under
the voice and low-passed at 8 kHz, then two passes of ffmpeg's loudnorm (measure, then
correct) to the Shorts target of -14 LUFS, -1.5 dBTP and LRA 7.
"""

import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

from studio.config import find_ffmpeg, find_ffprobe

RATE = 48000
LUFS = -14.0
TRUE_PEAK = -1.5
LRA = 7.0
BED_BELOW_DB = 18.0
HPF_HZ = 80
PRESENCE_HZ = 3000
PRESENCE_DB = 3.0
BED_LOWPASS_HZ = 8000


def _run(command: list, what: str):
    done = subprocess.run(command, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    if done.returncode != 0:
        raise RuntimeError(f"ffmpeg could not {what}: {done.stderr.strip()}")
    return done


def _duration(path: Path) -> float:
    done = _run([find_ffprobe(), "-v", "error", "-show_entries", "format=duration",
                 "-of", "default=nw=1:nk=1", str(path)], "read a duration")
    return float(done.stdout.strip())


def _measure(path: Path) -> dict:
    """The loudnorm first pass: integrated loudness, true peak and what the second pass needs."""
    done = _run([find_ffmpeg(), "-hide_banner", "-nostats", "-i", str(path), "-vn",
                 "-af", f"loudnorm=I={LUFS}:TP={TRUE_PEAK}:LRA={LRA}:print_format=json",
                 "-f", "null", "-"], "measure the loudness")
    blocks = [block for block in re.findall(r"\{[^{}]*\}", done.stderr)
              if '"input_i"' in block]
    if not blocks:
        raise RuntimeError(f"ffmpeg gave no loudness measurement for {path}")
    raw = json.loads(blocks[-1])
    return {key: float(value) for key, value in raw.items() if key != "normalization_type"}


def _presence(source: Path, target: Path) -> None:
    """High-pass the rumble away, then lift the 3 kHz band where speech presence lives."""
    _run([find_ffmpeg(), "-y", "-hide_banner", "-i", str(source), "-af",
          f"highpass=f={HPF_HZ},"
          f"equalizer=f={PRESENCE_HZ}:width_type=q:w=1.0:g={PRESENCE_DB}",
          "-ar", str(RATE), "-ac", "1", "-c:a", "pcm_s16le", str(target)],
         "filter the voice")


def _room_tone(seconds: float, target: Path) -> None:
    """Pink noise, low-passed so it never competes with speech, faded at both ends."""
    fade = (f"afade=t=in:st=0:d=0.4,"
            f"afade=t=out:st={max(seconds - 0.4, 0):.3f}:d=0.4")
    _run([find_ffmpeg(), "-y", "-hide_banner", "-f", "lavfi", "-i",
          f"anoisesrc=color=pink:sample_rate={RATE}:d={seconds:.3f}:amplitude=0.02",
          "-af", f"lowpass=f={BED_LOWPASS_HZ},{fade}", "-ac", "1",
          "-c:a", "pcm_s16le", str(target)], "make the room tone")


def _mix(voice: Path, bed: Path, target: Path) -> None:
    """Set the bed 18 dB under the voice and mix, without amix sharing the gain."""
    gain = _measure(voice)["input_i"] - BED_BELOW_DB - _measure(bed)["input_i"]
    _run([find_ffmpeg(), "-y", "-hide_banner", "-i", str(voice), "-i", str(bed),
          "-filter_complex",
          f"[1:a]volume={gain:.2f}dB[bed];"
          "[0:a][bed]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[mix]",
          "-map", "[mix]", "-ac", "1", "-c:a", "pcm_s16le", str(target)],
         "mix in the room tone")


def _normalise(source: Path, target: Path) -> None:
    """Second pass of loudnorm, applying the measured values to reach -14 LUFS and -1.5 dBTP."""
    found = _measure(source)
    _run([find_ffmpeg(), "-y", "-hide_banner", "-i", str(source), "-af",
          (f"loudnorm=I={LUFS}:TP={TRUE_PEAK}:LRA={LRA}"
           f":measured_I={found['input_i']}:measured_TP={found['input_tp']}"
           f":measured_LRA={found['input_lra']}:measured_thresh={found['input_thresh']}"
           f":offset={found['target_offset']}:linear=false"),
          "-ar", str(RATE), "-ac", "1", "-c:a", "pcm_s16le", str(target)],
         "normalise the voice")


def master_voice(source: Path, target: Path) -> Path:
    """Apply the whole chain to one voice file, writing the master atomically."""
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="voice_master_") as scratch:
        folder = Path(scratch)
        filtered, bed, mixed = folder / "voice_eq.wav", folder / "bed.wav", folder / "mix.wav"
        _presence(source, filtered)
        _room_tone(_duration(source), bed)
        _mix(filtered, bed, mixed)
        part = target.with_name(f"{target.stem}.part{target.suffix}")
        _normalise(mixed, part)
        os.replace(part, target)
    return target
