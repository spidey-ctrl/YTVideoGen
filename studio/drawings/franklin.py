"""Drawings for franklin: Benjamin Franklin in a brown 18th-century coat, grey shoulder-length hair, small
round spectacles, no hat.

Heads by facing, expression and mouth (the open mouth is a dark hollow with a tongue, wide for the smiling
expressions, used while he speaks a Dialogue Line), the coat with its waistcoat and neck-cloth, hands in brown cuffed sleeves (drawn by the scholar's hand code), buckled shoes
and a shadow.
"""

import functools
import math

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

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
FACINGS = {"front": 0, "right": 26, "left": -26, "profile_right": 40, "profile_left": -40, "wind_a": 0, "wind_b": 0,
           "three_quarter_right": 64, "three_quarter_left": -64, "front_curl": 0, "breeze_a": 0, "breeze_b": 0, "bent": 0}
# Opt-in tidy hair (front_curl, wind_a, wind_b): the grey hair hangs close to the head and ends in curls, and in a wind
# only a small flutter of curls and two short neck-cloth tails show, with no wing-shaped slab beside the head.
TIDY = ("front_curl", "wind_a", "wind_b", "breeze_a", "breeze_b")
# Opt-in drawn turns. three_quarter_*: the face oval is narrower on the far side, the far lens and eye are narrower,
# the nose breaks the far cheek line and the near ear shows. side_*: a true side view (see _side_head), drawn
# for a face that looks to screen right and mirrored for screen left, on its own side-on coat.
SIDE = {"side_right": 1, "side_left": -1}
# Front faces in a wind from screen left: the hair and the ends of the neck-cloth stream to screen right. Two drawings
# that differ in how far they stream, swapped every few frames, make them flutter.
WIND = {"wind_a": 1.0, "wind_b": 0.62, "breeze_a": 1.0, "breeze_b": 0.62}
EXPRESSIONS = ["neutral", "wry_smile", "raised_brow", "thoughtful", "satisfied_smile", "reading", "watching",
               "blink", "frustrated"]

CX, CY = 400, 500
RX, RY = 228, 250


def _face(turn=0):
    out = []
    for i in range(64):
        a = i * math.tau / 64
        x, y = RX * math.cos(a), RY * math.sin(a)
        if y > 0:
            x *= 1 - 0.16 * (y / RY) ** 2
        if abs(turn) >= 60:  # turned three-quarters: the far side of the face is foreshortened
            far = x * turn > 0
            x = x * (0.84 if far else 1.0) + turn * 0.3
        out.append((CX + x, CY + y))
    return out


def _curls(side, top, bottom, width, n=3):
    """One side of hair that ends in n rounded curls, listed from the crown down the outside, along a scalloped hem
    and up the inside (x counted from the head's centre, mirrored by `side`)."""
    out = [(side * 150, top), (side * (width - 36), top + 30), (side * width, top + 110), (side * (width + 4), 20),
           (side * (width + 2), bottom - 90)]
    span = width - 64
    r = span / n / 2
    for k in range(n):
        cx = width - r - 2 * r * k
        for a in (20, 70, 110, 160):
            ang = math.radians(a)
            out.append((side * (cx + r * 0.92 * math.cos(ang)), bottom - 40 + 56 * math.sin(ang)))
    out += [(side * 64, bottom - 70), (side * 62, top + 70)]
    return out


def _tidy_hair(image, wind):
    """Hair that hangs close to the head to the shoulders and ends in curls; in a wind the right side flutters a little."""
    right_pull = 22 * wind
    left = _curls(-1, -205, 270, 246)
    right = [(x + right_pull * (y + 205) / 480, y) for x, y in _curls(1, -205, 270, 246)]
    mass = [(CX + x, CY + y) for x, y in left + [(-60, 120), (0, 120), (60, 120)] + right[::-1]]
    draw = shape(image, mass, GREY, 15, shade=GREY_DARK)
    for side in (-1, 1):
        for k in range(3):
            x = CX + side * (212 + k * 14) + (right_pull * 0.5 if side > 0 else 0)
            strand = [(x + 8 * math.sin(j * 1.7 + k), CY - 40 + 60 * j) for j in range(4)]
            line(draw, smooth(strand, closed=False), 5, GREY_DARK if k % 2 else GREY_LIGHT)


def _back_hair(image, turn, wind=0.0, tidy=False):
    """Long thin grey hair hanging behind the head to the shoulders; the crown is left bare."""
    if tidy:
        return _tidy_hair(image, wind)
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


