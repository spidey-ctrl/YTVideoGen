"""Drawings for child: a small girl in a 17th-century dress, apron and white linen cap, with long loose hair.

Heads (face and fringe) by facing, expression and mouth; the hair behind the head, still or blown to either
side; the cap as its own card so that it can come off; the dress; hands; shoes and a shadow.
"""

import functools
import math

from PIL import Image, ImageDraw, ImageFilter

from studio.drawings.otto import (INK, LINEN, LINEN_SHADE, MOUTH, TONGUE, WHITE, SS, box, canvas, curve, line, pts,
                                  save, shadow as _shadow, shape, smooth)
from studio.drawings.scholar import hand as _hand

SKIN = (255, 238, 226, 255)
SKIN_SHADE = (214, 168, 176, 255)
HAIR = (206, 150, 70, 255)
HAIR_DARK = (150, 96, 44, 255)
HAIR_LIGHT = (246, 206, 118, 255)
DRESS = (190, 68, 52, 255)
DRESS_LIGHT = (240, 124, 92, 255)
DRESS_DEEP = (120, 34, 36, 255)
APRON = (246, 240, 224, 255)
APRON_SHADE = (196, 188, 190, 255)
RIBBON = (62, 112, 176, 255)
RIBBON_LIGHT = (130, 176, 228, 255)
STOCKING = (240, 230, 206, 255)

FACINGS = {"front": 0, "right": 58, "left": -58}
EXPRESSIONS = ["neutral", "curious", "concentrating", "beaming", "blink"]
WINDS = ["still", "blown_left", "blown_right"]

CX, CY, R = 400, 500, 240
HAIR_W, HAIR_H, HAIR_FACE = 1700, 1500, (850, 540)  # hair canvas, and where the face centre sits in it


def _hair_back(facing, wind):
    """The long hair behind the head and over the shoulders, hanging or streaming sideways."""
    turn = FACINGS[facing]
    image = canvas(HAIR_W, HAIR_H)
    fx, fy = HAIR_FACE
    s = -turn * 0.4
    if wind == "still":
        mass = [(-150, -250), (-262, -150), (-300, 0), (-308, 200), (-318, 400), (-290, 580), (-230, 540), (-170, 620),
                (-110, 500), (0, 470), (110, 500), (170, 620), (230, 540), (290, 580), (318, 400), (308, 200),
                (300, 0), (262, -150), (150, -250)]
    else:
        d = -1 if wind == "blown_left" else 1
        flow = [(-150, -250), (-262, -150), (-300, 0), (-296, 120), (-250, 330), (-100, 480), (100, 600), (320, 640),
                (560, 580), (740, 580), (660, 500), (800, 450), (690, 400), (780, 330), (700, 270), (480, 250),
                (296, 120), (300, 0), (262, -150), (150, -250)]
        mass = [(x * d * (0.8 if abs(x) > 320 else 1), y) for x, y in flow]
    draw = shape(image, [(fx + s + x, fy + y) for x, y in mass], HAIR, 15, shade=HAIR_DARK, light=HAIR_LIGHT)
    for k in range(7):
        x = -240 + k * 80
        if wind == "still":
            strand = [(fx + s + x, fy + 80), (fx + s + x * 1.12, fy + 300), (fx + s + x * 1.06, fy + 520 + (k % 2) * 70)]
        else:
            d = -1 if wind == "blown_left" else 1
            strand = [(fx + s + x * 0.5, fy + 80), (fx + s + d * (160 + k * 50), fy + 300 + k * 24),
                      (fx + s + d * (480 + k * 40), fy + 380 + k * 30)]
        line(draw, curve(*strand), 6, HAIR_LIGHT if k % 2 else HAIR_DARK)
    return image


