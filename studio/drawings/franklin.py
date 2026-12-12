"""Drawings for franklin: Benjamin Franklin in a brown 18th-century coat, grey shoulder-length hair, small
round spectacles, no hat.

Heads by facing, expression and mouth (the open mouth is a dark hollow with a tongue, wide for the smiling
expressions, used while he speaks a Dialogue Line), the coat with its waistcoat and neck-cloth, hands in brown cuffed sleeves (drawn by the scholar's hand code), buckled shoes
and a shadow.
"""

import functools
import math

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from studio.drawings.otto import (INK, LINEN, LINEN_SHADE, SS, WHITE, box, canvas, curve, line, pts, save,
                                  shadow as _shadow, shape, smooth)
from studio.drawings.scholar import GLASS, SKIN, SKIN_SHADE, WRINKLE, hand as _scholar_hand

GREY = (214, 212, 222, 255)
GREY_DARK = (146, 144, 166, 255)
GREY_LIGHT = (246, 244, 250, 255)
COAT = (112, 70, 42, 255)
COAT_LIGHT = (166, 112, 72, 255)
COAT_DEEP = (62, 36, 22, 255)
VEST = (236, 224, 190, 255)
VEST_SHADE = (190, 176, 140, 255)
BRASS = (222, 176, 66, 255)
MOUTH = (110, 40, 44, 255)

# Faces turned three-quarters (right, left) or nearly to profile; the number is the sideways shift in pixels.
# Turns are kept small on purpose: the glasses, nose and eyes of a drawn round head slide off it when it is turned far,
# so a "profile" is a face that looks a little to the side, with the body doing the turning.
FACINGS = {"front": 0, "right": 26, "left": -26, "profile_right": 40, "profile_left": -40, "wind_a": 0, "wind_b": 0}
# Front faces in a wind from screen left: the hair and the ends of the neck-cloth stream to screen right. Two drawings
# that differ in how far they stream, swapped every few frames, make them flutter.
WIND = {"wind_a": 1.0, "wind_b": 0.62}
EXPRESSIONS = ["neutral", "wry_smile", "raised_brow", "thoughtful", "satisfied_smile", "reading", "watching",
               "blink"]

CX, CY = 400, 500
RX, RY = 228, 250


def _face():
    out = []
    for i in range(64):
        a = i * math.tau / 64
        x, y = RX * math.cos(a), RY * math.sin(a)
        if y > 0:
            x *= 1 - 0.16 * (y / RY) ** 2
        out.append((CX + x, CY + y))
    return out


def _back_hair(image, turn, wind=0.0):
    """Long thin grey hair hanging behind the head to the shoulders; the crown is left bare."""
    s = -turn * 0.4
    base = [(-150, -200), (-246, -150), (-270, -30), (-268, 100), (-286, 220), (-262, 320), (-190, 340),
            (-120, 290), (0, 250), (120, 290), (190, 340), (262, 320), (286, 220), (268, 100), (270, -30),
            (246, -150), (150, -200)]
    if wind:  # blown to the right: the lower hair streams out, the left side lies close to the head
        base = [(x * (0.8 if x < 0 else 0.9) + wind * (14 + 96 * min(1.0, max(0.0, (y + 150) / 480))), y)
                for x, y in base]
    mass = [(CX + s + x, CY + y) for x, y in base]
    draw = shape(image, mass, GREY, 15, shade=GREY_DARK)
    if wind:
        for k in range(5):  # loose strands flying out at the right
            y0 = CY - 40 + k * 66
            tip = (CX + 330 + wind * 60, y0 + 30 * math.sin(k * 1.9) + 40)
            tip = (CX + 300 + wind * 40, y0 + 30 * math.sin(k * 1.9) + 40)
            line(draw, curve((CX + 230, y0), (CX + 270 + 30 * wind, y0 + 16 * math.sin(k)), tip), 8 if k % 2 else 6,
                 GREY_DARK if k % 2 else GREY_LIGHT)
    for side in (-1, 1):
        if wind and side < 0:
            continue
        for k in range(4):
            x = CX + s + side * (196 + k * 14)  # strands stay inside the hair, never past its outline
            strand = [(x + 10 * math.sin(j * 1.7 + k), CY - 60 + 78 * j) for j in range(5)]
            line(draw, smooth(strand, closed=False), 6, GREY_DARK if k % 2 else GREY_LIGHT)


