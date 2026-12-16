"""Drawn textures for the 2.5D Look: character sprites, army, landscape, banner and wood.

Drawn at 4x with Catmull-Rom curves and scaled down so the ink outlines stay clean.
"""

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

SS = 4
INK = (22, 18, 20, 255)
SKIN = (253, 249, 244, 255)
SKIN_SHADE = (176, 168, 194, 255)
HAIR = (72, 46, 32, 255)
HAIR_DARK = (46, 28, 20, 255)
HAIR_LIGHT = (146, 102, 64, 255)
BAND = (224, 160, 52, 255)
BAND_LIGHT = (248, 204, 104, 255)
TUNIC = (24, 122, 122, 255)
TUNIC_SHADE = (12, 74, 82, 255)
TUNIC_LIGHT = (64, 174, 168, 255)
TUNIC_STITCH = (92, 178, 168, 255)
LEATHER = (122, 76, 40, 255)
LEATHER_LIGHT = (168, 112, 66, 255)
MOUTH = (96, 26, 34, 255)
TONGUE = (218, 92, 98, 255)
WHITE = (255, 255, 255, 255)

EXPRESSIONS = ["focused_squint", "effort_grit", "blink", "surprised_wide", "proud_grin"]


def _canvas(w, h):
    image = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    return image, ImageDraw.Draw(image)


