"""Drawings for study_room: panelled wall with olive plaster above, dark plank floor, walnut wood, a sash window and a
tall arched window with a pale sky, a dark red velvet curtain, a patch of window light, a hanging printed sheet, a type
case, a carved lectern panel and a contact shadow. Bold ink outlines, in the style of otto_workshop.
"""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

INK = (34, 24, 26, 255)


def _jitter(color, amount, rng):
    d = rng.randint(-amount, amount)
    return tuple(max(0, min(255, v + d)) for v in color[:3]) + (255,)


def wall():
    """1024 x 1024, 2 m square, tiles sideways: dark walnut panelling to the chair rail, olive plaster above
    with a lattice, a moulding at the top."""
    rng = random.Random(71)
    image = Image.new("RGBA", (1024, 1024), (126, 134, 86, 255))
    draw = ImageDraw.Draw(image)
    for _ in range(70):  # plaster patches
        x, y, r = rng.randrange(1024), rng.randrange(0, 560), rng.randint(40, 110)
        color = rng.choice([(116, 124, 78), (138, 146, 96), (122, 130, 84)])
        for dx in (-1024, 0, 1024):
            draw.ellipse([x + dx - r, y - r * 0.7, x + dx + r, y + r * 0.7], fill=color)
    for gx in range(-1, 9):  # a diamond lattice
        for gy in range(0, 5):
            cx, cy = gx * 128 + (64 if gy % 2 else 0), gy * 120 + 40
            draw.polygon([(cx, cy - 46), (cx + 34, cy), (cx, cy + 46), (cx - 34, cy)], outline=(94, 102, 62, 255), width=4)
    # The panelling below: tall panels between stiles, with a raised moulding inside each.
    draw.rectangle([0, 580, 1024, 1024], fill=(92, 58, 40, 255))
    for x in range(0, 1024, 256):
        draw.rectangle([x + 14, 620, x + 242, 990], fill=(112, 72, 48, 255), outline=INK, width=6)
        draw.rectangle([x + 40, 646, x + 216, 964], fill=(100, 64, 44, 255), outline=(60, 38, 28, 255), width=5)
        draw.line([(x + 40, 646), (x + 216, 646)], fill=(150, 104, 72, 255), width=5)
        draw.line([(x + 40, 646), (x + 40, 964)], fill=(150, 104, 72, 255), width=5)
    draw.rectangle([0, 560, 1024, 604], fill=(132, 88, 58, 255), outline=INK, width=6)  # the chair rail
    draw.line([(0, 566), (1024, 566)], fill=(176, 128, 92, 255), width=5)
    draw.rectangle([0, 0, 1024, 40], fill=(214, 198, 160, 255), outline=INK, width=6)  # the cornice
    return image


