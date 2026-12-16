"""Drawings for figure: the second character rig, opt-in beside `gentleman`. Each person is drawn in three true views
(front, three-quarter and side profile) with his own head shape, nose, eyes, brows, hair, hat and neck-wear, on a
coat with shoulders; the Blender rig adds the arms and hands.

Features are placed on the head of each view, never slid across a front head: the mouth always sits under the nose,
and facial hair follows the jaw of that view. Three-quarter and side views are drawn facing screen right and turned
over for screen left.

    captain    broad square face, big round nose, walrus moustache, flat wide black hat, navy coat, red neckerchief
    minister   long narrow face, long thin nose, pointed chin, round black hat, smooth brown hair, two white bands
    bishop     round old face, snub nose, full white beard, small cream cap, plum robe
    rayleigh   short dark hair with a side parting, thick dark moustache, high stiff collar, dark suit
    friend_a   round young face, up-turned nose, ginger hair, green coat
    friend_b   heavy jowled face, broad flat nose, bald crown with grey tufts, brown coat

Files start with figure_<person>_: heads by facing, expression and mouth (nobody speaks: open and closed are the same
picture), a coat per view, hands, a shoe and a shadow.
"""

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

from studio.drawings.franklin import shoe as _shoe
from studio.drawings.otto import (INK, LINEN, LINEN_SHADE, SS, WHITE, box, canvas, curve, line, pts, save,
                                  shadow as _shadow, shape, smooth)
from studio.drawings.scholar import hand as _scholar_hand

CX, CY = 400, 500
VIEWS = ("front", "three_quarter_right", "three_quarter_left", "side_right", "side_left")
EXPRESSIONS = ["neutral", "listening", "intent", "surprised", "reading", "smile", "blink", "down"]
BRASS = (222, 176, 66, 255)

PEOPLE = {
    "captain": {
        "skin": (236, 188, 156, 255), "shade": (184, 122, 112, 255), "blush": (206, 92, 80, 120),
        "half": [(0, -250), (150, -232), (232, -150), (244, -30), (250, 80), (236, 190), (170, 258), (80, 282), (0, 286)],
        "ear": 1.18, "nose": "bulb", "nose_skin": (232, 160, 138, 255),
        "eye": (30, 25, 13), "spread": 96, "lid": 0.24,
        "brow": (84, 60, 46, 255), "brow_w": 34, "brow_tilt": 4,
        "hair": "crop", "hair_c": (126, 108, 92, 255), "hair_d": (84, 70, 58, 255),
        "moustache": ((112, 90, 74, 255), "walrus"), "hat": "flat", "neck": "kerchief",
        "mouth_w": 62, "cheek_lines": True,
        "coat": (38, 52, 98, 255), "light": (66, 88, 146, 255), "deep": (20, 28, 56, 255),
        "vest": (158, 46, 40, 255), "vest_shade": (108, 28, 28, 255), "cut": "double",
    },
    "minister": {
        "skin": (250, 232, 214, 255), "shade": (190, 156, 160, 255), "blush": (228, 118, 112, 70),
        "half": [(0, -272), (118, -250), (178, -162), (190, -40), (176, 70), (150, 165), (96, 254), (40, 296), (0, 302)],
        "nose": "long", "eye": (36, 34, 15), "spread": 82, "lid": 0.0,
        "brow": (104, 70, 46, 255), "brow_w": 17, "brow_tilt": -6,
        "hair": "long", "hair_c": (134, 90, 56, 255), "hair_d": (88, 56, 34, 255),
        "hat": "round", "neck": "bands", "mouth_w": 36, "cheek_lines": False,
        "coat": (52, 50, 64, 255), "light": (88, 86, 108, 255), "deep": (26, 24, 34, 255),
        "vest": (40, 38, 50, 255), "vest_shade": (22, 20, 28, 255), "cut": "single",
    },
    "bishop": {
        "skin": (246, 216, 196, 255), "shade": (188, 140, 140, 255), "blush": (228, 100, 100, 100),
        "half": [(0, -256), (146, -232), (222, -140), (232, -10), (226, 100), (196, 190), (130, 250), (60, 270), (0, 274)],
        "ear": 0.9, "nose": "button", "eye": (24, 20, 11), "spread": 88, "lid": 0.16,
        "brow": (242, 242, 248, 255), "brow_w": 30, "brow_tilt": -8,
        "hair": "fringe", "hair_c": (238, 238, 244, 255), "hair_d": (168, 168, 188, 255),
        "beard": (240, 240, 246, 255), "hat": "cap", "neck": "stole", "mouth_w": 44, "cheek_lines": True,
        "coat": (96, 60, 110, 255), "light": (138, 96, 152, 255), "deep": (54, 32, 66, 255),
        "vest": (236, 224, 190, 255), "vest_shade": (186, 172, 136, 255), "cut": "robe",
    },
    "rayleigh": {
        "skin": (244, 214, 190, 255), "shade": (184, 138, 134, 255), "blush": (220, 108, 100, 60),
        "half": [(0, -258), (134, -240), (206, -156), (214, -20), (206, 100), (182, 196), (120, 256), (56, 276), (0, 278)],
        "ear": 0.84, "nose": "straight", "eye": (31, 27, 13), "spread": 86, "lid": 0.1,
        "brow": (60, 46, 40, 255), "brow_w": 22, "brow_tilt": 0,
        "hair": "parted", "hair_c": (68, 52, 44, 255), "hair_d": (38, 28, 26, 255),
        "moustache": ((66, 48, 40, 255), "handlebar"), "hat": None, "neck": "collar", "mouth_w": 40, "cheek_lines": False,
        "coat": (54, 52, 58, 255), "light": (88, 86, 96, 255), "deep": (30, 28, 34, 255),
        "vest": (108, 100, 96, 255), "vest_shade": (72, 66, 66, 255), "cut": "single",
    },
    "traveller": {
        "skin": (222, 170, 132, 255), "shade": (164, 108, 96, 255), "blush": (196, 92, 76, 90),
        "half": [(0, -244), (138, -228), (200, -140), (206, -20), (214, 92), (196, 190), (140, 250), (70, 268), (0, 270)],
        "nose": "straight", "ear": 1.06, "eye": (29, 24, 12), "spread": 84, "lid": 0.18,
        "brow": (52, 34, 28, 255), "brow_w": 26, "brow_tilt": 2,
        "hair": "crop", "hair_c": (74, 48, 36, 255), "hair_d": (44, 28, 24, 255),
        "hat": "round", "hat_c": ((140, 98, 58, 255), (92, 60, 34, 255), (184, 140, 92, 255)),
        "neck": "cravat", "mouth_w": 44, "cheek_lines": True,
        "coat": (84, 104, 62, 255), "light": (120, 142, 90, 255), "deep": (48, 62, 36, 255),
        "vest": (150, 104, 66, 255), "vest_shade": (104, 68, 42, 255), "cut": "single",
    },
    "friend_a": {
        "skin": (252, 224, 200, 255), "shade": (196, 140, 130, 255), "blush": (236, 100, 96, 120),
        "half": [(0, -232), (146, -214), (228, -122), (240, 0), (236, 100), (196, 184), (126, 232), (56, 250), (0, 252)],
        "ear": 1.1, "nose": "up", "eye": (36, 36, 17), "spread": 94, "lid": 0.0,
        "brow": (176, 92, 40, 255), "brow_w": 16, "brow_tilt": -4,
        "hair": "tousled", "hair_c": (206, 112, 44, 255), "hair_d": (150, 74, 30, 255),
        "freckles": True, "hat": None, "neck": "cravat", "mouth_w": 46, "cheek_lines": False,
        "coat": (62, 110, 74, 255), "light": (98, 150, 104, 255), "deep": (34, 66, 44, 255),
        "vest": (228, 196, 120, 255), "vest_shade": (176, 144, 82, 255), "cut": "single",
    },
    "friend_b": {
        "skin": (240, 200, 172, 255), "shade": (180, 124, 116, 255), "blush": (214, 92, 84, 110),
        "half": [(0, -262), (120, -246), (186, -160), (204, -30), (240, 90), (246, 180), (176, 260), (80, 286), (0, 290)],
        "nose": "flat", "eye": (25, 21, 12), "spread": 80, "lid": 0.3,
        "brow": (150, 148, 156, 255), "brow_w": 24, "brow_tilt": 6,
        "hair": "bald", "hair_c": (170, 168, 176, 255), "hair_d": (118, 116, 130, 255),
        "hat": None, "neck": "cravat", "mouth_w": 54, "cheek_lines": True,
        "coat": (134, 92, 52, 255), "light": (176, 130, 82, 255), "deep": (86, 56, 30, 255),
        "vest": (104, 120, 144, 255), "vest_shade": (70, 82, 104, 255), "cut": "single",
    },
}


