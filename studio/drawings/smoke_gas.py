"""Drawings for smoke_gas: heavy billowing charcoal-brown smoke plumes, swirling yellow-grey
natural gas wisps, dark soot/dust flecks, and orange spark/explosion flash sprites.
"""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

SS = 2
INK = (26, 20, 18, 255)


def _canvas(w, h):
    return Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))


def _save(image, name, folder):
    image.resize((image.width // SS, image.height // SS), Image.Resampling.LANCZOS).save(
        folder / f"smoke_gas_{name}.png")


def _curve(points, steps=14):
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for k in range(steps):
            u = k / steps
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u
                                    + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in (0, 1)))
    out.append(points[-1])
    return out


def _fine(values, scalars=False, add=0.0):
    out = []
    for i in range(len(values) - 1):
        for k in range(10):
            u = k / 10
            if scalars:
                out.append(values[i] + (values[i + 1] - values[i]) * u + add)
            else:
                out.append((values[i][0] + (values[i + 1][0] - values[i][0]) * u,
                            values[i][1] + (values[i + 1][1] - values[i][1]) * u))
    out.append(values[-1] + add if scalars else values[-1])
    return out


def _brush(draw, path, widths, fill):
    for (x, y), w in zip(path, widths):
        r = w * SS / 2
        draw.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=fill)


def thick_smoke_plume(kind):
    """Layered soft charcoal-brown tar smoke cloud (no harsh flat sticker rings), 512x384."""
    rng = random.Random(100 + kind)
    w, h = 512, 384
    image = _canvas(w, h)
    lobes = [
        (256 + rng.randint(-28, 28), 186 + rng.randint(-18, 18), 118),
        (172 + rng.randint(-20, 20), 210 + rng.randint(-16, 16), 92),
        (342 + rng.randint(-20, 20), 205 + rng.randint(-16, 16), 94),
        (210 + rng.randint(-20, 20), 132 + rng.randint(-14, 14), 84),
        (308 + rng.randint(-20, 20), 138 + rng.randint(-14, 14), 80),
        (124 + rng.randint(-14, 14), 246 + rng.randint(-12, 12), 68),
        (392 + rng.randint(-14, 14), 244 + rng.randint(-12, 12), 66),
    ]
    haze = _canvas(w, h)
    hdraw = ImageDraw.Draw(haze)
    for cx, cy, r in lobes:
        hdraw.ellipse([(cx - r * 1.25) * SS, (cy - r * 1.18) * SS,
                       (cx + r * 1.25) * SS, (cy + r * 1.18) * SS], fill=(44, 34, 30, 118))
    image.alpha_composite(haze.filter(ImageFilter.GaussianBlur(22 * SS)))

    body = _canvas(w, h)
    bdraw = ImageDraw.Draw(body)
    for cx, cy, r in lobes:
        bdraw.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], fill=(68, 56, 50, 185))
    for cx, cy, r in lobes:
        rr = r * 0.74
        bdraw.ellipse([(cx - rr + 8) * SS, (cy - rr - 10) * SS,
                       (cx + rr + 8) * SS, (cy + rr - 10) * SS], fill=(98, 82, 74, 175))
    for cx, cy, r in lobes[:5]:
        rr = r * 0.44
        bdraw.ellipse([(cx - rr + 14) * SS, (cy - rr - 18) * SS,
                       (cx + rr + 14) * SS, (cy + rr - 18) * SS], fill=(132, 114, 104, 145))
    for cx, cy, r in lobes[:4]:
        a0 = rng.randint(195, 235)
        a1 = a0 + rng.randint(65, 95)
        bdraw.arc([(cx - r * 0.72) * SS, (cy - r * 0.72) * SS,
                   (cx + r * 0.72) * SS, (cy + r * 0.72) * SS], a0, a1, fill=(38, 28, 24, 95), width=4 * SS)

    body = body.filter(ImageFilter.GaussianBlur(9 * SS))
    alpha = body.getchannel("A")
    fade = Image.new("L", alpha.size, 255)
    fdraw = ImageDraw.Draw(fade)
    fdraw.rectangle([0, int(h * 0.76 * SS), w * SS, h * SS], fill=72)
    fade = fade.filter(ImageFilter.GaussianBlur(28 * SS))
    body.putalpha(Image.composite(alpha, Image.new("L", alpha.size, 0), fade))
    image.alpha_composite(body)
    return image


