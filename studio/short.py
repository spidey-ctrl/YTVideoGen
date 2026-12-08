"""Studio command: turn a Short's script and Shot list into a voiced, captioned video.

    .venv/Scripts/python -m studio.short shorts/one_beat            make whatever is missing
    .venv/Scripts/python -m studio.short shorts/one_beat --status   say what happens next

The Short's folder holds script.json, shots.json and state.json. Each line and Shot is made
as its own file, stamped with a hash of what it was made from, and kept while that matches.
"""

import argparse
import hashlib
import io
import json
import math
import os
import subprocess
from pathlib import Path

import numpy as np
import soundfile

from studio import art, captions
from studio.config import (CHARACTER_VOICES, FPS, HEIGHT, NARRATOR_VOICE, OUT_DIR, PACE_MAX, PACE_MIN,
                           REPO_ROOT, VOICE_SPEED, WIDTH, find_ffmpeg)
from studio.render import encode_frames_to_mp4, run_blender_script

STAGES = ("voiceover", "shots", "captions", "video")
STUDIO = REPO_ROOT / "studio"
SHOT_SCRIPT = STUDIO / "blender" / "shot.py"
# A change to any of these changes the picture.
PICTURE_SOURCES = [STUDIO / "art.py", STUDIO / "render.py"] + sorted(
    path for path in (STUDIO / "blender").glob("*.py") if path.name != "look_test.py")
# A change to any of these means a made Short is out of date.
ALL_SOURCES = PICTURE_SOURCES + [STUDIO / f"{name}.py" for name in ("short", "tts", "captions", "config")] \
    + [captions.FONT_FILE]
FACE_HOLD_FRAMES, BLINK_FRAMES = 36, range(20, 23)  # a new face every 1.2 s, with a blink
MOUTH_CYCLE_S, MOUTH_OPEN_S = 0.16, 0.10
PACE_AIM = (PACE_MIN + PACE_MAX) / 2
PACE_TRIES = RENDER_TRIES = 3  # the first go and two retries
SPEED_SCALE_LIMITS = (0.8, 1.25)  # further from a voice's own speed it stops sounding natural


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