def _locks(image, turn, wind=0.0):
    """Side locks over the edge of the face, ending in a soft curl on the shoulder."""
    for side in (-1, 1):
        x = CX + side * 218 - turn * 0.28
        shape_ = [(-70, -150), (14, -138), (40, -30), (22, 70), (50, 160), (20, 250), (-30, 270), (-48, 220),
                  (-14, 150), (-26, 40), (-14, -60)]
        lock = [(x + side * dx * 0.72, CY + dy) for dx, dy in shape_]
        if wind:  # the left lock is blown back behind the head, the right one streams out to the right
            if side < 0:
                continue
            lock = [(px + wind * (dy_ + 150) * 0.3, CY + dy_) for (px, _), (dx_, dy_) in zip(lock, shape_)]
        draw = shape(image, lock, GREY, 12, shade=GREY_DARK)
        line(draw, curve((x - side * 10, CY - 120), (x + side * 8, CY - 20), (x + side * 2, CY + 100),
                         (x + side * 22, CY + 200)), 6, GREY_DARK)
        line(draw, curve((x + side * 12, CY - 100), (x + side * 26, CY), (x + side * 22, CY + 110)), 4, GREY_LIGHT)


def _hairline(image, turn):
    """A few thin strands across the high forehead, and the grey temples."""
    draw = ImageDraw.Draw(image)
    s = turn * 0.2
    for k, dy in enumerate((0, 16, 32)):
        line(draw, curve((CX + s - 150 + 18 * k, CY - 168 + dy), (CX + s - 70, CY - 206 + dy * 0.4),
                         (CX + s + 30, CY - 232 + dy * 0.2)), 5, GREY_DARK)
        line(draw, curve((CX + s + 150 - 18 * k, CY - 168 + dy), (CX + s + 70, CY - 204 + dy * 0.4),
                         (CX + s - 30, CY - 232 + dy * 0.2)), 5, GREY_DARK)


def _neck(image):
    """A short thick neck from under the chin down to the bottom of the card, so the head sits on the shoulders."""
    neck = [(CX - 98, CY + 150), (CX + 98, CY + 150), (CX + 112, CY + 420), (CX - 112, CY + 420)]
    shape(image, neck, SKIN, 15, round_=False, shade=SKIN_SHADE)


def _cloth(image, wind=0.0):
    """The white neck-cloth wrapped round the neck at the bottom of the card, over the neck and under the chin."""
    if wind:  # its two ends fly out to the right
        for k, (dy, spread) in enumerate(((0, 1.0), (60, 0.8))):
            end = [(CX + 80, CY + 306 + dy * 0.2), (CX + 170 + 80 * wind * spread, CY + 270 + dy * 0.5 - 20 * wind),
                   (CX + 260 + 120 * wind * spread, CY + 262 + dy * 0.5 + 14 * wind),
                   (CX + 240 + 100 * wind * spread, CY + 320 + dy * 0.4), (CX + 150, CY + 350 + dy * 0.3), (CX + 90, CY + 340)]
            shape(image, end, LINEN, 11, shade=LINEN_SHADE)
    band = [(CX - 150, CY + 318), (CX - 70, CY + 300), (CX, CY + 312), (CX + 70, CY + 300), (CX + 150, CY + 318),
            (CX + 160, CY + 420), (CX - 160, CY + 420)]
    shape(image, band, LINEN, 13, shade=LINEN_SHADE, round_=False)
    line(ImageDraw.Draw(image), [(CX, CY + 316), (CX, CY + 410)], 5, LINEN_SHADE)


@functools.lru_cache(maxsize=None)
def _bare_head(facing):
    turn = FACINGS[facing]
    wind = WIND.get(facing, 0.0)
    image = canvas(800, 900)
    _back_hair(image, turn, wind)
    _neck(image)
    shape(image, _face(), SKIN, 17, shade=SKIN_SHADE, light=(255, 218, 160, 255))
    ex = CX + turn
    for x in (ex - 120, ex + 120):  # round cheeks
        blush = Image.new("L", image.size, 0)
        ImageDraw.Draw(blush).ellipse(box(x - 44, CY + 70, x + 44, CY + 124), fill=70)
        layer = Image.new("RGBA", image.size, (232, 108, 108, 255))
        inside = Image.new("L", image.size, 0)
        ImageDraw.Draw(inside).polygon(pts(_face()), fill=255)
        layer.putalpha(ImageChops.multiply(blush.filter(ImageFilter.GaussianBlur(14 * SS)), inside))
        image.alpha_composite(layer)
    draw = ImageDraw.Draw(image)
    # The double chin and a lined forehead.
    line(draw, curve((ex - 90, CY + 214), (ex, CY + 238), (ex + 90, CY + 214)), 6, WRINKLE)
    for k, y in enumerate((-188, -166)):
        line(draw, curve((ex - 70 + k * 10, CY + y), (ex, CY + y - 8), (ex + 70 - k * 10, CY + y)), 4, WRINKLE)
    _locks(image, turn, wind)
    _hairline(image, turn)
    _cloth(image, wind)
    return image


