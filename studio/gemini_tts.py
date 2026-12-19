"""Google AI Studio TTS for a Short's Voiceover, one line at a time.

    .venv/bin/python -m studio.gemini_tts shorts/<id>              make the Voiceover
    .venv/bin/python -m studio.gemini_tts shorts/<id> --dry-run    show the plan, call nothing
    .venv/bin/python -m studio.gemini_tts shorts/<id> --line n5    re-roll one line
    .venv/bin/python -m studio.gemini_tts shorts/<id> --force      re-roll every line

The Short's folder holds `tts_script.json`: a `voices` map from speaker to a Gemini voice
name, and the ordered `lines` with id, speaker, style, text and pause_after_ms. The approved
`script.json` supplies the words for captions and word times.

The model is locked to `gemini-3.8-flash-tts`. The key comes from GEMINI_API_KEY in the
environment or `.env`; it is never written here. Raw clips are cached in
`shorts/<id>/vo_lines/<line>_raw.wav`, so a re-run only calls the API for a missing line
(or one named with --line / --force). The finished master is `shorts/<id>/vo_master.wav`.

Gemini returns audio only, not word timings. `words.json` is therefore estimated from each
trimmed line's duration, with longer words given proportionally more time. The Studio still
gets a full set of word times for captions, mouth movement and Shot timing.
"""

import argparse
import base64
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import soundfile
from dotenv import load_dotenv

from studio.config import REPO_ROOT, find_ffmpeg, find_ffprobe
from studio.measure import loudness

