"""Studio command: measure a video and take the Critic's verdict on it. A bad one is stopped.

    .venv/bin/python -m studio.check shorts/<id>                    a Short
    .venv/bin/python -m studio.check VIDEO.mp4 --hero "the cart"    any other video

The first run measures and writes a request for the Critic. After the Critic has written
verdict.json beside the request, running again gives the final verdict. A Short gets two retries;
after the third failed video the run stops until the human says what to do (--human "...").
"""

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

from studio import sight
from studio.config import CART_REFERENCE_VIDEO, FPS, OUT_DIR, find_ffmpeg
from studio.measure import measure, probe, transcribe

TRIES = 3  # the first video and two retries
CRITIC_CHECKS = {
    "placeholder_text": "No bracketed or placeholder text (such as [YOUR CHANNEL NAME] or TODO) in any frame.",
    "text_inside_frame": "All on-screen text, signs and labels included, is inside the frame while it is meant "
                         "to be read. A word cut off by the frame edge fails.",
    "hero_object": "The Hero Object ({hero}) is on screen and can be recognised in at least half of the frames, "
                   "including the first and the last.",
    "shows_what_is_said": "The screen shows what is being said: what each sentence is about is on screen and its "
                          "action happens. Frames are samples, so look at the frames on both sides of a word "
                          "before deciding its action is missing.",
    "captions_clear_of_face": "Captions never cover a character's eyes or mouth.",
    "acting_changes": "There is a visible change of pose or expression at least every 1.5 s. One character "
                      "holding still while another acts is fine.",
    "contact": "Seated or holding characters are really touching their support or object.",
    "reference_quality": "Beside the Reference Video frames, the pictures are not clearly worse.",
}
CELL, COLUMNS, ROWS = (360, 640), 4, 3
STOPPED = ('STOP: this Short has failed {count} times. Show the human what failed and wait. '
           'Resume with: python -m studio.check {short} --human "<their words>"')


def digest(video: Path) -> str:
    sha = hashlib.sha256()
    with video.open("rb") as file:
        for block in iter(lambda: file.read(1 << 20), b""):
            sha.update(block)
    return sha.hexdigest()


def stop_message(short: Path) -> str:
    """The words to print if a Short is stopped, or nothing."""
    path = short / "checks.json"
    if not path.is_file():
        return ""
    failed = json.loads(path.read_text(encoding="utf-8")).get("failed", [])
    return STOPPED.format(count=len(failed), short=short) if len(failed) >= TRIES else ""


def roles_named(text: str) -> list:
    """The subagents a failure's words name, to fix it."""
    return [role for role in ("writer", "director", "builder") if re.search(rf"(?i)\b{role}\b", text)]


def next_step(short: Path, video: Path) -> str:
    """What follows a made video. A video is not finished until checked: an unrun check is a FAIL."""
    stopped = stop_message(short)
    if stopped:
        return stopped
    record = short / "checks.json"
    checked = json.loads(record.read_text(encoding="utf-8")) if record.is_file() else {}
    if checked.get("video") != digest(video):
        return f"check: python -m studio.check {short}"
    if checked["verdict"] == "PENDING":
        answer = Path(checked["review"]) / "verdict.json"
        if answer.is_file() and answer.stat().st_mtime_ns > record.stat().st_mtime_ns:
            return f"check: python -m studio.check {short}"
        return f"critic on {short}: judge {answer.with_name('request.md')}"
    if checked["verdict"] == "FAIL":
        problems = " | ".join(checked["problems"])
        return f"{', then '.join(roles_named(problems)) or 'builder'} on {short}: fix {problems}"
    return f"Approval Stop 3: show the human {video}"


def stale(short: Path, out: Path) -> list:
    """The inputs that have changed since the video was made, or were never recorded."""
    return [name for name in ("script.json", "shots.json")
            if not (out / "made" / name).is_file()
            or (out / "made" / name).read_bytes() != (short / name).read_bytes()]


