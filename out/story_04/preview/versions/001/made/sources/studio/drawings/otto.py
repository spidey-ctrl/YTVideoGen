"""Drawings for otto: heads by facing, expression and mouth, coat, hands, boots and shadow."""

import functools
import math
import random

from PIL import Image, ImageDraw, ImageFilter

SS = 2
INK = (20, 15, 18, 255)
SKIN = (253, 247, 238, 255)
HAIR = (92, 62, 46, 255)
HAIR_DARK = (62, 40, 32, 255)
HAIR_LIGHT = (150, 112, 82, 255)
FELT = (40, 32, 44, 255)
FELT_LIGHT = (78, 64, 84, 255)
PLUME = (196, 44, 44, 255)
PLUME_LIGHT = (240, 112, 84, 255)
GOLD = (232, 178, 56, 255)
GOLD_LIGHT = (255, 228, 130, 255)
COAT = (50, 40, 76, 255)
COAT_LIGHT = (92, 76, 124, 255)
SASH = (168, 36, 48, 255)
LINEN = (250, 247, 238, 255)
LINEN_SHADE = (190, 188, 206, 255)
MOUTH = (98, 24, 34, 255)
TONGUE = (218, 92, 98, 255)
WHITE = (255, 255, 255, 255)

FACINGS = {"front": 0, "right": 58, "left": -58}
EXPRESSIONS = ["neutral", "eager", "delight", "proud_grin", "calm_smile", "raised_eyebrow", "frown",
               "determined", "effort", "surprised", "blink"]


def canvas(w, h):
    return Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))


