"""Drawings for gentleman: a generic 18th-century man in the same ink-outlined style as franklin, in three costumes.

    pringle     powdered white wig with side rolls, long face, plain brown coat
    brownrigg   dark blue coat and a round black hat over short brown hair, broad ruddy face
    grey        grey wig and a dark slate coat, for the seated men of the Royal Society

Two more silent costumes for the oil-at-sea Shots: bishop (plain long plum robe, cream stole, small chest cross,
plain round cap over white side hair, no mitre) and dutch_captain (dark navy coat, red neckerchief, broad flat black
hat, weathered ruddy face).

Every file starts with gentleman_<costume>_ (the rig takes a costume's pictures by that prefix): heads by facing
and expression (nobody speaks, so open and closed mouths are the same drawing, except that a surprised
face is drawn with its mouth open), the coat, hands in the coat's sleeves, a shoe and a shadow.
"""

import functools
import math

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from studio.drawings.franklin import shoe as _franklin_shoe
from studio.drawings.otto import (INK, LINEN, LINEN_SHADE, SS, WHITE, box, canvas, curve, line, pts, save,
                                  shadow as _shadow, shape, smooth)
from studio.drawings.scholar import SKIN, SKIN_SHADE, WRINKLE, hand as _scholar_hand

BRASS = (222, 176, 66, 255)
MOUTH = (110, 40, 44, 255)

# Small turns only (see franklin): features of a round drawn head slide off it when it is turned far.
FACINGS = {"front": 0, "right": 26, "left": -26, "profile_right": 40, "profile_left": -40}
EXPRESSIONS = ["neutral", "listening", "intent", "surprised", "reading", "smile", "blink", "down"]
CX, CY = 400, 500

COSTUMES = {
    "pringle": {
        "rx": 206, "ry": 268, "skin": (252, 240, 226, 255), "shade": SKIN_SHADE,
        "wig": (250, 248, 244, 255), "wig_shade": (190, 190, 210, 255), "wig_line": (150, 150, 176, 255),
        "brow": (214, 212, 222, 255), "nose": 1.25,
        "coat": (62, 98, 78, 255), "light": (104, 146, 118, 255), "deep": (26, 48, 38, 255),
        "vest": (238, 226, 192, 255), "vest_shade": (192, 178, 142, 255), "buttons": "wood",
    },
    "brownrigg": {
        "rx": 254, "ry": 232, "skin": (252, 226, 206, 255), "shade": (190, 140, 140, 255),
        "hat": (44, 42, 60, 255), "hat_light": (104, 100, 128, 255), "hair": (110, 78, 52, 255),
        "hair_dark": (66, 44, 32, 255), "brow": (96, 66, 46, 255), "nose": 1.0,
        "coat": (40, 60, 126, 255), "light": (84, 112, 188, 255), "deep": (16, 26, 62, 255),
        "vest": (226, 204, 156, 255), "vest_shade": (180, 156, 112, 255), "buttons": "brass",
    },
    "grey": {
        "rx": 226, "ry": 252, "skin": (250, 236, 222, 255), "shade": SKIN_SHADE,
        "wig": (206, 206, 214, 255), "wig_shade": (148, 148, 170, 255), "wig_line": (112, 112, 138, 255),
        "brow": (170, 170, 186, 255), "nose": 1.1,
        "coat": (76, 76, 92, 255), "light": (126, 126, 150, 255), "deep": (30, 30, 42, 255),
        "vest": (214, 208, 192, 255), "vest_shade": (170, 164, 148, 255), "buttons": "brass",
    },
}


def _judge(name, **changes):
    base = dict(COSTUMES["grey"])
    base.update(changes)
    COSTUMES[name] = base


