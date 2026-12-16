"""Drawings for clapham_pond: a pale overcast London sky, a tiling grass tile and a tiling dirt-path tile, three bare
gnarled oaks, two gorse bushes with yellow flowers, two terraces of old red-brick houses and a hazy far treeline.

Same flat ink-outlined style as derwent_water. Everything but the sky, grass and path has a transparent background.
"""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

from studio.drawings.otto import canvas, curve, line, shape

INK = (36, 30, 34, 255)


def _jitter(color, amount, rng):
    d = rng.randint(-amount, amount)
    return tuple(max(0, min(255, v + d)) for v in color[:3]) + (255,)


def sky():
    """2048 x 1024: pale grey-blue overhead, warm pale yellow near the horizon, big flat inked clouds."""
    rng = random.Random(21)
    image = Image.new("RGBA", (2048, 1024), (0, 0, 0, 255))
    draw = ImageDraw.Draw(image)
    top, bottom = (150, 182, 206), (246, 236, 208)
    for y in range(1024):
        u = (y / 1023) ** 1.5
        draw.line([(0, y), (2048, y)], fill=tuple(round(top[i] + (bottom[i] - top[i]) * u) for i in range(3)) + (255,))
    for _ in range(8):
        cx, cy, size = rng.randint(100, 1950), rng.randint(300, 820), rng.randint(130, 260)
        blobs = [(cx + rng.randint(-size, size), cy + rng.randint(-size // 5, size // 6), rng.randint(size // 3, size // 2))
                 for _ in range(6)]
        for grow, color in ((10, (132, 146, 168, 255)), (0, (252, 250, 246, 255))):
            for x, y, r in blobs:
                draw.ellipse([x - r - grow, y - r // 2 - grow, x + r + grow, y + r // 2 + grow], fill=color)
        for x, y, r in blobs:
            draw.ellipse([x - r + 10, y + 4, x + r - 10, y + r // 2 - 4], fill=(218, 224, 234, 255))
    return image


def sky_wide():
    """2048 x 1024, for the wide ring of sky: the same sky, but every cloud stays well inside the picture, so that the
    picture can be repeated side by side with no seam and no cloud cut by an edge."""
    rng = random.Random(31)
    image = Image.new("RGBA", (2048, 1024), (0, 0, 0, 255))
    draw = ImageDraw.Draw(image)
    top, bottom = (150, 182, 206), (246, 236, 208)
    for y in range(1024):
        u = (y / 1023) ** 1.5
        draw.line([(0, y), (2048, y)], fill=tuple(round(top[i] + (bottom[i] - top[i]) * u) for i in range(3)) + (255,))
    for cx, cy, size in ((520, 430, 170), (1010, 640, 200), (1500, 380, 150), (800, 250, 110)):
        blobs = [(cx + rng.randint(-size, size) * 0.9, cy + rng.randint(-size // 5, size // 6), rng.randint(size // 3, size // 2))
                 for _ in range(6)]
        for grow, color in ((10, (132, 146, 168, 255)), (0, (252, 250, 246, 255))):
            for x, y, r in blobs:
                draw.ellipse([x - r - grow, y - r // 2 - grow, x + r + grow, y + r // 2 + grow], fill=color)
        for x, y, r in blobs:
            draw.ellipse([x - r + 10, y + 4, x + r - 10, y + r // 2 - 4], fill=(218, 224, 234, 255))
    return image


def grass():
    """512 x 512, tiles both ways: mid green with darker and lighter patches and inked blade tufts."""
    rng = random.Random(22)
    image = Image.new("RGBA", (512, 512), (108, 150, 66, 255))
    draw = ImageDraw.Draw(image)
    for _ in range(46):
        x, y, r = rng.randrange(512), rng.randrange(512), rng.randint(40, 90)
        color = rng.choice([(92, 134, 56), (126, 168, 76), (100, 142, 62), (136, 172, 84)])
        for dx in (-512, 0, 512):
            for dy in (-512, 0, 512):
                draw.ellipse([x + dx - r, y + dy - r * 0.6, x + dx + r, y + dy + r * 0.6], fill=color)
    for _ in range(170):
        x, y = rng.randrange(512), rng.randrange(512)
        for dx in (-512, 0, 512):
            for dy in (-512, 0, 512):
                px, py = x + dx, y + dy
                for k in (-1, 0, 1):
                    draw.line([(px + k * 9, py), (px + k * 12 + rng.randint(-4, 4), py - rng.randint(22, 34))],
                              fill=INK, width=7)
                for k in (-1, 0, 1):
                    draw.line([(px + k * 9, py - 2), (px + k * 12, py - 22)], fill=_jitter((70, 112, 44), 14, rng), width=3)
    return image


def grass_soft():
    """512 x 512, tiles both ways: the same green as grass(), with soft two-tone tufts and no ink."""
    rng = random.Random(22)
    image = Image.new("RGBA", (512, 512), (110, 150, 68, 255))
    draw = ImageDraw.Draw(image)
    for _ in range(46):
        x, y, r = rng.randrange(512), rng.randrange(512), rng.randint(40, 90)
        color = rng.choice([(100, 142, 62), (122, 162, 74), (106, 148, 66), (128, 168, 80)])
        for dx in (-512, 0, 512):
            for dy in (-512, 0, 512):
                draw.ellipse([x + dx - r, y + dy - r * 0.6, x + dx + r, y + dy + r * 0.6], fill=color)
    for _ in range(230):
        x, y = rng.randrange(512), rng.randrange(512)
        tone = rng.choice([(82, 122, 50), (90, 132, 54), (142, 180, 88)])
        height = rng.randint(14, 26)
        for dx in (-512, 0, 512):
            for dy in (-512, 0, 512):
                px, py = x + dx, y + dy
                for k in (-1, 0, 1):
                    draw.polygon([(px + k * 6 - 3, py), (px + k * 6 + 3, py), (px + k * 11, py - height + abs(k) * 6)], fill=tone)
    return image


def path():
    """512 x 512 tile of packed tan earth with flints and wheel ruts; tiles both ways."""
    rng = random.Random(23)
    image = Image.new("RGBA", (512, 512), (186, 150, 104, 255))
    draw = ImageDraw.Draw(image)
    for _ in range(40):
        x, y, r = rng.randrange(512), rng.randrange(512), rng.randint(30, 70)
        color = rng.choice([(170, 134, 92), (200, 166, 120), (178, 142, 98)])
        for dx in (-512, 0, 512):
            for dy in (-512, 0, 512):
                draw.ellipse([x + dx - r, y + dy - r * 0.5, x + dx + r, y + dy + r * 0.5], fill=color)
    for _ in range(150):
        x, y = rng.randrange(512), rng.randrange(512)
        rx, ry = rng.randint(9, 20), rng.randint(6, 12)
        color = _jitter(rng.choice([(142, 128, 112), (206, 196, 176), (120, 104, 90)]), 10, rng)
        for dx in (-512, 0, 512):
            for dy in (-512, 0, 512):
                draw.ellipse([x + dx - rx, y + dy - ry, x + dx + rx, y + dy + ry], fill=color, outline=INK, width=3)
    return image


def oak(seed):
    """1024 x 1024: a bare winter oak, thick gnarled boughs that fork and thin to twigs, a few brown leaves."""
    rng = random.Random(30 + seed)
    image = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    segments = []  # (x0, y0, x1, y1, w0, w1)

    def bough(x, y, angle, length, width, depth):
        points = [(x, y)]
        for k in range(1, 6):
            angle += rng.uniform(-0.2, 0.2)
            x += math.sin(angle) * length / 5
            y -= math.cos(angle) * length / 5
            points.append((x, y))
        for k in range(5):
            w0 = width * (1 - 0.35 * k / 5)
            w1 = width * (1 - 0.35 * (k + 1) / 5)
            segments.append((*points[k], *points[k + 1], w0, w1))
        if depth <= 0 or width < 3:
            return
        forks = 2 if depth > 1 else rng.choice((2, 3))
        for f in range(forks):
            spread = rng.uniform(0.35, 0.75) * (1 if f % 2 == 0 else -1)
            bough(x, y, angle + spread, length * rng.uniform(0.66, 0.82), width * rng.uniform(0.6, 0.72), depth - 1)
        # a side branch part way up
        if depth > 2 and rng.random() < 0.8:
            mx, my = points[3]
            bough(mx, my, angle + rng.choice((-1, 1)) * rng.uniform(0.9, 1.3), length * 0.6, width * 0.5, depth - 2)

    bough(512, 980, rng.uniform(-0.05, 0.05), 190, 70, 5)
    draw = ImageDraw.Draw(image)
    # Roots flaring at the foot.
    for side in (-1, 1):
        draw.polygon([(512 + side * 30, 920), (512 + side * 130, 996), (512 + side * 60, 1004), (512, 960)], fill=INK)
    for pass_, grow in ((0, 12), (1, 0)):
        for x0, y0, x1, y1, w0, w1 in segments:
            color = INK if pass_ == 0 else (124, 98, 80, 255)
            for (ax, ay, wa), (bx, by, wb) in (((x0, y0, w0), (x1, y1, w1)),):
                draw.line([(ax, ay), (bx, by)], fill=color, width=int((wa + wb) / 2 + grow))
                r = (wb + grow * (1 if pass_ == 0 else 0)) / 2
                draw.ellipse([bx - r, by - r, bx + r, by + r], fill=color)
        if pass_ == 1:
            for side in (-1, 1):
                draw.polygon([(512 + side * 28, 926), (512 + side * 114, 990), (512 + side * 58, 996), (512, 960)],
                             fill=(124, 98, 80, 255))
    # Shade down the right of every thick bough, light along the left, moss at the foot.
    for x0, y0, x1, y1, w0, w1 in segments:
        if w1 > 16:
            draw.line([(x0 + w0 * 0.22, y0), (x1 + w1 * 0.22, y1)], fill=(86, 64, 54, 255), width=int(w1 * 0.3))
            draw.line([(x0 - w0 * 0.22, y0), (x1 - w1 * 0.22, y1)], fill=(166, 142, 118, 255), width=int(w1 * 0.16))
    for _ in range(9):
        x, y, r = 512 + rng.randint(-40, 40), rng.randint(780, 960), rng.randint(10, 22)
        draw.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=(96, 138, 64, 255), outline=INK, width=4)
    # A scatter of brown winter leaves at the ends of the twigs.
    tips = [s for s in segments if s[5] < 9]
    for x0, y0, x1, y1, w0, w1 in rng.sample(tips, min(len(tips), 46)):
        r = rng.randint(9, 15)
        draw.ellipse([x1 - r - 3, y1 - r - 3, x1 + r + 3, y1 + r + 3], fill=INK)
        draw.ellipse([x1 - r, y1 - r, x1 + r, y1 + r], fill=_jitter((176, 118, 54), 16, rng))
    return image


def gorse(seed):
    """512 x 384: a dome of dark spiky green with bright yellow flowers, bold ink all round."""
    rng = random.Random(40 + seed)
    image = Image.new("RGBA", (512, 384), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    outline = []
    for i in range(0, 181, 5):
        a = math.radians(180 + i)
        r = 1 + 0.07 * math.sin(i * 0.7) + rng.uniform(-0.03, 0.03)
        outline.append((256 + 208 * r * math.cos(a), 350 + 270 * r * math.sin(a) * 0.82))
    belly = [(x, 350 + 22 * math.sin(math.pi * (x - 40) / 432)) for x in range(472, 39, -24)]  # a rounded foot, not a flat cut
    poly = outline + belly
    draw.polygon(poly, fill=INK)
    # Spines poking out of the outline.
    for x, y in outline[::2]:
        dx, dy = (x - 256) / 208, (y - 350) / 270
        draw.line([(x, y), (x + dx * 22 + rng.randint(-5, 5), y + dy * 22)], fill=INK, width=8)
    inner = [(256 + (x - 256) * 0.95, 350 + (y - 350) * 0.95) for x, y in outline] + [(x, 350 + 18 * math.sin(math.pi * (x - 50) / 412)) for x in range(458, 49, -24)]
    draw.polygon(inner, fill=(72, 112, 54, 255))
    for _ in range(60):
        x, y = rng.randint(50, 462), rng.randint(110, 350)
        if ((x - 256) / 200) ** 2 + ((y - 350) / 230) ** 2 < 0.8:
            draw.line([(x, y), (x + rng.randint(-26, 26), y - rng.randint(16, 40))], fill=(52, 88, 40, 255), width=6)
    for _ in range(54):
        x, y = rng.randint(50, 462), rng.randint(110, 346)
        if ((x - 256) / 196) ** 2 + ((y - 350) / 226) ** 2 < 0.85:
            r = rng.randint(10, 15)
            draw.ellipse([x - r - 3, y - r - 3, x + r + 3, y + r + 3], fill=INK)
            draw.ellipse([x - r, y - r, x + r, y + r], fill=_jitter((250, 214, 40), 12, rng))
            draw.ellipse([x - r * 0.5, y - r * 0.6, x + r * 0.1, y - r * 0.1], fill=(255, 244, 150, 255))
    return image


def houses(seed):
    """2048 x 700: a terrace of old red-brick houses, tall sash windows, doors, slate roofs and chimneys."""
    rng = random.Random(50 + seed)
    image = Image.new("RGBA", (2048, 700), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    x = 30
    base = 690
    while x < 1900:
        width = rng.randint(300, 420)
        if x + width > 2030:
            width = 2030 - x
            if width < 260:
                break
        floors = rng.choice((2, 3))
        height = 200 * floors + 40
        top = base - height
        brick = rng.choice([(176, 84, 58), (160, 74, 52), (190, 100, 66), (150, 80, 62)])
        # Slate roof above the wall, a chimney or two, then the wall.
        roof_h = rng.randint(110, 150)
        roof = [(x - 14, top + 6), (x + width / 2, top - roof_h), (x + width + 14, top + 6)]
        for sx in (0.22, 0.74):
            cx = x + width * sx
            draw.rectangle([cx - 24, top - roof_h * (0.55 if sx < 0.5 else 0.5) - 70, cx + 24, top - roof_h * 0.2], fill=INK)
            draw.rectangle([cx - 17, top - roof_h * (0.55 if sx < 0.5 else 0.5) - 64, cx + 17, top - roof_h * 0.2], fill=brick)
            draw.rectangle([cx - 24, top - roof_h * (0.55 if sx < 0.5 else 0.5) - 78, cx + 24, top - roof_h * (0.55 if sx < 0.5 else 0.5) - 62],
                           fill=(120, 60, 46, 255), outline=INK, width=4)
        draw.polygon(roof, fill=INK)
        draw.polygon([(x - 2, top + 4), (x + width / 2, top - roof_h + 14), (x + width + 2, top + 4)], fill=(78, 84, 104, 255))
        for k in range(1, 5):
            y = top + 4 - roof_h * k / 5.2
            draw.line([(x + width / 2 - (width / 2) * (1 - k / 5.2), y), (x + width / 2 + (width / 2) * (1 - k / 5.2), y)],
                      fill=(56, 62, 82, 255), width=4)
        draw.rectangle([x - 4, top, x + width + 4, base], fill=INK)
        draw.rectangle([x + 6, top + 8, x + width - 6, base - 6], fill=brick)
        # Brick courses, a lit left edge and a shaded right edge.
        for y in range(top + 20, base - 6, 24):
            draw.line([(x + 6, y), (x + width - 6, y)], fill=_jitter((120, 56, 40), 8, rng), width=3)
        draw.rectangle([x + 6, top + 8, x + 26, base - 6], fill=_jitter((214, 128, 88), 6, rng))
        draw.rectangle([x + width - 30, top + 8, x + width - 6, base - 6], fill=(124, 56, 44, 255))
        # Tall white sash windows with dark panes, and a door with a fanlight.
        cols = 2 if width < 360 else 3
        for floor in range(floors):
            for ci in range(cols):
                if floor == 0 and ci == cols // 2 and cols == 3:
                    continue
                wx = x + width * (ci + 0.5) / cols
                wy = base - 70 - floor * 200 - 70
                if floor == 0 and ci == 0 and cols == 2:
                    continue
                draw.rectangle([wx - 44, wy - 80, wx + 44, wy + 74], fill=INK)
                draw.rectangle([wx - 38, wy - 74, wx + 38, wy + 68], fill=(250, 248, 240, 255))
                for gx in (-1, 0, 1):
                    for gy in (-1, 0):
                        draw.rectangle([wx - 32 + (gx + 1) * 22, wy - 68 + (gy + 1) * 66, wx - 12 + (gx + 1) * 22,
                                        wy - 6 + (gy + 1) * 66], fill=(52, 64, 92, 255) if rng.random() > 0.2 else (200, 150, 70, 255))
        dx = x + width * (0.5 if cols == 3 else 0.25)
        draw.rectangle([dx - 40, base - 196, dx + 40, base - 6], fill=INK)
        draw.rectangle([dx - 33, base - 188, dx + 33, base - 6], fill=rng.choice([(40, 74, 62, 255), (30, 44, 80, 255), (96, 40, 40, 255)]))
        draw.pieslice([dx - 33, base - 222, dx + 33, base - 156], 180, 360, fill=(250, 232, 170, 255), outline=INK, width=4)
        draw.ellipse([dx + 14, base - 100, dx + 24, base - 90], fill=(222, 176, 66, 255))
        # A string course at each floor and a pale step.
        for floor in range(1, floors):
            draw.rectangle([x + 6, base - floor * 200 - 12, x + width - 6, base - floor * 200 + 2], fill=(230, 214, 190, 255))
        draw.rectangle([x - 12, base - 14, x + width + 12, base], fill=(200, 192, 180, 255), outline=INK, width=4)
        x += width + rng.randint(-6, 4)
    return image


def treeline():
    """2048 x 320: far bare trees and hedges in a hazy grey-brown, a thin web of branches over a pale mass."""
    rng = random.Random(60)
    image = Image.new("RGBA", (2048, 320), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    for _ in range(26):
        cx, base, size = rng.randint(0, 2048), 318, rng.randint(120, 250)
        draw.ellipse([cx - size * 0.8, base - size * 0.95, cx + size * 0.8, base + size * 0.3], fill=(150, 134, 134, 255))
        draw.ellipse([cx - size * 0.5, base - size * 1.1, cx + size * 0.5, base - size * 0.3], fill=(164, 148, 146, 255))
        for _ in range(70):
            a = rng.uniform(-1.1, 1.1)
            r = size * rng.uniform(0.3, 1.0)
            x1, y1 = cx + math.sin(a) * r, base - 40 - math.cos(a) * r * 0.9
            draw.line([(cx, base), (x1, y1)], fill=(104, 90, 96, 255), width=rng.randint(3, 6))
            draw.line([(x1, y1), (x1 + rng.randint(-30, 30), y1 - rng.randint(10, 40))], fill=(120, 104, 108, 255), width=3)
    draw.rectangle([0, 286, 2048, 320], fill=(88, 108, 70, 255))
    mist = Image.new("RGBA", image.size, (206, 214, 214, 90)).filter(ImageFilter.GaussianBlur(4))
    mist.putalpha(Image.composite(mist.getchannel("A"), Image.new("L", image.size, 0), image.getchannel("A")))
    return Image.alpha_composite(image, mist)


def leaf():
    """128x128: one dry brown oak leaf with a stalk and two veins, inked, on transparent (for leaves in the wind)."""
    image = Image.new("RGBA", (128 * 4, 128 * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(image)
    outline = [(64, 14), (88, 36), (100, 40), (92, 62), (104, 76), (86, 90), (74, 114), (64, 120), (54, 114), (42, 90),
               (24, 76), (36, 62), (28, 40), (40, 36)]
    p = [(x * 4, y * 4) for x, y in outline]
    d.polygon(p, fill=(176, 108, 44, 255), outline=INK, width=16)
    d.line([(64 * 4, 20 * 4), (64 * 4, 124 * 4)], fill=INK, width=14)
    for x0, y0, x1, y1 in ((64, 56, 90, 44), (64, 56, 38, 44), (64, 84, 84, 74), (64, 84, 44, 74)):
        d.line([(x0 * 4, y0 * 4), (x1 * 4, y1 * 4)], fill=(118, 66, 26, 255), width=9)
    return image.resize((128, 128), Image.Resampling.LANCZOS)


def leaf_floating():
    """512x512: one dry oak leaf seen from above as it lies on water: rounded lobes, a curled stalk, a midrib and
    veins, lit on one side."""
    image = canvas(512, 512)
    half = [(256, 44), (292, 62), (300, 104), (282, 126), (336, 128), (372, 162), (362, 204), (318, 212), (378, 236),
            (408, 282), (384, 318), (322, 306), (350, 344), (340, 388), (296, 392), (272, 364), (262, 420)]
    outline = half + [(512 - x, y) for x, y in half[::-1]][1:-1]
    shape(image, outline, (186, 112, 40, 255), 13, shade=(132, 72, 26, 255), light=(236, 176, 84, 255))
    d = ImageDraw.Draw(image)
    stalk = curve((256, 90), (252, 250), (262, 396), (288, 450), (322, 468))
    line(d, stalk, 20)
    line(d, stalk, 8, (112, 66, 30, 255))
    for x, y, x0 in ((320, 92, 150), (356, 164, 222), (380, 268, 300), (332, 368, 350)):
        for tip, sign in ((x, 1), (512 - x, -1)):
            line(d, curve((256, x0), (256 + sign * 40, x0 - 26), (tip - sign * 8, y + 4)), 6, (116, 66, 26, 255))
    return image.resize((512, 512), Image.Resampling.LANCZOS)


def painted_oak(variant):
    """1024 x 1024: a tall bare winter oak for the painted pond: a thick furrowed trunk with spreading roots, limbs
    that taper to fine twigs inside one ink outline, and a few dry leaves. Its foot is the middle of the bottom edge."""
    rng = random.Random(404 + variant * 17)
    s = 2
    size = 1024 * s
    limbs, ends = [], []

    def grow(x, y, angle, length, width, depth):
        bend = rng.uniform(-0.28, 0.28)
        mx, my = x + math.sin(angle + bend) * length * 0.55, y - math.cos(angle + bend) * length * 0.55
        ex, ey = x + math.sin(angle) * length, y - math.cos(angle) * length
        limbs.append(((x, y), (mx, my), (ex, ey), width, width * 0.66))
        if depth == 0 or width < 4:
            ends.append((ex, ey))
            return
        spread = rng.uniform(0.42, 0.72)
        side = rng.choice((-1, 1))
        for turn, share in ((side * spread, 0.62), (-side * spread * rng.uniform(0.5, 1.0), 0.7)):
            a = angle + turn
            a = max(-1.5, min(1.5, a * 0.94))
            grow(ex, ey, a, length * rng.uniform(0.7, 0.84), width * share, depth - 1)
        if depth > 2 and rng.random() < 0.7:
            grow(mx, my, angle - side * rng.uniform(0.8, 1.2), length * 0.55, width * 0.38, depth - 2)

    foot = 1000
    limbs.append(((512, foot), (500 + variant * 30, 870), (512, 740), 96, 70))
    for angle, length, width in (((-1.0, 190, 46), (-0.3, 215, 50), (0.34, 205, 48), (1.04, 185, 42)) if not variant else
                                 ((-0.92, 200, 50), (-0.08, 230, 52), (0.8, 205, 46))):
        grow(512, 748, angle, length * 0.83, width, 4)
    for side in (-1, 1):  # roots spreading into the ground
        limbs.append(((512, 930), (512 + side * 46, 988), (512 + side * 150, foot + 4), 58, 6))

    def stroke(draw, limb, extra, fill, shift=0.0, thin=1.0):
        a, b, e, w0, w1 = limb
        steps = 90
        for i in range(steps + 1):
            q = i / steps
            x = (1 - q) ** 2 * a[0] + 2 * q * (1 - q) * b[0] + q * q * e[0]
            y = (1 - q) ** 2 * a[1] + 2 * q * (1 - q) * b[1] + q * q * e[1]
            w = (w0 + (w1 - w0) * q) * thin / 2
            r = max(1.5, w) + extra
            x += shift * w
            draw.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=fill)

    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    for limb in limbs:
        stroke(draw, limb, 5, INK)
    for limb in limbs:
        stroke(draw, limb, 0, (108, 82, 66, 255))
    for limb in limbs:
        if limb[3] > 12:
            stroke(draw, limb, 0, (140, 110, 86, 255), shift=-0.4, thin=0.42)
            stroke(draw, limb, 0, (82, 60, 50, 255), shift=0.55, thin=0.22)
    for _ in range(26):  # bark furrows
        x, y = 512 + rng.uniform(-30, 30), rng.uniform(790, 975)
        draw.line([(x * s, y * s), ((x + rng.uniform(-6, 6)) * s, (y + rng.uniform(16, 44)) * s)], fill=(66, 48, 40, 255), width=4 * s)
    for ex, ey in ends:  # a few dry leaves still on the twigs, each a small pointed oval
        for _ in range(rng.randint(0, 3)):
            x, y, a = ex + rng.uniform(-18, 18), ey + rng.uniform(-14, 18), rng.uniform(0, math.tau)
            tone = rng.choice(((168, 108, 50, 255), (190, 132, 62, 255), (142, 90, 46, 255)))
            shape_ = [(x + 11 * math.cos(a) * math.cos(t) - 6 * math.sin(a) * math.sin(t),
                       y + 11 * math.sin(a) * math.cos(t) + 6 * math.cos(a) * math.sin(t))
                      for t in [math.tau * k / 14 for k in range(14)]]
            draw.polygon([(px * s, py * s) for px, py in shape_], fill=tone, outline=INK, width=2 * s)
    return image.resize((1024, 1024), Image.Resampling.LANCZOS)


def foreground():
    """1080 x 660, for the foot of a frame (540 px wide): a fallen oak limb with its broken end, mossy boulders, ferns
    and a few toadstools, all ink-outlined, on a clear ground."""
    rng = random.Random(61)
    w, h = 1080, 660
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    def shade(box_, alpha=110):
        layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).ellipse(box_, fill=(20, 16, 10, alpha))
        image.alpha_composite(layer.filter(ImageFilter.GaussianBlur(16)))

    def fern(x, y, size, lean):
        for k in range(-3, 4):
            end = (x + k * size * 0.3 + lean, y - size * (1.0 - 0.11 * abs(k)))
            mid = (x + k * size * 0.12, y - size * 0.8)
            stem = [((1 - q) ** 2 * x + 2 * q * (1 - q) * mid[0] + q * q * end[0],
                     (1 - q) ** 2 * y + 2 * q * (1 - q) * mid[1] + q * q * end[1]) for q in [i / 9 for i in range(10)]]
            green = rng.choice(((104, 112, 46, 255), (148, 118, 42, 255), (84, 96, 40, 255), (166, 96, 40, 255)))
            for i, (px, py) in enumerate(stem[2:], 2):
                reach = size * 0.24 * (1 - i / 12)
                for side in (-1, 1):
                    leaf_ = [(px, py), (px + side * reach, py - reach * 0.1), (px + side * reach * 0.5, py - reach * 0.7)]
                    draw.polygon(leaf_, fill=green, outline=INK, width=2)
            draw.line(stem, fill=INK, width=8)
            draw.line(stem, fill=(120, 98, 44, 255), width=3)

    def boulder(x, y, rx, ry):
        shade([x - rx * 1.25, y - ry * 0.3, x + rx * 1.3, y + ry * 1.2])
        edge = [(x + rx * math.cos(a) * rng.uniform(0.86, 1.1), y + ry * (math.sin(a) if math.sin(a) < 0 else 0.55 * math.sin(a))
                 * rng.uniform(0.86, 1.1)) for a in [math.tau * i / 13 for i in range(13)]]
        draw.polygon(edge, fill=(124, 112, 100, 255), outline=INK, width=9)
        draw.polygon([(x - rx * 0.6, y - ry * 0.35), (x - rx * 0.15, y - ry * 0.75), (x + rx * 0.45, y - ry * 0.55),
                      (x + rx * 0.1, y - ry * 0.3)], fill=(174, 158, 134, 255))
        for _ in range(9):
            mx, my = x + rng.uniform(-0.7, 0.7) * rx, y - ry * rng.uniform(0.45, 0.85) * 0.9
            draw.ellipse([mx - 16, my - 8, mx + 16, my + 8], fill=(112, 120, 46, 255))
        draw.line([(x + rx * 0.2, y - ry * 0.2), (x + rx * 0.35, y + ry * 0.1), (x + rx * 0.3, y + ry * 0.35)], fill=INK, width=5)

    fern(96, 420, 190, -30)
    fern(1000, 350, 170, 36)
    boulder(930, 420, 112, 92)
    boulder(1030, 510, 74, 60)
    # The fallen limb, lying across the lower left and running out of the picture.
    shade([-60, 470, 800, 640], 130)
    limb = [(-30, 420), (180, 438), (360, 462), (520, 470), (650, 498), (668, 566), (540, 576), (380, 566), (200, 560),
            (-30, 548)]
    draw.polygon(limb, fill=(104, 70, 46, 255), outline=INK, width=11)
    draw.line([(0, 440), (190, 456), (360, 480), (530, 490), (636, 510)], fill=(166, 118, 76, 255), width=16)
    for _ in range(34):
        x = rng.uniform(0, 590)
        y = 456 + x * 0.06 + rng.uniform(0, 84)
        draw.line([(x, y), (x + rng.uniform(30, 90), y + rng.uniform(0, 12))], fill=(58, 36, 24, 255), width=6)
    stub = [(250, 452), (268, 372), (300, 360), (314, 384), (322, 460)]
    draw.polygon(stub, fill=(104, 70, 46, 255), outline=INK, width=9)
    draw.ellipse([266, 356, 312, 386], fill=(206, 166, 112, 255), outline=INK, width=6)
    draw.ellipse([622, 494, 694, 572], fill=(206, 166, 112, 255), outline=INK, width=10)  # the broken end
    for r in (24, 13):
        draw.ellipse([658 - r * 0.9, 533 - r, 658 + r * 0.9, 533 + r], outline=(132, 92, 58, 255), width=5)
    for x, y, r in ((420, 576, 30), (462, 590, 21), (772, 548, 24)):
        draw.rectangle([x - r * 0.28, y, x + r * 0.28, y + r * 1.1], fill=(232, 220, 192, 255), outline=INK, width=5)
        draw.pieslice([x - r, y - r * 0.9, x + r, y + r * 0.9], 180, 360, fill=(182, 72, 40, 255), outline=INK, width=6)
    for _ in range(26):  # fallen oak leaves round about
        x, y, a = rng.uniform(40, 1040), rng.uniform(560, 650), rng.uniform(0, 6.3)
        tone = rng.choice(((176, 106, 44, 255), (196, 134, 52, 255), (140, 82, 40, 255)))
        oval = [(x + 22 * math.cos(a) * math.cos(t) - 11 * math.sin(a) * math.sin(t),
                 y + (22 * math.sin(a) * math.cos(t) + 11 * math.cos(a) * math.sin(t)) * 0.6)
                for t in [math.tau * k / 12 for k in range(12)]]
        draw.polygon(oval, fill=tone, outline=INK, width=3)
    return image


def draw(folder):
    for i in range(2):
        painted_oak(i).save(folder / f"clapham_pond_painted_oak_{i}.png")
    leaf_floating().save(folder / "clapham_pond_leaf_floating.png")
    leaf().save(folder / "clapham_pond_leaf.png")
    foreground().save(folder / "clapham_pond_foreground.png")
    sky().save(folder / "clapham_pond_sky.png")
    sky_wide().save(folder / "clapham_pond_sky_wide.png")
    grass().save(folder / "clapham_pond_grass.png")
    grass_soft().save(folder / "clapham_pond_grass_soft.png")
    path().save(folder / "clapham_pond_path.png")
    for i in range(3):
        oak(i).save(folder / f"clapham_pond_oak_{i}.png")
    for i in range(2):
        gorse(i).save(folder / f"clapham_pond_gorse_{i}.png")
        houses(i).save(folder / f"clapham_pond_houses_{i}.png")
    treeline().save(folder / "clapham_pond_treeline.png")
