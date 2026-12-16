"""Drawings for demo_ground: 1914 exhibition ground, striped awning/drape cloth, wooden
shipping crates, dark smoke tent canvas, glowing brazier embers, distant fairground
pavilions, trees, and contact shadow.
"""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

INK = (28, 22, 20, 255)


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


def ground():
    """Trodden 1914 fairground dirt with gravel, straw & subtle grass tufts, 4 m square."""
    rng = random.Random(19145)
    n = 1024
    image = Image.new("RGBA", (n, n), (166, 134, 92, 255))

    def wrapped(draw, x, y, r, fill):
        for dx in (-n, 0, n):
            for dy in (-n, 0, n):
                draw.ellipse([x + dx - r, y + dy - r * 0.7, x + dx + r, y + dy + r * 0.7], fill=fill)

    patches = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    pdraw = ImageDraw.Draw(patches)
    for _ in range(130):
        col = rng.choice([(184, 152, 108), (138, 108, 72), (172, 140, 96), (134, 140, 74)])
        wrapped(pdraw, rng.randrange(n), rng.randrange(n), rng.randint(32, 92), col + (135,))
    image.alpha_composite(patches.filter(ImageFilter.GaussianBlur(18)))
    draw = ImageDraw.Draw(image)
    for _ in range(750):
        x, y, r = rng.randrange(n), rng.randrange(n), rng.randint(3, 10)
        wrapped(draw, x + 2, y + 3, r, (104, 78, 54, 255))
        wrapped(draw, x, y, r, _jitter((196, 172, 134), 20, rng))
    for _ in range(900):
        x, y, a = rng.randrange(n), rng.randrange(n), rng.random() * math.tau
        draw.line([(x, y), (x + 16 * math.cos(a), y + 16 * math.sin(a))],
                  fill=_jitter((204, 180, 108), 28, rng), width=2)
    _grain(image, rng, 6500, 20)
    return image


def stripe_cloth():
    """1914 burgundy-crimson & cream-gold striped trade booth drape/awning, 512x512."""
    rng = random.Random(19146)
    w, h = 512, 512
    image = Image.new("RGBA", (w, h), (242, 226, 190, 255))
    draw = ImageDraw.Draw(image)
    stripe_w = 64
    for i in range(0, w, stripe_w * 2):
        draw.rectangle([i, 0, i + stripe_w, h], fill=(158, 44, 46, 255))
        draw.line([(i, 0), (i, h)], fill=INK, width=4)
        draw.line([(i + stripe_w, 0), (i + stripe_w, h)], fill=INK, width=4)
    # Subtle woven cloth lines & pleat shadows
    for y in range(0, h, 8):
        draw.line([(0, y), (w, y)], fill=(40, 20, 16, 18), width=2)
    # Warm gold trim border along bottom edge
    draw.rectangle([0, h - 28, w, h], fill=(224, 178, 68, 255), outline=INK, width=4)
    _grain(image, rng, 1500, 8, (1, 2))
    return image


def wood():
    """Warm pine/oak wood for rack, posts & table legs, 512x512."""
    rng = random.Random(19147)
    image = Image.new("RGBA", (512, 512), (144, 98, 56, 255))
    draw = ImageDraw.Draw(image)
    for _ in range(360):
        x, y = rng.randrange(-60, 512), rng.randrange(512)
        draw.line([(x, y), (x + rng.randint(60, 220), y + rng.randint(-3, 3))],
                  fill=_jitter((130, 84, 46), 30, rng), width=rng.randint(2, 6))
    for y in range(0, 512, 128):
        draw.line([(0, y + 3), (512, y + 3)], fill=INK, width=5)
    return image.filter(ImageFilter.GaussianBlur(0.6))


def crate():
    """Slatted wooden 1914 shipping crate face with diagonal brace & stencil diamond, 512x512."""
    rng = random.Random(19148)
    n = 512
    image = Image.new("RGBA", (n, n), (176, 134, 82, 255))
    draw = ImageDraw.Draw(image)
    # Horizontal planks inside frame
    for y in range(48, n - 48, 84):
        col = _jitter((174, 132, 80), 10, rng)
        draw.rectangle([42, y, n - 42, min(n - 42, y + 80)], fill=col, outline=INK, width=4)
        for _ in range(18):
            gx = rng.randint(48, n - 120)
            gy = y + rng.randint(10, 68)
            draw.line([(gx, gy), (gx + rng.randint(36, 90), gy)], fill=(138, 98, 56, 255), width=2)
    # Diagonal brace & outer framing battens
    draw.polygon([(44, n - 68), (n - 68, 44), (n - 44, 68), (68, n - 44)],
                 fill=(154, 112, 66, 255), outline=INK)
    draw.line([(44, n - 68), (n - 68, 44), (n - 44, 68), (68, n - 44), (44, n - 68)], fill=INK, width=5)
    for rect in ([0, 0, n, 46], [0, n - 46, n, n], [0, 0, 46, n], [n - 46, 0, n, n]):
        draw.rectangle(rect, fill=(162, 118, 70, 255), outline=INK, width=5)
    # Clean geometric stencil mark (diamond + horizontal bar, zero text)
    cx, cy = n // 2, n // 2
    draw.polygon([(cx, cy - 42), (cx + 48, cy), (cx, cy + 42), (cx - 48, cy)],
                 fill=(52, 42, 34, 185), outline=INK)
    return image


