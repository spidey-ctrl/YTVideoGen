"""Drawings for lab_bench: a plain 1890 laboratory, no candles, no wigs, no bookshelves.

    lab_bench_wall.png     2048x1024, 256 px to the metre: a pale grey-green plaster wall with a darker band along the foot,
                           a tall plain sash window with a pale sky, a brass gas lamp on a bracket, and a chalk slate
                           in a wooden frame painted with the year 1890
    lab_bench_dropper.png  200x520, 1000 px to the metre: a clear glass dropper bottle with a black rubber teat on top
    lab_bench_jar.png      300x340: a plain glass jar with a screw lid
    lab_bench_shelf.png    560x900, 1000 px to the metre: three wooden wall shelves with a row of glass bottles and flasks
    lab_bench_jar_solid.png 300x340: the same jar painted opaque, for the close insert
    lab_bench_bottle.png   200x400: a brown glass dropper bottle, black screw cap and rubber teat, a paper label
    lab_bench_still.png    1280x2200: the close insert's wall and bench as one plate, at half size 640x1100 screen pixels
                           (screen u -50..590, v -70..1030), with contact shadows where the slate, bottle and jar stand
"""

from PIL import Image, ImageDraw, ImageFilter

from studio.drawings.numeral_board import slate as _slate
from studio.drawings.otto import INK, SS, WHITE, box, canvas, curve, line, pts, save, shape

WALL = (200, 208, 196, 255)
WALL_SHADE = (172, 182, 172, 255)
DADO = (92, 108, 100, 255)
FRAME = (236, 232, 220, 255)
BRASS = (222, 176, 66, 255)
GLASS = (214, 238, 246, 90)


