"""Drawings for lab_bench: a plain 1890 laboratory, no candles, no wigs, no bookshelves.

    lab_bench_wall.png     2048x1024, 256 px to the metre: a pale grey-green plaster wall with a darker band along the foot,
                           a tall plain sash window with a pale sky, a brass gas lamp on a bracket, and a chalk slate
                           in a wooden frame painted with the year 1890
    lab_bench_dropper.png  200x520, 1000 px to the metre: a clear glass dropper bottle with a black rubber teat on top
    lab_bench_jar.png      300x340: a plain glass jar with a screw lid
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


def draw(folder):
    wall().save(folder / "lab_bench_wall.png")
    wall_plain().save(folder / "lab_bench_wall_plain.png")
    save(lamp(), folder / "lab_bench_lamp.png")
    planks().save(folder / "lab_bench_planks.png")
    save(dropper(), folder / "lab_bench_dropper.png")
    save(jar(), folder / "lab_bench_jar.png")