def _locks(image, turn, wind=0.0, tidy=False):
    """Side locks over the edge of the face, ending in a soft curl on the shoulder."""
    if tidy:  # short locks that end in a curl at the jaw, close to the head
        for side in (-1, 1):
            x = CX + side * 224
            sway = 14 * wind if side > 0 else 0
            shape_ = [(-30, -150), (22, -130), (34, -30), (30, 60), (40, 130), (10, 168), (-26, 140), (-24, 70), (-30, -30)]
            lock = [(x + side * dx * 0.7 + sway * (dy + 150) / 300, CY + dy) for dx, dy in shape_]
            draw = shape(image, lock, GREY, 12, shade=GREY_DARK)
            line(draw, curve((x - side * 4, CY - 110), (x + side * 8, CY - 10), (x + side * 14, CY + 100)), 5, GREY_DARK)
        return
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


def _neck(image, turn=0):
    """A short thick neck from under the chin down to the bottom of the card, so the head sits on the shoulders."""
    s = turn * 0.2 if abs(turn) >= 60 else 0
    neck = [(CX + s - 98, CY + 150), (CX + s + 98, CY + 150), (CX + s + 112, CY + 420), (CX + s - 112, CY + 420)]
    shape(image, neck, SKIN, 15, round_=False, shade=SKIN_SHADE)


def _tied_ends(image, wind):
    """Two short ends hanging from a knot under the chin, lifted to the right by the wind: clearly one piece with the
    neck-cloth, not a flap beside the head."""
    lift = 30 * wind
    for dx, long_, rise in ((-30, 50, 0.35), (16, 58, 1.0)):
        x, y = CX + dx, CY + 336
        tail = [(x - 14, y), (x + 18, y - 4), (x + 40 + lift * rise, y + long_ - lift * rise * 0.5),
                (x + 12 + lift * rise, y + long_ + 6 - lift * rise * 0.5), (x - 4 + lift * rise * 0.5, y + long_ * 0.8)]
        shape(image, tail, LINEN, 10, shade=LINEN_SHADE, round_=False)
    knot = [(CX - 42, CY + 320), (CX - 12, CY + 308), (CX + 22, CY + 312), (CX + 40, CY + 336), (CX + 16, CY + 356),
            (CX - 26, CY + 354)]
    shape(image, knot, LINEN, 11, shade=LINEN_SHADE)


def _cloth(image, wind=0.0, tidy=False, tied=False):
    """The white neck-cloth wrapped round the neck at the bottom of the card, over the neck and under the chin."""
    if wind and not tidy:  # its two ends fly out to the right
        for k, (dy, spread) in enumerate(((0, 1.0), (60, 0.8))):
            end = [(CX + 80, CY + 306 + dy * 0.2), (CX + 170 + 80 * wind * spread, CY + 270 + dy * 0.5 - 20 * wind),
                   (CX + 260 + 120 * wind * spread, CY + 262 + dy * 0.5 + 14 * wind),
                   (CX + 240 + 100 * wind * spread, CY + 320 + dy * 0.4), (CX + 150, CY + 350 + dy * 0.3), (CX + 90, CY + 340)]
            shape(image, end, LINEN, 11, shade=LINEN_SHADE)
    band = [(CX - 150, CY + 318), (CX - 70, CY + 300), (CX, CY + 312), (CX + 70, CY + 300), (CX + 150, CY + 318),
            (CX + 160, CY + 420), (CX - 160, CY + 420)]
    shape(image, band, LINEN, 13, shade=LINEN_SHADE, round_=False)
    line(ImageDraw.Draw(image), [(CX, CY + 316), (CX, CY + 410)], 5, LINEN_SHADE)
    if tied:
        _tied_ends(image, wind)
    elif wind and tidy:  # two short tails that lift a little to the right, never reaching past the hair
        for dy, lift in ((6, 1.0), (46, 0.6)):
            tail = [(CX + 120, CY + 318 + dy * 0.3), (CX + 170, CY + 300 + dy * 0.3 - 16 * wind * lift),
                    (CX + 226 + 20 * wind * lift, CY + 296 + dy * 0.3 - 30 * wind * lift),
                    (CX + 222 + 18 * wind * lift, CY + 340 + dy * 0.3 - 10 * wind * lift), (CX + 160, CY + 360 + dy * 0.3)]
            shape(image, tail, LINEN, 11, shade=LINEN_SHADE)