# The minister: a long pale face under a plain black hat, white hair at the sides, heavy white brows.
COSTUMES["minister"] = {
    "rx": 200, "ry": 282, "skin": (246, 232, 218, 255), "shade": SKIN_SHADE,
    "hat": (30, 28, 34, 255), "hat_light": (84, 82, 92, 255), "hair": (226, 226, 232, 255),
    "hair_dark": (150, 150, 166, 255), "brow": (236, 236, 242, 255), "nose": 1.5,
    "band": (52, 50, 60, 255), "no_buckle": True,
    "coat": (36, 34, 44, 255), "light": (82, 80, 96, 255), "deep": (14, 12, 22, 255),
    "vest": (200, 196, 186, 255), "vest_shade": (156, 152, 142, 255), "buttons": "wood",
}
# The bishop of the 7th century: a plain cap, white hair at the sides, heavy white brows, a long plum robe.
COSTUMES["bishop"] = {
    "rx": 214, "ry": 270, "skin": (246, 230, 212, 255), "shade": SKIN_SHADE,
    "cap": (236, 228, 206, 255), "cap_shade": (186, 176, 150, 255), "hair": (238, 238, 244, 255),
    "hair_dark": (160, 160, 178, 255), "brow": (240, 240, 246, 255), "nose": 1.2,
    "eye_size": 0.84, "pupil": 15, "nose_w": 0.62, "beard": (240, 240, 246, 255), "crow": True,
    "robe": True, "coat": (92, 58, 104, 255), "light": (140, 98, 152, 255), "deep": (44, 26, 56, 255),
    "vest": (236, 226, 200, 255), "vest_shade": (190, 178, 148, 255), "buttons": "brass",
}
# The Dutch captain: broad weathered face, flat black hat, dark navy coat, thick dark brows.
COSTUMES["dutch_captain"] = {
    "rx": 262, "ry": 236, "skin": (238, 192, 164, 255), "shade": (190, 128, 120, 255),
    "hat": (30, 30, 40, 255), "hat_light": (80, 82, 98, 255), "hair": (128, 118, 108, 255),
    "hair_dark": (84, 76, 70, 255), "brow": (88, 66, 52, 255), "nose": 0.92, "flat": True,
    "eye_size": 0.74, "pupil": 16, "nose_w": 1.7, "nose_skin": (226, 140, 120, 255), "moustache": (176, 166, 154, 255),
    "stubble": True, "no_buckle": True,
    "band": (60, 52, 44, 255),
    "coat": (30, 40, 64, 255), "light": (66, 82, 116, 255), "deep": (12, 16, 30, 255),
    "vest": (160, 52, 46, 255), "vest_shade": (110, 32, 30, 255), "buttons": "brass",
}
# Lord Rayleigh in 1890: plain dark suit, high stiff white collar, full moustache, short dark hair, no wig.
COSTUMES["rayleigh"] = {
    "rx": 218, "ry": 262, "skin": (246, 228, 212, 255), "shade": SKIN_SHADE,
    "cap": (56, 44, 40, 255), "cap_shade": (34, 26, 24, 255), "hair": (56, 44, 40, 255), "hair_dark": (34, 26, 24, 255),
    "brow": (60, 46, 40, 255), "nose": 1.15, "moustache": (62, 48, 42, 255), "modern": True,
    "coat": (38, 38, 46, 255), "light": (84, 84, 98, 255), "deep": (16, 16, 22, 255),
    "vest": (74, 74, 86, 255), "vest_shade": (46, 46, 58, 255), "buttons": "wood",
}
# Four judges of the Royal Society, each with his own face, wig and coat.
_judge("judge_a", rx=256, ry=230, skin=(250, 218, 200, 255), wig=(248, 246, 242, 255), wig_shade=(196, 196, 214, 255),
       wig_line=(150, 150, 178, 255), brow=(206, 206, 216, 255), nose=0.9, coat=(116, 42, 54, 255),
       light=(164, 80, 94, 255), deep=(58, 20, 30, 255))
_judge("judge_b", rx=188, ry=288, skin=(244, 238, 230, 255), wig=(104, 76, 58, 255), wig_shade=(66, 46, 34, 255),
       wig_line=(40, 28, 20, 255), brow=(70, 50, 40, 255), nose=1.5, coat=(54, 88, 68, 255),
       light=(94, 136, 106, 255), deep=(24, 46, 34, 255))
_judge("judge_c", rx=238, ry=246, skin=(244, 202, 178, 255), wig=(186, 190, 202, 255), wig_shade=(132, 136, 152, 255),
       wig_line=(98, 102, 120, 255), brow=(150, 150, 162, 255), nose=1.25, glasses=True, coat=(44, 44, 54, 255),
       light=(92, 92, 106, 255), deep=(18, 18, 26, 255))
