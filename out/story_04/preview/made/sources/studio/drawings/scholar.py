"""Drawings for scholar: an older man in a long black gown, white ruff, skull cap and round spectacles.

Heads by facing, expression and mouth; the gown with its ruff; hands in dark sleeves; shoes, a shadow and
the thick book. The hand drawing is also used by child.py, with other colours.
"""

import functools
import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from studio.drawings.otto import (INK, LINEN, LINEN_SHADE, MOUTH, TONGUE, WHITE, SS, box, canvas, curve, line, pts,
                                  save, shadow as _shadow, shape, smooth)

SKIN = (250, 238, 224, 255)
SKIN_SHADE = (176, 150, 164, 255)
WRINKLE = (150, 118, 124, 255)
GREY = (222, 220, 228, 255)
GREY_DARK = (150, 148, 168, 255)
GOWN = (38, 35, 50, 255)
GOWN_LIGHT = (104, 98, 128, 255)
GOWN_DEEP = (14, 12, 22, 255)
VELVET = (62, 56, 84, 255)
CAP = (30, 28, 38, 255)
CAP_LIGHT = (96, 92, 116, 255)
CORD = (150, 40, 44, 255)
CORD_LIGHT = (222, 96, 84, 255)
GLASS = (206, 232, 244, 120)
BRASS = (222, 176, 66, 255)

FACINGS = {"front": 0, "right": 58, "left": -58}
EXPRESSIONS = ["neutral", "scoff", "indignant", "astonished", "baffled", "peering", "blink"]

CX, CY = 400, 500
RX, RY = 208, 262  # the face is an egg, wider at the brow than at the chin


def _egg():
    out = []
    for i in range(64):
        a = i * math.tau / 64
        x, y = RX * math.cos(a), RY * math.sin(a)
        if y > 0:
            x *= 1 - 0.3 * (y / RY) ** 2
        out.append((CX + x, CY + y))
    return out


def _wisps(image, turn):
    """Thin white hair over the ears, behind the face."""
    s = -turn * 0.45
    for side in (-1, 1):
        x = CX + side * (RX - 8) + s
        tuft = [(x - side * 30, CY - 150), (x + side * 62, CY - 96), (x + side * 92, CY + 10), (x + side * 70, CY + 96),
                (x + side * 100, CY + 168), (x + side * 36, CY + 146), (x - side * 4, CY + 150), (x - side * 40, CY)]
        draw = shape(image, tuft, GREY, 12, shade=GREY_DARK)
        for k in range(3):
            line(draw, curve((x + side * (10 + k * 22), CY - 80), (x + side * (36 + k * 22), CY + 20),
                             (x + side * (24 + k * 24), CY + 120)), 5, GREY_DARK)


def _ears(image, turn):
    s = -turn * 0.3
    for side in (-1, 1):
        x = CX + side * (RX - 4) + s
        ear = [(x + side * dx, CY + 12 + dy) for dx, dy in
               [(-14, -50), (26, -44), (40, 0), (28, 52), (-10, 56), (-20, 0)]]
        draw = shape(image, ear, SKIN, 11, shade=SKIN_SHADE)
        line(draw, curve((x + side * 4, CY - 22), (x + side * 18, CY + 8), (x + side * 6, CY + 34)), 6, WRINKLE)


def _cap(image, turn):
    s = turn * 0.22
    edge = CY - 172
    dome = [(CX + s + x, edge + y) for x, y in
            [(-232, 40), (-228, -44), (-176, -112), (-70, -152), (0, -168), (70, -152), (176, -112), (228, -44),
             (232, 40), (120, 8), (0, 0), (-120, 8)]]
    draw = shape(image, dome, CAP, 15, shade=(10, 8, 16, 255), light=CAP_LIGHT)
    line(draw, curve(*[(CX + s + x, edge + y) for x, y in [(-228, 32), (-110, 4), (0, 0), (110, 4), (228, 32)]]), 20,
         (62, 58, 78, 255))
    line(draw, curve(*[(CX + s + x, edge + y) for x, y in [(-228, 32), (-110, 4), (0, 0), (110, 4), (228, 32)]]), 5, INK)
    knob = (CX + s, edge - 176)
    draw.ellipse(box(knob[0] - 20, knob[1] - 16, knob[0] + 20, knob[1] + 16), fill=CAP, outline=INK, width=8 * SS)