def tent_canvas():
    """Heavy dark weathered olive-charcoal smoke tent canvas with stitched panel seams, 512x512."""
    rng = random.Random(19149)
    n = 512
    image = Image.new("RGBA", (n, n), (72, 68, 56, 255))
    patches = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    pdraw = ImageDraw.Draw(patches)
    for _ in range(60):
        px, py, r = rng.randrange(n), rng.randrange(n), rng.randint(35, 95)
        col = rng.choice([(54, 50, 42), (88, 82, 68), (44, 40, 34)]) + (38,)
        for dx in (-n, 0, n):
            pdraw.ellipse([px + dx - r, py - r, px + dx + r, py + r], fill=col)
    image.alpha_composite(patches.filter(ImageFilter.GaussianBlur(18)))
    draw = ImageDraw.Draw(image)
    # Subtle soft vertical canvas panel drapery & top soot shading (no harsh striped weave)
    for sx in range(0, n, 64):
        shade = (sx // 64) % 2 * 10
        draw.rectangle([sx, 0, sx + 64, n], fill=(74 - shade, 70 - shade, 58 - shade, 65))
    # Vertical panel seam lines with subtle stitching
    for sx in (128, 256, 384):
        draw.line([(sx, 0), (sx, n)], fill=(38, 34, 28, 255), width=4)
        for sy in range(8, n, 24):
            draw.line([(sx - 6, sy), (sx - 6, sy + 10)], fill=(116, 108, 90, 210), width=2)
    _grain(image, rng, 1800, 10)
    return image.convert("RGB")


def embers():
    """Glowing red-orange hot coals and dark ash bed for the tent brazier, 256x256."""
    rng = random.Random(19150)
    n = 256
    image = Image.new("RGBA", (n, n), (36, 24, 20, 255))
    draw = ImageDraw.Draw(image)
    for _ in range(95):
        cx, cy = rng.randint(16, n - 16), rng.randint(16, n - 16)
        r = rng.randint(10, 26)
        col = rng.choice([(244, 72, 22), (255, 134, 28), (255, 198, 62), (176, 36, 16), (62, 34, 28)])
        draw.ellipse([cx - r, cy - r * 0.8, cx + r, cy + r * 0.8], fill=col + (255,), outline=INK, width=3)
    return image.filter(ImageFilter.GaussianBlur(0.8))


def fairground_hall(seed):
    """1914 exhibition hall facade with arched windows & striped bunting for background depth, 512x384."""
    rng = random.Random(19151 + seed)
    w, h = 512, 384
    wall_col = (212, 186, 148, 255) if seed == 0 else (188, 128, 102, 255)
    trim_col = (128, 86, 56, 255)
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    # Main facade + pitched gable roofline
    draw.polygon([(12, h - 1), (12, 118), (w // 2, 24), (w - 12, 118), (w - 12, h - 1)],
                 fill=wall_col, outline=INK)
    draw.line([(12, 118), (w // 2, 24), (w - 12, 118), (w - 12, h - 1), (12, h - 1), (12, 118)], fill=INK, width=8)
    # Roof trim & cornice
    draw.line([(12, 118), (w - 12, 118)], fill=trim_col, width=16)
    draw.line([(12, 118), (w - 12, 118)], fill=INK, width=5)
    # Arched exhibition windows
    for wx in (96, 256, 416):
        draw.rounded_rectangle([wx - 38, 152, wx + 38, 272], radius=34, fill=(76, 86, 104, 255), outline=INK, width=6)
        draw.line([(wx, 152), (wx, 272)], fill=INK, width=4)
        draw.line([(wx - 38, 212), (wx + 38, 212)], fill=INK, width=4)
    # Festive scalloped bunting banner across front
    for bx in range(44, w - 44, 68):
        col = (176, 48, 46, 255) if (bx // 68) % 2 == 0 else (238, 206, 112, 255)
        draw.polygon([(bx, 124), (bx + 68, 124), (bx + 34, 154)], fill=col, outline=INK)
    return image


def tree(seed):
    """Painterly 2.5D leafy fairground tree, 400x480."""
    rng = random.Random(19155 + seed)
    image = Image.new("RGBA", (400, 480), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.line([(200, 470), (196, 290)], fill=INK, width=42)
    draw.line([(200, 468), (196, 290)], fill=(108, 72, 46, 255), width=28)
    clumps = [(200 + rng.randint(-100, 100), 196 + rng.randint(-112, 92), rng.randint(58, 84)) for _ in range(13)]
    for x, y, r in clumps:
        draw.ellipse([x - r - 7, y - r - 7, x + r + 7, y + r + 7], fill=(28, 52, 34, 255))
    for col, shrink, dx, dy in (((56, 108, 48), 1.0, 0, 0), ((88, 144, 54), 0.72, 9, -14),
                                ((134, 182, 68), 0.4, 18, -28)):
        for x, y, r in clumps:
            rr = r * shrink
            draw.ellipse([x + dx - rr, y + dy - rr, x + dx + rr, y + dy + rr], fill=col + (255,))
    return image


def shadow():
    mask = Image.new("L", (256, 256), 0)
    ImageDraw.Draw(mask).ellipse([38, 38, 218, 218], fill=175)
    image = Image.new("RGBA", mask.size, (26, 20, 14, 255))
    image.putalpha(mask.filter(ImageFilter.GaussianBlur(24)))
    return image


def draw(folder):
    pictures = {
        "ground": ground(),
        "stripe": stripe_cloth(),
        "wood": wood(),
        "crate": crate(),
        "tent": tent_canvas(),
        "embers": embers(),
        "hall_0": fairground_hall(0),
        "hall_1": fairground_hall(1),
        "tree_0": tree(0),
        "tree_1": tree(1),
        "shadow": shadow(),
    }
    for name, picture in pictures.items():
        picture.save(folder / f"demo_ground_{name}.png")
