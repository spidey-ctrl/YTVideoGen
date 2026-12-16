"""Drawings for oil_vessel: the two vessels of the oil-at-sea Shots, each a bold inked card facing the camera.

    flask   a small round glass flask with a narrow neck, closed by a cork or open. The glass is see-through: the
            gold oil that sloshes in it is a mesh behind the card (studio/blender/oil_vessel.py), so the drawing
            holds only the glass, its shine and its ink line.
    jar     a stout terracotta olive-oil jar with a wide neck and two ear handles, closed by a rag stopper or open.
            Opaque: the oil is only seen at its mouth and in the stream.

Files: oil_vessel_flask_cork.png, oil_vessel_flask_open.png, oil_vessel_jar_stopper.png, oil_vessel_jar_open.png,
oil_vessel_cork.png (a loose cork). The cards are 1000 px to the metre (see the numbers at the top of the Blender
file, which knows where the held spot and the mouth are).
"""

from PIL import Image, ImageDraw, ImageFilter

from studio.drawings.otto import INK, SS, WHITE, box, canvas, curve, line, pts, save, shape, smooth

CORK = (210, 164, 104, 255)
CORK_DARK = (150, 106, 62, 255)
GLASS = (214, 238, 246, 70)
GLASS_EDGE = (120, 170, 190, 255)
CLAY = (196, 108, 62, 255)
CLAY_DARK = (128, 64, 34, 255)
CLAY_LIGHT = (232, 154, 98, 255)
RAG = (222, 206, 170, 255)
RAG_DARK = (168, 150, 112, 255)
OLIVE = (92, 110, 52, 255)
OIL = (250, 206, 74, 255)

FLASK = (300, 460)
JAR = (380, 420)
FLASK_BODY = (150, 330, 118)  # centre x, y and radius of the round body (card pixels)
FLASK_NECK = (122, 178)       # neck edges
FLASK_LIP = 84                # y of the lip
FLASK_GRIP = (150, 160)       # the held spot, on the neck
JAR_GRIP = (190, 150)         # the held spot, on the neck


def _cork(image, x0, y0, x1, y1):
    shape(image, [(x0, y0 + 10), (x0 + 6, y0), (x1 - 6, y0), (x1, y0 + 10), (x1 - 8, y1), (x0 + 8, y1)], CORK, 10,
          shade=CORK_DARK)
    d = ImageDraw.Draw(image)
    for k in range(5):
        x, y = x0 + 14 + k * (x1 - x0 - 28) / 4, y0 + 14 + (k % 2) * 16
        d.ellipse(box(x - 3, y - 3, x + 3, y + 3), fill=CORK_DARK)


def flask(cork):
    image = canvas(*FLASK)
    cx, cy, r = FLASK_BODY
    n0, n1 = FLASK_NECK
    glass = [(n0, FLASK_LIP + 20), (n0 + 2, 200), (cx - r * 0.86, cy - r * 0.52), (cx - r, cy), (cx - r * 0.7, cy + r * 0.72),
             (cx, cy + r), (cx + r * 0.7, cy + r * 0.72), (cx + r, cy), (cx + r * 0.86, cy - r * 0.52), (n1 - 2, 200),
             (n1, FLASK_LIP + 20)]
    edge = smooth(glass)
    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    ImageDraw.Draw(overlay).polygon(pts(edge), fill=GLASS)
    image.alpha_composite(overlay)
    draw = ImageDraw.Draw(image)
    line(draw, edge + edge[:2], 12)
    # the lip, a flared rim
    d = shape(image, [(n0 - 16, FLASK_LIP), (n1 + 16, FLASK_LIP), (n1 + 12, FLASK_LIP + 24), (n0 - 12, FLASK_LIP + 24)],
              (226, 244, 250, 255), 10, shade=GLASS_EDGE)
    # shine: a white streak on the left of the body and one down the neck
    line(d, curve((cx - r * 0.66, cy - r * 0.36), (cx - r * 0.78, cy + r * 0.05), (cx - r * 0.56, cy + r * 0.46)), 9, WHITE)
    line(d, [(n0 + 10, 130), (n0 + 10, 190)], 6, WHITE)
    if cork:
        _cork(image, n0 - 4, 24, n1 + 4, FLASK_LIP + 6)
    return image


