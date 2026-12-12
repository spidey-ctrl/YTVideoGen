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
    """A round bead of oil, 120 x 180: pale gold with a thin darker rim and a white highlight (no point, no sticker)."""
    image = canvas(120, 180)
    draw = ImageDraw.Draw(image)
    draw.ellipse(box(26, 40, 94, 150), fill=(250, 214, 104, 255), outline=(186, 136, 40, 255), width=4 * SS)
    draw.ellipse(box(36, 52, 66, 108), fill=(255, 238, 168, 255))
    draw.ellipse(box(40, 58, 54, 84), fill=(255, 255, 240, 255))
    return image


def glint():
    """A soft sparkle, 160 x 160: a pale gold glow with a white core and four thin rays, fading to nothing."""
    image = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    glow = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for r, a in ((70, 40), (54, 70), (38, 120), (24, 190), (12, 255)):
        gd.ellipse([80 - r, 80 - r, 80 + r, 80 + r], fill=(255, 232, 140, a))
    glow = glow.filter(ImageFilter.GaussianBlur(7))
    image.alpha_composite(glow)
    rays = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rays)
    rd.polygon([(80, 6), (86, 80), (80, 154), (74, 80)], fill=(255, 250, 220, 230))
    rd.polygon([(6, 80), (80, 74), (154, 80), (80, 86)], fill=(255, 250, 220, 230))
    image.alpha_composite(rays.filter(ImageFilter.GaussianBlur(1.5)))
    ImageDraw.Draw(image).ellipse([70, 70, 90, 90], fill=(255, 255, 250, 255))
    return image


def draw(folder):
    save(stick(True), folder / "bamboo_cane_stick_cork.png")
    save(stick(False), folder / "bamboo_cane_stick_open.png")
    glint().save(folder / "bamboo_cane_glint.png")
    save(drop(), folder / "bamboo_cane_drop.png")
    save(cork_loose(), folder / "bamboo_cane_cork.png")
