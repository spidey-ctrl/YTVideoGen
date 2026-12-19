"""The shared Voiceover master chain: high-pass, presence lift, room tone, -14 LUFS."""

import math
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile

from studio import voice_master
from studio.measure import loudness

RATE = 24000


def tone(seconds, freq=220.0, level=0.3):
    t = np.arange(int(seconds * RATE)) / RATE
    return level * np.sin(2 * math.pi * freq * t)


def band_level(audio, freq, rate):
    """Amplitude near one frequency, for comparing the presence band before and after."""
    n, window = len(audio), np.hanning(len(audio))
    spec = np.abs(np.fft.rfft(audio * window)) / (window.sum() / 2)
    k = round(freq * n / rate)
    return float(spec[max(0, k - 2):k + 3].max())


class VoiceMaster(unittest.TestCase):
    def test_master_is_48k_mono_minus14_and_fills_digital_silence(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            source = folder / "voice.wav"
            gap = np.zeros(int(0.3 * RATE))
            speech = np.concatenate([tone(0.5), gap, tone(0.5, 300), gap, tone(0.4, 240)])
            soundfile.write(source, speech.astype(np.float32), RATE, subtype="PCM_16")

            master = voice_master.master_voice(source, folder / "master.wav")
            info = soundfile.info(master)
            self.assertEqual((info.samplerate, info.channels), (48000, 1))
            self.assertAlmostEqual(info.duration, 2.0, delta=0.05)
            self.assertAlmostEqual(loudness(master), -14.0, delta=1.0)

            audio, rate = soundfile.read(master)
            gap_rms = float(np.sqrt(np.mean(audio[int(0.56 * rate):int(0.74 * rate)] ** 2)))
            voice_rms = float(np.sqrt(np.mean(audio[int(0.10 * rate):int(0.40 * rate)] ** 2)))
            self.assertGreater(gap_rms, 1e-4)              # not digital silence any more
            self.assertGreater(voice_rms, gap_rms * 2.0)   # the room tone stays well under the voice
            self.assertLessEqual(np.max(np.abs(audio)), 0.89)  # true peak near -1.5 dBTP

    def test_presence_band_is_lifted_about_3_db(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            source = folder / "two_tone.wav"
            mixed = tone(2.0, 1000.0, 0.2) + tone(2.0, 3000.0, 0.1)
            soundfile.write(source, mixed.astype(np.float32), RATE, subtype="PCM_16")

            master = voice_master.master_voice(source, folder / "master.wav")
            before, before_rate = soundfile.read(source)
            after, after_rate = soundfile.read(master)
            lift = ((band_level(after, 3000.0, after_rate) / band_level(after, 1000.0, after_rate))
                    / (band_level(before, 3000.0, before_rate) / band_level(before, 1000.0, before_rate)))
            self.assertGreater(lift, 1.20)
            self.assertLess(lift, 1.75)


if __name__ == "__main__":
    unittest.main()