_judge("judge_d", rx=212, ry=264, skin=(240, 224, 198, 255), wig=(200, 144, 92, 255), wig_shade=(150, 100, 62, 255),
       wig_line=(112, 72, 40, 255), brow=(140, 94, 58, 255), nose=0.85, coat=(128, 100, 40, 255),
       light=(178, 148, 80, 255), deep=(72, 52, 20, 255))


def _eye(image, x, y, kind, dx, dy, lid, w, skin=SKIN, size=1.0, pupil=19):
    """One big eye, w how wide it looks (1 facing us, less turned away)."""
    draw = ImageDraw.Draw(image)
    rx, ry = 46 * w * size, 40 * size
    if kind == "shut":
        line(draw, curve((x - 40 * w, y - 2), (x, y + 14), (x + 40 * w, y - 2)), 9)
        return
    if kind == "happy":
        line(draw, curve((x - 42 * w, y + 10), (x, y - 18), (x + 42 * w, y + 10)), 10)
        return
    draw.ellipse(box(x - rx, y - ry, x + rx, y + ry), fill=WHITE, outline=INK, width=7 * SS)
    px, py = x + dx * w, y + dy
    r = pupil
    draw.ellipse(box(px - r * w, py - r, px + r * w, py + r), fill=INK)
    draw.ellipse(box(px + 2, py - r + 3, px + 9, py - r + 10), fill=WHITE)
    if lid:  # an eyelid: skin over the top `lid` of the eye only, never the whole upper half
        cover = Image.new("L", image.size, 0)
        cd = ImageDraw.Draw(cover)
        cd.ellipse(box(x - rx, y - ry, x + rx, y + ry), fill=255)
        cd.rectangle(box(0, y - ry + 2 * ry * lid, 800, 900), fill=0)
        image.paste(skin, mask=cover)
        draw = ImageDraw.Draw(image)
        edge = y - ry + 2 * ry * lid
        line(draw, [(x - rx * 0.95, edge), (x + rx * 0.95, edge)], 7)
        draw.ellipse(box(x - rx, y - ry, x + rx, y + ry), outline=INK, width=7 * SS)


def _ellipse(cx, cy, rx, ry, count=36):
    return [(cx + rx * math.cos(i * math.tau / count), cy + ry * math.sin(i * math.tau / count)) for i in range(count)]


def _face(k):
    out = []
    for i in range(64):
        a = i * math.tau / 64
        x, y = k["rx"] * math.cos(a), k["ry"] * math.sin(a)
        if y > 0:
            x *= 1 - 0.18 * (y / k["ry"]) ** 2
        out.append((CX + x, CY + y))
    return out


def _wig_back(image, k, turn):
    """The mass of the wig behind the head, down to the shoulders, with a black bow at the nape."""
    s = -turn * 0.35
    mass = [(CX + s + x, CY + y) for x, y in
            [(-150, -250), (-270, -190), (-310, -40), (-300, 120), (-286, 250), (-190, 330), (0, 300), (190, 330),
             (286, 250), (300, 120), (310, -40), (270, -190), (150, -250)]]
    shape(image, mass, k["wig"], 15, shade=k["wig_shade"])


def _wig_front(image, k, turn):
    """The dome over the brow with its centre parting, and a roll of curls over each ear."""
    s = turn * 0.22
    dome = [(CX + s + x, CY + y) for x, y in
            [(-k["rx"] - 40, -30), (-k["rx"] - 50, -190), (-190, -310), (-80, -372), (0, -386), (80, -372), (190, -310),
             (k["rx"] + 50, -190), (k["rx"] + 40, -30), (k["rx"] * 0.7, -190), (150, -214), (24, -238), (-30, -214),
             (-150, -208), (-k["rx"] * 0.72, -186)]]
    draw = shape(image, dome, k["wig"], 15, shade=k["wig_shade"])
    # Rows of curled powder along the dome, as bold inked arcs.
    for r, depth in enumerate((-250, -300, -340)):
        for i in range(-2, 3):
            x = CX + s + i * 78 - (r % 2) * 38
            line(draw, curve((x - 34, CY + depth + 44), (x, CY + depth), (x + 34, CY + depth + 44)), 7, k["wig_line"])
    for side in (-1, 1):
        if abs(turn) > 90 and side * turn > 0:
            continue  # in profile the face turns away from that roll
        far = 1.0 - max(0.0, side * -turn) / 260  # the roll on the far side of a turned head shows less
        for j, dy in enumerate((20, 100, 178)):
            roll = _ellipse(CX + s * 0.4 + side * (k["rx"] + 34 - j * 10 - side * turn * 0.1), CY + dy,
                            62 * far, 46)
            d = shape(image, roll, k["wig"], 13, shade=k["wig_shade"])
            x = CX + s * 0.4 + side * (k["rx"] + 34 - j * 10 - side * turn * 0.1)
            line(d, curve((x - 34 * far, CY + dy - 10), (x, CY + dy + 16), (x + 34 * far, CY + dy - 8)), 6, k["wig_line"])


