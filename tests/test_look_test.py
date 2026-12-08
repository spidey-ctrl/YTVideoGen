"""Look test checked through the Studio command only."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent


class LookTestCommand(unittest.TestCase):
    def test_shot_list_meets_ticket(self):
        plan = json.loads((ROOT / "shorts/look_test/shots.json").read_text(encoding="utf-8"))
        shots = plan["shots"]
        self.assertGreaterEqual(len(shots), 4)
        self.assertEqual(shots[0]["frame_start"], 1)
        for a, b in zip(shots, shots[1:]):
            self.assertEqual(b["frame_start"], a["frame_end"] + 1)
        self.assertTrue(8 <= shots[-1]["frame_end"] / plan["fps"] <= 10)

    def test_stills_are_rendered_at_the_requested_scale(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(
                [sys.executable, "-m", "studio.look_test",
                 "--stills", "1,230", "--scale", "0.2", "--out", tmp],
                cwd=ROOT, check=True, capture_output=True, text=True,
            )
            for frame in (1, 230):
                with Image.open(Path(tmp) / "frames" / f"frame_{frame:04d}.png") as image:
                    self.assertEqual(image.size, (216, 384))


if __name__ == "__main__":
    unittest.main()
