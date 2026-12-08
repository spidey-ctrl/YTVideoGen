"""Measured checks and the Critic's verdict, checked through the Studio commands.

Videos are generated here, so nothing is rendered or spoken.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from studio import sight

ROOT = Path(__file__).resolve().parent.parent
CHECKS = ["placeholder_text", "text_inside_frame", "hero_object", "shows_what_is_said",
          "captions_clear_of_face", "acting_changes", "contact", "reference_quality"]
SEED = "test-seed"


def make_video(path: Path, seconds: float, moving=True, channels=2, colour="red"):
    picture = "testsrc2=size=1080x1920:rate=30" + (",scroll=horizontal=0.01" if moving else "")
    if not moving:
        picture = f"color=c={colour}:size=1080x1920:rate=30"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", picture, "-f", "lavfi",
         "-i", "sine=frequency=440:sample_rate=48000", "-af", "loudnorm=I=-14:TP=-1", "-t", str(seconds),
         "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac",
         "-ar", "48000", "-ac", str(channels), str(path)], check=True)


def make_short(folder: Path, seconds: float, **video):
    """A Short folder and the outputs the checks read."""
    short, out = folder / "beat", folder / "out"
    short.mkdir(exist_ok=True)
    (out / "shots").mkdir(parents=True, exist_ok=True)
    shots = max(1, int(seconds // 2))
    (short / "script.json").write_text(json.dumps({"hero_object": "the cart", "lines": []}), encoding="utf-8")
    (short / "shots.json").write_text(json.dumps({"shots": [{"id": f"s{n}"} for n in range(shots)]}),
                                      encoding="utf-8")
    for number in range(shots):
        (out / "shots" / f"s{number}").mkdir(exist_ok=True)
        (out / "shots" / f"s{number}" / "job.json").write_text(json.dumps({"frames": [{}] * 60}), encoding="utf-8")
    words = [{"word": "word", "start": i / 3.5, "end": (i + 0.8) / 3.5} for i in range(int(seconds * 3.5))]
    (out / "words.json").write_text(json.dumps(words), encoding="utf-8")
    (out / "made").mkdir(exist_ok=True)  # the copies a run of studio.short leaves
    for name in ("script.json", "shots.json"):
        (out / "made" / name).write_bytes((short / name).read_bytes())
    make_video(out / "beat.mp4", seconds, **video)
    return short, out


def run(module: str, *arguments):
    return subprocess.run([sys.executable, "-m", module, *map(str, arguments)], cwd=ROOT,
                          capture_output=True, text=True, env={**os.environ, "STUDIO_SIGHT_SEED": SEED})


class GoodVideo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.short, cls.out = make_short(Path(cls.temp.name), 62)
        cls.first = run("studio.check", cls.short, "--out", cls.out)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def report(self):
        return json.loads((self.short / "checks.json").read_text(encoding="utf-8"))

    def judge(self, verdict):
        """Write the Critic's verdict file and check again."""
        review = Path(self.report()["review"])
        (review / "verdict.json").write_text(json.dumps(verdict), encoding="utf-8")
        return run("studio.check", self.short, "--out", self.out)

    def good_verdict(self):
        return {"video": self.report()["video"], "probe": sight.content(SEED + "probe"),
                "checks": {name: {"verdict": "PASS", "evidence": "looked at 0.0 s"} for name in CHECKS}}

    def test_1_an_unjudged_video_does_not_pass(self):
        self.assertEqual(self.first.returncode, 1, self.first.stdout + self.first.stderr)
        self.assertIn("Critic has not judged", self.first.stdout)
        measured = {name: check["verdict"] for name, check in self.report()["measured"].items()}
        self.assertEqual(measured, dict.fromkeys(
            ["format", "length", "pace", "loudness", "stereo", "movement", "shot_length"], "PASS"))
        review = Path(self.report()["review"])
        for name in ("request.md", "sheet_01.jpg", "reference_01.jpg", "probe.png"):
            self.assertTrue((review / name).is_file(), name)

    def test_2_a_verdict_file_is_not_enough_by_itself(self):
        good = self.good_verdict()
        blind = {**good, "probe": {**good["probe"], "code": "ZZZZZ"}}
        unexplained = {**good, "checks": {**good["checks"], "contact": {"verdict": "PASS", "evidence": ""}}}
        missing = {**good, "checks": {k: v for k, v in good["checks"].items() if k != "hero_object"}}
        other_video = {**good, "video": "0" * 64}
        for verdict in ({}, blind, unexplained, missing, other_video):
            result = self.judge(verdict)
            self.assertEqual(result.returncode, 1, result.stdout)

    def test_3_a_critic_fail_stops_the_video_and_cannot_be_overwritten(self):
        verdict = self.good_verdict()
        verdict["checks"]["placeholder_text"] = {"verdict": "FAIL", "evidence": "[NAME] on a sign at 4.0 s"}
        for attempt in (verdict, self.good_verdict()):
            result = self.judge(attempt)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("[NAME] on a sign", result.stdout)

    def test_4_passes_when_measured_and_judged_pass(self):
        # A new Hero Object is a new question, so the Critic judges afresh.
        for path in (self.short / "script.json", self.out / "made" / "script.json"):
            path.write_text(json.dumps({"hero_object": "the ship", "lines": []}), encoding="utf-8")
        asked = run("studio.check", self.short, "--out", self.out)
        self.assertIn("Critic has not judged", asked.stdout)
        result = self.judge(self.good_verdict())
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.report()["verdict"], "PASS")
        self.assertEqual(self.report()["failed"], [])

    def test_5_a_video_older_than_its_script_does_not_pass(self):
        (self.short / "script.json").write_text(json.dumps({"hero_object": "x", "lines": []}), encoding="utf-8")
        result = run("studio.check", self.short, "--out", self.out)
        self.assertEqual(result.returncode, 1)
        self.assertIn("not made from the current script.json", result.stdout)


class BadVideo(unittest.TestCase):
    def test_two_retries_then_stop(self):
        with tempfile.TemporaryDirectory() as name:
            for attempt, colour in enumerate(("red", "green", "blue"), 1):
                short, out = make_short(Path(name), 4, moving=False, channels=1, colour=colour)
                result = run("studio.check", short, "--out", out)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                for failed in ("length", "stereo", "movement"):
                    self.assertIn(f"FAIL {failed}", result.stdout)
                # Checking the same video again does not use up a retry.
                run("studio.check", short, "--out", out)
                self.assertEqual("STOP" in result.stdout, attempt == 3, result.stdout)

            shown = list((out / "review").rglob("failed/*.png"))
            self.assertTrue(shown, "no frame shown for the failure")
            refused = run("studio.short", short, "--out", out)
            self.assertEqual(refused.returncode, 1)
            self.assertIn("STOP", refused.stdout)

            resumed = run("studio.check", short, "--out", out, "--human", "try once more")
            self.assertNotIn("STOP", resumed.stdout)


if __name__ == "__main__":
    unittest.main()
