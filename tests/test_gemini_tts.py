"""The Gemini Voiceover path, checked without calling Google's API.

Synthetic WAVs stand in for the API clips, so caching, trimming, pauses, mastering,
the request shape and retry/backoff are all tested offline.
"""

import base64
import contextlib
import io
import json
import math
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import numpy as np
import soundfile

from studio import gemini_tts

ROOT = Path(__file__).resolve().parent.parent
RATE = 24000


def wav_bytes(seconds=0.5, rate=RATE, tone=440.0, silence=0.0):
    """A small 16-bit mono WAV, optionally padded with silence."""
    parts = []
    if silence:
        parts.append(np.zeros(int(rate * silence), dtype=np.float32))
    t = np.arange(int(rate * seconds), dtype=np.float32) / rate
    parts.append(0.2 * np.sin(2 * math.pi * tone * t).astype(np.float32))
    if silence:
        parts.append(np.zeros(int(rate * silence), dtype=np.float32))
    audio = np.concatenate(parts) if len(parts) > 1 else parts[0]
    buffer = io.BytesIO()
    soundfile.write(buffer, audio, rate, format="WAV", subtype="PCM_16")
    return buffer.getvalue()


SCRIPT = {
    "test": True,
    "cast": {"worker": "am_onyx", "foreman": "am_eric"},
    "lines": [
        {"id": "n1", "speaker": "narrator", "text": "The enemy was close, and he was still drilling."},
        {"id": "d1", "speaker": "worker", "text": "Just three more holes."},
        {"id": "d2", "speaker": "foreman", "text": "Turn it corner-first."},
        {"id": "n2", "speaker": "narrator", "text": "It tipped into the shaft."},
    ],
}
TTS = {
    "voices": {"Narrator": "Charon", "Worker": "Puck", "Foreman": "Kore"},
    "lines": [
        {"id": "n1", "speaker": "narrator", "style": "low and tense", "text": "The enemy was close, and he was still drilling.", "pause_after_ms": 150},
        {"id": "d1", "speaker": "worker", "style": "confident", "text": "Just three more holes.", "pause_after_ms": 120},
        {"id": "d2", "speaker": "foreman", "style": "firm", "text": "Turn it corner-first.", "pause_after_ms": 130},
        {"id": "n2", "speaker": "narrator", "style": "surprised", "text": "<gasp> It tipped into the shaft.", "pause_after_ms": 200},
    ],
}


def make_short(folder: Path, script=SCRIPT, tts=TTS) -> Path:
    short = folder / "short"
    short.mkdir(parents=True, exist_ok=True)
    (short / "script.json").write_text(json.dumps(script), encoding="utf-8")
    if tts is not None:
        (short / "tts_script.json").write_text(json.dumps(tts), encoding="utf-8")
    return short


