"""Drawings for tunnel_lake_erie: 1916 Lake Erie waterworks disaster textures.

Bold painted 2.5D illustrations with crisp ink outlines and zero baked text:
brick tunnel walls (intact & blast-scorched), damp tunnel floor, weathered boardwalk
planks, dark mine timber, slatted staging crates, damp clay heading & animated fissure
crack, moonlit Lake Erie water & shimmer column, Cleveland waterworks intake crib,
lakebed geological cutaway, night/dawn skies, moon, lantern halo, floor clean-air band,
and soft contact shadow.
"""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

INK = (24, 18, 18, 255)


def _jitter(color, amount, rng):
    d = rng.randint(-amount, amount)
    return tuple(max(0, min(255, v + d)) for v in color[:3]) + (255,)


def _grain(image, rng, count, amount, size=(1, 3)):
    draw = ImageDraw.Draw(image)
    w, h = image.size
    for _ in range(count):
        x, y = rng.randrange(w), rng.randrange(h)
        base = image.getpixel((x, y))
        r = rng.randint(*size)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=_jitter(base, amount, rng))


def _mottle(image, rng, colors, count, radius_range, blur, alpha=34):
    w, h = image.size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    for _ in range(count):
        cx, cy = rng.randrange(w), rng.randrange(h)
        rx = rng.randint(*radius_range)
        ry = int(rx * rng.uniform(0.55, 0.95))
        col = rng.choice(colors) + (alpha,)
        for dx in (-w, 0, w):
            for dy in (-h, 0, h):
                draw.ellipse([cx + dx - rx, cy + dy - ry, cx + dx + rx, cy + dy + ry], fill=col)
    image.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))


def _gradient(size, stops):
    """Smooth vertical RGB/RGBA gradient across a list of (t, rgba) stops."""
    w, h = size
    img = Image.new("RGBA", (w, h))
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        c0 = stops[0][1]
        c1 = stops[-1][1]
        u = 0.0
        for (t0, col0), (t1, col1) in zip(stops, stops[1:]):
            if t <= t1:
                c0, c1 = col0, col1
                u = (t - t0) / max(1e-6, t1 - t0)
                break
        col = tuple(int(a + (b - a) * u) for a, b in zip(c0, c1))
        draw.line([(0, y), (w, y)], fill=col)
    return img