@functools.lru_cache(maxsize=None)
def _bare_head(facing):
    turn = FACINGS[facing]
    image = canvas(800, 900)
    _wisps(image, turn)
    shape(image, _egg(), SKIN, 17, shade=SKIN_SHADE, light=(255, 218, 160, 255))
    _ears(image, turn)
    # Cheek warmth, lines of age and a bony chin, all fixed to the face.
    ex = CX + turn
    for x in (ex - 128, ex + 128):
        blush = Image.new("L", image.size, 0)
        ImageDraw.Draw(blush).ellipse(box(x - 36, CY + 56, x + 36, CY + 100), fill=64)
        layer = Image.new("RGBA", image.size, (226, 110, 108, 255))
        layer.putalpha(blush.filter(ImageFilter.GaussianBlur(14 * SS)))
        image.alpha_composite(layer)
    draw = ImageDraw.Draw(image)
    for side in (-1, 1):
        line(draw, curve((ex + side * 70, CY + 80), (ex + side * 104, CY + 130), (ex + side * 98, CY + 190)), 6, WRINKLE)
        line(draw, curve((ex + side * 150, CY - 50), (ex + side * 176, CY - 30)), 5, WRINKLE)
        line(draw, curve((ex + side * 146, CY - 6), (ex + side * 172, CY + 8)), 5, WRINKLE)
    _cap(image, turn)
    return image


# Height of each brow end above the eye line: left outer, left inner, right inner, right outer.
BROWS = {"neutral": (-92, -98, -98, -92), "scoff": (-86, -84, -128, -108), "indignant": (-112, -70, -70, -112),
         "astonished": (-132, -146, -146, -132), "baffled": (-84, -124, -80, -96), "peering": (-140, -152, -152, -140),
         "blink": (-92, -98, -98, -92)}


def _glasses(image, ex, y, shine=True):
    """Round wire lenses; the glass is a see-through tint laid over the eyes."""
    tint = Image.new("RGBA", image.size, (0, 0, 0, 0))
    td = ImageDraw.Draw(tint)
    for x in (ex - 90, ex + 90):
        td.ellipse(box(x - 66, y - 62, x + 66, y + 62), fill=GLASS)
    image.alpha_composite(tint)
    draw = ImageDraw.Draw(image)
    for x in (ex - 90, ex + 90):
        draw.ellipse(box(x - 66, y - 62, x + 66, y + 62), outline=INK, width=9 * SS)
        if shine:
            line(draw, curve((x - 38, y - 34), (x - 22, y - 46), (x - 4, y - 50)), 7, WHITE)
    line(draw, curve((ex - 28, y - 10), (ex, y - 22), (ex + 28, y - 10)), 9)
    for side in (-1, 1):
        line(draw, [(ex + side * 154, y - 8), (ex + side * 214, y - 20)], 8)


