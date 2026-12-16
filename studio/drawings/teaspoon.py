"""Drawings for teaspoon: a small silver spoon, drawn big and bold, seen from the side and a little above: a
long handle with a flat rounded end at the left and a pale oval dish at the right. 4000 pixels to the metre
(drawn 1.4 times life size, so that it reads), 1100 x 400.

The gold oil is not drawn here: the rig lays it in the dish as a mesh. DISH below says where the dish is.
"""

import random

from PIL import Image, ImageDraw, ImageFilter

from studio.drawings.otto import INK, SS, WHITE, box, canvas, curve, line, pts, save, shape

SILVER = (204, 210, 222, 255)
SILVER_SHADE = (128, 138, 162, 255)
SILVER_DEEP = (84, 92, 118, 255)
SILVER_LIGHT = (250, 252, 255, 255)

W, H = 1100, 400
DISH = (880, 200, 150, 84)  # centre x, centre y, half width, half height, in pixels
BOWL = (782, 300)  # the middle of the dish in the picture of the spoon on its stone


def spoon():
    image = canvas(W, H)
    # The handle: a long tapered stem, widest at the flat end.
    handle = [(60, 160), (150, 146), (420, 178), (720, 186), (730, 216), (420, 224), (150, 254), (60, 240), (40, 200)]
    shape(image, handle, SILVER, 17, shade=SILVER_SHADE, light=SILVER_LIGHT)
    # The bowl: a rounded teardrop that is a little pointed at the lip.
    bowl = [(690, 200), (720, 150), (800, 100), (890, 84), (990, 98), (1062, 150), (1076, 202), (1060, 254), (990, 304),
            (890, 318), (800, 300), (720, 252)]
    shape(image, bowl, SILVER, 18, shade=SILVER_SHADE, light=SILVER_LIGHT)
    draw = ImageDraw.Draw(image)
    cx, cy, rx, ry = DISH
    draw.ellipse(box(cx - rx - 14, cy - ry - 14, cx + rx + 14, cy + ry + 14), fill=SILVER_DEEP, outline=INK, width=9 * SS)
    draw.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=(236, 240, 248, 255), outline=SILVER_SHADE, width=6 * SS)
    # Shine along the handle.
    line(draw, curve((120, 176), (300, 180), (560, 194)), 9, WHITE)
    line(draw, curve((1000, 130), (1040, 160)), 9, WHITE)
    return image