@functools.lru_cache(maxsize=None)
def _bare_head(facing):
    """Round face, fringe and the locks at the sides; the cap lies over the top of this."""
    turn = FACINGS[facing]
    image = canvas(800, 900)
    face = [(CX + R * math.cos(i * math.tau / 48), CY + 8 + R * math.sin(i * math.tau / 48)) for i in range(48)]
    shape(image, face, SKIN, 17, shade=SKIN_SHADE, light=(255, 220, 170, 255))
    ex = CX + turn
    # The fringe and the locks that frame the face.
    s = turn * 0.3
    fringe = [(CX + s + x, CY + y) for x, y in
              [(-236, -40), (-206, -170), (-100, -250), (0, -262), (100, -250), (206, -170), (236, -40), (176, -110),
               (96, -168), (10, -120), (-70, -170), (-170, -100)]]
    shape(image, fringe, HAIR, 13, shade=HAIR_DARK, light=HAIR_LIGHT)
    for side in (-1, 1):
        x = CX + side * 232 - turn * 0.3
        lock = [(x + side * dx, CY + dy) for dx, dy in
                [(-44, -100), (22, -60), (40, 60), (30, 150), (8, 196), (-16, 130), (-24, 40)]]
        draw = shape(image, lock, HAIR, 11, shade=HAIR_DARK)
        line(draw, curve((x - side * 6, CY - 60), (x + side * 10, CY + 40), (x + side * 8, CY + 140)), 6, HAIR_LIGHT)
    for x in (ex - 150, ex + 150):
        blush = Image.new("L", image.size, 0)
        ImageDraw.Draw(blush).ellipse(box(x - 44, CY + 70, x + 44, CY + 128), fill=96)
        layer = Image.new("RGBA", image.size, (244, 102, 108, 255))
        layer.putalpha(blush.filter(ImageFilter.GaussianBlur(14 * SS)))
        image.alpha_composite(layer)
    return image


BROWS = {"neutral": (-86, -92, -92, -86), "curious": (-80, -94, -130, -112), "concentrating": (-76, -50, -50, -76),
         "beaming": (-96, -108, -108, -96), "blink": (-86, -92, -92, -86)}


def _eyes(draw, expression, ex, ey):
    pair = ((ex - 84, ey), (ex + 84, ey))
    if expression == "blink":
        for x, y in pair:
            line(draw, curve((x - 36, y), (x, y + 14), (x + 36, y)), 13)
        return
    if expression == "beaming":
        for x, y in pair:
            line(draw, curve((x - 40, y + 14), (x, y - 22), (x + 40, y + 14)), 17)
        return
    tall = {"neutral": 56, "curious": 62, "concentrating": 36}[expression]
    look = {"neutral": (0, 6), "curious": (14, -14), "concentrating": (0, 8)}[expression]
    iris = 32 if expression != "concentrating" else 28
    for x, y in pair:
        draw.ellipse(box(x - 46, y - tall, x + 46, y + tall), fill=WHITE, outline=INK, width=10 * SS)
        px, py = x + look[0], y + look[1] + (tall - 56) * 0.3
        draw.ellipse(box(px - iris, py - iris, px + iris, py + iris), fill=(92, 58, 38, 255), outline=INK, width=6 * SS)
        draw.ellipse(box(px - iris * 0.5, py - iris * 0.5, px + iris * 0.5, py + iris * 0.5), fill=INK)
        draw.ellipse(box(px + 4, py - iris + 6, px + 20, py - iris + 22), fill=WHITE)
        draw.ellipse(box(px - 18, py + 8, px - 8, py + 18), fill=WHITE)
        if expression == "concentrating":  # a flat upper lid
            draw.chord(box(x - 50, y - tall - 8, x + 50, y + tall + 8), 180, 360, fill=SKIN)
            line(draw, [(x - 50, y - tall + 14), (x + 50, y - tall + 14)], 13)


