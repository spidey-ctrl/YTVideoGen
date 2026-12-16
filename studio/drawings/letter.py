"""Drawings for letter: a folded sheet with a red wax seal, the same sheet half unfolded and fully open with lines
of unreadable squiggled handwriting, a printed page of dark type lines, a goose quill and an ink pot with a quill
in it. Bold ink outlines and big shapes, so that they read from far away.

2000 pixels to the metre. Pictures: letter_folded, letter_half, letter_open, letter_printed, letter_quill,
letter_inkpot.
"""

import math
import random

from PIL import ImageDraw

from studio.drawings.otto import INK, SS, WHITE, box, canvas, curve, line, pts, save, shape

PAPER = (248, 240, 216, 255)
PAPER_SHADE = (212, 196, 160, 255)
PAPER_LIGHT = (255, 252, 238, 255)
PAPER_BACK = (226, 212, 176, 255)
HAND = (64, 40, 34, 255)
WAX = (196, 36, 40, 255)
WAX_DARK = (128, 20, 28, 255)
WAX_LIGHT = (244, 104, 96, 255)
BLACK = (34, 28, 32, 255)

SIZES = {"folded": (520, 360), "half": (680, 600), "open": (680, 880), "printed": (680, 880), "quill": (200, 920),
         "inkpot": (320, 700)}


def _edge(w, h, rng, wobble=5):
    """A sheet's outline with slightly uneven edges."""
    out = []
    n = 10
    for x, y, dx, dy in ((0, 0, 1, 0), (w, 0, 0, 1), (w, h, -1, 0), (0, h, 0, -1)):
        for i in range(n):
            u = i / n
            out.append((x + dx * w * u * (1 if dx else 0) + dy * 0, y + dy * h * u * (1 if dy else 0)))
    return [(x + rng.uniform(-wobble, wobble), y + rng.uniform(-wobble, wobble)) for x, y in out]


def _sheet(w, h, seed, margin=14):
    """A sheet of paper filling the picture: cream, a shaded lower right, a curled top-right corner, ink edge."""
    rng = random.Random(seed)
    image = canvas(w, h)
    body = [(margin + x, margin + y) for x, y in _edge(w - 2 * margin, h - 2 * margin, rng)]
    draw = shape(image, body, PAPER, 15, shade=PAPER_SHADE, light=PAPER_LIGHT, round_=False)
    return image, draw, rng


def _squiggle_line(draw, x0, x1, y, rng, height=22, width=6):
    """One line of handwriting: a run of loops and strokes with gaps between the words, not readable."""
    x = x0
    while x < x1:
        word = rng.randint(50, 150)
        end = min(x + word, x1)
        points = []
        px = x
        while px < end:
            points.append((px, y + rng.uniform(-height * 0.5, height * 0.5)))
            px += rng.uniform(9, 17)
        if len(points) > 2:
            line(draw, points, width, HAND)
            for k in range(0, len(points) - 1, 3):  # tall loops and tails
                bx, by = points[k]
                line(draw, curve((bx, by), (bx + 7, by - height * rng.uniform(0.8, 1.4)), (bx + 15, by + height * 0.2)),
                     width - 1, HAND)
        x = end + rng.randint(16, 30)


def _text(draw, w, top, rows, rng, left=70, right=70, gap=58, indent=True):
    for i in range(rows):
        x0 = left + (60 if indent and i == 0 else 0)
        x1 = w - right - (rng.randint(0, 110) if i in (rows - 1,) or rng.random() < 0.15 else 0)
        _squiggle_line(draw, x0, x1 - (200 if i == rows - 1 else 0), top + i * gap, rng)


