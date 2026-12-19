"""Studio command: turn a Short's script and Shot list into a voiced, captioned video.

    .venv/bin/python -m studio.short shorts/one_beat            make whatever is missing
    .venv/bin/python -m studio.short shorts/one_beat --voice    only the Voiceover and word times
    .venv/bin/python -m studio.short shorts/one_beat --status   say what happens next
    .venv/bin/python -m studio.short shorts/one_beat --plan     list what a run would remake
    .venv/bin/python -m studio.short shorts/one_beat --versions list the earlier versions
    .venv/bin/python -m studio.short shorts/one_beat --restore 1

The Short's folder holds script.json, shots.json and state.json. Each line and Shot is made
as its own file, stamped with a hash of what it was made from, and kept while that matches.
For a Revision, edit the script, the Shot list or an asset, then --plan and run.
"""

import argparse
import hashlib
import io
import json
import math
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import soundfile

from studio import art, captions, check, gemini_tts, library, soundtrack, versions, voice_master
from studio.config import (CHARACTER_VOICES, FPS, HEIGHT, NARRATOR_VOICE, OUT_DIR, PACE_MAX, PACE_MIN,
                           REPO_ROOT, VOICE_SPEED, WIDTH, find_ffmpeg)
from studio.render import encode_frames_to_mp4, run_blender_script
from studio.script import approval_stop, is_test

STAGES = ("voiceover", "shots", "captions", "video")
STUDIO = REPO_ROOT / "studio"
SHOT_SCRIPT = STUDIO / "blender" / "shot.py"
# A change to any of these changes every Shot. Each asset's own code and drawings are added per Shot.
SHARED_SOURCES = [SHOT_SCRIPT, STUDIO / "blender" / "common.py", STUDIO / "render.py"]
# A change to any of these means a made Short is out of date.
ALL_SOURCES = [STUDIO / f"{name}.py" for name in
               ("art", "render", "short", "library", "tts", "gemini_tts", "voice_master", "captions", "config", "soundtrack")] \
    + sorted(path for path in (STUDIO / "blender").glob("*.py") if path.name != "look_test.py") \
    + sorted((STUDIO / "drawings").glob("*.py")) \
    + [library.INDEX, captions.FONT_FILE]
FACE_HOLD_FRAMES, BLINK_FRAMES = 36, range(20, 23)  # a new face every 1.2 s, with a blink
MOUTH_CYCLE_FRAMES, MOUTH_OPEN_FRAMES = 5, 3
PACE_AIM = (PACE_MIN + PACE_MAX) / 2
PACE_TRIES = RENDER_TRIES = 3  # the first go and two retries
SPEED_SCALE_LIMITS = (0.8, 1.25)  # further from a voice's own speed it stops sounding natural


def animatic_version(short: Path) -> str:
    """Identifies this exact script and Shot list, which is what an animatic shows."""
    return digest(read_json(short / "script.json"), read_json(short / "shots.json"))


def animatic_stop(short: Path, out: Path) -> str:
    """Approval Stop 2: why the first full-size render may not start yet, or nothing if it may.

    Once a full-size version has been made, later Revisions go straight to the full render.
    """
    approval = short / "animatic_approval.json"
    approved = approval.is_file() and read_json(approval).get("version") == animatic_version(short)
    if is_test(short) or approved or (out / "made" / "state.json").is_file():
        return ""
    return (f"Approval Stop 2: the human has not approved the animatic. Make it with "
            f"python -m studio.short {short} --scale 0.35, show them, and wait")


def approve_animatic(short: Path, full_out: Path, words: str) -> str:
    """Record the human's approval of the animatic made from the current script and Shot list.

    Returns why not, or nothing if it was recorded.
    """
    made = full_out / "preview" / "made"
    shown = all((made / name).is_file() and (made / name).read_bytes() == (short / name).read_bytes()
                for name in ("script.json", "shots.json")) and (made / "state.json").is_file()
    if not shown:
        return "There is no animatic of this script and Shot list to approve. Make it with --scale 0.35"
    replace_file(short / "animatic_approval.json",
                 json.dumps({"version": animatic_version(short), "words": words}, indent=1).encode())
    return ""


class Failed(Exception):
    """A check did not pass; the run stops here."""

    def __init__(self, stage: str, problems: list):
        super().__init__(f"FAIL {stage}: " + "; ".join(problems))
        self.stage, self.problems = stage, problems


