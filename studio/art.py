"""Drawn textures for the 2.5D Look: character sprites, banner and wood.

Drawn at 4x and scaled down so the ink outlines stay clean.
"""

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

SS = 4
INK = (22, 18, 20, 255)
SKIN = (253, 249, 244, 255)
HAIR = (38, 31, 38, 255)
HAIR_LIGHT = (84, 66, 70, 255)
BAND = (224, 160, 52, 255)
TUNIC = (24, 122, 122, 255)
TUNIC_STITCH = (92, 178, 168, 255)
LEATHER = (122, 76, 40, 255)

EXPRESSIONS = ["focused_squint", "effort_grit", "blink", "surprised_wide", "proud_grin"]


def _canvas(w, h):
    image = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    return image, ImageDraw.Draw(image)


def _save(image, path):
    image.resize((image.width // SS, image.height // SS), Image.Resampling.LANCZOS).save(path)


def _s(*values):
    return [v * SS for v in values]


def _line(draw, points, width, fill=INK):
    pts = [(x * SS, y * SS) for x, y in points]
    draw.line(pts, fill=fill, width=int(width * SS), joint="curve")
    r = width * SS / 2
    for x, y in (pts[0], pts[-1]):
        draw.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def _shade(image, mask, color, offset):
    """Soft shadow along one side of a flat shape."""
    moved = Image.new("L", mask.size, 0)
    moved.paste(mask, offset)
    rim = Image.composite(Image.new("L", mask.size, 0), mask, moved)
    rim = rim.filter(ImageFilter.GaussianBlur(10 * SS))
    rim = Image.composite(rim, Image.new("L", mask.size, 0), mask)
    layer = Image.new("RGBA", mask.size, color)
    layer.putalpha(rim)
    image.alpha_composite(layer)


def head(expression, turn, mouth=None):
    """One head sprite. turn is how far the face looks to screen right, in pixels.

    mouth "closed" or "open" replaces the expression's own mouth, for acting Dialogue Lines.
    """
    image, draw = _canvas(640, 640)
    cx, cy, r = 320, 345, 248

    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).ellipse(_s(cx - r, cy - r, cx + r, cy + r), fill=255)
    draw.ellipse(_s(cx - r, cy - r, cx + r, cy + r), fill=SKIN)
    _shade(image, mask, (150, 140, 170, 255), (-34 * SS, -40 * SS))
    _shade(image, mask, (255, 214, 140, 255), (22 * SS, 18 * SS))
    draw = ImageDraw.Draw(image)
    draw.ellipse(_s(cx - r, cy - r, cx + r, cy + r), outline=INK, width=18 * SS)

    rng = random.Random(7)
    hair = [(cx - r - 6, cy - 20)]
    for i in range(0, 25):
        a = math.radians(184 + i * 7.1)
        rr = r + (34 if i % 2 else 6) + rng.randint(-6, 8)
        hair.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    hair += [(cx + r + 4, cy - 14), (cx + r - 40, cy - 60), (cx + 150, cy - 140),
             (cx + 30, cy - 120), (cx - 20, cy - 165), (cx - 90, cy - 118),
             (cx - 170, cy - 125), (cx - r + 30, cy - 40)]
    draw.polygon([(x * SS, y * SS) for x, y in hair], fill=HAIR)
    _line(draw, hair + [hair[0]], 13)
    for x0 in range(-150, 170, 55):
        _line(draw, [(cx + x0, cy - 212), (cx + x0 + 34, cy - 232), (cx + x0 + 62, cy - 226)],
              7, HAIR_LIGHT)
    draw.ellipse(_s(cx - 66, 44, cx + 36, 124), fill=HAIR, outline=INK, width=12 * SS)
    _line(draw, [(cx - 52, 108), (cx + 22, 108)], 24)
    _line(draw, [(cx - 52, 108), (cx + 22, 108)], 11, BAND)

    band = [(cx - r + 8, cy - 105), (cx - 90, cy - 162), (cx + 60, cy - 170), (cx + r - 12, cy - 112)]
    _line(draw, band, 52)
    _line(draw, band, 30, BAND)

    ex, ey = cx + turn, cy + 6
    left, right = (ex - 70, ey), (ex + 78, ey)

    if expression == "blink":
        for x, y in (left, right):
            _line(draw, [(x - 36, y), (x, y + 12), (x + 36, y)], 15)
    elif expression == "surprised_wide":
        for x, y in (left, right):
            draw.ellipse(_s(x - 38, y - 48, x + 38, y + 48), fill=SKIN, outline=INK, width=11 * SS)
            draw.ellipse(_s(x - 17, y - 20, x + 17, y + 20), fill=INK)
    elif expression == "proud_grin":
        for x, y in (left, right):
            _line(draw, [(x - 38, y + 12), (x - 18, y - 14), (x, y - 20), (x + 18, y - 14),
                         (x + 38, y + 12)], 17)
    elif expression == "effort_grit":
        _line(draw, [(left[0] - 34, ey - 22), (left[0] + 30, ey), (left[0] - 34, ey + 18)], 16)
        _line(draw, [(right[0] + 34, ey - 22), (right[0] - 30, ey), (right[0] + 34, ey + 18)], 16)
    else:
        for x, y in (left, right):
            draw.chord(_s(x - 34, y - 36, x + 34, y + 36), 0, 180, fill=INK)
            _line(draw, [(x - 40, y - 3), (x + 40, y - 3)], 14)

    brows = {
        "focused_squint": ((-82, -52), (-60, -58)),
        "effort_grit": ((-92, -46), (-48, -48)),
        "blink": ((-76, -62), (-66, -66)),
        "surprised_wide": ((-92, -112), (-104, -90)),
        "proud_grin": ((-70, -80), (-84, -70)),
    }[expression]
    (outer, inner), (in2, out2) = brows
    _line(draw, [(left[0] - 44, ey + outer), (left[0] + 36, ey + inner)], 19)
    _line(draw, [(right[0] - 36, ey + in2), (right[0] + 44, ey + out2)], 19)

    mx, my = cx + turn + 10, cy + 112
    if mouth == "closed":
        _line(draw, [(mx - 36, my), (mx, my + 8), (mx + 36, my)], 13)
    elif mouth == "open":
        draw.ellipse(_s(mx - 44, my - 30, mx + 44, my + 46), fill=(96, 26, 34, 255),
                     outline=INK, width=12 * SS)
        draw.chord(_s(mx - 30, my + 2, mx + 30, my + 46), 0, 180, fill=(214, 88, 96, 255))
    elif expression == "surprised_wide":
        draw.ellipse(_s(mx - 38, my - 40, mx + 38, my + 52), fill=(96, 26, 34, 255),
                     outline=INK, width=12 * SS)
        draw.chord(_s(mx - 28, my + 8, mx + 28, my + 52), 0, 180, fill=(214, 88, 96, 255))
    elif expression == "proud_grin":
        draw.chord(_s(mx - 92, my - 92, mx + 92, my + 62), 12, 168, fill=(110, 30, 40, 255),
                   outline=INK, width=12 * SS)
        draw.rectangle(_s(mx - 66, my + 4, mx + 66, my + 22), fill=SKIN)
        _line(draw, [(mx - 86, my + 3), (mx + 86, my + 3)], 12)
    elif expression == "effort_grit":
        draw.rounded_rectangle(_s(mx - 62, my - 22, mx + 62, my + 32), radius=24 * SS,
                               fill=SKIN, outline=INK, width=12 * SS)
        _line(draw, [(mx - 56, my + 5), (mx + 56, my + 5)], 8)
        for dx in (-28, 4, 34):
            _line(draw, [(mx + dx, my - 18), (mx + dx, my + 28)], 7)
    else:
        draw.ellipse(_s(mx - 22, my - 18, mx + 22, my + 24), fill=(118, 40, 48, 255),
                     outline=INK, width=10 * SS)
        _line(draw, [(mx - 46, my - 24), (mx - 14, my - 32)], 9)
    return image


def torso():
    image, draw = _canvas(420, 560)
    body = [(130, 40), (200, 14), (285, 30), (345, 90), (368, 210), (388, 430), (372, 505),
            (290, 535), (130, 540), (46, 515), (34, 440), (50, 260), (72, 120)]
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).polygon([(x * SS, y * SS) for x, y in body], fill=255)

    cloth = Image.new("RGBA", image.size, TUNIC)
    stitch = ImageDraw.Draw(cloth)
    for k in range(-560, 980, 52):
        _line(stitch, [(k, 0), (k + 560, 560)], 4, TUNIC_STITCH)
        _line(stitch, [(k + 560, 0), (k, 560)], 4, TUNIC_STITCH)
    _shade(cloth, mask, (6, 40, 56, 255), (-60 * SS, -30 * SS))
    _shade(cloth, mask, (214, 226, 140, 255), (30 * SS, 16 * SS))
    _line(stitch, [(0, 356), (205, 384), (420, 348)], 62)
    _line(stitch, [(0, 356), (205, 384), (420, 348)], 40, LEATHER)
    image.paste(cloth, (0, 0), mask)
    draw = ImageDraw.Draw(image)

    _line(draw, [(150, 36), (222, 150), (292, 34)], 17)
    _line(draw, [(222, 150), (238, 340)], 10)
    draw.rounded_rectangle(_s(200, 352, 264, 414), radius=8 * SS, fill=BAND, outline=INK,
                           width=9 * SS)
    _line(draw, body + [body[0]], 18)
    return image