def _at(points, dx=0):
    return [(CX + dx + x, CY + y) for x, y in points]


def _outline(k, view):
    """The head's outline for a front or three-quarter view (facing right)."""
    half = k["half"]
    right = half
    left = [(-x, y) for x, y in half[1:-1]][::-1]
    if view == "three_quarter":
        # The far (right) side is narrower: brow ridge out, a dip at the eye, the far cheek, then in to the chin.
        far = {0: 1.0}
        right = []
        for i, (x, y) in enumerate(half):
            scale = 0.74 if -80 < y < 40 else 0.86 if y <= -80 else 0.82
            right.append((x * scale + (24 if y > 40 else 8) * far.get(i, 1.0 if i == len(half) - 1 else 0.6), y))
        right[0] = (half[0][0] + 16, half[0][1])
        right[-1] = (half[-1][0] + 46, half[-1][1])
        left = [(-x * 1.02, y) for x, y in half[1:-1]][::-1]
    return _at(right + left)


def _clip(image, polygon, layer):
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).polygon(pts(smooth(polygon)), fill=255)
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"), mask))
    image.alpha_composite(layer)


def _blush(image, face, k, spots):
    for x, y, r in spots:
        layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).ellipse(box(x - r, y - r * 0.62, x + r, y + r * 0.62), fill=k["blush"])
        _clip(image, face, layer.filter(ImageFilter.GaussianBlur(12 * SS)))


def _eye(image, x, y, k, expression, w=1.0, side=False, look=0):
    """One eye: white, big pupil, and the person's own resting lid."""
    draw = ImageDraw.Draw(image)
    rx, ry, r = k["eye"]
    rx, ry = rx * w * (0.72 if side else 1.0), ry
    if expression == "blink":
        line(draw, curve((x - rx, y - 2), (x, y + 10), (x + rx, y - 2)), 9)
        return
    if expression == "smile":
        line(draw, curve((x - rx, y + 9), (x, y - 13), (x + rx, y + 9)), 10)
        return
    if expression == "surprised":
        ry = ry * 1.14
    lid = k["lid"]
    if expression == "intent":
        lid = max(lid, 0.3)
    elif expression in ("reading", "down"):
        lid = max(lid, 0.26)
    elif expression == "surprised":
        lid = 0.0
    draw.ellipse(box(x - rx, y - ry, x + rx, y + ry), fill=WHITE, outline=INK, width=7 * SS)
    dy = 10 if expression in ("reading", "down") else 3 if expression != "surprised" else 0
    px = x + look * w + (8 if expression == "listening" else 0)
    draw.ellipse(box(px - r * w, y + dy - r, px + r * w, y + dy + r), fill=INK)
    draw.ellipse(box(px + 2 * w, y + dy - r + 3, px + 8 * w, y + dy - r + 9), fill=WHITE)
    if lid:
        cover = Image.new("L", image.size, 0)
        cd = ImageDraw.Draw(cover)
        cd.ellipse(box(x - rx, y - ry, x + rx, y + ry), fill=255)
        edge = y - ry + 2 * ry * lid
        cd.rectangle(box(0, edge, 800, 900), fill=0)
        image.paste(k["skin"], mask=cover)
        draw = ImageDraw.Draw(image)
        half = rx * min(1.0, (1 - (1 - 2 * lid) ** 2) ** 0.5 + 0.12)
        line(draw, [(x - half, edge), (x + half, edge)], 8)
        draw.arc(box(x - rx, y - ry, x + rx, y + ry), 0, 180, fill=INK, width=7 * SS)


# Opt-in side faces, drawn only for the people who need them: eyes cast well down, and open disbelief.
STRONG = {"minister": ("lowered", "aghast")}


def _strong_eye(image, x, y, k, expression):
    draw = ImageDraw.Draw(image)
    rx, ry, r = k["eye"]
    rx *= 0.82
    if expression == "aghast":
        rx, ry, r = rx * 1.3, ry * 1.6, r * 0.62
        draw.ellipse(box(x - rx, y - ry, x + rx, y + ry), fill=WHITE, outline=INK, width=8 * SS)
        draw.ellipse(box(x + 4 - r, y - r, x + 4 + r, y + r), fill=INK)
        return
    # lowered: the lid hangs over most of the eye and the pupil sits at its foot, looking down and forward
    rx, ry = rx * 1.15, ry * 1.1
    draw.ellipse(box(x - rx, y - ry, x + rx, y + ry), fill=WHITE, outline=INK, width=7 * SS)
    draw.ellipse(box(x + 6 - r, y + ry - 2 * r, x + 6 + r, y + ry - 1), fill=INK)
    cover = Image.new("L", image.size, 0)
    cd = ImageDraw.Draw(cover)
    cd.ellipse(box(x - rx, y - ry, x + rx, y + ry), fill=255)
    cd.rectangle(box(0, y + 1, 800, 900), fill=0)
    image.paste(k["skin"], mask=cover)
    draw = ImageDraw.Draw(image)
    line(draw, [(x - rx, y + 1), (x + rx, y + 1)], 10)
    draw.arc(box(x - rx, y - ry, x + rx, y + ry), 180, 360, fill=INK, width=6 * SS)


BROW_LIFT = {"lowered": (6, 8), "aghast": (-58, -76),
             "neutral": (0, 0), "listening": (-14, -18), "intent": (2, 30), "surprised": (-36, -42),
             "reading": (4, 4), "smile": (-12, -12), "blink": (0, 0), "down": (2, 0)}  # (outer, inner)


def _brow(image, x, y, k, expression, side_sign, half):
    """side_sign: -1 the brow on the left of the picture (its inner end is its right one), 1 on the right."""
    outer, inner = BROW_LIFT[expression]
    tilt = k["brow_tilt"]  # positive: the inner end sits lower (a scowl at rest)
    a = (x + side_sign * half, y + outer - tilt)
    b = (x - side_sign * half, y + inner + tilt)
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 12)
    draw = ImageDraw.Draw(image)
    line(draw, curve(a, mid, b), k["brow_w"] + 11)
    line(draw, curve(a, mid, b), k["brow_w"] - 3, k["brow"])