def digest(*parts) -> str:
    sha = hashlib.sha256()
    for part in parts:
        sha.update(part if isinstance(part, bytes) else json.dumps(part, sort_keys=True).encode())
    return sha.hexdigest()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def replace_file(path: Path, data: bytes) -> None:
    """Write a whole file or none of it, so an interruption never leaves half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    part.write_bytes(data)
    os.replace(part, path)


def stamped(path: Path, key: str) -> bool:
    return path.is_file() and path.read_text() == key


def frame_at(seconds: float) -> int:
    """The nearest frame. Halves round up, so that moving by whole frames moves every result alike."""
    return math.floor(seconds * FPS + 0.5 + 1e-6)


def frames_within(word: dict) -> range:
    """The frames shown while a word is being spoken."""
    return range(math.ceil(word["start"] * FPS - 1e-6), math.floor(word["end"] * FPS + 1e-6) + 1)


def timeline(spoken: list, lines: list) -> tuple:
    """The whole Voiceover from its lines, with each word labelled by line and speaker."""
    from studio import tts

    whole = tts.join(spoken, align=tts.SAMPLE_RATE // FPS)
    labels = [line for line, speech in zip(lines, spoken) for _ in speech.words]
    words = [{**w, "line": line["id"], "speaker": line["speaker"]}
             for w, line in zip(whole.words, labels, strict=True)]
    return whole, words


class Run:
    def __init__(self, short: Path, out: Path, scale: float, engine: str = "gemini",
                 force: bool = False, only_line: str = None):
        self.short, self.out, self.scale = short, out, scale
        self.engine, self.force, self.only_line = engine, force, only_line
        self.name = short.name
        self.script = read_json(short / "script.json")
        shots = short / "shots.json"  # the Voiceover is made before there is one
        self.shots = read_json(shots) if shots.is_file() else {"shots": []}
        self.made = []
        self.stage = STAGES[0]
        for kind, entries in (("line", self.script["lines"]), ("Shot", self.shots["shots"])):
            ids = [entry["id"] for entry in entries]
            if len(set(ids)) != len(ids):
                raise SystemExit(f"FAIL: two {kind}s have the same id")
        previous = short / "state.json"
        # The speed adjustment is kept, so that editing one line does not re-speak the others.
        speed_scale = read_json(previous).get("speed_scale", 1.0) if previous.is_file() else 1.0
        self.state = {"short": self.name, "inputs": self.inputs(), "out": str(out), "speed_scale": speed_scale,
                      "stages": {}, "outputs": [], "next_step": "run"}

    def inputs(self) -> str:
        parts = [self.script, self.shots, self.scale, self.engine,
                 *[path.read_bytes() for path in ALL_SOURCES]]
        tts_script = self.short / "tts_script.json"
        if tts_script.is_file():
            parts.append(tts_script.read_bytes())
        return digest(*parts)

    # Files

    def write(self, name: str, data: bytes) -> None:
        """Write a file unless it already holds exactly this."""
        path = self.out / name
        if path.is_file() and path.read_bytes() == data:
            return
        replace_file(path, data)
        self.made.append(name)

    def current(self, name: str, key: str) -> bool:
        return (self.out / name).is_file() and stamped(self.out / f"{name}.key", key)

    def unstamp(self, name: str) -> None:
        """Before remaking a file, so that an interruption cannot leave it looking current."""
        (self.out / f"{name}.key").unlink(missing_ok=True)

    def stamp(self, name: str, key: str) -> None:
        path = self.out / f"{name}.key"
        if not stamped(path, key):
            replace_file(path, key.encode())

    def save_state(self) -> None:
        replace_file(self.short / "state.json", json.dumps(self.state, indent=2).encode())

    def verdict(self, stage: str, problems: list, **facts) -> None:
        """Record a stage's result, and stop the run if it failed."""
        self.state["stages"][stage] = {"verdict": "FAIL" if problems else "PASS", **facts}
        if problems:
            self.state["stages"][stage]["problems"] = problems
            self.state["next_step"] = f"fix {stage}"
        self.save_state()
        if problems:
            raise Failed(stage, problems)

    def record_failure(self, stage: str, problems: list) -> None:
        self.state["stages"][stage] = {"verdict": "FAIL", "problems": problems}
        self.state["next_step"] = f"fix {stage}"
        self.save_state()

    # Stages

    def voice_of(self, speaker: str) -> str:
        if speaker == "narrator":
            return NARRATOR_VOICE
        voice = self.script.get("cast", {}).get(speaker)
        if voice not in CHARACTER_VOICES:
            raise Failed("voiceover", [f"cast {speaker!r} with one of {', '.join(CHARACTER_VOICES)}"])
        return voice

    def gemini_key(self) -> str:
        tts_script = self.short / "tts_script.json"
        return digest(self.script, tts_script.read_bytes() if tts_script.is_file() else None,
                      (STUDIO / "gemini_tts.py").read_bytes(), "gemini")

    def voiceover_gemini(self) -> list:
        """Voiceover through Google AI Studio; the master goes to shorts/<id>/vo_master.wav."""
        key = self.gemini_key()
        words_path = self.out / "words.json"
        re_roll = self.force or self.only_line is not None
        if not re_roll and self.current("voiceover.wav", key) and words_path.is_file():
            words = read_json(words_path)
            seconds = gemini_tts.duration(self.out / "voiceover.wav")
        else:
            self.unstamp("voiceover.wav")
            try:
                words, seconds, _ = gemini_tts.make_voiceover(
                    self.short, self.out, force=self.force, only_line=self.only_line)
            except Exception as error:
                raise Failed("voiceover", [f"{type(error).__name__}: {error}"]) from error
        self.seconds = seconds
        pace = len(words) / seconds if seconds else 0.0
        problems = [] if PACE_MIN <= pace <= PACE_MAX else [
            f"{pace:.2f} words per second, outside {PACE_MIN}-{PACE_MAX}; adjust tts_script.json "
            f"pauses/styles. Listen: {self.short / 'vo_master.wav'}"]
        self.state["outputs"] += ["voiceover.wav", "words.json"]
        self.stamp("voiceover.wav", key)
        self.verdict("voiceover", problems, words_per_second=round(pace, 2), seconds=round(seconds, 2))
        return words

    def voiceover(self) -> list:
        """One audio file per line, then the whole Voiceover and the time of every word.

        If the read is outside the spec's pace, every line is spoken again at a corrected speed.
        """
        if self.engine == "gemini":
            return self.voiceover_gemini()
        from studio import tts  # loads the speech model, which --status does not need

        lines = self.script["lines"]
        texts = [line["text"] for line in lines]
        cast = {line["speaker"]: self.voice_of(line["speaker"]) for line in lines}
        if len(set(cast.values())) != len(cast):
            raise Failed("voiceover", ["every speaker needs a different voice"])

        for attempt in range(PACE_TRIES):
            spoken = self.speak_lines(tts, lines, texts, cast)
            whole, words = timeline(spoken, lines)
            pace = tts.words_per_second(whole)
            if PACE_MIN <= pace <= PACE_MAX or attempt == PACE_TRIES - 1:
                break
            low, high = SPEED_SCALE_LIMITS
            wanted = self.state["speed_scale"] * tts.speed_correction(whole, len(lines), PACE_AIM)
            self.state["speed_scale"] = round(min(high, max(low, wanted)), 3)
            print(f"{pace:.2f} words per second: speaking every line again at a corrected speed", flush=True)
            self.save_state()

        with tempfile.TemporaryDirectory() as scratch:
            raw = Path(scratch) / "voiceover_raw.wav"
            raw.write_bytes(_wav(whole.audio, tts.SAMPLE_RATE))
            done = voice_master.master_voice(raw, Path(scratch) / "voiceover.wav")
            self.write("voiceover.wav", done.read_bytes())
        self.write("words.json", json.dumps(words, indent=1).encode())
        self.state["outputs"] += [f"lines/{line['id']}.{kind}" for line in lines for kind in ("wav", "json")]
        self.state["outputs"] += ["voiceover.wav", "words.json"]

        self.seconds = len(whole.audio) / tts.SAMPLE_RATE
        problems = [] if PACE_MIN <= pace <= PACE_MAX else [
            f"{pace:.2f} words per second, outside {PACE_MIN}-{PACE_MAX}; the script needs rewording. "
            f"Listen: {self.out / 'voiceover.wav'}"]
        self.verdict("voiceover", problems, words_per_second=round(pace, 2), seconds=round(self.seconds, 2))
        return words

    def line_key(self, line: dict, voice: str) -> str:
        """A line is spoken again when its own words, voice or speed change, not its neighbours'."""
        return digest(line["text"], voice, VOICE_SPEED[voice] * self.state["speed_scale"],
                      (STUDIO / "tts.py").read_bytes())

    def speak_lines(self, tts, lines: list, texts: list, cast: dict) -> list:
        """Speak each line into its own file, keeping any that is already up to date."""
        spoken = []
        for index, line in enumerate(lines):
            voice = cast[line["speaker"]]
            speed = VOICE_SPEED[voice] * self.state["speed_scale"]
            key = self.line_key(line, voice)
            wav, record = f"lines/{line['id']}.wav", f"lines/{line['id']}.json"
            if not (self.current(wav, key) and (self.out / record).is_file()):
                speech = tts.speak_line(texts, index, voice, speed)
                self.unstamp(wav)
                self.write(wav, _wav(speech.audio, tts.SAMPLE_RATE))
                words = [{"word": w["word"], "start": float(w["start"]), "end": float(w["end"])}
                         for w in speech.words]
                self.write(record, json.dumps({"voice": voice, "words": words}, indent=1).encode())
                self.stamp(wav, key)
            audio, _ = soundfile.read(self.out / wav, dtype="float32")
            spoken.append(tts.Speech(audio, read_json(self.out / record)["words"]))

        return spoken

    def shot_frames(self, words: list) -> list:
        """(Shot, first frame, frames) for each Shot: which face the character wears on every frame."""
        shots = self.shots["shots"]
        starts = []
        for shot in shots:
            line, number = shot["from"]
            of_line = [w for w in words if w["line"] == line]
            if number >= len(of_line):
                raise Failed("shots", [f"{shot['id']} starts at a word that line {line!r} does not have"])
            starts.append(frame_at(of_line[number]["start"]))
        starts[0] = 0
        ends = starts[1:] + [math.ceil(self.seconds * FPS - 1e-6)]
        if any(end <= start for start, end in zip(starts, ends)):
            raise Failed("shots", ["the Shots are not in the order their words are spoken"])

        characters = self.shots.get("characters", {})
        dialogue = [(w, frames_within(w)) for w in words if w["speaker"] != "narrator"]
        planned = []
        for shot, start, end in zip(shots, starts, ends):
            if "place" in shot:
                planned.append((shot, start, self.staged_frames(shot, start, end, dialogue)))
                continue
            on_screen = "craftsman" in self.assets_of(shot) \
                and not (shot.get("hide_character") or shot.get("hands_only"))
            frames = []
            for local, number in enumerate(range(start, end)):
                word, during = next(((w, f) for w, f in dialogue if number in f), (None, None))
                if word and not (on_screen and characters.get(word["speaker"]) == "craftsman"):
                    raise Failed("shots", [f"line {word['line']!r} is spoken in {shot['id']}, "
                                           f"which does not show {word['speaker']!r}"])
                held, beat = divmod(local, FACE_HOLD_FRAMES)
                face = "blink" if beat in BLINK_FRAMES else shot["expressions"][held % len(shot["expressions"])]
                talking = word and (number - during.start) % MOUTH_CYCLE_FRAMES < MOUTH_OPEN_FRAMES
                frames.append({"face": f"{face}_{'open' if talking else 'closed'}"})
            planned.append((shot, start, frames))
        return planned

    def staged_frames(self, shot: dict, start: int, end: int, dialogue: list) -> list:
        """Which face each placed character wears on every frame of a Shot that places its assets."""
        placed = shot["place"]
        unknown = sorted({entry["asset"] for entry in placed} - set(self.assets_of(shot)))
        if unknown:
            raise Failed("shots", [f"{shot['id']} places {', '.join(unknown)}, missing from its assets list"])
        acting = {entry["name"]: entry["expressions"] for entry in placed if entry.get("expressions")}
        characters = self.shots.get("characters", {})
        frames = []
        for local, number in enumerate(range(start, end)):
            word, during = next(((w, f) for w, f in dialogue if number in f), (None, None))
            speaking = characters.get(word["speaker"]) if word else None
            if word and speaking not in acting:
                raise Failed("shots", [f"line {word['line']!r} is spoken in {shot['id']}, "
                                       f"which does not show {word['speaker']!r}"])
            held, beat = divmod(local, FACE_HOLD_FRAMES)
            talking = word and (number - during.start) % MOUTH_CYCLE_FRAMES < MOUTH_OPEN_FRAMES
            faces = {}
            for name, expressions in acting.items():
                face = "blink" if beat in BLINK_FRAMES else expressions[held % len(expressions)]
                faces[name] = f"{face}_{'open' if talking and name == speaking else 'closed'}"
            frames.append({"faces": faces})
        return frames

    def assets_of(self, shot: dict) -> list:
        """A Shot names the assets it shows; without a list it shows all of them."""
        try:
            return library.with_what_they_use(shot.get("assets", list(library.assets())))
        except KeyError as missing:
            raise Failed("shots", [f"{shot['id']} uses {missing}, which is not in the Asset Library"])

    def job(self, shot: dict, frames: list) -> dict:
        """Everything that decides how one Shot looks, apart from code and drawings."""
        return {"shot": {k: v for k, v in shot.items() if k not in ("id", "from", "assets", "text")},
                "assets": self.assets_of(shot), "stage": self.shots.get("stage", {}), "frames": frames,
                "scale": self.scale, "fps": FPS, "resolution": [WIDTH, HEIGHT]}

    def shot_key(self, job: dict, textures: Path) -> str:
        return digest(job, *[path.read_bytes() for path in SHARED_SOURCES],
                      *library.contents(job["assets"], textures))

    def textures_key(self) -> str:
        return digest(*[path.read_bytes() for path in [STUDIO / "art.py", *library.drawing_scripts()]])

    def textures(self, folder: Path = None) -> Path:
        folder = folder or self.out / "textures"
        key = self.textures_key()
        stamp = folder / "key"
        if not stamped(stamp, key):
            stamp.unlink(missing_ok=True)
            art.build_all(folder)
            library.draw(folder)
            stamp.write_text(key)
        return folder

    def render_frames(self, shot: str, folder: Path, wanted: list) -> None:
        """Run Blender until the Shot is complete. A crash gets two retries, which keep the frames made."""
        arguments = ["--job", str(folder / "job.json"), "--textures", str(self.textures())]
        for attempt in range(RENDER_TRIES):
            left = sum(not path.is_file() for path in wanted)
            print(f"Rendering {shot}: {left} of {len(wanted)} frames", flush=True)
            _, code = run_blender_script(SHOT_SCRIPT, arguments, log_path=folder / "render.log")
            if code == 0 and all(path.is_file() for path in wanted) and (folder / "faces.json").is_file():
                return
        self.verdict("shots", [f"{shot} did not render in {RENDER_TRIES} tries; see {folder / 'render.log'}"])

    def render_shots(self, planned: list) -> dict:
        """One video per Shot. Returns each Shot's face boxes, by frame number of the whole video."""
        textures = self.textures()
        faces, self.shot_keys = {}, []
        for shot, start, frames in planned:
            job = self.job(shot, frames)
            key = self.shot_key(job, textures)
            folder = self.out / "shots" / shot["id"]
            video = f"shots/{shot['id']}.mp4"
            wanted = [folder / f"frame_{n:04d}.png" for n in range(1, len(frames) + 1)]
            stamp = folder / "key"
            if not stamped(stamp, key):
                folder.mkdir(parents=True, exist_ok=True)
                for stale in [*folder.glob("*.png"), folder / "faces.json", self.out / video]:
                    stale.unlink(missing_ok=True)
                replace_file(stamp, key.encode())
            self.write(f"shots/{shot['id']}/job.json", json.dumps(job).encode())

            missing = [path for path in wanted if not path.is_file()]
            if missing or not (folder / "faces.json").is_file():
                self.render_frames(shot["id"], folder, wanted)
                self.made += [path.relative_to(self.out).as_posix() for path in missing]

            if missing or not self.current(video, key):
                self.unstamp(video)
                part = self.out / "shots" / f"{shot['id']}.part.mp4"
                encode_frames_to_mp4(str(folder / "frame_%04d.png"), part)
                os.replace(part, self.out / video)
                self.stamp(video, key)
                self.made.append(video)
            self.shot_keys.append(key)
            self.state["outputs"] += [video] + [path.relative_to(self.out).as_posix() for path in wanted]
            faces.update({start + int(n): box for n, box in read_json(folder / "faces.json").items()})
        self.verdict("shots", [], count=len(planned))
        return faces

    def caption_file(self, words: list, planned: list, faces: dict) -> None:
        self.stage = "captions"
        shown = captions.timed(words)
        problems = [f"{text!r} is wider than the frame" for text in captions.too_wide(shown)]
        top, bottom = captions.BAND
        for start, end, text in shown:
            covered = [n for n in range(math.ceil(start * FPS), math.ceil(end * FPS))
                       if any(box[1] < bottom and box[3] > top and box[0] < 1 and box[2] > 0
                              for box in faces.get(n, []))]
            if covered:
                shot, start, _ = [entry for entry in planned if entry[1] <= covered[0]][-1]
                frame = self.out / "shots" / shot["id"] / f"frame_{covered[0] - start + 1:04d}.png"
                problems.append(f"{text!r} covers eyes or mouth at {covered[0] / FPS:.2f}s, see {frame}")
        on_screen = captions.titles([shot for shot, _, _ in planned])
        for start, end, lines in on_screen:
            if not captions.title_fits(lines):
                problems.append(f"on-screen text {' '.join(lines)!r} is wider than the margins allow")
            left, high, right, low = captions.title_box(lines)
            covered = [n for n in range(math.ceil(start * FPS), math.ceil(end * FPS))
                       if any(box[1] < low and box[3] > high and box[0] < right and box[2] > left for box in faces.get(n, []))]
            if covered:
                problems.append(f"on-screen text {' '.join(lines)!r} covers eyes or mouth at {covered[0] / FPS:.2f}s")
        self.write("captions.ass", captions.ass(shown, on_screen).encode())
        self.state["outputs"].append("captions.ass")
        self.verdict("captions", problems, count=len(shown))

    def video_command(self, planned: list, shot_keys: list) -> tuple:
        """The ffmpeg command that joins the Short, and the key of what it would make."""
        import math
        from . import audio, measure
        length = sum(len(frames) for _, _, frames in planned) / FPS
        sound_file = self.short / "sound.json"
        if sound_file.is_file() and "music_sections" in read_json(sound_file):
            acc = 0.0
            spans = []
            for shot, _, frames in planned:
                d = len(frames) / FPS
                spans.append((shot["id"], acc, acc + d))
                acc += d
            sound_cfg = {**read_json(sound_file), "length_s": length}
            mix_key = digest(
                (self.out / "voiceover.wav").read_bytes(),
                sound_file.read_bytes(),
                Path(audio.__file__).read_bytes(),
                [(sid, round(a, 4), round(b, 4)) for sid, a, b in spans],
            )
            mix_path = self.out / "mix.wav"
            key_path = self.out / "mix.key"
            if not (mix_path.is_file() and key_path.is_file() and key_path.read_text(encoding="utf-8") == mix_key):
                audio.mix(self.out / "voiceover.wav", spans, sound_cfg, mix_path)
                key_path.write_text(mix_key, encoding="utf-8")
            audio_name = "mix.wav"
            audio_path = mix_path
        else:
            audio_name = "mix.wav" if (self.out / "mix.wav").is_file() else "voiceover.wav"
            audio_path = self.out / audio_name

        v_lufs = measure.loudness(audio_path) if "music_sections" in (read_json(sound_file) if sound_file.is_file() else {}) else float("nan")
        gain_db = max(-12.0, min(14.0, -14.6 - v_lufs)) if math.isfinite(v_lufs) and v_lufs > -60.0 else 0.0
        command = [find_ffmpeg(), "-y", "-f", "concat", "-safe", "0", "-i", "shots.txt", "-i", audio_name,
                   "-vf", "ass=captions.ass:fontsdir=fonts", "-af", f"volume={gain_db:+.2f}dB,alimiter=limit=0.89,apad", "-t", f"{length:.4f}",
                   "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
                   "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart",
                   f"{self.name}.part.mp4"]
        key = digest(shot_keys, command[1:], (self.out / "captions.ass").read_bytes(),
                     audio_path.read_bytes(), captions.FONT_FILE.read_bytes())
        return command, key

    def mix_audio(self, planned: list) -> None:
        """Music, effects and the final loudness, when the Short has a sound.json."""
        sound_file = self.short / "sound.json"
        if not sound_file.is_file() or "music_sections" in read_json(sound_file):
            return  # no sound, or the older format that video_command mixes itself with studio/audio.py
        self.stage = "audio"
        starts = {shot["id"]: start / FPS for shot, start, _ in planned}
        key = digest(starts, (self.short / "sound.json").read_bytes(), (self.out / "voiceover.wav").read_bytes(),
                     (STUDIO / "soundtrack.py").read_bytes())
        if not self.current("mix.wav", key):
            self.unstamp("mix.wav")
            soundtrack.make_mix(self.short, self.out, starts, self.seconds)
            self.stamp("mix.wav", key)
            self.made.append("mix.wav")
        self.state["outputs"].append("mix.wav")

    def join_video(self, planned: list) -> None:
        """Join the Shots, burn in the captions and add the Voiceover."""
        self.stage = "video"
        video = f"{self.name}.mp4"
        listing = "".join(f"file 'shots/{shot['id']}.mp4'\n" for shot, _, _ in planned)
        self.write("shots.txt", listing.encode())
        self.write(f"fonts/{captions.FONT_FILE.name}", captions.FONT_FILE.read_bytes())
        command, key = self.video_command(planned, self.shot_keys)
        length = sum(len(frames) for _, _, frames in planned) / FPS
        if any(name.startswith("shots/") and name.endswith(".mp4") for name in self.made) \
                or not self.current(video, key):
            self.unstamp(video)
            done = subprocess.run(command, cwd=self.out, capture_output=True, text=True)
            (self.out / "video.log").write_text(done.stderr, encoding="utf-8")
            if done.returncode != 0:
                self.verdict("video", [f"ffmpeg failed; see {self.out / 'video.log'}"])
            os.replace(self.out / f"{self.name}.part.mp4", self.out / video)
            self.stamp(video, key)
            self.made.append(video)
        self.state["outputs"].append(video)
        self.verdict("video", [], seconds=round(length, 2))

    def pending_gemini(self) -> list:
        tts_script = self.short / "tts_script.json"
        words_path = self.out / "words.json"
        current = (tts_script.is_file() and not (self.force or self.only_line is not None)
                   and self.current("voiceover.wav", self.gemini_key()) and words_path.is_file())
        if not current:
            return [("voiceover", "its audio")] \
                + [(f"Shot {shot['id']}", "timed once the new lines are spoken")
                   for shot in self.shots["shots"]] \
                + [("captions", "new lines"), ("video", "new lines")]
        words = read_json(words_path)
        self.seconds = gemini_tts.duration(self.out / "voiceover.wav")
        return self.pending_from_words(words, [], self.shot_frames(words))

    def pending_from_words(self, words: list, stale: list, planned: list) -> list:
        items, keys = [], []
        with tempfile.TemporaryDirectory() as scratch:
            stamp = self.out / "textures" / "key"
            drawn = stamped(stamp, self.textures_key())
            textures = stamp.parent if drawn else self.textures(Path(scratch))
            for shot, start, frames in planned:
                key = self.shot_key(self.job(shot, frames), textures)
                keys.append(key)
                folder = self.out / "shots" / shot["id"]
                numbers = range(start, start + len(frames))
                timed_to = [w["line"] for w in words if w["line"] in stale
                            and set(frames_within(w)) & set(numbers)]
                changed = not stamped(folder / "key", key) or not self.current(f"shots/{shot['id']}.mp4", key) \
                    or not (folder / "faces.json").is_file() \
                    or not all((folder / f"frame_{n:04d}.png").is_file() for n in range(1, len(frames) + 1))
                if timed_to:
                    items.append((f"Shot {shot['id']}", f"timed to line {timed_to[0]}"))
                elif changed:
                    items.append((f"Shot {shot['id']}", "its look or timing changed, or frames are missing"))

        shown = captions.ass(captions.timed(words), captions.titles([shot for shot, _, _ in planned])).encode()
        written = self.out / "captions.ass"
        if stale or not written.is_file() or written.read_bytes() != shown:
            items.append(("captions", "the words or their times changed"))
        if items or not (written.is_file() and (self.out / "voiceover.wav").is_file()) \
                or not self.current(f"{self.name}.mp4", self.video_command(planned, keys)[1]):
            items.append(("video", "joined again from the above"))
        return items

    def pending(self) -> list:
        """(what, why) a run would remake, found without making anything.

        A changed line has not been spoken yet, so every Shot timed to it is listed.
        """
        if self.engine == "gemini":
            return self.pending_gemini()
        from studio import tts

        lines = self.script["lines"]
        items, stale, spoken = [], [], []
        for line in lines:
            voice = self.voice_of(line["speaker"])
            wav, record = self.out / f"lines/{line['id']}.wav", self.out / f"lines/{line['id']}.json"
            if not (self.current(f"lines/{line['id']}.wav", self.line_key(line, voice)) and record.is_file()):
                stale.append(line["id"])
                items.append((f"line {line['id']}", "its audio"))
            if wav.is_file() and record.is_file():
                audio, _ = soundfile.read(wav, dtype="float32")
                spoken.append(tts.Speech(audio, read_json(record)["words"]))

        planned = None
        if len(spoken) == len(lines):
            whole, words = timeline(spoken, lines)
            self.seconds = len(whole.audio) / tts.SAMPLE_RATE
            try:
                planned = self.shot_frames(words)
            except Failed:
                if not stale:
                    raise
        if planned is None:
            items += [(f"Shot {shot['id']}", "timed once the new lines are spoken")
                      for shot in self.shots["shots"]]
            return items + [("captions", "new lines"), ("video", "new lines")]
        return items + self.pending_from_words(words, stale, planned)

    def make(self) -> None:
        self.out.mkdir(parents=True, exist_ok=True)
        items = self.pending()
        print_plan(items)
        record = self.out / "made" / "state.json"
        if items:
            if versions.complete(self.out):
                print(f"Kept the previous version as {versions.keep(self.out, self.name)}")
            record.unlink(missing_ok=True)  # until the run ends, the files are of no one version
        self.save_state()
        words = self.voiceover()
        self.stage = "shots"
        planned = self.shot_frames(words)
        faces = self.render_shots(planned)
        self.caption_file(words, planned, faces)
        self.mix_audio(planned)
        self.join_video(planned)
        self.state["next_step"] = "review"
        self.save_state()
        self.record_what_was_made()

    def record_what_was_made(self) -> None:
        """What this version was made from, so that it can be restored."""
        for file in ("script.json", "shots.json"):
            self.write(f"made/{file}", (self.short / file).read_bytes())
        tts_script = self.short / "tts_script.json"
        if tts_script.is_file():
            self.write("made/tts_script.json", tts_script.read_bytes())
        for path in ALL_SOURCES:
            self.write(f"made/sources/{path.relative_to(REPO_ROOT).as_posix()}", path.read_bytes())
        self.write("made/state.json", json.dumps(self.state, indent=2).encode())

    def next_step(self) -> str:
        """What happens next, from the saved state. A missing file or changed input means run."""
        waiting = approval_stop(self.short) or (animatic_stop(self.short, self.out) if self.scale == 1.0 else "")
        if waiting:
            return waiting
        path = self.short / "state.json"
        if not path.is_file():
            return "run"
        state = read_json(path)
        if state["inputs"] != self.inputs() or state.get("out") != str(self.out):
            return "run (the script, Shot list, Studio code or settings changed since the last run)"
        failed = [f"{name}: {'; '.join(s['problems'])}" for name, s in state["stages"].items()
                  if s["verdict"] == "FAIL"]
        if failed:
            return "fix " + " | ".join(failed)
        done = all(stage in state["stages"] for stage in STAGES)
        if not done or not all((self.out / name).is_file() for name in state["outputs"]):
            return "run"
        return check.next_step(self.short, self.out / f"{self.name}.mp4")