def grab(video: Path, seconds: float, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([find_ffmpeg(), "-v", "error", "-y", "-ss", f"{seconds:.3f}", "-i", str(video),
                    "-frames:v", "1", str(target)], check=True, capture_output=True)
    if not target.is_file():
        raise RuntimeError(f"no frame at {seconds:.2f} s in {video}")


def sheets(video: Path, times: list, folder: Path, prefix: str) -> list:
    """Contact sheets of the frames at these times, each marked with its time."""
    cells = []
    for seconds in times:
        still = folder / "frames" / f"{prefix}_{seconds:07.2f}.png"
        grab(video, seconds, still)
        cell = Image.open(still).convert("RGB").resize(CELL)
        pen = ImageDraw.Draw(cell)
        pen.rectangle([0, 0, 92, 22], fill="black")
        pen.text((6, 5), f"{seconds:.2f} s", fill="white")
        cells.append(cell)
    names = []
    for number, start in enumerate(range(0, len(cells), COLUMNS * ROWS), 1):
        sheet = Image.new("RGB", (CELL[0] * COLUMNS, CELL[1] * ROWS), "black")
        for place, cell in enumerate(cells[start:start + COLUMNS * ROWS]):
            sheet.paste(cell, ((place % COLUMNS) * CELL[0], (place // COLUMNS) * CELL[1]))
        names.append(f"{prefix}_{number:02d}.jpg")
        sheet.save(folder / names[-1], quality=90)
    return names


def sample_times(seconds: float) -> list:
    step = min(1.0, max(0.5, seconds / 160))
    last = max(0.0, seconds - 2 / FPS)
    return [round(i * step, 2) for i in range(int(last / step) + 1) if i * step < last - step / 4] + [round(last, 2)]


def reference_frames(folder: Path) -> list:
    """Contact sheets of the Reference Video, to compare with."""
    length = probe(CART_REFERENCE_VIDEO)["picture_seconds"]
    return sheets(CART_REFERENCE_VIDEO, [round(length * (i + 0.5) / 12, 2) for i in range(12)],
                  folder, "reference")


def write_request(review: Path, video: Path, video_id: str, hero: str, words: list) -> None:
    """Everything the Critic needs, and a probe frame that shows whether it looked."""
    review.mkdir(parents=True, exist_ok=True)
    ours = sheets(video, sample_times(probe(video)["picture_seconds"]), review, "sheet")
    theirs = reference_frames(review)
    seed = sight.new_seed() + "probe"
    sight.draw(seed, review / "probe.png")

    said = "\n".join(f"{w['start']:6.2f}  {w['word']}" for w in words)
    questions = "\n".join(f"- `{name}`: {text.format(hero=hero)}" for name, text in CRITIC_CHECKS.items())
    (review / "request.md").write_text(f"""# Judge this video

You are the Critic and made none of this. Open every image below. Judge only what you see.

- Frames of the video, in order, each marked with its time: {', '.join(ours)}
- Frames of the Reference Video, to compare with: {', '.join(theirs)}
- probe.png: describe it, so that the Studio knows you can see.

## Checks

{questions}

Judge what a viewer would notice at normal speed, not what is only found by studying one still.
A FAIL gives the time in seconds, what you saw and who should fix it (writer, director or builder).
A PASS says what you looked at. If you cannot see an image, say so and do not pass anything that depends on it.

## Write verdict.json in this folder

{{"video": "{video_id}",
  "probe": {sight.QUESTION},
  "checks": {{"placeholder_text": {{"verdict": "PASS or FAIL", "evidence": "..."}}, ...every check above}}}}

## What is said (seconds, word)

{said}
""", encoding="utf-8")
    seal = seal_of(review)
    seal.parent.mkdir(parents=True, exist_ok=True)
    seal.write_text(json.dumps(sight.sealed(seed)), encoding="utf-8")


def seal_of(review: Path) -> Path:
    """The probe's sealed answers, kept outside the folder the Critic is given."""
    return review.parent / "seals" / f"{review.name}.json"


def read_verdict(review: Path, video_id: str) -> tuple:
    """(the Critic's results by check, why they cannot be used).

    The first usable verdict on a request is final: rewriting verdict.json cannot turn a FAIL around.
    """
    final = seal_of(review).with_suffix(".final.json")
    if final.is_file():
        return json.loads(final.read_text(encoding="utf-8")), ""
    path = review / "verdict.json"
    if not path.is_file():
        return {}, f"the Critic has not judged this video; give it {review / 'request.md'}"
    try:
        verdict = json.loads(path.read_text(encoding="utf-8"))
        checks = verdict["checks"]
        if verdict["video"] != video_id:
            return {}, "the verdict is for a different video"
        wrong = sight.wrong_answers(verdict.get("probe"), json.loads(seal_of(review).read_text(encoding="utf-8")))
        if wrong:
            return {}, f"the Critic did not see the probe frame ({', '.join(wrong)} wrong)"
        missing = [name for name in CRITIC_CHECKS
                   if checks.get(name, {}).get("verdict") not in ("PASS", "FAIL")
                   or not str(checks[name].get("evidence", "")).strip()]
        if missing:
            return {}, f"no verdict with evidence for: {', '.join(missing)}"
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        return {}, f"verdict.json cannot be read ({error!r})"
    judged = {name: checks[name] for name in CRITIC_CHECKS}
    final.write_text(json.dumps(judged), encoding="utf-8")
    return judged, ""


def show_failures(video: Path, review: Path, problems: list) -> list:
    """A frame for each time named in a failure, so the human can see it."""
    length = probe(video)["picture_seconds"] - 2 / FPS
    times = [float(t) for problem in problems for t in re.findall(r"(\d+(?:\.\d+)?)\s?s\b", problem)]
    times = sorted({t for t in times if t < length})[:6] or [length / 2]
    shown = []
    for seconds in times:
        shown.append(review / "failed" / f"at_{seconds:.2f}s.png")
        grab(video, seconds, shown[-1])
    return shown


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("target", type=Path, help="a Short's folder, or a video file")
    parser.add_argument("--out", type=Path, help="where the Short was made, or where to put a video's review")
    parser.add_argument("--hero", help="the Hero Object; a Short names it in script.json")
    parser.add_argument("--human", help="the human's words, to resume a stopped Short")
    args = parser.parse_args()
    target = args.target.resolve()
    short = target if target.is_dir() else None

    if short:
        out = (args.out or OUT_DIR / short.name).resolve()
        video = out / f"{short.name}.mp4"
        record = short / "checks.json"
        script = json.loads((short / "script.json").read_text(encoding="utf-8"))
        hero = script.get("hero_object")  # not --hero: the Short names its own
    else:
        out = (args.out or OUT_DIR / "checks" / target.stem).resolve()
        video, record, hero = target, out / "checks.json", args.hero
    if not video.is_file():
        print(f"FAIL: there is no video at {video}")
        return 1
    if not hero:
        print("FAIL: name the Hero Object (\"hero_object\" in script.json, or --hero)")
        return 1

    previous = json.loads(record.read_text(encoding="utf-8")) if record.is_file() else {}
    failed, human_words = previous.get("failed", []), previous.get("human", [])
    if args.human and short and stop_message(short):
        failed, human_words = [], human_words + [args.human]

    video_id = digest(video)
    shot_seconds = None
    if short:
        changed = stale(short, out)
        if changed:
            print(f"FAIL: the video was not made from the current {' and '.join(changed)}; run studio.short first")
            return 1
        words = json.loads((out / "words.json").read_text(encoding="utf-8"))
        shots = json.loads((short / "shots.json").read_text(encoding="utf-8"))["shots"]
        shot_seconds = [len(json.loads((out / "shots" / s["id"] / "job.json").read_text(encoding="utf-8"))
                            ["frames"]) / FPS for s in shots]
    elif previous.get("video") == video_id:
        words = previous["words"]  # transcribing the same file again gives the same words
    else:
        words = transcribe(video)
    measured = measure(video, words, shot_seconds)

    # A new request, and so a new verdict, whenever anything the Critic is asked about changes.
    asked = hashlib.sha256(json.dumps([video_id, hero, words, CRITIC_CHECKS], sort_keys=True).encode())
    review = out / "review" / asked.hexdigest()[:12]
    if not (review / "request.md").is_file() or not seal_of(review).is_file():
        write_request(review, video, video_id, hero, words)

    judged, unusable = read_verdict(review, video_id)
    problems = [f"FAIL {name}: {c['found']}, wanted {c['wanted']}"
                for name, c in measured.items() if c["verdict"] == "FAIL"]
    problems += [f"FAIL {name}: {c['evidence']}" for name, c in judged.items() if c["verdict"] == "FAIL"]
    verdict = "FAIL" if problems else "PENDING" if unusable else "PASS"
    if short and verdict == "FAIL" and video_id not in failed:
        failed = failed + [video_id]
    elif verdict == "PASS":
        failed = []  # the retries belong to one run of failures, not to the Short for good

    record.parent.mkdir(parents=True, exist_ok=True)
    record.write_text(json.dumps(
        {"video": video_id, "verdict": verdict, "review": str(review), "measured": measured,
         "critic": judged or unusable, "problems": problems, "failed": failed, "human": human_words,
         "words": words}, indent=1), encoding="utf-8")

    for name, c in measured.items():
        print(f"{c['verdict']}  {name}: {c['found']} (wanted {c['wanted']})")
    for name, c in judged.items():
        print(f"{c['verdict']}  {name}: {c['evidence']}")
    if unusable:
        print(f"FAIL  critic: {unusable}")
    for problem in problems:
        print(problem)
    print(f"Verdict: {'PASS' if verdict == 'PASS' else 'FAIL'}")
    if short and stop_message(short):
        shown = show_failures(video, review, problems)
        print(stop_message(short))
        print("Look at: " + ", ".join(map(str, shown)))
        if (out / "voiceover.wav").is_file():
            print(f"Listen to: {out / 'voiceover.wav'}")
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