def _mouth(image, expression, mouth, mx, my):
    draw = ImageDraw.Draw(image)
    if mouth == "open":
        if expression == "beaming":
            grin = smooth([(mx - 70, my - 12), (mx, my + 6), (mx + 70, my - 12), (mx + 50, my + 50), (mx, my + 72),
                           (mx - 50, my + 50)], steps=10)
            draw.polygon(pts(grin), fill=MOUTH)
            draw.polygon(pts(smooth([(mx - 62, my - 8), (mx, my + 8), (mx + 62, my - 8), (mx + 56, my + 14), (mx, my + 22),
                                     (mx - 56, my + 14)], steps=10)), fill=WHITE)
            draw.chord(box(mx - 36, my + 34, mx + 36, my + 74), 0, 180, fill=TONGUE)
            line(draw, grin + grin[:2], 10)
        else:
            rx, ry = {"curious": (30, 36), "concentrating": (38, 30)}.get(expression, (34, 34))
            draw.ellipse(box(mx - rx, my - 8, mx + rx, my - 8 + ry * 2), fill=MOUTH, outline=INK, width=10 * SS)
            draw.chord(box(mx - rx * 0.6, my + ry * 0.7, mx + rx * 0.6, my + ry * 1.8), 0, 180, fill=TONGUE)
        return
    if expression == "beaming":
        line(draw, curve((mx - 60, my), (mx, my + 38), (mx + 60, my)), 11)
    elif expression == "concentrating":
        # A tight mouth with the tongue poking out at the corner.
        line(draw, curve((mx - 30, my + 14), (mx, my + 18), (mx + 28, my + 10)), 10)
        tongue = smooth([(mx + 4, my + 12), (mx + 36, my + 8), (mx + 46, my + 40), (mx + 30, my + 62), (mx + 8, my + 44)],
                        steps=8)
        draw.polygon(pts(tongue), fill=TONGUE)
        line(draw, tongue + tongue[:2], 9)
        line(draw, [(mx + 26, my + 14), (mx + 24, my + 46)], 5, (170, 60, 70, 255))
    elif expression == "curious":
        line(draw, curve((mx - 26, my + 14), (mx, my + 22), (mx + 26, my + 8)), 10)
    else:
        line(draw, curve((mx - 32, my + 12), (mx, my + 28), (mx + 32, my + 12)), 10)


def head(expression, facing, mouth):
    turn = FACINGS[facing]
    image = _bare_head(facing).copy()
    ex, ey = CX + turn, CY - 8
    draw = ImageDraw.Draw(image)
    _eyes(draw, expression, ex, ey)
    lo, li, ri, ro = BROWS[expression]
    for a, b in (((ex - 126, ey + lo), (ex - 38, ey + li)), ((ex + 38, ey + ri), (ex + 126, ey + ro))):
        line(draw, curve(a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 8), b), 14, HAIR_DARK)
    draw.ellipse(box(ex - 7, ey + 74, ex + 7, ey + 86), fill=SKIN_SHADE)
    _mouth(image, expression, mouth, ex + turn * 0.05, CY + 140)
    return image


def cap(facing):
    """The linen cap over the top of the head, on a card the size of the head's, with the face left open."""
    turn = FACINGS[facing]
    image = canvas(800, 900)
    s = turn * 0.35
    outer = [(CX + s + x, CY + y) for x, y in
             [(-236, 150), (-290, 20), (-282, -150), (-200, -280), (-70, -346), (70, -346), (200, -280), (282, -150),
              (290, 20), (236, 150), (150, 90), (0, 70), (-150, 90)]]
    draw = shape(image, outer, LINEN, 15, shade=LINEN_SHADE)
    for k in range(-3, 4):  # stitched gathers across the crown
        line(draw, curve((CX + s + k * 34, CY - 330 + abs(k) * 12), (CX + s + k * 60, CY - 200), (CX + s + k * 74, CY - 90)),
             5, LINEN_SHADE)
    line(draw, curve(*[(CX + s + x, CY + y) for x, y in [(-284, -70), (-140, -120), (0, -134), (140, -120), (284, -70)]]),
         9, RIBBON)
    line(draw, curve(*[(CX + s + x, CY + y - 5) for x, y in [(-284, -70), (-140, -120), (0, -134), (140, -120), (284, -70)]]),
         3, RIBBON_LIGHT)
    # Cut the opening for the face, so that the card hides only the crown and the sides of the head.
    opening = [(CX + turn * 0.9 + 182 * math.cos(i * math.tau / 48), CY - 60 + 8 + 218 * math.sin(i * math.tau / 48))
               for i in range(48)]
    alpha = image.getchannel("A")
    ImageDraw.Draw(alpha).polygon(pts(opening), fill=0)
    image.putalpha(alpha)
    line(ImageDraw.Draw(image), [(x, y + 0) for x, y in opening] + opening[:2], 12)
    return image


