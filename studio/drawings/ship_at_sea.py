"""Drawings for ship_at_sea: skies, an old wooden sailing ship with small sailors on deck, a small boat, stone and
plank tiles and a rigging backdrop. Same flat ink-outlined style as clapham_pond and derwent_water.

    ship_at_sea_sky_day.png / _sky_storm.png   2048x1024 skies (bright blue with flat white clouds; dark slate, heavy)
    ship_at_sea_ship.png / _ship_storm.png     1400x1100, 100 px to the metre, waterline at y 800, bow to the right.
                                               Sails full (day) or reefed (storm). Small sailors stand on deck, and
                                               one leans out at the rail with his arm out (his fist is HAND below)
    ship_at_sea_boat.png                       500x240 small clinker rowing boat, 100 px to the metre
    ship_at_sea_stone.png / _planks.png / _hull.png   512x512 tiles of paving stones, deck planks and the ship's side
    ship_at_sea_rigging.png                    2048x2048 backdrop for the deck: a mast with a square sail and the
                                               ratlines, ropes and blocks round it, on transparent
"""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

from studio.drawings.otto import INK, SS, box, canvas, curve, line, pts, save, shape, smooth

HAND = (1005, 560)  # where the leaning sailor's fist is, in the ship card's pixels (y down)
WATERLINE = 800

WOOD = (126, 84, 50, 255)
WOOD_DARK = (74, 46, 28, 255)
WOOD_LIGHT = (176, 124, 76, 255)
CANVAS = (240, 230, 198, 255)
CANVAS_SHADE = (196, 184, 148, 255)
CANVAS_DARK = (150, 138, 108, 255)
ROPE = (96, 72, 48, 255)
GOLD = (222, 176, 66, 255)


def _jitter(color, amount, rng):
    d = rng.randint(-amount, amount)
    return tuple(max(0, min(255, v + d)) for v in color[:3]) + (255,)