class GeminiTTS(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)

    def test_tts_script_supports_any_number_of_speakers_and_checks_ids(self):
        four = json.loads(json.dumps(TTS))
        four["voices"]["Extra"] = "Fenrir"
        four["lines"].append({"id": "n3", "speaker": "extra", "style": "warm",
                              "text": "One more voice.", "pause_after_ms": 140})
        script = json.loads(json.dumps(SCRIPT))
        script["lines"].append({"id": "n3", "speaker": "extra", "text": "One more voice."})
        short = make_short(self.folder, script=script, tts=four)
        self.assertEqual([line["id"] for line in gemini_tts.load_tts_script(short)["lines"]],
                         ["n1", "d1", "d2", "n2", "n3"])

        bad = json.loads(json.dumps(TTS))
        bad["lines"][0]["id"] = "wrong"
        short = make_short(self.folder / "bad", tts=bad)
        with self.assertRaisesRegex(ValueError, "line ids must match"):
            gemini_tts.load_tts_script(short)

        missing_voice = json.loads(json.dumps(TTS))
        del missing_voice["voices"]["Worker"]
        short = make_short(self.folder / "missing", tts=missing_voice)
        with self.assertRaisesRegex(ValueError, "no voice for speaker"):
            gemini_tts.load_tts_script(short)

    def test_story_05_tts_script_is_valid_and_tight(self):
        short = ROOT / "shorts" / "story_05"
        data = gemini_tts.load_tts_script(short)
        script = json.loads((short / "script.json").read_text(encoding="utf-8"))
        self.assertEqual(len(data["lines"]), len(script["lines"]))
        self.assertTrue(all(120 <= line["pause_after_ms"] <= 220 for line in data["lines"]))
        self.assertIn("ROO-loh", next(line["text"] for line in data["lines"] if line["id"] == "n11"))
        self.assertIn("Reuleaux", next(line["text"] for line in script["lines"] if line["id"] == "n11"))
        # Inline tags are transcript-only; captions and words come from the approved script.
        tagged = next(line for line in data["lines"] if line["id"] == "n4")
        self.assertIn("<short pause>", tagged["text"])
        self.assertEqual(len(gemini_tts.spoken_words(tagged["text"])),
                         len(next(line["text"] for line in script["lines"] if line["id"] == "n4").split()))

    def test_client_pins_v1beta_and_uses_environment_key(self):
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}, clear=False), \
                mock.patch.object(gemini_tts, "load_dotenv"), \
                mock.patch("google.genai.Client") as client_cls:
            gemini_tts.make_client()
        client_cls.assert_called_once_with(
            api_key="test-key",
            http_options={"api_version": "v1beta", "timeout": gemini_tts.REQUEST_TIMEOUT_MS})

    def test_missing_key_is_a_clear_error_and_nothing_is_hardcoded(self):
        with mock.patch.dict(os.environ, {}, clear=True), \
                mock.patch.object(gemini_tts, "load_dotenv"):
            with self.assertRaisesRegex(ValueError, "GEMINI_API_KEY is not set"):
                gemini_tts.make_client()
        self.assertIn(".env", (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines())
        self.assertNotIn("AIza", (ROOT / "studio" / "gemini_tts.py").read_text(encoding="utf-8"))

    def test_request_uses_locked_model_style_and_voice(self):
        captured = {}
        audio = wav_bytes(0.2)

        class FakeInteractions:
            def create(self, **kwargs):
                captured.update(kwargs)
                return SimpleNamespace(output_audio=SimpleNamespace(data=base64.b64encode(audio).decode()))

        raw = self.folder / "raw.wav"
        line = {"id": "n1", "speaker": "narrator", "style": "clear and brisk", "text": "Hello there."}
        gemini_tts.generate_line(SimpleNamespace(interactions=FakeInteractions()), line, "Puck", raw)
        self.assertEqual(raw.read_bytes(), audio)
        self.assertEqual(gemini_tts.MODEL, "gemini-3.8-flash-tts")
        self.assertEqual(captured["model"], "gemini-3.8-flash-tts")
        self.assertEqual(captured["response_format"], {"type": "audio"})
        self.assertEqual(captured["generation_config"], {"speech_config": [{"voice": "Puck"}]})
        content = captured["input"][0]["content"][0]
        self.assertEqual(content["text"], "Hello there.")
        self.assertEqual(content["annotations"], [{"type": "speech_metadata", "style": "clear and brisk"}])

    def test_retry_backoff_on_429_and_no_retry_on_bad_request(self):
        class RateLimited(Exception):
            code = 429

        class BadRequest(Exception):
            code = 400

        attempts = []

        def flaky(client, line, voice, raw):
            attempts.append(line["id"])
            if len(attempts) < 3:
                raise RateLimited("429 too many requests")
            raw.write_bytes(b"ok")

        raw = self.folder / "raw.wav"
        with mock.patch.object(gemini_tts, "_generate_once", side_effect=flaky), \
                mock.patch.object(gemini_tts.time, "sleep") as sleep:
            gemini_tts.generate_line(object(), {"id": "n1"}, "Puck", raw)
        self.assertEqual(len(attempts), 3)
        self.assertEqual([call.args[0] for call in sleep.call_args_list], [2.0, 4.0])
        self.assertEqual(raw.read_bytes(), b"ok")

        with mock.patch.object(gemini_tts, "_generate_once", side_effect=BadRequest("400 bad")) as call, \
                mock.patch.object(gemini_tts.time, "sleep") as sleep:
            with self.assertRaises(BadRequest):
                gemini_tts.generate_line(object(), {"id": "n1"}, "Puck", raw)
        self.assertEqual(call.call_count, 1)
        sleep.assert_not_called()

    def test_trim_strips_silence_and_resamples_to_48k_mono(self):
        raw = self.folder / "raw.wav"
        raw.write_bytes(wav_bytes(0.5, silence=0.15))
        trimmed = self.folder / "trimmed.wav"
        gemini_tts.trim_clip(raw, trimmed)
        info = soundfile.info(trimmed)
        self.assertEqual((info.samplerate, info.channels), (48000, 1))
        self.assertTrue(0.35 <= info.duration <= 0.65, info.duration)

    def test_master_is_joined_with_exact_pauses_and_cached_clips_skip_the_api(self):
        short = make_short(self.folder)
        raw_dir = short / "vo_lines"
        raw_dir.mkdir()
        originals = {}
        for line in TTS["lines"]:
            raw = raw_dir / f"{line['id']}_raw.wav"
            raw.write_bytes(wav_bytes(0.4, tone=300 + 20 * len(originals), silence=0.05))
            originals[line["id"]] = raw.read_bytes()
        out = self.folder / "out"

        with mock.patch.object(gemini_tts, "make_client", side_effect=AssertionError("API was called")):
            words, seconds, lufs = gemini_tts.make_voiceover(short, out)

        master = short / "vo_master.wav"
        self.assertTrue(master.is_file())
        self.assertEqual((out / "voiceover.wav").read_bytes(), master.read_bytes())
        info = soundfile.info(master)
        self.assertEqual((info.samplerate, info.channels), (48000, 1))
        self.assertAlmostEqual(seconds, info.duration, delta=0.05)
        self.assertTrue(-15.5 <= lufs <= -12.5, lufs)
        self.assertTrue((short / "vo_lines" / "joined.wav").is_file())
        for pause in (150, 120, 130):
            self.assertTrue((raw_dir / f"gap_{pause}ms.wav").is_file())

        # Word times follow the approved script (not the tags/phonetic text) and carry line/voice.
        expected_words = [word for line in SCRIPT["lines"] for word in line["text"].split()]
        self.assertEqual([word["word"] for word in words], expected_words)
        self.assertEqual([word["line"] for word in words],
                         [line["id"] for line in SCRIPT["lines"] for _ in line["text"].split()])
        self.assertEqual(words[0]["voice"], "Charon")
        self.assertEqual(json.loads((out / "words.json").read_text(encoding="utf-8")), words)

        # A second run with all raw clips present calls nothing and leaves the cache alone.
        with mock.patch.object(gemini_tts, "make_client", side_effect=AssertionError("API was called")):
            gemini_tts.make_voiceover(short, out)
        for line in TTS["lines"]:
            self.assertEqual((raw_dir / f"{line['id']}_raw.wav").read_bytes(), originals[line["id"]])

    def test_line_and_force_re_roll_only_the_requested_clips(self):
        short = make_short(self.folder)
        raw_dir = short / "vo_lines"
        raw_dir.mkdir()
        for line in TTS["lines"]:
            (raw_dir / f"{line['id']}_raw.wav").write_bytes(wav_bytes(0.2))
        out = self.folder / "out"
        before = {line["id"]: (raw_dir / f"{line['id']}_raw.wav").read_bytes() for line in TTS["lines"]}

        called = []

        def fake_generate(client, line, voice, raw):
            called.append(line["id"])
            raw.write_bytes(wav_bytes(0.25, tone=500))

        with mock.patch.object(gemini_tts, "make_client", return_value=object()), \
                mock.patch.object(gemini_tts, "generate_line", side_effect=fake_generate):
            gemini_tts.make_voiceover(short, out, only_line="d1")
        self.assertEqual(called, ["d1"])
        self.assertNotEqual((raw_dir / "d1_raw.wav").read_bytes(), before["d1"])
        for line_id in ("n1", "d2", "n2"):
            self.assertEqual((raw_dir / f"{line_id}_raw.wav").read_bytes(), before[line_id])

        called.clear()
        with mock.patch.object(gemini_tts, "make_client", return_value=object()), \
                mock.patch.object(gemini_tts, "generate_line", side_effect=fake_generate):
            gemini_tts.make_voiceover(short, out, force=True)
        self.assertEqual(called, ["n1", "d1", "d2", "n2"])

        with self.assertRaisesRegex(ValueError, "no line 'nope'"):
            gemini_tts.make_voiceover(short, out, only_line="nope")

    def test_dry_run_calls_nothing_and_writes_nothing(self):
        short = make_short(self.folder)
        out = self.folder / "out"
        printed = io.StringIO()
        with mock.patch.object(gemini_tts, "make_client", side_effect=AssertionError("API was called")), \
                contextlib.redirect_stdout(printed):
            result = gemini_tts.make_voiceover(short, out, dry_run=True)
        self.assertEqual(result, (None, None, None))
        self.assertFalse((short / "vo_lines").exists())
        self.assertFalse((short / "vo_master.wav").exists())
        self.assertIn("Dry run: 4 lines, model gemini-3.8-flash-tts", printed.getvalue())
        self.assertIn("Would call the API for 4 line(s)", printed.getvalue())

    def test_studio_voice_dry_run_works_and_default_engine_needs_tts_script(self):
        short = make_short(self.folder)
        dry = subprocess.run(
            [sys.executable, "-m", "studio.short", str(short), "--voice", "--dry-run",
             "--out", str(self.folder / "out")],
            cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
        self.assertIn("Dry run: 4 lines, model gemini-3.8-flash-tts", dry.stdout)
        self.assertIn("Would call the API for 4 line(s)", dry.stdout)
        self.assertFalse((short / "vo_lines").exists())

        no_tts = make_short(self.folder / "no_tts", tts=None)
        refused = subprocess.run(
            [sys.executable, "-m", "studio.short", str(no_tts), "--voice",
             "--out", str(self.folder / "out2")],
            cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(refused.returncode, 1, refused.stdout + refused.stderr)
        self.assertIn("tts_script.json is missing", refused.stdout)
        self.assertFalse((self.folder / "out2" / "voiceover.wav").exists())


if __name__ == "__main__":
    unittest.main()