def cap_held():
    """A cap on its own, crumpled in a hand: 360x280."""
    image = canvas(360, 280)
    body = [(30, 200), (20, 120), (80, 40), (180, 14), (280, 40), (340, 120), (330, 200), (250, 236), (170, 250),
            (90, 236)]
    draw = shape(image, body, LINEN, 14, shade=LINEN_SHADE)
    for x in (110, 170, 230):
        line(draw, curve((x, 50), (x + 10, 120), (x - 4, 200)), 5, LINEN_SHADE)
    line(draw, curve((30, 150), (180, 120), (330, 150)), 10, RIBBON)
    return image


def dress():
    """520x600: bodice, wide flat collar, white apron and a skirt to the knee."""
    image = canvas(520, 600)
    body = [(180, 40), (260, 30), (340, 40), (400, 90), (410, 230), (440, 330), (500, 560), (400, 586), (260, 574),
            (120, 586), (20, 560), (80, 330), (110, 230), (120, 90)]
    shape(image, body, DRESS, 0, shade=DRESS_DEEP, light=DRESS_LIGHT)
    draw = ImageDraw.Draw(image)
    for x0, x1 in ((90, 70), (160, 140), (360, 380), (430, 450)):  # skirt folds
        line(draw, curve((x0, 340), ((x0 + x1) / 2 - 4, 460), (x1, 566)), 6, DRESS_DEEP)
    # Apron: a bib and a full front.
    apron = [(200, 150), (320, 150), (326, 300), (372, 330), (420, 566), (260, 580), (100, 566), (148, 330), (194, 300)]
    shape(image, apron, APRON, 10, shade=APRON_SHADE)
    draw = ImageDraw.Draw(image)
    for x in (170, 220, 300, 350):
        line(draw, curve((x, 340), (x + (x - 260) * 0.15, 460), (x + (x - 260) * 0.3, 560)), 4, APRON_SHADE)
    line(draw, curve((110, 316), (260, 340), (410, 316)), 24)
    line(draw, curve((110, 316), (260, 340), (410, 316)), 14, RIBBON)
    line(draw, curve((110, 311), (260, 335), (410, 311)), 4, RIBBON_LIGHT)
    for x in (214, 306):
        draw.ellipse(box(x - 8, 154, x + 8, 170), fill=RIBBON, outline=INK, width=4 * SS)
    line(draw, smooth(body) + smooth(body)[:2], 16)
    # The wide flat white collar.
    collar = [(110, 70), (260, 110), (410, 70), (452, 130), (370, 190), (260, 180), (150, 190), (68, 130)]
    shape(image, collar, LINEN, 12, shade=LINEN_SHADE)
    draw = ImageDraw.Draw(image)
    draw.ellipse(box(212, 44, 308, 108), fill=(150, 98, 84, 255), outline=INK, width=8 * SS)
    return image


def shoe():
    image = canvas(220, 150)
    draw = shape(image, [(40, 50), (120, 44), (150, 72), (204, 100), (206, 132), (120, 140), (40, 136)],
                 (70, 40, 34, 255), 12, light=(150, 96, 72, 255))
    draw.rounded_rectangle(box(100, 76, 134, 104), radius=5 * SS, fill=(232, 178, 56, 255), outline=INK, width=6 * SS)
    return image


def hand(pose):
    return _hand(pose, skin=SKIN, shade=SKIN_SHADE, sleeve=DRESS, sleeve_light=DRESS_LIGHT, cuff=LINEN,
                 cuff_shade=LINEN_SHADE, finger=1.08, creases=False, sleeve_deep=DRESS_DEEP)


def draw(folder):
    for facing in FACINGS:
        for expression in EXPRESSIONS:
            for mouth in ("closed", "open"):
                save(head(expression, facing, mouth), folder / f"child_head_{facing}_{expression}_{mouth}.png")
        for wind in WINDS:
            save(_hair_back(facing, wind), folder / f"child_hair_{facing}_{wind}.png")
        save(cap(facing), folder / f"child_cap_{facing}.png")
    save(cap_held(), folder / "child_cap_held.png")
    save(dress(), folder / "child_dress.png")
    for pose in ("grip", "cup", "point", "open", "fist"):
        save(hand(pose), folder / f"child_hand_{pose}.png")
    save(shoe(), folder / "child_shoe.png")
    _shadow().save(folder / "child_shadow.png")