def floor():
    """1024 x 1024, 2 m square, tiles both ways: dark worn planks."""
    rng = random.Random(72)
    image = Image.new("RGBA", (1024, 1024), (84, 56, 40, 255))
    draw = ImageDraw.Draw(image)
    rows = 6
    h = 1024 // rows + 1
    for row in range(rows):
        x = -rng.randint(0, 300)
        while x < 1024:
            width = rng.randint(380, 640)
            tone = _jitter(rng.choice([(104, 70, 48), (92, 62, 44), (116, 80, 54), (84, 56, 40)]), 6, rng)
            for shift in (0, 1024, -1024):
                draw.rectangle([x + shift, row * h, x + shift + width, row * h + h], fill=tone, outline=INK, width=6)
                for _ in range(4):
                    gy = row * h + rng.randint(16, h - 16)
                    gx = x + shift + rng.randint(8, width // 2)
                    draw.line([(gx, gy), (gx + rng.randint(60, 220), gy + rng.randint(-3, 3))],
                              fill=_jitter((72, 46, 32), 10, rng), width=3)
            x += width
    return image.filter(ImageFilter.GaussianBlur(0.6))


def wood():
    """512 x 512 walnut with long grain lines, tiles both ways."""
    rng = random.Random(73)
    image = Image.new("RGBA", (512, 512), (126, 84, 54, 255))
    draw = ImageDraw.Draw(image)
    for _ in range(300):
        x, y = rng.randrange(-80, 512), rng.randrange(512)
        draw.line([(x, y), (x + rng.randint(60, 240), y + rng.randint(-4, 4))], fill=_jitter((116, 76, 48), 30, rng),
                  width=rng.randint(2, 6))
    for y in range(0, 512, 170):
        draw.line([(0, y + 3), (512, y + 3)], fill=INK, width=5)
    return image.filter(ImageFilter.GaussianBlur(0.7))


def _panes(draw, x0, y0, x1, y1, cols, rows, sky_top, sky_bottom):
    for r in range(rows):
        for k in range(cols):
            px0 = x0 + (x1 - x0) * k / cols + 8
            px1 = x0 + (x1 - x0) * (k + 1) / cols - 8
            py0 = y0 + (y1 - y0) * r / rows + 8
            py1 = y0 + (y1 - y0) * (r + 1) / rows - 8
            u = (r + 0.5) / rows
            tone = tuple(round(sky_top[i] + (sky_bottom[i] - sky_top[i]) * u) for i in range(3)) + (255,)
            draw.rectangle([px0, py0, px1, py1], fill=tone, outline=INK, width=4)
            draw.line([(px0 + 14, py1 - 20), (px0 + 50, py1 - 52)], fill=(255, 255, 255, 190), width=7)


def window():
    """512 x 768: a sash window, white frame, 2 x 3 panes of pale sky."""
    image = Image.new("RGBA", (512, 768), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rectangle([0, 0, 511, 767], fill=INK)
    draw.rectangle([14, 14, 497, 753], fill=(244, 240, 228, 255))
    _panes(draw, 24, 24, 487, 743, 2, 3, (176, 208, 236), (240, 236, 214))
    draw.rectangle([22, 22, 489, 745], outline=INK, width=6)
    return image


def window_tall():
    """512 x 1024: a tall round-headed window with a stone surround and 3 x 5 panes."""
    image = Image.new("RGBA", (512, 1024), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rectangle([0, 256, 511, 1023], fill=INK)
    draw.pieslice([0, 0, 511, 512], 180, 360, fill=INK)
    draw.rectangle([16, 256, 495, 1007], fill=(226, 214, 190, 255))
    draw.pieslice([16, 16, 495, 496], 180, 360, fill=(226, 214, 190, 255))
    draw.rectangle([46, 256, 465, 980], fill=(236, 232, 214, 255), outline=INK, width=5)
    draw.pieslice([46, 46, 465, 466], 180, 360, fill=(236, 232, 214, 255), outline=INK, width=5)
    sky = Image.new("RGBA", (512, 1024), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(sky)
    _panes(sdraw, 58, 150, 454, 970, 3, 5, (186, 214, 240), (244, 238, 214))
    sdraw.pieslice([58, 52, 454, 452], 180, 360, fill=(186, 214, 240, 255), outline=INK, width=4)
    sdraw.line([(256, 52), (256, 252)], fill=INK, width=6)
    image.alpha_composite(sky)
    return image


def curtain():
    """512 x 1024: a dark red velvet drape in deep folds, a gold fringe at the foot."""
    rng = random.Random(74)
    image = Image.new("RGBA", (512, 1024), (110, 24, 34, 255))
    draw = ImageDraw.Draw(image)
    for i in range(8):
        x0 = i * 64
        draw.polygon([(x0, 0), (x0 + 36 + rng.randint(-6, 6), 0), (x0 + 30, 1024), (x0 - 8, 1024)], fill=(138, 34, 44, 255))
        draw.polygon([(x0 + 36, 0), (x0 + 64, 0), (x0 + 64, 1024), (x0 + 30, 1024)], fill=(72, 14, 24, 255))
        draw.line([(x0 + 36, 0), (x0 + 30, 1024)], fill=INK, width=6)
        draw.line([(x0 + 8, 20), (x0 + 2, 1000)], fill=(190, 76, 74, 255), width=5)
    draw.rectangle([0, 0, 511, 28], fill=(200, 160, 60, 255), outline=INK, width=6)
    draw.rectangle([0, 980, 511, 1023], fill=(212, 170, 66, 255), outline=INK, width=6)
    for x in range(8, 512, 24):
        draw.line([(x, 990), (x, 1022)], fill=INK, width=3)
    return image


def light():
    """256 x 512 pale warm trapezoid of window light, soft at the edges, for the floor."""
    image = Image.new("RGBA", (256, 512), (0, 0, 0, 0))
    ImageDraw.Draw(image).polygon([(60, 20), (200, 20), (240, 490), (16, 490)], fill=(255, 238, 190, 120))
    return image.filter(ImageFilter.GaussianBlur(14))


def sheet():
    """256 x 340: a freshly printed sheet hung to dry, dark type lines, thick title, ink-edged."""
    rng = random.Random(75)
    image = Image.new("RGBA", (256, 340), INK)
    draw = ImageDraw.Draw(image)
    draw.rectangle([8, 8, 247, 331], fill=(248, 240, 216, 255))
    draw.rectangle([30, 30, 226, 44], fill=(34, 28, 32, 255))
    for x in range(40, 200, 34):
        draw.rectangle([x, 56, x + rng.randint(18, 28), 82], fill=(34, 28, 32, 255))
    y = 104
    while y < 300:
        x = 30
        while x < 220:
            run = min(rng.randint(8, 26), 226 - x)
            draw.rectangle([x, y, x + run, y + 7], fill=(34, 28, 32, 255))
            x += run + rng.randint(5, 9)
        y += 17
    return image


def case():
    """512 x 340: a type case, a tray of many small dark compartments, inked wood frame."""
    image = Image.new("RGBA", (512, 340), INK)
    draw = ImageDraw.Draw(image)
    draw.rectangle([10, 10, 501, 329], fill=(128, 86, 56, 255))
    for r in range(5):
        for k in range(12):
            x0, y0 = 24 + k * 39.5, 24 + r * 60
            draw.rectangle([x0, y0, x0 + 33, y0 + 52], fill=(54, 38, 30, 255), outline=INK, width=3)
            draw.rectangle([x0 + 6, y0 + 18, x0 + 26, y0 + 40], fill=(112, 112, 124, 255))
    return image


def panel():
    """256 x 256: a carved crest on a lectern's front: a shield with a star in a laurel, on dark wood."""
    image = Image.new("RGBA", (256, 256), (84, 52, 36, 255))
    draw = ImageDraw.Draw(image)
    draw.rectangle([6, 6, 249, 249], outline=INK, width=6)
    draw.polygon([(60, 50), (196, 50), (196, 140), (128, 216), (60, 140)], fill=(210, 172, 70, 255), outline=INK, width=7)
    pts = []
    for i in range(10):
        r = 44 if i % 2 == 0 else 18
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((128 + r * math.cos(a), 122 + r * math.sin(a)))
    draw.polygon(pts, fill=(84, 52, 36, 255), outline=INK, width=4)
    return image


def shadow():
    mask = Image.new("L", (256, 256), 0)
    ImageDraw.Draw(mask).ellipse([36, 56, 220, 200], fill=190)
    image = Image.new("RGBA", mask.size, (22, 14, 10, 255))
    image.putalpha(mask.filter(ImageFilter.GaussianBlur(22)))
    return image


def draw(folder):
    for name, make in (("wall", wall), ("floor", floor), ("wood", wood), ("window", window), ("window_tall", window_tall),
                       ("curtain", curtain), ("light", light), ("sheet", sheet), ("case", case), ("panel", panel),
                       ("shadow", shadow)):
        make().save(folder / f"study_room_{name}.png")