def _nose_front(image, k, x, y, turn):
    """The nose, its bridge top at (x, y). turn: 0 facing us, 1 in three-quarter (tip breaking to the far side)."""
    kind = k["nose"]
    fill = k.get("nose_skin", k["skin"])
    t = 34 * turn
    draw = ImageDraw.Draw(image)
    if kind == "bulb":
        tip = [(x - 18 + t * 0.3, y + 34), (x + 14 + t * 0.6, y + 36), (x + 44 + t, y + 80), (x + 34 + t, y + 114),
               (x + t * 0.6, y + 122), (x - 36 + t * 0.4, y + 114), (x - 44 + t * 0.3, y + 82)]
        shape(image, tip, fill, 10, shade=k["shade"], light=(255, 214, 170, 255))
    elif kind == "long":
        line(draw, curve((x - 8 + t * 0.2, y - 4), (x - 10 + t * 0.6, y + 56), (x - 20 + t * 0.8, y + 100)), 7)
        tip = [(x - 8 + t * 0.4, y + 60), (x + 8 + t, y + 76), (x + 24 + t * 1.3, y + 112), (x + 6 + t, y + 132),
               (x - 22 + t * 0.7, y + 126), (x - 24 + t * 0.5, y + 100)]
        shape(image, tip, fill, 0, shade=k["shade"])
        line(ImageDraw.Draw(image), curve((x + 2 + t * 0.6, y + 62), (x + 26 + t * 1.3, y + 112),
                                          (x + 6 + t, y + 132), (x - 24 + t * 0.6, y + 122)), 8)
    elif kind == "button":
        tip = [(x - 26 + t * 0.6, y + 62), (x + 6 + t, y + 52), (x + 32 + t, y + 78), (x + 20 + t, y + 100),
               (x - 8 + t, y + 106), (x - 32 + t * 0.6, y + 92)]
        shape(image, tip, fill, 9, shade=k["shade"], light=(255, 214, 170, 255))
    elif kind == "up":
        line(draw, curve((x - 26 + t, y + 76), (x - 6 + t, y + 96), (x + 14 + t, y + 92), (x + 28 + t * 1.2, y + 66)), 9)
        for dx in (-9, 11):
            draw.ellipse(box(x + dx + t - 4, y + 76, x + dx + t + 4, y + 83), fill=INK)
    elif kind == "flat":
        line(draw, curve((x - 48 + t, y + 80), (x - 30 + t, y + 108), (x + t, y + 100), (x + 32 + t, y + 108),
                         (x + 48 + t, y + 80)), 10)
        line(draw, curve((x - 10 + t * 0.4, y + 8), (x - 14 + t * 0.8, y + 50), (x - 4 + t, y + 72)), 6)
    else:  # straight
        line(draw, curve((x - 6 + t * 0.2, y - 2), (x + 2 + t * 0.9, y + 60), (x + 22 + t * 1.3, y + 102),
                         (x + 4 + t, y + 118), (x - 26 + t * 0.6, y + 108)), 8)


def _mouth(image, k, expression, x, y, w=1.0):
    draw = ImageDraw.Draw(image)
    half = k["mouth_w"] * w
    if expression == "smile":
        line(draw, curve((x - half, y - 8), (x - half * 0.4, y + 18), (x + half * 0.4, y + 18), (x + half, y - 8)), 12)
    elif expression == "intent":
        line(draw, curve((x - half, y + 16), (x - half * 0.4, y + 4), (x + half * 0.4, y + 4), (x + half, y + 16)), 12)
    elif expression == "surprised":
        line(draw, curve((x - half * 0.45, y + 8), (x, y + 2), (x + half * 0.45, y + 8)), 12)
    else:
        line(draw, curve((x - half * 0.85, y + 6), (x, y + 10), (x + half * 0.85, y + 6)), 11)


def _moustache(image, k, x, y, view):
    colour, kind = k["moustache"]
    dark = tuple(int(v * 0.62) for v in colour[:3]) + (255,)
    if view == "side":
        base = [(-6, -20), (16, -8), (8, 18), (-22, 34), (-60, 52 if kind == "walrus" else 26), (-70, 22), (-46, -6)]
        shape(image, [(x + dx, y + dy) for dx, dy in base], colour, 9, shade=dark)
        return
    far = 0.66 if view == "three_quarter" else 1.0
    drop = 50 if kind == "walrus" else 14
    mass = [(-104, drop - 4), (-82, -4), (-34, -22), (0, -10), (34 * far, -22), (82 * far, -4), (104 * far, drop - 4),
            (68 * far, 16), (30 * far, 14), (0, 6), (-30, 14), (-68, 16)]
    if kind == "handlebar":
        mass = [(-112, -14), (-88, 4), (-48, -18), (0, -10), (48 * far, -18), (88 * far, 4), (112 * far, -14),
                (92 * far, 24), (44 * far, 18), (0, 8), (-44, 18), (-92, 24)]
    shape(image, [(x + dx, y + dy) for dx, dy in mass], colour, 9, shade=dark)


def _beard(image, k, outline_pts, x, view):
    """A full beard that hangs from the jaw of this view."""
    c_ = k["beard"]
    if view == "side":
        mass = [(-56, 70), (-4, 150), (90, 184), (150, 172), (188, 178), (196, 250), (168, 320), (96, 350), (20, 318), (-40, 232)]
        shape(image, _at(mass), c_, 12, shade=(184, 184, 204, 255))
    else:
        far = 0.8 if view == "three_quarter" else 1.0
        mass = [(-214, 60), (-150, 132), (-60, 186), (0, 176), (60 * far, 186), (150 * far, 132), (214 * far, 60),
                (200 * far, 204), (130 * far, 292), (40 * far, 346), (-40, 346), (-130, 292), (-200, 204)]
        shape(image, [(x + px, CY + py) for px, py in mass], c_, 12, shade=(184, 184, 204, 255))
    d = ImageDraw.Draw(image)
    for dx in (-60, -10, 40, 90):
        base = CX + 40 if view == "side" else x - 20
        line(d, curve((base + dx, CY + 232), (base + dx + 6, CY + 270), (base + dx - 2, CY + 306)), 5, (184, 184, 204, 255))


def _neckwear(image, k, view, x):
    """The neck-wear at the foot of the head card, below the chin, over the coat's collar."""
    d = x - CX
    kind = k["neck"]
    if view == "side":
        d = 6
    top = CY + 304
    lean = (lambda pts_: [(x, y - (34 if x < -40 else 0)) for x, y in pts_]) if view == "side" else (lambda pts_: pts_)
    band = _at(lean([(-112, 296), (-50, 320), (0, 328), (52, 320), (112, 298), (122, 356), (70, 386), (0, 397), (-70, 386), (-122, 356)]), d)
    if kind == "kerchief":
        red, dark = (186, 56, 46, 255), (126, 30, 30, 255)
        shape(image, band, red, 12, shade=dark)
        knot_x = CX + d + (96 if view == "side" else 0)
        for tail in (((-6, 356), (-58, 388), (-30, 397), (14, 372)), ((8, 356), (44, 397), (76, 386), (30, 362))):
            shape(image, [(knot_x + a, CY + b) for a, b in tail], red, 10, shade=dark, round_=False)
        shape(image, [(knot_x - 28, top + 32), (knot_x + 28, top + 32), (knot_x + 22, top + 70), (knot_x - 22, top + 70)],
              red, 10, shade=dark)
    elif kind == "bands":
        shape(image, _at(lean([(-102, 296), (-48, 322), (0, 330), (48, 322), (102, 298), (108, 340), (0, 358), (-108, 340)]), d), LINEN, 12,
              shade=LINEN_SHADE)
        tabs = (((58, 344), (112, 350), (136, 396), (84, 396)),) if view == "side" else (
            ((-52, 340), (-4, 344), (-12, 396), (-70, 396)), ((4, 344), (52, 340), (70, 396), (12, 396)))
        for tab in tabs:
            shape(image, _at(tab, d), LINEN, 11, shade=LINEN_SHADE, round_=False)
    elif kind == "collar":
        shape(image, _at(lean([(-126, 296), (-30, 318), (0, 306), (40, 318), (130, 296), (138, 392), (-134, 392)]), d), LINEN, 12,
              round_=False, shade=LINEN_SHADE)
        tie_x = CX + d + (70 if view == "side" else 0)
        shape(image, [(tie_x - 24, CY + 344), (tie_x + 24, CY + 344), (tie_x + 17, CY + 362), (tie_x + 30, CY + 396),
                      (tie_x - 30, CY + 396), (tie_x - 17, CY + 362)], (34, 30, 40, 255), 9, round_=False)
    elif kind == "stole":
        shape(image, band, k["vest"], 12, shade=k["vest_shade"])
    else:  # cravat
        shape(image, band, LINEN, 12, shade=LINEN_SHADE)
        fx = CX + d + (80 if view == "side" else 0)
        shape(image, [(fx - 46, CY + 356), (fx + 46, CY + 356), (fx + 30, CY + 396), (fx - 30, CY + 396)], LINEN, 9,
              shade=LINEN_SHADE)