def _hat(image, k, turn):
    """A round black hat: a wide brim over the brow, a tall round crown with a band and a buckle."""
    s = turn * 0.2
    for side in (-1, 1):  # short brown hair at the sides, under the brim
        x = CX + side * (k["rx"] - 6) + s * 0.3
        tuft = [(x - side * 40, CY - 220), (x + side * 46, CY - 150), (x + side * 70, CY - 10), (x + side * 56, CY + 70),
                (x + side * 10, CY + 40), (x - side * 30, CY - 20)]
        d = shape(image, tuft, k["hair"], 13, shade=k["hair_dark"])
        line(d, curve((x + side * 10, CY - 100), (x + side * 30, CY), (x + side * 22, CY + 50)), 6, k["hair_dark"])
    crown = [(CX + s + x, CY + y) for x, y in
             [(-190, -258), (-206, -340), (-160, -410), (-70, -448), (0, -454), (70, -448), (160, -410), (206, -340),
              (190, -258)]]
    brim = _ellipse(CX + s, CY - 262, 318, 58, 48)
    if k.get("flat"):  # a broad flat hat: a wide brim and a low crown
        crown = [(CX + s + x, CY + y) for x, y in
                 [(-214, -262), (-226, -318), (-170, -352), (-70, -366), (70, -366), (170, -352), (226, -318),
                  (214, -262)]]
        brim = _ellipse(CX + s, CY - 262, 372, 52, 48)
    shape(image, brim, k["hat"], 15, shade=(18, 16, 28, 255), light=k["hat_light"])
    d = shape(image, crown, k["hat"], 15, shade=(18, 16, 28, 255), light=k["hat_light"])
    band = [(CX + s - 198, CY - 290), (CX + s, CY - 272), (CX + s + 198, CY - 290), (CX + s + 204, CY - 328),
            (CX + s, CY - 312), (CX + s - 204, CY - 328)]
    shape(image, band, k.get("band", (178, 130, 52, 255)), 10, round_=False, shade=(110, 76, 26, 255))
    d = ImageDraw.Draw(image)
    if not k.get("no_buckle"):
        d.rounded_rectangle(box(CX + s - 30, CY - 330, CX + s + 30, CY - 272), radius=6 * SS, fill=BRASS, outline=INK,
                            width=8 * SS)
        d.rounded_rectangle(box(CX + s - 14, CY - 314, CX + s + 14, CY - 288), radius=4 * SS, fill=(60, 46, 30, 255))


def _cap(image, k, turn):
    """A plain round cap on the crown, over white hair that hangs at the sides."""
    s = turn * 0.2
    for side in (-1, 1):
        x = CX + side * (k["rx"] - 10) + s * 0.3
        tuft = [(x - side * 50, CY - 230), (x + side * 40, CY - 150), (x + side * 66, CY - 10), (x + side * 50, CY + 70),
                (x + side * 6, CY + 40), (x - side * 34, CY - 20)]
        d = shape(image, tuft, k["hair"], 13, shade=k["hair_dark"])
        line(d, curve((x + side * 8, CY - 100), (x + side * 26, CY), (x + side * 18, CY + 50)), 6, k["hair_dark"])
    dome = _ellipse(CX + s, CY - k["ry"] + 44, 196, 116, 40)
    d = shape(image, dome, k["cap"], 15, shade=k["cap_shade"])
    line(d, curve((CX + s - 150, CY - k["ry"] + 82), (CX + s, CY - k["ry"] + 122), (CX + s + 150, CY - k["ry"] + 82)), 8,
         k["cap_shade"])


