"""Drawings for safety_hood: painted lighting, stitched cream-tan canvas with ink creases,
corrugated breathing tubes, dry/wet porous sponge, valve ball, and viewport corner glare.
"""

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SS = 2
INK = (26, 20, 18, 255)


def _mix(a, b, w):
    return a + (np.array(b, float) - a) * np.clip(w, 0, 1)[..., None]


def ball_light(dark, mid, bright, glint, bounce=(235, 196, 136), sky=(196, 210, 230), rim_str=1.2):
    """512 px painted directional shading ball (looked up by camera_right, camera_up)."""
    n = 512
    y, x = np.mgrid[0:n, 0:n]
    x, y = (x - n / 2) / (n / 2), (n / 2 - y) / (n / 2)
    z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1))
    normal = np.stack([x, y, z], -1)

    def toward(v):
        v = np.array(v, float)
        return np.clip(normal @ (v / np.linalg.norm(v)), 0, 1)

    sun = toward((0.48, 0.54, 0.68))
    image = np.zeros((n, n, 3)) + np.array(dark, float)
    image = _mix(image, mid, (sun - 0.08) * 1.8)
    image = _mix(image, bright, (sun - 0.66) * 3.8)
    image = _mix(image, glint, (sun - 0.94) * 55)
    rim = np.clip(1 - z, 0, 1)
    image = _mix(image, bounce, rim ** 2 * np.clip(-y - x * 0.35, 0, 1) * rim_str)
    image = _mix(image, sky, rim ** 3 * np.clip(y - x * 0.25, 0, 1) * 0.7)
    return Image.fromarray(image.astype(np.uint8), "RGB")