def _neck(image, k, view):
    if view == "side":
        neck = _at([(-84, 90), (54, 220), (66, 290), (62, 322), (-90, 326)])
    else:
        d = 6 if view == "three_quarter" else 0
        neck = _at([(-88, 150), (88, 150), (80, 336), (-80, 336)], d)
    shape(image, neck, k["skin"], 15, round_=False, shade=k["shade"])


def _hair_back(image, k, view):
    kind, c_, dk = k["hair"], k["hair_c"], k["hair_d"]
    top = k["half"][0][1]
    wide = max(x for x, _ in k["half"])
    if kind == "long":
        if view == "side":
            mass = [(-40, top + 40), (-190, -170), (-232, -20), (-226, 120), (-250, 240), (-200, 300), (-108, 282),
                    (-84, 180), (-70, -40)]
            shape(image, _at(mass), c_, 14, shade=dk)
        else:
            w = wide + 44
            far = 0.8 if view == "three_quarter" else 1.0
            mass = [(0, top + 6), (-150, top + 30), (-w + 6, -130), (-w, 40), (-w - 20, 220), (-w + 30, 286), (-90, 260),
                    (90 * far, 260), ((w - 30) * far, 286), ((w + 20) * far, 220), (w * far, 40), ((w - 6) * far, -130),
                    (150 * far, top + 30)]
            shape(image, _at(mass), c_, 14, shade=dk)
    elif kind == "parted" and view == "side":
        shape(image, _at([(-60, -240), (-190, -170), (-216, -30), (-190, 80), (-120, 120), (-80, 0)]), c_, 14, shade=dk)


def _hair_front(image, k, view, x):
    """Hair over the face's edge: sideburns, fringe or the parting."""
    kind, c_, dk = k["hair"], k["hair_c"], k["hair_d"]
    half = k["half"]
    top, wide = half[0][1], max(px for px, _ in half)
    draw = ImageDraw.Draw(image)
    if view == "side":
        if kind == "crop":
            mass = [(30, -222), (-60, -258), (-180, -190), (-226, -60), (-206, 76), (-140, 108), (-104, 40), (-70, -22),
                    (-22, -52), (8, -10), (6, 56), (30, 74), (44, 36), (34, -50), (58, -130), (66, -200)]
        elif kind == "long":
            mass = [(130, -200), (0, -268), (-140, -236), (-210, -120), (-224, 60), (-200, 200), (-116, 214), (-80, 90),
                    (-66, -50), (10, -130)]
        elif kind == "fringe":
            mass = [(-60, -150), (-170, -140), (-224, -30), (-214, 90), (-160, 130), (-100, 90), (-66, 0), (-30, -60)]
        elif kind == "parted":
            # short hair over the whole skull: the parting, a sideburn before the ear and the back down to the nape
            mass = [(176, -130), (120, -238), (-10, -282), (-150, -250), (-226, -156), (-240, -30), (-222, 70),
                    (-172, 134), (-108, 138), (-74, 84), (-78, 10), (-56, -42), (-8, -46), (4, 40), (28, 42),
                    (32, -50), (60, -112), (110, -140)]
        elif kind == "tousled":
            mass = [(170, -96), (176, -168), (210, -190), (120, -240), (130, -276), (20, -262), (-30, -300), (-90, -250),
                    (-170, -260), (-176, -196), (-238, -150), (-206, -90), (-246, -20), (-196, 30), (-204, 90), (-120, 70),
                    (-66, -30), (20, -120), (100, -150)]
        else:  # bald: tufts above and behind the ear only
            mass = [(-70, -110), (-150, -140), (-210, -70), (-244, -30), (-208, 20), (-226, 80), (-150, 90), (-90, 60),
                    (-76, -20), (-30, -70)]
        d = shape(image, _at(mass), c_, 13, shade=dk)
        if kind == "long":
            for dx, top_, end in ((-170, -100, 170), (-128, -150, 190), (-92, -40, 180)):
                line(d, curve((CX + dx + 26, CY + top_), (CX + dx - 10, CY + (top_ + end) / 2), (CX + dx, CY + end)), 5, dk)
            return
        for i in range(2 if kind == "crop" else 4):
            line(d, curve((CX - 40 - 36 * i, CY - 200 + 34 * i), (CX - 110 - 24 * i, CY - 130 + 40 * i),
                          (CX - 120 - 22 * i, CY - 50 + 36 * i)), 5, dk)
        return
    far = 0.76 if view == "three_quarter" else 1.0
    for side in (-1, 1):
        f = far if side > 0 else 1.0
        e = side * wide * f + (24 if view == "three_quarter" and side > 0 else 0)
        if kind == "crop":
            mass = [(e - side * 74, -214), (e + side * 16, -170), (e + side * 22, -40), (e + side * 4, 66),
                    (e - side * 22, 92), (e - side * 36, 0), (e - side * 52, -120)]
        elif kind == "long":
            thin = 0.25 if view == "three_quarter" and side > 0 else 1.0  # the far lock keeps clear of the far eye
            mass = [(x - CX + side * 12, top + 20), (e - side * 40 * thin, -200), (e + side * 14, -90), (e + side * 16, 80),
                    (e - side * 6 * thin, 150), (e - side * 26 * thin, 20), (e - side * 58 * thin, -130),
                    (x - CX + side * 40, top + 70)]
        elif kind == "fringe":
            mass = [(e - side * 70, -170), (e + side * 20, -130), (e + side * 46, -40), (e + side * 30, 60),
                    (e - side * 8, 40), (e - side * 34, -70)]
        elif kind == "bald":
            mass = [(e - side * 34, -130), (e + side * 26, -120), (e + side * 14, -86), (e + side * 56, -50),
                    (e + side * 16, -18), (e + side * 40, 30), (e - side * 8, 40), (e - side * 30, -30)]
        else:
            continue
        d = shape(image, _at(mass), c_, 12, shade=dk)
        line(d, curve((CX + e - side * 24, CY - 140), (CX + e - side * 4, CY - 60), (CX + e - side * 8, CY + 30)), 5, dk)
    if kind == "parted":
        w = wide + 14
        part = x - CX - 90
        mass = [(-w, -20), (-w - 6, -150), (-160, -252), (-40, -288), (90 * far, -282), (170 * far, -234),
                (w * far + 8, -140), (w * far, -20), (w * far - 40, -108), (110 * far, -168), (30, -190), (part, -226),
                (part - 30, -172), (-w + 46, -110)]
        d = shape(image, _at(mass), c_, 13, shade=dk)
        line(d, curve((CX + part, CY - 228), (CX + part + 20, CY - 256), (CX + part + 56, CY - 278)), 6)
        for i in range(3):
            line(d, curve((CX + part + 20 + 30 * i, CY - 214), (CX + part + 80 + 30 * i, CY - 232 + 14 * i),
                          (CX + part + 120 + 26 * i, CY - 182 + 18 * i)), 5, dk)
    if kind == "tousled":
        w = wide + 16
        mass = [(-w, -10), (-w - 26, -90), (-w, -130), (-w - 6, -200), (-150, -204), (-146, -270), (-70, -260), (-20, -308),
                (40, -262), (110 * far, -292), (132 * far, -232), (w * far, -226), (w * far - 6, -150),
                (w * far + 24, -90), (w * far, -10), (w * far - 36, -110), (100 * far, -128), (70, -172), (20, -132),
                (-20, -176), (-70, -130), (-110, -170), (-w + 40, -104)]
        d = shape(image, _at(mass), c_, 13, shade=dk)
        for dx in (-110, -30, 60):
            line(d, curve((CX + dx, CY - 248), (CX + dx + 22, CY - 212), (CX + dx + 8, CY - 180)), 6, dk)


