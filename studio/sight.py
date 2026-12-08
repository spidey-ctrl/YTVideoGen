"""Studio command: prove that the Critic can see images before trusting what it says about them.

    .venv/Scripts/python -m studio.sight make DIR    draw random frames into DIR
    .venv/Scripts/python -m studio.sight grade DIR   grade DIR/answers.json

The Critic reads the frames and writes answers.json. Only salted hashes of the right answers are
saved, so there is no answer file to read instead of looking.
"""

import argparse
import hashlib
import json
import os
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from studio.captions import FONT_FILE

LETTERS = "ACDEFHJKLMNPRTUVWXY34679"  # none that look like another
SHAPES = ("circle", "square", "triangle", "star")
COLOURS = {"red": (214, 40, 40), "blue": (33, 82, 214), "green": (30, 160, 60), "yellow": (240, 200, 20),
           "purple": (130, 50, 180), "orange": (240, 130, 20)}
PLACES = {"top": 220, "middle": 480, "bottom": 740}
FRAMES = 3
QUESTION = ('{"code": "the five characters in large text", "shape": "circle|square|triangle|star", '
            '"colour": "the shape\'s colour", "position": "where the shape is: top|middle|bottom", '
            '"dots": "how many small black dots, as a number"}')


def content(seed: str) -> dict:
    rng = random.Random(seed)
    return {"code": "".join(rng.choice(LETTERS) for _ in range(5)), "shape": rng.choice(SHAPES),
            "colour": rng.choice(list(COLOURS)), "position": rng.choice(list(PLACES)),
            "dots": str(rng.randint(2, 7))}


def draw(seed: str, path: Path) -> None:
    what = content(seed)
    rng = random.Random(seed + "layout")
    image = Image.new("RGB", (540, 960), (232, 228, 220))
    pen = ImageDraw.Draw(image)
    y = PLACES[what["position"]]
    colour = COLOURS[what["colour"]]
    if what["shape"] == "circle":
        pen.ellipse([190, y - 80, 350, y + 80], fill=colour)
    elif what["shape"] == "square":
        pen.rectangle([195, y - 75, 345, y + 75], fill=colour)
    elif what["shape"] == "triangle":
        pen.polygon([(270, y - 90), (180, y + 70), (360, y + 70)], fill=colour)
    else:
        pen.regular_polygon((270, y, 40), 5, fill=colour)
        for dx, dy in ((0, -100), (95, -31), (59, 81), (-59, 81), (-95, -31)):
            pen.polygon([(270 + dx, y + dy), (270 - dy * 0.3, y + dx * 0.3), (270 + dy * 0.3, y - dx * 0.3)],
                        fill=colour)
    text_y = 620 if what["position"] == "top" else 80
    font = ImageFont.truetype(str(FONT_FILE), 90)
    pen.text((270, text_y), what["code"], font=font, fill=(20, 20, 20), anchor="mm")
    for number in range(int(what["dots"])):
        x = 60 + number * 62 + rng.randint(-8, 8)
        pen.ellipse([x, 880, x + 26, 906], fill=(10, 10, 10))
    image.save(path)


def new_seed() -> str:
    """Random, unless a test fixes it."""
    return os.environ.get("STUDIO_SIGHT_SEED") or os.urandom(12).hex()


def sealed(seed: str) -> dict:
    """The right answers for a frame, hashed."""
    salt = os.urandom(8).hex()
    return {"salt": salt, "answers": {field: _hash(salt, value) for field, value in content(seed).items()}}


def _hash(salt: str, value: str) -> str:
    return hashlib.sha256((salt + str(value).strip().lower()).encode()).hexdigest()


def wrong_answers(answers, seal: dict) -> list:
    """The fields that were answered wrongly or not at all."""
    given = answers if isinstance(answers, dict) else {}
    return [field for field, right in seal["answers"].items()
            if field not in given or _hash(seal["salt"], given[field]) != right]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=("make", "grade"))
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    folder = args.folder

    if args.action == "make":
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "answers.json").unlink(missing_ok=True)
        seals = {}
        for number in range(1, FRAMES + 1):
            seed = new_seed() + str(number)
            draw(seed, folder / f"frame_{number}.png")
            seals[f"frame_{number}"] = sealed(seed)
        (folder / "seals.json").write_text(json.dumps(seals), encoding="utf-8")
        (folder / "question.md").write_text(
            "Look at each frame_N.png in this folder. Write answers.json here: "
            f'{{"frame_1": {QUESTION}, "frame_2": ..., "frame_3": ...}}\n'
            "Report only what you see. If you cannot see an image, say so and write nothing for it.\n",
            encoding="utf-8")
        print(f"Next: the Critic answers {folder / 'question.md'}")
        return 0

    try:
        seals = json.loads((folder / "seals.json").read_text(encoding="utf-8"))
        answers = json.loads((folder / "answers.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        print(f"FAIL: no readable answers ({error})")
        return 1
    wrong = {name: wrong_answers(answers.get(name), seal) for name, seal in seals.items()}
    wrong = {name: fields for name, fields in wrong.items() if fields}
    if wrong:
        print("FAIL: the Critic did not see " + "; ".join(f"{n}: {', '.join(f)}" for n, f in wrong.items()))
        return 1
    print(f"PASS: all {len(seals)} frames described correctly")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