def _save(image, path):
    image.resize((image.width // SS, image.height // SS), Image.Resampling.LANCZOS).save(path)


def _pts(points):
    return [(x * SS, y * SS) for x, y in points]


def _s(*values):
    return [v * SS for v in values]


def _smooth(points, closed=True, steps=8):
    """Catmull-Rom curve through points so drawn silhouettes stay organic."""
    n, out = len(points), []
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = (
            points[(i + k) % n] if closed else points[max(0, min(n - 1, i + k))]
            for k in (-1, 0, 1, 2)
        )
        for s in range(steps):
            u = s / steps
            out.append(tuple(
                0.5 * (
                    2 * p1[a]
                    + (p2[a] - p0[a]) * u
                    + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * u * u
                    + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * u ** 3
                )
                for a in (0, 1)
            ))
    if not closed:
        out.append(points[-1])
    return out


def _curve(*points):
    return _smooth(list(points), closed=False)


def _line(draw, points, width, fill=INK):
    pts = _pts(points)
    draw.line(pts, fill=fill, width=int(width * SS), joint="curve")
    r = width * SS / 2
    for x, y in (pts[0], pts[-1]):
        draw.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def _shade_edge(image, mask, color, offset, blur=13):
    """Soft directional shade or warm highlight clipped inside mask."""
    bounds = mask.getbbox()
    if not bounds:
        return
    part = mask.crop(bounds)
    empty = Image.new("L", part.size, 0)
    moved = empty.copy()
    moved.paste(part, (int(offset[0] * SS), int(offset[1] * SS)))
    rim = Image.composite(empty, part, moved).filter(ImageFilter.GaussianBlur(blur * SS))
    layer = Image.new("RGBA", part.size, color)
    layer.putalpha(Image.composite(rim, empty, part))
    image.alpha_composite(layer, bounds[:2])


def _shape(image, points, fill, outline=12, round_=True, shade=None, light=None,
           shade_offset=(32, -24), light_offset=(-20, 14)):
    edge = _smooth(points) if round_ else list(points)
    ImageDraw.Draw(image).polygon(_pts(edge), fill=fill)
    if shade or light:
        mask = Image.new("L", image.size, 0)
        ImageDraw.Draw(mask).polygon(_pts(edge), fill=255)
        if shade:
            _shade_edge(image, mask, shade, shade_offset)
        if light:
            _shade_edge(image, mask, light, light_offset)
    draw = ImageDraw.Draw(image)
    if outline:
        _line(draw, edge + edge[:2], outline)
    return draw


def _poly(draw, points, fill, width=9):
    draw.polygon(_pts(points), fill=fill)
    if width:
        _line(draw, list(points) + [points[0]], width)


def _oval(draw, box, fill, width=9):
    draw.ellipse(_s(*box), fill=fill, outline=INK if width else None, width=width * SS)


def _bean_face(cx, cy, rx=248, ry=238):
    """Smooth rounded bean oval matching the Reference Video heads."""
    pts = []
    for i in range(96):
        a = i * math.tau / 96
        ca, sa = math.cos(a), math.sin(a)
        cheeks = 1.0 + (0.028 if sa > 0 else -0.015) * (1.0 - sa * sa)
        pts.append((cx + rx * cheeks * ca, cy + ry * sa))
    return pts


def _draw_eyes(draw, expression, left, right, look_shift=(4, 2)):
    if expression == "blink":
        for x, y in (left, right):
            _line(draw, _curve((x - 36, y - 2), (x, y + 13), (x + 36, y - 2)), 15)
        return
    if expression == "surprised_wide":
        for x, y in (left, right):
            draw.ellipse(_s(x - 38, y - 48, x + 38, y + 48), fill=WHITE, outline=INK, width=11 * SS)
            draw.ellipse(_s(x - 15, y - 18, x + 15, y + 18), fill=INK)
            draw.ellipse(_s(x + 2, y - 14, x + 11, y - 5), fill=WHITE)
        return
    if expression == "proud_grin":
        for x, y in (left, right):
            _line(draw, _curve((x - 38, y + 12), (x, y - 20), (x + 38, y + 12)), 17)
        return
    if expression == "effort_grit":
        _line(draw, [(left[0] - 34, left[1] - 20), (left[0] + 28, left[1]), (left[0] - 34, left[1] + 18)], 16)
        _line(draw, [(right[0] + 34, right[1] - 20), (right[0] - 28, right[1]), (right[0] + 34, right[1] + 18)], 16)
        return
    # focused_squint: crisp flat-lidded eyes looking slightly toward the drill
    lx, ly = look_shift
    for (x, y), slope in ((left, 7), (right, -3)):
        draw.chord(_s(x - 30 + lx, y - 34 + ly, x + 30 + lx, y + 32 + ly), 0, 180, fill=INK)
        draw.ellipse(_s(x + 2 + lx, y + 6 + ly, x + 12 + lx, y + 16 + ly), fill=WHITE)
        _line(draw, [(x - 40, y - 4 - slope), (x + 40, y - 4 + slope)], 14)


def _draw_mouth(image, expression, mouth, mx, my):
    draw = ImageDraw.Draw(image)
    if mouth == "closed":
        _line(draw, _curve((mx - 34, my + 2), (mx, my + 10), (mx + 34, my + 2)), 13)
        return
    if mouth == "open":
        draw.ellipse(_s(mx - 44, my - 26, mx + 44, my + 48), fill=MOUTH, outline=INK, width=12 * SS)
        draw.chord(_s(mx - 30, my + 4, mx + 30, my + 48), 0, 180, fill=TONGUE)
        return
    if expression == "surprised_wide":
        draw.ellipse(_s(mx - 34, my - 36, mx + 34, my + 48), fill=MOUTH, outline=INK, width=12 * SS)
        draw.chord(_s(mx - 24, my + 8, mx + 24, my + 48), 0, 180, fill=TONGUE)
        return
    if expression == "proud_grin":
        grin = _smooth([
            (mx - 88, my - 26), (mx, my - 12), (mx + 88, my - 26),
            (mx + 56, my + 32), (mx, my + 48), (mx - 56, my + 32),
        ], steps=10)
        draw.polygon(_pts(grin), fill=MOUTH)
        teeth = _smooth([
            (mx - 80, my - 23), (mx, my - 9), (mx + 80, my - 23),
            (mx + 60, my + 6), (mx, my + 16), (mx - 60, my + 6),
        ], steps=10)
        draw.polygon(_pts(teeth), fill=WHITE)
        draw.chord(_s(mx - 40, my + 14, mx + 40, my + 46), 0, 180, fill=TONGUE)
        _line(draw, grin + grin[:2], 12)
        return
    if expression == "effort_grit":
        draw.rounded_rectangle(
            _s(mx - 60, my - 18, mx + 60, my + 32),
            radius=22 * SS, fill=WHITE, outline=INK, width=12 * SS,
        )
        _line(draw, [(mx - 54, my + 7), (mx + 54, my + 7)], 7)
        for dx in (-28, 2, 32):
            _line(draw, [(mx + dx, my - 15), (mx + dx, my + 28)], 6)
        return
    # focused_squint: clean symmetric small open mouth with tongue (matching ref f5_001/f5_006, NO half-mustache!)
    draw.ellipse(_s(mx - 24, my - 16, mx + 24, my + 28), fill=MOUTH, outline=INK, width=11 * SS)
    draw.chord(_s(mx - 15, my + 4, mx + 15, my + 28), 0, 180, fill=TONGUE)


def head(expression, turn, mouth=None):
    """One head sprite. turn is how far the face looks to screen right, in pixels.

    mouth "closed" or "open" replaces the expression's own mouth, for acting Dialogue Lines.
    """
    image, _ = _canvas(640, 640)
    cx, cy = 320, 345
    rx, ry = 248, 238

    face_pts = _bean_face(cx, cy, rx, ry)
    _shape(
        image, face_pts, SKIN, outline=17, round_=False,
        shade=SKIN_SHADE, light=(255, 224, 168, 180),
        shade_offset=(-32, -32), light_offset=(26, 20),
    )

    # Ragged warm chestnut hair crown tucked cleanly inside temple contour (no cheek notch)
    rng = random.Random(17)
    hair_top = []
    for i in range(0, 21):
        a = math.radians(188 + i * 8.2)
        taper = math.sin(math.pi * i / 20)
        rr_x = rx + 2 + taper * (20 if i % 2 else 3) + rng.randint(-2, 2)
        rr_y = ry + 4 + taper * (22 if i % 2 else 4) + rng.randint(-2, 2)
        hair_top.append((cx + rr_x * math.cos(a), cy + rr_y * math.sin(a)))
    hair = [(cx - rx + 6, cy - 42)] + hair_top + [
        (cx + rx - 6, cy - 38),
        (cx + rx - 24, cy - 68),
        (cx + 130, cy - 118),
        (cx + 25, cy - 108),
        (cx - 40, cy - 134),
        (cx - 135, cy - 106),
        (cx - rx + 24, cy - 66),
    ]
    draw = _shape(image, hair, HAIR, outline=13, round_=False, shade=HAIR_DARK)
    for x0 in range(-150, 165, 55):
        _line(draw, _curve((cx + x0, cy - 196), (cx + x0 + 28, cy - 216), (cx + x0 + 56, cy - 206)), 6, HAIR_LIGHT)

    # Clean curved headband across the forehead
    band_pts = _curve((cx - rx + 6, cy - 92), (cx - 80, cy - 142), (cx + 60, cy - 144), (cx + rx - 8, cy - 96))
    _line(draw, band_pts, 46, INK)
    _line(draw, band_pts, 26, BAND)
    _line(draw, _curve((cx - 120, cy - 136), (cx + 10, cy - 145), (cx + 140, cy - 132)), 7, BAND_LIGHT)

    ex, ey = cx + turn, cy + 4
    left, right = (ex - 72, ey), (ex + 76, ey)
    _draw_eyes(draw, expression, left, right, look_shift=(5 if turn > 20 else 0, 2))

    brows = {
        "focused_squint": ((-82, -52), (-58, -60)),
        "effort_grit": ((-92, -46), (-46, -50)),
        "blink": ((-76, -62), (-64, -66)),
        "surprised_wide": ((-92, -112), (-106, -90)),
        "proud_grin": ((-70, -84), (-86, -72)),
    }[expression]
    (outer, inner), (in2, out2) = brows
    arch = -12 if expression in ("surprised_wide", "proud_grin") else -4
    _line(draw, _curve((left[0] - 44, ey + outer), (left[0], ey + (outer + inner) / 2 + arch), (left[0] + 36, ey + inner)), 18)
    _line(draw, _curve((right[0] - 36, ey + in2), (right[0], ey + (in2 + out2) / 2 + arch), (right[0] + 44, ey + out2)), 18)

    mx, my = cx + turn + 6, cy + 106
    _draw_mouth(image, expression, mouth, mx, my)
    return image


def torso():
    """Sleeveless quilted tunic with belt, buckle and tucked carpenter mallet."""
    image, _ = _canvas(420, 560)
    body = [
        (132, 38), (210, 18), (288, 38), (344, 96), (366, 224),
        (382, 434), (366, 506), (286, 534), (134, 536), (54, 508),
        (38, 436), (54, 240), (74, 114),
    ]
    smooth_body = _smooth(body, steps=8)
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).polygon(_pts(smooth_body), fill=255)

    cloth = Image.new("RGBA", image.size, TUNIC)
    stitch = ImageDraw.Draw(cloth)
    for k in range(-560, 980, 52):
        _line(stitch, [(k, 0), (k + 560, 560)], 4, TUNIC_STITCH)
        _line(stitch, [(k + 560, 0), (k, 560)], 4, TUNIC_STITCH)
    _shade_edge(cloth, mask, TUNIC_SHADE, (-48, -28), blur=12)
    _shade_edge(cloth, mask, TUNIC_LIGHT, (26, 16), blur=10)

    # Belt rendered cleanly inside the tunic silhouette
    belt_pts = _curve((-10, 356), (210, 382), (430, 350))
    _line(stitch, belt_pts, 60, INK)
    _line(stitch, belt_pts, 38, LEATHER)
    _line(stitch, _curve((20, 360), (210, 384), (400, 354)), 5, LEATHER_LIGHT)

    image.paste(cloth, (0, 0), mask)
    draw = ImageDraw.Draw(image)

    # Collar lapel & front seam
    _line(draw, _curve((148, 34), (220, 152), (290, 34)), 16)
    _line(draw, [(220, 152), (234, 344)], 10)

    # Brass belt buckle
    draw.rounded_rectangle(_s(200, 354, 260, 412), radius=8 * SS, fill=BAND, outline=INK, width=9 * SS)
    draw.rounded_rectangle(_s(214, 368, 246, 398), radius=4 * SS, fill=LEATHER, outline=INK, width=5 * SS)

    # Carpenter's wooden mallet tucked cleanly into belt on left hip
    mallet_handle = [(134, 366), (112, 488), (128, 492), (150, 368)]
    _shape(image, mallet_handle, LEATHER_LIGHT, outline=8, round_=False)
    mallet_head = [(96, 326), (186, 348), (176, 388), (86, 366)]
    _shape(image, mallet_head, (196, 146, 74, 255), outline=9, round_=False, shade=(138, 94, 38, 255))

    draw = ImageDraw.Draw(image)
    _line(draw, smooth_body + smooth_body[:2], 18)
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
    return image.filter(ImageFilter.GaussianBlur(0.8))


def gate_view():
    """What shows through the arch: sky, sunlit hills and a road."""
    image = Image.new("RGBA", (480, 736), (0, 0, 0, 255))
    draw = ImageDraw.Draw(image)
    for y in range(736):
        k = min(1.0, y / 430)
        draw.line([(0, y), (480, y)], fill=(int(116 + 134 * k), int(178 + 46 * k), int(236 - 78 * k), 255))
    draw.polygon([(0, 470), (110, 390), (230, 450), (350, 370), (480, 440), (480, 736), (0, 736)],
                 fill=(112, 158, 72, 255))
    draw.polygon([(0, 540), (170, 480), (300, 530), (480, 500), (480, 736), (0, 736)],
                 fill=(146, 184, 68, 255))
    draw.polygon([(205, 510), (265, 510), (420, 736), (60, 736)], fill=(198, 160, 102, 255))
    return image.filter(ImageFilter.GaussianBlur(4))


def _soldier_face(draw, cx, cy, variant):
    """Draw expressive 2.5D soldier faces matching the protagonist quality."""
    left, right = (cx - 28, cy + 6), (cx + 28, cy + 6)
    if variant == 0:
        # Stern scowl with mustache (like front litter bearer in ref army_07.png)
        _line(draw, [(left[0] - 18, left[1] - 26), (left[0] + 14, left[1] - 16)], 8)
        _line(draw, [(right[0] - 14, right[1] - 16), (right[0] + 18, right[1] - 26)], 8)
        for x, y in (left, right):
            draw.chord(_s(x - 14, y - 14, x + 14, y + 14), 0, 180, fill=INK)
            _line(draw, [(x - 18, y - 2), (x + 18, y - 2)], 6)
        _line(draw, _curve((cx - 22, cy + 36), (cx, cy + 24), (cx + 22, cy + 36)), 8, HAIR_DARK)
        _line(draw, _curve((cx - 12, cy + 44), (cx, cy + 41), (cx + 12, cy + 44)), 5)
    elif variant == 1:
        # Focused/fierce soldier
        _line(draw, [(left[0] - 18, left[1] - 24), (left[0] + 15, left[1] - 19)], 8)
        _line(draw, [(right[0] - 15, right[1] - 19), (right[0] + 18, right[1] - 24)], 8)
        for x, y in (left, right):
            draw.chord(_s(x - 14, y - 14, x + 14, y + 14), 0, 180, fill=INK)
            draw.ellipse(_s(x + 1, y + 2, x + 6, y + 7), fill=WHITE)
            _line(draw, [(x - 18, y - 2), (x + 18, y - 2)], 6)
        _line(draw, _curve((cx - 16, cy + 38), (cx, cy + 32), (cx + 16, cy + 38)), 6)
    elif variant == 2:
        # Confident marching grin (like ref army_07.png back ranks)
        _line(draw, [(left[0] - 18, left[1] - 25), (left[0] + 14, left[1] - 28)], 7)
        _line(draw, [(right[0] - 14, right[1] - 28), (right[0] + 18, right[1] - 25)], 7)
        for x, y in (left, right):
            draw.chord(_s(x - 14, y - 14, x + 14, y + 14), 0, 180, fill=INK)
            _line(draw, [(x - 18, y - 2), (x + 18, y - 2)], 6)
        grin = _smooth([(cx - 26, cy + 30), (cx, cy + 34), (cx + 26, cy + 30),
                        (cx + 18, cy + 48), (cx, cy + 52), (cx - 18, cy + 48)], steps=6)
        draw.polygon(_pts(grin), fill=WHITE)
        _line(draw, grin + grin[:2], 6)
    else:
        # Determined half-squint / smirk
        _line(draw, [(left[0] - 17, left[1] - 24), (left[0] + 14, left[1] - 18)], 8)
        _line(draw, [(right[0] - 14, right[1] - 22), (right[0] + 17, right[1] - 26)], 8)
        for x, y in (left, right):
            draw.chord(_s(x - 14, y - 14, x + 14, y + 14), 0, 180, fill=INK)
            _line(draw, [(x - 18, y - 2), (x + 18, y - 2)], 6)
        _line(draw, _curve((cx - 15, cy + 36), (cx + 2, cy + 40), (cx + 18, cy + 33)), 6)


def _draw_soldier_body(image, step, variant, role, side="center", ox=0, oy=0):
    """Draw a 2.5D armored soldier at canvas offset (ox, oy)."""
    cx = 160 + ox
    armour = (218, 168, 48, 255)
    armour_shade = (156, 110, 26, 255)
    armour_light = (246, 206, 102, 255)
    crimson = (186, 36, 32, 255)
    steel = (144, 152, 168, 255)
    steel_shade = (88, 96, 112, 255)
    steel_light = (204, 212, 224, 255)

    # Legs with distinct stride phases and bold bent outward L-shaped cartoon boots (above bottom margin)
    stride = [(-32, 18), (0, 0), (18, -30)][step % 3]
    draw = ImageDraw.Draw(image)
    for idx, (lx, dx) in enumerate(((cx - 24, stride[0]), (cx + 24, stride[1]))):
        foot_y = 464 + oy
        knee_x = lx + dx * 0.55 + (7 if dx >= 0 else -7)
        _line(draw, _curve((lx, 360 + oy), (knee_x, 416 + oy), (lx + dx, foot_y)), 15, INK)
        toe_dir = -1 if idx == 0 else 1
        _line(draw, [(lx + dx - toe_dir * 4, foot_y + 1), (lx + dx + toe_dir * 34, foot_y + 3)], 16, INK)

    # Spear or large tall war banner rising high above heads
    if role == "marcher":
        _line(draw, [(cx + 88, 62 + oy), (cx + 84, 434 + oy)], 9, LEATHER)
        _poly(draw, [(cx + 88, 22 + oy), (cx + 102, 68 + oy), (cx + 88, 82 + oy), (cx + 74, 68 + oy)], steel_light, 6)
    elif role == "banner":
        pole_x = cx + 92
        _line(draw, [(pole_x, 38), (pole_x - 4, 438 + oy)], 11, LEATHER)
        _poly(draw, [(pole_x, 12), (pole_x + 12, 42), (pole_x, 54), (pole_x - 12, 42)], armour_light, 6)
        wave = (-10, 8)[step % 2]
        flag = [
            (pole_x - 4, 48),
            (pole_x - 104, 56 + wave),
            (pole_x - 208, 48 - wave),
            (pole_x - 196, 256 - wave),
            (pole_x - 98, 248 + wave),
            (pole_x - 4, 242),
        ]
        _shape(image, flag, armour, outline=9, round_=False, shade=armour_shade, light=armour_light)
        # Crimson border & bold ink beast/castle crest so banners read unmistakably in every view
        draw = ImageDraw.Draw(image)
        inner_flag = [
            (pole_x - 16, 60),
            (pole_x - 102, 68 + wave),
            (pole_x - 194, 62 - wave),
            (pole_x - 184, 242 - wave),
            (pole_x - 100, 236 + wave),
            (pole_x - 16, 230),
        ]
        _line(draw, inner_flag + [inner_flag[0]], 7, crimson)
        fcx, fcy = pole_x - 104, 150 + wave // 2
        _poly(draw, [(fcx - 36, fcy - 22), (fcx, fcy - 44), (fcx + 36, fcy - 22),
                     (fcx + 26, fcy + 26), (fcx, fcy + 42), (fcx - 26, fcy + 26)], INK, 0)
        _oval(draw, (fcx - 16, fcy - 18, fcx + 16, fcy + 14), armour_light, 0)

    # Pleated war skirt / tassets (under tunic edge)
    skirt_pts = [(cx - 56, 308 + oy), (cx + 56, 308 + oy), (cx + 72, 392 + oy), (cx, 402 + oy), (cx - 72, 392 + oy)]
    draw = _shape(image, skirt_pts, steel, outline=9, round_=False, shade=steel_shade, light=steel_light)
    skirt_in = [(cx - 46, 312 + oy), (cx + 46, 312 + oy), (cx + 58, 386 + oy), (cx, 394 + oy), (cx - 58, 386 + oy)]
    _shape(image, skirt_in, armour, outline=7, round_=False, shade=armour_shade)
    for fx in (-24, 0, 24):
        _line(draw, [(cx + fx * 0.8, 326 + oy), (cx + fx * 1.3, 388 + oy)], 5, INK)

    # Armored torso tunic with chest emblem and belt
    torso_pts = [(cx - 48, 206 + oy), (cx, 196 + oy), (cx + 48, 206 + oy), (cx + 60, 266 + oy), (cx + 58, 324 + oy),
                 (cx - 58, 324 + oy), (cx - 60, 266 + oy)]
    draw = _shape(image, torso_pts, armour, outline=10, round_=True, shade=armour_shade, light=armour_light)
    _line(draw, [(cx - 52, 224 + oy), (cx, 238 + oy), (cx + 52, 224 + oy)], 9, INK)
    _line(draw, [(cx - 58, 288 + oy), (cx + 58, 288 + oy)], 18, LEATHER)
    _line(draw, [(cx - 58, 288 + oy), (cx + 58, 288 + oy)], 5, INK)
    draw.rounded_rectangle(_s(cx - 10, 278 + oy, cx + 10, 298 + oy), radius=3 * SS, fill=armour_light, outline=INK, width=5 * SS)
    _poly(draw, [(cx - 16, 252 + oy), (cx + 16, 252 + oy), (cx + 12, 270 + oy), (cx, 278 + oy), (cx - 12, 270 + oy)], INK, 0)

    # Arms
    if role == "bearer":
        if side == "left":
            # Screen-left bearer: inner (right) arm extends cleanly outward to (cx+106, 248) gripping pole
            _line(draw, _curve((cx - 52, 234 + oy), (cx - 72, 270 + oy), (cx - 44, 294 + oy)), 13, INK)
            _line(draw, _curve((cx + 50, 234 + oy), (cx + 80, 258 + oy), (cx + 106, 248 + oy)), 14, INK)
            _oval(draw, (cx + 88, 230 + oy, cx + 124, 266 + oy), INK, 0)
            _oval(draw, (cx + 97, 239 + oy, cx + 115, 257 + oy), (237, 200, 158, 255), 0)
        elif side == "right":
            # Screen-right bearer: inner (left) arm extends cleanly outward to (cx-106, 248) gripping pole
            _line(draw, _curve((cx + 52, 234 + oy), (cx + 72, 270 + oy), (cx + 44, 294 + oy)), 13, INK)
            _line(draw, _curve((cx - 50, 234 + oy), (cx - 80, 258 + oy), (cx - 106, 248 + oy)), 14, INK)
            _oval(draw, (cx - 124, 230 + oy, cx - 88, 266 + oy), INK, 0)
            _oval(draw, (cx - 115, 239 + oy, cx - 97, 257 + oy), (237, 200, 158, 255), 0)
        else:
            _line(draw, _curve((cx - 52, 236 + oy), (cx - 78, 254 + oy), (cx - 102, 248 + oy)), 13, INK)
            _line(draw, _curve((cx + 52, 236 + oy), (cx + 78, 254 + oy), (cx + 102, 248 + oy)), 13, INK)
    elif role in ("marcher", "banner"):
        _line(draw, _curve((cx + 50, 232 + oy), (cx + 76, 254 + oy), (cx + 88, 240 + oy)), 12, INK)
        _line(draw, _curve((cx - 50, 232 + oy), (cx - 72, 270 + oy), (cx - 44, 290 + oy)), 12, INK)

    # Helmet neck / cheek guards behind face
    cheek_pts = [(cx - 86, 120 + oy), (cx + 86, 120 + oy), (cx + 94, 198 + oy), (cx + 66, 214 + oy),
                 (cx - 66, 214 + oy), (cx - 94, 198 + oy)]
    _shape(image, cheek_pts, steel_shade, outline=9, round_=True)

    # Round 2.5D head (matching craftsman & commander)
    hcx, hcy, hr = cx, 146 + oy, 74
    _shape(image, _bean_face(hcx, hcy, hr, hr * 0.96), SKIN, outline=12, round_=False,
           shade=SKIN_SHADE, light=(255, 224, 168, 255), shade_offset=(-12, -12), light_offset=(10, 8))

    # Hair bangs under helmet
    draw = ImageDraw.Draw(image)
    _line(draw, _curve((hcx - 54, hcy - 34), (hcx, hcy - 44), (hcx + 54, hcy - 34)), 14, HAIR)

    # Expressive face
    _soldier_face(draw, hcx, hcy, variant)

    # Rounded steel kettle helmet with brim and top spike
    dome = [(hcx - 80, hcy - 22), (hcx - 66, hcy - 76), (hcx, hcy - 98), (hcx + 66, hcy - 76), (hcx + 80, hcy - 22),
            (hcx + 30, hcy - 34), (hcx - 30, hcy - 34)]
    draw = _shape(image, dome, steel, outline=10, round_=True, shade=steel_shade, light=steel_light)
    _line(draw, [(hcx, hcy - 94), (hcx, hcy - 118)], 10, INK)
    _line(draw, [(hcx, hcy - 94), (hcx, hcy - 114)], 5, steel_light)
    _line(draw, _curve((hcx - 88, hcy - 18), (hcx, hcy - 36), (hcx + 88, hcy - 18)), 16, INK)
    _line(draw, _curve((hcx - 84, hcy - 18), (hcx, hcy - 36), (hcx + 84, hcy - 18)), 6, steel_light)
    return image


def soldier(step, variant=0, role="marcher", side="center"):
    """2.5D armored soldier matching the Reference Video's character quality.

    step: 0, 1, 2 (marching stride phase).
    variant: 0..3 (distinct faces).
    role: 'marcher' (spear), 'bearer' (palanquin pole carrier), 'banner' (tall unit war banner).
    """
    if role == "banner":
        image, _ = _canvas(400, 820)
        return _draw_soldier_body(image, step, variant, role="banner", side=side, ox=60, oy=300)
    image, _ = _canvas(320, 520)
    return _draw_soldier_body(image, step, variant, role=role, side=side)


def commander():
    """Ornate 2.5D general matching the Reference Video's horned armored commander."""
    image, _ = _canvas(560, 720)
    cx = 280
    oy = 28
    iron = (44, 40, 52, 255)
    iron_dark = (22, 20, 28, 255)
    iron_light = (94, 88, 108, 255)
    crimson = (178, 34, 34, 255)
    crimson_shade = (112, 18, 22, 255)
    gold = (232, 182, 54, 255)
    gold_light = (252, 220, 120, 255)

    draw = ImageDraw.Draw(image)
    # Legs planted cleanly on the palanquin carpet with bent L-shaped boots
    for lx, fx, toe in ((cx - 42, cx - 48, -32), (cx + 42, cx + 48, 32)):
        _line(draw, [(lx, 490 + oy), (lx, 556 + oy), (fx, 606 + oy)], 18, INK)
        _line(draw, [(fx - toe * 0.15, 608 + oy), (fx + toe, 610 + oy)], 16, INK)

    # Raised sword arm (screen left) with clear black-outlined peach fist gripping sword hilt
    _line(draw, _curve((cx - 88, 294 + oy), (cx - 146, 306 + oy), (cx - 168, 232 + oy)), 18, INK)
    _line(draw, [(cx - 168, 232 + oy), (cx - 224, 72 + oy)], 13, (206, 216, 228, 255))
    _line(draw, [(cx - 168, 232 + oy), (cx - 224, 72 + oy)], 6, (242, 248, 254, 255))
    _line(draw, [(cx - 190, 220 + oy), (cx - 146, 242 + oy)], 14, gold)
    _oval(draw, (cx - 186, 214 + oy, cx - 150, 250 + oy), INK, 0)
    _oval(draw, (cx - 177, 223 + oy, cx - 159, 241 + oy), (237, 200, 158, 255), 0)
    _line(draw, _curve((cx + 88, 294 + oy), (cx + 136, 336 + oy), (cx + 96, 394 + oy)), 18, INK)

    # Flared plated tasset skirt
    skirt = [(cx - 94, 406 + oy), (cx + 94, 406 + oy), (cx + 148, 536 + oy), (cx, 550 + oy), (cx - 148, 536 + oy)]
    draw = _shape(image, skirt, iron, outline=13, round_=False, shade=iron_dark, light=iron_light)
    _line(draw, _curve((cx - 142, 530 + oy), (cx, 544 + oy), (cx + 142, 530 + oy)), 14, crimson)
    for row_y in (436 + oy, 466 + oy, 496 + oy):
        half_w = 88 + (row_y - (406 + oy)) * 0.36
        for px in range(int(cx - half_w), int(cx + half_w), 24):
            draw.ellipse(_s(px - 4, row_y - 5, px + 4, row_y + 5), fill=gold)

    # Armored cuirass torso with gold scale flecks & crimson sash
    cuirass = [(cx - 82, 266 + oy), (cx, 252 + oy), (cx + 82, 266 + oy), (cx + 104, 344 + oy), (cx + 96, 412 + oy),
               (cx - 96, 412 + oy), (cx - 104, 344 + oy)]
    draw = _shape(image, cuirass, iron, outline=14, round_=True, shade=iron_dark, light=iron_light)
    for row_y in range(282 + oy, 390 + oy, 22):
        half_w = 72 + (row_y - (282 + oy)) * 0.14
        _line(draw, [(cx - half_w, row_y), (cx + half_w, row_y)], 4, iron_dark)
        for px in range(int(cx - half_w + 10), int(cx + half_w - 6), 20):
            draw.ellipse(_s(px - 4, row_y - 6, px + 4, row_y + 4), fill=gold)

    # Crimson waist sash
    sash = [(cx - 98, 390 + oy), (cx + 98, 390 + oy), (cx + 102, 424 + oy), (cx - 102, 424 + oy)]
    draw = _shape(image, sash, crimson, outline=10, round_=False, shade=crimson_shade)
    draw.rounded_rectangle(_s(cx - 16, 386 + oy, cx + 16, 426 + oy), radius=5 * SS, fill=gold, outline=INK, width=7 * SS)

    # Side hair locks behind head
    _shape(image, [(cx - 108, 146 + oy), (cx + 108, 146 + oy), (cx + 114, 218 + oy), (cx - 114, 218 + oy)],
           HAIR_DARK, outline=10)

    # Commander 2.5D head
    hcx, hcy, hr = cx, 178 + oy, 96
    _shape(image, _bean_face(hcx, hcy, hr, hr * 0.96), SKIN, outline=15, round_=False,
           shade=SKIN_SHADE, light=(255, 224, 168, 180), shade_offset=(-18, -18), light_offset=(14, 10))
    draw = ImageDraw.Draw(image)
    _line(draw, [(hcx - 64, hcy - 22), (hcx - 16, hcy - 4)], 13)
    _line(draw, [(hcx + 16, hcy - 4), (hcx + 64, hcy - 22)], 13)
    for x in (hcx - 38, hcx + 38):
        draw.chord(_s(x - 16, hcy - 14, x + 16, hcy + 16), 0, 180, fill=INK)
        draw.ellipse(_s(x + 2, hcy + 1, x + 8, hcy + 7), fill=WHITE)
        _line(draw, [(x - 20, hcy - 2), (x + 20, hcy - 2)], 7)
    # Thick downturned mustache (symmetric!)
    _line(draw, _curve((hcx - 42, hcy + 50), (hcx - 18, hcy + 26), (hcx, hcy + 28),
                       (hcx + 18, hcy + 26), (hcx + 42, hcy + 50)), 14, HAIR_DARK)
    _line(draw, _curve((hcx - 18, hcy + 52), (hcx, hcy + 44), (hcx + 18, hcy + 52)), 7, INK)

    # Dark lacquered wide helmet with gold rim & sweeping golden crescent horns
    dome = [(hcx - 104, hcy - 24), (hcx - 86, hcy - 96), (hcx, hcy - 118), (hcx + 86, hcy - 96), (hcx + 104, hcy - 24)]
    draw = _shape(image, dome, iron, outline=13, round_=True, shade=iron_dark, light=iron_light)
    brim = [(hcx - 134, hcy - 18), (hcx, hcy - 40), (hcx + 134, hcy - 18), (hcx + 114, hcy - 2),
            (hcx, hcy - 18), (hcx - 114, hcy - 2)]
    draw = _shape(image, brim, iron, outline=11, round_=True, light=iron_light)
    _line(draw, _curve((hcx - 104, hcy - 24), (hcx, hcy - 44), (hcx + 104, hcy - 24)), 14, gold)

    for side in (-1, 1):
        horn = [(hcx + side * 10, hcy - 76), (hcx + side * 54, hcy - 104), (hcx + side * 86, hcy - 178),
                (hcx + side * 68, hcy - 108), (hcx + side * 14, hcy - 62)]
        _shape(image, horn, gold, outline=8, round_=True, light=gold_light)
    draw = ImageDraw.Draw(image)
    draw.ellipse(_s(hcx - 16, hcy - 86, hcx + 16, hcy - 54), fill=gold, outline=INK, width=7 * SS)
    return image


def tree(seed):
    """Painterly wooded tree/copse sprite without dark cartoon rims (matches valley woods in army_03)."""
    rng = random.Random(seed)
    image, draw = _canvas(320, 340)
    trunk_curve = _curve((160 + rng.randint(-10, 10), 328), (160, 260), (160 + rng.randint(-12, 12), 186))
    _line(draw, trunk_curve, 20, (86, 58, 36, 255))
    _line(draw, trunk_curve[:3], 6, (124, 88, 54, 255))
    clumps = [
        (160 + rng.randint(-82, 82), 148 + rng.randint(-76, 52), rng.randint(42, 68))
        for _ in range(rng.randint(14, 18))
    ]
    base_g = rng.randint(-10, 12)
    for color, shrink, lift in (
        ((38, 86 + base_g // 2, 34, 255), 1.08, -6),
        ((62, 130 + base_g, 42, 255), 0.96, 2),
        ((98, 170 + base_g, 48, 255), 0.72, 12),
        ((142, 202 + base_g, 62, 255), 0.38, 22),
    ):
        for x, y, r in clumps:
            rr = r * shrink
            _oval(draw, (x - rr - lift * 0.4, y - rr - lift, x + rr - lift * 0.4, y + rr - lift), color, 0)
    return image


def ridge(seed, body, light, base, swing, speckle=None, shadow=None, mode="forest"):
    """Painterly 2.5D granite alpine massifs or lush wooded hills matching army_03 / army_07."""
    rng = random.Random(seed)
    width, height = 2048, 512
    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))

    if mode == "mountain":
        # Jagged rocky granite peaks with irregular branching shadow cracks & soft haze (matching army_03)
        specs = (
            ((176, 194, 212, 255), (218, 230, 240, 255), (132, 152, 174, 255),
             [(0, 290), (240, 155), (410, 215), (670, 92), (920, 195), (1210, 122), (1490, 230), (1760, 108), (2048, 245)]),
            ((148, 168, 190, 255), (204, 218, 232, 255), (108, 128, 152, 255),
             [(0, 315), (180, 236), (480, 158), (760, 255), (1050, 172), (1340, 272), (1610, 184), (1880, 240), (2048, 290)]),
        )
        for col_mid, col_lit, col_sh, ctrl in specs:
            pts = [ctrl[0]]
            for (x0, y0), (x1, y1) in zip(ctrl, ctrl[1:]):
                steps = 4
                for s in range(1, steps + 1):
                    t = s / steps
                    jitter = 0 if s == steps else rng.randint(-12, 12)
                    pts.append((int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t + jitter)))
            layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            ld = ImageDraw.Draw(layer)
            ld.polygon([(0, height)] + pts + [(width, height)], fill=col_mid)
            lmask = layer.getchannel("A")

            facet = Image.new("RGBA", (width, height), col_mid)
            fd = ImageDraw.Draw(facet)
            # Irregular rocky shadow cracks & sunlit spurs angling diagonally down flanks (no straight pillars)
            for idx in range(4, len(pts) - 4, 4):
                px, py = pts[idx]
                if pts[idx - 2][1] > py and pts[idx + 2][1] > py:
                    lx, ly = pts[idx - 4]
                    rx, ry = pts[idx + 4]
                    p1 = (px + rng.randint(-18, 14), py + rng.randint(45, 78))
                    p2 = (p1[0] + rng.randint(15, 42), p1[1] + rng.randint(55, 95))
                    p3 = (p2[0] + rng.randint(-30, 35), height)
                    fd.polygon([(px, py), (lx, ly), (lx - 45, height), p3, p2, p1], fill=col_lit)
                    fd.polygon([(px, py), p1, p2, p3, (rx + 55, height), (rx, ry)], fill=col_sh)
                    # Branching secondary granite ridgelet on shadow side
                    fd.polygon([p1, (p1[0] + 58, p1[1] + 42), (p2[0] + 85, p2[1] + 88), p2], fill=col_mid)
            for _ in range(110):
                rx, ry = rng.randrange(width), rng.randrange(130, height - 20)
                dx, dy = rng.randint(30, 90), rng.randint(14, 34)
                c_patch = rng.choices([col_lit, col_sh, col_mid], weights=[2, 2, 1])[0]
                fd.polygon([(rx, ry), (rx + dx, ry + dy), (rx + dx * 0.4, ry + dy * 1.4), (rx - dx * 0.3, ry + dy * 0.6)], fill=c_patch)
            facet = facet.filter(ImageFilter.GaussianBlur(2.2))
            layer.paste(facet, (0, 0), lmask)
            image.alpha_composite(layer)

        mist = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        md = ImageDraw.Draw(mist)
        for y_band in range(height - 135, height, 4):
            k = ((y_band - (height - 135)) / 135.0) ** 1.3
            md.rectangle([0, y_band, width, y_band + 4], fill=(222, 234, 244, int(195 * k)))
        mclip = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        mclip.paste(mist, (0, 0), image.getchannel("A"))
        image.alpha_composite(mclip)
        return image.filter(ImageFilter.GaussianBlur(0.8))

    # Painterly layered forested hills (clustered wooded canopy texture blended into sunlit slopes)
    for row_idx, (c_body, c_lit, c_sh, y_off, amp) in enumerate((
        ((64, 134, 46, 255), (108, 174, 56, 255), (44, 92, 34, 255), 0, swing * 0.85),
        ((76, 152, 46, 255), (132, 198, 60, 255), (48, 102, 34, 255), 54, swing * 0.65),
    )):
        ctrl = []
        step_x = 112
        for x in range(-step_x, width + step_x * 2, step_x):
            macro = math.sin(x * 0.0052 + row_idx * 2.1) * (amp * 0.60)
            y = int(max(122, min(height - 90, base + y_off + 20 + macro + rng.randint(-int(amp * 0.30), int(amp * 0.30)))))
            ctrl.append((x, y))
        smooth_top = _smooth(ctrl, closed=False, steps=12)
        poly = [(x, y) for x, y in smooth_top if -20 <= x <= width + 20]
        layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.polygon([(0, poly[0][1])] + poly + [(width, poly[-1][1]), (width, height), (0, height)], fill=c_body)
        for tx, ty in poly[::2]:
            r = rng.randint(8, 15)
            ld.ellipse([tx - r, ty - r * 0.7, tx + r, ty + r * 0.5], fill=c_body)
        lmask = layer.getchannel("A")

        tex = Image.new("RGBA", (width, height), c_body)
        td = ImageDraw.Draw(tex)
        # Soft sunlit crests & shaded gullies
        for k in range(0, len(poly) - 3, 4):
            px, py = poly[k]
            td.ellipse([px - 75, py - 10, px + 60, py + 72], fill=c_lit)
        for _ in range(180):
            gx = rng.randrange(width)
            gy = rng.randrange(max(120, base + y_off - int(amp)), height - 10)
            grx, gry = rng.randint(45, 110), rng.randint(14, 34)
            td.ellipse([gx - grx, gy - gry, gx + grx, gy + gry],
                       fill=c_sh if rng.random() < 0.55 else c_lit)
        # Clustered woodland tree masses gently softened into the hill (zero isolated polka-dots)
        for _ in range(95):
            cx = rng.randrange(width)
            cy = rng.randrange(max(125, base + y_off - int(amp // 2)), height - 8)
            gcol = rng.choices([c_sh, c_body, c_lit], weights=[4, 4, 2])[0]
            for _leaf in range(rng.randint(4, 8)):
                lx = cx + rng.randint(-22, 22)
                ly = cy + rng.randint(-8, 8)
                lr = rng.randint(10, 20)
                td.ellipse([lx - lr, ly - lr * 0.68, lx + lr, ly + lr * 0.68], fill=gcol)
        tex = tex.filter(ImageFilter.GaussianBlur(3.2))
        layer.paste(tex, (0, 0), lmask)
        image.alpha_composite(layer)
    return image.filter(ImageFilter.GaussianBlur(0.8))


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
    for step in (0, 1, 2):
        for var in range(4):
            _save(soldier(step, variant=var, role="marcher"), directory / f"soldier_{step}_v{var}.png")
    _save(soldier(0, variant=0, role="marcher"), directory / "soldier_0.png")
    _save(soldier(1, variant=1, role="marcher"), directory / "soldier_1.png")
    for var in range(2):
        _save(soldier(var, variant=var, role="bearer", side="center"), directory / f"bearer_{var}.png")
        _save(soldier(var, variant=var, role="bearer", side="left"), directory / f"bearer_l_{var}.png")
        _save(soldier(var, variant=(var + 1) % 4, role="bearer", side="right"), directory / f"bearer_r_{var}.png")
        _save(soldier(var, variant=var + 1, role="banner"), directory / f"banner_soldier_{var}.png")
    _save(commander(), directory / "commander.png")
    for i in range(4):
        _save(tree(i + 11), directory / f"tree_{i}.png")
    ridge(4, (142, 168, 198, 255), (208, 224, 240, 255), 184, 118, shadow=(108, 136, 170, 255),
          mode="mountain").save(directory / "mountains.png")
    ridge(8, (72, 146, 48, 255), (146, 206, 66, 255), 212, 82,
          speckle=(54, 116, 40, 255), shadow=(44, 96, 34, 255), mode="forest").save(directory / "hills.png")
    soft_disc((14, 20, 8), 185).save(directory / "shadow.png")
    soft_disc((238, 224, 192), 96).save(directory / "dust.png")
    soft_disc((244, 222, 170), 145).save(directory / "wood_dust.png")
    _save(spark(), directory / "spark.png")
    wood(1024, 1024, (214, 172, 108)).save(directory / "board_face.png")
    wood(1024, 1024, (200, 164, 112), seed=5).save(directory / "wood.png")
    wood(512, 512, (122, 84, 52), seed=9).save(directory / "wood_dark.png")