def _hat(image, k, view, x):
    kind = k["hat"]
    if not kind:
        return
    top = k["half"][0][1]
    off = {"front": 0, "three_quarter": 18, "side": -16}[view]
    black, deep, lit = k.get("hat_c", ((38, 36, 48, 255), (16, 14, 22, 255), (92, 90, 112, 255)))
    h = CX + off
    if kind == "cap":
        cap, shade = (236, 224, 190, 255), (184, 170, 132, 255)
        y = CY + top + 20
        dome = [(h - 160, y + 40), (h - 138, y - 26), (h - 64, y - 62), (h, y - 68), (h + 64, y - 62), (h + 138, y - 26),
                (h + 160, y + 40), (h + 76, y + 18), (h, y + 12), (h - 76, y + 18)]
        d = shape(image, dome, cap, 14, shade=shade)
        d.ellipse(box(h - 14, y - 86, h + 14, y - 62), fill=cap, outline=INK, width=8 * SS)
        return
    y = CY + top + 66  # the brim's height on the forehead
    brim_w, brim_h, crown_w, crown_h = (286, 30, 172, 108) if kind == "flat" else (262, 26, 164, 150)
    if view == "side":
        brim_w, crown_w = brim_w * 0.96, crown_w * 1.06
    crown = [(h - crown_w, y), (h - crown_w - 6, y - crown_h * 0.6), (h - crown_w * 0.72, y - crown_h),
             (h, y - crown_h - (4 if kind == "flat" else 22)), (h + crown_w * 0.72, y - crown_h),
             (h + crown_w + 6, y - crown_h * 0.6), (h + crown_w, y)]
    brim = [(h - brim_w, y - 4), (h - brim_w * 0.7, y - brim_h), (h, y - brim_h - 6), (h + brim_w * 0.7, y - brim_h),
            (h + brim_w, y - 4), (h + brim_w * 0.72, y + brim_h), (h, y + brim_h + 6), (h - brim_w * 0.72, y + brim_h)]
    shape(image, brim, black, 14, shade=deep, light=lit)
    shape(image, crown, black, 14, shade=deep, light=lit)
    band = [(h - crown_w + 2, y - 52), (h, y - 38), (h + crown_w - 2, y - 52), (h + crown_w, y - 16), (h, y - 2),
            (h - crown_w, y - 16)]
    shape(image, band, (150, 46, 42, 255) if kind == "flat" else (78, 72, 92, 255), 9, round_=False)
    if kind == "flat":  # a brass buckle on the band, to the face's side
        bx = h + {"front": 0, "three_quarter": 70, "side": 108}[view]
        ImageDraw.Draw(image).rounded_rectangle(box(bx - 26, y - 46, bx + 26, y - 2), radius=5 * SS, fill=BRASS,
                                                outline=INK, width=8 * SS)


def _ear(image, k, x, y, mirror=1):
    g = k.get("ear", 1.0)
    ear = [(x + mirror * a * g, y + b * g) for a, b in [(16, -40), (-18, -50), (-42, -18), (-36, 30), (-10, 56), (14, 40)]]
    draw = shape(image, ear, k["skin"], 11, shade=k["shade"])
    line(draw, curve((x + mirror * -4, y - 22), (x + mirror * -24, y - 6), (x + mirror * -16, y + 22),
                     (x + mirror * 2, y + 30)), 6, k["shade"])


def _face_on(k, expression, view):
    """A front or three-quarter head (facing right)."""
    image = canvas(800, 900)
    turned = view == "three_quarter"
    wide = max(px for px, _ in k["half"])
    fx = CX + (58 if turned else 0)
    _hair_back(image, k, view)
    for side in () if k["hair"] == "long" else (-1,) if turned else (-1, 1):
        ex = CX + side * (wide + 8) if not turned else CX - wide * 0.92
        _ear(image, k, ex, CY + 26, mirror=1 if side < 0 else -1)
    _neck(image, k, view)
    face = _outline(k, view)
    shape(image, face, k["skin"], 16, shade=k["shade"], light=(255, 222, 172, 255))
    spread = k["spread"]
    left = fx - spread * (0.98 if turned else 1.0)
    right = fx + spread * (0.66 if turned else 1.0)
    far_w = 0.72 if turned else 1.0
    _blush(image, face, k, [(left - 30, CY + 80, 62), (right + 26 * far_w, CY + 80, 56 * far_w)])
    _hair_front(image, k, view, fx)
    ey = CY - 12
    draw = ImageDraw.Draw(image)
    if k.get("beard"):
        _beard(image, k, face, fx - (10 if turned else 0), view)
    _nose_front(image, k, fx + (4 if turned else 0), ey, 1.0 if turned else 0.0)
    _eye(image, left, ey, k, expression, 1.0, look=8 if turned else 0)
    _eye(image, right, ey, k, expression, far_w, look=8 if turned else 0)
    half = k["eye"][0] + 24
    _brow(image, left, ey - k["eye"][1] - 34, k, expression, -1, half)
    _brow(image, right, ey - k["eye"][1] - 34, k, expression, 1, half * far_w)
    my = CY + 168
    mx = fx + (10 if turned else 0)
    _mouth(image, k, expression, mx, my, 0.88 if turned else 1.0)
    if k.get("moustache"):
        _moustache(image, k, mx, CY + 138, view)
    draw = ImageDraw.Draw(image)
    if k.get("cheek_lines"):
        for side, x_, w in ((-1, left, 1.0), (1, right, far_w)):
            line(draw, curve((x_ + side * 58 * w, CY + 100), (x_ + side * 46 * w, CY + 150), (x_ + side * 24 * w, CY + 182)),
                 5, k["shade"])
    if k.get("freckles"):
        for x_ in (left - 14, right + 14):
            for dx, dy in ((-20, 0), (6, 12), (22, -4)):
                draw.ellipse(box(x_ + dx - 6, CY + 62 + dy - 5, x_ + dx + 6, CY + 62 + dy + 5), fill=k["shade"])
    _hat(image, k, view, fx)
    _neckwear(image, k, view, CX + (24 if turned else 0))
    return image


# The nose in profile, from the bridge (under the brow) to the upper lip: points in front of the face line.
SIDE_NOSE = {
    "bulb": [(184, -36), (208, 4), (256, 40), (274, 82), (252, 114), (208, 110)],
    "long": [(196, -30), (228, 14), (262, 68), (286, 112), (256, 120), (206, 108)],
    "button": [(172, -30), (180, 8), (218, 40), (236, 70), (220, 96), (190, 100)],
    "straight": [(188, -36), (206, 2), (230, 42), (254, 84), (240, 104), (200, 102)],
    "up": [(166, -30), (172, 8), (206, 44), (240, 52), (228, 86), (190, 98)],
    "flat": [(180, -28), (194, 14), (222, 56), (244, 88), (228, 116), (194, 112)],
}


def _side_outline(k):
    """The profile, facing screen right: skull, brow, nose, lips, chin and jaw, one closed line."""
    top = k["half"][0][1]
    low = k["half"][-1][1]  # the chin's depth, from the front view
    wide = max(px for px, _ in k["half"])
    jowl = 34 if wide > 232 and k["nose"] in ("flat", "bulb") else 0
    chin_x = {"long": 190, "button": 176, "bulb": 204, "up": 164, "flat": 184, "straight": 188}[k["nose"]]
    pts_ = [(-130, top + 34), (-20, top - 2), (92, top + 24), (160, -168), (184, -92), (168, -56)]
    pts_ += SIDE_NOSE[k["nose"]]
    pts_ += [(190, 130), (204, 146), (186, 164), (200, 182), (chin_x - 6, 208), (chin_x + 8, low - 46),
             (chin_x - 26, low - 4), (chin_x - 90, low - 4 + jowl * 0.3), (20, low - 40 + jowl), (-70, 176),
             (-160, 116), (-206, 6), (-212, -90), (-190, -182)]
    return _at(pts_)


