"""Drawings for otto_workshop: plank floor, plastered wall with timber, window, window light, rug,
wall chart, the drawing sheet in three states, and a contact shadow."""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

INK = (36, 26, 24, 255)


def _jitter(color, amount, rng):
    d = rng.randint(-amount, amount)
    return tuple(max(0, min(255, v + d)) for v in color[:3]) + (255,)


def _grain(image, rng, count, amount, size=(1, 3)):
    draw = ImageDraw.Draw(image)
    for _ in range(count):
        x, y = rng.randrange(image.width), rng.randrange(image.height)
        base = image.getpixel((x, y))
        r = rng.randint(*size)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=_jitter(base, amount, rng))


def floor():
    """Worn planks running left to right, 2 m square; tiles in both directions."""
    rng = random.Random(61)
    image = Image.new("RGBA", (1024, 1024), (122, 84, 52, 255))
    draw = ImageDraw.Draw(image)
    rows = 8
    height = 1024 // rows
    for row in range(rows):
        x = -rng.randint(0, 300)
        while x < 1024:
            width = rng.randint(380, 620)
            tone = _jitter(rng.choice([(150, 104, 62), (134, 92, 56), (160, 114, 70), (122, 84, 52)]), 6, rng)
            for shift in (0, 1024, -1024):
                draw.rectangle([x + shift, row * height, x + shift + width, row * height + height], fill=tone,
                               outline=INK, width=5)
                for _ in range(5):
                    gy = row * height + rng.randint(14, height - 14)
                    gx = x + shift + rng.randint(8, width // 2)
                    draw.line([(gx, gy), (gx + rng.randint(60, 220), gy + rng.randint(-3, 3))],
                              fill=_jitter((112, 76, 46), 14, rng), width=3)
                nx, ny = x + shift + rng.randint(30, width - 30), row * height + rng.randint(30, height - 30)
                draw.ellipse([nx - 9, ny - 6, nx + 9, ny + 6], outline=(96, 62, 38, 255), width=3)
            x += width
    _grain(image, rng, 8000, 18)
    # A broad worn path of lighter wood.
    return image.filter(ImageFilter.GaussianBlur(0.6))


def wall():
    """Plaster between dark timbers, 2 m wide and 2 m tall; tiles sideways."""
    rng = random.Random(62)
    image = Image.new("RGBA", (1024, 1024), (222, 200, 160, 255))
    patches = Image.new("RGBA", image.size, (0, 0, 0, 0))
    pdraw = ImageDraw.Draw(patches)
    for _ in range(90):
        x, y, r = rng.randrange(1024), rng.randrange(1024), rng.randint(40, 120)
        color = rng.choice([(200, 176, 134), (232, 212, 174), (210, 186, 140), (190, 164, 122)])
        for dx in (-1024, 0, 1024):
            pdraw.ellipse([x + dx - r, y - r * 0.8, x + dx + r, y + r * 0.8], fill=color + (20,))
    image.alpha_composite(patches.filter(ImageFilter.GaussianBlur(40)))
    _grain(image, rng, 900, 3, (2, 5))
    draw = ImageDraw.Draw(image)
    beam = (96, 62, 42, 255)
    for x in (0, 1008):
        draw.rectangle([x - 6, 0, x + 22, 1024], fill=beam, outline=INK, width=6)
    for y in (0, 1000):
        draw.rectangle([0, y - 6, 1024, y + 24], fill=beam, outline=INK, width=6)
    # Cracks in the plaster and the odd stain.
    for _ in range(5):
        x, y = rng.randint(80, 940), rng.randint(80, 940)
        pts = [(x, y)]
        for _ in range(5):
            x += rng.randint(-26, 26)
            y += rng.randint(10, 40)
            pts.append((x, y))
        draw.line(pts, fill=(176, 150, 118, 255), width=3)
    return image


def wood():
    rng = random.Random(63)
    image = Image.new("RGBA", (512, 512), (150, 104, 62, 255))
    draw = ImageDraw.Draw(image)
    for _ in range(360):
        x, y = rng.randrange(-80, 512), rng.randrange(512)
        draw.line([(x, y), (x + rng.randint(60, 240), y + rng.randint(-4, 4))],
                  fill=_jitter((144, 98, 56), 34, rng), width=rng.randint(2, 6))
    for y in range(0, 512, 128):
        draw.line([(0, y + 3), (512, y + 3)], fill=INK, width=5)
    return image.filter(ImageFilter.GaussianBlur(0.7))


def window():
    """A tall window with leaded panes and an open sky behind; 400 x 560, outer corners rounded."""
    image = Image.new("RGBA", (400, 560), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle([0, 0, 399, 559], radius=34, fill=INK)
    draw.rounded_rectangle([14, 14, 385, 545], radius=24, fill=(104, 70, 44, 255))
    sky = Image.new("RGBA", (340, 500))
    sdraw = ImageDraw.Draw(sky)
    for y in range(500):
        t = y / 499
        sdraw.line([(0, y), (340, y)], fill=(int(150 + 90 * t), int(200 + 40 * t), int(244 - 10 * t), 255))
    sdraw.ellipse([180, 150, 330, 230], fill=(255, 255, 255, 235))
    sdraw.ellipse([60, 260, 200, 330], fill=(255, 255, 255, 220))
    image.paste(sky, (30, 30))
    for x in (30 + 113, 30 + 227):
        draw.line([(x, 30), (x, 530)], fill=INK, width=10)
    for y in (30 + 125, 30 + 250, 30 + 375):
        draw.line([(30, y), (370, y)], fill=INK, width=10)
    draw.rounded_rectangle([29, 29, 371, 531], radius=4, outline=INK, width=8)
    return image


def light():
    """A soft slanted shaft of warm light from the window, 256 x 512."""
    mask = Image.new("L", (256, 512), 0)
    draw = ImageDraw.Draw(mask)
    draw.polygon([(40, 0), (216, 0), (256, 512), (0, 512)], fill=120)
    mask = mask.filter(ImageFilter.GaussianBlur(26))
    image = Image.new("RGBA", mask.size, (255, 232, 168, 255))
    image.putalpha(mask)
    return image


def rug():
    """A woven rug, 4:3, red with a pattern of diamonds."""
    image = Image.new("RGBA", (640, 480), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle([0, 0, 639, 479], radius=14, fill=INK)
    draw.rounded_rectangle([10, 10, 629, 469], radius=8, fill=(150, 96, 78, 255))
    draw.rounded_rectangle([44, 44, 595, 435], radius=6, outline=(214, 184, 122, 255), width=10)
    for i in range(5):
        cx = 120 + i * 100
        draw.polygon([(cx, 140), (cx + 54, 240), (cx, 340), (cx - 54, 240)], fill=(204, 168, 104, 255), outline=INK)
        draw.polygon([(cx, 180), (cx + 26, 240), (cx, 300), (cx - 26, 240)], fill=(92, 104, 128, 255))
    for x in range(14, 630, 22):
        draw.line([(x, 0), (x, 10)], fill=(236, 220, 184, 255), width=4)
        draw.line([(x, 469), (x, 479)], fill=(236, 220, 184, 255), width=4)
    return image


def chart():
    """A parchment wall chart with a ringed diagram of the sky, 3:4."""
    image = Image.new("RGBA", (480, 640), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle([0, 0, 479, 639], radius=18, fill=INK)
    draw.rounded_rectangle([8, 8, 471, 631], radius=12, fill=(236, 218, 172, 255))
    cx, cy = 240, 270
    for r, w in ((180, 7), (136, 6), (92, 6), (50, 6)):
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(92, 60, 44, 255), width=w)
    for k in range(12):
        a = k * math.pi / 6
        draw.line([(cx, cy), (cx + 180 * math.cos(a), cy + 180 * math.sin(a))], fill=(120, 84, 60, 255), width=3)
    draw.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=(224, 170, 70, 255), outline=INK, width=5)
    for x in (80, 160, 240, 320, 400):
        draw.line([(x, 520), (x + 20, 520)], fill=(120, 84, 60, 255), width=5)
    for x in (110, 210, 290):
        draw.line([(x, 560), (x + 60, 560)], fill=(120, 84, 60, 255), width=5)
    return image


def sheet(state):
    """The drawing sheet, 4:3: paper, then a circle drawn with a compass, then the circle split."""
    image = Image.new("RGBA", (640, 480), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle([0, 0, 639, 479], radius=10, fill=INK)
    draw.rounded_rectangle([7, 7, 632, 472], radius=6, fill=(244, 232, 200, 255))
    draw.rectangle([22, 22, 617, 457], outline=(190, 168, 128, 255), width=3)
    cx, cy, r = 320, 240, 150
    if state.startswith("arc_"):
        sweep = 90 * int(state[4:])
        draw.arc([cx - r - 5, cy - r - 5, cx + r + 5, cy + r + 5], -sweep, 0, fill=INK, width=10)  # from the right, round to the away side
    if state in ("circle", "split"):
        draw.ellipse([cx - r - 5, cy - r - 5, cx + r + 5, cy + r + 5], outline=INK, width=10)
        draw.ellipse([cx - r + 2, cy - r + 2, cx + r - 2, cy + r - 2], outline=(244, 232, 200, 255), width=2)
    if state == "split":
        draw.line([(cx, cy - r - 24), (cx, cy + r + 24)], fill=INK, width=10)
        # Each half tinted, so that two halves read at a glance.
        left = Image.new("RGBA", image.size, (0, 0, 0, 0))
        ldraw = ImageDraw.Draw(left)
        ldraw.pieslice([cx - r + 6, cy - r + 6, cx + r - 6, cy + r - 6], 90, 270, fill=(226, 150, 92, 150))
        ldraw.pieslice([cx - r + 6, cy - r + 6, cx + r - 6, cy + r - 6], 270, 450, fill=(240, 176, 110, 110))
        image.alpha_composite(left)
        draw = ImageDraw.Draw(image)
        draw.line([(cx, cy - r - 24), (cx, cy + r + 24)], fill=INK, width=10)
    # Measuring marks along the edge.
    for x in range(40, 600, 28):
        draw.line([(x, 440), (x, 452 if (x // 28) % 2 else 446)], fill=(120, 96, 66, 255), width=3)
    return image


def glint():
    """A long soft highlight for glass, 64 x 256."""
    mask = Image.new("L", (64, 256), 0)
    ImageDraw.Draw(mask).rounded_rectangle([20, 20, 44, 200], radius=12, fill=210)
    image = Image.new("RGBA", mask.size, (255, 255, 255, 255))
    image.putalpha(mask.filter(ImageFilter.GaussianBlur(3)))
    return image


def shadow():
    mask = Image.new("L", (256, 256), 0)
    ImageDraw.Draw(mask).ellipse([34, 34, 222, 222], fill=170)
    image = Image.new("RGBA", mask.size, (30, 18, 10, 255))
    image.putalpha(mask.filter(ImageFilter.GaussianBlur(26)))
    return image


def draw(folder):
    pictures = {"floor": floor(), "wall": wall(), "wood": wood(), "window": window(), "light": light(),
                "rug": rug(), "chart": chart(), "shadow": shadow(), "sheet_blank": sheet("blank"),
                "sheet_circle": sheet("circle"), "sheet_split": sheet("split"), "glint": glint(),
                "sheet_arc_1": sheet("arc_1"), "sheet_arc_2": sheet("arc_2"), "sheet_arc_3": sheet("arc_3")}
    for name, picture in pictures.items():
        picture.save(folder / f"otto_workshop_{name}.png")
