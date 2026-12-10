"""Drawings for derwent_water: sky, three ridges of wooded fells, reed clumps and a pebble shore tile.

Same flat ink-outlined hand-drawn style as the other sets. Ridges and reeds have a transparent
background; the sky and the pebbles are opaque.
"""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

INK = (36, 40, 48, 255)


def _jitter(color, amount, rng):
    d = rng.randint(-amount, amount)
    return tuple(max(0, min(255, v + d)) for v in color[:3]) + (255,)


def sky():
    """2048 x 1024: pale blue at the top down to a warm haze at the horizon, with flat inked clouds."""
    rng = random.Random(3)
    image = Image.new("RGBA", (2048, 1024), (0, 0, 0, 255))
    draw = ImageDraw.Draw(image)
    top, bottom = (126, 176, 214), (232, 226, 206)
    for y in range(1024):
        u = (y / 1023) ** 1.6
        draw.line([(0, y), (2048, y)], fill=tuple(round(top[i] + (bottom[i] - top[i]) * u) for i in range(3)) + (255,))
    for _ in range(9):
        cx, cy, size = rng.randint(100, 1950), rng.randint(520, 900), rng.randint(110, 230)
        blobs = [(cx + rng.randint(-size, size), cy + rng.randint(-size // 5, size // 6), rng.randint(size // 3, size // 2))
                 for _ in range(6)]
        for grow, color in ((9, (150, 164, 184, 255)), (0, (250, 250, 248, 255))):
            for x, y, r in blobs:
                draw.ellipse([x - r - grow, y - r // 2 - grow, x + r + grow, y + r // 2 + grow], fill=color)
        for x, y, r in blobs:
            draw.ellipse([x - r + 10, y + 4, x + r - 10, y + r // 2 - 4], fill=(222, 226, 234, 255))
    return image


def fell(index):
    """2048 x 512 ridge: bluer and paler the further it is, trees in rows, ink along the skyline."""
    rng = random.Random(40 + index)
    palettes = [((112, 142, 168), (90, 118, 146)), ((86, 124, 118), (62, 98, 96)), ((60, 100, 70), (40, 76, 56))]
    body, tree = palettes[index]
    w, h = 2048, 512
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    phase = [rng.random() * 6 for _ in range(4)]
    base = 250 + index * 40

    def edge(x):
        return base - 90 * (0.5 + 0.5 * math.sin(x / 210 + phase[0])) - 50 * math.sin(x / 90 + phase[1]) \
            - 22 * math.sin(x / 41 + phase[2]) - 10 * math.sin(x / 17 + phase[3]) - 60 + index * 25

    top = [(x, edge(x)) for x in range(0, w + 1, 8)]
    draw.polygon(top + [(w, h), (0, h)], fill=body + (255,))
    # Trees in rows that get bigger and darker down the slope.
    for row in range(5 + index * 2):
        for _ in range(110):
            x = rng.randrange(w)
            y = edge(x) + 14 + row * (18 + index * 8) + rng.randint(-6, 6)
            r = rng.randint(8 + index * 3, 15 + index * 6)
            shade = _jitter(tuple(int(v * (0.92 - 0.04 * row)) for v in tree), 10, rng)
            draw.ellipse([x - r - 3, y - r - 3, x + r + 3, y + r + 3], fill=INK if index == 2 else shade)
            draw.ellipse([x - r, y - r, x + r, y + r], fill=shade)
            draw.ellipse([x - r * 0.5 + 3, y - r * 0.9, x + r * 0.4 + 3, y - r * 0.15],
                         fill=_jitter(tuple(min(255, v + 36) for v in tree), 8, rng))
    draw.line(top, fill=INK, width=7 - index, joint="curve")
    # Pale mist across the foot, so each ridge sits back from the next.
    haze = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(haze).rectangle([0, 370, w, h], fill=(214, 222, 228, 120 - index * 25))
    haze = haze.filter(ImageFilter.GaussianBlur(14))
    haze.putalpha(Image.composite(haze.getchannel("A"), Image.new("L", (w, h), 0), image.getchannel("A")))
    return Image.alpha_composite(image, haze)


def reeds(seed):
    """512 x 512 clump of reeds with brown heads, a dark outline and a pale edge."""
    rng = random.Random(seed)
    image = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    blades = []
    for _ in range(26):
        x0 = 256 + rng.randint(-120, 120)
        lean = rng.uniform(-0.28, 0.28) * (1 + abs(x0 - 256) / 110)
        tall = rng.randint(250, 480) * (1 - abs(x0 - 256) / 420)
        curve = rng.uniform(-40, 40)
        pts = [(x0 + lean * tall * u + curve * u * u, 504 - tall * u) for u in [i / 10 for i in range(11)]]
        blades.append((pts, rng.randint(12, 20), rng.random() < 0.3))
    blades.sort(key=lambda b: b[0][-1][1], reverse=True)
    for pts, width, headed in blades:
        for grow, color in ((7, INK), (0, _jitter((96, 138, 62), 18, rng))):
            for i in range(len(pts) - 1):
                wide = width * (1 - i / 11) + 3
                draw.line([pts[i], pts[i + 1]], fill=color, width=int(wide + grow))
        draw.line([(p[0] - 3, p[1]) for p in pts[:8]], fill=(176, 206, 104, 255), width=3)
        if headed:
            hx, hy = pts[-1]
            draw.ellipse([hx - 17, hy - 8, hx + 17, hy + 70], fill=INK)
            draw.ellipse([hx - 11, hy - 1, hx + 11, hy + 63], fill=(124, 82, 52, 255))
            draw.ellipse([hx - 6, hy + 6, hx - 1, hy + 40], fill=(168, 122, 82, 255))
    return image


def pebbles():
    """512 x 512, tiles in both directions: wet grey and brown stones with ink round each."""
    rng = random.Random(8)
    image = Image.new("RGBA", (512, 512), (84, 82, 80, 255))
    draw = ImageDraw.Draw(image)
    colors = [(176, 168, 154), (150, 146, 140), (194, 178, 150), (128, 124, 122), (166, 150, 128), (112, 118, 124)]
    for _ in range(170):
        x, y = rng.randrange(512), rng.randrange(512)
        rx, ry = rng.randint(16, 36), rng.randint(12, 26)
        color = _jitter(rng.choice(colors), 8, rng)
        for dx in (-512, 0, 512):
            for dy in (-512, 0, 512):
                box = [x + dx - rx, y + dy - ry, x + dx + rx, y + dy + ry]
                draw.ellipse(box, fill=color, outline=INK, width=3)
                draw.ellipse([box[0] + 6, box[1] + 4, box[0] + rx, box[1] + ry * 0.8], fill=tuple(min(255, v + 26) for v in color[:3]) + (255,))
    return image


def draw(folder):
    sky().save(folder / "derwent_water_sky.png")
    for i in range(3):
        fell(i).save(folder / f"derwent_water_fell_{i}.png")
        reeds(11 + i).save(folder / f"derwent_water_reeds_{i}.png")
    pebbles().save(folder / "derwent_water_pebbles.png")