def banner():
    """Our own emblem: a white crane under a gold sun."""
    image, draw = _canvas(300, 760)
    blue, gold, white = (26, 62, 168, 255), (236, 188, 56, 255), (240, 240, 236, 255)
    draw.rectangle(_s(10, 10, 290, 700), fill=blue)
    draw.rectangle(_s(26, 26, 274, 684), outline=gold, width=11 * SS)
    for x in range(14, 290, 13):
        _line(draw, [(x, 698), (x, 746)], 6, blue)
    draw.ellipse(_s(100, 70, 200, 170), fill=gold)
    draw.ellipse(_s(88, 300, 214, 396), fill=white)
    _line(draw, [(170, 320), (196, 262), (168, 228), (190, 204)], 20, white)
    draw.ellipse(_s(168, 180, 218, 222), fill=white)
    _line(draw, [(210, 200), (254, 214)], 9, gold)
    draw.polygon([tuple(_s(*p)) for p in [(100, 330), (42, 226), (130, 260), (176, 332)]], fill=white)
    draw.polygon([tuple(_s(*p)) for p in [(106, 372), (48, 466), (140, 392)]], fill=white)
    _line(draw, [(140, 388), (132, 500), (104, 522)], 10, white)
    _line(draw, [(168, 386), (180, 504), (210, 520)], 10, white)
    _line(draw, [(62, 640), (150, 566), (238, 640)], 24, gold)
    return image