def _profile(k, expression):
    """A true side view, facing screen right."""
    image = canvas(800, 900)
    _hair_back(image, k, "side")
    _neck(image, k, "side")
    face = _side_outline(k)
    shape(image, face, k["skin"], 16, shade=k["shade"], light=(255, 222, 172, 255))
    _blush(image, face, k, [(CX + 100, CY + 92, 60)])
    tip = SIDE_NOSE[k["nose"]]
    if k["nose"] in ("bulb",):  # the ruddy end of a drinker's nose
        _blush(image, face, {**k, "blush": (214, 80, 70, 150)}, [(CX + 244, CY + 76, 40)])
    draw = ImageDraw.Draw(image)
    # The wing of the nose and the nostril.
    end = tip[-1]
    line(draw, curve((CX + end[0] - 30, CY + end[1] - 46), (CX + end[0] - 44, CY + end[1] - 18),
                     (CX + end[0] - 26, CY + end[1] - 4), (CX + end[0] + 2, CY + end[1] - 8)), 7)
    if k.get("beard"):
        _beard(image, k, face, CX, "side")
    ey = CY - 14
    ex = CX + 118
    if any(expression in names for names in STRONG.values()):
        _strong_eye(image, ex, ey, k, expression)
    else:
        _eye(image, ex, ey, k, expression, 1.0, side=True, look=8)
    draw = ImageDraw.Draw(image)
    outer, inner = BROW_LIFT[expression]
    tilt = k["brow_tilt"]
    lift = k["eye"][1] + 34
    a, b = (ex - 62, ey - lift + outer - tilt), (ex + 50, ey - lift + inner + tilt)
    if expression == "aghast":  # the furrowed forehead of a man who will not have it
        for k_, up in enumerate((52, 76)):
            line(draw, curve((ex - 46 + 10 * k_, ey - lift - up), (ex, ey - lift - up - 12), (ex + 36 - 6 * k_, ey - lift - up)), 6, k["shade"])
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 12)
    line(draw, curve(a, mid, b), k["brow_w"] + 11)
    line(draw, curve(a, mid, b), k["brow_w"] - 3, k["brow"])
    fx, fy = CX + 190, CY + 164  # the corner of the lips at the front
    reach = k["mouth_w"] + 34
    lift_ = -18 if expression == "smile" else 14 if expression == "intent" else 2
    line(draw, curve((fx, fy), (fx - reach * 0.55, fy + 8), (fx - reach, fy + lift_)), 10)  # nobody speaks: it stays shut
    if k.get("cheek_lines"):
        line(draw, curve((CX + 140, CY + 108), (CX + 100, CY + 140), (CX + 88, CY + 188)), 5, k["shade"])
    if k.get("freckles"):
        for dx, dy in ((66, 62), (96, 74), (116, 56)):
            draw.ellipse(box(CX + dx - 6, CY + dy - 5, CX + dx + 6, CY + dy + 5), fill=k["shade"])
    if k.get("moustache"):
        _moustache(image, k, CX + 196, CY + 136, "side")
    _hair_front(image, k, "side", CX)
    if k["hair"] != "long":
        _ear(image, k, CX - 26, CY + 20)
    _hat(image, k, "side", CX)
    _neckwear(image, k, "side", CX)
    return image


def head(person, expression, view):
    k = PEOPLE[person]
    if view == "front":
        return _face_on(k, expression, "front")
    kind, way = view.rsplit("_", 1)
    image = _profile(k, expression) if kind == "side" else _face_on(k, expression, "three_quarter")
    return image if way == "right" else ImageOps.mirror(image)


def coat(person, view):
    """600x900: the coat (or robe) from the neck to below the knee, with sloped shoulders where the arms join.
    front, or three_quarter / side facing right."""
    k = PEOPLE[person]
    image = canvas(600, 900)
    button = BRASS if k["cut"] in ("double", "robe") else (158, 140, 118, 255)
    if view == "side":
        body = [(196, 50), (306, 24), (408, 60), (482, 180), (478, 320), (432, 450), (448, 640), (470, 860), (300, 876),
                (106, 872), (130, 660), (162, 470), (112, 300), (124, 140)]
        shape(image, body, k["coat"], 0, shade=k["deep"], light=k["light"])
        if k["cut"] != "robe":
            front = [(378, 52), (448, 140), (474, 270), (442, 420), (410, 470), (400, 300), (364, 120)]
            shape(image, front, k["vest"], 10, shade=k["vest_shade"], round_=False)
            draw = ImageDraw.Draw(image)
            line(draw, [(410, 470), (428, 640), (438, 858)], 9)
            for y in range(170, 440, 66):
                draw.ellipse(box(425, y - 11, 447, y + 11), fill=button, outline=INK, width=5 * SS)
            line(draw, [(270, 520), (390, 534)], 12)
        else:
            shape(image, [(364, 46), (452, 140), (448, 500), (466, 860), (420, 862), (398, 480), (348, 120)], k["vest"], 10,
                  shade=k["vest_shade"], round_=False)
        draw = ImageDraw.Draw(image)
        line(draw, curve((240, 500), (226, 660), (232, 862)), 7, k["deep"])
        line(draw, smooth(body) + smooth(body)[:2], 17)
        return image
    turned = view == "three_quarter"
    mid = 344 if turned else 300
    f = 0.8 if turned else 1.0
    half = [(70, 12), (150, 52), (214, 112), (230, 200), (214, 310), (206, 440), (230, 640), (258, 858), (130, 878),
            (0, 866)]
    left = [(300 - x, y) for x, y in half]
    right = [(300 + x * (f if x > 60 else 1.0), y) for x, y in half]
    if turned:
        right[0] = (388, 14)
    body = right + left[::-1][1:]
    shape(image, body, k["coat"], 0, shade=k["deep"], light=k["light"])
    draw = ImageDraw.Draw(image)
    cut = k["cut"]
    if cut == "robe":
        for side in (-1, 1):
            x = mid + side * 46
            band = [(x - 30, 40), (x + 30, 40), (x + 40 + side * 14, 860), (x - 34 + side * 14, 860)]
            shape(image, band, k["vest"], 10, shade=k["vest_shade"], round_=False)
        draw = ImageDraw.Draw(image)
        line(draw, curve((mid - 70, 60), (mid, 210), (mid + 70, 60)), 7)
        draw.rounded_rectangle(box(mid - 12, 208, mid + 12, 306), radius=4 * SS, fill=BRASS, outline=INK, width=7 * SS)
        draw.rounded_rectangle(box(mid - 42, 234, mid + 42, 258), radius=4 * SS, fill=BRASS, outline=INK, width=7 * SS)
    else:
        vest = [(mid - 82 * f, 34), (mid, 92), (mid + 82 * f, 34), (mid + 66 * f, 300), (mid + 74 * f, 500), (mid, 540),
                (mid - 74, 500), (mid - 66, 300)]
        shape(image, vest, k["vest"], 11, shade=k["vest_shade"], round_=False)
        draw = ImageDraw.Draw(image)
        line(draw, [(mid, 540), (mid + 6, 866)], 9)
        for side in (-1, 1):
            w = f if side > 0 else 1.0
            lapel = [(mid + side * 72 * w, 30), (mid + side * 128 * w, 62), (mid + side * 112 * w, 120),
                     (mid + side * 138 * w, 150), (mid + side * 86 * w, 290), (mid + side * 62 * w, 330),
                     (mid + side * 76 * w, 160)]
            shape(image, lapel, k["light"], 10, round_=False, shade=k["deep"])
            draw = ImageDraw.Draw(image)
            line(draw, [(mid + side * 92 * w, 560), (mid + side * 168 * w, 572)], 12)
        columns = (-52, 52) if cut == "double" else (0,)
        for c_ in columns:
            for y in range(150 if not c_ else 340, 520, 60):
                x = mid + c_ * f
                draw.ellipse(box(x - 12, y - 12, x + 12, y + 12), fill=button, outline=INK, width=5 * SS)
    draw = ImageDraw.Draw(image)
    line(draw, smooth(body) + smooth(body)[:2], 17)
    return image


def hand(person, pose):
    k = PEOPLE[person]
    return _scholar_hand(pose, skin=k["skin"], sleeve=k["coat"], sleeve_light=k["light"], sleeve_deep=k["deep"],
                         cuff=LINEN, cuff_shade=LINEN_SHADE, finger=1.0, creases=False)


