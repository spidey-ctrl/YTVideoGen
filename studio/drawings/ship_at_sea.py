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

The `flat` option (opt-in; see studio/blender/ship_at_sea.py) adds drawings for a sea made of flat inked cards, in the
same flat banded style as clapham_pond, with nothing pitched or tipped:

    ship_at_sea_flat_wave_<weather>_<k>.png    1024x512 tiles, k = 0 (far, pale) to 7 (near, dark): a wavy ink line on top
                                               of bands of water that tile sideways; storm tiles have big peaked swells
                                               with white caps, day tiles gentle swells with small foam curls
    ship_at_sea_flat_patch.png                 1024x256: the calm, glossy pale-gold patch of oil, soft at the edge
    ship_at_sea_flat_wall.png                  1024x384: a front face of a stone quay with a lighter cap, tiles sideways
    ship_at_sea_flat_rail.png                  1024x320: a wooden deck rail with posts and two bars, tiles sideways
    ship_at_sea_flat_deck.png                  1024x256: deck planks, tiles sideways
    ship_at_sea_flat_hull.png                  1024x640: the outer side of a ship: a wooden rail along the top, dark planking
                                               with a pale wale and a dark gun port, tiles sideways
    ship_at_sea_barrel.png (360x440) / _coil.png (300x150)   a wooden barrel and a coil of rope
