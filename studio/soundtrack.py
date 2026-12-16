"""Music, sound effects and the final mix of a Short, all made here with numpy, so no outside licence applies.

    make_mix(short, out, shot_starts, seconds) -> Path      writes out/mix.wav: stereo, 48 kHz, -14 LUFS

The cues are in <short>/sound.json:
    {"music": {"key": "D", "bpm": 84, "sections": [[start s, "light"|"build"|"calm"|"resolve"], ...]},
     "effects": [{"shot": "s01", "at": 1.1, "kind": "knock", "gain": 1.0}, ...]}
`at` is seconds after the Shot starts. Kinds: knock, click, clap, thud, stamp, clops, snap, creak, snort, pump,
drip, water, hiss, whoosh, clank, crack, rumble, chime. The voice is ducked under by the music and the
mix is brought to the target loudness with two passes of ffmpeg's loudnorm.
"""

import functools
import json
import re
import subprocess
from pathlib import Path

import numpy as np
import soundfile

from studio.config import find_ffmpeg

RATE = 48000
TARGET_LUFS = -14.0
TRUE_PEAK = -1.5
SEMITONE = 2 ** (1 / 12)
NOTE_OFFSETS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def _t(seconds: float) -> np.ndarray:
    return np.arange(int(seconds * RATE)) / RATE


def _env(n: int, attack: float, release: float) -> np.ndarray:
    a, r = max(1, int(attack * RATE)), max(1, int(release * RATE))
    env = np.ones(n)
    env[:a] = np.linspace(0, 1, min(a, n))
    tail = min(r, n)
    env[n - tail:] *= np.linspace(1, 0, tail)
    return env


def _noise(rng, seconds: float) -> np.ndarray:
    return rng.standard_normal(int(seconds * RATE))


def _lowpass(x: np.ndarray, cutoff: float) -> np.ndarray:
    a = np.exp(-2 * np.pi * cutoff / RATE)
    out = np.empty_like(x)
    state = 0.0
    for i, v in enumerate(x):
        state = (1 - a) * v + a * state
        out[i] = state
    return out


def _highpass(x: np.ndarray, cutoff: float) -> np.ndarray:
    return x - _lowpass(x, cutoff)


@functools.lru_cache(maxsize=None)
def _pluck(freq: float, seconds: float, bright: float = 0.5) -> np.ndarray:
    """A plucked string (Karplus-Strong), the lute of the score."""
    n = int(seconds * RATE)
    period = max(2, int(RATE / freq))
    rng = np.random.default_rng(int(freq * 10))
    buffer = (rng.random(period) * 2 - 1) * bright + (1 - bright) * np.sin(np.linspace(0, 2 * np.pi, period))
    out = np.empty(n)
    for i in range(n):
        j = i % period
        out[i] = buffer[j]
        buffer[j] = 0.4985 * (buffer[j] + buffer[(j + 1) % period])
    return out * _env(n, 0.002, 0.05)


def _hz(key: str, semitones: int, octave: int = 3) -> float:
    base = 440.0 * 2 ** ((NOTE_OFFSETS[key] - 9) / 12) * 2 ** (octave - 4)
    return base * SEMITONE ** semitones


# What each section plays: scale degrees of the chord roots (semitones from the key), arpeggio density and level.
SECTIONS = {
    "light":   {"chords": [(0, "m"), (-2, "M"), (-4, "M"), (0, "m")], "step": 0.5, "pad": 0.6, "drum": 0.0, "level": 1.0},
    "build":   {"chords": [(0, "m"), (-4, "M"), (-2, "M"), (-5, "M")], "step": 0.25, "pad": 0.9, "drum": 1.0, "level": 1.2},
    "calm":    {"chords": [(5, "m"), (0, "m"), (-2, "M"), (0, "m")], "step": 1.0, "pad": 1.0, "drum": 0.0, "level": 0.8},
    "resolve": {"chords": [(0, "M"), (5, "M"), (7, "M"), (0, "M")], "step": 0.5, "pad": 1.0, "drum": 0.0, "level": 1.0},
}
CHORD_TONES = {"m": (0, 3, 7), "M": (0, 4, 7)}


