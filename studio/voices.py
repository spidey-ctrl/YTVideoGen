"""Studio command for ticket 02: the same short script in several voices, to pick by ear.

    .venv/Scripts/python -m studio.voices            all candidates, into out/voices
    .venv/Scripts/python -m studio.voices --wps 3.4  a slower read

Each sample is the whole script with one role's voice changed. The other two roles
use the first voice listed for them. Open out/voices/index.html to listen.
"""

import argparse
import json
import math
from pathlib import Path
from typing import NamedTuple

import soundfile

from studio import tts
from studio.config import OUT_DIR, SHORTS_DIR

SCRIPT = SHORTS_DIR / "voice_test" / "script.json"
PACE_MIN, PACE_MAX = 3.3, 3.7  # spec: spoken words per second
START_SPEED = 1.2
PACE_TRIES = 3  # the first read and two retries
ROLES = {"narrator": "narrator", "male": "man", "female": "woman"}  # sample group -> script speaker
NARRATORS = "am_michael,am_fenrir,am_puck,bm_george,bm_fable"
MALE = "am_onyx,am_eric,am_liam,bm_lewis"
FEMALE = "af_heart,af_bella,af_sarah,bf_emma"


class Reading(NamedTuple):
    spoken: list  # one tts.Speech per script line
    speed: float


def read_at_pace(lines: list, voice: str, target: float) -> Reading:
    """Read every line in one voice, adjusting the speed until the whole read is at the target pace."""
    texts = [line["text"] for line in lines]
    speed = START_SPEED
    for attempt in range(PACE_TRIES):
        spoken = [tts.speak_line(texts, i, voice, speed) for i in range(len(texts))]
        whole = tts.join(spoken)
        pace = tts.words_per_second(whole)
        if abs(pace - target) <= 0.05 or attempt == PACE_TRIES - 1:
            return Reading(spoken, speed)
        # The gaps between lines stay the same length at any speed, so scale only the speech.
        gaps = tts.LINE_GAP_S * (len(spoken) - 1)
        speed *= (len(whole.audio) / tts.SAMPLE_RATE - gaps) / (len(whole.words) / target - gaps)


def to_ms(seconds: float) -> float:
    """Round down to a millisecond, so no word ends after its audio does."""
    return math.floor(seconds * 1000) / 1000


def write_page(out: Path, samples: list) -> None:
    rows = "".join(
        f"<h3>{s['group']}: {s['voice']} ({s['words_per_second']} words/s)</h3>"
        f"<audio controls preload='none' src='{s['file']}'></audio>"
        for s in samples)
    (out / "index.html").write_text(f"<!DOCTYPE html><meta charset='utf-8'><title>Voices</title>{rows}",
                                    encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--script", type=Path, default=SCRIPT)
    parser.add_argument("--out", type=Path, default=OUT_DIR / "voices")
    parser.add_argument("--wps", type=float, default=3.5, help=f"words per second, {PACE_MIN}-{PACE_MAX}")
    parser.add_argument("--narrators", default=NARRATORS)
    parser.add_argument("--male", default=MALE)
    parser.add_argument("--female", default=FEMALE)
    args = parser.parse_args()
    if not PACE_MIN <= args.wps <= PACE_MAX:
        parser.error(f"--wps must be {PACE_MIN}-{PACE_MAX}")

    lines = json.loads(args.script.read_text(encoding="utf-8"))["lines"]
    candidates = {"narrator": args.narrators.split(","), "male": args.male.split(","),
                  "female": args.female.split(",")}
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    # A run that stops half way must not leave an earlier run's results behind.
    for pattern in ["report.json", "index.html"] + [f"{g}_*.{kind}" for g in ROLES for kind in ("wav", "json")]:
        for stale in out.glob(pattern):
            stale.unlink()

    reads = {voice: read_at_pace(lines, voice, args.wps)
             for voices in candidates.values() for voice in voices}

    samples = []
    for group, voices in candidates.items():
        for voice in voices:
            cast = {speaker: candidates[g][0] for g, speaker in ROLES.items()}
            cast[ROLES[group]] = voice
            sample = tts.join([reads[cast[line["speaker"]]].spoken[i] for i, line in enumerate(lines)])

            labels = [line for line in lines for _ in tts.spoken_words(line["text"])]
            words = [{"word": w["word"], "start": to_ms(w["start"]), "end": to_ms(w["end"]),
                      "line": line["id"], "speaker": line["speaker"], "voice": cast[line["speaker"]]}
                     for w, line in zip(sample.words, labels, strict=True)]
            name = f"{group}_{voice}"
            soundfile.write(out / f"{name}.wav", sample.audio, tts.SAMPLE_RATE)
            (out / f"{name}.json").write_text(json.dumps({"words": words}, indent=1), encoding="utf-8")

            pace = tts.words_per_second(sample)
            samples.append({"group": group, "voice": voice, "file": f"{name}.wav",
                            "speed": round(reads[voice].speed, 3), "words_per_second": round(pace, 2),
                            "verdict": "PASS" if PACE_MIN <= pace <= PACE_MAX else "FAIL"})

    verdict = "PASS" if all(s["verdict"] == "PASS" for s in samples) else "FAIL"
    report = {"target_words_per_second": args.wps, "verdict": verdict, "samples": samples}
    (out / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    write_page(out, samples)
    for s in samples:
        print(f"{s['verdict']}  {s['file']:28} {s['words_per_second']} words/s at speed {s['speed']}")
    print(f"{verdict}: {out / 'index.html'}")
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