# Eyes: (look dx, look dy, lid) where lid is how much of the top of the eye is covered; "arc" are closed eyes.
EYES = {"neutral": ("open", 0, 2, 0.0), "wry_smile": ("open", 4, 3, 0.08), "raised_brow": ("open", 0, 0, 0.0),
        "thoughtful": ("open", -9, -8, 0.0), "satisfied_smile": ("happy", 0, 0, 0), "reading": ("open", 0, 11, 0.3),
        "watching": ("open", 5, 12, 0.0), "blink": ("shut", 0, 0, 0)}
# Height of each brow end above the eye line: left outer, left inner, right inner, right outer.
BROWS = {"neutral": (-84, -88, -88, -84), "wry_smile": (-80, -84, -112, -100), "raised_brow": (-110, -122, -122, -110),
         "thoughtful": (-82, -108, -104, -78), "satisfied_smile": (-92, -96, -96, -92),
         "reading": (-76, -78, -78, -76), "watching": (-92, -100, -100, -92), "blink": (-84, -88, -88, -84)}


def _eye(image, x, y, kind, dx, dy, lid, w):
    """One eye inside its spectacle lens. w is how wide it looks (1 facing us, less turned away)."""
    draw = ImageDraw.Draw(image)
    rx, ry = 36 * w, 31
    if kind == "shut":
        line(draw, curve((x - 30 * w, y - 2), (x, y + 11), (x + 30 * w, y - 2)), 8)
        return
    if kind == "happy":
        line(draw, curve((x - 32 * w, y + 8), (x, y - 14), (x + 32 * w, y + 8)), 9)
        return
    draw.ellipse(box(x - rx, y - ry, x + rx, y + ry), fill=WHITE, outline=INK, width=6 * SS)
    px, py = x + dx * w, y + dy
    r = 13
    draw.ellipse(box(px - r * w, py - r, px + r * w, py + r), fill=INK)
    draw.ellipse(box(px + 1, py - r + 2, px + 6, py - r + 7), fill=WHITE)
    if lid:  # an eyelid: skin over the top `lid` of the eye only, never the whole upper half
        cover = Image.new("L", image.size, 0)
        cd = ImageDraw.Draw(cover)
        cd.ellipse(box(x - rx, y - ry, x + rx, y + ry), fill=255)
        cd.rectangle(box(0, y - ry + 2 * ry * lid, 800, 900), fill=0)
        image.paste(SKIN, mask=cover)
        draw = ImageDraw.Draw(image)
        edge = y - ry + 2 * ry * lid
        line(draw, [(x - rx * 0.95, edge), (x + rx * 0.95, edge)], 6)
        draw.ellipse(box(x - rx, y - ry, x + rx, y + ry), outline=INK, width=6 * SS)


def _glasses(image, ex, y, sx, left_w, right_w):
    """Small round wire spectacles, low on the nose; the glass is a see-through tint."""
    lenses = ((ex - 86 * sx, left_w), (ex + 86 * sx, right_w))
    tint = Image.new("RGBA", image.size, (0, 0, 0, 0))
    td = ImageDraw.Draw(tint)
    for x, w in lenses:
        td.ellipse(box(x - 58 * w, y - 54, x + 58 * w, y + 54), fill=GLASS)
    image.alpha_composite(tint)
    draw = ImageDraw.Draw(image)
    for x, w in lenses:
        draw.ellipse(box(x - 58 * w, y - 54, x + 58 * w, y + 54), outline=INK, width=7 * SS)
        line(draw, curve((x - 28 * w, y - 24), (x - 14 * w, y - 36), (x + 2 * w, y - 38)), 5, WHITE)
    line(draw, curve((ex - 32 * sx, y - 8), (ex, y - 20), (ex + 32 * sx, y - 8)), 7)
    for side, (x, w) in zip((-1, 1), lenses):
        line(draw, [(x + side * 58 * w, y - 6), (x + side * (58 * w + 40), y - 14)], 6)