@functools.lru_cache(maxsize=None)
def _bare_head(facing):
    turn = FACINGS[facing]
    wind = WIND.get(facing, 0.0)
    image = canvas(800, 900)
    tidy = facing in TIDY
    _back_hair(image, turn, wind, tidy)
    _neck(image, turn)
    shape(image, _face(turn), SKIN, 17, shade=SKIN_SHADE, light=(255, 218, 160, 255))
    ex = CX + turn
    for x in (ex - 120, ex + 120):  # round cheeks
        blush = Image.new("L", image.size, 0)
        ImageDraw.Draw(blush).ellipse(box(x - 44, CY + 70, x + 44, CY + 124), fill=70)
        layer = Image.new("RGBA", image.size, (232, 108, 108, 255))
        inside = Image.new("L", image.size, 0)
        ImageDraw.Draw(inside).polygon(pts(_face(turn)), fill=255)
        layer.putalpha(ImageChops.multiply(blush.filter(ImageFilter.GaussianBlur(14 * SS)), inside))
        image.alpha_composite(layer)
    draw = ImageDraw.Draw(image)
    # The double chin and a lined forehead.
    line(draw, curve((ex - 90, CY + 214), (ex, CY + 238), (ex + 90, CY + 214)), 6, WRINKLE)
    for k, y in enumerate((-188, -166)):
        line(draw, curve((ex - 70 + k * 10, CY + y), (ex, CY + y - 8), (ex + 70 - k * 10, CY + y)), 4, WRINKLE)
    _locks(image, turn, wind, tidy)
    _hairline(image, turn)
    _cloth(image, wind, tidy, facing.startswith("breeze"))
    return image


# Eyes: (look dx, look dy, lid) where lid is how much of the top of the eye is covered; "arc" are closed eyes.
EYES = {"neutral": ("open", 0, 2, 0.0), "wry_smile": ("open", 4, 3, 0.08), "raised_brow": ("open", 0, 0, 0.0),
        "thoughtful": ("open", -9, -8, 0.0), "satisfied_smile": ("happy", 0, 0, 0), "reading": ("open", 0, 11, 0.3),
        "watching": ("open", 5, 12, 0.0), "blink": ("shut", 0, 0, 0),
        "frustrated": ("open", 0, 4, 0.1)}
# Height of each brow end above the eye line: left outer, left inner, right inner, right outer.
BROWS = {"neutral": (-84, -88, -88, -84), "wry_smile": (-80, -84, -112, -100), "raised_brow": (-110, -122, -122, -110),
         "thoughtful": (-82, -108, -104, -78), "satisfied_smile": (-92, -96, -96, -92),
         "reading": (-76, -78, -78, -76), "watching": (-92, -100, -100, -92), "blink": (-84, -88, -88, -84),
         "frustrated": (-104, -62, -62, -104)}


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
    elif expression == "frustrated":  # set hard, the corners pulled down
        line(draw, curve((mx - 46 * w, my + 30), (mx - 26 * w, my + 16), (mx + 26 * w, my + 16), (mx + 46 * w, my + 30)), 13)
        for side in (-1, 1):
            line(draw, curve((mx + side * 62 * w, my - 10), (mx + side * 66 * w, my + 14), (mx + side * 54 * w, my + 36)),
                 6, WRINKLE)
    else:
        line(draw, curve((mx - 40 * w, my + 12), (mx, my + 20), (mx + 40 * w, my + 12)), 13)


def _open_mouth(image, expression, mx, my, w):
    """The mouth while he speaks: a dark hollow under the same lip line, with a tongue and a few teeth."""
    draw = ImageDraw.Draw(image)
    wide = expression in ("wry_smile", "satisfied_smile", "frustrated")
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