def brick(scorched=False):
    """Wet dark red-brown 1916 waterworks tunnel bricks, 1024x1024, seamlessly tileable."""
    rng = random.Random(19161 if not scorched else 19162)
    n = 1024
    mortar = (38, 30, 30, 255) if not scorched else (22, 18, 18, 255)
    image = Image.new("RGBA", (n, n), mortar)
    draw = ImageDraw.Draw(image)
    palette = [
        (114, 52, 42),
        (98, 46, 38),
        (126, 62, 48),
        (86, 42, 38),
        (106, 56, 46),
        (92, 48, 44),
    ]
    rows, bw = 16, 128
    bh = n // rows
    for row in range(rows):
        y = row * bh
        x_off = -(row % 2) * (bw // 2)
        for col_i in range(-1, n // bw + 2):
            x = x_off + col_i * bw
            base = _jitter(rng.choice(palette), 10, rng)
            if scorched:
                base = tuple(max(12, int(c * 0.52)) for c in base[:3]) + (255,)
            hi = tuple(min(255, c + 24) for c in base[:3]) + (255,)
            for dx in (0, n, -n):
                rx0, ry0, rx1, ry1 = x + dx + 4, y + 4, x + dx + bw - 4, y + bh - 4
                draw.rounded_rectangle([rx0, ry0, rx1, ry1], radius=6, fill=base, outline=INK, width=4)
                draw.line([(rx0 + 8, ry0 + 6), (rx1 - 10, ry0 + 6)], fill=hi, width=3)
    # Damp mineral seepage & soot streaks
    seep_cols = [(32, 28, 30), (62, 54, 48), (24, 20, 20)] if not scorched else [(14, 12, 12), (26, 22, 22)]
    _mottle(image, rng, seep_cols, 75, (42, 110), 22, alpha=58 if scorched else 42)
    if scorched:
        soot = _gradient((n, n), [(0.0, (12, 10, 10, 195)), (0.55, (18, 14, 14, 130)), (1.0, (18, 14, 14, 30))])
        image.alpha_composite(soot)
    _grain(image, rng, 4200, 14)
    return image


def tunnel_floor():
    """Damp dark cobble & mud-slicked tunnel floor, 1024x1024, seamlessly tileable."""
    rng = random.Random(19163)
    n = 1024
    image = Image.new("RGBA", (n, n), (48, 42, 38, 255))
    draw = ImageDraw.Draw(image)
    cobbles = [(78, 70, 66), (66, 60, 58), (88, 76, 68), (58, 52, 50), (74, 68, 66)]
    rows = 12
    rh = n // rows
    for r in range(rows):
        y = r * rh
        x = -rng.randint(0, 80)
        start = x
        while x < start + n:
            w = rng.randint(84, 148)
            if start + n - (x + w) < 55:
                w = start + n - x
            col = _jitter(rng.choice(cobbles), 8, rng)
            hi = tuple(min(255, c + 22) for c in col[:3]) + (255,)
            for dx in (0, n, -n):
                ax, bx = x + dx + 4, x + dx + w - 4
                draw.rounded_rectangle([ax, y + 4, bx, y + rh - 4], radius=12, fill=col, outline=INK, width=4)
                draw.line([(ax + 10, y + 9), (bx - 12, y + 9)], fill=hi, width=3)
            x += w
    _mottle(image, rng, [(34, 36, 44), (62, 52, 40), (96, 104, 118)], 55, (48, 120), 20, alpha=42)
    _grain(image, rng, 4800, 16)
    return image


def boardwalk():
    """Weathered damp timber planks for shaft staging deck, 1024x1024, seamlessly tileable."""
    rng = random.Random(19164)
    n = 1024
    image = Image.new("RGBA", (n, n), (88, 62, 42, 255))
    draw = ImageDraw.Draw(image)
    rows = 8
    h = n // rows
    tones = [(112, 80, 54), (98, 68, 46), (122, 88, 60), (86, 60, 42)]
    for row in range(rows):
        x = -rng.randint(0, 280)
        start = x
        while x < start + n:
            w = rng.randint(320, 540)
            if start + n - (x + w) < 120:
                w = start + n - x
            col = _jitter(rng.choice(tones), 7, rng)
            for dx in (0, n, -n):
                px0, py0, px1, py1 = x + dx, row * h, x + dx + w, (row + 1) * h
                draw.rectangle([px0, py0, px1, py1], fill=col, outline=INK, width=5)
                for _ in range(5):
                    gy = py0 + rng.randint(14, h - 14)
                    gx = px0 + rng.randint(12, max(20, w // 2))
                    draw.line([(gx, gy), (gx + rng.randint(60, 190), gy + rng.randint(-3, 3))],
                              fill=_jitter((70, 48, 32), 12, rng), width=3)
                for ny in (py0 + 26, py1 - 26):
                    draw.ellipse([px0 + 18, ny - 4, px0 + 26, ny + 4], fill=INK)
            x += w
    _mottle(image, rng, [(40, 34, 30), (68, 56, 46)], 40, (55, 130), 22, alpha=40)
    _grain(image, rng, 4000, 14)
    return image.filter(ImageFilter.GaussianBlur(0.5))


def timber():
    """Dark creosote-soaked heavy tunnel timber beams, 512x512."""
    rng = random.Random(19165)
    n = 512
    image = Image.new("RGBA", (n, n), (92, 62, 40, 255))
    draw = ImageDraw.Draw(image)
    for _ in range(360):
        x, y = rng.randrange(-80, n), rng.randrange(n)
        draw.line([(x, y), (x + rng.randint(60, 220), y + rng.randint(-3, 3))],
                  fill=_jitter((74, 48, 30), 24, rng), width=rng.randint(2, 6))
    for y in range(0, n, 128):
        draw.line([(0, y + 3), (n, y + 3)], fill=INK, width=5)
    return image.filter(ImageFilter.GaussianBlur(0.6))


def crate():
    """Weathered wooden waterworks staging crate face (no text), 512x512."""
    rng = random.Random(19166)
    n = 512
    image = Image.new("RGBA", (n, n), (138, 100, 62, 255))
    draw = ImageDraw.Draw(image)
    for y in range(44, n - 44, 84):
        col = _jitter((136, 98, 60), 10, rng)
        draw.rectangle([42, y, n - 42, min(n - 42, y + 80)], fill=col, outline=INK, width=4)
        for _ in range(16):
            gx, gy = rng.randint(50, n - 120), y + rng.randint(12, 66)
            draw.line([(gx, gy), (gx + rng.randint(36, 90), gy)], fill=(102, 70, 42, 255), width=2)
    draw.polygon([(44, n - 66), (n - 66, 44), (n - 44, 66), (66, n - 44)],
                 fill=(118, 82, 50, 255), outline=INK)
    draw.line([(44, n - 66), (n - 66, 44), (n - 44, 66), (66, n - 44), (44, n - 66)], fill=INK, width=5)
    for rect in ([0, 0, n, 44], [0, n - 44, n, n], [0, 0, 44, n], [n - 44, 0, n, n]):
        draw.rectangle(rect, fill=(124, 88, 54, 255), outline=INK, width=5)
    # Iron corner straps
    for sx in (18, n - 18):
        for sy in (18, n - 18):
            draw.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=INK)
    return image


def clay_heading():
    """Damp dark Lake Erie clay excavation heading wall, 1024x1024."""
    rng = random.Random(19167)
    n = 1024
    image = Image.new("RGBA", (n, n), (72, 64, 58, 255))
    _mottle(image, rng, [(52, 46, 42), (88, 78, 68), (58, 62, 70), (96, 82, 66)], 95, (50, 140), 26, alpha=70)
    draw = ImageDraw.Draw(image)
    # Layered damp clay strata ripples and pickaxe gouges
    for y in range(48, n, 76):
        pts = [(x, y + rng.randint(-12, 12)) for x in range(0, n + 64, 64)]
        draw.line(pts, fill=(44, 38, 36, 175), width=6)
        draw.line([(px, py + 5) for px, py in pts], fill=(104, 94, 84, 130), width=3)
    for _ in range(55):
        gx, gy = rng.randint(40, n - 40), rng.randint(40, n - 40)
        dx, dy = rng.randint(24, 65), rng.randint(-18, 22)
        draw.line([(gx, gy), (gx + dx, gy + dy)], fill=(34, 28, 26, 210), width=5)
        draw.line([(gx + 2, gy + 4), (gx + dx + 2, gy + dy + 4)], fill=(110, 100, 90, 120), width=2)
    _grain(image, rng, 5500, 16)
    return image


def clay_crack():
    """Jagged gas fissure crack in clay wall, 512x512 RGBA."""
    rng = random.Random(19168)
    n = 512
    image = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    spine = [(256, 38), (244, 118), (266, 206), (248, 304), (262, 396), (254, 474)]
    left_lip = [(x - w, y) for (x, y), w in zip(spine, (2, 7, 12, 10, 6, 2))]
    right_lip = [(x + w, y) for (x, y), w in zip(spine, (2, 7, 12, 10, 6, 2))]
    draw.polygon(left_lip + list(reversed(right_lip)), fill=(16, 12, 12, 255))
    draw.line(left_lip, fill=(44, 36, 32, 255), width=5)
    draw.line(right_lip, fill=(116, 102, 86, 235), width=4)
    for bx, by in spine[1:-1]:
        for side in (-1, 1):
            branch = [(bx, by), (bx + side * rng.randint(24, 52), by + rng.randint(-18, 22)),
                      (bx + side * rng.randint(54, 92), by + rng.randint(-26, 28))]
            draw.line(branch, fill=INK, width=5)
    return image


def water():
    """Moonlit dark rolling Lake Erie water surface, 1024x1024, seamlessly tileable."""
    rng = random.Random(19169)
    n = 1024
    image = Image.new("RGBA", (n, n), (16, 32, 58, 255))
    _mottle(image, rng, [(10, 22, 42), (26, 48, 82), (18, 36, 66)], 85, (60, 150), 24, alpha=65)
    draw = ImageDraw.Draw(image)
    for row in range(0, n, 32):
        pts = [(x, row + int(8 * math.sin(x * math.tau / 256 + row * 0.2))) for x in range(-32, n + 64, 32)]
        draw.line(pts, fill=(10, 20, 38, 210), width=6)
        if (row // 32) % 2 == 0:
            hi_pts = [(x, y - 4) for x, y in pts]
            draw.line(hi_pts, fill=(68, 102, 148, 145), width=3)
    for _ in range(180):
        wx, wy = rng.randrange(n), rng.randrange(n)
        wl = rng.randint(42, 130)
        for dx in (0, n, -n):
            draw.line([(wx + dx, wy), (wx + dx + wl, wy)], fill=(122, 162, 208, 115), width=3)
    return image


def moonbeam():
    """Shimmering moonlight reflection column on dark lake water, 512x1024 RGBA."""
    rng = random.Random(19170)
    w, h = 512, 1024
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    for y in range(24, h - 24, 18):
        spread = 38 + int(115 * (y / h))
        gdraw.ellipse([256 - spread, y - 10, 256 + spread, y + 10], fill=(168, 202, 240, 56))
    image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18)))
    draw = ImageDraw.Draw(image)
    for y in range(28, h - 28, 22):
        spread = 24 + int(100 * (y / h))
        for _ in range(2):
            sx = 256 + rng.randint(-spread, spread)
            hw = rng.randint(18, 52)
            draw.rounded_rectangle([sx - hw, y - 3, sx + hw, y + 3], radius=3, fill=(230, 242, 255, 205))
    return image


def crib():
    """1916 Cleveland Waterworks Intake Crib tower silhouette with glowing lanterns, 768x768 RGBA."""
    w, h = 768, 768
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    cx = w // 2
    base_y = h - 42

    # Heavy octagonal timber/stone caisson base resting on water
    draw.polygon([(cx - 255, base_y), (cx - 220, base_y - 120), (cx + 220, base_y - 120), (cx + 255, base_y)],
                 fill=(32, 34, 44, 255), outline=INK)
    draw.line([(cx - 255, base_y), (cx - 220, base_y - 120), (cx + 220, base_y - 120),
               (cx + 255, base_y), (cx - 255, base_y)], fill=INK, width=8)
    # Stone courses & vertical timber fenders
    for fx in range(cx - 200, cx + 201, 50):
        draw.line([(fx, base_y - 120), (fx, base_y)], fill=INK, width=6)
    draw.line([(cx - 235, base_y - 60), (cx + 235, base_y - 60)], fill=(54, 58, 72, 255), width=6)

    # Crib main deckhouse & timber/steel lattice superstructure
    draw.polygon([(cx - 175, base_y - 120), (cx - 155, base_y - 315),
                  (cx + 155, base_y - 315), (cx + 175, base_y - 120)],
                 fill=(40, 44, 56, 255), outline=INK)
    draw.line([(cx - 175, base_y - 120), (cx - 155, base_y - 315),
               (cx + 155, base_y - 315), (cx + 175, base_y - 120)], fill=INK, width=8)
    # Upper gallery roof & cupola watchhouse
    draw.polygon([(cx - 190, base_y - 315), (cx, base_y - 430), (cx + 190, base_y - 315)],
                 fill=(28, 32, 44, 255), outline=INK)
    draw.line([(cx - 190, base_y - 315), (cx, base_y - 430), (cx + 190, base_y - 315), (cx - 190, base_y - 315)],
              fill=INK, width=8)

    # Cupola beacon house & spire
    draw.rectangle([cx - 56, base_y - 505, cx + 56, base_y - 415], fill=(34, 38, 50, 255), outline=INK, width=7)
    draw.polygon([(cx - 72, base_y - 505), (cx, base_y - 585), (cx + 72, base_y - 505)],
                 fill=(24, 26, 36, 255), outline=INK)
    draw.line([(cx - 72, base_y - 505), (cx, base_y - 585), (cx + 72, base_y - 505), (cx - 72, base_y - 505)],
              fill=INK, width=7)
    draw.line([(cx, base_y - 585), (cx, base_y - 635)], fill=INK, width=8)

    # Warm glowing lantern windows & beacon glow
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    win_boxes = [
        (cx - 118, base_y - 265, cx - 64, base_y - 185),
        (cx - 27, base_y - 265, cx + 27, base_y - 185),
        (cx + 64, base_y - 265, cx + 118, base_y - 185),
        (cx - 34, base_y - 488, cx + 34, base_y - 432),
    ]
    for x0, y0, x1, y1 in win_boxes:
        gdraw.ellipse([x0 - 28, y0 - 28, x1 + 28, y1 + 28], fill=(255, 192, 82, 130))
    image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18)))
    draw = ImageDraw.Draw(image)
    for x0, y0, x1, y1 in win_boxes:
        draw.rectangle([x0, y0, x1, y1], fill=(255, 214, 114, 255), outline=INK, width=6)
        draw.line([((x0 + x1) // 2, y0), ((x0 + x1) // 2, y1)], fill=INK, width=4)
        draw.line([(x0, (y0 + y1) // 2), (x1, (y0 + y1) // 2)], fill=INK, width=4)

    # Waterline splash highlight along crib base
    draw.line([(cx - 268, base_y), (cx + 268, base_y)], fill=(142, 184, 228, 220), width=7)
    return image


def lakebed():
    """Geological cutaway cross-section beneath Lake Erie waterline, 1024x1024."""
    rng = random.Random(19171)
    n = 1024
    # Top 22% = deep indigo underwater layer; 22..32% = lakebed silt; 32..100% = layered dark clay/shale earth
    image = _gradient((n, n), [
        (0.00, (24, 58, 96, 232)),
        (0.20, (12, 32, 58, 244)),
        (0.23, (56, 52, 48, 255)),
        (0.32, (48, 42, 38, 255)),
        (0.65, (36, 30, 28, 255)),
        (1.00, (24, 20, 20, 255)),
    ])
    draw = ImageDraw.Draw(image)
    # Crisp wavy waterline rim at top
    wave_pts = [(x, 12 + int(6 * math.sin(x * math.tau / 170))) for x in range(0, n + 32, 32)]
    draw.line(wave_pts, fill=(138, 184, 230, 255), width=8)
    # Lakebed silt & clay strata lines
    for y_base, col in ((225, (74, 68, 58, 255)), (325, (56, 48, 42, 255)),
                        (480, (44, 38, 34, 255)), (660, (36, 30, 28, 255)), (840, (28, 24, 24, 255))):
        pts = [(x, y_base + rng.randint(-10, 10)) for x in range(0, n + 64, 64)]
        draw.line(pts, fill=INK, width=5)
        draw.line([(px, py + 4) for px, py in pts], fill=col, width=4)
    # Scattered small lakebed stones along silt horizon
    for _ in range(42):
        sx, sy = rng.randrange(n), rng.randint(215, 290)
        rx, ry = rng.randint(8, 18), rng.randint(5, 10)
        draw.ellipse([sx - rx, sy - ry, sx + rx, sy + ry], fill=(82, 74, 66, 255), outline=INK, width=3)
    return image.convert("RGB")


def sky(dawn=False):
    """Painted 1916 Lake Erie night or hopeful dawn sky, 1024x1024."""
    rng = random.Random(19172 if not dawn else 19173)
    n = 1024
    if dawn:
        image = _gradient((n, n), [
            (0.00, (36, 58, 98, 255)),
            (0.45, (86, 102, 136, 255)),
            (0.76, (186, 138, 118, 255)),
            (1.00, (238, 178, 112, 255)),
        ])
        cloud_cols = [(248, 198, 146), (222, 158, 134), (160, 158, 178)]
    else:
        image = _gradient((n, n), [
            (0.00, (8, 14, 30, 255)),
            (0.55, (14, 26, 52, 255)),
            (0.85, (24, 42, 76, 255)),
            (1.00, (34, 56, 92, 255)),
        ])
        cloud_cols = [(28, 46, 78), (40, 62, 98), (20, 34, 60)]
        draw = ImageDraw.Draw(image)
        for _ in range(85):
            sx, sy = rng.randrange(n), rng.randrange(int(n * 0.72))
            r = rng.choice((1, 1, 2))
            draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(220, 234, 255, rng.randint(120, 220)))
    _mottle(image, rng, cloud_cols, 36, (75, 180), 28, alpha=48)
    return image


def moon():
    """Soft glowing silver-cream moon with halo, 256x256 RGBA."""
    n = 256
    image = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    halo = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    hdraw = ImageDraw.Draw(halo)
    hdraw.ellipse([26, 26, n - 26, n - 26], fill=(190, 218, 255, 120))
    image.alpha_composite(halo.filter(ImageFilter.GaussianBlur(22)))
    draw = ImageDraw.Draw(image)
    draw.ellipse([66, 66, n - 66, n - 66], fill=(242, 246, 255, 255), outline=(186, 206, 232, 255), width=3)
    for cx, cy, r in ((108, 108, 12), (144, 134, 15), (118, 148, 8)):
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(216, 226, 242, 160))
    return image


def lantern_glow():
    """Warm golden-amber oil lantern glow halo, 256x256 RGBA."""
    mask = Image.new("L", (256, 256), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse([28, 28, 228, 228], fill=135)
    draw.ellipse([76, 76, 180, 180], fill=225)
    image = Image.new("RGBA", (256, 256), (255, 186, 78, 255))
    image.putalpha(mask.filter(ImageFilter.GaussianBlur(24)))
    return image


def air_band():
    """Crisp pale-blue ~30 cm clean-air floor zone band for cutaway Mechanism shots, 1024x256 RGBA."""
    w, h = 1024, 256
    image = _gradient((w, h), [
        (0.00, (148, 218, 255, 0)),
        (0.22, (142, 214, 255, 68)),
        (0.55, (124, 202, 255, 132)),
        (0.92, (112, 196, 255, 165)),
        (1.00, (142, 214, 255, 190)),
    ])
    draw = ImageDraw.Draw(image)
    # Crisp luminous top boundary line separating upper gas from clean floor air
    draw.line([(0, 48), (w, 48)], fill=(182, 232, 255, 165), width=4)
    return image.filter(ImageFilter.GaussianBlur(1.5))


def shadow():
    """Soft floor contact shadow ellipse, 256x256 RGBA."""
    mask = Image.new("L", (256, 256), 0)
    ImageDraw.Draw(mask).ellipse([36, 36, 220, 220], fill=175)
    image = Image.new("RGBA", mask.size, (16, 14, 18, 255))
    image.putalpha(mask.filter(ImageFilter.GaussianBlur(24)))
    return image


def draw(folder):
    pictures = {
        "brick": brick(scorched=False),
        "brick_scorch": brick(scorched=True),
        "floor": tunnel_floor(),
        "boardwalk": boardwalk(),
        "timber": timber(),
        "crate": crate(),
        "clay": clay_heading(),
        "clay_crack": clay_crack(),
        "water": water(),
        "moonbeam": moonbeam(),
        "crib": crib(),
        "lakebed": lakebed(),
        "sky_night": sky(dawn=False),
        "sky_dawn": sky(dawn=True),
        "moon": moon(),
        "lantern_glow": lantern_glow(),
        "air_band": air_band(),
        "shadow": shadow(),
    }
    for name, picture in pictures.items():
        picture.save(folder / f"tunnel_lake_erie_{name}.png")
