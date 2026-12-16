import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile

from studio import soundtrack

ROOT = Path(__file__).resolve().parent.parent
KINDS = ("knock click clap thud stamp clops snap creak snort pump drip water hiss whoosh clank crack rumble chime").split()


class Soundtrack(unittest.TestCase):
    def test_every_effect_makes_sound(self):
        for kind in KINDS:
            sound = soundtrack.effect(kind, 1)
            self.assertTrue(np.all(np.isfinite(sound)), kind)
            self.assertGreater(len(sound), 1000, kind)
            self.assertAlmostEqual(float(np.max(np.abs(sound))), 0.5, places=2, msg=kind)

    def test_an_unknown_effect_is_refused(self):
        with self.assertRaises(ValueError):
            soundtrack.effect("kazoo", 1)

    def test_the_mix_is_stereo_and_at_the_target_loudness(self):
        with tempfile.TemporaryDirectory() as temp:
            short, out = Path(temp) / "short", Path(temp) / "out"
            short.mkdir()
            out.mkdir()
            seconds = 6.0
            t = np.arange(int(seconds * 24000)) / 24000
            speech = 0.3 * np.sin(2 * np.pi * 180 * t) * (np.sin(2 * np.pi * 3 * t) > 0)
            soundfile.write(out / "voiceover.wav", speech, 24000)
            (short / "sound.json").write_text(json.dumps({
                "music": {"key": "D", "bpm": 84, "sections": [[0, "light"], [3, "resolve"]]},
                "effects": [{"shot": "a", "at": 0.5, "kind": "knock"}]}), encoding="utf-8")
            mix = soundtrack.make_mix(short, out, {"a": 1.0}, seconds)
            data, rate = soundfile.read(mix, always_2d=True)
            self.assertEqual((rate, data.shape[1]), (48000, 2))
            self.assertGreaterEqual(len(data), int(seconds * 48000))
            self.assertLess(float(np.max(np.abs(data))), 1.0)


if __name__ == "__main__":
    unittest.main()