def canvas_pattern():
    """Seamless UV-mapped cream-tan canvas texture with subtle fabric weave, stitched seams,
    and organic curved ink crease lines (multiplied/blended onto painted dome)."""
    rng = random.Random(1914)
    w, h = 1024, 512
    image = Image.new("RGBA", (w, h), (242, 232, 206, 255))
    draw = ImageDraw.Draw(image)

    # Subtle woven canvas cross-hatch texture
    for y in range(0, h, 8):
        tone = 236 + rng.randint(-6, 6)
        draw.line([(0, y), (w, y)], fill=(tone, tone - 12, tone - 34, 255), width=2)
    for x in range(0, w, 8):
        tone = 236 + rng.randint(-6, 6)
        draw.line([(x, 0), (x, h)], fill=(tone, tone - 12, tone - 34, 140), width=2)

    # Soft weathered patches
    patches = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pdraw = ImageDraw.Draw(patches)
    for _ in range(40):
        px, py = rng.randrange(w), rng.randrange(h)
        rx, ry = rng.randint(40, 110), rng.randint(25, 70)
        col = rng.choice([(210, 190, 152, 28), (250, 242, 222, 28), (194, 172, 134, 24)])
        for dx in (-w, 0, w):
            pdraw.ellipse([px + dx - rx, py - ry, px + dx + rx, py + ry], fill=col)
    image.alpha_composite(patches.filter(ImageFilter.GaussianBlur(18)))
    draw = ImageDraw.Draw(image)

    # Vertical stitched panel seams
    for sx in (128, 384, 640, 896):
        draw.line([(sx, 0), (sx, h)], fill=(154, 128, 92, 255), width=5)
        for sy in range(10, h, 24):
            draw.line([(sx - 9, sy), (sx - 9, sy + 12)], fill=(96, 74, 52, 255), width=3)
            draw.line([(sx + 9, sy), (sx + 9, sy + 12)], fill=(96, 74, 52, 255), width=3)

    # Curved ink crease lines around lower collar and crown folds
    crease_sets = [
        [(30, 420), (140, 396), (250, 426)],
        [(280, 405), (410, 382), (540, 412)],
        [(590, 418), (720, 392), (840, 422)],
        [(870, 400), (960, 385), (1024, 410)],
        [(70, 290), (185, 272), (295, 298)],
        [(460, 260), (575, 242), (680, 268)],
        [(750, 295), (860, 276), (955, 302)],
        [(160, 145), (275, 132), (370, 154)],
        [(620, 138), (735, 125), (830, 148)],
    ]
    for pts in crease_sets:
        p0, p1, p2 = pts
        curve = []
        for i in range(21):
            u = i / 20
            x = (1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u ** 2 * p2[0]
            y = (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u ** 2 * p2[1]
            curve.append((x, y))
        draw.line(curve, fill=(68, 52, 40, 235), width=5, joint="curve")
        draw.line([(x, y + 6) for x, y in curve], fill=(252, 246, 228, 170), width=3, joint="curve")

    # Lower stitched canvas hem along bottom edge
    draw.line([(0, h - 22), (w, h - 22)], fill=INK, width=5)
    for x in range(12, w, 24):
        draw.line([(x, h - 34), (x + 12, h - 34)], fill=(84, 62, 44, 255), width=3)
    return image.convert("RGB")


def corrugated_tube():
    """Corrugated olive-tan canvas/rubber tube texture with dark ink rib grooves along V."""
    w, h = 256, 256
    y, x = np.mgrid[0:h, 0:w]
    # 4 crisp ribs per repeat along V (y)
    phase = np.sin(y / h * 4.0 * math.tau)
    shade = 0.5 + 0.5 * phase
    # Subtle circumferential highlight on front half
    base_dark = np.array([112.0, 92.0, 68.0])
    base_mid = np.array([186.0, 160.0, 122.0])
    base_lit = np.array([228.0, 206.0, 168.0])
    img = np.zeros((h, w, 3)) + base_dark
    img = _mix(img, base_mid, np.clip((shade - 0.12) * 1.4, 0, 1))
    img = _mix(img, base_lit, np.clip((shade - 0.72) * 3.2, 0, 1))
    # Crisp dark ink line in each rib trough
    trough = np.clip((0.14 - shade) * 14.0, 0, 1)
    img = _mix(img, (34, 26, 22), trough)
    return Image.fromarray(img.astype(np.uint8), "RGB")


def sponge(wet=False):
    """Porous natural sponge texture: pale warm buff when dry, bright saturated amber when wet."""
    rng = random.Random(42 if wet else 41)
    n = 512
    if wet:
        base = (212, 138, 34, 255)
        hi = (248, 186, 72, 255)
        pore_outer = (108, 56, 12, 255)
        pore_inner = (68, 34, 8, 255)
    else:
        base = (224, 202, 148, 255)
        hi = (246, 232, 192, 255)
        pore_outer = (158, 132, 82, 255)
        pore_inner = (118, 94, 54, 255)

    image = Image.new("RGBA", (n, n), base)
    patches = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    pdraw = ImageDraw.Draw(patches)
    for _ in range(90):
        px, py, r = rng.randrange(n), rng.randrange(n), rng.randint(18, 52)
        col = hi[:3] + (65,) if rng.random() < 0.5 else pore_outer[:3] + (45,)
        for dx in (-n, 0, n):
            for dy in (-n, 0, n):
                pdraw.ellipse([px + dx - r, py + dy - r, px + dx + r, py + dy + r], fill=col)
    image.alpha_composite(patches.filter(ImageFilter.GaussianBlur(10)))
    draw = ImageDraw.Draw(image)

    # Organic sponge cells / pores with ink rims and cellular depth
    pores = []
    for _ in range(130):
        px, py = rng.randrange(n), rng.randrange(n)
        rx = rng.randint(8, 24)
        ry = int(rx * rng.uniform(0.65, 1.2))
        if any((px - ox) ** 2 + (py - oy) ** 2 < (rx + orx) ** 2 * 0.55 for ox, oy, orx in pores):
            continue
        pores.append((px, py, rx))
        for dx in (-n, 0, n):
            for dy in (-n, 0, n):
                cx, cy = px + dx, py + dy
                draw.ellipse([cx - rx - 3, cy - ry - 3, cx + rx + 3, cy + ry + 3], fill=INK)
                draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=pore_outer)
                draw.ellipse([cx - rx * 0.62, cy - ry * 0.55, cx + rx * 0.62, cy + ry * 0.65], fill=pore_inner)
                draw.arc([cx - rx - 2, cy - ry - 2, cx + rx + 2, cy + ry + 2], 200, 330, fill=hi, width=3)

    if wet:
        # Glistening moisture beads / specular droplets inside wet sponge
        for _ in range(55):
            gx, gy, gr = rng.randrange(n), rng.randrange(n), rng.randint(4, 10)
            draw.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(162, 224, 255, 220),
                         outline=(46, 104, 188, 220), width=2)
            draw.ellipse([gx - gr * 0.5, gy - gr * 0.5, gx, gy], fill=(255, 255, 255, 240))
    return image.convert("RGB")


