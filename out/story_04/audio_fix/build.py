"""Repair the audio of story_04 without re-rendering its picture.

Run from the repo root:  python out/story_04/audio_fix/build.py <video whose picture to keep>
Writes mix.wav, audio.wav and story_04_audio_fixed.mp4 beside this file.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, ".")
import numpy as np
from studio import audio, short
from studio.config import FPS, find_ffmpeg

SOURCE = Path(sys.argv[1])
PREVIEW, OUT = Path("out/story_04/preview"), Path("out/story_04/audio_fix")

run = short.Run(Path("shorts/story_04"), PREVIEW, 1.0)
run.seconds = json.loads(Path("shorts/story_04/state.json").read_text(encoding="utf-8"))["stages"]["voiceover"]["seconds"]
at, spans = 0.0, []
for shot, _, frames in run.shot_frames(json.loads((PREVIEW / "words.json").read_text(encoding="utf-8"))):
    spans.append((shot["id"], at, at + len(frames) / FPS))
    at += len(frames) / FPS
cues = {**json.loads(Path("shorts/story_04/sound.json").read_text(encoding="utf-8")), "length_s": at}

# The music's two sides are detuned, so it swells and fades on a mono speaker: use one side for both.
stereo_bed = audio._music_bed
audio._music_bed = lambda *args: np.repeat(stereo_bed(*args)[:, :1], 2, axis=1)
audio.mix(PREVIEW / "voiceover.wav", spans, cues, OUT / "mix.wav")

LIMITER = "alimiter=limit=0.79:attack=5:release=50:level=disabled"  # about -2 dBFS, headroom for AAC
NORM = f"{LIMITER},loudnorm=I=-14:TP=-2:LRA=11"


def ffmpeg(*args):
    return subprocess.run([find_ffmpeg(), "-y", "-hide_banner", "-nostats", *map(str, args)],
                          check=True, capture_output=True, text=True).stderr


log = ffmpeg("-i", OUT / "mix.wav", "-af", NORM + ":print_format=json", "-f", "null", "-")
found = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', log, re.S).group(0))
second = (f"{NORM}:measured_I={found['input_i']}:measured_TP={found['input_tp']}:measured_LRA={found['input_lra']}"
          f":measured_thresh={found['input_thresh']}:offset={found['target_offset']}:linear=true,{LIMITER}")
ffmpeg("-i", OUT / "mix.wav", "-af", second, "-ar", "48000", OUT / "audio.wav")
ffmpeg("-i", SOURCE, "-i", OUT / "audio.wav", "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-af", "apad",
       "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT / "story_04_audio_fixed.mp4")