def wall():
    image = Image.new("RGBA", (2048, 1024), WALL)
    d = ImageDraw.Draw(image)
    d.rectangle([0, 760, 2048, 1024], fill=DADO)  # dado at the foot
    d.rectangle([0, 744, 2048, 772], fill=(60, 76, 70, 255))
    for x in range(0, 2048, 256):  # faint plaster patches
        d.ellipse([x + 40, 160, x + 220, 330], fill=(206, 214, 202, 255))
    # window: tall plain sash (a narrow one, so that a man standing in front of it hides little of it)
    wx0, wy0, wx1, wy1 = 868, 90, 952, 700
    d.rectangle([wx0 - 24, wy0 - 24, wx1 + 24, wy1 + 24], fill=FRAME, outline=INK, width=8)
    d.rectangle([wx0, wy0, wx1, wy1], fill=(206, 226, 240, 255), outline=INK, width=8)
    for y in (wy0 + (wy1 - wy0) // 2,):
        d.rectangle([wx0, y - 10, wx1, y + 10], fill=FRAME, outline=INK, width=6)
    d.rectangle([(wx0 + wx1) // 2 - 8, wy0, (wx0 + wx1) // 2 + 8, wy1], fill=FRAME, outline=INK, width=6)
    d.rectangle([wx0 - 40, wy1 + 24, wx1 + 40, wy1 + 50], fill=FRAME, outline=INK, width=8)  # sill
    # gas lamp bracket and globe (small: about 0.2 m)
    lx = 1010
    d.line([(lx, 400), (lx, 450)], fill=INK, width=12)
    d.line([(lx, 400), (lx, 450)], fill=BRASS, width=6)
    d.line([(lx, 400), (lx + 36, 400)], fill=INK, width=12)
    d.line([(lx, 400), (lx + 36, 400)], fill=BRASS, width=6)
    glow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([lx + 6, 330, lx + 90, 420], fill=(255, 238, 170, 200))
    image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(image)
    d.ellipse([lx + 24, 348, lx + 62, 396], fill=(255, 246, 200, 255), outline=INK, width=6)
    d.rectangle([lx + 31, 394, lx + 55, 408], fill=BRASS, outline=INK, width=5)
    d.rectangle([lx + 31, 338, lx + 55, 350], fill=BRASS, outline=INK, width=5)
    # the slate painted 1890, about 0.4 m wide
    s = _slate().resize((112, 78), Image.Resampling.LANCZOS)
    image.alpha_composite(s, (1150, 350))
    return image


def wall_plain():
    """The same wall with the tall window only: no lamp, no slate, the dado low."""
    image = Image.new("RGBA", (2048, 1024), WALL)
    d = ImageDraw.Draw(image)
    for x in range(0, 2048, 256):
        d.ellipse([x + 40, 160, x + 220, 330], fill=(206, 214, 202, 255))
        d.ellipse([x + 150, 420, x + 260, 520], fill=(194, 202, 190, 255))
    for x in range(64, 2048, 192):  # tongue-and-groove panelling below a rail
        d.line([(x, 690), (x, 1024)], fill=(62, 78, 72, 255), width=8)
    d.rectangle([0, 660, 2048, 1024], outline=DADO, width=2)
    under = Image.new("RGBA", image.size, (92, 108, 100, 255))
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).rectangle([0, 660, 2048, 1024], fill=255)
    image.paste(under, mask=mask)
    d = ImageDraw.Draw(image)
    for x in range(64, 2048, 96):
        d.line([(x, 690), (x, 1024)], fill=(62, 78, 72, 255), width=8)
    d.rectangle([0, 644, 2048, 686], fill=(60, 76, 70, 255), outline=INK, width=6)
    wx0, wy0, wx1, wy1 = 840, 130, 990, 600
    d.rectangle([wx0 - 24, wy0 - 24, wx1 + 24, wy1 + 24], fill=FRAME, outline=INK, width=8)
    d.rectangle([wx0, wy0, wx1, wy1], fill=(206, 226, 240, 255), outline=INK, width=8)
    d.rectangle([wx0, (wy0 + wy1) // 2 - 10, wx1, (wy0 + wy1) // 2 + 10], fill=FRAME, outline=INK, width=6)
    d.rectangle([(wx0 + wx1) // 2 - 8, wy0, (wx0 + wx1) // 2 + 8, wy1], fill=FRAME, outline=INK, width=6)
    d.rectangle([wx0 - 40, wy1 + 24, wx1 + 40, wy1 + 52], fill=FRAME, outline=INK, width=8)
    return image


def lamp():
    """A brass wall gas lamp with a glass globe and its flame."""
    image = canvas(300, 420)
    d = ImageDraw.Draw(image)
    line(d, [(60, 400), (60, 320), (150, 320)], 26)
    line(d, [(60, 400), (60, 320), (150, 320)], 12, BRASS)
    shape(image, [(30, 372), (90, 372), (90, 416), (30, 416)], BRASS, 9, round_=False)
    d = ImageDraw.Draw(image)
    d.ellipse(box(76, 60, 224, 260), fill=(255, 244, 196, 255), outline=INK, width=9 * SS)
    shape(image, [(150, 96), (182, 178), (150, 222), (118, 178)], (255, 178, 46, 255), 7)
    shape(image, [(150, 140), (166, 188), (150, 208), (134, 188)], (255, 240, 170, 255), 0)
    shape(image, [(112, 254), (188, 254), (176, 312), (124, 312)], BRASS, 10, round_=False, shade=(150, 108, 30, 255))
    shape(image, [(116, 46), (184, 46), (196, 76), (104, 76)], BRASS, 9, round_=False)
    return image


def planks():
    """512 x 512, tiles both ways: a scrubbed plank bench top."""
    image = Image.new("RGBA", (512, 512), (156, 112, 72, 255))
    d = ImageDraw.Draw(image)
    rng = __import__("random").Random(6)
    for k in range(4):
        y = k * 128
        d.rectangle([0, y, 512, y + 127], fill=[(156, 112, 72), (166, 120, 78), (148, 104, 66), (160, 116, 74)][k] + (255,))
        for _ in range(9):
            x, gy, length = rng.randrange(380), y + rng.randint(14, 112), rng.randint(60, 130)
            d.line([(x, gy), (x + length, gy + rng.randint(-4, 4))], fill=(118, 80, 48, 255), width=4)
        d.line([(0, y + 2), (512, y + 2)], fill=(70, 46, 28, 255), width=8)
        x = rng.randrange(60, 450)
        d.line([(x, y), (x, y + 128)], fill=(70, 46, 28, 255), width=6)
    return image


def dropper():
    """A glass pipette: a clear tube that narrows to a short blunt nozzle, pale oil inside, a brass collar and a round dark rubber bulb."""
    image = canvas(200, 520)
    tube = [(70, 150), (130, 150), (128, 380), (112, 430), (108, 486), (92, 486), (88, 430), (72, 380)]
    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.polygon(pts(tube), fill=GLASS)
    od.polygon(pts([(76, 300), (124, 300), (122, 378), (108, 424), (92, 424), (78, 378)]), fill=(244, 214, 120, 150))
    image.alpha_composite(overlay)
    d = ImageDraw.Draw(image)
    line(d, tube + tube[:1], 7)
    line(d, [(84, 180), (84, 360)], 5, (255, 255, 255, 200))
    shape(image, [(64, 138), (136, 138), (140, 162), (60, 162)], BRASS, 8, round_=False)
    shape(image, [(70, 14), (130, 14), (150, 70), (140, 130), (60, 130), (50, 70)], (34, 30, 36, 255), 9, shade=(14, 12, 16, 255), light=(96, 90, 104, 255))
    return image


def jar():
    image = canvas(300, 340)
    body = [(60, 90), (240, 90), (262, 160), (262, 290), (240, 326), (60, 326), (38, 290), (38, 160)]
    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    ImageDraw.Draw(overlay).polygon(pts(body), fill=GLASS)
    image.alpha_composite(overlay)
    d = ImageDraw.Draw(image)
    line(d, body + body[:1], 9)
    line(d, [(64, 130), (64, 290)], 7, (255, 255, 255, 190))
    shape(image, [(54, 40), (246, 40), (252, 92), (48, 92)], (150, 152, 160, 255), 10, round_=False, shade=(104, 106, 116, 255))
    return image


def _vessel(image, body, liquid, level):
    """A glass vessel: pale glass, liquid below `level`, an ink outline and a highlight."""
    over = Image.new("RGBA", image.size, (0, 0, 0, 0))
    ImageDraw.Draw(over).polygon(pts(body), fill=(206, 232, 242, 235))
    fill = Image.new("RGBA", image.size, (0, 0, 0, 0))
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).polygon(pts(body), fill=255)
    ImageDraw.Draw(fill).rectangle(box(0, level, 4000, 4000), fill=liquid)
    over.paste(fill, mask=Image.composite(mask, Image.new("L", image.size, 0), fill.split()[3]))
    image.alpha_composite(over)
    d = ImageDraw.Draw(image)
    line(d, body + body[:1], 9)
    xs = [p[0] for p in body]
    ys = [p[1] for p in body]
    line(d, [(min(xs) + 14, ys[0] + (max(ys) - ys[0]) * 0.55), (min(xs) + 14, max(ys) - 18)], 7, (255, 255, 255, 200))


def shelf():
    image = canvas(560, 900)
    wood, shade = (150, 106, 66, 255), (104, 70, 42, 255)
    liquids = ((214, 150, 52, 255), (92, 150, 120, 255), (150, 82, 62, 255), (96, 126, 176, 255), (222, 196, 96, 255))
    k = 0
    for row, foot in enumerate((270, 560, 850)):
        x = 34
        for kind in (("tall", "flask", "squat"), ("flask", "squat", "tall"), ("squat", "tall", "flask"))[row]:
            liquid = liquids[k % len(liquids)]
            k += 1
            if kind == "tall":
                w, h = 108, 210
                neck = [(x + 34, foot - h), (x + 74, foot - h)]
                body = neck + [(x + 74, foot - h + 56), (x + w, foot - h + 90), (x + w, foot), (x, foot), (x, foot - h + 90), (x + 34, foot - h + 56)]
            elif kind == "flask":
                w, h = 164, 200
                body = [(x + 62, foot - h), (x + 102, foot - h), (x + 102, foot - h + 78), (x + w, foot - 22), (x + w - 14, foot),
                        (x + 14, foot), (x, foot - 22), (x + 62, foot - h + 78)]
            else:
                w, h = 140, 150
                body = [(x + 36, foot - h), (x + 104, foot - h), (x + 104, foot - h + 30), (x + w, foot - h + 58), (x + w, foot - 12),
                        (x + w - 12, foot), (x + 12, foot), (x, foot - 12), (x, foot - h + 58), (x + 36, foot - h + 30)]
            _vessel(image, body, liquid, foot - h * 0.45)
            top = [p for p in body if p[1] == foot - h]
            cx = (top[0][0] + top[-1][0]) / 2
            half = (max(p[0] for p in top) - min(p[0] for p in top)) / 2 + 6
            shape(image, [(cx - half, foot - h - 26), (cx + half, foot - h - 26), (cx + half - 4, foot - h + 4), (cx - half + 4, foot - h + 4)],
                  (176, 128, 84, 255) if kind != "squat" else (60, 56, 64, 255), 8, round_=False)
            x += w + 30
        shape(image, [(8, foot), (552, foot), (552, foot + 34), (8, foot + 34)], wood, 10, round_=False, shade=shade)
        d = ImageDraw.Draw(image)
        for bx in (60, 500):
            line(d, [(bx - 20, foot + 34), (bx, foot + 46), (bx + 20, foot + 34)], 9)
    return image


def bottle():
    """A brown dropper bottle: 200 x 400, its base 8 px above the foot."""
    image = canvas(200, 400)
    body = [(76, 120), (124, 120), (126, 156), (176, 200), (180, 370), (160, 392), (40, 392), (20, 370), (24, 200), (74, 156)]
    shape(image, body, (168, 96, 42, 255), 10, shade=(112, 60, 24, 255), light=(214, 142, 74, 255))
    shape(image, [(44, 240), (156, 240), (156, 332), (44, 332)], (246, 240, 220, 255), 8, round_=False)
    d = ImageDraw.Draw(image)
    for y, w in ((268, 76), (292, 60), (312, 68)):
        line(d, [(100 - w / 2, y), (100 + w / 2, y)], 7, (110, 96, 84, 255))
    line(d, [(44, 210), (40, 362)], 9, (255, 226, 190, 220))
    shape(image, [(68, 92), (132, 92), (134, 122), (66, 122)], (46, 42, 48, 255), 8, round_=False)
    shape(image, [(82, 34), (100, 10), (118, 34), (116, 94), (84, 94)], (52, 46, 54, 255), 8, shade=(24, 20, 26, 255), light=(110, 102, 118, 255))
    return image


def still():
    k = 2
    image = Image.new("RGBA", (640 * k, 1100 * k), WALL)
    d = ImageDraw.Draw(image)

    def at(u, v):
        return ((u + 50) * k, (v + 70) * k)

    def rect(u0, v0, u1, v1, fill, width=0):
        d.rectangle([*at(u0, v0), *at(u1, v1)], fill=fill, outline=INK if width else None, width=width * k)

    for u, v, r in ((30, 250, 60), (470, 330, 74), (250, 120, 56), (540, 80, 50)):  # plaster patches
        d.ellipse([*at(u - r, v - r * 0.7), *at(u + r, v + r * 0.7)], fill=(206, 214, 202, 255))
    # the corner of the tall window at the upper left
    rect(-50, -70, 190, 192, FRAME, 4)
    rect(-30, -70, 170, 170, (206, 226, 240, 255), 4)
    rect(66, -70, 78, 170, FRAME, 3)
    rect(-30, 62, 170, 76, FRAME, 3)
    rect(-50, 192, 204, 214, FRAME, 4)
    # the bench: its top, seen a little from above, the lip and the front with two drawers
    rect(-60, 488, 600, 596, (176, 130, 86, 255))
    for v in (522, 558):
        rect(-60, v, 600, v + 3, (118, 80, 48, 255))
    for u, v in ((40, 505), (330, 506), (190, 541), (480, 542), (60, 579), (300, 578)):
        rect(u, v, u + 90, v + 2, (132, 92, 58, 255))
    rect(-60, 486, 600, 492, INK)
    rect(-60, 596, 600, 620, (124, 84, 52, 255), 4)
    rect(-60, 620, 600, 1030, (104, 70, 44, 255))
    for u0 in (-20, 290):
        rect(u0, 644, u0 + 270, 760, (128, 88, 54, 255), 4)
        d.ellipse([*at(u0 + 120, 690), *at(u0 + 150, 716)], fill=BRASS, outline=INK, width=4 * k)
        rect(u0, 784, u0 + 270, 1040, (116, 78, 48, 255), 4)
    # contact shadows
    shadows = Image.new("RGBA", image.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadows)
    for u, v, rx, ry in ((282, 503, 208, 13), (122, 568, 58, 13), (437, 568, 66, 13)):
        sd.ellipse([*at(u - rx, v - ry), *at(u + rx, v + ry)], fill=(40, 24, 14, 150))
    image.alpha_composite(shadows.filter(ImageFilter.GaussianBlur(4 * k)))
    return image


def jar_solid():
    """The jar painted opaque, for the close insert: see-through glass turns to grain there."""
    image = canvas(300, 340)
    body = [(60, 90), (240, 90), (262, 160), (262, 290), (240, 326), (60, 326), (38, 290), (38, 160)]
    shape(image, body, (190, 222, 226, 255), 10, shade=(140, 180, 190, 255), light=(232, 246, 248, 255))
    d = ImageDraw.Draw(image)
    line(d, [(64, 140), (64, 286)], 9, (255, 255, 255, 255))
    line(d, [(70, 250), (230, 250)], 7, (150, 186, 194, 255))
    shape(image, [(54, 40), (246, 40), (252, 92), (48, 92)], (150, 152, 160, 255), 10, round_=False, shade=(104, 106, 116, 255))
    return image


# The corner of the room, painted in the Shot's own screen pixels: u -30..570, v -55..1015, at twice the size.
CORNER_U = 378  # where the back wall meets the side wall


def _screen(image):
    d = ImageDraw.Draw(image)

    def at(u, v):
        return ((u + 30) * 2, (v + 55) * 2)

    def poly(points, fill, width=0):
        p = [at(*q) for q in points]
        d.polygon(p, fill=fill)
        if width:
            d.line(p + p[:2], fill=INK, width=width * 2, joint="curve")

    def stroke(points, width, fill=INK):
        d.line([at(*q) for q in points], fill=fill, width=int(width * 2), joint="curve")

    return d, at, poly, stroke


def corner_back():
    """The back wall with the tall window and the gas lamp, and the side wall receding to the right with its shelves of
    glass, smaller toward the corner."""
    image = Image.new("RGBA", (1200, 2140), WALL)
    d, at, poly, stroke = _screen(image)

    def side(u, v):  # a height `v` at the corner, followed along the side wall out to u (lines meet at u 80, v 330)
        return 330 + (v - 330) * (u - 80) / (CORNER_U - 80)

    for u, v, r in ((40, 120, 60), (140, 420, 74), (300, 560, 50)):
        d.ellipse([*at(u - r, v - r * 0.7), *at(u + r, v + r * 0.7)], fill=(206, 214, 202, 255))
    # the tall window
    poly([(206, -60), (334, -60), (334, 372), (206, 372)], FRAME, 4)
    poly([(220, -60), (320, -60), (320, 358), (220, 358)], (206, 226, 240, 255), 3)
    poly([(266, -60), (274, -60), (274, 358), (266, 358)], FRAME, 2)
    for v in (78, 218):
        poly([(220, v), (320, v), (320, v + 10), (220, v + 10)], FRAME, 2)
    poly([(196, 372), (344, 372), (344, 392), (196, 392)], FRAME, 4)
    # the back wall's panelling and floor
    poly([(-30, 612), (CORNER_U, 612), (CORNER_U, 790), (-30, 790)], DADO)
    for u in range(-10, CORNER_U, 44):
        stroke([(u, 628), (u, 790)], 3, (62, 78, 72, 255))
    stroke([(-30, 612), (CORNER_U, 612)], 9, (60, 76, 70, 255))
    poly([(-30, 790), (CORNER_U, 790), (570, side(570, 790)), (570, 1015), (-30, 1015)], (116, 92, 70, 255), 3)
    # the side wall, in shadow
    poly([(CORNER_U, -60), (570, -60), (570, side(570, 790)), (CORNER_U, 790)], WALL_SHADE)
    poly([(CORNER_U, 612), (570, side(570, 612)), (570, side(570, 790)), (CORNER_U, 790)], (72, 88, 80, 255))
    stroke([(CORNER_U, 612), (570, side(570, 612))], 9, (48, 62, 58, 255))
    stroke([(CORNER_U, -60), (CORNER_U, 790)], 6)
    # three shelves on the side wall, with glass that grows toward the viewer
    liquids = ((214, 150, 52, 255), (92, 150, 120, 255), (150, 82, 62, 255), (96, 126, 176, 255), (222, 196, 96, 255))
    k = 0
    for row, foot in enumerate((196, 320, 452)):
        u0, u1 = 388, 548
        x = u0 + 6
        for n in range(4):
            scale = (x - 80) / (CORNER_U - 80)
            w, h = 22 * scale, (52, 40, 46, 34)[(n + row) % 4] * scale
            y = side(x + w / 2, foot)
            kind = (n + row) % 3
            if kind == 0:  # a tall bottle
                body = [(x + w * 0.34, y - h), (x + w * 0.66, y - h), (x + w * 0.66, y - h * 0.72), (x + w, y - h * 0.56),
                        (x + w, y), (x, y), (x, y - h * 0.56), (x + w * 0.34, y - h * 0.72)]
            elif kind == 1:  # a conical flask
                body = [(x + w * 0.36, y - h), (x + w * 0.64, y - h), (x + w * 0.64, y - h * 0.62), (x + w * 1.1, y - 4),
                        (x + w, y), (x, y), (x - w * 0.1, y - 4), (x + w * 0.36, y - h * 0.62)]
            else:  # a squat jar
                body = [(x + w * 0.2, y - h * 0.8), (x + w * 0.8, y - h * 0.8), (x + w, y - h * 0.62), (x + w, y), (x, y),
                        (x, y - h * 0.62)]
            poly(body, (206, 232, 242, 255))
            top = min(p[1] for p in body)
            level = y - (y - top) * 0.45
            poly([(x + 2, level), (x + w - 2, level), (x + w - 1, y - 2), (x + 1, y - 2)], liquids[k % 5])
            k += 1
            stroke(body + body[:2], 2.5)
            poly([(x + w * 0.3, top - 7 * scale), (x + w * 0.7, top - 7 * scale), (x + w * 0.66, top + 1), (x + w * 0.34, top + 1)],
                 (176, 128, 84, 255), 2)
            stroke([(x + w * 0.2, y - h * 0.4), (x + w * 0.2, y - 6)], 2, (255, 255, 255, 220))
            x += w + 8 * scale
        poly([(u0, side(u0, foot)), (u1, side(u1, foot)), (u1, side(u1, foot + 10)), (u0, side(u0, foot + 10))], (150, 106, 66, 255), 3)
        for u in (398, 532):
            stroke([(u, side(u, foot + 10)), (u, side(u, foot + 30)), (u + 14, side(u + 14, foot + 10))], 4)
    # the gas lamp on the back wall
    d.ellipse([*at(344, 414), *at(368, 438)], fill=BRASS, outline=INK, width=6)  # the plate on the wall
    stroke([(356, 426), (356, 382)], 10)
    stroke([(356, 426), (356, 382)], 5, BRASS)
    d.ellipse([*at(341, 326), *at(371, 370)], fill=(255, 246, 200, 255), outline=INK, width=8)
    poly([(347, 368), (365, 368), (362, 386), (350, 386)], BRASS, 3)
    poly([(348, 316), (364, 316), (367, 328), (345, 328)], BRASS, 3)
    poly([(356, 334), (363, 354), (356, 364), (349, 354)], (255, 178, 46, 255), 2)
    return image


def corner_front():
    """The near end of the long bench, running away from the viewer toward the back of the room, with the white tray of
    still water nearest, then the dropper bottle and a small jar."""
    image = Image.new("RGBA", (1200, 2140), (0, 0, 0, 0))
    d, at, poly, stroke = _screen(image)
    wood, side, edge = (176, 130, 86, 255), (112, 76, 46, 255), (138, 94, 56, 255)
    near, far = (270, 560), (470, 400)
    # legs
    for u, v0, v1, w in ((452, 430, 700, 16), (274, 590, 1015, 30), (540, 660, 1015, 36)):
        poly([(u, v0), (u + w, v0), (u + w, v1), (u, v1)], side, 4)
    # apron and drawer under the near end
    poly([(284, 600), (600, 690), (600, 790), (284, 694)], (124, 84, 52, 255), 4)
    poly([(330, 632), (510, 684), (510, 748), (330, 694)], (138, 96, 60, 255), 3)
    d.ellipse([*at(412, 682), *at(428, 698)], fill=BRASS, outline=INK, width=6)
    # the long side and the near lip
    poly([near, far, (470, 420), (270, 594)], side, 4)
    poly([near, (600, 655), (600, 694), (270, 594)], edge, 4)
    poly([near, far, (600, 392), (600, 655)], wood, 4)
    for a, b in (((324, 572), (486, 418)), ((420, 600), (540, 430)), ((520, 632), (596, 470))):
        stroke([a, b], 2.5, (128, 88, 52, 255))
    # contact shadows
    shadows = Image.new("RGBA", image.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadows)
    sd.polygon([at(*q) for q in ((322, 578), (448, 618), (516, 540), (390, 512))], fill=(50, 30, 16, 160))
    for u, v, rx in ((469, 480, 24), (437, 443, 18)):
        sd.ellipse([*at(u - rx, v - 6), *at(u + rx, v + 7)], fill=(50, 30, 16, 170))
    image.alpha_composite(shadows.filter(ImageFilter.GaussianBlur(8)))
    d, at, poly, stroke = _screen(image)
    # the tray: a deep white dish seen from above, its outer walls, a thick rim, the inner walls going down and the
    # water lying well below the rim, holding the upside-down window
    tl, tr, br, bl = (370, 476), (500, 504), (450, 578), (308, 540)
    drop_ = 30
    poly([bl, br, (br[0], br[1] + drop_), (bl[0], bl[1] + drop_)], (214, 216, 214, 255), 4)
    poly([br, tr, (tr[0], tr[1] + drop_), (br[0], br[1] + drop_)], (178, 182, 184, 255), 4)
    poly([tl, tr, br, bl], (248, 248, 242, 255), 4)
    inner = [(374, 486), (486, 510), (446, 567), (324, 536)]
    poly(inner, (150, 154, 160, 255), 4)  # the inside walls
    stroke([inner[0], (376, 504)], 2.5, (112, 116, 124, 255))
    water = [(376, 504), (478, 526), (446, 567), (324, 536)]
    poly(water, (70, 132, 160, 255), 3)
    poly([(392, 510), (426, 517), (392, 550), (362, 543)], (196, 226, 238, 255))  # the window, mirrored
    stroke([(410, 513), (377, 547)], 3, (70, 132, 160, 255))
    stroke([(378, 526), (410, 533)], 3, (70, 132, 160, 255))
    for rx, ry, shade in ((25, 10, (224, 244, 250, 255)), (13, 5, (255, 255, 255, 255))):  # a ripple ring on the water
        d.arc([*at(436 - rx, 536 - ry), *at(436 + rx, 536 + ry)], 0, 360, fill=shade, width=6)
    stroke([(326, 536), (444, 566)], 3, (170, 214, 230, 255))
    # the small jar further back, then the dropper bottle
    poly([(424, 410), (450, 410), (454, 418), (454, 442), (450, 446), (424, 446), (420, 442), (420, 418)], (206, 232, 242, 255), 3)
    poly([(422, 428), (452, 428), (452, 442), (422, 442)], (222, 196, 96, 255))
    poly([(421, 400), (453, 400), (453, 412), (421, 412)], (150, 152, 160, 255), 3)
    body = [(459, 420), (479, 420), (481, 430), (490, 440), (490, 480), (486, 484), (452, 484), (448, 480), (448, 440), (457, 430)]
    poly(body, (168, 96, 42, 255), 3)
    poly([(450, 446), (488, 446), (488, 468), (450, 468)], (246, 240, 220, 255), 2)
    stroke([(455, 438), (455, 476)], 3, (255, 226, 190, 255))
    poly([(458, 408), (480, 408), (480, 420), (458, 420)], (46, 42, 48, 255), 3)
    poly([(462, 392), (469, 384), (476, 392), (475, 408), (463, 408)], (52, 46, 54, 255), 3)
    return image


def star():
    image = canvas(160, 160)
    shape(image, [(80, 4), (90, 68), (156, 80), (90, 92), (80, 156), (70, 92), (4, 80), (70, 68)], (255, 253, 228, 255), 5, round_=False)
    return image


def glow():
    image = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    ImageDraw.Draw(image).ellipse([56, 56, 200, 200], fill=(255, 232, 150, 160))
    return image.filter(ImageFilter.GaussianBlur(24))


def draw(folder):
    corner_back().save(folder / "lab_bench_corner_back.png")
    corner_front().save(folder / "lab_bench_corner_front.png")
    save(star(), folder / "lab_bench_star.png")
    glow().save(folder / "lab_bench_glow.png")
    wall().save(folder / "lab_bench_wall.png")
    wall_plain().save(folder / "lab_bench_wall_plain.png")
    save(lamp(), folder / "lab_bench_lamp.png")
    planks().save(folder / "lab_bench_planks.png")
    save(dropper(), folder / "lab_bench_dropper.png")
    save(jar(), folder / "lab_bench_jar.png")
    save(shelf(), folder / "lab_bench_shelf.png")
    save(bottle(), folder / "lab_bench_bottle.png")
    still().save(folder / "lab_bench_still.png")
    save(jar_solid(), folder / "lab_bench_jar_solid.png")