def _bent_head(expression, mouth):
    """Front-on with the head bent over something low: the whole head has sunk over the neck-cloth, the crown shows
    more, the eyes look down under lowered lids through low spectacles, a small nose and, well clear of it, the mouth."""
    image = canvas(800, 900)
    _tidy_hair(image, 0.0)
    _neck(image)
    _cloth(image, 0.0, True)
    over = canvas(800, 900)
    shape(over, _face(0), SKIN, 17, shade=SKIN_SHADE, light=(255, 218, 160, 255))
    ex, ey = CX, CY + 34
    for x in (ex - 126, ex + 126):
        blush = Image.new("L", over.size, 0)
        ImageDraw.Draw(blush).ellipse(box(x - 40, ey + 78, x + 40, ey + 122), fill=70)
        layer = Image.new("RGBA", over.size, (232, 108, 108, 255))
        layer.putalpha(blush.filter(ImageFilter.GaussianBlur(14 * SS)))
        over.alpha_composite(layer)
    draw = ImageDraw.Draw(over)
    for k, y in enumerate((-148, -120)):
        line(draw, curve((ex - 70 + k * 10, ey + y), (ex, ey + y - 8), (ex + 70 - k * 10, ey + y)), 4, WRINKLE)
    # The crown, tipped toward us: thin strands running forward from the parting on top.
    for k in range(-4, 5):
        line(draw, curve((CX + k * 8, CY - 246), (CX + k * 34, CY - 222), (CX + k * 46, CY - 168 + abs(k) * 10)), 6,
             GREY_DARK if k % 2 else GREY)
    _glasses(over, ex, ey + 14, 1.0, 1.0, 1.0)
    for x in (ex - 86, ex + 86):
        _eye(over, x, ey + 8, "open", 0, 16, 0.42, 1.0)
    draw = ImageDraw.Draw(over)
    for side in (-1, 1):  # calm, level brows
        a, b = (ex + side * 134, ey - 66), (ex + side * 38, ey - 70)
        mid = ((a[0] + b[0]) / 2, ey - 82)
        line(draw, curve(a, mid, b), 30, INK)
        line(draw, curve(a, mid, b), 18, GREY)
    # The nose, seen from above: only the line down one side and round the tip, never a closed oval.
    line(draw, curve((ex + 6, ey + 34), (ex + 16, ey + 68), (ex + 30, ey + 86), (ex + 10, ey + 100), (ex - 18, ey + 90)), 8)
    if mouth == "open":
        _open_mouth(over, expression, ex, ey + 142, 0.8)
    else:
        line(ImageDraw.Draw(over), curve((ex - 38, ey + 148), (ex, ey + 158), (ex + 38, ey + 148)), 12)
    _locks(over, 0, 0.0, True)
    image.alpha_composite(over, (0, 62 * SS))
    return image


def head(expression, facing, mouth="closed"):
    if facing in SIDE:
        return _side_head(expression, SIDE[facing], mouth)
    if facing == "bent":
        return _bent_head(expression, mouth)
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
    if abs(turn) >= 60:  # three-quarters: a longer nose whose tip points to the far side, past the bridge
        d = 1 if turn > 0 else -1
        nose = [(ex + d * x + lean * 0.3, ey + y) for x, y in
                [(-6, 36), (14, 44), (40, 84), (58, 112), (44, 134), (10, 134), (-18, 124), (-24, 92), (-14, 60)]]
    shape(image, nose, SKIN, 9, shade=SKIN_SHADE, light=(255, 220, 168, 255))
    draw = ImageDraw.Draw(image)
    if abs(turn) >= 60:  # three-quarters: the bridge runs down the far side of the nose, and a nostril shows
        d = 1 if turn > 0 else -1
        line(draw, curve((ex + d * 4, ey + 6), (ex + d * 12 + lean * 0.3, ey + 50), (ex + d * 38 + lean * 0.3, ey + 98)), 6)
        line(draw, curve((ex - d * 16 + lean * 0.3, ey + 122), (ex + d * 10 + lean * 0.3, ey + 130), (ex + d * 34 + lean * 0.3, ey + 120)), 5)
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
    if expression == "frustrated":  # the furrow between the brows
        for dx in (-14, 14):
            line(draw, curve((ex + dx * sx, ey - 128), (ex + dx * 1.3 * sx, ey - 100), (ex + dx * sx, ey - 76)), 5, WRINKLE)
    (_open_mouth if mouth == "open" else _mouth)(image, expression, ex + turn * 0.12, CY + 146, sx)
    return image


# ---------------------------------------------------------------------------------------------------------------
# The side view. Drawn for a face that looks to screen right; side_left is the same drawing turned over.
# Neck, ear, one lens seen edge-on with its arm running back to the ear, nose, lips and chin in profile, grey wig
# swept back from a side parting and hanging behind the neck to the shoulders, all inside the head card's frame
# so that the neck lands on the side coat's collar.

SIDE_FACE = [(-120, -235), (-20, -262), (90, -236), (156, -170), (178, -96), (186, -52), (172, -20), (186, 18),
             (222, 52), (252, 84), (240, 102), (204, 104), (206, 128), (214, 146), (201, 159), (208, 174),
             (186, 198), (198, 232), (172, 268), (100, 268), (50, 240), (-60, 190), (-150, 120), (-196, 20),
             (-200, -80), (-178, -180)]
# (y of the brow at its back end, at its front end, relative to the eye line) for each expression.
SIDE_BROWS = {"neutral": (-84, -86), "wry_smile": (-80, -106), "raised_brow": (-112, -118), "thoughtful": (-82, -102),
              "satisfied_smile": (-90, -90), "reading": (-76, -76), "watching": (-96, -100), "blink": (-84, -86),
              "frustrated": (-104, -62)}