MODEL = "gemini-3.8-flash-tts"  # locked: there is deliberately no way to pass another model
SAMPLE_RATE = 48000
DEFAULT_PAUSE_MS = 150
RETRIES = 5
RETRY_BASE_S = 2.0
PUNCTUATION = set(".,!?;:\"'()[]-—–…“”‘’")
TAG = re.compile(r"<[^>]+>")


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_atomic(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    part.write_bytes(data)
    os.replace(part, path)


def spoken_words(text: str) -> list:
    """The words of a line as written, with inline tags removed and punctuation-only tokens dropped."""
    return [word for word in TAG.sub(" ", text).split() if not set(word) <= PUNCTUATION]


def _voice_for(voices: dict, speaker: str) -> str:
    """Find a speaker's voice, ignoring case and surrounding spaces in role names."""
    wanted = str(speaker).strip().lower()
    for name, voice in voices.items():
        if str(name).strip().lower() == wanted:
            if not str(voice).strip():
                raise ValueError(f"tts_script.json has an empty voice for speaker {speaker!r}")
            return str(voice).strip()
    raise ValueError(f"tts_script.json has no voice for speaker {speaker!r}")


def load_tts_script(short: Path) -> dict:
    path = short / "tts_script.json"
    if not path.is_file():
        raise ValueError(f"{path} is missing: have the Writer write it after Approval Stop 1")
    data = read_json(path)
    voices, lines = data.get("voices"), data.get("lines")
    if not isinstance(voices, dict) or not voices:
        raise ValueError(f"{path} needs a non-empty 'voices' map")
    if not isinstance(lines, list) or not lines:
        raise ValueError(f"{path} needs a non-empty 'lines' list")

    script = read_json(short / "script.json")
    script_lines = script.get("lines", [])
    script_ids = [line["id"] for line in script_lines]
    script_by_id = {line["id"]: line for line in script_lines}
    ids = [line.get("id") for line in lines]
    if ids != script_ids:
        raise ValueError(f"{path} line ids must match script.json exactly and in order")
    for line in lines:
        if not str(line.get("text", "")).strip():
            raise ValueError(f"{path} line {line.get('id')!r} has no text")
        _voice_for(voices, line.get("speaker", ""))
        written_speaker = str(script_by_id[line["id"]].get("speaker", "")).strip().lower()
        if str(line.get("speaker", "")).strip().lower() != written_speaker:
            raise ValueError(f"{path} line {line.get('id')!r} speaker must match script.json ({written_speaker!r})")
        pause = line.get("pause_after_ms", DEFAULT_PAUSE_MS)
        if not isinstance(pause, (int, float)) or pause < 0 or pause > 1000:
            raise ValueError(f"{path} line {line.get('id')!r} needs pause_after_ms between 0 and 1000")
    return {"voices": voices, "lines": lines}



def make_client():
    """A v1beta Google AI Studio client, with the key from the environment or .env."""
    load_dotenv(REPO_ROOT / ".env")
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise ValueError("GEMINI_API_KEY is not set. Put it in .env or the environment; "
                         "never write it in a code file.")
    from google import genai
    return genai.Client(api_key=key, http_options={"api_version": "v1beta"})


def _status_code(error: Exception):
    for name in ("code", "status_code", "status"):
        value = getattr(error, name, None)
        if isinstance(value, int):
            return value
    match = re.search(r"\b(429|500|502|503|504)\b", str(error))
    return int(match.group(1)) if match else None


def _transient(error: Exception) -> bool:
    if _status_code(error) in (429, 500, 502, 503, 504):
        return True
    text = str(error).lower()
    return any(word in text for word in (
        "timeout", "temporarily", "rate limit", "connection reset",
        "resource exhausted", "unavailable", "overloaded", "deadline exceeded"))


def _generate_once(client, line: dict, voice: str, raw: Path) -> None:
    interaction = client.interactions.create(
        model=MODEL,
        input=[{
            "type": "user_input",
            "content": [{
                "type": "text",
                "text": line["text"],
                "annotations": [{
                    "type": "speech_metadata",
                    "style": line.get("style", "clear, natural narration"),
                }],
            }],
        }],
        response_format={"type": "audio"},
        generation_config={"speech_config": [{"voice": voice}]},
    )
    if not getattr(interaction, "output_audio", None) or not interaction.output_audio.data:
        raise RuntimeError(f"Gemini returned no audio for line {line['id']}")
    write_atomic(raw, base64.b64decode(interaction.output_audio.data))


def generate_line(client, line: dict, voice: str, raw: Path) -> None:
    """One line, one API call, with backoff for a throttled free tier."""
    for attempt in range(RETRIES):
        try:
            _generate_once(client, line, voice, raw)
            return
        except Exception as error:
            if attempt == RETRIES - 1 or not _transient(error):
                raise
            wait = min(RETRY_BASE_S * (2 ** attempt), 30.0)
            print(f"  {line['id']}: {error} - retrying in {wait:.0f}s", flush=True)
            time.sleep(wait)


def trim_clip(raw: Path, trimmed: Path) -> None:
    """Trim leading and trailing silence to 48 kHz mono PCM."""
    done = subprocess.run(
        [find_ffmpeg(), "-y", "-v", "error", "-i", str(raw), "-af",
         "silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_threshold=-45dB",
         "-ar", str(SAMPLE_RATE), "-ac", "1", "-c:a", "pcm_s16le", str(trimmed)],
        capture_output=True, text=True)
    if done.returncode != 0:
        raise RuntimeError(f"ffmpeg could not trim {raw}: {done.stderr.strip()}")


def silence_gap(ms: float, path: Path) -> None:
    """Exactly `ms` milliseconds of silence, made with FFmpeg's anullsrc."""
    path.parent.mkdir(parents=True, exist_ok=True)
    done = subprocess.run(
        [find_ffmpeg(), "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono",
         "-t", f"{ms / 1000:.3f}", "-c:a", "pcm_s16le", str(path)],
        capture_output=True, text=True)
    if done.returncode != 0:
        raise RuntimeError(f"ffmpeg could not make a {ms:.0f} ms gap: {done.stderr.strip()}")


def concat(parts: list, path: Path) -> None:
    """Join the trimmed clips and the exact silence gaps, in order."""
    listing = path.with_suffix(".txt")
    listing.write_text("".join(f"file '{part.as_posix()}'\n" for part in parts), encoding="utf-8")
    done = subprocess.run(
        [find_ffmpeg(), "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(listing),
         "-ar", str(SAMPLE_RATE), "-ac", "1", "-c:a", "pcm_s16le", str(path)],
        capture_output=True, text=True)
    if done.returncode != 0:
        raise RuntimeError(f"ffmpeg could not join the voice clips: {done.stderr.strip()}")


def master(joined: Path, path: Path) -> None:
    """Light compression and YouTube Shorts loudness normalisation."""
    done = subprocess.run(
        [find_ffmpeg(), "-y", "-v", "error", "-i", str(joined), "-af",
         "acompressor=threshold=-20dB:ratio=3:attack=5:release=60,"
         "loudnorm=I=-14:TP=-1.5:LRA=7",
         "-ar", str(SAMPLE_RATE), "-ac", "1", "-c:a", "pcm_s16le", str(path)],
        capture_output=True, text=True)
    if done.returncode != 0:
        raise RuntimeError(f"ffmpeg could not master the voiceover: {done.stderr.strip()}")


def duration(path: Path) -> float:
    done = subprocess.run(
        [find_ffprobe(), "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=True)
    return float(done.stdout.strip())


def word_times(text: str, start: float, length: float) -> list:
    """Estimated word times inside one line: longer words get proportionally more time."""
    words = spoken_words(text)
    weights = [max(1, len(re.sub(r"[^A-Za-z0-9']", "", word))) for word in words]
    total = sum(weights) or 1
    timed, cursor = [], 0
    for word, weight in zip(words, weights, strict=True):
        end = cursor + weight
        timed.append({"word": word,
                      "start": round(start + length * cursor / total, 3),
                      "end": round(start + length * end / total, 3)})
        cursor = end
    return timed


def build_words(short: Path, lines: list, trimmed: list, pauses: list) -> tuple:
    """Word times for the whole master, plus the exact length the parts add up to."""
    script = {line["id"]: line for line in read_json(short / "script.json")["lines"]}
    words, at = [], 0.0
    for number, (line, clip, pause) in enumerate(zip(lines, trimmed, pauses, strict=True)):
        length = soundfile.info(clip).duration
        source = script[line["id"]]
        for word in word_times(source["text"], at, length):
            words.append({**word, "line": source["id"], "speaker": source["speaker"],
                          "voice": line["_voice"]})
        at += length
        if number < len(lines) - 1:
            at += pause / 1000
    return words, at


def make_voiceover(short: Path, out: Path, force: bool = False, only_line: str = None,
                   dry_run: bool = False) -> tuple:
    """Generate, trim, join and master the Gemini Voiceover; return (words, seconds, lufs).

    With dry_run, call nothing, write nothing and return (None, None, None).
    """
    data = load_tts_script(short)
    lines = data["lines"]
    ids = [line["id"] for line in lines]
    if only_line is not None and only_line not in ids:
        raise ValueError(f"no line {only_line!r} in {short / 'tts_script.json'}")
    if force and only_line is not None:
        raise ValueError("use --force or --line, not both")
    raw_dir = short / "vo_lines"
    trimmed = [raw_dir / f"{line['id']}.wav" for line in lines]
    pauses = [float(line.get("pause_after_ms", DEFAULT_PAUSE_MS)) for line in lines]
    for line in lines:
        line["_voice"] = _voice_for(data["voices"], line["speaker"])

    missing = [line for line in lines
               if force or only_line == line["id"] or not (raw_dir / f"{line['id']}_raw.wav").is_file()]
    missing_ids = {line["id"] for line in missing}
    stale_trim_ids = {line["id"] for line, clip in zip(lines, trimmed, strict=True)
                      if line["id"] in missing_ids or not clip.is_file()}
    if dry_run:
        print(f"Dry run: {len(lines)} lines, model {MODEL}")
        for line, clip, pause in zip(lines, trimmed, pauses, strict=True):
            state = "will call API" if line["id"] in missing_ids else "cached"
            print(f"  {line['id']:>4} {line['_voice']:<8} {state:<14} pause {pause:.0f} ms  "
                  f"{line['text']}")
        print(f"Would call the API for {len(missing)} line(s); master would be {short / 'vo_master.wav'}")
        return None, None, None

    raw_dir.mkdir(parents=True, exist_ok=True)
    if missing:
        client = make_client()
        for line in missing:
            raw = raw_dir / f"{line['id']}_raw.wav"
            print(f"Speaking {line['id']} with {line['_voice']}...", flush=True)
            generate_line(client, line, line["_voice"], raw)

    for line, clip in zip(lines, trimmed, strict=True):
        if line["id"] in stale_trim_ids:
            trim_clip(raw_dir / f"{line['id']}_raw.wav", clip)

    parts = []
    for number, (line, clip, pause) in enumerate(zip(lines, trimmed, pauses, strict=True)):
        parts.append(clip)
        if number < len(lines) - 1 and pause:
            gap = raw_dir / f"gap_{pause:g}ms.wav"
            if not gap.is_file():
                silence_gap(pause, gap)
            parts.append(gap)

    joined = raw_dir / "joined.wav"
    concat(parts, joined)
    vo_master = short / "vo_master.wav"
    part = vo_master.with_name("vo_master.part.wav")
    master(joined, part)
    os.replace(part, vo_master)
    words, expected = build_words(short, lines, trimmed, pauses)
    seconds, lufs = duration(vo_master), loudness(vo_master)

    out.mkdir(parents=True, exist_ok=True)
    write_atomic(out / "voiceover.wav", vo_master.read_bytes())
    write_atomic(out / "words.json", json.dumps(words, indent=1).encode())
    print(f"Master: {seconds:.1f} s, {lufs:.1f} LUFS, {vo_master}")
    if abs(seconds - expected) > 0.05:
        print(f"Warning: the parts add up to {expected:.1f} s, the master is {seconds:.1f} s")
    return words, seconds, lufs


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("short", type=Path, help="the Short's folder")
    parser.add_argument("--out", type=Path, help="default: out/<name>")
    parser.add_argument("--force", action="store_true", help="re-roll every line")
    parser.add_argument("--line", help="re-roll only this line id")
    parser.add_argument("--dry-run", action="store_true", help="show the plan and call nothing")
    args = parser.parse_args()
    short = args.short.resolve()
    out = (args.out or REPO_ROOT / "out" / short.name).resolve()
    try:
        if args.line and args.line not in {line["id"] for line in load_tts_script(short)["lines"]}:
            parser.error(f"no line {args.line!r} in {short / 'tts_script.json'}")
        words, seconds, lufs = make_voiceover(short, out, force=args.force, only_line=args.line,
                                               dry_run=args.dry_run)
    except Exception as error:
        print(f"FAIL: {type(error).__name__}: {error}")
        return 1
    if words is not None:
        print(f"Voiceover: {seconds:.1f} s, {len(words)} words, {out / 'voiceover.wav'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