def music(cues: dict, seconds: float) -> np.ndarray:
    """A looping lute-and-drone score, section by section. Returns stereo."""
    key, bpm = cues.get("key", "D"), cues.get("bpm", 84)
    beat = 60.0 / bpm
    total = int(seconds * RATE)
    left, right = np.zeros(total + 4 * RATE), np.zeros(total + 4 * RATE)
    sections = cues["sections"] + [[seconds + 1, "end"]]
    rng = np.random.default_rng(7)
    for (start, name), (stop, _) in zip(sections, sections[1:]):
        if name not in SECTIONS:
            continue
        spec = SECTIONS[name]
        bar = 4 * beat
        t, bar_index = start, 0
        while t < min(stop, seconds):
            root, quality = spec["chords"][bar_index % len(spec["chords"])]
            tones = CHORD_TONES[quality]
            length = min(bar, stop - t)
            # Pad: a soft chord under the bar.
            for tone in tones:
                f = _hz(key, root + tone, 2)
                x = _t(length + 0.4)
                pad = np.sin(2 * np.pi * f * x) + 0.4 * np.sin(2 * np.pi * 2 * f * x)
                pad *= 0.05 * spec["pad"] * _env(len(x), 0.6, 0.6)
                i = int(t * RATE)
                left[i:i + len(pad)] += pad * 0.9
                right[i:i + len(pad)] += pad * 1.1
            # Lute arpeggio.
            n_steps = int(length / (spec["step"] * beat))
            for k in range(n_steps):
                tone = tones[k % 3] + (12 if k % 6 >= 3 else 0)
                f = _hz(key, root + tone, 3)
                note = _pluck(f, 1.4) * 0.22 * spec["level"]
                i = int((t + k * spec["step"] * beat) * RATE)
                pan = 0.35 + 0.3 * ((k % 4) / 3)
                end = min(len(left), i + len(note))
                left[i:end] += note[:end - i] * (1 - pan)
                right[i:end] += note[:end - i] * pan
            # Drum: a soft frame-drum pulse on every beat when building tension.
            if spec["drum"]:
                for k in range(int(length / beat)):
                    hit = _lowpass(_noise(rng, 0.18), 220) * np.exp(-_t(0.18) * 22)
                    hit = hit * 0.9 * spec["drum"] * (1.0 if k % 2 == 0 else 0.55)
                    i = int((t + k * beat) * RATE)
                    end = min(len(left), i + len(hit))
                    left[i:end] += hit[:end - i]
                    right[i:end] += hit[:end - i]
            t += bar
            bar_index += 1
    out = np.stack([left[:total], right[:total]], axis=1)
    out *= _env(total, 1.5, 3.0)[:, None]
    return out


def effect(kind: str, seed: int) -> np.ndarray:
    """One sound effect, mono, peaking near 0.5."""
    rng = np.random.default_rng(seed)
    if kind == "knock":
        x = _t(0.18)
        y = np.sin(2 * np.pi * 190 * x) * np.exp(-x * 40) + 0.4 * _lowpass(_noise(rng, 0.18), 1500) * np.exp(-x * 90)
    elif kind == "click":
        x = _t(0.06)
        y = _highpass(_noise(rng, 0.06), 2000) * np.exp(-x * 120) + 0.5 * np.sin(2 * np.pi * 1400 * x) * np.exp(-x * 150)
    elif kind == "clap":
        x = _t(0.25)
        y = _highpass(_noise(rng, 0.25), 600) * np.exp(-x * 30)
    elif kind in ("thud", "stamp"):
        x = _t(0.3)
        f = 70 if kind == "thud" else 95
        y = np.sin(2 * np.pi * f * x * (1 - 0.3 * x)) * np.exp(-x * 18) + 0.3 * _lowpass(_noise(rng, 0.3), 400) * np.exp(-x * 25)
    elif kind == "clops":
        y = np.zeros(int(1.2 * RATE))
        for k, at in enumerate((0.0, 0.17, 0.4, 0.57, 0.8, 0.97)):
            x = _t(0.12)
            hit = (np.sin(2 * np.pi * (260 - 40 * (k % 2)) * x) * np.exp(-x * 55) + 0.3 * _lowpass(_noise(rng, 0.12), 900) * np.exp(-x * 60))
            i = int(at * RATE)
            y[i:i + len(hit)] += hit * (0.8 + 0.2 * (k % 2))
    elif kind == "snap":
        x = _t(0.25)
        y = _highpass(_noise(rng, 0.25), 1200) * np.exp(-x * 60) + 0.6 * np.sin(2 * np.pi * 110 * x) * np.exp(-x * 30)
    elif kind == "creak":
        x = _t(0.9)
        f = 180 + 60 * np.sin(2 * np.pi * 3.0 * x) + 80 * x
        y = _lowpass(np.sin(np.cumsum(2 * np.pi * f / RATE)) + 0.3 * _noise(rng, 0.9), 1800) * _env(len(x), 0.05, 0.3)
    elif kind == "snort":
        x = _t(0.45)
        y = _lowpass(_noise(rng, 0.45), 1100) * np.sin(np.pi * x / 0.45) ** 2 * (1 + 0.5 * np.sin(2 * np.pi * 18 * x))
    elif kind == "pump":
        x = _t(0.5)
        y = np.sin(2 * np.pi * 85 * x) * np.exp(-x * 8) * (np.sin(np.pi * np.minimum(x / 0.25, 1)) ** 2) \
            + 0.5 * _lowpass(_noise(rng, 0.5), 700) * np.sin(np.pi * np.minimum(x / 0.45, 1)) ** 2
    elif kind == "drip":
        x = _t(0.18)
        y = np.sin(2 * np.pi * (900 + 1800 * x * 4) * x) * np.exp(-x * 35)
    elif kind == "water":
        x = _t(0.6)
        y = _highpass(_lowpass(_noise(rng, 0.6), 3500), 500) * np.sin(np.pi * x / 0.6) ** 1.5
    elif kind == "hiss":
        x = _t(0.9)
        y = _highpass(_noise(rng, 0.9), 2500) * np.sin(np.pi * x / 0.9) ** 1.3
    elif kind == "whoosh":
        x = _t(0.7)
        y = _lowpass(_noise(rng, 0.7), 1200) * np.sin(np.pi * x / 0.7) ** 2
        y = _highpass(y, 150)
    elif kind == "clank":
        x = _t(0.5)
        y = sum(np.sin(2 * np.pi * f * x) * np.exp(-x * d) for f, d in ((830, 12), (1370, 16), (2210, 22))) * 0.4
    elif kind == "crack":
        x = _t(0.5)
        y = _highpass(_noise(rng, 0.5), 800) * np.exp(-x * 25) + np.sin(2 * np.pi * 120 * x) * np.exp(-x * 12)
    elif kind == "rumble":
        x = _t(1.0)
        y = _lowpass(_noise(rng, 1.0), 120) * np.sin(np.pi * x) ** 2 * 3
    elif kind == "chime":
        x = _t(1.6)
        y = sum(np.sin(2 * np.pi * f * x) * np.exp(-x * d) for f, d in ((880, 2.5), (1320, 3.2), (1760, 4))) * 0.35
    else:
        raise ValueError(f"unknown sound effect {kind!r}")
    peak = np.max(np.abs(y)) or 1.0
    return y / peak * 0.5