def _eyes(draw, expression, ex, ey):
    pair = ((ex - 90, ey, 1), (ex + 90, ey, -1))
    if expression == "blink":
        for x, y, _ in pair:
            line(draw, curve((x - 38, y - 4), (x, y + 12), (x + 38, y - 4)), 11)
        return
    wide = {"neutral": (40, 26), "scoff": (40, 22), "indignant": (40, 36), "astonished": (46, 52),
            "baffled": (40, 34), "peering": (42, 42)}[expression]
    look = {"scoff": (-8, 8), "baffled": (-12, -12), "astonished": (0, 0), "peering": (0, 2),
            "indignant": (0, 0), "neutral": (0, 4)}[expression]
    pupil = {"astonished": 9, "indignant": 11, "peering": 12}.get(expression, 13)
    for x, y, d in pair:
        draw.ellipse(box(x - wide[0], y - wide[1], x + wide[0], y + wide[1]), fill=WHITE, outline=INK, width=8 * SS)
        px, py = x + look[0], y + look[1]
        draw.ellipse(box(px - pupil, py - pupil, px + pupil, py + pupil), fill=INK)
        draw.ellipse(box(px + 1, py - pupil + 2, px + 7, py - pupil + 8), fill=WHITE)
        if expression == "scoff":  # a heavy lid over the top of the eye
            draw.chord(box(x - wide[0] - 4, y - wide[1] - 4, x + wide[0] + 4, y + wide[1] + 4), 180, 360, fill=SKIN)
            line(draw, [(x - 46, y - 4), (x + 46, y - 4)], 12)
        elif expression == "indignant":
            line(draw, [(x - 46 * d, y - 34), (x + 46 * d, y - 12)], 12)
        elif expression == "neutral":
            line(draw, [(x - 44, y - 12), (x + 44, y - 12)], 10)


def _mouth(image, expression, mouth, mx, my):
    draw = ImageDraw.Draw(image)
    if mouth == "open":
        size = {"astonished": (56, 84), "indignant": (74, 52), "scoff": (46, 36), "baffled": (50, 40),
                "peering": (46, 40)}.get(expression, (46, 38))
        rx, ry = size
        draw.ellipse(box(mx - rx, my - ry * 0.35, mx + rx, my + ry), fill=MOUTH, outline=INK, width=10 * SS)
        if expression in ("indignant", "scoff"):
            # The teeth, cut to the mouth's shape so that no corner shows above it.
            teeth, inside = Image.new("L", image.size, 0), Image.new("L", image.size, 0)
            ImageDraw.Draw(teeth).rectangle(box(mx - rx * 0.78, my - ry * 0.3, mx + rx * 0.78, my + ry * 0.1), fill=255)
            ImageDraw.Draw(inside).ellipse(box(mx - rx, my - ry * 0.35, mx + rx, my + ry), fill=255)
            image.paste(WHITE, (0, 0), ImageChops.darker(teeth, inside))
            draw = ImageDraw.Draw(image)
            line(draw, [(mx - rx * 0.78, my + ry * 0.1), (mx + rx * 0.78, my + ry * 0.1)], 5)
        draw.chord(box(mx - rx * 0.6, my + ry * 0.35, mx + rx * 0.6, my + ry * 0.95), 0, 180, fill=TONGUE)
        draw.ellipse(box(mx - rx, my - ry * 0.35, mx + rx, my + ry), outline=INK, width=10 * SS)
        return
    shapes = {"neutral": [(-44, 8), (0, 14), (44, 6)], "scoff": [(-44, 20), (0, 10), (46, -14)],
              "indignant": [(-46, 20), (0, 4), (46, 20)], "astonished": None,
              "baffled": [(-46, 10), (-14, 22), (16, 4), (46, 16)], "peering": [(-36, 14), (0, 18), (36, 14)],
              "blink": [(-44, 8), (0, 14), (44, 6)]}[expression]
    if shapes is None:
        draw.ellipse(box(mx - 26, my - 8, mx + 26, my + 40), fill=MOUTH, outline=INK, width=9 * SS)
    else:
        line(draw, curve(*[(mx + x, my + y) for x, y in shapes]), 11)


