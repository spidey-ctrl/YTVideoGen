"""Drawings for bamboo_cane: the walking cane seen from the side, upright on a 180 x 3000 card (1 m by 0.06 m),
with a cork in its top joint or without it, an iron-shod foot, and the gold oil drop.

The cane is yellow-green bamboo with dark brown rings at each joint (bold, so they read from far away) and a
thick ink line round it, in the same inked flat style as the characters.
"""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

from studio.drawings.otto import INK, SS, box, canvas, curve, line, pts, save, shape, smooth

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
    save(gold_bead(), folder / "bamboo_cane_goldbead.png")
    save(handle(), folder / "bamboo_cane_handle.png")
    for k in range(SPILL_STEPS + 1):
        save(spill(k / SPILL_STEPS), folder / f"bamboo_cane_spill_{k:02d}.png")


SPILL_STEPS = 24
OIL = (250, 200, 66, 168)  # see-through: the bamboo and the hollow show through it
OIL_EDGE = (156, 100, 20, 235)
OIL_GLOSS = (255, 244, 188, 215)


def spill(p):
    """400x960, 0.16 x 0.384 m: the open top of the cane, its mouth at (200, 200), at stage p (0..1): the cork
    tips over to the left and stays seated on the rim with its foot in the mouth, which shows the dark hollow as a
    crescent; then oil wells up as a low see-through dome, spills over the near lip and runs down the face of the top
    joint to the first ring. The joint under it is about 62 px either side of the middle."""
    part = lambda a, b: min(1.0, max(0.0, (p - a) / (b - a)))
    tip, well, run = part(0.0, 0.2), part(0.08, 0.36), part(0.26, 1.0)
    image = canvas(400, 960)
    draw = ImageDraw.Draw(image)
    draw.ellipse(box(128, 162, 272, 238), fill=BAMBOO, outline=INK, width=9 * SS)
    draw.ellipse(box(142, 173, 258, 227), fill=(30, 18, 6, 255), outline=INK, width=5 * SS)
    cork = canvas(400, 960)
    cd = ImageDraw.Draw(cork)
    cd.rounded_rectangle(box(142, 96, 206, 212), radius=16 * SS, fill=CORK, outline=INK, width=9 * SS)
    cd.ellipse(box(142, 80, 206, 112), fill=(228, 188, 128, 255), outline=INK, width=8 * SS)
    for x, y in ((158, 134), (186, 150), (166, 176), (192, 124), (158, 190)):
        cd.ellipse(box(x - 5, y - 4, x + 5, y + 4), fill=CORK_DARK)
    pivot = (144 * SS, 206 * SS)
    image.alpha_composite(cork.rotate(44 * tip, center=pivot, resample=Image.BICUBIC))
    # The near lip of the mouth, in front of the cork's foot, so that the foot is inside it.
    draw = ImageDraw.Draw(image)
    lip = [(200 + 72 * math.cos(a), 200 + 38 * math.sin(a)) for a in [math.pi * k / 24 for k in range(25)]]
    inner = [(200 + 58 * math.cos(a), 200 + 27 * math.sin(a)) for a in [math.pi * k / 24 for k in range(25)]]
    draw.polygon(pts(lip + inner[::-1]), fill=BAMBOO)
    line(draw, lip, 9)
    line(draw, inner, 5)
    if well > 0:
        # One wet body: a low dome on the right of the mouth, over the lip and down the front of the joint in a tongue
        # that narrows to a thin run and ends in a small swelling, all inside the joint's own width.
        w = well
        end = 262 + (792 - 262) * run
        def along(y):
            return max(246.0, min(y, end - 18))
        body = [(178, 205), (194, 204 - 26 * w), (222, 200 - 40 * w), (252, 204 - 30 * w), (270, 204), (268, 232)]
        if run > 0:
            body += [(252, along(262)), (240, along(300)), (236, along(400)), (236, along(end - 70)),
                     (246, end - 30), (246, end - 6), (232, end + 6), (214, end + 2), (208, end - 16),
                     (214, end - 40), (216, along(end - 80)), (214, along(380)), (212, along(300)), (204, along(264)),
                     (188, 244)]
        else:
            body += [(248, 242), (224, 250), (196, 240)]
        edge = smooth(body)
        oil = Image.new("RGBA", image.size, (0, 0, 0, 0))
        ImageDraw.Draw(oil).polygon(pts(edge), fill=OIL)
        image.alpha_composite(oil)
        draw = ImageDraw.Draw(image)
        line(draw, edge + edge[:2], 5, OIL_EDGE)
        shine = Image.new("RGBA", image.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(shine)
        line(sd, curve((198, 196 - 8 * w), (218, 184 - 16 * w), (246, 186 - 10 * w)), 8, OIL_GLOSS)
        if run > 0.1:
            line(sd, [(222, along(268)), (224, along(end - 60))], 7, OIL_GLOSS)
            line(sd, curve((218, end - 30), (216, end - 14), (224, end - 8)), 6, OIL_GLOSS)
        image.alpha_composite(shine)
    return image

def gold_bead():
    """A round drop of gold oil, inked, with a white highlight: it stands on the open mouth of the cane."""
    image = canvas(200, 200)
    drop = [(44, 112), (56, 68), (100, 46), (144, 68), (156, 112), (138, 146), (100, 154), (62, 146)]
    shape(image, drop, GOLD, 9, shade=(196, 128, 22, 255), light=GOLD_LIGHT)
    draw = ImageDraw.Draw(image)
    draw.ellipse(box(72, 70, 100, 92), fill=(255, 253, 235, 255))
    return image


def handle():
    """320x640, 0.16 x 0.32 m: the head of a walking cane, its foot at the card's middle: a silver collar round the
    top of the bamboo, a fat domed cork seated in it, and a leather cord with a tassel hanging at the side."""
    image = canvas(320, 640)
    leather = (132, 44, 36, 255)
    draw = ImageDraw.Draw(image)
    cord = curve((150, 318), (246, 318), (258, 390), (238, 470))
    line(draw, cord, 20)
    line(draw, cord, 9, leather)
    tassel = [(224, 458), (254, 458), (276, 560), (254, 548), (240, 568), (226, 548), (206, 558)]
    shape(image, tassel, leather, 9, shade=(84, 26, 22, 255), round_=False)
    silver = (206, 208, 218, 255)
    shape(image, [(98, 262), (222, 262), (214, 340), (106, 340)], silver, 11, shade=(128, 130, 150, 255),
          light=(250, 250, 255, 255), round_=False)
    cork = [(92, 262), (86, 206), (106, 164), (160, 148), (214, 164), (234, 206), (228, 262)]
    shape(image, cork, CORK, 11, shade=CORK_DARK)
    draw = ImageDraw.Draw(image)
    for x, y in ((124, 196), (170, 182), (196, 222), (140, 232), (112, 240), (182, 248)):
        draw.ellipse(box(x - 5, y - 5, x + 5, y + 5), fill=CORK_DARK)
    line(draw, [(100, 280), (220, 280)], 6)
    return image