def _ducked_music(voice: np.ndarray, score: np.ndarray) -> np.ndarray:
    """Quieter while someone speaks: follow the voice's loudness, quickly down and slowly back."""
    mono = np.abs(voice if voice.ndim == 1 else voice.mean(axis=1))
    window = int(0.05 * RATE)
    smooth = np.convolve(mono, np.ones(window) / window, mode="same")
    activity = np.clip(smooth / (np.percentile(smooth, 90) + 1e-9), 0, 1)
    rise, fall = np.exp(-1 / (0.05 * RATE)), np.exp(-1 / (0.4 * RATE))
    follow = np.empty_like(activity)
    level = 0.0
    for i, a in enumerate(activity):
        level = a + rise * (level - a) if a > level else a + fall * (level - a)
        follow[i] = level
    gain = 1.0 - 0.7 * follow
    return score * gain[:len(score), None]


def _loudnorm(source: Path, target: Path) -> None:
    """Two passes of ffmpeg's loudnorm: measure, then correct with a straight gain to the target."""
    base = f"loudnorm=I={TARGET_LUFS}:TP={TRUE_PEAK}:LRA=11"
    done = subprocess.run([find_ffmpeg(), "-hide_banner", "-nostats", "-i", str(source), "-af", base + ":print_format=json",
                           "-f", "null", "-"], capture_output=True, text=True, check=True)
    found = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", done.stderr, re.S).group(0))
    second = (f"{base}:measured_I={found['input_i']}:measured_TP={found['input_tp']}:measured_LRA={found['input_lra']}"
              f":measured_thresh={found['input_thresh']}:offset={found['target_offset']}:linear=true")
    subprocess.run([find_ffmpeg(), "-y", "-hide_banner", "-i", str(source), "-af", second, "-ar", str(RATE), str(target)],
                   check=True, capture_output=True, text=True)


def make_mix(short: Path, out: Path, shot_starts: dict, seconds: float) -> Path:
    """Voice, music and effects mixed to out/mix.wav. shot_starts maps a Shot id to its start in seconds."""
    cues = json.loads((short / "sound.json").read_text(encoding="utf-8"))
    voice48 = out / "voiceover_48k.wav"
    subprocess.run([find_ffmpeg(), "-y", "-hide_banner", "-i", str(out / "voiceover.wav"), "-ar", str(RATE), str(voice48)],
                   check=True, capture_output=True, text=True)
    voice, rate = soundfile.read(voice48, always_2d=True)
    voice48.unlink()
    total = int(seconds * RATE) + RATE
    voice = np.pad(voice, ((0, max(0, total - len(voice))), (0, 0)))[:total]
    if voice.shape[1] == 1:
        voice = np.repeat(voice, 2, axis=1)

    score = music(cues["music"], seconds)
    voice_rms = float(np.sqrt(np.mean(voice[voice != 0] ** 2))) if np.any(voice) else 0.1
    score_rms = float(np.sqrt(np.mean(score ** 2))) or 1.0
    score = score * (voice_rms * 0.35 / score_rms)
    score = np.pad(score, ((0, total - len(score)), (0, 0)))
    mix = voice + _ducked_music(voice, score)

    effects_level = voice_rms * 3.0
    for number, cue in enumerate(cues["effects"]):
        at = shot_starts[cue["shot"]] + cue["at"]
        sound = effect(cue["kind"], 100 + number) * effects_level * cue.get("gain", 1.0)
        i = int(at * RATE)
        end = min(total, i + len(sound))
        if i < total:
            mix[i:end, 0] += sound[:end - i]
            mix[i:end, 1] += sound[:end - i]

    mix = np.clip(mix, -0.999, 0.999)
    raw = out / "mix_raw.wav"
    soundfile.write(raw, mix, RATE, subtype="PCM_24")
    target = out / "mix.wav"
    _loudnorm(raw, target)
    raw.unlink()
    return target
