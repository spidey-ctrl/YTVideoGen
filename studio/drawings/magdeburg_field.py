"""Drawings for magdeburg_field: ground, stonework, roof tiles, house fronts, timber, trees, hills,
the town flag and dust."""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

INK = (36, 26, 24, 255)


def _jitter(color, amount, rng):
    d = rng.randint(-amount, amount)
    return tuple(max(0, min(255, v + d)) for v in color) + (255,)


def _grain(image, rng, count, amount, size=(1, 3)):
    draw = ImageDraw.Draw(image)
    for _ in range(count):
        x, y = rng.randrange(image.width), rng.randrange(image.height)
        base = image.getpixel((x, y))
        r = rng.randint(*size)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=_jitter(base[:3], amount, rng))


def stone():
    """Tiles seamlessly sideways and upward: 2 m of coursed stone."""
    rng = random.Random(21)
    image = Image.new("RGBA", (512, 512), (84, 74, 70, 255))
    draw = ImageDraw.Draw(image)
    colors = [(176, 158, 138), (160, 142, 126), (190, 170, 146), (148, 134, 122), (170, 146, 122)]
    rows, height = 8, 64
    for row in range(rows):
        x = -rng.randint(0, 90)
        first = None
        start = x
        while x < start + 512:
            width = rng.randint(80, 150)
            if start + 512 - (x + width) < 60:
                width = start + 512 - x
            color = _jitter(rng.choice(colors), 8, rng)
            for shift in (0, 512, -512):
                a, b, top = x + shift + 4, x + shift + width - 4, row * height + 4
                draw.rounded_rectangle([a, top, b, top + height - 8], radius=9, fill=color, outline=INK, width=3)
                draw.line([(a + 8, top + 6), (b - 10, top + 6)], fill=_jitter((212, 196, 170), 6, rng), width=4)
            x += width
            first = first or width
    _grain(image, rng, 5200, 22)
    return image


def roof():
    """Overlapping rounded tiles, 1.5 m square."""
    rng = random.Random(5)
    image = Image.new("RGBA", (512, 512), (110, 36, 28, 255))
    draw = ImageDraw.Draw(image)
    for row in range(9, -2, -1):
        y = row * 56
        for i in range(-1, 11):
            x = i * 52 + (row % 2) * 26
            color = _jitter(rng.choice([(180, 66, 44), (196, 80, 50), (162, 56, 42), (204, 96, 58)]), 8, rng)
            draw.rounded_rectangle([x, y - 40, x + 50, y + 52], radius=24, fill=color, outline=(74, 22, 20, 255),
                                   width=4)
            draw.line([(x + 14, y + 6), (x + 14, y + 38)], fill=(230, 132, 84, 255), width=4)
    return image


def house(seed):
    """A timber-framed house front, 512x640, windows lit from inside here and there."""
    rng = random.Random(seed)
    plaster = [(232, 214, 176), (224, 184, 138), (214, 222, 206)][seed % 3]
    image = Image.new("RGBA", (512, 640), plaster + (255,))
    _grain(image, rng, 2600, 14, (2, 7))
    draw = ImageDraw.Draw(image)
    beam = (96, 58, 40, 255)

    def timber(a, b, width=22):
        draw.line([a, b], fill=INK, width=width + 7)
        draw.line([a, b], fill=beam, width=width)

    for y in (8, 214, 424, 632):
        timber((0, y), (512, y), 26)
    for x in (10, 134, 256, 378, 502):
        timber((x, 0), (x, 640), 20)
    for y in (214, 424):
        timber((14, y + 200), (130, y + 16), 15)
        timber((382, y + 16), (498, y + 200), 15)
    for row, y in enumerate((52, 260, 470)):
        for x in (160, 282):
            lit = rng.random() < 0.28
            draw.rectangle([x, y, x + 70, y + 110], fill=(250, 196, 104, 255) if lit else (52, 66, 92, 255),
                           outline=INK, width=7)
            draw.line([(x + 35, y), (x + 35, y + 110)], fill=INK, width=6)
            draw.line([(x, y + 52), (x + 70, y + 52)], fill=INK, width=6)
            draw.rectangle([x - 8, y + 108, x + 78, y + 122], fill=beam, outline=INK, width=4)
    return image


def timber_wood():
    rng = random.Random(9)
    image = Image.new("RGBA", (512, 512), (146, 98, 58, 255))
    draw = ImageDraw.Draw(image)
    for _ in range(420):
        x, y = rng.randrange(-60, 512), rng.randrange(512)
        draw.line([(x, y), (x + rng.randint(50, 220), y + rng.randint(-4, 4))],
                  fill=_jitter((140, 90, 50), 38, rng), width=rng.randint(2, 6))
    for y in range(0, 512, 128):
        draw.line([(0, y + 3), (512, y + 3)], fill=INK, width=6)
    return image.filter(ImageFilter.GaussianBlur(0.7))


