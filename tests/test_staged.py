"""Shots that place assets by name, checked through the Studio commands.

A copy of the Studio is given one tiny asset of its own: a card that stands in for a character.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

BUILD = '''
import common as c
from mathutils import Vector


def build(textures, place):
    x, y, z = place["at"]
    head = c.card(place["name"], 0.5, 0.5, c.image_material("block", textures / "block.png", flat=True),
                  location=(x, y, z))

    def animate(view):
        head.location.x = x + 0.1 * view["p"]
        assert view["face"] in ("calm_open", "calm_closed", "blink_open", "blink_closed"), view["face"]
        return [head.location + Vector((dx, 0, dz)) for dx in (-0.2, 0.2) for dz in (-0.2, 0.2)]

    return animate
'''
DRAW = '''
from PIL import Image


def draw(folder):
    Image.new("RGBA", (64, 64), (200, 60, 40, 255)).save(folder / "block.png")
'''
LINES = [{"id": "n1", "speaker": "narrator", "text": "The enemy was close, and he was still drilling."},
         {"id": "d1", "speaker": "man", "text": "Just three more holes."}]


def shot(name, start, height=1.5):
    return {"id": name, "from": start, "assets": ["block"], "focal_mm": 40.0, "f_stop": 4.0,
            "cam": [[0, -3, 1.2], [0, -2.8, 1.2]], "look": [[0, 0, 1.0], [0, 0, 1.0]],
            "place": [{"asset": "block", "name": "man", "at": [0, 0, height], "expressions": ["calm"]}]}


class Staged(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        folder = Path(self.temp.name)
        self.studio = folder / "copy"
        for name in ("studio", "assets/fonts"):
            shutil.copytree(ROOT / name, self.studio / name, ignore=shutil.ignore_patterns("__pycache__"))
        index = json.loads((ROOT / "assets/index.json").read_text(encoding="utf-8"))
        index["assets"].append({"id": "block", "kind": "character", "source": "studio/blender/block.py",
                                "draw": "studio/drawings/block.py", "textures": ["block.png"],
                                "description": "test card"})
        (self.studio / "assets/index.json").write_text(json.dumps(index), encoding="utf-8")
        (self.studio / "studio/blender/block.py").write_text(BUILD, encoding="utf-8")
        (self.studio / "studio/drawings").mkdir(exist_ok=True)
        (self.studio / "studio/drawings/block.py").write_text(DRAW, encoding="utf-8")
        self.short, self.out = folder / "beat", folder / "out"
        self.short.mkdir()
        (self.short / "script.json").write_text(
            json.dumps({"test": True, "cast": {"man": "am_onyx"}, "lines": LINES}), encoding="utf-8")

    def write_shots(self, shots):
        (self.short / "shots.json").write_text(
            json.dumps({"characters": {"man": "man"}, "shots": shots}), encoding="utf-8")

    def command(self, module="studio.short", *extra):
        engine = ["--engine", "kokoro"] if module == "studio.short" else []
        return subprocess.run(
            [sys.executable, "-m", module, str(self.short), *extra, "--out", str(self.out), "--scale", "0.2",
             *engine],
            cwd=self.studio, capture_output=True, text=True)

    def test_a_placed_asset_is_drawn_rendered_and_kept_clear_of_captions(self):
        self.write_shots([shot("s01", ["n1", 0]), shot("s02", ["d1", 0])])
        made = self.command()
        self.assertEqual(made.returncode, 0, made.stdout + made.stderr)
        self.assertTrue((self.out / "beat.mp4").is_file())

        # Low in the frame, the same face sits where the captions go.
        self.write_shots([shot("s01", ["n1", 0], height=0.6), shot("s02", ["d1", 0])])
        covered = self.command()
        self.assertEqual(covered.returncode, 1, covered.stdout)
        self.assertIn("covers eyes or mouth", covered.stdout)

    def test_the_speaker_of_a_dialogue_line_has_to_be_placed(self):
        silent = {**shot("s02", ["d1", 0]), "place": []}
        self.write_shots([shot("s01", ["n1", 0]), silent])
        refused = self.command()
        self.assertEqual(refused.returncode, 1, refused.stdout + refused.stderr)
        self.assertIn("does not show", refused.stdout)

    def test_one_frame_of_a_shot_can_be_rendered_as_a_still(self):
        self.write_shots([shot("s01", ["n1", 0]), shot("s02", ["d1", 0])])
        voice = self.command("studio.short", "--voice")
        self.assertEqual(voice.returncode, 0, voice.stdout + voice.stderr)
        made = self.command("studio.still", "s02", "--at", "0.5")
        self.assertEqual(made.returncode, 0, made.stdout + made.stderr)
        self.assertEqual(len(list((self.out / "stills").glob("s02_*.png"))), 1)
        self.assertFalse((self.out / "shots").exists())


if __name__ == "__main__":
    unittest.main()
