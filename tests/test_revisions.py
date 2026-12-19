"""Revisions, checked through the Studio command: which files were remade and which were left alone.

The command runs from a copy of the Studio, so that a test can change an asset.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

LINES = [
    {"id": "n1", "speaker": "narrator", "text": "The enemy was close, and he was still drilling."},
    {"id": "d1", "speaker": "man", "text": "Just three more holes."},
]
CAMERA = {"focal_mm": 42.0, "f_stop": 3.5, "cranking": True, "spot": 1, "facing": "side",
          "expressions": ["focused_squint", "effort_grit"],
          "cam": [[-0.56, -2.7, 1.1], [-0.5, -2.35, 1.08]],
          "look": [[-0.06, 0.18, 0.8], [-0.07, 0.2, 0.82]]}
# The first Shot shows no character, the second does.
SHOTS = [{"id": "s01", "from": ["n1", 0], "assets": ["fort_courtyard", "drill_board"], **CAMERA},
         {"id": "s02", "from": ["d1", 0], "assets": ["fort_courtyard", "drill_board", "craftsman"], **CAMERA}]
STAGE = {"craftsman_pos": [-0.42, 0.12, 0.0], "drill_hole_target_world": [0.24, 0.26, 0.78],
         "drill_axis_world": [-0.88, -0.47, 0.0]}


class Revisions(unittest.TestCase):
    """The tests are successive Revisions of one Short and run in name order."""

    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.studio = Path(cls.temp.name) / "copy"
        for folder in ("studio", "assets/fonts"):
            shutil.copytree(ROOT / folder, cls.studio / folder, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(ROOT / "assets/index.json", cls.studio / "assets/index.json")
        cls.short = Path(cls.temp.name) / "beat"
        cls.short.mkdir()
        cls.out = Path(cls.temp.name) / "out"
        cls.lines, cls.shots = [dict(l) for l in LINES], [dict(s) for s in SHOTS]
        cls.write_short()
        cls.first = cls.command()
        video = cls.out / "beat.mp4"
        cls.first_video = video.read_bytes() if video.is_file() else None

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    @classmethod
    def write_short(cls):
        script = {"test": True, "cast": {"man": "am_onyx"}, "lines": cls.lines}
        shots = {"characters": {"man": "craftsman"}, "stage": STAGE, "shots": cls.shots}
        (cls.short / "script.json").write_text(json.dumps(script), encoding="utf-8")
        (cls.short / "shots.json").write_text(json.dumps(shots), encoding="utf-8")

    @classmethod
    def command(cls, *extra):
        return subprocess.run(
            [sys.executable, "-m", "studio.short", str(cls.short), "--out", str(cls.out),
             "--scale", "0.15", "--engine", "kokoro", *extra], cwd=cls.studio, capture_output=True, text=True)

    def setUp(self):
        self.assertEqual(self.first.returncode, 0, self.first.stdout + self.first.stderr)

    def made_files(self):
        """The line audio, Shot videos, captions and video, with the time each was last written."""
        names = ["lines/n1.wav", "lines/d1.wav", "shots/s01.mp4", "shots/s02.mp4", "captions.ass", "beat.mp4"]
        return {name: (self.out / name).stat().st_mtime_ns for name in names}

    def revise(self, expected_plan):
        """List what will be remade without touching anything, then remake; returns what changed."""
        before, state = self.made_files(), (self.short / "state.json").read_text(encoding="utf-8")
        plan = self.command("--plan")
        self.assertEqual(plan.returncode, 0, plan.stdout + plan.stderr)
        listed = {line.split(":")[0].strip() for line in plan.stdout.splitlines() if line.startswith("  ")}
        self.assertEqual(listed, expected_plan, plan.stdout)
        self.assertEqual(self.made_files(), before)
        self.assertEqual((self.short / "state.json").read_text(encoding="utf-8"), state)

        run = self.command()
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertLess(run.stdout.index("Will remake"), run.stdout.index("Made:"))
        after = self.made_files()
        return {name for name in after if after[name] != before[name]}

    def test_1_changing_one_shot_remakes_only_that_shot(self):
        self.shots[1]["focal_mm"] = 48.0
        self.write_short()
        remade = self.revise({"Shot s02", "video"})
        self.assertEqual(remade, {"shots/s02.mp4", "beat.mp4"})

    def test_2_changing_an_asset_remakes_the_shots_that_use_it(self):
        art = self.studio / "studio/art.py"
        text = art.read_text(encoding="utf-8")
        self.assertIn("TUNIC = (24, 122, 122, 255)", text)  # the craftsman's clothes
        art.write_text(text.replace("TUNIC = (24, 122, 122, 255)", "TUNIC = (150, 60, 40, 255)"),
                       encoding="utf-8")
        remade = self.revise({"Shot s02", "video"})
        self.assertEqual(remade, {"shots/s02.mp4", "beat.mp4"})

    def test_3_changing_one_line_remakes_its_audio_captions_and_timed_shots(self):
        self.lines[0]["text"] = "The enemy was very close, and he was still drilling."
        self.write_short()
        remade = self.revise({"line n1", "Shot s01", "captions", "video"})
        self.assertEqual(remade, {"lines/n1.wav", "shots/s01.mp4", "captions.ass", "beat.mp4"})

    def test_4_an_earlier_version_can_be_recovered(self):
        versions = self.command("--versions")
        self.assertIn("1:", versions.stdout, versions.stdout + versions.stderr)
        self.lines[1]["text"] = "An edit that was never made."
        self.write_short()
        restored = self.command("--restore", "1")
        self.assertEqual(restored.returncode, 0, restored.stdout + restored.stderr)
        self.assertEqual((self.out / "beat.mp4").read_bytes(), self.first_video)
        script = json.loads((self.short / "script.json").read_text(encoding="utf-8"))
        self.assertEqual(script["lines"][0]["text"], LINES[0]["text"])
        # The asset was changed after version 1, and the human is told.
        self.assertIn("art.py", restored.stdout)
        # A second restore must not overwrite the edit the first one saved.
        self.assertEqual(self.command("--restore", "2").returncode, 0)
        saved = [path.read_text(encoding="utf-8") for path in (self.out / "versions").glob("before_restore*/script.json")]
        self.assertTrue(any("never made" in text for text in saved))

    def test_5_a_lost_voiceover_file_is_made_again(self):
        (self.out / "voiceover.wav").unlink()
        plan = self.command("--plan")
        self.assertEqual(plan.returncode, 0, plan.stdout + plan.stderr)
        self.assertIn("  video:", plan.stdout)
        run = self.command()
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertTrue((self.out / "voiceover.wav").is_file())


if __name__ == "__main__":
    unittest.main()