def folded():
    w, h = SIZES["folded"]
    image, draw, rng = _sheet(w, h, 3)
    # The flap folded over from the top and the two side folds, meeting at the seal.
    flap = [(30, 30), (w - 30, 30), (w // 2 + 40, h * 0.62), (w // 2 - 40, h * 0.62)]
    shape(image, flap, PAPER_BACK, 11, round_=False, shade=PAPER_SHADE)
    draw = ImageDraw.Draw(image)
    line(draw, [(30, 30), (w // 2 - 10, h * 0.66), (30, h - 30)], 8, HAND)
    line(draw, [(w - 30, 30), (w // 2 + 10, h * 0.66), (w - 30, h - 30)], 8, HAND)
    # The address, lines of squiggles low on the sheet.
    for i in range(2):
        _squiggle_line(draw, 120, w - 120, h - 90 + i * 40, rng, height=18, width=6)
    # The red wax seal: a drip, a dark rim, a lighter dome and a stamped ring.
    cx, cy = w // 2, int(h * 0.62)
    drip = [(cx - 24, cy + 30), (cx - 14, cy + 78), (cx + 4, cy + 84), (cx + 14, cy + 36)]
    shape(image, drip, WAX, 11, shade=WAX_DARK)
    blob = [(cx + (70 + 6 * math.sin(a * 5)) * math.cos(a), cy + (66 + 6 * math.sin(a * 5)) * math.sin(a))
            for a in (i * math.tau / 28 for i in range(28))]
    shape(image, blob, WAX, 14, shade=WAX_DARK, light=WAX_LIGHT)
    draw = ImageDraw.Draw(image)
    draw.ellipse(box(cx - 40, cy - 38, cx + 40, cy + 38), outline=WAX_DARK, width=7 * SS)
    line(draw, curve((cx - 18, cy + 10), (cx, cy - 22), (cx + 18, cy + 10)), 8, WAX_DARK)
    line(draw, curve((cx - 44, cy - 30), (cx - 26, cy - 50), (cx - 6, cy - 56)), 8, WAX_LIGHT)
    return image


def half():
    """Unfolding: the lower part of the sheet shows writing, the top is turned back (its paper's other side)."""
    w, h = SIZES["half"]
    image, draw, rng = _sheet(w, h, 5)
    _text(draw, w, 300, 5, rng)
    strip = [(20, 20), (w - 20, 20), (w - 48, 240), (48, 252)]
    shape(image, strip, PAPER_BACK, 13, round_=False, shade=PAPER_SHADE)
    draw = ImageDraw.Draw(image)
    for y in (80, 130, 180):
        _squiggle_line(draw, 110, w - 110, y, rng, height=16, width=5)
    cx, cy = w // 2, 140
    shape(image, [(cx + (46 + 4 * math.sin(a * 4)) * math.cos(a), cy + (44 + 4 * math.sin(a * 4)) * math.sin(a))
                  for a in (i * math.tau / 24 for i in range(24))], WAX, 11, shade=WAX_DARK, light=WAX_LIGHT)
    return image


def opened():
    w, h = SIZES["open"]
    image, draw, rng = _sheet(w, h, 7)
    line(draw, [(w * 0.18, 60), (w * 0.18, h - 60)], 4, (220, 204, 170, 255))
    _squiggle_line(draw, w // 2 - 100, w // 2 + 160, 110, rng, height=26, width=8)  # the heading, bigger
    _text(draw, w, 190, 10, rng, gap=56)
    # The signature, a long flourish low at the right.
    line(draw, curve((w - 330, h - 110), (w - 270, h - 160), (w - 220, h - 100), (w - 150, h - 140), (w - 90, h - 110)), 9, HAND)
    line(draw, curve((w - 300, h - 90), (w - 200, h - 80), (w - 110, h - 94)), 6, HAND)
    # The crease of the fold across the middle.
    line(draw, [(24, h // 2), (w - 24, h // 2 + 6)], 5, PAPER_SHADE)
    return image


def page(lines):
    """The written page Franklin reads: big bold lines of squiggles, `lines` of them."""
    w, h = SIZES["open"]
    image, draw, rng = _sheet(w, h, 7)
    for k in range(lines):
        short = 150 if k == 6 else 0
        _squiggle_line(draw, 80, w - 80 - short, 130 + k * 105, rng, height=40, width=13)
    return image


def writing(halves):
    """The page as it is being written: the first `halves` half lines of page(7)'s sheet, the last one growing."""
    w, h = SIZES["open"]
    image, draw_, rng = _sheet(w, h, 7)
    for k in range(halves):
        line_no, side = divmod(k, 2)
        x0 = 80 if side == 0 else w // 2 + 10
        _squiggle_line(draw_, x0, x0 + 250, 130 + line_no * 105, rng, height=40, width=13)
    return image


PEN_STEPS, PEN_LINES = 48, 3


def pen(step):
    """The page under a moving nib: PEN_LINES long lines written left to right, `step` of PEN_STEPS of the way
    through. Nothing is written right of the nib or below its line. The nib's place is in studio/blender/letter.py."""
    w, h = SIZES["open"]
    image, _, _rng = _sheet(w, h, 7)
    done = step / PEN_STEPS * PEN_LINES
    for k in range(PEN_LINES):
        share = min(1.0, done - k)
        if share <= 0:
            break
        ink = canvas(w, h)
        _squiggle_line(ImageDraw.Draw(ink), 80, 600, 190 + k * 170, random.Random(31 + k), height=54, width=16)
        image.alpha_composite(ink.crop((0, 0, int((80 + 520 * share) * SS), h * SS)), (0, 0))
    return image


def printed():
    w, h = SIZES["printed"]
    image, draw, rng = _sheet(w, h, 9)
    # Title block: a thick rule over a heavy black line of capitals over a thin rule.
    draw.rectangle(box(70, 80, w - 70, 100), fill=BLACK)
    for x in range(90, w - 140, 54):
        draw.rectangle(box(x, 120, x + rng.randint(30, 46), 168), fill=BLACK)
    draw.rectangle(box(70, 190, w - 70, 200), fill=BLACK)
    # Columns of type: runs of small dark blocks that read as lines of print.
    for col_x0, col_x1 in ((70, w // 2 - 20), (w // 2 + 20, w - 70)):
        y = 240
        while y < h - 150:
            x = col_x0
            while x < col_x1 - 12:
                run = min(rng.randint(14, 40), col_x1 - x)
                draw.rectangle(box(x, y, x + run, y + 14), fill=BLACK)
                x += run + rng.randint(8, 14)
            y += 30
            if rng.random() < 0.09:
                y += 26
    # A drop capital and a small woodcut at the foot.
    draw.rectangle(box(70, 240, 140, 330), fill=BLACK)
    draw.rectangle(box(88, 258, 122, 312), fill=PAPER)
    shape(image, [(w // 2 - 70, h - 90), (w // 2, h - 150), (w // 2 + 70, h - 90), (w // 2, h - 60)], BLACK, 0, round_=False)
    return image


def quill():
    """A big goose feather, upright, its inky point at the bottom: 200 x 920."""
    w, h = SIZES["quill"]
    image = canvas(w, h)
    vane = [(100, 30), (150, 110), (176, 260), (160, 440), (120, 560), (96, 560), (70, 440), (50, 300), (62, 130)]
    shape(image, vane, PAPER_LIGHT, 13, shade=(200, 196, 214, 255), light=WHITE)
    draw = ImageDraw.Draw(image)
    for y in range(110, 540, 34):  # barbs
        line(draw, [(98, y + 24), (166 - abs(y - 300) * 0.12, y - 14)], 5, (170, 164, 190, 255))
        line(draw, [(98, y + 24), (58 + abs(y - 300) * 0.1, y - 12)], 5, (170, 164, 190, 255))
    shaft = [(92, 40), (106, 40), (108, 700), (96, 880), (88, 700)]
    shape(image, shaft, (236, 218, 176, 255), 11, round_=False)
    shape(image, [(88, 820), (108, 820), (98, 900)], BLACK, 8, round_=False)
    return image


def inkpot(feather_in=True):
    """A squat dark glass ink pot with a brass collar and a quill stuck in it: 320 x 700."""
    w, h = SIZES["inkpot"]
    image = canvas(w, h)
    if feather_in:
        feather = quill()
        # The feather, tilted, stands out of the pot's neck.
        rot = feather.rotate(12, expand=True, resample=3)
        rot = rot.resize((rot.width * 46 // 100, rot.height * 46 // 100))
        # Put the feather's foot (its bottom middle) in the neck of the pot, at (160, 440).
        foot = (rot.width / 2 + 440 * 0.46 * math.sin(math.radians(12)) * SS, rot.height / 2 + 440 * 0.46 * math.cos(math.radians(12)) * SS)
        image.alpha_composite(rot, (int(160 * SS - foot[0]), int(440 * SS - foot[1])))
    body = [(40, 470), (60, 430), (260, 430), (280, 470), (296, 590), (270, 664), (160, 680), (50, 664), (24, 590)]
    shape(image, body, (44, 46, 82, 255), 16, shade=(18, 18, 40, 255), light=(120, 128, 190, 255))
    draw = ImageDraw.Draw(image)
    collar = [(96, 398), (224, 398), (234, 440), (86, 440)]
    shape(image, collar, (222, 176, 66, 255), 12, round_=False, shade=(150, 108, 30, 255))
    draw = ImageDraw.Draw(image)
    line(draw, curve((70, 520), (66, 580), (84, 630)), 12, (190, 200, 250, 255))
    # Ink drips down the side.
    shape(image, [(220, 442), (236, 470), (234, 540), (216, 556), (206, 500)], BLACK, 0)
    return image


def inkwell():
    """400 x 400: a square clear glass inkwell standing upright: black ink to two thirds, a round brass neck and its
    open mouth, so that it cannot be taken for a box or a pouch."""
    image = canvas(400, 400)
    body = [(50, 170), (100, 138), (300, 138), (350, 170), (356, 356), (330, 384), (70, 384), (44, 356)]
    shape(image, body, (188, 214, 222, 255), 15, round_=False)
    draw = ImageDraw.Draw(image)
    draw.polygon(pts([(68, 236), (332, 236), (336, 350), (318, 366), (82, 366), (64, 350)]), fill=(24, 20, 34, 255))
    line(draw, [(68, 236), (332, 236)], 9)
    line(draw, [(94, 186), (96, 340)], 18, (246, 252, 255, 255))
    line(draw, [(128, 190), (128, 214)], 10, (246, 252, 255, 255))
    neck = [(140, 62), (260, 62), (252, 146), (148, 146)]
    shape(image, neck, (222, 176, 66, 255), 12, round_=False, shade=(150, 108, 30, 255))
    draw = ImageDraw.Draw(image)
    draw.ellipse(box(126, 36, 274, 90), fill=(236, 196, 92, 255), outline=INK, width=11 * SS)
    draw.ellipse(box(154, 49, 246, 78), fill=(20, 16, 28, 255), outline=INK, width=6 * SS)
    return image


def draw(folder):
    for name, make in (("folded", folded), ("half", half), ("open", opened), ("printed", printed), ("quill", quill),
                       ("inkpot", inkpot), ("page_a", lambda: page(6)), ("page_b", lambda: page(7)),
                       *((f"write_{n}", lambda n=n: writing(n)) for n in range(1, 15))):
        save(make(), folder / f"letter_{name}.png")
    for k in range(PEN_STEPS + 1):
        save(pen(k), folder / f"letter_pen_{k:02d}.png")
    save(inkpot(False), folder / "letter_inkpot_empty.png")
    save(inkwell(), folder / "letter_inkwell.png")