LENS_X = 126  # the lens centre in front of the head's centre line, and its half width: round, seen edge-on
LENS_RX, LENS_RY = 30, 54


def _side_neck(image):
    """The neck, thick, rising from the card's bottom to under the ear; the neck-cloth is wound round its foot."""
    neck = [(CX - 80, CY + 100), (CX + 44, CY + 215), (CX + 74, CY + 250), (CX + 84, CY + 430), (CX - 86, CY + 430)]
    shape(image, neck, SKIN, 15, round_=False, shade=SKIN_SHADE)


def _side_cloth(image):
    """The white neck-cloth round the neck's foot, with a small frill hanging at the front of the throat."""
    band = [(CX - 106, CY + 272), (CX - 30, CY + 256), (CX + 50, CY + 262), (CX + 118, CY + 290), (CX + 126, CY + 350),
            (CX + 100, CY + 392), (CX - 20, CY + 398), (CX - 100, CY + 388), (CX - 120, CY + 330)]
    shape(image, band, LINEN, 13, shade=LINEN_SHADE)
    draw = ImageDraw.Draw(image)
    for k in range(3):
        y = CY + 306 + k * 26
        line(draw, curve((CX + 52, y), (CX + 86, y + 14), (CX + 114, y)), 6, LINEN_SHADE)
    line(draw, curve((CX - 100, CY + 330), (CX - 30, CY + 322), (CX + 30, CY + 326)), 5, LINEN_SHADE)


def _side_eye(image, x, y, kind, dx, dy, lid):
    draw = ImageDraw.Draw(image)
    rx, ry = 19, 22
    if kind == "shut":
        line(draw, curve((x - 17, y - 2), (x + 2, y + 10), (x + 20, y - 2)), 7)
        return
    if kind == "happy":
        line(draw, curve((x - 17, y + 7), (x + 2, y - 12), (x + 20, y + 7)), 8)
        return
    draw.ellipse(box(x - rx, y - ry, x + rx, y + ry), fill=WHITE, outline=INK, width=5 * SS)
    px, py = x + 7 + dx * 0.5, y + dy
    draw.ellipse(box(px - 10, py - 10, px + 10, py + 10), fill=INK)
    draw.ellipse(box(px + 1, py - 8, px + 6, py - 3), fill=WHITE)
    if lid:  # only the top of the eye is covered, and never so much that the pupil is lost
        cover = Image.new("L", image.size, 0)
        cd = ImageDraw.Draw(cover)
        cd.ellipse(box(x - rx, y - ry, x + rx, y + ry), fill=255)
        cd.rectangle(box(0, y - ry + 2 * ry * lid, 800, 900), fill=0)
        image.paste(SKIN, mask=cover)
        draw = ImageDraw.Draw(image)
        edge = y - ry + 2 * ry * lid
        line(draw, [(x - rx * 0.95, edge), (x + rx * 0.95, edge)], 5)
        draw.ellipse(box(x - rx, y - ry, x + rx, y + ry), outline=INK, width=5 * SS)