def _mouth(image, expression, mx, my, w):
    draw = ImageDraw.Draw(image)
    if expression == "wry_smile":
        line(draw, curve((mx - 44 * w, my + 16), (mx - 6 * w, my + 20), (mx + 30 * w, my + 10), (mx + 54 * w, my - 14)), 13)
        line(draw, curve((mx + 56 * w, my - 26), (mx + 66 * w, my - 12), (mx + 58 * w, my + 2)), 6, WRINKLE)
    elif expression == "satisfied_smile":
        line(draw, curve((mx - 58 * w, my - 4), (mx - 28 * w, my + 22), (mx + 28 * w, my + 22), (mx + 58 * w, my - 4)), 13)
        for side in (-1, 1):
            line(draw, curve((mx + side * 68 * w, my - 14), (mx + side * 78 * w, my - 2), (mx + side * 66 * w, my + 10)),
                 6, WRINKLE)
    elif expression == "raised_brow":
        line(draw, curve((mx - 30 * w, my + 12), (mx, my + 16), (mx + 30 * w, my + 12)), 13)
    elif expression == "thoughtful":
        line(draw, curve((mx - 30 * w, my + 16), (mx + 6 * w, my + 12), (mx + 40 * w, my + 20)), 13)
    elif expression in ("reading", "watching"):
        line(draw, curve((mx - 34 * w, my + 14), (mx, my + 18), (mx + 34 * w, my + 14)), 13)
    else:
        line(draw, curve((mx - 40 * w, my + 12), (mx, my + 20), (mx + 40 * w, my + 12)), 13)


def _open_mouth(image, expression, mx, my, w):
    """The mouth while he speaks: a dark hollow under the same lip line, with a tongue and a few teeth."""
    draw = ImageDraw.Draw(image)
    wide = expression in ("wry_smile", "satisfied_smile")
    rx = (58 if wide else 40) * w
    top = my + (8 if wide else 12)
    hollow = [(mx - rx, top), (mx - rx * 0.5, top - 6), (mx, top - 8), (mx + rx * 0.5, top - 6), (mx + rx, top),
              (mx + rx * 0.8, top + 40), (mx + rx * 0.3, top + 62), (mx - rx * 0.3, top + 62), (mx - rx * 0.8, top + 40)]
    shape(image, hollow, MOUTH, 11)
    draw = ImageDraw.Draw(image)
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).polygon(pts(smooth(hollow)), fill=255)
    tongue = Image.new("RGBA", image.size, (0, 0, 0, 0))
    ImageDraw.Draw(tongue).ellipse(box(mx - rx * 0.5, top + 30, mx + rx * 0.5, top + 80), fill=(218, 92, 98, 255))
    tongue.putalpha(ImageChops.multiply(tongue.getchannel("A"), mask))
    image.alpha_composite(tongue)
    draw = ImageDraw.Draw(image)
    draw.rectangle(box(mx - rx * 0.62, top - 4, mx + rx * 0.62, top + 14), fill=WHITE)
    line(draw, smooth(hollow) + smooth(hollow)[:2], 11)


def head(expression, facing, mouth="closed"):
    turn = FACINGS[facing]
    image = _bare_head(facing).copy()
    sx = 1 - abs(turn) / 400  # features crowd together as the face turns
    ex, ey = CX + turn, CY - 14
    far = max(0.28, 1 - abs(turn) / 190)  # the eye on the far side of the face looks narrower
    left_w, right_w = (far, 1.0) if turn > 0 else (1.0, far) if turn < 0 else (1.0, 1.0)
    # The nose: a round soft bulb whose tip points the way the face is turned.
    lean = turn * 0.32
    nose = [(ex + lean * 0.4 + x, ey + y) for x, y in
            [(-16, 48), (14, 56), (24 + lean, 100), (6 + lean, 128), (-26 + lean * 0.6, 120), (-34, 84)]]
    shape(image, nose, SKIN, 9, shade=SKIN_SHADE, light=(255, 220, 168, 255))
    draw = ImageDraw.Draw(image)
    kind, dx, dy, lid = EYES[expression]
    _glasses(image, ex, ey, sx, left_w, right_w)
    for x, w in ((ex - 86 * sx, left_w), (ex + 86 * sx, right_w)):
        _eye(image, x, ey, kind, dx, dy, lid, w)
    draw = ImageDraw.Draw(image)
    lo, li, ri, ro = BROWS[expression]
    for a, b in (((ex - 134 * sx, ey + lo), (ex - 34 * sx, ey + li)), ((ex + 34 * sx, ey + ri), (ex + 134 * sx, ey + ro))):
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 7)
        line(draw, curve(a, mid, b), 32, INK)
        line(draw, curve(a, mid, b), 19, GREY)
    if expression in ("raised_brow", "wry_smile", "thoughtful"):
        for k, y in enumerate((-196, -174)):
            line(draw, curve((ex - 56 + k * 8, ey + y), (ex, ey + y - 10), (ex + 56 - k * 8, ey + y)), 5, WRINKLE)
    (_open_mouth if mouth == "open" else _mouth)(image, expression, ex + turn * 0.12, CY + 146, sx)
    return image