def valve_ball():
    """Ivory-cream ball valve with crisp crimson band for high visibility in cutaway crown."""
    w, h = 512, 256
    image = Image.new("RGB", (w, h), (245, 236, 212))
    draw = ImageDraw.Draw(image)
    # Warm shading band + crisp crimson equatorial stripe
    draw.rectangle([0, 0, w, 56], fill=(255, 250, 236))
    draw.rectangle([0, 96, w, 160], fill=(198, 48, 42))
    draw.line([(0, 96), (w, 96)], fill=INK[:3], width=6)
    draw.line([(0, 160), (w, 160)], fill=INK[:3], width=6)
    draw.rectangle([0, 200, w, h], fill=(214, 198, 168))
    return image


def mica_glare():
    """Ultra-clean transparent mica viewport texture: completely clear center (alpha=0) so eyes &
    mouth inside are 100% readable, with only faint diagonal highlight streaks near the corners."""
    w, h = 512, 384
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    # Thin pale cyan-white reflections strictly tucked in top-left and bottom-right corners
    draw.polygon([(22, 68), (82, 18), (110, 18), (22, 96)], fill=(230, 248, 255, 85))
    draw.polygon([(22, 118), (130, 18), (144, 18), (22, 132)], fill=(255, 255, 255, 65))
    draw.polygon([(w - 22, h - 78), (w - 92, h - 18), (w - 116, h - 18), (w - 22, h - 98)],
                 fill=(230, 248, 255, 75))
    return image.filter(ImageFilter.GaussianBlur(1.5))


def draw(folder):
    ball_light((156, 134, 102), (222, 202, 166), (248, 236, 208), (255, 250, 238),
               bounce=(216, 180, 128), rim_str=1.0).save(folder / "safety_hood_canvas_light.png")
    ball_light((124, 106, 80), (176, 158, 128), (212, 194, 160), (234, 220, 190),
               rim_str=0.8).save(folder / "safety_hood_canvas_inner.png")
    ball_light((92, 62, 22), (204, 154, 56), (250, 212, 108), (255, 248, 210),
               bounce=(244, 178, 86), rim_str=1.5).save(folder / "safety_hood_brass.png")
    ball_light((104, 46, 24), (206, 104, 52), (248, 168, 102), (255, 236, 204),
               bounce=(240, 148, 80), rim_str=1.5).save(folder / "safety_hood_copper.png")
    ball_light((58, 36, 24), (112, 72, 46), (156, 106, 68), (204, 154, 112),
               rim_str=0.9).save(folder / "safety_hood_leather.png")
    canvas_pattern().save(folder / "safety_hood_canvas_uv.png")
    corrugated_tube().save(folder / "safety_hood_tube.png")
    sponge(wet=False).save(folder / "safety_hood_sponge_dry.png")
    sponge(wet=True).save(folder / "safety_hood_sponge_wet.png")
    valve_ball().save(folder / "safety_hood_valve_ball.png")
    mica_glare().save(folder / "safety_hood_mica_glare.png")