def _side_mouth(image, expression, mouth):
    """Lips in the face outline (mouth line at y CY+150, front at x CX+206); the line runs back into the cheek."""
    draw = ImageDraw.Draw(image)
    fx, fy = CX + 204, CY + 150
    if mouth == "open":
        hollow = [(fx - 6, fy - 6), (fx - 60, fy - 3), (fx - 96, fy + 2), (fx - 78, fy + 34), (fx - 30, fy + 42),
                  (fx - 4, fy + 24)]
        if expression in ("wry_smile", "satisfied_smile"):
            hollow = [(fx - 6, fy - 6), (fx - 60, fy - 8), (fx - 104, fy - 14), (fx - 84, fy + 30), (fx - 30, fy + 42),
                      (fx - 4, fy + 24)]
        shape(image, hollow, MOUTH, 10)
        mask = Image.new("L", image.size, 0)
        ImageDraw.Draw(mask).polygon(pts(smooth(hollow)), fill=255)
        tongue = Image.new("RGBA", image.size, (0, 0, 0, 0))
        ImageDraw.Draw(tongue).ellipse(box(fx - 84, fy + 18, fx - 20, fy + 54), fill=(218, 92, 98, 255))
        tongue.putalpha(ImageChops.multiply(tongue.getchannel("A"), mask))
        image.alpha_composite(tongue)
        draw = ImageDraw.Draw(image)
        draw.rectangle(box(fx - 70, fy - 6, fx - 14, fy + 6), fill=WHITE)
        line(draw, smooth(hollow) + smooth(hollow)[:2], 8)
        end = (fx - 98, fy - (10 if expression in ("wry_smile", "satisfied_smile") else -2))
    elif expression in ("wry_smile", "satisfied_smile"):
        lift = 30 if expression == "wry_smile" else 26
        line(draw, curve((fx - 4, fy), (fx - 56, fy + 8), (fx - 96, fy - 6), (fx - 116, fy - lift)), 9)
        end = (fx - 116, fy - lift)
    elif expression in ("frustrated", "puzzled"):
        line(draw, curve((fx - 4, fy + 2), (fx - 60, fy + 4), (fx - 96, fy + 10), (fx - 108, fy + 28)), 9)
        end = (fx - 108, fy + 28)
    else:
        line(draw, curve((fx - 4, fy), (fx - 56, fy + 6), (fx - 96, fy + 4)), 9)
        end = (fx - 96, fy + 4)
    # The cheek line round the corner of the mouth.
    if expression in ("wry_smile", "satisfied_smile"):
        line(draw, curve((end[0] + 6, end[1] - 22), (end[0] - 16, end[1] - 2), (end[0] + 2, end[1] + 22)), 5, WRINKLE)
    elif expression in ("frustrated", "puzzled"):
        line(draw, curve((fx - 70, fy - 34), (fx - 108, fy - 8), (end[0] - 4, end[1] + 22)), 5, WRINKLE)
    else:
        line(draw, curve((end[0] + 4, end[1] - 16), (end[0] - 8, end[1]), (end[0] + 4, end[1] + 14)), 4, WRINKLE)


@functools.lru_cache(maxsize=None)
def _side_head_base():
    """Back hair behind, then neck, then the face, then the wig over the crown, the ear, the neck-cloth."""
    image = canvas(800, 900)
    # Long hair behind the neck first.
    hem = []
    for k in range(3):  # three curls along the hem, from the outside in
        cx = -216 + 52 * k
        for a in (160, 110, 70, 20):
            ang = math.radians(a)
            hem.append((cx - 24 * math.cos(ang) * -1 * 0 + 22 * math.cos(math.radians(180 - a)) * -1, 252 + 34 * math.sin(ang)))
    back = [(CX + x, CY + y) for x, y in
            [(-190, -150), (-232, -60), (-244, 60), (-240, 150), (-232, 226)] + hem + [(-84, 220), (-76, 100), (-74, -60), (-112, -170)]]
    shape(image, back, GREY, 15, shade=GREY_DARK)
    _side_neck(image)
    face = [(CX + x, CY + y) for x, y in SIDE_FACE]
    shape(image, face, SKIN, 17, shade=SKIN_SHADE, light=(255, 218, 160, 255))
    # Cheek blush.
    blush = Image.new("L", image.size, 0)
    ImageDraw.Draw(blush).ellipse(box(CX + 60, CY + 70, CX + 150, CY + 130), fill=70)
    layer = Image.new("RGBA", image.size, (232, 108, 108, 255))
    inside = Image.new("L", image.size, 0)
    ImageDraw.Draw(inside).polygon(pts(smooth(face)), fill=255)
    layer.putalpha(ImageChops.multiply(blush.filter(ImageFilter.GaussianBlur(14 * SS)), inside))
    image.alpha_composite(layer)
    draw = ImageDraw.Draw(image)
    line(draw, curve((CX + 70, CY + 236), (CX + 130, CY + 244), (CX + 176, CY + 232)), 5, WRINKLE)  # double chin
    # The wig over the crown and behind the ear.
    wig = [(CX + x, CY + y) for x, y in
           [(160, -166), (100, -236), (-10, -266), (-130, -246), (-204, -170), (-226, -40), (-216, 70), (-186, 150),
            (-120, 150), (-72, 96), (-48, 20), (-30, -60), (30, -118), (96, -146)]]
    draw = shape(image, wig, GREY, 15, shade=GREY_DARK)
    for k in range(9):  # strands swept back from the parting
        a = (CX + 100 - k * 3, CY - 190 + k * 3)
        mid = (CX - 10 - k * 20, CY - 232 + k * 26)
        end = (CX - 130 - k * 10, CY - 96 + k * 34)
        line(draw, curve(a, mid, end), 5, GREY_DARK if k % 2 else GREY_LIGHT)
    line(draw, curve((CX + 154, CY - 166), (CX + 120, CY - 212), (CX + 72, CY - 244)), 6, INK)  # the side parting
    # The ear, in front of the wig's edge.
    ear = [(CX + x, CY + y) for x, y in [(-60, -26), (-18, -42), (20, -18), (28, 30), (6, 70), (-34, 62), (-52, 20)]]
    draw = shape(image, ear, SKIN, 11, shade=SKIN_SHADE)
    line(draw, curve((CX - 36, CY - 10), (CX - 2, CY - 14), (CX + 6, CY + 20), (CX - 14, CY + 48)), 6, WRINKLE)
    # Nostril, and the line from the nose wing down to the lip.
    line(draw, curve((CX + 196, CY + 86), (CX + 214, CY + 82), (CX + 226, CY + 90)), 5)
    # Hair on the back of the head hangs in front of the neck's back edge: a few long strands to the shoulders.
    for k in range(5):
        x0 = CX - 150 - 12 * k
        line(draw, curve((x0 + 20, CY + 130), (x0 + 12, CY + 180), (x0 + 22, CY + 224)), 5, GREY_DARK if k % 2 else GREY_LIGHT)
    _side_cloth(image)
    return image