class Run:
    def __init__(self, short: Path, out: Path, scale: float):
        self.short, self.out, self.scale = short, out, scale
        self.name = short.name
        self.script = read_json(short / "script.json")
        self.shots = read_json(short / "shots.json")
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
        return digest(self.script, self.shots, self.scale, *[path.read_bytes() for path in ALL_SOURCES])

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
            path.write_text(key)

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

    def voiceover(self) -> list:
        """One audio file per line, then the whole Voiceover and the time of every word.

        If the read is outside the spec's pace, every line is spoken again at a corrected speed.
        """
        from studio import tts  # loads the speech model, which --status does not need

        lines = self.script["lines"]
        texts = [line["text"] for line in lines]
        cast = {line["speaker"]: self.voice_of(line["speaker"]) for line in lines}
        if len(set(cast.values())) != len(cast):
            raise Failed("voiceover", ["every speaker needs a different voice"])

        for attempt in range(PACE_TRIES):
            spoken = self.speak_lines(tts, lines, texts, cast)
            whole = tts.join(spoken)
            pace = tts.words_per_second(whole)
            if PACE_MIN <= pace <= PACE_MAX or attempt == PACE_TRIES - 1:
                break
            low, high = SPEED_SCALE_LIMITS
            wanted = self.state["speed_scale"] * tts.speed_correction(whole, len(lines), PACE_AIM)
            self.state["speed_scale"] = round(min(high, max(low, wanted)), 3)
            self.save_state()

        labels = [line for line, speech in zip(lines, spoken) for _ in speech.words]
        words = [{**w, "line": line["id"], "speaker": line["speaker"]}
                 for w, line in zip(whole.words, labels, strict=True)]
        self.write("voiceover.wav", _wav(whole.audio, tts.SAMPLE_RATE))
        self.write("words.json", json.dumps(words, indent=1).encode())
        self.state["outputs"] += [f"lines/{line['id']}.{kind}" for line in lines for kind in ("wav", "json")]
        self.state["outputs"] += ["voiceover.wav", "words.json"]

        self.seconds = len(whole.audio) / tts.SAMPLE_RATE
        problems = [] if PACE_MIN <= pace <= PACE_MAX else [
            f"{pace:.2f} words per second, outside {PACE_MIN}-{PACE_MAX}; the script needs rewording. "
            f"Listen: {self.out / 'voiceover.wav'}"]
        self.verdict("voiceover", problems, words_per_second=round(pace, 2), seconds=round(self.seconds, 2))
        return words

    def speak_lines(self, tts, lines: list, texts: list, cast: dict) -> list:
        """Speak each line into its own file, keeping any that is already up to date."""
        spoken = []
        for index, line in enumerate(lines):
            voice = cast[line["speaker"]]
            speed = VOICE_SPEED[voice] * self.state["speed_scale"]
            first, last = tts.context(texts, index)
            key = digest(texts[first:last + 1], index - first, voice, speed, (STUDIO / "tts.py").read_bytes())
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

    def plan(self, words: list) -> list:
        """Each Shot's frames: which face the character wears on every one."""
        shots = self.shots["shots"]
        starts = []
        for shot in shots:
            line, number = shot["from"]
            of_line = [w for w in words if w["line"] == line]
            if number >= len(of_line):
                raise Failed("shots", [f"{shot['id']} starts at a word that line {line!r} does not have"])
            starts.append(round(of_line[number]["start"] * FPS))
        starts[0] = 0
        ends = starts[1:] + [math.ceil(self.seconds * FPS)]
        if any(end <= start for start, end in zip(starts, ends)):
            raise Failed("shots", ["the Shots are not in the order their words are spoken"])

        characters = self.shots.get("characters", {})
        dialogue = [w for w in words if w["speaker"] != "narrator"]
        planned = []
        for shot, start, end in zip(shots, starts, ends):
            on_screen = not (shot.get("hide_character") or shot.get("hands_only"))
            frames = []
            for local, number in enumerate(range(start, end)):
                t = number / FPS
                word = next((w for w in dialogue if w["start"] <= t <= w["end"]), None)
                if word and not (on_screen and characters.get(word["speaker"]) == "craftsman"):
                    raise Failed("shots", [f"line {word['line']!r} is spoken in {shot['id']}, "
                                           f"which does not show {word['speaker']!r}"])
                held, beat = divmod(local, FACE_HOLD_FRAMES)
                face = "blink" if beat in BLINK_FRAMES else shot["expressions"][held % len(shot["expressions"])]
                talking = word and (t - word["start"]) % MOUTH_CYCLE_S < MOUTH_OPEN_S
                frames.append({"face": f"{face}_{'open' if talking else 'closed'}"})
            planned.append((shot, start, frames))
        return planned

    def textures(self) -> Path:
        folder = self.out / "textures"
        key = digest((STUDIO / "art.py").read_bytes())
        stamp = folder / "key"
        if not stamped(stamp, key):
            stamp.unlink(missing_ok=True)
            art.build_all(folder)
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
        sources = [path.read_bytes() for path in PICTURE_SOURCES]
        faces, self.shot_keys = {}, []
        for shot, start, frames in planned:
            job = {"shot": {k: v for k, v in shot.items() if k not in ("id", "from")},
                   "stage": self.shots["stage"], "frames": frames, "scale": self.scale,
                   "fps": FPS, "resolution": [WIDTH, HEIGHT]}
            key = digest(job, *sources)
            folder = self.out / "shots" / shot["id"]
            video = f"shots/{shot['id']}.mp4"
            wanted = [folder / f"frame_{n:04d}.png" for n in range(1, len(frames) + 1)]
            stamp = folder / "key"
            if not stamped(stamp, key):
                folder.mkdir(parents=True, exist_ok=True)
                for stale in [*folder.glob("*.png"), folder / "faces.json", self.out / video]:
                    stale.unlink(missing_ok=True)
                stamp.write_text(key)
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
                       if n in faces and faces[n][1] < bottom and faces[n][3] > top
                       and faces[n][0] < 1 and faces[n][2] > 0]
            if covered:
                shot, start, _ = [entry for entry in planned if entry[1] <= covered[0]][-1]
                frame = self.out / "shots" / shot["id"] / f"frame_{covered[0] - start + 1:04d}.png"
                problems.append(f"{text!r} covers eyes or mouth at {covered[0] / FPS:.2f}s, see {frame}")
        self.write("captions.ass", captions.ass(shown).encode())
        self.state["outputs"].append("captions.ass")
        self.verdict("captions", problems, count=len(shown))

    def join_video(self, planned: list) -> None:
        """Join the Shots, burn in the captions and add the Voiceover."""
        self.stage = "video"
        video = f"{self.name}.mp4"
        listing = "".join(f"file 'shots/{shot['id']}.mp4'\n" for shot, _, _ in planned)
        self.write("shots.txt", listing.encode())
        self.write(f"fonts/{captions.FONT_FILE.name}", captions.FONT_FILE.read_bytes())
        length = sum(len(frames) for _, _, frames in planned) / FPS
        command = [find_ffmpeg(), "-y", "-f", "concat", "-safe", "0", "-i", "shots.txt", "-i", "voiceover.wav",
                   "-vf", "ass=captions.ass:fontsdir=fonts", "-af", "apad", "-t", f"{length:.4f}",
                   "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
                   "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart",
                   f"{self.name}.part.mp4"]
        key = digest(self.shot_keys, command[1:], (self.out / "captions.ass").read_bytes(),
                     (self.out / "voiceover.wav").read_bytes(), captions.FONT_FILE.read_bytes())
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

    def make(self) -> None:
        self.out.mkdir(parents=True, exist_ok=True)
        self.save_state()
        words = self.voiceover()
        self.stage = "shots"
        planned = self.plan(words)
        faces = self.render_shots(planned)
        self.caption_file(words, planned, faces)
        self.join_video(planned)
        self.state["next_step"] = "review"
        self.save_state()

    def next_step(self) -> str:
        """What happens next, from the saved state. A missing file or changed input means run."""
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
        return f"review {self.out / (self.name + '.mp4')}"


def _wav(audio: np.ndarray, rate: int) -> bytes:
    buffer = io.BytesIO()
    soundfile.write(buffer, audio, rate, format="WAV", subtype="PCM_16")
    return buffer.getvalue()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("short", type=Path, help="the Short's folder")
    parser.add_argument("--out", type=Path, help="default: out/<name>, or out/<name>/preview at reduced scale")
    parser.add_argument("--scale", type=float, default=1.0, help="render size, for a quick preview")
    parser.add_argument("--status", action="store_true", help="only say what happens next")
    args = parser.parse_args()
    short = args.short.resolve()
    default_out = OUT_DIR / short.name / ("preview" if args.scale != 1.0 else "")
    run = Run(short, (args.out or default_out).resolve(), args.scale)

    if args.status:
        print(f"Next: {run.next_step()}")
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
    print(f"Made: {', '.join(run.made) if run.made else 'nothing'}")
    print(f"Next: {run.next_step()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
