"""Voice samples checked through the Studio command only."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import soundfile

ROOT = Path(__file__).resolve().parent.parent

LINES = [
    {"id": "n1", "speaker": "narrator",
     "text": "In 1903, a quiet clerk built a machine that nobody in town believed in."},
    {"id": "d1", "speaker": "man", "text": "It won't work."},
    {"id": "d2", "speaker": "woman", "text": "Why not?"},  # two short lines in a row
    {"id": "n2", "speaker": "narrator", "text": "But his sister & her friend had seen the drawings."},
    {"id": "d3", "speaker": "woman", "text": "Then why is it moving?"},
]
SCRIPT_WORDS = [word for line in LINES for word in line["text"].split()]


def run_voices(tmp: Path, *extra: str) -> subprocess.CompletedProcess:
    script = tmp / "script.json"
    script.write_text(json.dumps({"lines": LINES}), encoding="utf-8")
    return subprocess.run(
        [sys.executable, "-m", "studio.voices", "--script", str(script), "--out", str(tmp),
         "--narrators", "am_michael", "--male", "am_onyx", "--female", "af_heart", *extra],
        cwd=ROOT, capture_output=True, text=True,
    )


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class VoicesCommand(unittest.TestCase):
    def test_samples_come_with_word_timings_at_the_spec_pace(self):
        with tempfile.TemporaryDirectory() as name:
            tmp = Path(name)
            (tmp / "male_old_voice.wav").write_bytes(b"left by an earlier run")
            result = run_voices(tmp)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

            for sample in ("narrator_am_michael", "male_am_onyx", "female_af_heart"):
                info = soundfile.info(tmp / f"{sample}.wav")
                words = read_json(tmp / f"{sample}.json")["words"]
                self.assertEqual([w["word"] for w in words], SCRIPT_WORDS)
                previous_end = 0.0
                for word in words:
                    self.assertGreaterEqual(word["start"], previous_end - 0.001, word)
                    self.assertGreater(word["end"], word["start"], word)
                    previous_end = word["end"]
                self.assertLessEqual(previous_end, info.duration)
                self.assertTrue(3.3 <= len(SCRIPT_WORDS) / info.duration <= 3.7, sample)

            voices = {w["speaker"]: w["voice"] for w in read_json(tmp / "male_am_onyx.json")["words"]}
            self.assertEqual(voices, {"narrator": "am_michael", "man": "am_onyx", "woman": "af_heart"})
            self.assertEqual(read_json(tmp / "report.json")["verdict"], "PASS")
            self.assertFalse((tmp / "male_old_voice.wav").exists())

    def test_pace_is_adjustable(self):
        seconds = {}
        for target in ("3.35", "3.65"):
            with tempfile.TemporaryDirectory() as name:
                result = run_voices(Path(name), "--wps", target)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                seconds[target] = soundfile.info(Path(name) / "narrator_am_michael.wav").duration
        self.assertLess(seconds["3.65"], seconds["3.35"])

    def test_pace_outside_the_spec_is_refused(self):
        with tempfile.TemporaryDirectory() as name:
            result = run_voices(Path(name), "--wps", "5")
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(list(Path(name).glob("*.wav")))


if __name__ == "__main__":
    unittest.main()
