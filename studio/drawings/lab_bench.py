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
    # window: tall plain sash
    wx0, wy0, wx1, wy1 = 560, 90, 900, 700
    d.rectangle([wx0 - 24, wy0 - 24, wx1 + 24, wy1 + 24], fill=FRAME, outline=INK, width=8)
    d.rectangle([wx0, wy0, wx1, wy1], fill=(206, 226, 240, 255), outline=INK, width=8)
    for y in (wy0 + (wy1 - wy0) // 2,):
        d.rectangle([wx0, y - 10, wx1, y + 10], fill=FRAME, outline=INK, width=6)
    d.rectangle([(wx0 + wx1) // 2 - 8, wy0, (wx0 + wx1) // 2 + 8, wy1], fill=FRAME, outline=INK, width=6)
    d.rectangle([wx0 - 40, wy1 + 24, wx1 + 40, wy1 + 50], fill=FRAME, outline=INK, width=8)  # sill
    # gas lamp bracket and globe
    d.line([(1220, 300), (1220, 400)], fill=INK, width=14)
    d.line([(1220, 300), (1220, 400)], fill=BRASS, width=7)
    d.line([(1220, 300), (1300, 300)], fill=INK, width=14)
    d.line([(1220, 300), (1300, 300)], fill=BRASS, width=7)
    glow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([1230, 150, 1400, 340], fill=(255, 238, 170, 200))
    image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(26)))
    d = ImageDraw.Draw(image)
    d.ellipse([1270, 214, 1346, 304], fill=(255, 246, 200, 255), outline=INK, width=7)
    d.rectangle([1284, 300, 1332, 326], fill=BRASS, outline=INK, width=6)
    d.rectangle([1284, 196, 1332, 218], fill=BRASS, outline=INK, width=6)
    # the slate, 0.8 m wide
    s = _slate().resize((460, 322), Image.Resampling.LANCZOS)
    image.alpha_composite(s, (1540, 250))
    return image


def dropper():
    image = canvas(200, 520)
    tube = [(76, 150), (124, 150), (122, 440), (100, 500), (78, 440)]
    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    ImageDraw.Draw(overlay).polygon(pts(tube), fill=GLASS)
    image.alpha_composite(overlay)
    d = ImageDraw.Draw(image)
    line(d, tube + tube[:1], 8)
    line(d, [(88, 190), (88, 420)], 6, (255, 255, 255, 200))
    shape(image, [(70, 138), (130, 138), (134, 160), (66, 160)], BRASS, 8, round_=False)
    shape(image, [(84, 20), (116, 20), (130, 70), (126, 132), (74, 132), (70, 70)], (34, 30, 36, 255), 9, shade=(14, 12, 16, 255), light=(96, 90, 104, 255))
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
    save(dropper(), folder / "lab_bench_dropper.png")
    save(jar(), folder / "lab_bench_jar.png")