# Head-and-chest bodies, each person his own build: half the shoulder width, how far the shoulders drop, how much the
# waist draws in (below nothing: it swells), and, seen from the side, how far the back and the chest reach.
BUILD = {
    "captain": (274, -30, 6, 180, 196),
    "minister": (238, 40, 6, 158, 124),
    "bishop": (262, 30, -20, 180, 170),
    "rayleigh": (236, 6, 16, 150, 142),
    "friend_a": (212, 24, 14, 138, 132),
    "friend_b": (262, 46, -24, 188, 204),
    "traveller": (244, 12, 24, 160, 160),
}


def _mix(a, b, f):
    return tuple(int(x * (1 - f) + y * f) for x, y in zip(a[:3], b[:3])) + (255,)


def bust(person, view, foot=900):
    """600x900: head-and-chest body for a chest-up Shot: shaped shoulders, a collar that rises round the neck and no
    arms, hem or pockets, so that the frame cuts him at the chest. front, or three_quarter / side facing right."""
    k = PEOPLE[person]
    wide, drop, waist, back, chest = BUILD[person]
    image = canvas(600, foot)
    cut = k["cut"]
    button = BRASS if cut in ("double", "robe") else (158, 140, 118, 255)
    if view == "side":
        hump = 232 + drop * 0.5 - (60 if person == "minister" else 0)
        body = [(212, 44), (300, 26), (392, 52), (300 + chest * 0.74, 150 + drop * 0.4), (300 + chest, 290),
                (300 + chest - waist * 0.6, 520), (300 + chest - 14, foot), (300 - back + 40, foot),
                (300 - back + 16 + waist * 0.5, 560), (300 - back, hump + 130), (300 - back + 14, hump), (168, 112 + drop * 0.4)]
        shape(image, body, k["coat"], 0, shade=k["deep"], light=k["light"])
        draw = ImageDraw.Draw(image)
        line(draw, smooth(body) + smooth(body)[:2], 17)
        opening = [(384, 70), (300 + chest * 0.74 - 10, 160 + drop * 0.4), (300 + chest - 20, 290),
                   (300 + chest - waist * 0.6 - 24, 520), (300 + chest - 34, foot)]
        if cut in ("double", "robe"):
            edge = curve(*opening)
            draw.line(pts([(x - 16, y) for x, y in edge]), fill=k["vest"], width=26 * SS, joint="curve")
            line(draw, [(x - 34, y) for x, y in edge], 8)
        for y in range(250, foot, 96):  # buttons down the front edge
            x = 300 + chest - 52 - waist * 0.5 * min(1.0, (y - 250) / 270)
            draw.ellipse(box(x - 9, y - 13, x + 9, y + 13), fill=button, outline=INK, width=5 * SS)
        line(draw, curve((250, 150 + drop * 0.5), (316, 232 + drop * 0.5), (322, 330 + drop * 0.5), (300, 420)), 6, k["deep"])
        # the collar standing behind the neck
        shape(image, [(196, 62), (232, 28), (262, 70), (326, 84), (316, 122), (242, 112)], _mix(k["coat"], k["light"], 0.45),
              12, shade=k["deep"])
        return image
    turned = view == "three_quarter"
    mid = 334 if turned else 300
    f = 0.82 if turned else 1.0
    right = [(96, 20), (wide * 0.62, 46 + drop * 0.45), (wide - 40, 100 + drop * 0.9), (wide, 196 + drop),
             (wide - 4, 350 + drop * 0.6), (wide - waist, 580), (wide - waist, 900)]
    body = [(300 + x * (f if x > 120 else 1.0) + (mid - 300) * max(0, 1 - y / 300), y) for x, y in right]
    body += [(300 - x * (1.04 if turned else 1.0), y) for x, y in right[::-1]]
    shape(image, body, k["coat"], 0, shade=k["deep"], light=k["light"])
    draw = ImageDraw.Draw(image)
    line(draw, smooth(body) + smooth(body)[:2], 17)

    def m(side, x, y):
        return (mid + side * x * (f if side > 0 else 1.0), y)

    if cut == "robe":
        for side in (-1, 1):
            band = [m(side, 16, 90), m(side, 88, 70), m(side, 112, 900), m(side, 30, 900)]
            shape(image, band, k["vest"], 10, shade=k["vest_shade"], round_=False)
        draw = ImageDraw.Draw(image)
        line(draw, curve((mid - 70, 190), (mid, 300), (mid + 70, 190)), 7)
        draw.rounded_rectangle(box(mid - 13, 300, mid + 13, 420), radius=4 * SS, fill=BRASS, outline=INK, width=7 * SS)
        draw.rounded_rectangle(box(mid - 48, 332, mid + 48, 358), radius=4 * SS, fill=BRASS, outline=INK, width=7 * SS)
    elif person == "minister":  # a black coat buttoned to the neck
        line(draw, curve((mid, 150), (mid + 4, 520), (mid + 2, 900)), 9)
        for y in range(210, 900, 84):
            draw.ellipse(box(mid + 14, y - 11, mid + 36, y + 11), fill=button, outline=INK, width=5 * SS)
    else:
        deep_v = 440 if cut == "double" else 500
        vest = [(mid - 92 * f, 76), (mid, 120), (mid + 92 * f, 76), (mid + 30 * f, deep_v), (mid, deep_v + 30), (mid - 30, deep_v)]
        shape(image, vest, k["vest"], 11, shade=k["vest_shade"], round_=False)
        draw = ImageDraw.Draw(image)
        line(draw, [(mid, deep_v + 30), (mid + 4, 900)], 9)
        for y in range(230, deep_v, 62):
            draw.ellipse(box(mid - 10, y - 10, mid + 10, y + 10), fill=button, outline=INK, width=5 * SS)
        for side in (-1, 1):
            out = 1.28 if cut == "double" else 1.0
            lapel = [m(side, 88, 74), m(side, 148 * out, 130), m(side, 122 * out, 182), m(side, 156 * out, 214),
                     m(side, 30, deep_v + 24), m(side, 52, 320)]
            shape(image, lapel, _mix(k["coat"], k["light"], 0.45), 11, shade=k["deep"], round_=False)
        if cut == "double":
            draw = ImageDraw.Draw(image)
            for side in (-1, 1):
                for y in range(deep_v + 10, 900, 104):
                    x, _ = m(side, 92, y)
                    draw.ellipse(box(x - 17, y - 17, x + 17, y + 17), fill=button, outline=INK, width=7 * SS)
    for side in (-1, 1):  # the collar rising behind the neck-wear
        flap = [m(side, 56, 14), m(side, 100, 34), m(side, 118, 92), m(side, 74, 118)]
        shape(image, flap, _mix(k["coat"], k["light"], 0.6), 9, round_=False)
    return image