def save(image, path):
    image.resize((image.width // SS, image.height // SS), Image.Resampling.LANCZOS).save(path)


def pts(points):
    return [(x * SS, y * SS) for x, y in points]


def box(*values):
    return [v * SS for v in values]


def line(draw, points, width, fill=INK):
    p = pts(points)
    draw.line(p, fill=fill, width=int(width * SS), joint="curve")
    r = width * SS / 2
    for x, y in (p[0], p[-1]):
        draw.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def smooth(points, closed=True, steps=8):
    """Catmull-Rom through the points, so drawn shapes have no corners."""
    n, out = len(points), []
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = (points[(i + k) % n] if closed else points[max(0, min(n - 1, i + k))]
                          for k in (-1, 0, 1, 2))
        for s in range(steps):
            u = s / steps
            out.append(tuple(0.5 * (2 * p1[a] + (p2[a] - p0[a]) * u
                                    + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * u * u
                                    + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * u ** 3) for a in (0, 1)))
    if not closed:
        out.append(points[-1])
    return out


def curve(*points):
    return smooth(list(points), closed=False)


def shape(image, points, fill, outline=12, round_=True, shade=None, light=None):
    """A flat inked shape, optionally with a soft shadow on its left and a light on its right."""
    edge = smooth(points) if round_ else list(points)
    ImageDraw.Draw(image).polygon(pts(edge), fill=fill)
    if shade or light:
        mask = Image.new("L", image.size, 0)
        ImageDraw.Draw(mask).polygon(pts(edge), fill=255)
        bounds = mask.getbbox()
        part = mask.crop(bounds)
        empty = Image.new("L", part.size, 0)
        for color, offset in ((shade, (36, -26)), (light, (-24, 14))):
            if color:
                moved = empty.copy()
                moved.paste(part, (offset[0] * SS, offset[1] * SS))
                rim = Image.composite(empty, part, moved).filter(ImageFilter.GaussianBlur(9 * SS))
                layer = Image.new("RGBA", part.size, color)
                layer.putalpha(Image.composite(rim, empty, part))
                image.alpha_composite(layer, bounds[:2])
    draw = ImageDraw.Draw(image)
    if outline:
        line(draw, edge + edge[:2], outline)
    return draw


# Head: 800x900, the face a circle of radius 245 centred on (400, 500).
CX, CY, R = 400, 500, 245


def _back_hair(image, turn):
    rng = random.Random(3)
    s = -turn * 0.45
    mass = [(CX + s + x, CY + y) for x, y in
            [(-150, -210), (-262, -110), (-292, 20), (-270, 110), (-318, 205), (-232, 268), (-128, 232), (0, 150),
             (128, 232), (232, 268), (318, 205), (270, 110), (292, 20), (262, -110), (150, -210)]]
    draw = shape(image, mass, HAIR, 15, shade=(40, 22, 22, 255))
    for side in (-1, 1):
        for i in range(4):
            x = CX + side * 212 + s - 45 + i * 30
            strand = [(x + 18 * math.sin(k * 1.9 + i) + rng.randint(-4, 4), CY - 80 + 76 * k) for k in range(5)]
            line(draw, smooth(strand, closed=False), 7, HAIR_LIGHT if i % 2 else HAIR_DARK)


def _hat(image, turn):
    s = turn * 0.22
    top = CY - 205

    def at(*points):
        return [(CX + s + x, top + y) for x, y in points]

    draw = shape(image, at((110, -66), (205, -175), (305, -150), (352, -40), (322, 18), (296, -52),
                           (232, -85), (150, -30)), PLUME, 12, light=PLUME_LIGHT)
    line(draw, curve(*at((125, -48), (230, -122), (318, -66), (325, -4))), 8, PLUME_LIGHT)
    draw = shape(image, at((-160, 8), (-150, -130), (-90, -175), (80, -178), (148, -135), (162, 8)),
                 FELT, 15, light=FELT_LIGHT, shade=(18, 12, 24, 255))
    line(draw, curve(*at((-156, -36), (0, -18), (158, -38))), 44)
    line(draw, curve(*at((-152, -36), (0, -18), (154, -38))), 27, GOLD)
    draw.rounded_rectangle(box(CX - 30 + s, top - 44, CX + 22 + s, top + 6), radius=8 * SS,
                           fill=GOLD_LIGHT, outline=INK, width=8 * SS)
    shape(image, at((-322, -14), (-240, -12), (-110, -4), (40, -8), (190, -18), (318, -44), (300, 8),
                    (190, 36), (0, 44), (-190, 42), (-304, 22)), FELT, 15, light=FELT_LIGHT)


def _eyes(draw, expression, ex, ey):
    centres = ((ex - 78, ey), (ex + 78, ey))
    if expression == "blink":
        for x, y in centres:
            line(draw, curve((x - 36, y), (x, y + 13), (x + 36, y)), 15)
    elif expression == "proud_grin":
        for x, y in centres:
            line(draw, curve((x - 38, y + 12), (x, y - 18), (x + 38, y + 12)), 18)
    elif expression == "effort":
        for (x, y), d in zip(centres, (1, -1)):
            line(draw, [(x - 32 * d, y - 22), (x + 28 * d, y), (x - 32 * d, y + 20)], 17)
    elif expression in ("eager", "delight", "surprised"):
        tall = {"eager": 42, "delight": 50, "surprised": 52}[expression]
        down = {"eager": 12, "delight": 8, "surprised": 0}[expression]
        pupil = 17 if expression == "surprised" else 25
        for x, y in centres:
            draw.ellipse(box(x - 40, y - tall, x + 40, y + tall), fill=WHITE, outline=INK, width=11 * SS)
            draw.ellipse(box(x - pupil, y + down - pupil, x + pupil, y + down + pupil), fill=INK)
            draw.ellipse(box(x + 3, y + down - pupil + 4, x + 18, y + down - pupil + 19), fill=WHITE)
    else:
        # Lidded eyes, as in the Reference Videos: a flat lid with the pupil hanging under it.
        lids = {"neutral": (0, 0), "calm_smile": (4, 4), "raised_eyebrow": (-6, 6), "frown": (6, 6),
                "determined": (10, 10)}[expression]
        for (x, y), drop, d in zip(centres, lids, (1, -1)):
            slope = 14 * d if expression == "determined" else 0
            draw.chord(box(x - 30, y - 36 + drop, x + 30, y + 32), 0, 180, fill=INK)
            draw.ellipse(box(x + 2, y + 6 + drop / 2, x + 14, y + 18 + drop / 2), fill=WHITE)
            line(draw, [(x - 40, y - 3 + drop - slope), (x + 40, y - 3 + drop + slope)], 15)


# Height of each brow end above the eye line: left outer, left inner, right inner, right outer.
BROWS = {"neutral": (-68, -72, -72, -68), "eager": (-80, -102, -102, -80), "delight": (-102, -132, -132, -102),
         "proud_grin": (-76, -102, -102, -76), "calm_smile": (-66, -78, -78, -66),
         "raised_eyebrow": (-58, -56, -118, -96), "frown": (-80, -50, -50, -80),
         "determined": (-94, -36, -36, -94), "effort": (-86, -42, -42, -86),
         "surprised": (-110, -116, -116, -110), "blink": (-70, -76, -76, -70)}


def _mouth(image, expression, mouth, mx, my):
    draw = ImageDraw.Draw(image)
    if mouth == "open":
        draw.ellipse(box(mx - 48, my - 20, mx + 48, my + 56), fill=MOUTH, outline=INK, width=11 * SS)
        draw.chord(box(mx - 32, my + 12, mx + 32, my + 56), 0, 180, fill=TONGUE)
    elif expression in ("delight", "proud_grin"):
        wide = 94 if expression == "delight" else 82
        grin = smooth([(mx - wide, my - 14), (mx, my - 2), (mx + wide, my - 14), (mx + wide * 0.6, my + 36),
                       (mx, my + 54), (mx - wide * 0.6, my + 36)], steps=10)
        draw.polygon(pts(grin), fill=MOUTH)
        teeth = smooth([(mx - wide + 8, my - 11), (mx, my + 1), (mx + wide - 8, my - 11),
                        (mx + wide * 0.66, my + 18), (mx, my + 29), (mx - wide * 0.66, my + 18)], steps=10)
        draw.polygon(pts(teeth), fill=WHITE)
        line(draw, grin + grin[:2], 11)
    elif expression == "effort":
        draw.rounded_rectangle(box(mx - 60, my - 8, mx + 60, my + 40), radius=22 * SS, fill=WHITE,
                               outline=INK, width=11 * SS)
        line(draw, [(mx - 54, my + 16), (mx + 54, my + 16)], 7)
        for dx in (-28, 2, 32):
            line(draw, [(mx + dx, my - 5), (mx + dx, my + 36)], 6)
    elif expression == "surprised":
        draw.ellipse(box(mx - 24, my - 6, mx + 24, my + 46), fill=MOUTH, outline=INK, width=10 * SS)
    else:
        # A single short line, well clear of the moustache so no white shape is closed in between.
        bend = {"eager": [(-34, 24), (0, 36), (34, 24)], "calm_smile": [(-30, 31), (6, 35), (40, 20)],
                "raised_eyebrow": [(-30, 34), (4, 34), (38, 20)], "frown": [(-32, 40), (0, 26), (32, 40)],
                "determined": [(-32, 32), (0, 28), (32, 32)]}.get(expression, [(-28, 30), (0, 33), (28, 30)])
        line(draw, curve(*[(mx + x, my + y) for x, y in bend]), 12)


@functools.lru_cache(maxsize=None)
def _bare_head(facing):
    """Everything of a head that no expression changes; drawn once per facing."""
    turn = FACINGS[facing]
    image = canvas(800, 900)
    _back_hair(image, turn)
    face = [(CX + R * math.cos(i * math.tau / 48), CY + R * math.sin(i * math.tau / 48)) for i in range(48)]
    shape(image, face, SKIN, 18, shade=(168, 150, 186, 255), light=(255, 214, 148, 255))
    for side in (-1, 1):  # side locks hang over the edge of the face
        x = CX + side * 228 - turn * 0.3
        lock = [(x + side * dx, CY + dy) for dx, dy in
                [(-62, -172), (22, -150), (48, -30), (22, 62), (52, 142), (-4, 168), (-8, 88), (-30, 18),
                 (-14, -70)]]
        draw = shape(image, lock, HAIR, 12, shade=(40, 22, 22, 255))
        line(draw, curve((x - side * 20, CY - 140), (x + side * 14, CY - 40), (x + side * 2, CY + 60),
                         (x + side * 22, CY + 135)), 7, HAIR_LIGHT)
    _hat(image, turn)

    ex, ey = CX + turn, CY - 22
    for x in (ex - 150, ex + 150):
        blush = Image.new("L", image.size, 0)
        ImageDraw.Draw(blush).ellipse(box(x - 40, ey + 52, x + 40, ey + 98), fill=70)
        layer = Image.new("RGBA", image.size, (240, 110, 110, 255))
        layer.putalpha(blush.filter(ImageFilter.GaussianBlur(14 * SS)))
        image.alpha_composite(layer)
    return image


def head(expression, facing, mouth):
    turn = FACINGS[facing]
    image = _bare_head(facing).copy()
    ex, ey = CX + turn, CY - 22
    draw = ImageDraw.Draw(image)
    _eyes(draw, expression, ex, ey)
    lo, li, ri, ro = BROWS[expression]
    lift = -16 if expression in ("delight", "surprised", "eager") else -6
    for a, b in (((ex - 128, ey + lo), (ex - 34, ey + li)), ((ex + 34, ey + ri), (ex + 128, ey + ro))):
        line(draw, curve(a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + lift), b), 24, HAIR_DARK)

    mx, my = CX + turn * 1.05, CY + 112
    beard = [(mx + x, my + y) for x, y in
             [(-74, 70), (-36, 66), (0, 74), (36, 66), (74, 70), (46, 122), (8, 168), (-4, 188), (-18, 160),
              (-50, 120)]]
    draw = shape(image, beard, HAIR, 11, shade=(40, 22, 22, 255))
    for dx in (-24, 2, 28):
        line(draw, [(mx + dx, my + 88), (mx + dx * 0.45, my + 142)], 6, HAIR_LIGHT)
    _mouth(image, expression, mouth, mx, my)
    moustache = [(mx + x, my + y) for x, y in
                 [(0, -52), (52, -46), (96, -26), (134, -52), (130, -8), (92, 4), (44, -8), (0, -20), (-44, -8),
                  (-92, 4), (-130, -8), (-134, -52), (-96, -26), (-52, -46)]]
    draw = shape(image, moustache, HAIR, 10)
    for side in (-1, 1):
        line(draw, curve((mx + side * 14, my - 36), (mx + side * 62, my - 27), (mx + side * 108, my - 14)),
             6, HAIR_LIGHT)
    return image


def _collar(image):
    collar = [(150, 36), (260, 62), (370, 36), (446, 100), (462, 170), (366, 190), (276, 164), (260, 132),
              (244, 164), (154, 190), (58, 170), (74, 100)]
    draw = shape(image, collar, LINEN, 12, round_=False, shade=LINEN_SHADE)
    for x0, x1, y0, y1 in ((66, 150, 162, 182), (162, 240, 182, 160), (280, 358, 160, 182), (370, 454, 182, 162)):
        for k in range(5):
            x, y = x0 + (x1 - x0) * k / 4, y0 + (y1 - y0) * k / 4
            draw.ellipse(box(x - 6, y - 10, x + 6, y + 2), fill=LINEN_SHADE)

def collar_flaps():
    """The outer ends of the collar alone, laid over the tops of the sleeves so that each arm comes
    out from under it. The middle is left out, so it never covers what he holds."""
    image = canvas(520, 740)
    _collar(image)
    image = image.resize((520, 740), Image.Resampling.LANCZOS)
    # Only the alpha is cut, after scaling, so no dark fringe shows along the cut.
    alpha = image.getchannel("A")
    ImageDraw.Draw(alpha).rectangle([196, 0, 324, 740], fill=0)
    image.putalpha(alpha)
    return image


def torso():
    """520x740: knee coat, sash, buttons, wide white collar and the mayor's chain."""
    image = canvas(520, 740)
    body = [(168, 50), (260, 36), (352, 50), (420, 96), (448, 220), (444, 380), (478, 540), (502, 692),
            (400, 718), (260, 704), (120, 718), (18, 692), (42, 540), (76, 380), (72, 220), (100, 96)]
    shape(image, body, COAT, 0, shade=(18, 12, 40, 255), light=COAT_LIGHT)
    # A small woven pattern, so the dark coat is not a flat patch.
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).polygon(pts(smooth(body)), fill=255)
    weave = Image.new("RGBA", image.size, (0, 0, 0, 0))
    wd = ImageDraw.Draw(weave)
    for row, y in enumerate(range(150, 720, 38)):
        for x in range(40 + (row % 2) * 22, 500, 44):
            wd.polygon(pts([(x, y - 9), (x + 6, y), (x, y + 9), (x - 6, y)]), fill=(132, 112, 164, 150))
    image.paste(Image.alpha_composite(image, weave), (0, 0), mask)
    draw = ImageDraw.Draw(image)
    for x in (140, 380):
        line(draw, curve((x, 190), (x + (x - 260) * 0.08, 320), (x + (x - 260) * 0.45, 690)), 9)
    line(draw, [(260, 150), (260, 704)], 52)
    line(draw, [(260, 150), (260, 700)], 34, (34, 26, 54, 255))
    for y in (196, 250, 304, 454, 508, 562, 616, 668):
        draw.ellipse(box(244, y - 16, 276, y + 16), fill=GOLD, outline=INK, width=7 * SS)
        draw.ellipse(box(252, y - 9, 262, y + 1), fill=GOLD_LIGHT)
    sash = [(80, 346), (260, 366), (440, 346), (446, 398), (260, 422), (74, 398)]
    draw = shape(image, sash, SASH, 11, round_=False, shade=(96, 14, 28, 255), light=(230, 92, 80, 255))
    draw.rounded_rectangle(box(226, 360, 294, 424), radius=10 * SS, fill=GOLD, outline=INK, width=9 * SS)
    draw.rounded_rectangle(box(244, 376, 276, 408), radius=6 * SS, fill=SASH, outline=INK, width=6 * SS)
    hem = curve((30, 668), (130, 690), (260, 676), (390, 690), (490, 668))
    line(draw, hem, 24, GOLD)
    line(draw, smooth(body) + smooth(body)[:2], 18)
    _collar(image)
    draw = ImageDraw.Draw(image)
    chain = smooth([(100, 112), (122, 205), (172, 270), (260, 304), (348, 270), (398, 205), (420, 112)],
                   closed=False, steps=4)
    for x, y in chain:
        draw.ellipse(box(x - 18, y - 18, x + 18, y + 18), fill=INK)
    for i, (x, y) in enumerate(chain):
        r = 12 if i % 2 else 9
        draw.ellipse(box(x - r, y - r, x + r, y + r), fill=GOLD)
        draw.ellipse(box(x - 5, y - 6, x + 1, y), fill=GOLD_LIGHT)
    draw.ellipse(box(220, 286, 300, 366), fill=GOLD, outline=INK, width=9 * SS)
    shield = [(240, 306), (280, 306), (278, 332), (260, 350), (242, 332)]
    draw.polygon(pts(shield), fill=SASH)
    line(draw, shield + shield[:1], 6)
    draw.rectangle(box(251, 314, 269, 334), fill=LINEN)
    return image