def _side_head(expression, direction, mouth="closed"):
    image = _side_head_base().copy()
    kind, dx, dy, lid = EYES[expression]
    ey = CY - 14
    lx = CX + LENS_X
    # The spectacles: one lens seen edge-on, its arm running back along the temple to the ear, and the bridge to the nose.
    tint = Image.new("RGBA", image.size, (0, 0, 0, 0))
    ImageDraw.Draw(tint).ellipse(box(lx - LENS_RX, ey - LENS_RY, lx + LENS_RX, ey + LENS_RY), fill=GLASS)
    image.alpha_composite(tint)
    draw = ImageDraw.Draw(image)
    line(draw, curve((lx - LENS_RX + 2, ey - 14), (CX + 40, ey - 18), (CX - 8, ey - 30)), 6)
    _side_eye(image, lx + 4, ey + 2, kind, dx, dy, lid)
    draw = ImageDraw.Draw(image)
    draw.ellipse(box(lx - LENS_RX, ey - LENS_RY, lx + LENS_RX, ey + LENS_RY), outline=INK, width=7 * SS)
    line(draw, curve((lx - 12, ey - 34), (lx - 4, ey - 42), (lx + 8, ey - 44)), 4, WHITE)
    line(draw, curve((lx + LENS_RX - 2, ey - 6), (CX + 170, ey - 8), (CX + 178, ey + 6)), 6)  # bridge to the nose
    back, front = SIDE_BROWS[expression]
    a, b = (CX + 86, ey + back), (CX + 176, ey + front)
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 8)
    line(draw, curve(a, mid, b), 32, INK)
    line(draw, curve(a, mid, b), 19, GREY)
    if expression in ("raised_brow", "wry_smile", "thoughtful"):
        for k, y in enumerate((-190, -168)):
            line(draw, curve((CX + 84 + k * 10, ey + y), (CX + 132, ey + y - 8), (CX + 168 - k * 8, ey + y + 4)), 5, WRINKLE)
    if expression == "frustrated":  # the furrow above the nose, and the brow's weight on the lid
        for dxx in (0, 14):
            line(draw, curve((CX + 160 + dxx, ey - 128), (CX + 170 + dxx, ey - 100), (CX + 162 + dxx, ey - 74)), 5, WRINKLE)
    line(draw, curve((CX + 76, ey + 40), (CX + 62, ey + 54), (CX + 70, ey + 72)), 4, WRINKLE)  # crow's foot
    _side_mouth(image, expression, mouth)
    return image if direction > 0 else ImageOps.mirror(image)