def stone():
    """1100 x 720: a silver teaspoon lying flat on a broad flat stone, seen from above and a little in front, with its
    contact shadow; the stone's near side shows its thickness. The bead of oil is drawn apart (bead), over the bowl,
    whose middle is BOWL."""
    image = canvas(1100, 720)
    draw = ImageDraw.Draw(image)
    cast = Image.new("L", image.size, 0)  # the stone's own shadow on the ground
    ImageDraw.Draw(cast).ellipse(box(40, 470, 1096, 712), fill=130)
    ground = Image.new("RGBA", image.size, (30, 40, 20, 255))
    ground.putalpha(cast.filter(ImageFilter.GaussianBlur(14 * SS)))
    image = Image.alpha_composite(image, ground)
    draw = ImageDraw.Draw(image)
    top = [(40, 300), (120, 170), (330, 96), (640, 74), (900, 120), (1050, 232), (1062, 362), (952, 500), (700, 570),
           (360, 584), (130, 506), (36, 408)]
    side = [(x, y + 92) for x, y in top]
    shape(image, side, (104, 96, 86, 255), 13, shade=(74, 68, 64, 255), light=(132, 124, 110, 255))
    shape(image, top, (168, 160, 142, 255), 13, shade=(142, 134, 120, 255), light=(196, 188, 168, 255))
    rng = random.Random(7)
    for _ in range(240):
        x, y, r = rng.uniform(110, 990), rng.uniform(140, 540), rng.uniform(2, 7)
        tone = rng.choice(((138, 130, 116, 255), (190, 182, 164, 255), (120, 112, 100, 255)))
        draw.ellipse(box(x - r, y - r * 0.6, x + r, y + r * 0.6), fill=tone)
    for crack in (((130, 250), (220, 280), (262, 262)), ((900, 470), (940, 420), (1010, 410)), ((640, 110), (668, 150))):
        line(draw, list(crack), 5, (104, 96, 86, 255))
    for x, y, rx in ((190, 500, 46), (820, 545, 62), (970, 440, 30)):  # a little moss at the rim
        draw.ellipse(box(x - rx, y - rx * 0.36, x + rx, y + rx * 0.36), fill=(112, 134, 66, 255))
    # the contact shadow, just under and to the right of the spoon
    soft = Image.new("L", image.size, 0)
    d = ImageDraw.Draw(soft)
    d.polygon(pts([(120, 440), (172, 404), (600, 340), (640, 372), (182, 462), (140, 470)]), fill=150)
    d.ellipse(box(578, 218, 984, 456), fill=170)
    soft = soft.filter(ImageFilter.GaussianBlur(11 * SS))
    image = Image.composite(Image.new("RGBA", image.size, (44, 38, 34, 255)), image, soft)
    draw = ImageDraw.Draw(image)
    handle = [(104, 408), (138, 378), (178, 376), (232, 392), (430, 368), (610, 310), (640, 352), (452, 408), (250, 434),
              (196, 462), (146, 466), (108, 444)]
    shape(image, handle, SILVER, 13, shade=SILVER_SHADE, light=SILVER_LIGHT)
    bowl = [(584, 326), (612, 254), (706, 200), (830, 188), (938, 222), (978, 296), (944, 372), (852, 420), (730, 424),
            (634, 394)]
    shape(image, bowl, SILVER, 14, shade=SILVER_SHADE, light=SILVER_LIGHT)
    draw = ImageDraw.Draw(image)
    cx, cy = BOWL
    draw.ellipse(box(cx - 152, cy - 86, cx + 152, cy + 90), fill=SILVER_DEEP, outline=INK, width=7 * SS)
    draw.ellipse(box(cx - 138, cy - 66, cx + 142, cy + 84), fill=(214, 220, 232, 255))
    draw.ellipse(box(cx - 104, cy - 36, cx + 126, cy + 72), fill=(238, 242, 250, 255))
    line(draw, curve((180, 408), (320, 402), (520, 356)), 9, WHITE)
    line(draw, curve((cx - 118, cy + 18), (cx - 90, cy + 52), (cx - 30, cy + 66)), 9, WHITE)
    return image


def bead():
    """256 x 176: one fat bead of gold oil standing in the bowl, with its shine."""
    image = canvas(256, 176)
    draw = ImageDraw.Draw(image)
    draw.ellipse(box(20, 46, 244, 166), fill=(150, 108, 40, 120))
    draw.ellipse(box(22, 16, 232, 156), fill=(232, 182, 58, 255), outline=(128, 86, 28, 255), width=8 * SS)
    draw.ellipse(box(48, 36, 200, 140), fill=(248, 208, 86, 255))
    draw.ellipse(box(92, 92, 196, 138), fill=(255, 236, 150, 255))
    draw.ellipse(box(62, 40, 116, 74), fill=(255, 253, 230, 255))
    draw.ellipse(box(126, 40, 146, 56), fill=(255, 253, 230, 255))
    return image


def droplet():
    """256 x 176, over the same spot as bead but much smaller: a clear drop of oil with the silver showing all round
    and through it, a shadowed far edge, a bright near edge where the light gathers, and one small shine."""
    image = canvas(256, 176)
    shade = Image.new("RGBA", image.size, (0, 0, 0, 0))
    ImageDraw.Draw(shade).ellipse(box(76, 64, 196, 136), fill=(92, 96, 116, 110))
    image.alpha_composite(shade.filter(ImageFilter.GaussianBlur(5 * SS)))
    body = Image.new("RGBA", image.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(body)
    bd.ellipse(box(72, 48, 184, 126), fill=(236, 188, 52, 150), outline=(146, 98, 26, 255), width=5 * SS)
    bd.ellipse(box(92, 86, 172, 118), fill=(255, 232, 130, 190))  # the light gathered at the near side
    image.alpha_composite(body)
    draw = ImageDraw.Draw(image)
    draw.ellipse(box(94, 58, 118, 76), fill=(255, 255, 248, 255))
    return image


def draw(folder):
    save(spoon(), folder / "teaspoon_spoon.png")
    save(stone(), folder / "teaspoon_stone.png")
    save(bead(), folder / "teaspoon_bead.png")
    save(droplet(), folder / "teaspoon_droplet.png")