def head(expression, facing, mouth):
    turn = FACINGS[facing]
    image = _bare_head(facing).copy()
    ex, ey = CX + turn, CY - 22
    draw = ImageDraw.Draw(image)
    # The nose: a long soft bulb with a firm line down one side.
    nose = [(ex + x, ey + y) for x, y in [(-12, 40), (22, 66), (36, 112), (6, 136), (-30, 120), (-34, 80)]]
    shape(image, nose, SKIN, 9, shade=SKIN_SHADE, light=(255, 220, 168, 255))
    draw = ImageDraw.Draw(image)
    line(draw, curve((ex - 40, ey + 108), (ex - 20, ey + 128), (ex + 10, ey + 128)), 6, WRINKLE)
    _eyes(draw, expression, ex, ey)
    if expression != "peering":
        _glasses(image, ex, ey)
        draw = ImageDraw.Draw(image)
    lo, li, ri, ro = BROWS[expression]
    for a, b in (((ex - 138, ey + lo), (ex - 34, ey + li)), ((ex + 34, ey + ri), (ex + 138, ey + ro))):
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 8)
        line(draw, curve(a, mid, b), 38, INK)
        line(draw, curve(a, mid, b), 24, GREY)
    if expression == "peering":
        _glasses(image, ex, ey - 112)
        draw = ImageDraw.Draw(image)
    # Forehead lines for the brows that climb.
    if expression in ("astonished", "peering", "baffled", "scoff"):
        for k, y in enumerate((-214, -190)):
            line(draw, curve((ex - 50 + k * 8, ey + y), (ex, ey + y - 8), (ex + 50 - k * 8, ey + y)), 5, WRINKLE)
    _mouth(image, expression, mouth, ex + turn * 0.05, CY + 152)
    line(ImageDraw.Draw(image), curve((ex - 22, CY + 224), (ex, CY + 232), (ex + 22, CY + 224)), 5, WRINKLE)
    return image


def _ruff(draw, cx, cy):
    """A wide pleated white collar seen at a slant, with the neck coming up out of its middle."""
    scallops = 22
    points = []
    for i in range(scallops * 6):
        a = i * math.tau / (scallops * 6)
        bump = 1 + 0.07 * abs(math.sin(a * scallops / 2))
        points.append((cx + 214 * bump * math.cos(a), cy + 70 * bump * math.sin(a)))
    draw.polygon(pts(points), fill=LINEN)
    for i in range(scallops):
        a = i * math.tau / scallops
        line(draw, [(cx + 96 * math.cos(a), cy + 30 * math.sin(a)), (cx + 214 * math.cos(a), cy + 70 * math.sin(a))],
             4, LINEN_SHADE)
    line(draw, points + points[:2], 12)
    draw.ellipse(box(cx - 82, cy - 28, cx + 82, cy + 32), fill=(70, 54, 58, 255), outline=INK, width=8 * SS)


def gown():
    """540x1040: black gown to the ground, wide shoulders, velvet facings, a red cord and the ruff."""
    image = canvas(540, 1040)
    body = [(176, 124), (270, 108), (364, 124), (446, 160), (486, 260), (480, 440), (492, 640), (518, 860), (534, 1000),
            (400, 1024), (270, 1014), (140, 1024), (6, 1000), (22, 860), (48, 640), (60, 440), (54, 260), (94, 160)]
    shape(image, body, GOWN, 0, shade=GOWN_DEEP, light=GOWN_LIGHT)
    draw = ImageDraw.Draw(image)
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).polygon(pts(smooth(body)), fill=255)
    # Velvet facings down the front, folds that fall to the hem, and a sheen along the shoulders.
    for side in (-1, 1):
        x = 270 + side * 36
        facing = [(x, 190), (x + side * 40, 190), (x + side * 56, 640), (x + side * 80, 1010), (x, 1018)]
        shape(image, facing, VELVET, 10, round_=False, shade=GOWN_DEEP)
    line(draw, [(270, 170), (270, 1016)], 8)
    for fold in ((130, 380, 100, 1000), (178, 440, 164, 1010), (402, 440, 420, 1010), (452, 380, 506, 1000)):
        line(draw, curve((fold[0], fold[1]), ((fold[0] + fold[2]) / 2 + 6, (fold[1] + fold[3]) / 2), (fold[2], fold[3])),
             7, (88, 82, 112, 255))
    for y in range(240, 1000, 66):
        draw.ellipse(box(264, y - 8, 276, y + 4), fill=BRASS, outline=INK, width=5 * SS)
    shoulder = Image.new("RGBA", image.size, (0, 0, 0, 0))
    ImageDraw.Draw(shoulder).polygon(pts([(120, 150), (270, 118), (420, 150), (470, 200), (270, 160), (70, 200)]),
                                     fill=(132, 126, 160, 150))
    image.paste(Image.alpha_composite(image, shoulder.filter(ImageFilter.GaussianBlur(6 * SS))), (0, 0), mask)
    draw = ImageDraw.Draw(image)
    line(draw, smooth(body) + smooth(body)[:2], 18)
    # The waist cord and its two tassels.
    cord = curve((60, 600), (170, 628), (270, 618), (372, 628), (480, 600))
    line(draw, cord, 22)
    line(draw, cord, 12, CORD)
    line(draw, [(c[0], c[1] - 3) for c in cord], 4, CORD_LIGHT)
    for x, y in ((330, 626), (356, 628)):
        line(draw, [(x, y), (x + 8, y + 120)], 18)
        line(draw, [(x, y), (x + 8, y + 120)], 8, CORD)
        draw.ellipse(box(x - 4, y + 106, x + 20, y + 142), fill=CORD, outline=INK, width=6 * SS)
    _ruff(draw, 270, 150)
    return image