def side_coat():
    """520x740: the coat seen from the side, facing screen right: chest and waistcoat at the right, the skirts swept
    back at the left, a shoulder cap where the sleeve joins; the neck-cloth is on the head card."""
    image = canvas(520, 740)
    body = [(150, 70), (262, 40), (374, 70), (396, 170), (392, 300), (394, 470), (384, 640), (376, 712), (260, 724),
            (130, 732), (80, 700), (62, 600), (96, 480), (116, 330), (108, 180)]
    shape(image, body, COAT, 0, shade=COAT_DEEP, light=COAT_LIGHT)
    draw = ImageDraw.Draw(image)
    # The waistcoat down the front edge, the coat front turned back over it.
    vest = [(330, 80), (362, 160), (378, 300), (386, 470), (370, 560), (332, 548), (338, 380), (326, 200)]
    shape(image, vest, VEST, 10, shade=VEST_SHADE, round_=False)
    draw = ImageDraw.Draw(image)
    for y in range(160, 520, 60):
        draw.ellipse(box(346, y - 10, 366, y + 10), fill=BRASS, outline=INK, width=5 * SS)
    # Coat skirt: the back vent and the folds of the skirt, a pocket flap with its button.
    line(draw, curve((200, 560), (186, 640), (200, 724)), 8)
    line(draw, curve((230, 440), (238, 560), (250, 700)), 6, COAT_DEEP)
    line(draw, curve((170, 330), (160, 420), (130, 520)), 6, COAT_DEEP)
    line(draw, [(262, 456), (344, 468)], 11)
    draw.ellipse(box(334, 470, 356, 492), fill=COAT_DEEP, outline=INK, width=4 * SS)
    # The shoulder cap and sleeve seam where the arm joins (the arm is drawn in front of it).
    cap = [(260 + 66 * math.cos(a * math.tau / 24), 142 + 62 * math.sin(a * math.tau / 24)) for a in range(24)]
    shape(image, cap, COAT, 12, shade=COAT_DEEP, light=COAT_LIGHT)
    line(ImageDraw.Draw(image), smooth(body) + smooth(body)[:2], 17)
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


def desk_coat():
    """900x740: the coat of a man sitting at a desk, seen from in front: broad rounded shoulders that stand out well
    beside his head, lapels, the waistcoat, and his left arm (screen right) going down behind the desk. The writing arm
    is the rig's own, from the other shoulder."""
    image = canvas(900, 740)
    body = [(330, 52), (450, 38), (570, 52), (690, 96), (790, 150), (842, 250), (858, 420), (866, 720), (450, 730),
            (34, 720), (42, 420), (58, 250), (110, 150), (210, 96)]
    shape(image, body, COAT, 0, shade=COAT_DEEP, light=COAT_LIGHT)
    draw = ImageDraw.Draw(image)
    vest = [(380, 100), (450, 130), (520, 100), (540, 300), (548, 700), (352, 700), (360, 300)]
    shape(image, vest, VEST, 11, shade=VEST_SHADE, round_=False)
    draw = ImageDraw.Draw(image)
    for y in range(190, 640, 62):
        draw.ellipse(box(440, y - 12, 462, y + 12), fill=BRASS, outline=INK, width=5 * SS)
    for side in (-1, 1):
        lapel = [(450 + side * 70, 92), (450 + side * 140, 70), (450 + side * 210, 150), (450 + side * 128, 340),
                 (450 + side * 112, 700), (450 + side * 92, 700), (450 + side * 96, 320)]
        shape(image, lapel, COAT_LIGHT, 11, round_=False, shade=COAT_DEEP)
        draw = ImageDraw.Draw(image)
        for y in (250, 330, 410):
            draw.ellipse(box(450 + side * 150 - 10, y - 10, 450 + side * 150 + 10, y + 10), fill=BRASS, outline=INK,
                         width=4 * SS)
    # The seam between the body and the upper arm on each side, so that the shoulders read as shoulders.
    line(draw, curve((738, 170), (706, 300), (700, 480), (716, 700)), 12)
    line(draw, curve((162, 170), (190, 260), (200, 330)), 12)
    cloth = [(372, 46), (450, 62), (528, 46), (548, 104), (488, 134), (450, 118), (412, 134), (352, 104)]
    shape(image, cloth, LINEN, 11, shade=LINEN_SHADE, round_=False)
    line(ImageDraw.Draw(image), smooth(body) + smooth(body)[:2], 17)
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
    for facing in SIDE:
        for expression in EXPRESSIONS:
            for mouth in ("closed", "open"):
                save(head(expression, facing, mouth), folder / f"franklin_head_{facing}_{expression}_{mouth}.png")
        # Side views only: the eyes up and one brow lifted ("musing"), then the mouth turned down too ("puzzled"). Neither
        # draws the forehead lines, which stick out past the wig in profile.
        for expression in ("musing", "puzzled"):
            EYES[expression], SIDE_BROWS[expression] = EYES["thoughtful"], (-90, -116)
            for mouth in ("closed", "open"):
                save(head(expression, facing, mouth), folder / f"franklin_head_{facing}_{expression}_{mouth}.png")
    save(coat(), folder / "franklin_coat.png")
    save(side_coat(), folder / "franklin_coat_side.png")
    save(desk_coat(), folder / "franklin_coat_desk.png")
    for pose in ("grip", "cup", "point", "open", "fist"):
        save(hand(pose), folder / f"franklin_hand_{pose}.png")
    save(shoe(), folder / "franklin_shoe.png")
    _shadow().save(folder / "franklin_shadow.png")