def print_plan(items: list) -> None:
    print("Will remake:" + ("" if items else " nothing"))
    for what, why in items:
        print(f"  {what}: {why}")
    if any(what.startswith("line ") for what, _ in items):
        print(f"If the new audio puts the pace outside {PACE_MIN}-{PACE_MAX} words per second, "
              "every line is spoken again and more Shots may be remade.")
    sys.stdout.flush()


def summary(made: list) -> str:
    """The files a run wrote, with each Shot's frames counted rather than listed."""
    frames, names = {}, []
    for name in made:
        if name.startswith("made/"):
            continue
        if "/frame_" in name:
            folder = name.rsplit("/", 1)[0]
            frames[folder] = frames.get(folder, 0) + 1
        else:
            names.append(name)
    names += [f"{count} frames in {folder}" for folder, count in frames.items()]
    return ", ".join(names) or "nothing"


def _wav(audio: np.ndarray, rate: int) -> bytes:
    buffer = io.BytesIO()
    soundfile.write(buffer, audio, rate, format="WAV", subtype="PCM_16")
    return buffer.getvalue()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("short", type=Path, help="the Short's folder")
    parser.add_argument("--out", type=Path, help="default: out/<name>, or out/<name>/preview at reduced scale")
    parser.add_argument("--scale", type=float, default=1.0, help="render size, for a quick preview")
    parser.add_argument("--approve-animatic", metavar="WORDS",
                        help="the human's words approving the animatic, Approval Stop 2")
    parser.add_argument("--voice", action="store_true", help="only make the Voiceover and word times")
    parser.add_argument("--engine", choices=("gemini", "kokoro"), default="gemini",
                        help="Voiceover engine: Google AI Studio Gemini (default) or --engine kokoro fallback")
    parser.add_argument("--force", action="store_true", help="Gemini --voice: re-roll every line")
    parser.add_argument("--line", metavar="ID", help="Gemini --voice: re-roll only this line id")
    parser.add_argument("--dry-run", action="store_true", help="Gemini --voice: show the plan, call nothing")
    parser.add_argument("--status", action="store_true", help="only say what happens next")
    parser.add_argument("--plan", action="store_true", help="only list what a run would remake")
    parser.add_argument("--versions", action="store_true", help="list the earlier versions")
    parser.add_argument("--restore", type=int, metavar="N", help="put version N back")
    args = parser.parse_args()
    if args.dry_run and not args.voice:
        print("--dry-run is only for --voice")
        return 1
    short = args.short.resolve()
    default_out = OUT_DIR / short.name / ("preview" if args.scale != 1.0 else "")
    out = (args.out or default_out).resolve()

    if args.versions:
        for number in versions.numbers(out):
            kept = versions.folder(out, number)
            script = read_json(kept / "made" / "script.json")
            made = time.strftime("%d %b %H:%M", time.localtime((kept / f"{short.name}.mp4").stat().st_mtime))
            print(f"{number}: made {made}: " + " ".join(line["text"] for line in script["lines"]))
        return 0
    if args.restore is not None:
        changed, edits = versions.restore(short, out, args.restore)
        print(f"Restored version {args.restore}: {out / (short.name + '.mp4')}")
        print(f"The script and Shot list as they were just now are saved in {edits}")
        if changed:
            print("These Studio files have changed since then and were left as they are, so a run would "
                  f"remake from them: {', '.join(changed)}. The old copies are in "
                  f"{versions.folder(out, args.restore) / 'made' / 'sources'}")
        return 0
    if args.approve_animatic:
        full_out = (args.out or OUT_DIR / short.name).resolve()
        problem = approve_animatic(short, full_out, args.approve_animatic) if (short / "shots.json").is_file()             else "There is no Shot list yet"
        print(problem or f"Approved: {args.approve_animatic}")
        return 1 if problem else 0
    # Asked before the Shot list is read: a Story has none until its script is approved.
    waiting = approval_stop(short)
    if not waiting and args.scale == 1.0 and (short / "shots.json").is_file():
        waiting = animatic_stop(short, out)
    to_director = f"give the director the approved script and {out / 'words.json'}; it writes {short / 'shots.json'}"
    no_shots = "" if (short / "shots.json").is_file() else (
        f"Shot list: {to_director}" if (out / "words.json").is_file() else "Shot list: first run with --voice")
    if args.status and (waiting or no_shots):
        print(f"Next: {waiting or no_shots}")
        return 0
    if not args.status:
        # --plan only lists, so it needs nothing but the Shot list.
        refusal = "" if args.plan else check.stop_message(short) or waiting
        refusal = refusal or (f"FAIL: no {no_shots}" if no_shots and not args.voice else "")
        if refusal:
            print(refusal)
            return 1
    if args.voice and args.dry_run:
        if args.engine != "gemini":
            print("--dry-run is only for the Gemini engine")
            return 1
        try:
            gemini_tts.make_voiceover(short, out, force=args.force, only_line=args.line, dry_run=True)
        except (ValueError, RuntimeError) as error:
            print(f"FAIL: {error}")
            return 1
        return 0
    run = Run(short, out, args.scale, engine=args.engine, force=args.force, only_line=args.line)

    if args.voice:
        try:
            out.mkdir(parents=True, exist_ok=True)
            run.voiceover()
        except Failed as failure:
            run.record_failure(failure.stage, failure.problems)
            print(failure)
            return 1
        print(f"Voiceover: {run.seconds:.1f} s, {out / 'voiceover.wav'}")
        print(f"Next: Shot list: {to_director}")
        return 0
    if args.status:
        print(f"Next: {run.next_step()}")
        return 0
    if args.plan:
        try:
            print_plan(run.pending())
        except Failed as failure:
            print(failure)
            return 1
        return 0
    try:
        run.make()
    except Failed as failure:
        run.record_failure(failure.stage, failure.problems)
        print(failure)
        return 1
    except Exception as error:  # a crash is a FAIL too, and has to show in the state
        run.record_failure(run.stage, [f"{type(error).__name__}: {error}"])
        raise
    print(f"Made: {summary(run.made)}")
    print(f"Next: {run.next_step()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