def hand(pose, skin=SKIN, shade=SKIN_SHADE, sleeve=GOWN, sleeve_light=GOWN_LIGHT, cuff=LINEN, cuff_shade=LINEN_SHADE,
         finger=1.0, creases=True, sleeve_deep=GOWN_DEEP):
    """320x320, wrist at (50, 160) reaching toward +x. studio/blender/scholar.py knows where each touches."""
    image = canvas(320, 320)

    def digit(points, width):
        draw = ImageDraw.Draw(image)
        line(draw, points, width * finger + 20)
        line(draw, points, width * finger, skin)

    if pose == "grip":
        digit(curve((95, 132), (146, 80), (204, 86)), 36)
        shape(image, [(46, 128), (110, 104), (166, 120), (176, 196), (120, 230), (46, 192)], skin, 11, shade=shade)
        for (y, reach), droop in zip(((126, 230), (159, 244), (192, 238), (224, 214)), (12, 16, 18, 18)):
            digit(curve((128, y), (reach - 34, y - 2), (reach, y + droop)), 27)
    elif pose == "cup":
        digit(curve((98, 126), (140, 70), (200, 58)), 34)
        shape(image, [(46, 128), (112, 100), (170, 116), (182, 204), (122, 232), (46, 192)], skin, 11, shade=shade)
        for y, reach in ((124, 268), (157, 286), (190, 280), (222, 250)):
            digit(curve((134, y), (reach - 58, y - 8), (reach - 18, y), (reach, y + 22)), 26)
    elif pose == "point":
        shape(image, [(46, 130), (112, 106), (170, 128), (178, 202), (118, 226), (46, 194)], skin, 11, shade=shade)
        for y in (172, 202):
            digit([(128, y), (186, y + 4), (170, y + 22)], 27)
        digit([(130, 136), (212, 132), (274, 132)], 32)
        digit([(92, 140), (146, 156), (182, 160)], 30)
    elif pose == "open":
        for end in ((258, 72), (294, 120), (296, 176), (262, 228)):
            digit([(150, 150 + (end[1] - 150) * 0.4), end], 34)
        digit([(100, 120), (132, 60), (164, 38)], 36)
        shape(image, [(46, 130), (112, 94), (184, 106), (202, 168), (178, 224), (108, 226), (46, 190)], skin, 0,
              shade=shade)
        line(ImageDraw.Draw(image), curve((124, 208), (96, 168), (106, 124)), 7)
    else:
        draw = shape(image, [(46, 120), (126, 86), (212, 108), (222, 190), (150, 238), (46, 200)], skin, 12, shade=shade)
        for y in (132, 164, 196):
            line(draw, [(168, y), (214, y)], 9)
        digit([(96, 118), (150, 130), (172, 152)], 30)
    if creases:  # knuckle lines on the back of an old hand
        draw = ImageDraw.Draw(image)
        for x, y in ((120, 150), (140, 176)):
            line(draw, [(x, y), (x + 26, y + 4)], 4, WRINKLE)
    # The sleeve's end and a narrow cuff over the wrist where the arm comes in.
    draw = shape(image, [(10, 92), (62, 104), (80, 134), (70, 160), (80, 190), (62, 216), (10, 230), (2, 162)],
                 sleeve, 11, round_=False, shade=sleeve_deep, light=sleeve_light)
    shape(image, [(52, 104), (74, 110), (86, 136), (78, 160), (86, 186), (74, 212), (52, 218), (60, 160)], cuff, 9,
          round_=False, shade=cuff_shade)
    return image