# Hands: 320x320, wrist at (50, 160), reaching toward +x. studio/blender/otto.py knows where each touches.
SHADE = (196, 168, 196, 255)


def _finger(image, points, width):
    draw = ImageDraw.Draw(image)
    line(draw, points, width + 20)
    line(draw, points, width, SKIN)


def hand(pose):
    image = canvas(320, 320)
    if pose == "grip":
        _finger(image, curve((95, 132), (146, 80), (204, 86)), 36)
        shape(image, [(46, 128), (110, 104), (166, 120), (176, 196), (120, 230), (46, 192)], SKIN, 11, shade=SHADE)
        for (y, reach), droop in zip(((126, 230), (159, 244), (192, 238), (224, 214)), (12, 16, 18, 18)):
            _finger(image, curve((128, y), (reach - 34, y - 2), (reach, y + droop)), 27)
    elif pose == "cup":
        # Long relaxed fingers that bend round whatever the palm rests against.
        _finger(image, curve((98, 126), (140, 70), (200, 58)), 34)
        shape(image, [(46, 128), (112, 100), (170, 116), (182, 204), (122, 232), (46, 192)], SKIN, 11, shade=SHADE)
        for y, reach in ((124, 268), (157, 286), (190, 280), (222, 250)):
            _finger(image, curve((134, y), (reach - 58, y - 8), (reach - 18, y), (reach, y + 22)), 26)
    elif pose == "point":
        shape(image, [(46, 130), (112, 106), (170, 128), (178, 202), (118, 226), (46, 194)], SKIN, 11, shade=SHADE)
        for y in (172, 202):
            _finger(image, [(128, y), (186, y + 4), (170, y + 22)], 27)
        _finger(image, [(130, 136), (212, 132), (274, 132)], 32)
        _finger(image, [(92, 140), (146, 156), (182, 160)], 30)
    elif pose == "open":
        for end in ((258, 72), (294, 120), (296, 176), (262, 228)):
            _finger(image, [(150, 150 + (end[1] - 150) * 0.4), end], 34)
        _finger(image, [(100, 120), (132, 60), (164, 38)], 36)
        shape(image, [(46, 130), (112, 94), (184, 106), (202, 168), (178, 224), (108, 226), (46, 190)], SKIN, 0,
              shade=SHADE)
        line(ImageDraw.Draw(image), curve((124, 208), (96, 168), (106, 124)), 7)
    else:
        draw = shape(image, [(46, 120), (126, 86), (212, 108), (222, 190), (150, 238), (46, 200)], SKIN, 12,
                     shade=SHADE)
        for y in (132, 164, 196):
            line(draw, [(168, y), (214, y)], 9)
        _finger(image, [(96, 118), (150, 130), (172, 152)], 30)
    # The lace cuff, over the wrist where the sleeve ends.
    draw = shape(image, [(16, 98), (76, 112), (92, 136), (78, 160), (94, 186), (76, 210), (16, 226), (8, 162)],
                 LINEN, 11, round_=False, shade=LINEN_SHADE)
    for y in (136, 186):
        line(draw, [(30, y + (162 - y) * 0.3), (74, y)], 6, LINEN_SHADE)
    return image