def natural_gas_wisp(kind):
    """Consistent toxic yellow-green natural gas cloud wisp, 512x256."""
    w, h = 512, 256
    image = _canvas(w, h)
    shapes = {
        0: [(32, 176), (132, 198), (248, 144), (366, 86), (446, 108), (456, 160), (406, 168)],
        1: [(28, 84), (126, 62), (222, 118), (320, 178), (420, 164), (470, 112), (440, 74), (400, 96)],
        2: [(28, 142), (120, 102), (224, 126), (304, 182), (384, 192), (458, 146), (478, 92)],
    }[kind]

    vapor = _canvas(w, h)
    vdraw = ImageDraw.Draw(vapor)
    path = _curve(shapes, steps=16)
    n = len(path)
    widths_halo = [max(26.0, 102.0 * (1 - 0.55 * i / (n - 1))) for i in range(n)]
    _brush(vdraw, _fine(path), _fine(widths_halo, True), (146, 204, 42, 138))
    image.alpha_composite(vapor.filter(ImageFilter.GaussianBlur(22 * SS)))

    core = _canvas(w, h)
    cdraw = ImageDraw.Draw(core)
    widths = [max(14.0, 56.0 * (1 - 0.62 * i / (n - 1))) for i in range(n)]
    _brush(cdraw, _fine(path), _fine(widths, True), (184, 240, 56, 178))
    top = [(x - 3, y - 5) for x, y in path]
    _brush(cdraw, _fine(top), _fine([ww * 0.44 for ww in widths], True), (224, 255, 118, 190))
    image.alpha_composite(core.filter(ImageFilter.GaussianBlur(7 * SS)))
    return image


def soot_dust_speck(kind):
    """Dark chunky soot/ash particle with crisp ink outline, 128x128."""
    rng = random.Random(200 + kind)
    image = _canvas(128, 128)
    draw = ImageDraw.Draw(image)
    pts = []
    n_pts = 9
    for i in range(n_pts):
        a = i * math.tau / n_pts
        r = rng.randint(36, 52)
        pts.append((64 + r * math.cos(a), 64 + r * math.sin(a)))
    pts_s = [(x * SS, y * SS) for x, y in pts]
    draw.polygon(pts_s, fill=(44, 38, 36, 255), outline=INK, width=7 * SS)
    # Subtle dark ash highlight & inner grain
    draw.ellipse([38 * SS, 34 * SS, 68 * SS, 58 * SS], fill=(82, 72, 68, 255))
    draw.ellipse([66 * SS, 64 * SS, 84 * SS, 80 * SS], fill=(22, 18, 18, 255))
    return image


def spark_flash():
    """Radial orange-gold starburst spark/explosion sprite, 320x320."""
    image = _canvas(320, 320)
    draw = ImageDraw.Draw(image)
    cx, cy = 160, 160
    outer = []
    inner = []
    for i in range(20):
        a = i * math.tau / 20
        r_out = (146 if i % 4 == 0 else 112) if i % 2 == 0 else 48
        r_in = r_out * 0.68
        outer.append(((cx + r_out * math.cos(a)) * SS, (cy + r_out * math.sin(a)) * SS))
        inner.append(((cx + r_in * math.cos(a)) * SS, (cy + r_in * math.sin(a)) * SS))
    draw.polygon(outer, fill=(255, 118, 28, 255), outline=(64, 24, 12, 255), width=6 * SS)
    draw.polygon(inner, fill=(255, 212, 72, 255))
    draw.ellipse([(cx - 40) * SS, (cy - 40) * SS, (cx + 40) * SS, (cy + 40) * SS], fill=(255, 250, 224, 255))
    return image


def spark_glow():
    """Soft radial warm orange-amber glow halo, 256x256."""
    image = _canvas(256, 256)
    draw = ImageDraw.Draw(image)
    for r, col in ((112, (255, 96, 20, 125)), (76, (255, 168, 46, 185)), (40, (255, 232, 136, 225))):
        draw.ellipse([(128 - r) * SS, (128 - r) * SS, (128 + r) * SS, (128 + r) * SS], fill=col)
    return image.filter(ImageFilter.GaussianBlur(16 * SS))