def shoe():
    image = canvas(240, 160)
    draw = shape(image, [(40, 40), (130, 36), (170, 72), (226, 108), (222, 140), (130, 148), (40, 144)],
                 (36, 30, 38, 255), 13, light=(104, 96, 116, 255))
    draw.rounded_rectangle(box(110, 80, 148, 112), radius=5 * SS, fill=BRASS, outline=INK, width=7 * SS)
    return image


def book_cover():
    """320x440: dark leather, gold borders, a boss in the middle."""
    image = canvas(320, 440)
    draw = ImageDraw.Draw(image)
    draw.rectangle(box(0, 0, 320, 440), fill=(104, 58, 38, 255))
    rng = random.Random(8)
    for _ in range(260):  # leather grain
        x, y = rng.randrange(320), rng.randrange(440)
        r = rng.randint(1, 3)
        draw.ellipse(box(x - r, y - r, x + r, y + r), fill=(84 + rng.randint(-10, 10), 44, 28, 255))
    draw.rectangle(box(0, 0, 320, 440), outline=INK, width=14 * SS)
    draw.rectangle(box(22, 22, 298, 418), outline=BRASS, width=8 * SS)
    draw.rectangle(box(40, 40, 280, 400), outline=BRASS, width=4 * SS)
    for y in (110, 330):
        line(draw, [(40, y), (280, y)], 6, BRASS)
    draw.ellipse(box(110, 160, 210, 280), fill=BRASS, outline=INK, width=8 * SS)
    draw.ellipse(box(128, 178, 192, 262), outline=(150, 100, 30, 255), width=6 * SS)
    line(draw, [(24, 24), (24, 416)], 26, (70, 38, 26, 255))  # the spine edge
    return image


def book_pages():
    """320x440: cream pages with printed lines, for the inside of an open book and the page edges."""
    image = canvas(320, 440)
    draw = ImageDraw.Draw(image)
    draw.rectangle(box(0, 0, 320, 440), fill=(246, 234, 204, 255), outline=INK, width=10 * SS)
    rng = random.Random(4)
    for row in range(14):
        y = 50 + row * 26
        x = 34
        while x < 280:
            n = rng.randint(24, 70)
            line(draw, [(x, y), (min(286, x + n), y)], 5, (110, 96, 84, 255))
            x += n + 12
    return image


def draw(folder):
    for facing in FACINGS:
        for expression in EXPRESSIONS:
            for mouth in ("closed", "open"):
                save(head(expression, facing, mouth), folder / f"scholar_head_{facing}_{expression}_{mouth}.png")
    save(gown(), folder / "scholar_gown.png")
    for pose in ("grip", "cup", "point", "open", "fist"):
        save(hand(pose), folder / f"scholar_hand_{pose}.png")
    save(shoe(), folder / "scholar_shoe.png")
    _shadow().save(folder / "scholar_shadow.png")
    save(book_cover(), folder / "scholar_book_cover.png")
    save(book_pages(), folder / "scholar_book_pages.png")