def boot():
    image = canvas(240, 160)
    draw = shape(image, [(76, 18), (150, 18), (158, 66), (214, 100), (222, 136), (150, 146), (62, 140), (68, 80)],
                 (62, 40, 30, 255), 13, light=(132, 92, 60, 255))
    line(draw, [(66, 24), (162, 24)], 30)
    line(draw, [(72, 24), (156, 24)], 14, (110, 76, 50, 255))
    draw.rounded_rectangle(box(112, 82, 150, 112), radius=5 * SS, fill=GOLD, outline=INK, width=7 * SS)
    return image


def shadow():
    mask = Image.new("L", (256, 256), 0)
    ImageDraw.Draw(mask).ellipse([44, 44, 212, 212], fill=205)
    image = Image.new("RGBA", mask.size, (22, 18, 10, 255))
    image.putalpha(mask.filter(ImageFilter.GaussianBlur(24)))
    return image


def draw(folder):
    for facing in FACINGS:
        for expression in EXPRESSIONS:
            for mouth in ("closed", "open"):
                save(head(expression, facing, mouth), folder / f"otto_head_{facing}_{expression}_{mouth}.png")
    save(torso(), folder / "otto_torso.png")
    collar_flaps().save(folder / "otto_collar.png")
    for pose in ("grip", "cup", "point", "open", "fist"):
        save(hand(pose), folder / f"otto_hand_{pose}.png")
    save(boot(), folder / "otto_boot.png")
    shadow().save(folder / "otto_shadow.png")
