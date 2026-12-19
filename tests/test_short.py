"""One beat, from script to finished video, checked through the Studio command only."""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SCRIPT = {
    "test": True,  # no Story, so no Approval Stop
    "cast": {"man": "am_onyx"},
    "lines": [
        {"id": "n1", "speaker": "narrator", "text": "The enemy was close, and he was still drilling."},
        {"id": "d1", "speaker": "man", "text": "Just three more holes."},
    ],
}
SCRIPT_WORDS = [word for line in SCRIPT["lines"] for word in line["text"].split()]
WIDE = {"focal_mm": 42.0, "f_stop": 3.5, "cranking": True, "spot": 1, "facing": "side",
        "expressions": ["focused_squint", "effort_grit"],
        "cam": [[-0.56, -2.7, 1.1], [-0.5, -2.35, 1.08]],
        "look": [[-0.06, 0.18, 0.8], [-0.07, 0.2, 0.82]]}
SHOTS = {
    "characters": {"man": "craftsman"},
    "stage": {"craftsman_pos": [-0.42, 0.12, 0.0], "drill_hole_target_world": [0.24, 0.26, 0.78],
              "drill_axis_world": [-0.88, -0.47, 0.0]},
    "shots": [{"id": "s01", "from": ["n1", 0], **WIDE},
              {"id": "s02", "from": ["d1", 0], **WIDE, "facing": "front"}],
}


def make_short(folder: Path, script=SCRIPT, shots=SHOTS) -> Path:
    short = folder / "beat"
    short.mkdir(exist_ok=True)
    (short / "script.json").write_text(json.dumps(script), encoding="utf-8")
    (short / "shots.json").write_text(json.dumps(shots), encoding="utf-8")
    return short


def studio(short: Path, out: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "studio.short", str(short), "--out", str(out), "--scale", "0.15",
         "--engine", "kokoro", *extra],
        cwd=ROOT, capture_output=True, text=True,
    )


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def modified_times(out: Path) -> dict:
    return {p.relative_to(out).as_posix(): p.stat().st_mtime_ns for p in out.rglob("*") if p.is_file() and p.suffix not in (".log", ".key")
            and p.relative_to(out).parts[0] not in ("made", "versions")}


def seconds(stamp: str) -> float:
    hours, minutes, rest = stamp.split(":")
    return int(hours) * 3600 + int(minutes) * 60 + float(rest)


