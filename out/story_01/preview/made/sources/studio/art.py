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


def _shade_edge(image, mask, color, offset, blur=9):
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
    """Slightly wider-cheek bean oval matching the Reference Video heads."""
    pts = []
    for i in range(48):
        a = i * math.tau / 48
        ca, sa = math.cos(a), math.sin(a)
        cheeks = 1.0 + (0.04 if sa > 0 else -0.02) * (1.0 - sa * sa)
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
        shade=SKIN_SHADE, light=(255, 224, 168, 255),
        shade_offset=(-30, -34), light_offset=(22, 16),
    )

    # Ragged warm chestnut hair crown tucked behind and over the headband (no floating topknot!)
    rng = random.Random(17)
    hair = [(cx - rx - 4, cy - 34)]
    for i in range(0, 23):
        a = math.radians(188 + i * 7.5)
        rr_x = rx + (28 if i % 2 else 6) + rng.randint(-4, 6)
        rr_y = ry + (30 if i % 2 else 8) + rng.randint(-4, 6)
        hair.append((cx + rr_x * math.cos(a), cy + rr_y * math.sin(a)))
    hair += [
        (cx + rx + 4, cy - 28),
        (cx + rx - 24, cy - 68),
        (cx + 130, cy - 118),
        (cx + 25, cy - 108),
        (cx - 40, cy - 134),
        (cx - 135, cy - 106),
        (cx - rx + 20, cy - 64),
    ]
    draw = _shape(image, hair, HAIR, outline=13, round_=False, shade=HAIR_DARK)
    for x0 in range(-150, 165, 55):
        _line(draw, _curve((cx + x0, cy - 196), (cx + x0 + 28, cy - 218), (cx + x0 + 56, cy - 208)), 6, HAIR_LIGHT)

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


def soldier(step, variant=0, role="marcher"):
    """2.5D armored soldier matching the Reference Video's character quality.

    step: 0, 1, 2 (marching stride phase).
    variant: 0..3 (distinct faces).
    role: 'marcher' (spear), 'bearer' (palanquin pole carrier), 'banner' (yellow unit pennant).
    """
    image, _ = _canvas(320, 520)
    cx = 160
    armour = (218, 168, 48, 255)
    armour_shade = (156, 110, 26, 255)
    armour_light = (246, 206, 102, 255)
    steel = (144, 152, 168, 255)
    steel_shade = (88, 96, 112, 255)
    steel_light = (204, 212, 224, 255)

    # Legs (distinct stride phases so the army marches naturally instead of sliding)
    stride = [(-38, 20), (0, 0), (22, -36)][step % 3]
    draw = ImageDraw.Draw(image)
    for lx, dx in ((cx - 24, stride[0]), (cx + 24, stride[1])):
        knee_x = lx + dx * 0.55 + (6 if dx >= 0 else -6)
        _line(draw, _curve((lx, 360), (knee_x, 422), (lx + dx, 486)), 14, INK)
        # Small dark boot foot
        _line(draw, [(lx + dx - 8, 486), (lx + dx + 14, 488)], 12, INK)

    # Spear or unit banner held behind/beside body
    if role == "marcher":
        _line(draw, [(cx + 88, 62), (cx + 84, 434)], 9, LEATHER)
        _poly(draw, [(cx + 88, 22), (cx + 102, 68), (cx + 88, 82), (cx + 74, 68)], steel_light, 6)
    elif role == "banner":
        _line(draw, [(cx + 88, 24), (cx + 84, 434)], 10, LEATHER)
        flag = [(cx + 86, 30), (cx - 18, 40), (cx - 14, 126), (cx + 86, 118)]
        _shape(image, flag, armour, outline=7, round_=False, shade=armour_shade)
        _oval(draw, (cx + 16, 60, cx + 52, 92), INK, 0)

    # Pleated war skirt / tassets (under tunic edge)
    skirt_pts = [(cx - 56, 308), (cx + 56, 308), (cx + 72, 392), (cx, 402), (cx - 72, 392)]
    draw = _shape(image, skirt_pts, steel, outline=9, round_=False, shade=steel_shade, light=steel_light)
    skirt_in = [(cx - 46, 312), (cx + 46, 312), (cx + 58, 386), (cx, 394), (cx - 58, 386)]
    _shape(image, skirt_in, armour, outline=7, round_=False, shade=armour_shade)
    for fx in (-24, 0, 24):
        _line(draw, [(cx + fx * 0.8, 326), (cx + fx * 1.3, 388)], 5, INK)

    # Armored torso tunic with chest emblem and belt
    torso_pts = [(cx - 48, 206), (cx, 196), (cx + 48, 206), (cx + 60, 266), (cx + 58, 324),
                 (cx - 58, 324), (cx - 60, 266)]
    draw = _shape(image, torso_pts, armour, outline=10, round_=True, shade=armour_shade, light=armour_light)
    _line(draw, [(cx - 52, 224), (cx, 238), (cx + 52, 224)], 9, INK)
    _line(draw, [(cx - 58, 288), (cx + 58, 288)], 18, LEATHER)
    _line(draw, [(cx - 58, 288), (cx + 58, 288)], 5, INK)
    draw.rounded_rectangle(_s(cx - 10, 278, cx + 10, 298), radius=3 * SS, fill=armour_light, outline=INK, width=5 * SS)
    _poly(draw, [(cx - 16, 252), (cx + 16, 252), (cx + 12, 270), (cx, 278), (cx - 12, 270)], INK, 0)

    # Arms
    if role == "bearer":
        _line(draw, _curve((cx - 52, 236), (cx - 86, 254), (cx - 104, 212)), 13, INK)
        _line(draw, _curve((cx + 52, 236), (cx + 82, 252), (cx + 96, 212)), 13, INK)
    elif role in ("marcher", "banner"):
        _line(draw, _curve((cx + 50, 232), (cx + 76, 254), (cx + 86, 240)), 12, INK)
        _line(draw, _curve((cx - 50, 232), (cx - 72, 270), (cx - 44, 290)), 12, INK)

    # Helmet neck / cheek guards behind face
    cheek_pts = [(cx - 86, 120), (cx + 86, 120), (cx + 94, 198), (cx + 66, 214), (cx - 66, 214), (cx - 94, 198)]
    _shape(image, cheek_pts, steel_shade, outline=9, round_=True)

    # Round 2.5D head (matching craftsman & commander)
    hcx, hcy, hr = cx, 146, 74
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


