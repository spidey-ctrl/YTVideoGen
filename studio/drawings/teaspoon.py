"""Drawings for teaspoon: a small silver spoon, drawn big and bold, seen from the side and a little above: a
long handle with a flat rounded end at the left and a pale oval dish at the right. 4000 pixels to the metre
(drawn 1.4 times life size, so that it reads), 1100 x 400.

The gold oil is not drawn here: the rig lays it in the dish as a mesh. DISH below says where the dish is.
"""

from PIL import ImageDraw

from studio.drawings.otto import INK, SS, WHITE, box, canvas, curve, line, pts, save, shape

SILVER = (204, 210, 222, 255)
SILVER_SHADE = (128, 138, 162, 255)
SILVER_DEEP = (84, 92, 118, 255)
SILVER_LIGHT = (250, 252, 255, 255)

W, H = 1100, 400
DISH = (880, 200, 150, 84)  # centre x, centre y, half width, half height, in pixels


def spoon():
    image = canvas(W, H)
    # The handle: a long tapered stem, widest at the flat end.
    handle = [(60, 160), (150, 146), (420, 178), (720, 186), (730, 216), (420, 224), (150, 254), (60, 240), (40, 200)]
    shape(image, handle, SILVER, 17, shade=SILVER_SHADE, light=SILVER_LIGHT)
    # The bowl: a rounded teardrop that is a little pointed at the lip.
    bowl = [(690, 200), (720, 150), (800, 100), (890, 84), (990, 98), (1062, 150), (1076, 202), (1060, 254), (990, 304),
            (890, 318), (800, 300), (720, 252)]
    shape(image, bowl, SILVER, 18, shade=SILVER_SHADE, light=SILVER_LIGHT)
    draw = ImageDraw.Draw(image)
    cx, cy, rx, ry = DISH
    draw.ellipse(box(cx - rx - 14, cy - ry - 14, cx + rx + 14, cy + ry + 14), fill=SILVER_DEEP, outline=INK, width=9 * SS)
    draw.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=(236, 240, 248, 255), outline=SILVER_SHADE, width=6 * SS)
    # Shine along the handle.
    line(draw, curve((120, 176), (300, 180), (560, 194)), 9, WHITE)
    line(draw, curve((1000, 130), (1040, 160)), 9, WHITE)
    return image


def draw(folder):
    save(spoon(), folder / "teaspoon_spoon.png")