def sky(storm):
    """2048x1024: the lower band is the horizon colour; many small flat clouds (white puffs by day, dark slate banks
    with lighter tops in a storm), soft-edged so that a huge card does not show a heavy outline."""
    rng = random.Random(41 if storm else 40)
    image = Image.new("RGBA", (2048, 1024), (0, 0, 0, 255))
    draw = ImageDraw.Draw(image)
    top, bottom = ((70, 78, 100), (172, 178, 190)) if storm else ((96, 160, 214), (226, 238, 244))
    for y in range(1024):
        u = (y / 1023) ** (1.1 if storm else 1.5)
        draw.line([(0, y), (2048, y)], fill=tuple(round(top[i] + (bottom[i] - top[i]) * u) for i in range(3)) + (255,))
    layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    count = 90 if storm else 34
    for _ in range(count):
        cx, cy = rng.randint(0, 2048), rng.randint(300 if storm else 420, 900)
        size = rng.randint(34, 90) if storm else rng.randint(26, 64)
        blobs = [(cx + rng.randint(-size, size), cy + rng.randint(-size // 6, size // 8), rng.randint(size // 3, size // 2))
                 for _ in range(6)]
        body, under = (((92, 98, 118, 255), (58, 62, 80, 255)) if storm else ((252, 252, 250, 255), (210, 224, 238, 255)))
        for x, y, r in blobs:
            ld.ellipse([x - r, y - r // 2, x + r, y + r // 2], fill=body)
        for x, y, r in blobs:
            ld.ellipse([x - r + 8, y + 2, x + r - 8, y + r // 2 - 2], fill=under)
    image.alpha_composite(layer.filter(ImageFilter.GaussianBlur(2)))
    return image


def _sailor(draw, x, base, shirt, cap, lean=0.0, reach=None):
    """A small sailor, about 150 px tall, standing on y = base. reach: where his arm ends (the fist), or None."""
    h = 150
    body = [(x - 20, base - 70), (x + 20, base - 70), (x + 24 + lean, base - 112), (x - 24 + lean, base - 112)]
    line(draw, [(x - 12, base), (x - 12, base - 70)], 15)
    line(draw, [(x - 12, base), (x - 12, base - 70)], 9, (54, 50, 66, 255))
    line(draw, [(x + 12, base), (x + 12, base - 70)], 15)
    line(draw, [(x + 12, base), (x + 12, base - 70)], 9, (54, 50, 66, 255))
    draw.polygon(pts(body), fill=shirt, outline=INK)
    line(draw, body + body[:1], 5)
    for k in range(3):  # stripes on the shirt
        y = base - 80 - k * 12
        line(draw, [(x - 22 + lean * 0.4, y), (x + 22 + lean * 0.4, y)], 4, (250, 246, 238, 255))
    hx, hy = x + lean * 1.3, base - h + 20
    draw.ellipse(box(hx - 18, hy - 18, hx + 18, hy + 18), fill=(246, 206, 176, 255), outline=INK, width=5 * SS)
    draw.ellipse(box(hx - 7, hy - 3, hx - 3, hy + 1), fill=INK)
    draw.ellipse(box(hx + 4, hy - 3, hx + 8, hy + 1), fill=INK)
    draw.pieslice(box(hx - 20, hy - 24, hx + 20, hy + 6), 180, 360, fill=cap, outline=INK, width=4 * SS)
    shoulder = (x + 18 + lean, base - 108)
    if reach:
        elbow = ((shoulder[0] + reach[0]) / 2, (shoulder[1] + reach[1]) / 2 + 10)
        line(draw, [shoulder, elbow, reach], 16)
        line(draw, [shoulder, elbow, reach], 10, shirt)
        draw.ellipse(box(reach[0] - 11, reach[1] - 11, reach[0] + 11, reach[1] + 11), fill=(246, 206, 176, 255), outline=INK,
                     width=4 * SS)
    else:
        end = (x + 26 + lean, base - 66)
        line(draw, [shoulder, end], 16)
        line(draw, [shoulder, end], 10, shirt)
        draw.ellipse(box(end[0] - 8, end[1] - 8, end[0] + 8, end[1] + 8), fill=(246, 206, 176, 255), outline=INK, width=4 * SS)


def _sail(image, x0, x1, ytop, ybot, bulge):
    """A square sail hanging from a yard, belly curved toward the right (the wind blows left to right)."""
    left = [(x0, ytop), (x0 + 6, (ytop + ybot) / 2), (x0 + 14, ybot)]
    pts_ = [(x0, ytop), (x1, ytop), (x1 + bulge * 0.6, (ytop + ybot) / 2), (x1 - 8, ybot - 8),
            ((x0 + x1) / 2, ybot + bulge * 0.35), (x0 + 12, ybot - 6), (x0 + 6, (ytop + ybot) / 2)]
    d = shape(image, pts_, CANVAS, 12, shade=CANVAS_SHADE)
    for k in range(1, 4):  # seams
        x = x0 + (x1 - x0) * k / 4
        line(d, curve((x, ytop + 8), (x + bulge * 0.35, (ytop + ybot) / 2), (x - 6, ybot - 12)), 4, CANVAS_DARK)
    line(d, curve((x0 + 10, ybot - 60), ((x0 + x1) / 2, ybot - 52 + bulge * 0.3), (x1 - 10, ybot - 62)), 4, CANVAS_DARK)
    d.rectangle(box(x0 + (x1 - x0) * 0.58, ytop + (ybot - ytop) * 0.4, x0 + (x1 - x0) * 0.72, ytop + (ybot - ytop) * 0.52),
                fill=CANVAS_SHADE, outline=INK, width=3 * SS)  # a patch


def ship(storm):
    image = canvas(1400, 1100)
    draw = ImageDraw.Draw(image)
    deck = 650
    # masts, behind the sails
    masts = ((330, 270), (640, 110), (930, 200))
    for x, top in masts:
        line(draw, [(x, deck + 4), (x, top)], 28)
        line(draw, [(x, deck + 4), (x, top)], 18, WOOD)
    # sails: three on the main mast, two on the fore, one on the mizzen (storm: only the lowest, reefed)
    spec = ((640, (206, 500), (3, 130)), (930, (270, 520), (3, 110)), (330, (330, 560), (3, 90)))
    if storm:
        spec = ((640, (440, 560), (1, 140)), (930, (470, 570), (1, 100)), (330, (480, 570), (1, 90)))
    for mx, (ya, yb), (n, half) in spec:
        if storm:
            _sail(image, mx - half, mx + half, ya, yb, 14)
            line(draw, [(mx - half - 16, ya), (mx + half + 16, ya)], 18)
            line(draw, [(mx - half - 16, ya), (mx + half + 16, ya)], 11, WOOD)
        else:
            gap = (yb - ya) / n
            for k in range(n):
                top = ya + k * gap
                width = half - k * 8
                _sail(image, mx - width, mx + width, top + 8, top + gap - 10, 34)
                line(draw, [(mx - width - 14, top), (mx + width + 14, top)], 18)
                line(draw, [(mx - width - 14, top), (mx + width + 14, top)], 11, WOOD)
    # the long hull, bow to the right, with a raised stern at the left
    hull = [(150, 560), (440, 560), (470, 636), (1000, 640), (1250, 596), (1290, 628), (1220, 720), (1060, 806),
            (800, 846), (420, 846), (230, 800), (170, 700)]
    d = shape(image, hull, WOOD, 15, shade=WOOD_DARK, light=WOOD_LIGHT)
    for y in (700, 750, 800):  # planking
        line(d, curve((190, y - 4), (500, y + 6), (800, y + 14), (1100, y), (1220, y - 40)), 5, WOOD_DARK)
    line(d, curve((160, 600), (460, 640), (1000, 650), (1250, 608)), 12, GOLD)
    for x in range(520, 1060, 96):  # gun ports
        d.rounded_rectangle(box(x, 676, x + 44, 716), radius=4 * SS, fill=(34, 26, 24, 255), outline=INK, width=5 * SS)
    for x in (214, 266, 318):  # stern windows
        d.rounded_rectangle(box(x, 590, x + 36, 630), radius=4 * SS, fill=(250, 220, 130, 255), outline=INK, width=5 * SS)
    # rails with posts along the open waist of the deck
    line(d, [(470, 640), (1000, 646)], 12)
    line(d, [(470, 640), (1000, 646)], 7, WOOD_LIGHT)
    for x in range(480, 1000, 52):
        line(d, [(x, 644), (x, 586)], 8)
    line(d, [(470, 588), (1000, 590)], 9)
    line(d, [(470, 588), (1000, 590)], 5, WOOD_LIGHT)
    # the raised stern rail, and a bowsprit with a small jib
    line(d, [(150, 560), (440, 560)], 10)
    line(d, [(1240, 640), (1396, 574)], 14)
    line(d, [(1240, 640), (1396, 574)], 8, WOOD)
    jib = [(1260, 616), (1384, 584), (1290, 520)]
    shape(image, jib, CANVAS, 9, round_=False, shade=CANVAS_SHADE)
    # standing rigging
    d = ImageDraw.Draw(image)
    for (x, top) in masts:
        for target in ((x - 160, deck), (x + 160, deck)):
            line(d, [(x, top + 60), target], 3, ROPE)
    line(d, [(930, 200), (1396, 574)], 3, ROPE)
    line(d, [(640, 110), (330, 270)], 3, ROPE)
    # a red pennant at the main masthead
    flag = [(640, 112), (760, 128), (640, 150)]
    shape(image, flag, (200, 56, 52, 255), 7, round_=False)
    # small sailors along the deck (the near rail is at y 640); the third one leans out with his arm out
    d = ImageDraw.Draw(image)
    shirts = ((52, 82, 150, 255), (190, 58, 52, 255), (240, 238, 232, 255), (52, 82, 150, 255), (190, 58, 52, 255))
    caps = ((190, 58, 52, 255), (52, 82, 150, 255), (190, 58, 52, 255), (232, 232, 228, 255), (52, 82, 150, 255))
    for k, x in enumerate((540, 640, 760, 870, 960)):
        reach = (HAND[0] - 10, HAND[1] + 6) if k == 4 else None
        _sailor(d, x, deck - 6 if x < 700 else deck - 2, shirts[k], caps[k], lean=(12 if k == 4 else 0), reach=reach)
    for x in (280, 360):  # two on the raised stern
        _sailor(d, x, 556, (240, 238, 232, 255) if x == 280 else (190, 58, 52, 255), (52, 82, 150, 255))
    return image


def boat():
    image = canvas(500, 240)
    hull = [(30, 90), (240, 110), (470, 80), (430, 160), (330, 196), (160, 196), (70, 160)]
    d = shape(image, hull, (150, 98, 58, 255), 13, shade=WOOD_DARK, light=WOOD_LIGHT)
    for y in (126, 154):
        line(d, curve((50, y - 14), (240, y + 4), (450, y - 16)), 4, WOOD_DARK)
    line(d, curve((30, 90), (240, 108), (470, 80)), 9, WOOD_LIGHT)
    for x in (150, 280):  # thwarts
        line(d, [(x, 100), (x, 116)], 9)
    line(d, [(250, 100), (390, 32)], 7, WOOD_DARK)  # an oar resting
    return image


def stone():
    rng = random.Random(51)
    image = Image.new("RGBA", (512, 512), (150, 148, 150, 255))
    draw = ImageDraw.Draw(image)
    y = 0
    while y < 512:
        h = rng.randint(70, 110) if y < 400 else 512 - y
        x = rng.randint(-60, 0)
        while x < 512:
            w = rng.randint(100, 190)
            colour = _jitter(rng.choice([(150, 148, 152), (170, 168, 170), (132, 134, 140)]), 8, rng)
            for dx in (0, 512):
                draw.rectangle([x + dx + 4, y + 4, x + dx + w - 4, y + h - 4], fill=colour, outline=INK, width=6)
            x += w
        y += h
    return image


def planks(hull=False):
    """Deck planks, or (hull=True) darker, finer-lined planking for the ship's side."""
    rng = random.Random(53 if hull else 52)
    base = (104, 70, 44, 255) if hull else (150, 106, 66)
    image = Image.new("RGBA", (512, 512), base)
    draw = ImageDraw.Draw(image)
    wide = 3 if hull else 6
    for k in range(8):
        y = k * 64
        colours = [(104, 70, 44), (118, 80, 50), (92, 62, 40)] if hull else [(150, 106, 66), (168, 120, 76), (136, 94, 58)]
        draw.rectangle([0, y, 512, y + 64], fill=_jitter(rng.choice(colours), 6, rng), outline=INK, width=wide)
        for _ in range(3):
            x = rng.randint(0, 512)
            line(draw, [(x, y + 10), (x + rng.randint(30, 90), y + 12)], 3, (110, 74, 44, 255))
        x = rng.randint(0, 512)
        draw.line([(x, y), (x, y + 64)], fill=INK, width=wide)
    return image


def rigging():
    """2048x2048 backdrop for the deck: a thick mast, a big reefed square sail, ratlines, ropes and blocks."""
    image = Image.new("RGBA", (2048 * SS, 2048 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(image)

    def ln(points, w, fill=INK):
        line(d, points, w, fill)

    mast = 760
    ln([(mast, 2048), (mast, 0)], 150)
    ln([(mast, 2048), (mast, 0)], 118, WOOD)
    ln([(mast - 40, 2048), (mast - 40, 0)], 30, WOOD_LIGHT)
    for y in (600, 1180):
        ln([(120, y), (1700, y)], 66)
        ln([(120, y), (1700, y)], 38, WOOD)
    _sail(image, 160, 1660, 620, 1160, 90)
    for k in range(9):  # ratlines: shrouds running from the masthead down to the deck edge with rungs
        pass
    for side, x1 in ((-1, 100), (1, 1700)):
        ln([(mast + side * 30, 120), (x1, 2040)], 12, ROPE)
        ln([(mast + side * 30, 300), (x1 + side * 40, 2040)], 9, ROPE)
        for y in range(1250, 2000, 90):
            u = (y - 120) / (2040 - 120)
            xx = mast + side * 30 + (x1 - mast - side * 30) * u
            xx2 = mast + side * 30 + (x1 + side * 40 - mast - side * 30) * ((y - 300) / (2040 - 300))
            ln([(xx, y), (xx2, y)], 7, ROPE)
    for x in (260, 1500):
        ln([(x, 1180), (x - 40, 1700)], 8, ROPE)
        d.ellipse(box(x - 40, 1690, x + 20, 1760), fill=WOOD, outline=INK, width=8 * SS)
    return image.resize((2048, 2048), Image.Resampling.LANCZOS)


def draw(folder):
    sky(False).save(folder / "ship_at_sea_sky_day.png")
    sky(True).save(folder / "ship_at_sea_sky_storm.png")
    save(ship(False), folder / "ship_at_sea_ship.png")
    save(ship(True), folder / "ship_at_sea_ship_storm.png")
    save(boat(), folder / "ship_at_sea_boat.png")
    stone().save(folder / "ship_at_sea_stone.png")
    planks().save(folder / "ship_at_sea_planks.png")
    planks(True).save(folder / "ship_at_sea_hull.png")
    rigging().save(folder / "ship_at_sea_rigging.png")