def jar(stopper, plain=False):
    image = canvas(*JAR)
    body = [(130, 118), (250, 118), (270, 150), (324, 200), (352, 270), (330, 350), (260, 404), (190, 412), (120, 404),
            (50, 350), (28, 270), (56, 200), (110, 150)]
    d = shape(image, body, CLAY, 14, shade=CLAY_DARK, light=CLAY_LIGHT)
    # two ear handles
    for side in (-1, 1):
        x = 190 + side * 118
        handle = curve((x - side * 30, 156), (x + side * 40, 128), (x + side * 58, 190), (x + side * 22, 232))
        line(d, handle, 30)
        line(d, handle, 16, CLAY)
    # bands round the belly and a green label with an olive sprig
    line(d, curve((46, 232), (190, 262), (334, 232)), 8, CLAY_DARK)
    line(d, curve((34, 330), (190, 366), (346, 330)), 8, CLAY_DARK)
    label = [] if plain else [(112, 262), (268, 262), (268, 332), (112, 332)]
    if plain:  # a sprig of olive leaves and fruit painted on the clay: nothing that could read as a card stuck on
        line(d, curve((110, 320), (176, 286), (262, 280)), 9, OLIVE)
        for x, y, up in ((132, 302, 1), (160, 300, -1), (190, 284, 1), (218, 290, -1), (244, 276, 1)):
            leaf = [(x, y), (x + 16, y - 24 * up), (x + 40, y - 34 * up), (x + 30, y - 12 * up)]
            shape(image, leaf, OLIVE, 6, shade=(56, 70, 30, 255))
        d = ImageDraw.Draw(image)
        for x, y in ((150, 328), (206, 312)):
            d.ellipse(box(x - 11, y - 14, x + 11, y + 14), fill=(60, 74, 36, 255), outline=INK, width=5 * SS)
    else:
        shape(image, label, OLIVE, 9, round_=False, shade=(56, 70, 30, 255))
        d = ImageDraw.Draw(image)
        line(d, curve((130, 310), (190, 292), (250, 306)), 5, RAG)
        for k in range(4):
            x = 150 + k * 28
            d.ellipse(box(x - 8, 290 + (k % 2) * 10 - 6, x + 8, 290 + (k % 2) * 10 + 6), fill=RAG, outline=INK, width=3 * SS)
    # the wide neck with its rim
    shape(image, [(116, 96), (264, 96), (268, 130), (112, 130)], CLAY_LIGHT, 11, shade=CLAY_DARK)
    d = ImageDraw.Draw(image)
    if stopper:
        shape(image, [(138, 40), (242, 40), (252, 100), (128, 100)], RAG, 11, shade=RAG_DARK)
        d = ImageDraw.Draw(image)
        line(d, curve((140, 62), (190, 74), (240, 62)), 5, RAG_DARK)
        line(d, curve((136, 84), (190, 96), (244, 84)), 5, RAG_DARK)
    else:
        d.ellipse(box(124, 82, 256, 112), fill=(60, 34, 20, 255), outline=INK, width=9 * SS)
        d.ellipse(box(142, 90, 238, 106), fill=(214, 160, 40, 255))
    return image


def cork_piece():
    image = canvas(120, 160)
    _cork(image, 24, 20, 96, 140)
    return image


def shadow():
    """A soft dark contact shadow, to lie under a vessel's foot."""
    image = Image.new("RGBA", (300, 80), (0, 0, 0, 0))
    ImageDraw.Draw(image).ellipse([14, 16, 286, 64], fill=(28, 16, 10, 190))
    return image.filter(ImageFilter.GaussianBlur(7))


def glint():
    """A four-pointed white star with a thin ink line, for a glint that blinks on the glass."""
    image = canvas(160, 160)
    star = [(80, 6), (92, 66), (154, 80), (92, 94), (80, 154), (68, 94), (6, 80), (68, 66)]
    shape(image, star, (255, 252, 222, 255), 6, round_=False)
    return image


def draw(folder):
    save(glint(), folder / "oil_vessel_glint.png")
    shadow().save(folder / "oil_vessel_shadow.png")
    save(flask(True), folder / "oil_vessel_flask_cork.png")
    save(flask(False), folder / "oil_vessel_flask_open.png")
    save(jar(True), folder / "oil_vessel_jar_stopper.png")
    save(jar(False), folder / "oil_vessel_jar_open.png")
    save(cork_piece(), folder / "oil_vessel_cork.png")
    save(jar(False, plain=True), folder / "oil_vessel_jar_plain.png")