def _neck(image, k):
    neck = [(CX - 104, CY + 150), (CX + 104, CY + 150), (CX + 118, CY + 420), (CX - 118, CY + 420)]
    shape(image, neck, k["skin"], 15, round_=False, shade=k["shade"])


def _collar(image):
    """A high stiff white collar with two points, for a man of 1890."""
    band = [(CX - 140, CY + 262), (CX - 70, CY + 244), (CX, CY + 262), (CX + 70, CY + 244), (CX + 140, CY + 262),
            (CX + 150, CY + 420), (CX - 150, CY + 420)]
    shape(image, band, LINEN, 13, shade=LINEN_SHADE, round_=False)
    line(ImageDraw.Draw(image), [(CX, CY + 262), (CX, CY + 410)], 5, LINEN_SHADE)


def _cloth(image):
    band = [(CX - 156, CY + 322), (CX - 72, CY + 304), (CX, CY + 316), (CX + 72, CY + 304), (CX + 156, CY + 322),
            (CX + 166, CY + 420), (CX - 166, CY + 420)]
    shape(image, band, LINEN, 13, shade=LINEN_SHADE, round_=False)
    line(ImageDraw.Draw(image), [(CX, CY + 320), (CX, CY + 410)], 5, LINEN_SHADE)


def _glasses(image, ex, ey, spread):
    """Round wire spectacles for the men who wear them."""
    draw = ImageDraw.Draw(image)
    for x in (ex - spread, ex + spread):
        draw.ellipse(box(x - 62, ey - 58, x + 62, ey + 58), outline=INK, width=7 * SS)
    line(draw, curve((ex - spread + 60, ey - 10), (ex, ey - 22), (ex + spread - 60, ey - 10)), 7)
    for side in (-1, 1):
        line(draw, [(ex + side * (spread + 62), ey - 8), (ex + side * (spread + 112), ey - 16)], 6)


@functools.lru_cache(maxsize=None)
def _bare_head(costume, facing):
    k = COSTUMES[costume]
    turn = FACINGS[facing]
    image = canvas(800, 900)
    if "wig" in k:
        _wig_back(image, k, turn)
    _neck(image, k)
    shape(image, _face(k), k["skin"], 17, shade=k["shade"], light=(255, 222, 168, 255))
    ex = CX + turn
    face = _face(k)
    for x in (ex - 0.5 * k["rx"], ex + 0.5 * k["rx"]):  # round cheeks
        blush = Image.new("L", image.size, 0)
        ImageDraw.Draw(blush).ellipse(box(x - 46, CY + 66, x + 46, CY + 122), fill=80)
        layer = Image.new("RGBA", image.size, (232, 108, 108, 255))
        inside = Image.new("L", image.size, 0)
        ImageDraw.Draw(inside).polygon(pts(face), fill=255)
        layer.putalpha(ImageChops.multiply(blush.filter(ImageFilter.GaussianBlur(14 * SS)), inside))
        image.alpha_composite(layer)
    draw = ImageDraw.Draw(image)
    line(draw, curve((ex - 80, CY + k["ry"] - 36), (ex, CY + k["ry"] - 14), (ex + 80, CY + k["ry"] - 36)), 6, WRINKLE)
    if "wig" in k:
        _wig_front(image, k, turn)
    elif "cap" in k:
        _cap(image, k, turn)
    else:
        _hat(image, k, turn)
    (_collar if k.get("modern") else _cloth)(image)
    return image


EYES = {"neutral": ("open", 0, 2, 0.0), "listening": ("open", 12, 0, 0.0), "intent": ("open", 0, 4, 0.22),
        "surprised": ("open", 0, 0, 0.0), "reading": ("open", 0, 11, 0.3), "smile": ("happy", 0, 0, 0),
        "blink": ("shut", 0, 0, 0), "down": ("open", 0, 15, 0.0)}
# Height of each brow end above the eye line: left outer, left inner, right inner, right outer.
BROWS = {"neutral": (-88, -92, -92, -88), "listening": (-98, -108, -108, -98), "intent": (-84, -66, -66, -84),
         "surprised": (-128, -142, -142, -128), "reading": (-80, -82, -82, -80), "smile": (-98, -102, -102, -98),
         "blink": (-88, -92, -92, -88), "down": (-84, -88, -88, -84)}