def ground():
    """Trodden earth with pebbles and straw, 4 m square; patches wrap round the edges."""
    rng = random.Random(33)
    image = Image.new("RGBA", (1024, 1024), (156, 118, 74, 255))

    def wrapped(draw, x, y, r, fill):
        for dx in (-1024, 0, 1024):
            for dy in (-1024, 0, 1024):
                draw.ellipse([x + dx - r, y + dy - r * 0.7, x + dx + r, y + dy + r * 0.7], fill=fill)

    patches = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(patches)
    for _ in range(150):
        color = rng.choice([(178, 140, 90), (128, 94, 60), (168, 128, 78), (126, 128, 56)])
        wrapped(draw, rng.randrange(1024), rng.randrange(1024), rng.randint(30, 90), color + (150,))
    image.alpha_composite(patches.filter(ImageFilter.GaussianBlur(18)))
    draw = ImageDraw.Draw(image)
    for _ in range(900):
        x, y, r = rng.randrange(1024), rng.randrange(1024), rng.randint(3, 11)
        wrapped(draw, x + 2, y + 3, r, (92, 68, 46, 255))
        wrapped(draw, x, y, r, _jitter((190, 164, 126), 22, rng))
    for _ in range(1400):
        x, y, a = rng.randrange(1024), rng.randrange(1024), rng.random() * math.tau
        draw.line([(x, y), (x + 18 * math.cos(a), y + 18 * math.sin(a))],
                  fill=_jitter((210, 180, 100), 30, rng), width=2)
    _grain(image, rng, 9000, 26)
    return image


def tree(seed):
    rng = random.Random(seed)
    image = Image.new("RGBA", (400, 480), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.line([(200, 470), (196, 300)], fill=INK, width=44)
    draw.line([(200, 468), (196, 300)], fill=(112, 76, 48, 255), width=30)
    clumps = [(200 + rng.randint(-105, 105), 200 + rng.randint(-120, 100), rng.randint(60, 86)) for _ in range(13)]
    for x, y, r in clumps:
        draw.ellipse([x - r - 7, y - r - 7, x + r + 7, y + r + 7], fill=(28, 52, 36, 255))
    for color, shrink, dx, dy in (((58, 112, 50), 1.0, 0, 0), ((90, 148, 56), 0.72, 9, -14),
                                  ((138, 186, 70), 0.4, 18, -28)):
        for x, y, r in clumps:
            r *= shrink
            draw.ellipse([x + dx - r, y + dy - r, x + dx + r, y + dy + r], fill=color + (255,))
    for _ in range(900):
        x, y = rng.randrange(400), rng.randrange(420)
        if image.getpixel((x, y))[3] and image.getpixel((x, y))[1] > 90:
            draw.ellipse([x - 6, y - 3, x + 6, y + 3], fill=_jitter((122, 172, 62), 34, rng))
    return image


def hills():
    rng = random.Random(17)
    image = Image.new("RGBA", (2048, 400), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    for color, base, swing in (((148, 176, 204), 140, 60), ((112, 154, 128), 230, 45), ((96, 142, 72), 310, 30)):
        ridge = [(x, base + rng.randint(-swing, swing)) for x in range(0, 2113, 128)]
        draw.polygon(ridge + [(2048, 400), (0, 400)], fill=color + (255,))
        for x, y in ridge:
            for _ in range(7):
                a, b, r = x + rng.randint(-90, 90), y + rng.randint(26, 90), rng.randint(8, 18)
                draw.ellipse([a - r, b - r, a + r, b + r], fill=_jitter((color[0] - 20, color[1] - 18, color[2] - 18),
                                                                      6, rng))
    return image.filter(ImageFilter.GaussianBlur(1.5))


def flag():
    """The town's red and white, with a small gold tower."""
    image = Image.new("RGBA", (512, 320), (190, 38, 40, 255))
    draw = ImageDraw.Draw(image)
    draw.rectangle([0, 160, 512, 320], fill=(244, 238, 224, 255))
    gold = (236, 184, 60, 255)
    draw.rectangle([180, 110, 300, 230], fill=gold, outline=INK, width=8)
    for x in (180, 224, 268):
        draw.rectangle([x, 80, x + 32, 114], fill=gold, outline=INK, width=8)
    draw.rounded_rectangle([220, 166, 260, 230], radius=18, fill=INK)
    draw.rectangle([3, 3, 508, 316], outline=INK, width=9)
    return image


def dust():
    rng = random.Random(4)
    mask = Image.new("L", (256, 256), 0)
    draw = ImageDraw.Draw(mask)
    for _ in range(14):
        x, y, r = rng.randint(70, 186), rng.randint(90, 180), rng.randint(24, 50)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=rng.randint(110, 180))
    image = Image.new("RGBA", mask.size, (232, 212, 174, 255))
    image.putalpha(mask.filter(ImageFilter.GaussianBlur(12)))
    return image


def contact_shadow():
    mask = Image.new("L", (256, 256), 0)
    ImageDraw.Draw(mask).ellipse([44, 44, 212, 212], fill=190)
    image = Image.new("RGBA", mask.size, (22, 18, 10, 255))
    image.putalpha(mask.filter(ImageFilter.GaussianBlur(24)))
    return image


def draw(folder):
    pictures = {"stone": stone(), "roof": roof(), "wood": timber_wood(), "ground": ground(), "hills": hills(),
                "flag": flag(), "dust": dust(), "shadow": contact_shadow()}
    for i in range(3):
        pictures[f"house_{i}"] = house(i)
        pictures[f"tree_{i}"] = tree(i + 2)
    for name, picture in pictures.items():
        picture.save(folder / f"magdeburg_field_{name}.png")