def formed(person, view):
    """600x1400: the chest-up body with its shoulders formed (the slope from the neck, the round of the shoulder and the
    upper arm hanging from it) and long enough to run out of the bottom of the frame. front, or side facing right."""
    k = PEOPLE[person]
    wide, drop, waist, back, chest = BUILD[person]
    wide = min(wide, 262)
    image = canvas(600, 1400)
    button = BRASS if k["cut"] in ("double", "robe") else (158, 140, 118, 255)
    seam = _mix(k["deep"], (0, 0, 0), 0.35)
    if view == "side":
        back, chest = min(232, back * 1.25), min(236, chest * 1.3)  # a full chest seen side on, not a post
        body = [(214, 40), (300, 24), (388, 50), (300 + chest * 0.78, 138 + drop * 0.4), (300 + chest, 280),
                (300 + chest - 18, 520), (300 + chest - 22, 900), (300 + chest - 16, 1394), (300 - back + 36, 1394),
                (300 - back + 26, 900), (300 - back + 34, 560), (300 - back - 6, 320 + drop * 0.4),
                (300 - back + 6, 196 + drop * 0.5), (206, 96 + drop * 0.4)]
        shape(image, body, k["coat"], 0, shade=k["deep"], light=k["light"])
        draw = ImageDraw.Draw(image)
        line(draw, smooth(body) + smooth(body)[:2], 17)
        opening = curve((386, 68), (300 + chest * 0.78 - 14, 150 + drop * 0.4), (300 + chest - 26, 290),
                        (300 + chest - 46, 520), (300 + chest - 48, 900), (300 + chest - 42, 1390))
        if k["cut"] in ("double", "robe"):
            draw.line(pts([(x - 12, y) for x, y in opening]), fill=k["vest"], width=24 * SS, joint="curve")
        line(draw, [(x - 30, y) for x, y in opening], 8, seam)
        for y in range(250, 1340, 104):
            x = 300 + chest - 46 - 24 * min(1.0, max(0.0, (y - 280) / 220))
            draw.ellipse(box(x - 9, y - 13, x + 9, y + 13), fill=button, outline=INK, width=5 * SS)
        if person == "traveller":  # his arm hangs by his side, the hand below the crop: no asked hand covers it
            rear = curve((244, 214), (218, 330), (212, 500), (222, 700), (246, 880))
            fore = curve((352, 252), (358, 390), (336, 540), (352, 720), (372, 880))
            draw.polygon(pts(curve((244, 214), (306, 176), (352, 252)) + fore + rear[::-1]), fill=_mix(k["coat"], k["light"], 0.2))
            line(draw, curve((246, 880), (306, 898), (372, 880)), 9, seam)  # the cuff
            line(draw, curve((244, 214), (306, 176), (352, 252)), 9, seam)
            line(draw, rear, 9, seam)
            line(draw, fore, 9, seam)
        # the collar standing behind the neck
        shape(image, [(196, 62), (232, 28), (262, 70), (326, 84), (316, 122), (242, 112)], _mix(k["coat"], k["light"], 0.45),
              12, shade=k["deep"])
        return image
    right = [(96, 20), (wide * 0.6, 50 + drop * 0.5), (wide - 34, 90 + drop * 0.9), (wide + 4, 156 + drop),
             (wide + 10, 250 + drop), (wide - 4, 420 + drop), (wide - 12, 700), (wide - 24, 1000), (wide - 20, 1394)]
    body = [(300 + x, y) for x, y in right] + [(300 - x, y) for x, y in right[::-1]]
    shape(image, body, k["coat"], 0, shade=k["deep"], light=k["light"])
    draw = ImageDraw.Draw(image)
    line(draw, smooth(body) + smooth(body)[:2], 17)
    for side in (-1, 1):  # where each upper arm lies against the body

        def at(x, y):
            return (300 + side * x, y)

        line(draw, curve(at(wide - 62, 200 + drop), at(wide - 76, 340 + drop), at(wide - 82, 640), at(wide - 74, 1000),
                         at(wide - 80, 1390)), 10, seam)
    if k["cut"] == "robe":
        for side in (-1, 1):
            band = [(300 + side * 16, 90), (300 + side * 82, 70), (300 + side * 100, 1394), (300 + side * 30, 1394)]
            shape(image, band, k["vest"], 10, shade=k["vest_shade"], round_=False)
        draw = ImageDraw.Draw(image)
        line(draw, curve((232, 190), (300, 300), (368, 190)), 7)
        draw.rounded_rectangle(box(287, 300, 313, 420), radius=4 * SS, fill=BRASS, outline=INK, width=7 * SS)
        draw.rounded_rectangle(box(252, 332, 348, 358), radius=4 * SS, fill=BRASS, outline=INK, width=7 * SS)
    else:
        vest = [(214, 76), (300, 120), (386, 76), (328, 470), (300, 500), (272, 470)]
        shape(image, vest, k["vest"], 11, shade=k["vest_shade"], round_=False)
        draw = ImageDraw.Draw(image)
        line(draw, [(300, 500), (304, 1394)], 9)
        for y in range(230, 470, 62):
            draw.ellipse(box(290, y - 10, 310, y + 10), fill=button, outline=INK, width=5 * SS)
        for side in (-1, 1):
            lapel = [(300 + side * x, y) for x, y in ((88, 74), (146, 130), (122, 182), (154, 214), (30, 494), (52, 320))]
            shape(image, lapel, _mix(k["coat"], k["light"], 0.45), 11, shade=k["deep"], round_=False)
    for side in (-1, 1):
        flap = [(300 + side * x, y) for x, y in ((56, 14), (100, 34), (118, 92), (74, 118))]
        shape(image, flap, _mix(k["coat"], k["light"], 0.6), 9, round_=False)
    return image


def barrel():
    """520x760: a standing water barrel: bowed staves, two iron hoops and the lid seen a little from above."""
    image = canvas(520, 760)
    wood, shade, lit = (150, 98, 56, 255), (96, 60, 34, 255), (196, 140, 86, 255)
    body = [(70, 90), (260, 66), (450, 90), (494, 250), (504, 400), (494, 560), (452, 730), (260, 750), (68, 730), (26, 560),
            (16, 400), (26, 250)]
    shape(image, body, wood, 16, shade=shade, light=lit)
    draw = ImageDraw.Draw(image)
    for x, bow in ((130, -46), (196, -24), (262, 0), (328, 24), (394, 46)):
        line(draw, curve((x, 100), (x + bow, 400), (x, 736)), 7, shade)
    for y in (196, 560):
        hoop = curve((24, y), (260, y + 40), (496, y))
        line(draw, hoop, 46)
        line(draw, hoop, 30, (112, 110, 124, 255))
    draw.ellipse(box(66, 30, 454, 132), fill=lit, outline=INK, width=16 * SS)
    draw.ellipse(box(98, 50, 422, 112), fill=wood, outline=INK, width=8 * SS)
    return image


def draw(folder):
    save(barrel(), folder / "figure_barrel.png")
    for person, expressions in STRONG.items():
        for expression in expressions:
            for view in ("side_right", "side_left"):
                picture = head(person, expression, view)
                for mouth in ("closed", "open"):
                    save(picture, folder / f"figure_{person}_head_{view}_{expression}_{mouth}.png")
    for person in PEOPLE:
        for view in VIEWS:
            for expression in EXPRESSIONS:
                picture = head(person, expression, view)
                for mouth in ("closed", "open"):
                    save(picture, folder / f"figure_{person}_head_{view}_{expression}_{mouth}.png")
        for name in ("front", "three_quarter", "side"):
            picture = coat(person, name)
            if name == "front":
                save(picture, folder / f"figure_{person}_coat_front.png")
            else:
                save(picture, folder / f"figure_{person}_coat_{name}_right.png")
                save(ImageOps.mirror(picture), folder / f"figure_{person}_coat_{name}_left.png")
        for name in ("front", "three_quarter", "side"):
            picture = bust(person, name)
            if name == "front":
                save(picture, folder / f"figure_{person}_coat_bust_front.png")
            else:
                save(picture, folder / f"figure_{person}_coat_bust_{name}_right.png")
                save(ImageOps.mirror(picture), folder / f"figure_{person}_coat_bust_{name}_left.png")
        if person in ("bishop", "traveller", "rayleigh"):  # the side bust drawn longer, for a small head high in the frame
            long_one = bust(person, "side", 1400)
            save(long_one, folder / f"figure_{person}_coat_long_side_right.png")
            save(ImageOps.mirror(long_one), folder / f"figure_{person}_coat_long_side_left.png")
        save(formed(person, "front"), folder / f"figure_{person}_coat_formed_front.png")
        side_on = formed(person, "side")
        save(side_on, folder / f"figure_{person}_coat_formed_side_right.png")
        save(ImageOps.mirror(side_on), folder / f"figure_{person}_coat_formed_side_left.png")
        for pose in ("grip", "cup", "point", "open", "fist"):
            save(hand(person, pose), folder / f"figure_{person}_hand_{pose}.png")
        save(_shoe(), folder / f"figure_{person}_shoe.png")
        _shadow().save(folder / f"figure_{person}_shadow.png")