class OneBeat(unittest.TestCase):
    """The tests share one made Short and run in name order."""

    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.short = make_short(Path(cls.temp.name))
        cls.out = Path(cls.temp.name) / "out"
        cls.first = studio(cls.short, cls.out)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def setUp(self):
        self.assertEqual(self.first.returncode, 0, self.first.stdout + self.first.stderr)

    def test_1_each_line_and_shot_is_a_file_and_the_video_is_voiced(self):
        for name in ("lines/n1.wav", "lines/d1.wav", "shots/s01.mp4", "shots/s02.mp4", "beat.mp4"):
            self.assertTrue((self.out / name).is_file(), name)
        self.assertEqual(read_json(self.out / "lines/n1.json")["voice"], "am_puck")
        self.assertEqual(read_json(self.out / "lines/d1.json")["voice"], "am_onyx")
        probe = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,channels",
             "-of", "json", str(self.out / "beat.mp4")], capture_output=True, text=True, check=True)
        streams = {s["codec_type"]: s for s in json.loads(probe.stdout)["streams"]}
        self.assertEqual((streams["video"]["width"], streams["video"]["height"]), (1080, 1920))
        self.assertEqual(streams["audio"]["channels"], 2)

    def test_2_the_mouth_moves_only_during_the_dialogue_line(self):
        words = read_json(self.out / "words.json")
        spoken = [(w["start"], w["end"]) for w in words if w["speaker"] == "man"]
        frames = []
        for shot in ("s01", "s02"):
            frames += read_json(self.out / "shots" / shot / "job.json")["frames"]
        open_at = [number / 30 for number, frame in enumerate(frames) if frame["face"].endswith("_open")]
        self.assertTrue(open_at, "the mouth never opened")
        for t in open_at:
            self.assertTrue(any(start <= t <= end for start, end in spoken), f"mouth open at {t:.2f}s")
        for frame in frames:
            self.assertRegex(frame["face"], r"_(open|closed)$")

    def test_3_captions_match_the_spoken_words_and_times(self):
        words = read_json(self.out / "words.json")
        captions = []
        for line in (self.out / "captions.ass").read_text(encoding="utf-8").splitlines():
            if line.startswith("Dialogue:"):
                fields = line.split(",", 9)
                text = re.sub(r"\{[^}]*\}", "", fields[9])
                captions.append((seconds(fields[1]), seconds(fields[2]), text.split()))
        self.assertEqual([w for _, _, group in captions for w in group], SCRIPT_WORDS)
        index = 0
        for start, end, group in captions:
            self.assertTrue(1 <= len(group) <= 3, group)
            self.assertAlmostEqual(start, words[index]["start"], delta=0.011)
            index += len(group)
            self.assertGreaterEqual(end, words[index - 1]["end"] - 0.011)

    def test_4_running_again_remakes_nothing(self):
        before = modified_times(self.out)
        again = studio(self.short, self.out)
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
        self.assertIn("Made: nothing", again.stdout)
        self.assertEqual(modified_times(self.out), before)

    def test_5_an_interrupted_run_resumes(self):
        before = modified_times(self.out)
        for name in ("shots/s02/frame_0003.png", "shots/s02.mp4", "beat.mp4"):
            (self.out / name).unlink()
        status = studio(self.short, self.out, "--status")
        self.assertIn("Next: run", status.stdout)
        again = studio(self.short, self.out)
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
        after = modified_times(self.out)
        self.assertEqual(set(after), set(before))
        remade = {name for name in after if after[name] != before[name]}
        self.assertEqual(remade, {"shots/s02/frame_0003.png", "shots/s02.mp4", "beat.mp4"})

    def test_6_the_state_says_what_happens_next(self):
        state = read_json(self.short / "state.json")
        self.assertEqual({name: stage["verdict"] for name, stage in state["stages"].items()},
                         {"voiceover": "PASS", "shots": "PASS", "captions": "PASS", "video": "PASS"})
        status = studio(self.short, self.out, "--status")
        self.assertIn("Next: check", status.stdout)
        elsewhere = studio(self.short, self.out / "other", "--status")
        self.assertIn("Next: run", elsewhere.stdout)

    def test_7_a_caption_over_the_face_fails(self):
        # Aiming the camera high drops the character's face to where the captions are.
        low_face = {**SHOTS["shots"][1], "look": [[-0.24, 0.14, 1.55], [-0.31, 0.14, 1.57]],
                    "cam": [[0.1, -2.65, 1.2], [0.0, -2.3, 1.18]], "focal_mm": 50.0}
        make_short(Path(self.temp.name), shots={**SHOTS, "shots": [SHOTS["shots"][0], low_face]})
        result = studio(self.short, self.out)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("covers eyes or mouth", result.stdout)
        self.assertEqual(read_json(self.short / "state.json")["stages"]["captions"]["verdict"], "FAIL")


class FailedChecks(unittest.TestCase):
    def run_failing(self, script=SCRIPT, shots=SHOTS):
        with tempfile.TemporaryDirectory() as name:
            short = make_short(Path(name), script, shots)
            out = Path(name) / "out"
            result = studio(short, out)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertFalse((out / "beat.mp4").exists())
            return result.stdout, read_json(short / "state.json")

    def test_a_pace_that_cannot_be_fixed_stops_before_rendering(self):
        long_words = ["Incomprehensibilities, notwithstanding, internationalization.",
                      "Uncharacteristically, disproportionately, counterrevolutionary."]
        lines = [{**line, "text": text} for line, text in zip(SCRIPT["lines"], long_words)]
        printed, state = self.run_failing(script={**SCRIPT, "lines": lines})
        self.assertIn("words per second", printed)
        self.assertEqual(state["stages"]["voiceover"]["verdict"], "FAIL")
        self.assertNotIn("shots", state["stages"])

    def test_a_dialogue_line_needs_its_speaker_on_screen(self):
        hidden = {**SHOTS, "shots": [SHOTS["shots"][0], {**SHOTS["shots"][1], "hide_character": True}]}
        printed, _ = self.run_failing(shots=hidden)
        self.assertIn("d1", printed)


if __name__ == "__main__":
    unittest.main()
