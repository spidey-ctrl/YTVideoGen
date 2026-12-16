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


def draw(folder):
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