def commander():
    """Ornate 2.5D general matching the Reference Video's horned armored commander."""
    image, _ = _canvas(540, 680)
    cx = 270
    iron = (44, 40, 52, 255)
    iron_dark = (22, 20, 28, 255)
    iron_light = (94, 88, 108, 255)
    crimson = (178, 34, 34, 255)
    crimson_shade = (112, 18, 22, 255)
    gold = (232, 182, 54, 255)
    gold_light = (252, 220, 120, 255)

    draw = ImageDraw.Draw(image)
    # Legs planted firmly on the palanquin carpet
    for lx, fx in ((cx - 42, cx - 50), (cx + 42, cx + 50)):
        _line(draw, [(lx, 490), (lx, 560), (fx, 618)], 18, INK)
        _line(draw, [(fx - 12, 618), (fx + 16, 622)], 15, INK)

    # Raised sword arm (screen left, matching ref army_07.png) and confident hip arm (right)
    _line(draw, _curve((cx - 88, 294), (cx - 146, 306), (cx - 168, 232)), 18, INK)
    _line(draw, [(cx - 168, 232), (cx - 228, 66)], 12, (190, 200, 214, 255))
    _line(draw, [(cx - 168, 232), (cx - 228, 66)], 5, (236, 242, 250, 255))
    _line(draw, [(cx - 188, 222), (cx - 148, 240)], 13, gold)
    _line(draw, _curve((cx + 88, 294), (cx + 136, 336), (cx + 96, 394)), 18, INK)

    # Flared plated tasset skirt
    skirt = [(cx - 94, 406), (cx + 94, 406), (cx + 148, 536), (cx, 550), (cx - 148, 536)]
    draw = _shape(image, skirt, iron, outline=13, round_=False, shade=iron_dark, light=iron_light)
    _line(draw, _curve((cx - 142, 530), (cx, 544), (cx + 142, 530)), 14, crimson)
    for row_y in (436, 466, 496):
        half_w = 88 + (row_y - 406) * 0.36
        for px in range(int(cx - half_w), int(cx + half_w), 24):
            draw.ellipse(_s(px - 4, row_y - 5, px + 4, row_y + 5), fill=gold)

    # Armored cuirass torso with gold scale flecks & crimson sash
    cuirass = [(cx - 82, 266), (cx, 252), (cx + 82, 266), (cx + 104, 344), (cx + 96, 412),
               (cx - 96, 412), (cx - 104, 344)]
    draw = _shape(image, cuirass, iron, outline=14, round_=True, shade=iron_dark, light=iron_light)
    for row_y in range(282, 390, 22):
        half_w = 72 + (row_y - 282) * 0.14
        _line(draw, [(cx - half_w, row_y), (cx + half_w, row_y)], 4, iron_dark)
        for px in range(int(cx - half_w + 10), int(cx + half_w - 6), 20):
            draw.ellipse(_s(px - 4, row_y - 6, px + 4, row_y + 4), fill=gold)

    # Crimson waist sash
    sash = [(cx - 98, 390), (cx + 98, 390), (cx + 102, 424), (cx - 102, 424)]
    draw = _shape(image, sash, crimson, outline=10, round_=False, shade=crimson_shade)
    draw.rounded_rectangle(_s(cx - 16, 386, cx + 16, 426), radius=5 * SS, fill=gold, outline=INK, width=7 * SS)

    # Side hair locks behind head
    _shape(image, [(cx - 108, 146), (cx + 108, 146), (cx + 114, 218), (cx - 114, 218)], HAIR_DARK, outline=10)

    # Commander 2.5D head
    hcx, hcy, hr = cx, 178, 96
    _shape(image, _bean_face(hcx, hcy, hr, hr * 0.96), SKIN, outline=15, round_=False,
           shade=SKIN_SHADE, light=(255, 224, 168, 255), shade_offset=(-18, -18), light_offset=(14, 10))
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
    """Organic painterly tree sprite (4 distinct natural silhouettes, no sticker outline)."""
    rng = random.Random(seed)
    image, draw = _canvas(320, 340)
    trunk_curve = _curve((160 + rng.randint(-8, 8), 326), (160, 260), (160 + rng.randint(-12, 12), 190))
    _line(draw, trunk_curve, 24, (92, 62, 38, 255))
    _line(draw, trunk_curve[:3], 8, (132, 92, 58, 255))
    count = rng.randint(11, 15)
    clumps = [
        (160 + rng.randint(-78, 78), 146 + rng.randint(-74, 52), rng.randint(42, 68))
        for _ in range(count)
    ]
    base_g = rng.randint(-10, 12)
    for color, shrink, lift in (
        ((38, 86 + base_g // 2, 34, 255), 1.06, -4),
        ((64, 134 + base_g, 42, 255), 0.96, 2),
        ((104, 174 + base_g, 50, 255), 0.68, 12),
        ((146, 206 + base_g, 66, 255), 0.36, 22),
    ):
        for x, y, r in clumps:
            rr = r * shrink
            _oval(draw, (x - rr - lift * 0.4, y - rr - lift, x + rr - lift * 0.4, y + rr - lift), color, 0)
    return image


def ridge(seed, body, light, base, swing, speckle=None, shadow=None):
    """Smooth undulating painterly mountain or hill line with organic foliage patches."""
    rng = random.Random(seed)
    width, height = 2048, 512
    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    ctrl = []
    step_x = 128
    for x in range(-step_x, width + step_x * 2, step_x):
        y = max(48, min(height - 96, base + rng.randint(-swing, swing)))
        ctrl.append((x, y))
    smooth_top = _smooth(ctrl, closed=False, steps=12)
    poly = [(x, y) for x, y in smooth_top if -20 <= x <= width + 20]
    poly = [(0, poly[0][1])] + poly + [(width, poly[-1][1]), (width, height), (0, height)]
    draw.polygon(poly, fill=body)

    mask = image.getchannel("A")
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for i in range(0, len(ctrl) - 1):
        cx0, cy0 = ctrl[i]
        cx1, cy1 = ctrl[i + 1]
        if cy1 < cy0 + 28:
            blob = [(cx0, cy0), (cx1, cy1), (cx1 + 70, cy1 + 140), (cx0 - 40, cy0 + 115)]
            od.polygon(blob, fill=light)
    if speckle:
        for _ in range(1800):
            x, y = rng.randrange(width), rng.randrange(height)
            rx, ry = rng.randint(12, 34), rng.randint(6, 16)
            od.ellipse([x - rx, y - ry, x + rx, y + ry], fill=speckle)
    if shadow:
        for _ in range(120):
            x, y = rng.randrange(width), rng.randrange(base, height)
            rx, ry = rng.randint(36, 90), rng.randint(16, 40)
            od.ellipse([x - rx, y - ry, x + rx, y + ry], fill=shadow)
    overlay = overlay.filter(ImageFilter.GaussianBlur(3.2))
    clipped = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    clipped.paste(overlay, (0, 0), mask)
    image.alpha_composite(clipped)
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
    for step in (0, 1, 2):
        for var in range(4):
            _save(soldier(step, variant=var, role="marcher"), directory / f"soldier_{step}_v{var}.png")
    _save(soldier(0, variant=0, role="marcher"), directory / "soldier_0.png")
    _save(soldier(1, variant=1, role="marcher"), directory / "soldier_1.png")
    for var in range(2):
        _save(soldier(var, variant=var, role="bearer"), directory / f"bearer_{var}.png")
        _save(soldier(var, variant=var + 1, role="banner"), directory / f"banner_soldier_{var}.png")
    _save(commander(), directory / "commander.png")
    for i in range(4):
        _save(tree(i + 11), directory / f"tree_{i}.png")
    ridge(4, (148, 178, 206, 255), (178, 204, 226, 255), 185, 85).save(directory / "mountains.png")
    ridge(8, (76, 148, 52, 255), (132, 194, 68, 255), 215, 75,
          speckle=(54, 114, 42, 210), shadow=(56, 112, 42, 160)).save(directory / "hills.png")
    soft_disc((14, 20, 8), 190).save(directory / "shadow.png")
    soft_disc((238, 222, 188), 145).save(directory / "dust.png")
    _save(spark(), directory / "spark.png")
    wood(1024, 1024, (214, 172, 108)).save(directory / "board_face.png")
    wood(1024, 1024, (200, 164, 112), seed=5).save(directory / "wood.png")
    wood(512, 512, (122, 84, 52), seed=9).save(directory / "wood_dark.png")
