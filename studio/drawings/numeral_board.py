"""Drawings for numeral_board: an ink-outlined wooden board on a post, with a big painted white numeral 1, 2 or 3 on its
dark painted face, or three empty painted squares in a row, or a slate in a wooden frame with a chalked year; a red
painted cross (the "didn't" mark) with a thick ink edge, and a puff of dust. Bold shapes, so that they read at a glance.

Files: numeral_board_board_1.png, _board_2.png, _board_3.png, _board_squares.png (900 x 1500, 1000 px to the metre, the
post's foot at the bottom middle), numeral_board_slate.png (800 x 560, a slate with a chalked 1890, no post),
numeral_board_cross.png (400 x 400) and numeral_board_dust.png (256 x 256).
"""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

from studio.drawings.otto import INK, SS, WHITE, box, canvas, curve, line, pts, save, shape, smooth

WOOD = (168, 118, 70, 255)
WOOD_DARK = (110, 72, 42, 255)
WOOD_LIGHT = (214, 164, 104, 255)
FACE = (38, 58, 62, 255)
FACE_LIGHT = (66, 96, 100, 255)
PAINT = (250, 246, 232, 255)
RED = (206, 34, 38, 255)
RED_LIGHT = (244, 96, 84, 255)
SLATE = (46, 52, 58, 255)
SLATE_LIGHT = (84, 92, 100, 255)
CHALK = (240, 240, 232, 255)

SIZE = (900, 1500)
BOARD = (40, 50, 860, 700)  # left, top, right, bottom of the framed board


def _stroke(image, points, width, fill, edge=14):
    """A thick painted stroke with an ink edge."""
    draw = ImageDraw.Draw(image)
    line(draw, points, width + edge * 2, INK)
    line(draw, points, width, fill)


def _numeral(image, n, cx, cy, h, width):
    """A bold painted numeral built from strokes, h tall, centred on (cx, cy)."""
    top, bottom = cy - h / 2, cy + h / 2
    s = h / 2
    if n == 1:
        _stroke(image, [(cx - 0.34 * s, top + 0.42 * s), (cx + 0.2 * s, top)], width, PAINT)
        _stroke(image, [(cx + 0.2 * s, top), (cx + 0.2 * s, bottom)], width, PAINT)
        _stroke(image, [(cx - 0.42 * s, bottom), (cx + 0.82 * s, bottom)], width, PAINT)
    elif n == 2:
        _stroke(image, curve((cx - 0.62 * s, top + 0.5 * s), (cx - 0.5 * s, top + 0.1 * s), (cx, top), (cx + 0.5 * s, top + 0.12 * s),
                             (cx + 0.62 * s, top + 0.62 * s), (cx + 0.3 * s, top + 1.0 * s), (cx - 0.66 * s, bottom - 0.02 * s)),
                width, PAINT)
        _stroke(image, [(cx - 0.66 * s, bottom), (cx + 0.7 * s, bottom)], width, PAINT)
    else:
        _stroke(image, curve((cx - 0.6 * s, top + 0.28 * s), (cx - 0.3 * s, top + 0.02 * s), (cx + 0.3 * s, top + 0.02 * s),
                             (cx + 0.6 * s, top + 0.4 * s), (cx + 0.1 * s, top + 0.92 * s)), width, PAINT)
        _stroke(image, curve((cx + 0.1 * s, top + 0.92 * s), (cx + 0.66 * s, top + 1.3 * s), (cx + 0.64 * s, top + 1.7 * s),
                             (cx + 0.1 * s, bottom - 0.02 * s), (cx - 0.38 * s, bottom - 0.02 * s), (cx - 0.66 * s, bottom - 0.34 * s)),
                width, PAINT)


def _post(image):
    left, right = 392, 508
    post = [(left, 690), (right, 690), (right + 8, 1440), (right - 4, 1478), (left + 6, 1480), (left - 6, 1440)]
    shape(image, post, WOOD, 15, round_=False, shade=WOOD_DARK, light=WOOD_LIGHT)
    draw = ImageDraw.Draw(image)
    rng = random.Random(5)
    for k in range(6):  # grain
        x = left + 20 + k * 16
        line(draw, [(x, 740 + rng.randint(0, 30)), (x + rng.randint(-5, 5), 1400 - rng.randint(0, 80))], 4, WOOD_DARK)
    draw.ellipse(box(430, 1020, 462, 1060), outline=INK, width=5 * SS)  # a knot
    shape(image, [(340, 1478), (390, 1440), (450, 1462), (520, 1438), (570, 1478), (450, 1494)], (96, 130, 60, 255), 10)  # grass at the foot