def _mouth(image, expression, mx, my, w):
    draw = ImageDraw.Draw(image)
    if expression == "surprised":
        draw.ellipse(box(mx - 34 * w, my - 8, mx + 34 * w, my + 66), fill=MOUTH, outline=INK, width=10 * SS)
        draw.ellipse(box(mx - 18 * w, my + 36, mx + 18 * w, my + 60), fill=(218, 92, 98, 255))
    elif expression == "smile":
        line(draw, curve((mx - 60 * w, my - 2), (mx - 28 * w, my + 26), (mx + 28 * w, my + 26), (mx + 60 * w, my - 2)), 13)
    elif expression == "intent":
        line(draw, curve((mx - 40 * w, my + 16), (mx, my + 12), (mx + 40 * w, my + 16)), 14)
    elif expression == "listening":
        line(draw, curve((mx - 24 * w, my + 14), (mx, my + 20), (mx + 24 * w, my + 14)), 13)
    else:
        line(draw, curve((mx - 36 * w, my + 12), (mx, my + 18), (mx + 36 * w, my + 12)), 13)


def head(costume, expression, facing):
    k = COSTUMES[costume]
    turn = FACINGS[facing]
    image = _bare_head(costume, facing).copy()
    sx = 1 - abs(turn) / 400
    ex, ey = CX + turn, CY - 14
    far = max(0.28, 1 - abs(turn) / 190)
    left_w, right_w = (far, 1.0) if turn > 0 else (1.0, far) if turn < 0 else (1.0, 1.0)
    lean = turn * 0.32
    n = k["nose"]  # the nose, a soft bulb whose tip points the way the face is turned
    nw = k.get("nose_w", 1.0)
    nose = [(ex + lean * 0.4 + x * nw * (1 + 0.2 * (n - 1)), ey + y * n) for x, y in
            [(-16, 44), (14, 52), (24 + lean, 96), (6 + lean, 124), (-26 + lean * 0.6, 116), (-34, 80)]]
    shape(image, nose, k.get("nose_skin", k["skin"]), 9, shade=k["shade"], light=(255, 220, 168, 255))
    kind, dx, dy, lid = EYES[expression]
    spread = 0.40 * k["rx"]
    for x, w in ((ex - spread * sx * 1.1, left_w), (ex + spread * sx * 1.1, right_w)):
        _eye(image, x, ey, kind, dx, dy, lid, w, k["skin"], k.get("eye_size", 1.0), k.get("pupil", 19))
        if k.get("crow"):  # a few fine lines at the outer corner of an old man's eye
            side = -1 if x < ex else 1
            for dy_ in (-10, 8, 26):
                line(ImageDraw.Draw(image), [(x + side * 54 * w * k.get("eye_size", 1.0), ey + dy_), (x + side * 84 * w, ey + dy_ + 8)], 5, WRINKLE)
    if k.get("glasses"):
        _glasses(image, ex, ey, spread * sx * 1.1)
    draw = ImageDraw.Draw(image)
    lo, li, ri, ro = BROWS[expression]
    hair = k.get("brow")
    for a, b in (((ex - 134 * sx, ey + lo), (ex - 34 * sx, ey + li)), ((ex + 34 * sx, ey + ri), (ex + 134 * sx, ey + ro))):
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 7)
        line(draw, curve(a, mid, b), 32, INK)
        line(draw, curve(a, mid, b), 19, hair)
    if k.get("stubble"):  # a weathered man's grey stubble along the jaw
        for i in range(34):
            a = math.radians(18 + i * 4.2)
            x = ex + (k["rx"] - 26) * math.cos(a) * sx
            y = CY + (k["ry"] - 28) * math.sin(a)
            line(draw, [(x, y), (x + 3, y + 9)], 6, (120, 106, 96, 255))
    if k.get("beard"):  # a short white beard on the chin, below the mouth
        chin = CY + k["ry"]
        beard = [(ex - 150 * sx, CY + 200), (ex - 120 * sx, chin - 24), (ex - 50 * sx, chin + 52), (ex, chin + 78),
                 (ex + 50 * sx, chin + 52), (ex + 120 * sx, chin - 24), (ex + 150 * sx, CY + 200), (ex + 60 * sx, CY + 176),
                 (ex, CY + 186), (ex - 60 * sx, CY + 176)]
        shape(image, beard, k["beard"], 12, shade=(176, 176, 196, 255))
    if k.get("moustache"):  # a thick grey moustache over the mouth
        mo = [(ex - 92 * sx, CY + 160), (ex - 52 * sx, CY + 122), (ex, CY + 134), (ex + 52 * sx, CY + 122), (ex + 92 * sx, CY + 160),
              (ex + 40 * sx, CY + 148), (ex, CY + 154), (ex - 40 * sx, CY + 148)]
        shape(image, mo, k["moustache"], 11, shade=(130, 122, 112, 255))
    _mouth(image, expression, ex + turn * 0.12, CY + 136 + (28 if k.get("moustache") else 0), sx)
    return image


