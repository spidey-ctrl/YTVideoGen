"""Drawings for water_barrel: stave wood that wraps round the barrel, the cut-away window showing the
wall and the water behind it, and a contact shadow."""

import random

from PIL import Image, ImageDraw, ImageFilter

INK = (36, 26, 24, 255)


def _jitter(color, amount, rng):
    d = rng.randint(-amount, amount)
    return tuple(max(0, min(255, v + d)) for v in color[:3]) + (255,)


def staves():
    """Twelve upright staves side by side (the picture wraps round the barrel), grained, with the
    odd knot and a dark join between them."""
    rng = random.Random(71)
    w, h, count = 1536, 768, 12
    image = Image.new("RGBA", (w, h), (170, 122, 74, 255))
    draw = ImageDraw.Draw(image)
    each = w // count
    for i in range(count):
        tone = rng.choice([(176, 128, 78), (160, 114, 68), (186, 138, 84), (150, 106, 64)])
        draw.rectangle([i * each, 0, (i + 1) * each, h], fill=tone + (255,))
        for _ in range(34):
            x = i * each + rng.randint(6, each - 6)
            y = rng.randint(-100, h)
            draw.line([(x, y), (x + rng.randint(-5, 5), y + rng.randint(120, 380))],
                      fill=_jitter((tone[0] - 26, tone[1] - 24, tone[2] - 20), 12, rng), width=rng.randint(2, 5))
        if rng.random() < 0.5:
            kx, ky = i * each + rng.randint(30, each - 30), rng.randint(80, h - 80)
            draw.ellipse([kx - 11, ky - 20, kx + 11, ky + 20], fill=(120, 80, 48, 255), outline=INK, width=3)
        draw.line([(i * each, 0), (i * each, h)], fill=INK, width=8)
        # A paler edge, as a drawing would catch the light on each stave.
        draw.line([(i * each + 9, 0), (i * each + 9, h)], fill=(214, 168, 112, 255), width=5)
    return image.filter(ImageFilter.GaussianBlur(0.6))


def window():
    """The cut-away window, 460 x 600: outside air at the left, the wall in section with three cracks
    through it, and the water inside with a little empty space above it at the right."""
    w, h = 460, 600
    image = Image.new("RGBA", (w, h), INK)
    draw = ImageDraw.Draw(image)
    frame = 22
    ix0, iy0, ix1, iy1 = frame, frame, w - frame, h - frame
    outside, wall_end = ix0 + int((ix1 - ix0) * 0.27), ix0 + int((ix1 - ix0) * 0.55)
    # Outside air: pale warm paper.
    draw.rectangle([ix0, iy0, outside, iy1], fill=(246, 236, 210, 255))
    # The wall in section: vertical grain.
    rng = random.Random(72)
    draw.rectangle([outside, iy0, wall_end, iy1], fill=(176, 128, 78, 255))
    for _ in range(60):
        x = rng.randint(outside + 6, wall_end - 6)
        y = rng.randint(iy0, iy1 - 60)
        draw.line([(x, y), (x + rng.randint(-3, 3), y + rng.randint(60, 200))],
                  fill=_jitter((150, 106, 64), 14, rng), width=rng.randint(2, 4))
    # Inside: water below, a little empty space above.
    top = iy0 + int((iy1 - iy0) * 0.2)
    draw.rectangle([wall_end, iy0, ix1, top], fill=(246, 236, 210, 255))
    for y in range(top, iy1):
        t = (y - top) / (iy1 - top)
        draw.line([(wall_end, y), (ix1, y)], fill=(int(104 - 44 * t), int(178 - 52 * t), int(240 - 26 * t), 255))
    for y in range(top + 40, iy1 - 20, 54):
        x = rng.randint(wall_end + 20, ix1 - 120)
        draw.line([(x, y), (x + rng.randint(40, 100), y)], fill=(176, 220, 255, 255), width=5)
    draw.line([(wall_end, top), (ix1, top)], fill=(214, 240, 255, 255), width=7)
    # The three cracks, wavering from the outside face to the inside one.
    for frac in (0.3, 0.52, 0.74):
        y = iy0 + int((iy1 - iy0) * frac)
        pts = [(outside, y)]
        for k in range(1, 6):
            pts.append((outside + (wall_end - outside) * k / 5, y + rng.randint(-9, 9) + 3 * k))
        draw.line(pts, fill=INK, width=7)
    draw.line([(outside, iy0), (outside, iy1)], fill=INK, width=7)
    draw.line([(wall_end, iy0), (wall_end, iy1)], fill=INK, width=7)
    # A pale edge on the frame so the window reads as a cut, not a sticker.
    draw.rectangle([frame - 2, frame - 2, w - frame + 2, h - frame + 2], outline=(120, 82, 50, 255), width=5)
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=26, fill=255)
    image.putalpha(mask)
    return image


def shadow():
    mask = Image.new("L", (256, 256), 0)
    ImageDraw.Draw(mask).ellipse([30, 30, 226, 226], fill=180)
    image = Image.new("RGBA", mask.size, (24, 16, 10, 255))
    image.putalpha(mask.filter(ImageFilter.GaussianBlur(26)))
    return image


def draw(folder):
    for name, picture in {"staves": staves(), "window": window(), "shadow": shadow()}.items():
        picture.save(folder / f"water_barrel_{name}.png")