def _board(number=None, squares=False):
    image = canvas(*SIZE)
    shadow = Image.new("L", image.size, 0)
    ImageDraw.Draw(shadow).ellipse(box(240, 1450, 660, 1498), fill=150)
    layer = Image.new("RGBA", image.size, (20, 16, 10, 255))
    layer.putalpha(shadow.filter(ImageFilter.GaussianBlur(10 * SS)))
    image.alpha_composite(layer)
    _post(image)
    l, t, r, b = BOARD
    frame = [(l, t + 8), (l + 10, t), (r - 10, t), (r, t + 8), (r, b - 8), (r - 10, b), (l + 10, b), (l, b - 8)]
    shape(image, frame, WOOD, 17, round_=False, shade=WOOD_DARK, light=WOOD_LIGHT)
    f = 44
    face = [(l + f, t + f), (r - f, t + f), (r - f, b - f), (l + f, b - f)]
    shape(image, face, FACE, 12, round_=False, shade=(24, 40, 44, 255), light=FACE_LIGHT)
    draw = ImageDraw.Draw(image)
    for x in (l + 280, l + 540):  # plank seams in the frame edge
        line(draw, [(x, t + 4), (x, t + f - 4)], 5, WOOD_DARK)
        line(draw, [(x, b - f + 4), (x, b - 4)], 5, WOOD_DARK)
    for x, y in ((l + 22, t + 24), (r - 22, t + 24), (l + 22, b - 24), (r - 22, b - 24)):
        draw.ellipse(box(x - 8, y - 8, x + 8, y + 8), fill=WOOD_DARK, outline=INK, width=4 * SS)
    cx, cy = (l + r) / 2, (t + b) / 2
    if number:
        _numeral(image, number, cx, cy + 4, 440, 74)
    if squares:
        for k in range(3):
            x = l + f + 70 + k * 228
            _stroke(image, [(x, cy - 90), (x + 150, cy - 90), (x + 150, cy + 90), (x, cy + 90), (x, cy - 90)], 18, PAINT, 8)
    return image


def board(number):
    return _board(number=number)


def board_tall(number):
    """The same board, much taller, with a numeral that fills it, on a short post."""
    image = canvas(*SIZE)
    shape(image, [(392, 1270), (508, 1270), (516, 1450), (504, 1478), (398, 1480), (386, 1450)], WOOD, 15, round_=False,
          shade=WOOD_DARK, light=WOOD_LIGHT)
    shape(image, [(340, 1478), (390, 1440), (450, 1462), (520, 1438), (570, 1478), (450, 1494)], (96, 130, 60, 255), 10)
    l, t, r, b = 40, 40, 860, 1280
    frame = [(l, t + 8), (l + 10, t), (r - 10, t), (r, t + 8), (r, b - 8), (r - 10, b), (l + 10, b), (l, b - 8)]
    shape(image, frame, WOOD, 17, round_=False, shade=WOOD_DARK, light=WOOD_LIGHT)
    f = 44
    shape(image, [(l + f, t + f), (r - f, t + f), (r - f, b - f), (l + f, b - f)], FACE, 12, round_=False, shade=(24, 40, 44, 255),
          light=FACE_LIGHT)
    draw = ImageDraw.Draw(image)
    for x, y in ((l + 22, t + 24), (r - 22, t + 24), (l + 22, b - 24), (r - 22, b - 24)):
        draw.ellipse(box(x - 8, y - 8, x + 8, y + 8), fill=WOOD_DARK, outline=INK, width=4 * SS)
    _numeral(image, number, (l + r) / 2 - (20 if number == 1 else 0), (t + b) / 2, {1: 820, 2: 800, 3: 800}[number], 108)
    return image


def squares():
    return _board(squares=True)