def robe(costume):
    """520x740: a plain long straight robe with a white collar, a cream stole hanging down the front and a small cross."""
    k = COSTUMES[costume]
    image = canvas(520, 740)
    body = [(150, 44), (260, 30), (370, 44), (430, 100), (448, 240), (456, 420), (470, 580), (480, 700), (370, 722),
            (260, 716), (150, 722), (40, 700), (50, 580), (64, 420), (72, 240), (90, 100)]
    shape(image, body, k["coat"], 0, shade=k["deep"], light=k["light"])
    draw = ImageDraw.Draw(image)
    line(draw, curve((120, 330), (112, 520), (96, 700)), 7, k["deep"])
    line(draw, curve((400, 330), (408, 520), (424, 700)), 7, k["deep"])
    collar = [(180, 40), (260, 70), (340, 40), (356, 96), (260, 150), (164, 96)]
    shape(image, collar, LINEN, 11, shade=LINEN_SHADE, round_=False)
    for side in (-1, 1):  # the stole: a cream band from the neck down the front, with a gold border and fringe
        x = 260 + side * 34
        band = [(x - 30, 84), (x + 30, 84), (x + 36 + side * 6, 700), (x - 36 + side * 6, 700)]
        shape(image, band, k["vest"], 10, shade=k["vest_shade"], round_=False)
        d = ImageDraw.Draw(image)
        line(d, [(x - 22 + side * 3, 120), (x - 28 + side * 6, 690)], 6, BRASS)
        line(d, [(x + 22 + side * 3, 120), (x + 28 + side * 6, 690)], 6, BRASS)
        for y in (330, 520, 660):
            line(d, [(x - 20 + side * 4, y), (x + 20 + side * 4, y)], 8, BRASS)
            line(d, [(x + side * 4, y - 20), (x + side * 4, y + 20)], 8, BRASS)
    d = ImageDraw.Draw(image)
    line(d, curve((200, 80), (260, 190), (320, 80)), 6, INK)  # the cord of the cross
    d.rounded_rectangle(box(250, 196, 270, 276), radius=4 * SS, fill=BRASS, outline=INK, width=6 * SS)
    d.rounded_rectangle(box(226, 220, 294, 240), radius=4 * SS, fill=BRASS, outline=INK, width=6 * SS)
    d.line(pts(smooth(body) + smooth(body)[:2]), fill=INK, width=17 * SS, joint="curve")
    return image


def suit(costume):
    """520x740: a plain dark frock suit, a pale waistcoat, a white shirt front with a dark tie and a stiff collar."""
    k = COSTUMES[costume]
    image = canvas(520, 740)
    body = [(150, 44), (260, 30), (370, 44), (432, 96), (452, 220), (446, 380), (470, 540), (484, 700), (400, 724),
            (260, 716), (120, 724), (36, 700), (50, 540), (74, 380), (68, 220), (88, 96)]
    shape(image, body, k["coat"], 0, shade=k["deep"], light=k["light"])
    vest = [(196, 90), (260, 140), (324, 90), (342, 300), (350, 520), (260, 548), (170, 520), (178, 300)]
    shape(image, vest, k["vest"], 11, shade=k["vest_shade"], round_=False)
    shirt = [(214, 92), (260, 150), (306, 92), (290, 130), (260, 210), (230, 130)]
    shape(image, shirt, LINEN, 9, shade=LINEN_SHADE, round_=False)
    tie = [(250, 118), (270, 118), (278, 190), (260, 214), (242, 190)]
    shape(image, tie, (30, 30, 40, 255), 8, round_=False)
    draw = ImageDraw.Draw(image)
    for y in (300, 380, 460):
        draw.ellipse(box(250, y - 10, 270, y + 10), fill=(110, 100, 90, 255), outline=INK, width=5 * SS)
    for side in (-1, 1):
        lapel = [(260 + side * 40, 96), (260 + side * 110, 70), (260 + side * 150, 130), (260 + side * 96, 300), (260 + side * 70, 300)]
        shape(image, lapel, k["light"], 10, round_=False, shade=k["deep"])
    draw = ImageDraw.Draw(image)
    line(draw, smooth(body) + smooth(body)[:2], 17)
    return image


