"""Drawings for morgan_workshop: 1914 Cleveland workshop floor planks, brick & plaster wall,
wood grain, multi-pane industrial window, sunbeam shaft, wall chart, woven canvas bolt,
US Patent cross-section diagram (clean ink linework, zero text), and contact shadow.
"""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

INK = (32, 24, 22, 255)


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
    """Warm oiled oak workshop planks, 2 m square, seamlessly tileable."""
    rng = random.Random(19141)
    image = Image.new("RGBA", (1024, 1024), (114, 76, 46, 255))
    draw = ImageDraw.Draw(image)
    rows = 8
    height = 1024 // rows
    for row in range(rows):
        x = -rng.randint(0, 300)
        while x < 1024:
            width = rng.randint(360, 620)
            tone = _jitter(rng.choice([(138, 94, 56), (124, 84, 50), (148, 104, 62), (116, 78, 46)]), 6, rng)
            for shift in (0, 1024, -1024):
                draw.rectangle([x + shift, row * height, x + shift + width, row * height + height],
                               fill=tone, outline=INK, width=5)
                for _ in range(5):
                    gy = row * height + rng.randint(14, height - 14)
                    gx = x + shift + rng.randint(8, max(16, width // 2))
                    draw.line([(gx, gy), (gx + rng.randint(60, 200), gy + rng.randint(-3, 3))],
                              fill=_jitter((98, 66, 38), 12, rng), width=3)
                nx, ny = x + shift + rng.randint(28, max(40, width - 28)), row * height + rng.randint(28, height - 28)
                draw.ellipse([nx - 8, ny - 5, nx + 8, ny + 5], outline=(84, 54, 34, 255), width=3)
            x += width
    _grain(image, rng, 6500, 16)
    return image.filter(ImageFilter.GaussianBlur(0.6))


def wall():
    """1914 Cleveland workshop wall: brick dado on lower third, warm aged plaster & timber
    posts above; tiles horizontally."""
    rng = random.Random(19142)
    w, h = 1024, 1024
    image = Image.new("RGBA", (w, h), (222, 198, 162, 255))

    # Warm mottled plaster patches in upper 2/3
    patches = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pdraw = ImageDraw.Draw(patches)
    for _ in range(85):
        px, py, r = rng.randrange(w), rng.randrange(int(h * 0.72)), rng.randint(40, 115)
        col = rng.choice([(202, 178, 142), (234, 214, 178), (210, 186, 146), (192, 166, 128)])
        for dx in (-w, 0, w):
            pdraw.ellipse([px + dx - r, py - r * 0.75, px + dx + r, py + r * 0.75], fill=col + (24,))
    image.alpha_composite(patches.filter(ImageFilter.GaussianBlur(36)))
    _grain(image, rng, 900, 4, (2, 4))

    draw = ImageDraw.Draw(image)
    # Subtle plaster cracks
    for _ in range(5):
        cx, cy = rng.randint(80, 940), rng.randint(80, 560)
        pts = [(cx, cy)]
        for _ in range(5):
            cx += rng.randint(-24, 24)
            cy += rng.randint(12, 38)
            pts.append((cx, cy))
        draw.line(pts, fill=(174, 148, 118, 255), width=3)

    # Brick wainscoting in lower third (y = 660..1024)
    brick_top = 660
    draw.rectangle([0, brick_top, w, h], fill=(156, 134, 114, 255))
    brick_colors = [(164, 82, 62), (146, 70, 54), (176, 94, 68), (138, 66, 52), (168, 92, 70)]
    bh = 46
    for row_idx, y in enumerate(range(brick_top + 14, h, bh)):
        x = -(row_idx % 2) * 56
        while x < w:
            bw = 112
            col = _jitter(rng.choice(brick_colors), 9, rng)
            for dx in (0, w, -w):
                draw.rounded_rectangle([x + dx + 4, y + 3, x + dx + bw - 4, min(h - 2, y + bh - 4)],
                                       radius=4, fill=col, outline=INK, width=3)
            x += bw
    # Dark timber dado rail & vertical workshop posts
    beam = (92, 58, 38, 255)
    draw.rectangle([0, brick_top - 12, w, brick_top + 16], fill=beam, outline=INK, width=5)
    for px in (0, 1004):
        draw.rectangle([px - 8, 0, px + 20, h], fill=beam, outline=INK, width=5)
    draw.rectangle([0, 0, w, 24], fill=beam, outline=INK, width=5)
    return image


def wood():
    """Rich walnut/oak bench & furniture grain, 512x512."""
    rng = random.Random(19143)
    image = Image.new("RGBA", (512, 512), (148, 100, 58, 255))
    draw = ImageDraw.Draw(image)
    for _ in range(380):
        x, y = rng.randrange(-80, 512), rng.randrange(512)
        draw.line([(x, y), (x + rng.randint(60, 240), y + rng.randint(-3, 3))],
                  fill=_jitter((136, 88, 48), 32, rng), width=rng.randint(2, 6))
    for y in range(0, 512, 128):
        draw.line([(0, y + 3), (512, y + 3)], fill=INK, width=5)
    return image.filter(ImageFilter.GaussianBlur(0.6))


def window():
    """Sunlit multi-pane 1914 industrial workshop window, 520x640."""
    w, h = 520, 640
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle([0, 0, w - 1, h - 1], radius=16, fill=INK)
    draw.rounded_rectangle([12, 12, w - 13, h - 13], radius=10, fill=(76, 52, 38, 255))

    # Bright sunlit Cleveland morning sky & soft brick roof silhouettes outside (opaque RGB pane, no alpha dither)
    pane = Image.new("RGBA", (w - 56, h - 56), (176, 218, 252, 255))
    pdraw = ImageDraw.Draw(pane)
    pw, ph = pane.size
    for y in range(ph):
        t = y / (ph - 1)
        pdraw.line([(0, y), (pw, y)], fill=(int(176 + 68 * t), int(218 + 28 * t), int(252 - 12 * t), 255))
    # Smooth painted cloud puffs (no stippled semi-transparent dither)
    clouds = Image.new("RGBA", pane.size, (0, 0, 0, 0))
    cdraw = ImageDraw.Draw(clouds)
    for cx, cy, rx, ry in ((285, 118, 86, 56), (132, 178, 88, 42), (345, 172, 66, 36)):
        cdraw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(255, 252, 236, 225))
    pane = Image.alpha_composite(pane, clouds.filter(ImageFilter.GaussianBlur(10))).convert("RGB")
    pdraw = ImageDraw.Draw(pane)
    # Distant factory/brick roofline low at bottom
    pdraw.polygon([(0, ph), (0, ph - 85), (120, ph - 115), (195, ph - 95),
                   (240, ph - 135), (360, ph - 102), (pw, ph - 120), (pw, ph)],
                  fill=(128, 118, 124))
    image.paste(pane, (28, 28))

    # 3x4 industrial mullions
    for x in (28 + (w - 56) // 3, 28 + 2 * (w - 56) // 3):
        draw.line([(x, 28), (x, h - 28)], fill=INK, width=11)
    for y in (28 + (h - 56) // 4, 28 + 2 * (h - 56) // 4, 28 + 3 * (h - 56) // 4):
        draw.line([(28, y), (w - 28, y)], fill=INK, width=10)
    draw.rectangle([26, 26, w - 26, h - 26], outline=INK, width=8)
    return image


def light():
    """Soft golden sunbeam shaft, 320x640."""
    mask = Image.new("L", (320, 640), 0)
    draw = ImageDraw.Draw(mask)
    draw.polygon([(64, 0), (256, 0), (316, 640), (4, 640)], fill=105)
    mask = mask.filter(ImageFilter.GaussianBlur(28))
    image = Image.new("RGBA", mask.size, (255, 234, 174, 255))
    image.putalpha(mask)
    return image


def canvas_bolt():
    """Woven cream-tan canvas roll texture, 512x512."""
    rng = random.Random(19144)
    image = Image.new("RGBA", (512, 512), (232, 216, 182, 255))
    draw = ImageDraw.Draw(image)
    for y in range(0, 512, 6):
        c = 226 + rng.randint(-8, 8)
        draw.line([(0, y), (512, y)], fill=(c, c - 14, c - 38, 255), width=2)
    for x in range(0, 512, 6):
        c = 226 + rng.randint(-8, 8)
        draw.line([(x, 0), (x, 512)], fill=(c, c - 14, c - 38, 120), width=2)
    draw.line([(0, 12), (512, 12)], fill=(182, 74, 54, 210), width=6)
    draw.line([(0, 500), (512, 500)], fill=(182, 74, 54, 210), width=6)
    return image


def patent_sheet():
    """Crisp 1914 US Patent ink cross-section diagram of Garrett Morgan's two-tubed safety hood.
    Pure ink linework & geometric ticks only (NO small or cut-off text!). 800x600."""
    w, h = 800, 600
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    # Cream parchment vellum sheet with inked outer edge & double engineering rule
    draw.rounded_rectangle([0, 0, w - 1, h - 1], radius=8, fill=INK)
    draw.rounded_rectangle([6, 6, w - 7, h - 7], radius=5, fill=(246, 236, 208, 255))
    draw.rectangle([24, 24, w - 25, h - 25], outline=(112, 92, 66, 255), width=3)
    draw.rectangle([32, 32, w - 33, h - 33], outline=(168, 144, 108, 255), width=2)

    # Clean decorative patent header rules (pure parallel lines & emblem circles, zero text)
    draw.line([(60, 66), (w - 60, 66)], fill=INK, width=4)
    draw.line([(160, 52), (w - 160, 52)], fill=(96, 78, 56, 255), width=3)
    draw.ellipse([384, 38, 416, 70], fill=(246, 236, 208, 255), outline=INK, width=4)
    draw.ellipse([394, 48, 406, 60], fill=INK)

    # Center dividing rule between Fig. 1 (rear-three-quarter twin tube Y-join) and Fig. 2 (valve cross-section)
    draw.line([(416, 94), (416, 510)], fill=(154, 132, 102, 255), width=3)

    # --- Left diagram: Safety Hood rear/side view showing dome, flap, twin waist tubes -> single tube + cup ---
    hx, hy = 218, 178
    # Canvas dome & rear flap outline
    dome_pts = [(hx - 66, hy + 52), (hx - 68, hy - 18), (hx - 48, hy - 66), (hx, hy - 82),
                (hx + 48, hy - 66), (hx + 68, hy - 18), (hx + 66, hy + 52),
                (hx + 54, hy + 114), (hx - 54, hy + 114)]
    draw.polygon(dome_pts, fill=(236, 224, 192, 255), outline=INK)
    draw.line(dome_pts + [dome_pts[0]], fill=INK, width=5, joint="curve")
    # Top valve cap on diagram
    draw.rectangle([hx - 16, hy - 102, hx + 16, hy - 80], fill=(224, 200, 152, 255), outline=INK, width=4)
    # Dashed viewport hint across front
    draw.rounded_rectangle([hx - 44, hy - 44, hx + 44, hy + 16], radius=8, outline=(96, 78, 56, 255), width=3)
    # Curved ink fold lines on dome & flap
    draw.arc([hx - 54, hy + 56, hx + 54, hy + 96], 10, 170, fill=INK, width=3)

    # Twin side tubes curving down to waist Y-junction & uniting into ONE central lower tube + sponge cup
    wy = hy + 188
    for sx in (-1, 1):
        tube = [(hx + sx * 66, hy + 34), (hx + sx * 92, hy + 72), (hx + sx * 86, hy + 138),
                (hx + sx * 42, wy - 18), (hx + sx * 10, wy)]
        draw.line(tube, fill=INK, width=16, joint="curve")
        draw.line(tube, fill=(224, 210, 178, 255), width=8, joint="curve")
        # Corrugation ticks along side tube
        for k in range(1, len(tube)):
            mx = int(0.5 * (tube[k - 1][0] + tube[k][0]))
            my = int(0.5 * (tube[k - 1][1] + tube[k][1]))
            draw.line([(mx - 7, my), (mx + 7, my)], fill=INK, width=3)

    # Waist Y-junction collar
    draw.polygon([(hx - 20, wy - 12), (hx + 20, wy - 12), (hx + 14, wy + 18), (hx - 14, wy + 18)],
                 fill=(206, 178, 120, 255), outline=INK)
    # Single central lower tube descending to flared sponge cup
    cup_y = 486
    draw.line([(hx, wy + 16), (hx, cup_y)], fill=INK, width=20)
    draw.line([(hx, wy + 16), (hx, cup_y)], fill=(224, 210, 178, 255), width=11)
    for ry in range(wy + 30, cup_y - 10, 16):
        draw.line([(hx - 9, ry), (hx + 9, ry)], fill=INK, width=3)
    # Flared sponge cup & porous sponge hatched circle
    draw.polygon([(hx - 14, cup_y), (hx + 14, cup_y), (hx + 32, cup_y + 34), (hx - 32, cup_y + 34)],
                 fill=(218, 176, 102, 255), outline=INK)
    draw.ellipse([hx - 22, cup_y + 12, hx + 22, cup_y + 36], fill=(238, 198, 118, 255), outline=INK, width=3)

    # --- Right diagram: Cut-away cross-section of dome showing exhaust pipe (G) & ball valve (H) ---
    rx, ry = 596, 224
    # Outer cut wall & inner lining wall
    draw.arc([rx - 102, ry - 118, rx + 102, ry + 86], 180, 360, fill=INK, width=6)
    draw.arc([rx - 90, ry - 106, rx + 90, ry + 74], 180, 360, fill=INK, width=4)
    draw.line([(rx - 102, ry - 16), (rx - 102, ry + 116)], fill=INK, width=6)
    draw.line([(rx + 102, ry - 16), (rx + 102, ry + 116)], fill=INK, width=6)
    draw.line([(rx - 90, ry - 16), (rx - 90, ry + 116)], fill=INK, width=4)
    draw.line([(rx + 90, ry - 16), (rx + 90, ry + 116)], fill=INK, width=4)
    # Cross-section hatching along cut wall
    for yy in range(ry - 16, ry + 112, 16):
        draw.line([(rx - 101, yy), (rx - 91, yy + 8)], fill=INK, width=2)
        draw.line([(rx + 91, yy), (rx + 101, yy + 8)], fill=INK, width=2)
    # Internal mouthpiece + rising exhaust pipe (G) + top outlet chamber & ball valve (H)
    draw.polygon([(rx - 52, ry + 32), (rx - 18, ry + 22), (rx - 18, ry + 48), (rx - 52, ry + 58)],
                 fill=(182, 168, 146, 255), outline=INK)
    draw.line([(rx - 20, ry + 36), (rx, ry + 20), (rx, ry - 120)], fill=INK, width=16, joint="curve")
    draw.line([(rx - 20, ry + 36), (rx, ry + 20), (rx, ry - 120)], fill=(238, 226, 198, 255), width=8, joint="curve")
    # Top outlet chamber (H1) & buoyant ball (H)
    draw.rectangle([rx - 28, ry - 164, rx + 28, ry - 118], fill=(228, 200, 144, 255), outline=INK, width=5)
    draw.ellipse([rx - 14, ry - 152, rx + 14, ry - 124], fill=(208, 66, 56, 255), outline=INK, width=4)
    # Clean directional airflow arrows inside section
    for ay in (ry - 40, ry - 86):
        draw.line([(rx, ay + 14), (rx, ay - 14)], fill=(54, 108, 178, 255), width=4)
        draw.polygon([(rx, ay - 22), (rx - 8, ay - 8), (rx + 8, ay - 8)], fill=(54, 108, 178, 255))

    # Scale rule ticks along bottom (pure geometric lines)
    for x in range(60, w - 60, 28):
        draw.line([(x, h - 46), (x, h - 34 if (x // 28) % 2 else h - 40)], fill=(116, 94, 68, 255), width=3)
    return image


def wall_chart():
    """Tailor/workshop blueprint pattern chart on wall, 480x640, pure pattern shapes (no text)."""
    w, h = 480, 640
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle([0, 0, w - 1, h - 1], radius=14, fill=INK)
    draw.rounded_rectangle([8, 8, w - 9, h - 9], radius=10, fill=(232, 214, 172, 255))
    draw.rectangle([28, 28, w - 29, h - 29], outline=(120, 92, 64, 255), width=3)
    # Tailor canvas panel cut pattern outlines
    draw.polygon([(80, 120), (200, 90), (220, 290), (96, 300)], outline=INK, fill=(218, 198, 152, 255))
    draw.line([(80, 120), (200, 90), (220, 290), (96, 300), (80, 120)], fill=INK, width=5)
    draw.arc([250, 110, 400, 290], 180, 360, fill=INK, width=6)
    draw.line([(250, 200), (250, 320), (400, 320), (400, 200)], fill=INK, width=5)
    # Dashed sewing stitch guide & geometric rule lines
    for y in range(380, 560, 36):
        draw.line([(72, y), (w - 72, y)], fill=(120, 92, 64, 255), width=4)
    return image


def shadow():
    mask = Image.new("L", (256, 256), 0)
    ImageDraw.Draw(mask).ellipse([36, 36, 220, 220], fill=175)
    image = Image.new("RGBA", mask.size, (26, 18, 12, 255))
    image.putalpha(mask.filter(ImageFilter.GaussianBlur(24)))
    return image


def draw(folder):
    pictures = {
        "floor": floor(),
        "wall": wall(),
        "wood": wood(),
        "window": window(),
        "light": light(),
        "canvas_bolt": canvas_bolt(),
        "patent_sheet": patent_sheet(),
        "wall_chart": wall_chart(),
        "shadow": shadow(),
    }
    for name, picture in pictures.items():
        picture.save(folder / f"morgan_workshop_{name}.png")