def slate():
    """800 x 560: a slate in a wooden frame with a chalked 1890."""
    image = canvas(800, 560)
    frame = [(14, 22), (30, 8), (770, 8), (786, 22), (786, 538), (770, 552), (30, 552), (14, 538)]
    shape(image, frame, WOOD, 17, round_=False, shade=WOOD_DARK, light=WOOD_LIGHT)
    shape(image, [(52, 50), (748, 50), (748, 510), (52, 510)], SLATE, 12, round_=False, shade=(30, 34, 40, 255), light=SLATE_LIGHT)
    draw = ImageDraw.Draw(image)
    rng = random.Random(9)
    for _ in range(26):  # faint wiped chalk
        x, y = rng.randint(90, 700), rng.randint(80, 480)
        line(draw, [(x, y), (x + rng.randint(30, 110), y + rng.randint(-20, 20))], 10, (70, 78, 84, 255))
    # 1890 in chalk: four strokes-built numerals, each 190 wide
    for k, ch in enumerate("1890"):
        cx = 150 + k * 166
        _chalk_digit(image, ch, cx, 280, 260)
    return image


def _chalk_digit(image, ch, cx, cy, h):
    s = h / 2
    top, bottom = cy - s, cy + s
    w = 26

    def stroke(points):
        line(ImageDraw.Draw(image), points, w, CHALK)

    if ch == "1":
        stroke([(cx - 0.3 * s, top + 0.4 * s), (cx + 0.15 * s, top)]); stroke([(cx + 0.15 * s, top), (cx + 0.15 * s, bottom)])
    elif ch == "8":
        stroke(smooth([(cx, top), (cx + 0.5 * s, top + 0.25 * s), (cx, top + 0.95 * s), (cx - 0.5 * s, top + 0.25 * s)]) )
        stroke(smooth([(cx, top + 0.95 * s), (cx + 0.6 * s, top + 1.45 * s), (cx, bottom), (cx - 0.6 * s, top + 1.45 * s)]))
    elif ch == "9":
        stroke(smooth([(cx, top), (cx + 0.5 * s, top + 0.45 * s), (cx, top + 0.95 * s), (cx - 0.5 * s, top + 0.45 * s)]))
        stroke(curve((cx + 0.5 * s, top + 0.45 * s), (cx + 0.5 * s, top + 1.1 * s), (cx + 0.2 * s, bottom - 0.05 * s), (cx - 0.4 * s, bottom - 0.15 * s)))
    else:  # 0
        stroke(smooth([(cx, top), (cx + 0.55 * s, top + 0.5 * s), (cx + 0.55 * s, top + 1.5 * s), (cx, bottom),
                       (cx - 0.55 * s, top + 1.5 * s), (cx - 0.55 * s, top + 0.5 * s)]))


def cross():
    """400 x 400: a red painted cross (an X) with a thick ink edge and a light edge on its upper left."""
    image = canvas(400, 400)
    a, b = (92, 92), (308, 308)
    c, d = (308, 92), (92, 308)
    for p, q in ((a, b), (c, d)):
        _stroke(image, [p, q], 62, RED, 16)
    draw = ImageDraw.Draw(image)
    for p, q in ((a, b), (c, d)):
        line(draw, [(p[0] - 6, p[1] - 2), ((p[0] + q[0]) / 2 - 8, (p[1] + q[1]) / 2 - 4)], 10, RED_LIGHT)
    return image


def dust():
    """256 x 256: a soft puff of pale dust."""
    image = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    mask = Image.new("L", image.size, 0)
    d = ImageDraw.Draw(mask)
    for x, y, r in ((128, 150, 70), (82, 140, 48), (176, 138, 52), (112, 100, 46), (150, 104, 40)):
        d.ellipse([x - r, y - r, x + r, y + r], fill=210)
    layer = Image.new("RGBA", image.size, (224, 214, 190, 255))
    layer.putalpha(mask.filter(ImageFilter.GaussianBlur(10)))
    return layer


def draw(folder):
    for n in (1, 2, 3):
        save(board(n), folder / f"numeral_board_board_{n}.png")
        save(board_tall(n), folder / f"numeral_board_board_{n}_tall.png")
    save(squares(), folder / "numeral_board_board_squares.png")
    save(slate(), folder / "numeral_board_slate.png")
    save(cross(), folder / "numeral_board_cross.png")
    dust().save(folder / "numeral_board_dust.png")