def coat():
    """520x740: a knee-length brown coat open over a cream waistcoat, with a white neck-cloth and frilled shirt."""
    image = canvas(520, 740)
    body = [(150, 44), (260, 30), (370, 44), (432, 96), (452, 220), (446, 380), (486, 540), (512, 700), (400, 724),
            (260, 712), (120, 724), (8, 700), (34, 540), (74, 380), (68, 220), (88, 96)]
    shape(image, body, COAT, 0, shade=COAT_DEEP, light=COAT_LIGHT)
    draw = ImageDraw.Draw(image)
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).polygon(pts(smooth(body)), fill=255)
    # The waistcoat, seen in the opening of the coat.
    vest = [(190, 90), (260, 118), (330, 90), (350, 300), (360, 520), (260, 552), (160, 520), (170, 300)]
    shape(image, vest, VEST, 11, shade=VEST_SHADE, round_=False)
    draw = ImageDraw.Draw(image)
    for y in range(150, 540, 56):
        draw.ellipse(box(250, y - 11, 272, y + 11), fill=BRASS, outline=INK, width=5 * SS)
    # Coat fronts turned back as lapels, with buttons, and the skirts' folds and pocket flaps.
    for side in (-1, 1):
        x = 260 + side * 104
        lapel = [(260 + side * 70, 88), (260 + side * 120, 64), (260 + side * 170, 120), (260 + side * 100, 300),
                 (260 + side * 100, 540), (260 + side * 96, 700), (260 + side * 70, 700), (260 + side * 74, 520),
                 (260 + side * 82, 300)]
        shape(image, lapel, COAT_LIGHT, 10, round_=False, shade=COAT_DEEP)
        draw = ImageDraw.Draw(image)
        for y in (200, 270, 340, 410):
            draw.ellipse(box(x + side * 18 - 9, y - 9, x + side * 18 + 9, y + 9), fill=COAT_DEEP, outline=INK, width=4 * SS)
        line(draw, curve((x + side * 52, 470), (x + side * 66, 500), (x + side * 40, 530)), 9)
        line(draw, [(x + side * 14, 468), (x + side * 112, 480)], 13)
        line(draw, curve((x + side * 8, 560), (x + side * 40, 640), (x + side * 36, 706)), 7, COAT_DEEP)
    # Shirt frill under the chin, and the white neck-cloth.
    for k in range(5):
        y = 130 + k * 34
        frill = curve((200, y), (230, y + 14), (260, y + 4), (290, y + 14), (320, y))
        line(draw, frill, 14)
        line(draw, frill, 8, LINEN)
    cloth = [(176, 40), (260, 56), (344, 40), (362, 96), (300, 126), (260, 112), (220, 126), (158, 96)]
    shape(image, cloth, LINEN, 11, shade=LINEN_SHADE, round_=False)
    line(ImageDraw.Draw(image), [(260, 66), (260, 114)], 5, LINEN_SHADE)
    draw = ImageDraw.Draw(image)
    line(draw, smooth(body) + smooth(body)[:2], 17)
    return image


def hand(pose):
    return _scholar_hand(pose, sleeve=COAT, sleeve_light=COAT_LIGHT, sleeve_deep=COAT_DEEP, cuff=LINEN,
                         cuff_shade=LINEN_SHADE, finger=1.0, creases=False)


def shoe():
    image = canvas(240, 160)
    draw = shape(image, [(40, 40), (130, 36), (170, 72), (226, 108), (222, 140), (130, 148), (40, 144)],
                 (44, 34, 32, 255), 13, light=(110, 90, 80, 255))
    draw.rounded_rectangle(box(108, 76, 150, 114), radius=5 * SS, fill=BRASS, outline=INK, width=7 * SS)
    draw.rounded_rectangle(box(120, 86, 138, 104), radius=3 * SS, fill=(44, 34, 32, 255))
    return image


def draw(folder):
    for facing in FACINGS:
        for expression in EXPRESSIONS:
            for mouth in ("closed", "open"):
                picture = head(expression, facing, mouth)
                save(picture, folder / f"franklin_head_{facing}_{expression}_{mouth}.png")
    save(coat(), folder / "franklin_coat.png")
    for pose in ("grip", "cup", "point", "open", "fist"):
        save(hand(pose), folder / f"franklin_hand_{pose}.png")
    save(shoe(), folder / "franklin_shoe.png")
    _shadow().save(folder / "franklin_shadow.png")