def fireball(kind):
    """Layered cartoon explosion fireball: crimson rim, orange blast body, white-yellow hot core, 384x384."""
    rng = random.Random(300 + kind)
    w = 384
    image = _canvas(w, w)
    halo = _canvas(w, w)
    hdraw = ImageDraw.Draw(halo)
    lobes = [(192 + rng.randint(-26, 26), 192 + rng.randint(-26, 26), 108)]
    for i in range(7):
        a = i * math.tau / 7 + kind * 0.45
        dist = rng.uniform(52, 86)
        lobes.append((192 + dist * math.cos(a), 192 + dist * math.sin(a), rng.uniform(54, 78)))
    for cx, cy, r in lobes:
        hdraw.ellipse([(cx - r * 1.25) * SS, (cy - r * 1.25) * SS,
                       (cx + r * 1.25) * SS, (cy + r * 1.25) * SS], fill=(235, 58, 16, 175))
    image.alpha_composite(halo.filter(ImageFilter.GaussianBlur(14 * SS)))

    body = _canvas(w, w)
    bdraw = ImageDraw.Draw(body)
    for cx, cy, r in lobes:
        bdraw.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], fill=(255, 114, 24, 248))
    for cx, cy, r in lobes[:5]:
        rr = r * 0.72
        bdraw.ellipse([(cx - rr) * SS, (cy - rr) * SS, (cx + rr) * SS, (cy + rr) * SS], fill=(255, 198, 52, 250))
    bdraw.ellipse([116 * SS, 116 * SS, 268 * SS, 268 * SS], fill=(255, 248, 196, 255))
    for i in range(6):
        a = i * math.tau / 6 + kind * 0.3
        bdraw.arc([(192 - 115) * SS, (192 - 115) * SS, (192 + 115) * SS, (192 + 115) * SS],
                  math.degrees(a), math.degrees(a) + 38, fill=(142, 32, 10, 170), width=5 * SS)
    image.alpha_composite(body.filter(ImageFilter.GaussianBlur(1.4 * SS)))
    return image


def shockwave():
    """Radial expanding explosion blast wave ring, 384x384."""
    w = 384
    image = _canvas(w, w)
    glow = _canvas(w, w)
    gdraw = ImageDraw.Draw(glow)
    gdraw.ellipse([26 * SS, 26 * SS, 358 * SS, 358 * SS], outline=(255, 168, 48, 220), width=26 * SS)
    image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(9 * SS)))
    draw = ImageDraw.Draw(image)
    draw.ellipse([36 * SS, 36 * SS, 348 * SS, 348 * SS], outline=(255, 244, 190, 245), width=12 * SS)
    return image


def debris(kind):
    """Inked flying explosion shards: 0=red brick, 1=timber splinter, 2=glowing ember, 160x160."""
    image = _canvas(160, 160)
    draw = ImageDraw.Draw(image)
    if kind == 0:
        pts = [(26, 46), (118, 28), (138, 86), (108, 132), (34, 116)]
        draw.polygon([(x * SS, y * SS) for x, y in pts], fill=(166, 68, 46, 255), outline=INK, width=6 * SS)
        draw.line([(36 * SS, 52 * SS), (114 * SS, 38 * SS)], fill=(214, 108, 78, 255), width=5 * SS)
    elif kind == 1:
        pts = [(16, 62), (144, 40), (148, 72), (104, 96), (22, 106)]
        draw.polygon([(x * SS, y * SS) for x, y in pts], fill=(136, 92, 52, 255), outline=INK, width=6 * SS)
        draw.line([(28 * SS, 74 * SS), (128 * SS, 56 * SS)], fill=(182, 132, 82, 255), width=4 * SS)
    else:
        draw.ellipse([28 * SS, 28 * SS, 132 * SS, 132 * SS], fill=(255, 112, 24, 220))
        draw.ellipse([48 * SS, 48 * SS, 112 * SS, 112 * SS], fill=(255, 232, 124, 255))
    return image


def white_flash():
    """Full-frame white-amber explosion flash overlay card, 128x128."""
    image = _canvas(128, 128)
    draw = ImageDraw.Draw(image)
    draw.rectangle([0, 0, 128 * SS, 128 * SS], fill=(255, 248, 228, 255))
    return image


def draw(folder):
    for kind in range(3):
        _save(thick_smoke_plume(kind), f"thick_smoke_plume_{kind}", folder)
        _save(natural_gas_wisp(kind), f"natural_gas_wisp_{kind}", folder)
        _save(fireball(kind), f"fireball_{kind}", folder)
        _save(debris(kind), f"debris_{kind}", folder)
    for kind in range(2):
        _save(soot_dust_speck(kind), f"soot_dust_speck_{kind}", folder)
    _save(spark_flash(), "spark_flash", folder)
    _save(spark_glow(), "spark_glow", folder)
    _save(shockwave(), "shockwave", folder)
    _save(white_flash(), "white_flash", folder)