"""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

from studio.drawings.otto import INK, SS, box, canvas, curve, line, pts, save, shape, smooth

SHIP_AFLOAT = 814  # the row where the afloat ship meets the water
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


def ship(storm, afloat=False, crew=True):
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
    if afloat:  # sails that read as sails from far off
        spec = ((640, (250, 540), (1, 165)), (930, (320, 540), (1, 130)), (330, (370, 540), (1, 105)))
    for mx, (ya, yb), (n, half) in spec:
        if storm:
            _sail(image, mx - half, mx + half, ya, yb, 58 if afloat else 14)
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
    jib = [(1394, 574), (975, 262), (1060, 596)] if afloat else [(1260, 616), (1384, 584), (1290, 520)]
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
    if not crew:
        return image
    d = ImageDraw.Draw(image)
    shirts = ((52, 82, 150, 255), (190, 58, 52, 255), (240, 238, 232, 255), (52, 82, 150, 255), (190, 58, 52, 255))
    caps = ((190, 58, 52, 255), (52, 82, 150, 255), (190, 58, 52, 255), (232, 232, 228, 255), (52, 82, 150, 255))
    for k, x in enumerate((540, 640, 760, 870, 960)):
        reach = (HAND[0] - 10, HAND[1] + 6) if k == 4 else None
        _sailor(d, x, deck - 6 if x < 700 else deck - 2, shirts[k], caps[k], lean=(12 if k == 4 else 0), reach=reach)
    for x in (280, 360):  # two on the raised stern
        _sailor(d, x, 556, (240, 238, 232, 255) if x == 280 else (190, 58, 52, 255), (52, 82, 150, 255))
    return image


def ship_afloat(crew=True):
    """The storm ship under full lower sails, cut along a wavy waterline so that it sits in the water."""
    image = ship(True, afloat=True, crew=crew)
    water = [(x, SHIP_AFLOAT + 5 * math.sin(x / 47) + 3 * math.sin(x / 19)) for x in range(0, 1401, 10)]
    ImageDraw.Draw(image).polygon(pts(water + [(1400, 1100), (0, 1100)]), fill=(0, 0, 0, 0))
    line(ImageDraw.Draw(image), [p for p in water if 205 <= p[0] <= 1085], 9)
    return image


def rigging_clean():
    """2048x2048 backdrop for the deck: a mast at the right and shrouds with rungs that run down to the rail (the
    picture's foot). Nothing hangs loose and no rope stops in mid-air."""
    image = Image.new("RGBA", (2048 * SS, 2048 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(image)
    mast = 1925
    line(d, [(mast, 2048), (mast, 0)], 74)
    line(d, [(mast, 2048), (mast, 0)], 54, WOOD)
    line(d, [(mast - 16, 2048), (mast - 16, 0)], 12, WOOD_LIGHT)
    top = 900
    feet = (1275, 1430)
    for foot in feet:
        line(d, [(mast - 20, top), (foot, 2048)], 17)
        line(d, [(mast - 20, top), (foot, 2048)], 8, ROPE)
    for y in range(1340, 2000, 96):
        u = (y - top) / (2048 - top)
        a, b = (mast - 20 + (foot - mast + 20) * u for foot in feet)
        line(d, [(a, y), (b, y)], 11)
        line(d, [(a, y), (b, y)], 5, ROPE)
    return image.resize((2048, 2048), Image.Resampling.LANCZOS)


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


def boat_afloat():
    """The rowing boat cut along a wavy waterline, with a few strokes of water and its reflection under it."""
    hull = boat()
    wide, high = hull.size
    water = [(x, 172 + 4 * math.sin(x / 31) + 2 * math.sin(x / 13)) for x in range(0, 501, 10)]
    ImageDraw.Draw(hull).polygon(pts(water + [(500, 240), (0, 240)]), fill=(0, 0, 0, 0))
    line(ImageDraw.Draw(hull), [p for p in water if 78 <= p[0] <= 422], 9)
    image = canvas(500, 320)
    under = hull.crop((0, 0, wide, 172 * SS)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    under.putalpha(under.getchannel("A").point(lambda a: a * 2 // 5))
    under = under.crop((0, 0, wide, 108 * SS))
    image.alpha_composite(under, (0, 176 * SS))
    for y in (196, 222, 250):  # ripples break the reflection
        ImageDraw.Draw(image).rectangle(box(0, y, 500, y + 7), fill=(0, 0, 0, 0))
    image.alpha_composite(hull, (0, 0))
    draw = ImageDraw.Draw(image)
    for x0, x1, y in ((30, 130, 182), (370, 480, 180), (150, 330, 192), (90, 200, 238), (300, 420, 266)):
        line(draw, [(x0, y), (x1, y)], 5, (226, 244, 248, 255))
    return image


def rail_open():
    """1080x1920, a whole 540 x 960 frame: the ship's top rail from the left edge to an opening at the middle, a
    stanchion head standing on it, the rail taking up again at the far right, and the deck along the foot."""
    image = canvas(540, 960)
    draw = ImageDraw.Draw(image)

    def beam(x0, y0, x1, y1, face, width=7):
        draw.rounded_rectangle(box(x0, y0, x1, y1), radius=7 * SS, fill=face, outline=INK, width=width * SS)

    for x0, x1 in ((22, 66), (248, 292), (500, 544)):  # posts down to the deck
        beam(x0, 350, x1, 850, WOOD)
        line(draw, [(x0 + 11, 376), (x0 + 11, 830)], 6, WOOD_LIGHT)
        line(draw, [(x1 - 10, 376), (x1 - 10, 830)], 7, WOOD_DARK)
    for x0, x1 in ((-30, 304), (484, 570)):
        beam(x0, 334, x1, 378, WOOD)
        beam(x0, 334, x1, 352, WOOD_LIGHT)
        line(draw, [(max(x0, 0) + 30, 366), (x1 - 40, 366)], 4, WOOD_DARK)
    draw.ellipse(box(122, 328, 292, 346), fill=WOOD_DARK)  # the jar's contact shadow
    beam(84, 242, 128, 340, WOOD)  # the stanchion head the jar is wedged against
    beam(76, 232, 136, 258, WOOD_LIGHT)
    line(draw, [(95, 268), (95, 326)], 6, WOOD_LIGHT)
    for k, y in enumerate(range(822, 960, 44)):  # deck planks
        beam(-20, y, 560, y + 46, (150, 106, 66, 255) if k % 2 else (168, 120, 76, 255), 5)
        line(draw, [(90 + 170 * (k % 3), y), (90 + 170 * (k % 3), y + 46)], 5)
    return image


def rail_gate():
    """rail_open with the gap framed as a gangway: a capped rail end and a tall newel post with a ball cap."""
    image = rail_open()
    draw = ImageDraw.Draw(image)

    def beam(x0, y0, x1, y1, face, width=7):
        draw.rounded_rectangle(box(x0, y0, x1, y1), radius=7 * SS, fill=face, outline=INK, width=width * SS)

    beam(278, 326, 301, 386, WOOD_LIGHT)  # the near end of the rail is capped, clear of the oil
    for x in (476,):
        beam(x, 286, x + 44, 850, WOOD)
        line(draw, [(x + 11, 312), (x + 11, 830)], 6, WOOD_LIGHT)
        line(draw, [(x + 34, 312), (x + 34, 830)], 7, WOOD_DARK)
        beam(x - 7, 272, x + 51, 298, WOOD_LIGHT)
        draw.ellipse(box(x - 1, 226, x + 45, 274), fill=WOOD, outline=INK, width=7 * SS)
        draw.ellipse(box(x + 8, 234, x + 22, 248), fill=WOOD_LIGHT)
    for k, y in enumerate(range(822, 960, 44)):  # the deck planks lie over the feet of the posts
        beam(-20, y, 560, y + 46, (150, 106, 66, 255) if k % 2 else (168, 120, 76, 255), 5)
        line(draw, [(90 + 170 * (k % 3), y), (90 + 170 * (k % 3), y + 46)], 5)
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


# ---------------------------------------------------------------- the flat sea
FLAT_FAR = {"day": (170, 208, 226), "storm": (112, 134, 148)}
FLAT_NEAR = {"day": (30, 98, 146), "storm": (22, 50, 66)}
FLAT_FOAM = (246, 250, 252, 255)


def _mix(a, b, u):
    return tuple(round(a[i] + (b[i] - a[i]) * u) for i in range(3))


def _edge(base, amp, cycles, phase, peaked):
    """A periodic height line (period 1024 px): swells, peaked crests in a storm. y grows downward."""
    def y(x):
        a = math.tau * cycles * x / 1024 + phase
        s = math.sin(a) + (0.34 * math.sin(2 * a + 0.8) if peaked else 0.0)
        return base - amp * s
    return y


def flat_wave(weather, k, n=8, caps=True):
    """One 1024x512 tile of sea: transparent above its wavy top edge, banded water below."""
    storm = weather == "storm"
    rng = random.Random(100 * (2 if storm else 1) + k)
    u = k / (n - 1)
    body = _mix(FLAT_FAR[weather], FLAT_NEAR[weather], u)
    cycles = 1 if storm else 2
    amp = (38 + 10 * u) if storm else (18 + 6 * u)
    base = 150
    y_of = _edge(base, amp, cycles, (math.pi / 2 - math.tau * 400 / 1024) if storm else rng.uniform(0, 6.28), storm)
    xs = list(range(0, 1025, 8))
    image = Image.new("RGBA", (1024 * SS, 512 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(image)
    top = [(x, y_of(x)) for x in xs]
    # bands: successive offsets of the top edge, each a little darker, so the water reads as flat bands of colour
    offsets = [0, 46, 104, 178, 270] if storm else [0, 36, 82, 140, 220]
    for j, off in enumerate(offsets):
        shade = _mix(body, (0, 12, 34), 0.10 * j) if j else _mix(body, (255, 255, 255), 0.06)
        poly = [(x, y + off * (1.0 + 0.1 * math.sin(x / 90 + j))) for x, y in top] + [(1024, 512), (0, 512)]
        d.polygon(pts(poly), fill=shade + (255,))
    # the ink line along the top edge
    d.line(pts(top), fill=INK, width=int((9 if storm else 7) * SS), joint="curve")
    # light line along the first band
    inner = [(x, y + 20) for x, y in top]
    d.line(pts(inner), fill=_mix(body, (255, 255, 255), 0.45) + (255,), width=int(5 * SS), joint="curve")
    if storm and not caps:  # a thin lip of foam along each crest: no outlined white shapes
        for cx, w in ((400, 92 + 10 * u), (556, 40)):
            lip = [(x, y_of(x) + 9) for x in range(int(cx - w), int(cx + w) + 1, 8)]
            line(d, lip, 9, FLAT_FOAM)
            line(d, [(x, y + 13) for x, y in lip[2:-3]], 4, FLAT_FOAM)
    if storm:  # a white cap on the crest of the swell, with a ragged lower edge
        for cx, w in ((400, 86 + 10 * u), (548, 44)) if caps else ():
            y = y_of(cx)
            cap = smooth([(cx - w, y + 14), (cx - w * 0.45, y - 6), (cx + w * 0.3, y - 8), (cx + w, y + 10), (cx + w * 0.62, y + 28),
                          (cx + w * 0.2, y + 18), (cx - w * 0.15, y + 34), (cx - w * 0.6, y + 24)], steps=6)
            d.polygon(pts(cap), fill=FLAT_FOAM)
            d.line(pts(cap + cap[:1]), fill=INK, width=int(4 * SS), joint="curve")
        for _ in range(7):  # spray curls
            x = rng.randint(30, 990)
            y = y_of(x) + rng.randint(38, 120)
            line(d, curve((x - 36, y), (x - 8, y - 12), (x + 26, y - 4)), 5, FLAT_FOAM)
    else:  # small foam curls and flecks
        for _ in range(8):
            x = rng.randint(30, 990)
            y = y_of(x) + rng.randint(24, 150)
            line(d, curve((x - 28, y + 4), (x, y - 6), (x + 28, y + 4)), 5, FLAT_FOAM)
    return image.resize((1024, 512), Image.Resampling.LANCZOS)


def flat_patch():
    """1024x256: the oil's calm patch seen low over the water: one translucent pale-gold sheen, soft at the edge with no
    outline or white ring, a little brighter at its heart, and a few faint long sheen lines."""
    w, h = 1024, 256
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = image.load()
    for y in range(h):
        for x in range(w):
            dx, dy = (x - w / 2) / (w / 2), (y - h / 2) / (h / 2)
            r = math.hypot(dx, dy)
            if r >= 1:
                continue
            edge = max(0.0, min(1.0, (1 - r) / 0.6))
            alpha = edge * edge * (3 - 2 * edge)
            core = max(0.0, 1 - r / 0.7)
            base = _mix((238, 224, 160), (252, 240, 196), 0.5 * core)
            px[x, y] = base + (round(255 * alpha * 0.62),)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    rng = random.Random(7)
    for k in range(4):
        y = 90 + k * 28
        half = math.sqrt(max(0.0, 1 - ((y - h / 2) / (h / 2)) ** 2)) * w * 0.3
        x0 = w / 2 - half * rng.uniform(0.5, 0.9)
        ld.line([(x0, y), (x0 + half * rng.uniform(0.9, 1.5), y + rng.randint(-2, 2))], fill=(255, 252, 232, 90), width=4)
    image.alpha_composite(layer.filter(ImageFilter.GaussianBlur(2.0)))
    return image


def flat_wall():
    """1024x384: the front face of a stone quay: a pale cap with an ink line, blocks below, tiles sideways."""
    rng = random.Random(61)
    image = Image.new("RGBA", (1024 * SS, 384 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(image)
    d.rectangle(box(0, 0, 1024, 384), fill=(112, 112, 118, 255))
    y = 76
    while y < 384:
        h = rng.randint(70, 96)
        x = rng.randint(-120, 0)
        while x < 1024:
            w = rng.randint(130, 230)
            colour = _jitter(rng.choice([(142, 140, 146), (158, 156, 160), (124, 124, 132)]), 7, rng)
            x1 = x + w
            for dx in (0, 1024):
                d.rectangle(box(x + dx + 4, y + 4, x1 + dx - 4, y + h - 4), fill=colour, outline=INK, width=6 * SS)
            x += w
        y += h
    d.rectangle(box(0, 0, 1024, 76), fill=(192, 190, 194, 255), outline=INK, width=8 * SS)
    d.line(pts([(0, 22), (1024, 22)]), fill=(226, 226, 228, 255), width=8 * SS)
    return image.resize((1024, 384), Image.Resampling.LANCZOS)


def flat_rail():
    """1024x320: a wooden deck rail: a heavy top bar, a lower bar and a post every 256 px; transparent between."""
    image = Image.new("RGBA", (1024 * SS, 320 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(image)
    for x in (64, 320, 576, 832):
        d.rectangle(box(x - 28, 40, x + 28, 320), fill=WOOD, outline=INK, width=8 * SS)
        d.line(pts([(x - 12, 56), (x - 12, 316)]), fill=WOOD_LIGHT, width=6 * SS)
    for y0, y1 in ((0, 70), (176, 214)):
        d.rectangle(box(-10, y0, 1034, y1), fill=WOOD, outline=INK, width=8 * SS)
        d.line(pts([(0, y0 + 14), (1024, y0 + 14)]), fill=WOOD_LIGHT, width=6 * SS)
        d.line(pts([(0, y1 - 12), (1024, y1 - 12)]), fill=WOOD_DARK, width=5 * SS)
    return image.resize((1024, 320), Image.Resampling.LANCZOS)


def flat_hull():
    """1024x640: the outside of a ship's side: a rail on top (posts and bars) over dark planking with a wale and a gun port."""
    rng = random.Random(63)
    image = Image.new("RGBA", (1024 * SS, 640 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(image)
    d.rectangle(box(0, 150, 1024, 640), fill=(98, 66, 42, 255))
    for k in range(7):  # planking
        y = 150 + k * 74
        d.rectangle(box(-4, y, 1028, y + 74), fill=_jitter(rng.choice([(98, 66, 42), (112, 76, 48), (86, 58, 38)]), 6, rng),
                    outline=INK, width=6 * SS)
        for _ in range(2):
            x = rng.randint(0, 1024)
            d.line(pts([(x, y), (x, y + 74)]), fill=INK, width=6 * SS)
    d.rectangle(box(-4, 330, 1028, 372), fill=(214, 170, 84, 255), outline=INK, width=8 * SS)  # a pale wale
    d.line(pts([(0, 342), (1024, 342)]), fill=(244, 214, 128, 255), width=6 * SS)
    d.rectangle(box(392, 424, 632, 524), fill=(24, 20, 20, 255), outline=INK, width=8 * SS)  # a gun port
    for x in (64, 320, 576, 832):  # rail posts
        d.rectangle(box(x - 22, 40, x + 22, 150), fill=WOOD, outline=INK, width=7 * SS)
    d.rectangle(box(-10, 0, 1034, 52), fill=WOOD, outline=INK, width=8 * SS)
    d.line(pts([(0, 14), (1024, 14)]), fill=WOOD_LIGHT, width=6 * SS)
    d.rectangle(box(-10, 96, 1034, 130), fill=WOOD, outline=INK, width=7 * SS)
    return image.resize((1024, 640), Image.Resampling.LANCZOS)


def flat_deck():
    """1024x256: deck planks seen edge-on from a low view, tiles sideways."""
    rng = random.Random(62)
    image = Image.new("RGBA", (1024, 256), (150, 106, 66, 255))
    d = ImageDraw.Draw(image)
    for k in range(4):
        y = k * 64
        d.rectangle([0, y, 1024, y + 64], fill=_jitter(rng.choice([(150, 106, 66), (168, 120, 76), (136, 94, 58)]), 6, rng), outline=INK, width=6)
        for _ in range(4):
            x = rng.randint(0, 1000)
            line(d, [(x, y + 18), (x + rng.randint(40, 120), y + 20)], 3, (110, 74, 44, 255))
        for _ in range(2):
            x = rng.randint(0, 1024)
            d.line([(x, y), (x, y + 64)], fill=INK, width=6)
    return image


def barrel():
    """360x440: an upright wooden barrel with iron hoops."""
    image = canvas(360, 440)
    body = [(70, 30), (290, 30), (338, 150), (344, 230), (338, 320), (290, 410), (70, 410), (22, 320), (16, 230), (22, 150)]
    d = shape(image, body, (148, 100, 58, 255), 15, shade=WOOD_DARK, light=WOOD_LIGHT)
    for x in (120, 180, 240):
        line(d, curve((x, 36), (x + (x - 180) * 0.12, 220), (x, 404)), 5, WOOD_DARK)
    for y in (96, 340):
        line(d, curve((34, y), (180, y + 18), (326, y)), 20, INK)
        line(d, curve((34, y), (180, y + 18), (326, y)), 12, (96, 98, 106, 255))
    top = [(70, 30), (130, 14), (230, 14), (290, 30), (230, 48), (130, 48)]
    shape(image, top, (120, 82, 48, 255), 12)
    return image


def cask():
    """360x900: a tall cask seen close, its head like the barrel's and its foot left out of the frame."""
    image = canvas(360, 900)
    body = [(70, 30), (290, 30), (336, 150), (350, 390), (338, 650), (312, 900), (48, 900), (22, 650), (10, 390), (24, 150)]
    d = shape(image, body, (148, 100, 58, 255), 15, shade=WOOD_DARK, light=WOOD_LIGHT)
    for x in (120, 180, 240):
        line(d, curve((x, 36), (x + (x - 180) * 0.3, 420), (x, 900)), 5, WOOD_DARK)
    for y in (96, 340, 640):
        wide = 146 if y == 96 else 166 if y == 340 else 156
        line(d, curve((180 - wide, y), (180, y + 18), (180 + wide, y)), 20, INK)
        line(d, curve((180 - wide, y), (180, y + 18), (180 + wide, y)), 12, (96, 98, 106, 255))
    top = [(70, 30), (130, 14), (230, 14), (290, 30), (230, 48), (130, 48)]
    shape(image, top, (120, 82, 48, 255), 12)
    return image


def cask_wide():
    """900x1200: a broad cask seen close, its wide head a shelf to set things on and slide them along; the foot is
    left out of the frame."""
    image = canvas(900, 1200)
    body = [(20, 70), (880, 70), (896, 240), (900, 560), (870, 940), (830, 1200), (70, 1200), (30, 940), (0, 560), (4, 240)]
    d = shape(image, body, (148, 100, 58, 255), 15, shade=WOOD_DARK, light=WOOD_LIGHT)
    for x in (150, 300, 450, 600, 750):
        line(d, curve((x, 112), (x + (x - 450) * 0.16, 600), (x, 1200)), 5, WOOD_DARK)
    for y in (190, 560, 960):
        line(d, curve((8, y), (450, y + 44), (892, y)), 30, INK)
        line(d, curve((8, y), (450, y + 44), (892, y)), 18, (96, 98, 106, 255))
    d.ellipse(box(20, 12, 880, 132), fill=(178, 128, 78, 255), outline=INK, width=13 * SS)
    d.ellipse(box(60, 26, 840, 118), outline=WOOD_DARK, width=6 * SS)
    for x in (230, 390, 540, 690):
        line(d, [(x, 30 + abs(x - 450) * 0.05), (x, 116 - abs(x - 450) * 0.05)], 4, WOOD_DARK)
    return image


def edge_rig():
    """540x960, laid over the whole frame: a mast at each far edge with short shrouds that run outward, so that the
    sky between two heads stays plain."""
    image = canvas(540, 960)
    d = ImageDraw.Draw(image)
    for mast, out in ((14, -1), (522, 1)):
        for foot in (mast + out * 34, mast + out * 62):
            line(d, [(mast, 110), (foot, 720)], 9)
            line(d, [(mast, 110), (foot, 720)], 4, ROPE)
        line(d, [(mast, 960), (mast, 0)], 26)
        line(d, [(mast, 960), (mast, 0)], 16, WOOD)
        line(d, [(mast - 4, 960), (mast - 4, 0)], 4, WOOD_LIGHT)
    return image


def bulwark():
    """540x960, laid over the whole frame: the top plank of the ship's side along its foot, nearest the viewer."""
    image = canvas(540, 960)
    shape(image, [(-20, 912), (560, 912), (560, 990), (-20, 990)], WOOD, 8, round_=False)
    d = ImageDraw.Draw(image)
    line(d, [(0, 922), (540, 922)], 7, WOOD_LIGHT)
    line(d, [(0, 946), (540, 946)], 4, WOOD_DARK)
    return image


def coil():
    """300x150: a flat coil of rope."""
    image = canvas(300, 150)
    for k, (w, h, col) in enumerate(((270, 120, ROPE), (210, 90, (122, 92, 60, 255)), (140, 56, ROPE))):
        cx, cy = 150, 78 - k * 6
        pointsx = [(cx + w / 2 * math.cos(a * math.tau / 24), cy + h / 2 * math.sin(a * math.tau / 24)) for a in range(24)]
        shape(image, pointsx, col, 10)
    return image


def draw(folder):
    sky(False).save(folder / "ship_at_sea_sky_day.png")
    sky(True).save(folder / "ship_at_sea_sky_storm.png")
    save(ship(False), folder / "ship_at_sea_ship.png")
    save(ship(True), folder / "ship_at_sea_ship_storm.png")
    save(ship_afloat(), folder / "ship_at_sea_ship_storm_afloat.png")
    save(ship_afloat(crew=False), folder / "ship_at_sea_ship_storm_nocrew_afloat.png")
    save(boat_afloat(), folder / "ship_at_sea_boat_afloat.png")
    save(rail_open(), folder / "ship_at_sea_rail_open.png")
    save(rail_gate(), folder / "ship_at_sea_rail_gate.png")
    rigging_clean().save(folder / "ship_at_sea_rigging_clean.png")
    save(boat(), folder / "ship_at_sea_boat.png")
    stone().save(folder / "ship_at_sea_stone.png")
    planks().save(folder / "ship_at_sea_planks.png")
    planks(True).save(folder / "ship_at_sea_hull.png")
    rigging().save(folder / "ship_at_sea_rigging.png")
    for weather in ("day", "storm"):
        for k in range(8):
            flat_wave(weather, k).save(folder / f"ship_at_sea_flat_{'wave'}_{weather}_{k}.png")
            if weather == "storm":  # opt-in: foam lips in place of outlined caps
                flat_wave(weather, k, caps=False).save(folder / f"ship_at_sea_flat_wave_plain_{weather}_{k}.png")
    flat_patch().save(folder / "ship_at_sea_flat_patch.png")
    flat_wall().save(folder / "ship_at_sea_flat_wall.png")
    flat_rail().save(folder / "ship_at_sea_flat_rail.png")
    flat_deck().save(folder / "ship_at_sea_flat_deck.png")
    flat_hull().save(folder / "ship_at_sea_flat_hull.png")
    save(barrel(), folder / "ship_at_sea_barrel.png")
    save(coil(), folder / "ship_at_sea_coil.png")
    save(cask(), folder / "ship_at_sea_cask.png")
    save(cask_wide(), folder / "ship_at_sea_cask_wide.png")
    save(edge_rig(), folder / "ship_at_sea_edge_rig.png")
    save(bulwark(), folder / "ship_at_sea_bulwark.png")