def wood(width, height, base, seed=3):
    rng = random.Random(seed)
    image = Image.new("RGBA", (width, height), base + (255,))
    draw = ImageDraw.Draw(image)
    for _ in range(width * height // 900):
        x, y = rng.randrange(width), rng.randrange(height)
        d = rng.randint(-22, 16)
        color = tuple(max(0, min(255, c + d)) for c in base) + (255,)
        draw.line([(x, y), (x + rng.randint(40, 180), y + rng.randint(-2, 2))], fill=color, width=2)
    image = image.filter(ImageFilter.GaussianBlur(0.8))
    return image


def gate_view():
    """What shows through the arch: sky, far hills and a road."""
    image = Image.new("RGBA", (480, 736), (0, 0, 0, 255))
    draw = ImageDraw.Draw(image)
    for y in range(736):
        k = min(1.0, y / 430)
        draw.line([(0, y), (480, y)], fill=(int(120 + 135 * k), int(178 + 48 * k), int(235 - 75 * k), 255))
    draw.polygon([(0, 470), (110, 390), (230, 450), (350, 370), (480, 440), (480, 736), (0, 736)],
                 fill=(120, 150, 90, 255))
    draw.polygon([(0, 540), (170, 480), (300, 530), (480, 500), (480, 736), (0, 736)],
                 fill=(150, 178, 74, 255))
    draw.polygon([(205, 510), (265, 510), (420, 736), (60, 736)], fill=(206, 168, 108, 255))
    return image.filter(ImageFilter.GaussianBlur(5))


def _poly(draw, points, fill, width=9):
    draw.polygon([(x * SS, y * SS) for x, y in points], fill=fill)
    if width:
        _line(draw, list(points) + [points[0]], width)


def _oval(draw, box, fill, width=9):
    draw.ellipse(_s(*box), fill=fill, outline=INK if width else None, width=width * SS)


def soldier(step):
    """One marching soldier with a spear; step 0 or 1 picks the leading leg."""
    image, draw = _canvas(220, 440)
    spread = (34, 12) if step == 0 else (12, 34)
    for x, dx in ((92, -spread[0]), (128, spread[1])):
        _line(draw, [(x, 300), (x + dx * 0.5, 360), (x + dx, 425)], 15)
    _line(draw, [(182, 40), (182, 372)], 10, LEATHER)
    _poly(draw, [(182, 8), (198, 54), (182, 70), (166, 54)], (196, 202, 214, 255))
    _poly(draw, [(76, 178), (144, 178), (166, 312), (54, 312)], (226, 168, 46, 255))
    _line(draw, [(66, 262), (154, 262)], 20, LEATHER)
    _line(draw, [(134, 205), (182, 232)], 15)
    _line(draw, [(86, 205), (60, 262)], 15)
    _oval(draw, (50, 66, 170, 186), SKIN, 11)
    _poly(draw, [(46, 108), (62, 62), (110, 42), (158, 62), (174, 108)], (150, 156, 170, 255), 11)
    _line(draw, [(110, 44), (110, 18)], 12, (190, 46, 36, 255))
    for x in (90, 132):
        _oval(draw, (x - 7, 124, x + 7, 140), INK, 0)
    _line(draw, [(96, 164), (124, 160)], 8)
    return image


def commander():
    image, draw = _canvas(420, 540)
    _poly(draw, [(130, 220), (290, 220), (372, 500), (48, 500)], (170, 36, 32, 255), 12)
    _poly(draw, [(128, 236), (292, 236), (322, 470), (98, 470)], (52, 48, 62, 255), 12)
    for y in range(270, 450, 36):
        for x in range(132, 300, 36):
            _oval(draw, (x - 6, y - 6, x + 6, y + 6), BAND, 0)
    _line(draw, [(118, 372), (302, 372)], 28, (190, 46, 36, 255))
    _line(draw, [(300, 262), (352, 300), (368, 232)], 22)
    _line(draw, [(368, 232), (406, 40)], 15, (200, 208, 220, 255))
    _line(draw, [(350, 226), (392, 240)], 13, BAND)
    _oval(draw, (116, 70, 304, 258), SKIN, 13)
    _poly(draw, [(104, 148), (130, 70), (210, 46), (290, 70), (316, 148)], (44, 40, 52, 255), 12)
    _line(draw, [(110, 142), (310, 142)], 18, BAND)
    _line(draw, [(168, 78), (122, 18)], 17, BAND)
    _line(draw, [(252, 78), (298, 18)], 17, BAND)
    _line(draw, [(146, 168), (194, 184)], 13)
    _line(draw, [(274, 168), (226, 184)], 13)
    for x in (174, 246):
        _oval(draw, (x - 10, 188, x + 10, 210), INK, 0)
    _poly(draw, [(168, 226), (252, 226), (232, 292), (210, 306), (188, 292)], HAIR, 8)
    return image


def tree(seed):
    rng = random.Random(seed)
    image, draw = _canvas(300, 320)
    _line(draw, [(150, 300), (150, 220)], 30, (96, 62, 38, 255))
    clumps = [(150 + rng.randint(-75, 75), 150 + rng.randint(-70, 55), rng.randint(46, 66))
              for _ in range(11)]
    for x, y, r in clumps:
        _oval(draw, (x - r - 6, y - r - 6, x + r + 6, y + r + 6), (30, 66, 36, 255), 0)
    for color, shrink, lift in (((62, 132, 46, 255), 1.0, 0), ((98, 168, 54, 255), 0.7, 12),
                                ((142, 200, 72, 255), 0.36, 24)):
        for x, y, r in clumps:
            rr = r * shrink
            _oval(draw, (x - rr - lift * 0.5, y - rr - lift, x + rr - lift * 0.5, y + rr - lift), color, 0)
    return image


def ridge(seed, body, light, base, swing, speckle=None):
    """A wide painted mountain or hill line with a see-through sky above it."""
    rng = random.Random(seed)
    width, height = 2048, 420
    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    points = []
    for x in range(0, width + 64, 64):
        y = max(40, min(height - 80, base + rng.randint(-swing, swing)))
        points += [(x - 22, y + rng.randint(8, 30)), (x, y)]
    draw.polygon(points + [(width, height), (0, height)], fill=body)
    for x, y in points[1::2]:
        draw.polygon([(x, y), (x - 70, y + 120), (x - 8, y + 96), (x + 12, y + 150)], fill=light)
    if speckle:
        mask = image.getchannel("A")
        for _ in range(2600):
            x, y = rng.randrange(width), rng.randrange(height)
            if mask.getpixel((x, y)):
                draw.ellipse([x - 9, y - 7, x + 9, y + 7], fill=speckle)
    return image.filter(ImageFilter.GaussianBlur(1.2))


def soft_disc(color, strength):
    """Round soft-edged patch, used for the contact shadow and dust."""
    mask = Image.new("L", (256, 256), 0)
    ImageDraw.Draw(mask).ellipse([44, 44, 212, 212], fill=strength)
    image = Image.new("RGBA", mask.size, color + (255,))
    image.putalpha(mask.filter(ImageFilter.GaussianBlur(24)))
    return image


def spark():
    """Starburst shown when the bit breaks through."""
    image, draw = _canvas(300, 300)
    points = []
    for i in range(18):
        a = i * math.tau / 18
        r = (140 if i % 4 == 0 else 108) if i % 2 == 0 else 46
        points.append((150 + r * math.cos(a), 150 + r * math.sin(a)))
    _poly(draw, points, (255, 224, 96, 255), 8)
    _oval(draw, (112, 112, 188, 188), (255, 252, 232, 255), 0)
    return image


def build_all(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    for expression in EXPRESSIONS:
        _save(head(expression, 62), directory / f"head_side_{expression}.png")
        _save(head(expression, 6), directory / f"head_front_{expression}.png")
        for mouth in ("closed", "open"):
            _save(head(expression, 62, mouth), directory / f"head_side_{expression}_{mouth}.png")
            _save(head(expression, 6, mouth), directory / f"head_front_{expression}_{mouth}.png")
    gate_view().save(directory / "gate_view.png")
    _save(torso(), directory / "torso.png")
    _save(banner(), directory / "banner.png")
    for step in (0, 1):
        _save(soldier(step), directory / f"soldier_{step}.png")
    _save(commander(), directory / "commander.png")
    for i in range(3):
        _save(tree(i + 1), directory / f"tree_{i}.png")
    ridge(4, (140, 176, 210, 255), (164, 196, 224, 255), 190, 80).save(directory / "mountains.png")
    ridge(8, (86, 150, 62, 255), (128, 188, 76, 255), 210, 70,
          (58, 118, 48, 255)).save(directory / "hills.png")
    soft_disc((14, 20, 8), 190).save(directory / "shadow.png")
    soft_disc((238, 222, 188), 150).save(directory / "dust.png")
    _save(spark(), directory / "spark.png")
    wood(1024, 1024, (214, 172, 108)).save(directory / "board_face.png")
    wood(1024, 1024, (200, 164, 112), seed=5).save(directory / "wood.png")
    wood(512, 512, (122, 84, 52), seed=9).save(directory / "wood_dark.png")
