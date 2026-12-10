"""Drawings for bamboo_cane: the walking cane seen from the side, upright on a 180 x 3000 card (1 m by 0.06 m),
with a cork in its top joint or without it, an iron-shod foot, and the gold oil drop.

The cane is yellow-green bamboo with dark brown rings at each joint (bold, so they read from far away) and a
thick ink line round it, in the same inked flat style as the characters.
"""

import random

from PIL import Image, ImageDraw, ImageFilter

from studio.drawings.otto import INK, SS, box, canvas, curve, line, pts, save, shape

BAMBOO = (196, 202, 84, 255)
BAMBOO_SHADE = (146, 160, 58, 255)
BAMBOO_LIGHT = (236, 238, 150, 255)
RING = (84, 58, 24, 255)
RING_LIGHT = (140, 100, 44, 255)
CORK = (210, 164, 104, 255)
CORK_DARK = (150, 106, 62, 255)
IRON = (74, 70, 78, 255)
IRON_LIGHT = (146, 142, 154, 255)
GOLD = (240, 182, 44, 255)
GOLD_LIGHT = (255, 230, 130, 255)

W, H = 180, 3000
LEFT, RIGHT = 32, 148  # the shaft's edges
NODES = (900, 1410, 1950, 2490)  # card y of each ring; the top joint is the stretch above the first
TOP = 96  # card y where the top joint's end is


def stick(cork):
    image = canvas(W, H)
    draw = ImageDraw.Draw(image)
    rng = random.Random(11)
    # The shaft: yellow-green with a dark side on the left, a light stripe on the right and fine grain.
    draw.rectangle(box(LEFT, TOP, RIGHT, 2900), fill=BAMBOO)
    draw.rectangle(box(LEFT, TOP, LEFT + 30, 2900), fill=BAMBOO_SHADE)
    draw.rectangle(box(RIGHT - 38, TOP, RIGHT - 26, 2900), fill=BAMBOO_LIGHT)
    for _ in range(150):
        x, y = rng.randint(LEFT + 36, RIGHT - 44), rng.randint(TOP + 20, 2860)
        line(draw, [(x, y), (x + rng.randint(-3, 3), y + rng.randint(40, 150))], 3, (160, 170, 64, 255))
    for x in (LEFT, RIGHT):
        line(draw, [(x, TOP), (x, 2900)], 10)
    # The rings at each joint: a dark band that swells wider than the shaft, with a lighter lip on top.
    for y in NODES:
        band = [(LEFT - 18, y - 46), (90, y - 56), (RIGHT + 18, y - 46), (RIGHT + 22, y + 34), (90, y + 44),
                (LEFT - 22, y + 34)]
        shape(image, band, RING, 9, shade=(40, 26, 10, 255), light=RING_LIGHT)
        draw = ImageDraw.Draw(image)
        line(draw, curve((LEFT, y - 74), (90, y - 82), (RIGHT, y - 74)), 6, BAMBOO_SHADE)
    # Foot: an iron ferrule.
    draw.rounded_rectangle(box(LEFT + 2, 2880, RIGHT - 2, 3000), radius=18 * SS, fill=IRON, outline=INK, width=9 * SS)
    line(draw, [(LEFT + 26, 2900), (LEFT + 26, 2975)], 8, IRON_LIGHT)
    line(draw, [(LEFT + 4, 2884), (RIGHT - 4, 2884)], 10)
    # The top end.
    if cork:
        draw.rounded_rectangle(box(LEFT + 8, 12, RIGHT - 8, TOP + 24), radius=16 * SS, fill=CORK, outline=INK,
                               width=9 * SS)
        for _ in range(26):
            x, y = rng.randint(LEFT + 20, RIGHT - 20), rng.randint(26, TOP + 8)
            draw.ellipse(box(x - 4, y - 3, x + 4, y + 3), fill=CORK_DARK)
        line(draw, [(LEFT + 24, 28), (LEFT + 24, TOP)], 7, (236, 200, 146, 255))
        line(draw, [(LEFT + 8, TOP + 24), (RIGHT - 8, TOP + 24)], 8)
    else:
        # An open mouth: a wide bamboo rim, a deep dark hollow, and a gold ring of oil round the lip.
        draw.ellipse(box(LEFT - 6, TOP - 40, RIGHT + 6, TOP + 40), fill=BAMBOO, outline=INK, width=9 * SS)
        draw.ellipse(box(LEFT + 8, TOP - 28, RIGHT - 8, TOP + 28), fill=GOLD, outline=INK, width=6 * SS)
        draw.ellipse(box(LEFT + 20, TOP - 20, RIGHT - 20, TOP + 20), fill=(34, 20, 8, 255), outline=INK, width=6 * SS)
        line(draw, curve((LEFT + 30, TOP - 8), (90, TOP - 14), (RIGHT - 30, TOP - 8)), 5, (90, 62, 28, 255))
        line(draw, curve((LEFT + 14, TOP - 18), (LEFT + 24, TOP - 26), (LEFT + 44, TOP - 28)), 5, GOLD_LIGHT)
    return image


def cork_loose():
    """The cork on its own, 120 x 160: a tan stopper with a darker top face, grain dots and an ink line."""
    image = canvas(120, 160)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle(box(18, 30, 102, 148), radius=14 * SS, fill=CORK, outline=INK, width=8 * SS)
    draw.ellipse(box(18, 10, 102, 52), fill=(226, 184, 124, 255), outline=INK, width=8 * SS)
    rng = random.Random(3)
    for _ in range(22):
        x, y = rng.randint(30, 90), rng.randint(64, 138)
        draw.ellipse(box(x - 4, y - 3, x + 4, y + 3), fill=CORK_DARK)
    line(draw, [(34, 62), (34, 136)], 6, (240, 208, 152, 255))
    return image


def drop():
    """A gold teardrop, 120 x 180, point up."""
    image = canvas(120, 180)
    body = [(60, 14), (88, 80), (104, 122), (86, 160), (60, 168), (34, 160), (16, 122), (32, 80)]
    shape(image, body, GOLD, 10, shade=(176, 112, 20, 255), light=GOLD_LIGHT)
    draw = ImageDraw.Draw(image)
    line(draw, curve((40, 108), (42, 132), (54, 148)), 7, (255, 244, 190, 255))
    return image


def draw(folder):
    save(stick(True), folder / "bamboo_cane_stick_cork.png")
    save(stick(False), folder / "bamboo_cane_stick_open.png")
    save(drop(), folder / "bamboo_cane_drop.png")
    save(cork_loose(), folder / "bamboo_cane_cork.png")