def coat(costume):
    """520x740: a knee-length coat open over a waistcoat, with a white neck-cloth."""
    k = COSTUMES[costume]
    if k.get("robe"):
        return robe(costume)
    if k.get("modern"):
        return suit(costume)
    image = canvas(520, 740)
    body = [(150, 44), (260, 30), (370, 44), (432, 96), (452, 220), (446, 380), (486, 540), (512, 700), (400, 724),
            (260, 712), (120, 724), (8, 700), (34, 540), (74, 380), (68, 220), (88, 96)]
    shape(image, body, k["coat"], 0, shade=k["deep"], light=k["light"])
    draw = ImageDraw.Draw(image)
    vest = [(190, 90), (260, 118), (330, 90), (350, 300), (360, 520), (260, 552), (160, 520), (170, 300)]
    shape(image, vest, k["vest"], 11, shade=k["vest_shade"], round_=False)
    draw = ImageDraw.Draw(image)
    button = BRASS if k["buttons"] == "brass" else (150, 110, 70, 255)
    for y in range(150, 540, 56):
        draw.ellipse(box(250, y - 11, 272, y + 11), fill=button, outline=INK, width=5 * SS)
    for side in (-1, 1):
        x = 260 + side * 104
        lapel = [(260 + side * 70, 88), (260 + side * 120, 64), (260 + side * 170, 120), (260 + side * 100, 300),
                 (260 + side * 100, 540), (260 + side * 96, 700), (260 + side * 70, 700), (260 + side * 74, 520),
                 (260 + side * 82, 300)]
        shape(image, lapel, k["light"], 10, round_=False, shade=k["deep"])
        draw = ImageDraw.Draw(image)
        for y in (200, 270, 340, 410):
            draw.ellipse(box(x + side * 18 - 9, y - 9, x + side * 18 + 9, y + 9), fill=button, outline=INK, width=4 * SS)
        line(draw, [(x + side * 14, 468), (x + side * 112, 480)], 13)
        line(draw, curve((x + side * 8, 560), (x + side * 40, 640), (x + side * 36, 706)), 7, k["deep"])
    for j in range(3):
        y = 130 + j * 34
        frill = curve((200, y), (230, y + 14), (260, y + 4), (290, y + 14), (320, y))
        line(draw, frill, 14)
        line(draw, frill, 8, LINEN)
    cloth = [(176, 40), (260, 56), (344, 40), (362, 96), (300, 126), (260, 112), (220, 126), (158, 96)]
    shape(image, cloth, LINEN, 11, shade=LINEN_SHADE, round_=False)
    line(ImageDraw.Draw(image), [(260, 66), (260, 114)], 5, LINEN_SHADE)
    draw = ImageDraw.Draw(image)
    line(draw, smooth(body) + smooth(body)[:2], 17)
    return image


def hand(costume, pose):
    k = COSTUMES[costume]
    return _scholar_hand(pose, skin=k["skin"], sleeve=k["coat"], sleeve_light=k["light"], sleeve_deep=k["deep"],
                         cuff=LINEN, cuff_shade=LINEN_SHADE, finger=1.0, creases=False)


def draw(folder):
    for costume in COSTUMES:
        for facing in FACINGS:
            for expression in EXPRESSIONS:
                picture = head(costume, expression, facing)
                for mouth in ("closed", "open"):
                    save(picture, folder / f"gentleman_{costume}_head_{facing}_{expression}_{mouth}.png")
        save(coat(costume), folder / f"gentleman_{costume}_coat.png")
        for pose in ("grip", "cup", "point", "open", "fist"):
            save(hand(costume, pose), folder / f"gentleman_{costume}_hand_{pose}.png")
        save(_franklin_shoe(), folder / f"gentleman_{costume}_shoe.png")
        _shadow().save(folder / f"gentleman_{costume}_shadow.png")
