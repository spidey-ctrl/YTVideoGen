"""Shared 2.5D hand-drawn 1910s character illustration engine and shared handheld prop cards.

Produces bold ink-outlined bean-head portraits (with expressive brows, eyes, teeth, tongues,
hairstyles, mustaches, and period hats/caps across front/left/right/back facings), tailored
1910s coats/uniforms/overalls/skirts, sleeved hands, period boots/shoes, and shared handheld props
(brass pocket watch, glowing oil lantern, tunnel pickaxe, wooden demo crate).
"""

import functools
import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from studio.drawings.otto import (
    INK,
    LINEN,
    LINEN_SHADE,
    MOUTH,
    SS,
    TONGUE,
    WHITE,
    box,
    canvas,
    curve,
    line,
    pts,
    save,
    shadow as _shadow,
    shape,
    smooth,
)

FACINGS = {"front": 0, "right": 56, "left": -56}
EXPRESSIONS = [
    "neutral",
    "proud",
    "determined",
    "alert",
    "skeptical",
    "somber",
    "anxious",
    "blink",
]

# Standard 640x720 head framing: keeps entire head & hat comfortably inside 0.33m safety_hood dome
# while eyes (~358) and mouth (~468) sit dead-center inside safety_hood's transparent mica viewport.
HW, HH = 640, 720
CX, CY = 320, 392
RX, RY = 152, 192

# Brow endpoints (outer_l, inner_l, inner_r, outer_r) relative to eye line ey
BROWS = {
    "neutral": (-66, -72, -72, -66),
    "proud": (-76, -86, -86, -76),
    "determined": (-62, -52, -52, -62),
    "alert": (-96, -108, -108, -96),
    "skeptical": (-60, -64, -98, -82),
    "somber": (-60, -88, -88, -60),
    "anxious": (-66, -98, -98, -66),
    "blink": (-66, -72, -72, -66),
}


def _mix(col, delta):
    return tuple(max(0, min(255, v + delta)) for v in col[:3]) + (col[3] if len(col) > 3 else 255,)


def _egg(cx=CX, cy=CY, rx=RX, ry=RY, jaw=0.26):
    out = []
    for i in range(56):
        a = i * math.tau / 56
        x, y = rx * math.cos(a), ry * math.sin(a)
        if y > 0:
            x *= 1.0 - jaw * (y / ry) ** 2
        out.append((cx + x, cy + y))
    return out


def _draw_ears(image, turn, skin, shade):
    s = -turn * 0.28
    for side in (-1, 1):
        if (side == -1 and turn < -40) or (side == 1 and turn > 40):
            continue
        x = CX + side * (RX - 4) + s
        ear = [(x + side * dx, CY + 6 + dy) for dx, dy in
               [(-10, -36), (20, -32), (30, 0), (22, 38), (-8, 40), (-14, 0)]]
        draw = shape(image, ear, skin, 9, shade=shade)
        line(draw, curve((x + side * 4, CY - 14), (x + side * 14, CY + 6), (x + side * 4, CY + 24)), 5, _mix(shade, -26))


def _draw_hair_top(image, style, hair_col, hair_hi, hair_dk, turn, back=False):
    s = turn * (0.28 if not back else 0.0)
    top = CY - RY
    if style == "woman_bun":
        # Full waves over crown + large twisted chignon bun at back/crown top
        bun_x = CX - turn * 0.35
        bun_y = top - 28 if not back else top + 58
        shape(image, _egg(bun_x, bun_y, 76, 62, jaw=0.08), hair_col, 11, shade=hair_dk, light=hair_hi)
        if back:
            back_mass = _egg(CX, CY - 18, RX + 14, RY + 8, jaw=0.14)
            shape(image, back_mass, hair_col, 12, shade=hair_dk, light=hair_hi)
            shape(image, _egg(CX, top + 68, 86, 70, jaw=0.08), hair_col, 11, shade=hair_dk, light=hair_hi)
            draw = ImageDraw.Draw(image)
            for dx in (-58, 0, 58):
                line(draw, curve((CX + dx, top + 20), (CX + dx * 0.6, CY), (CX + dx * 0.3, CY + 140)), 5, hair_dk)
            return
        crown = [
            (CX - RX - 12, CY - 24), (CX - RX - 18, top + 60), (CX - 110, top - 16),
            (CX + s, top - 24), (CX + 110, top - 16), (CX + RX + 18, top + 60),
            (CX + RX + 12, CY - 24), (CX + RX - 12, CY - 82), (CX + s + 18, top + 34),
            (CX - RX + 12, CY - 82),
        ]
        shape(image, crown, hair_col, 11, shade=hair_dk, light=hair_hi)
        return

    if back:
        cap = _egg(CX, CY - 12, RX + 8, RY + 4, jaw=0.16)
        shape(image, cap, hair_col, 12, shade=hair_dk, light=hair_hi)
        draw = ImageDraw.Draw(image)
        for y in range(CY - 120, CY + 120, 44):
            line(draw, curve((CX - 86, y), (CX, y - 14), (CX + 86, y)), 4, hair_dk)
        return

    # Neat 1910s men's cropped or parted hair cap
    part_x = CX + s - 42 if style != "curly" else CX + s
    hair = [
        (CX - RX - 6, CY - 16), (CX - RX - 8, top + 72), (CX - 116, top - 8),
        (CX, top - 22), (CX + 118, top - 8), (CX + RX + 8, top + 72),
        (CX + RX + 6, CY - 16), (CX + RX - 10, CY - 84), (part_x + 48, top + 38),
        (part_x, top + 28), (part_x - 36, top + 44), (CX - RX + 10, CY - 84),
    ]
    shape(image, hair, hair_col, 11, shade=hair_dk, light=hair_hi)
    draw = ImageDraw.Draw(image)
    line(draw, curve((CX - 70, top + 10), (part_x, top + 26), (CX + 80, top + 8)), 5, hair_dk)


def _draw_hat(image, hat, turn, back=False):
    if not hat:
        return
    s = turn * (0.25 if not back else 0.0)
    cy_hat = CY - 148
    if hat in ("bowler_dark", "bowler_tan"):
        col = (44, 42, 48, 255) if hat == "bowler_dark" else (134, 108, 80, 255)
        hi = (88, 84, 96, 255) if hat == "bowler_dark" else (184, 152, 118, 255)
        dk = (20, 18, 24, 255) if hat == "bowler_dark" else (84, 64, 46, 255)
        dome = [(CX + s + x, cy_hat + y) for x, y in [
            (-136, 16), (-128, -68), (-82, -118), (0, -130), (82, -118), (128, -68), (136, 16)
        ]]
        shape(image, dome, col, 12, shade=dk, light=hi)
        # Hatband + curved bowler brim
        draw = ImageDraw.Draw(image)
        line(draw, curve((CX + s - 132, cy_hat + 4), (CX + s, cy_hat + 12), (CX + s + 132, cy_hat + 4)),
             24, (24, 20, 24, 255))
        brim = curve((CX + s - 186, cy_hat + 10), (CX + s - 120, cy_hat + 28), (CX + s, cy_hat + 26),
                     (CX + s + 120, cy_hat + 28), (CX + s + 186, cy_hat + 10))
        line(draw, brim, 26, INK)
        line(draw, brim, 16, col)
    elif hat == "police_cap":
        col, dk, hi = (32, 46, 82, 255), (18, 24, 46, 255), (68, 92, 146, 255)
        crown = [(CX + s + x, cy_hat + y) for x, y in [
            (-144, 14), (-164, -48), (-118, -96), (0, -104), (118, -96), (164, -48), (144, 14)
        ]]
        shape(image, crown, col, 12, shade=dk, light=hi)
        draw = ImageDraw.Draw(image)
        line(draw, [(CX + s - 142, cy_hat + 4), (CX + s + 142, cy_hat + 4)], 22, (20, 24, 34, 255))
        if not back:
            # Shiny black leather peak visor + brass police shield badge
            visor = curve((CX + s - 126, cy_hat + 16), (CX + s, cy_hat + 44), (CX + s + 126, cy_hat + 16))
            line(draw, visor, 28, INK)
            line(draw, visor, 14, (44, 48, 62, 255))
            draw.polygon(pts([(CX + s, cy_hat - 68), (CX + s + 24, cy_hat - 50), (CX + s + 16, cy_hat - 18),
                              (CX + s - 16, cy_hat - 18), (CX + s - 24, cy_hat - 50)]),
                         fill=(232, 186, 68, 255), outline=INK, width=5 * SS)
    elif hat in ("work_cap", "boater", "watch_cap"):
        if hat == "boater":
            col, dk, hi = (224, 198, 128, 255), (168, 138, 76, 255), (250, 232, 174, 255)
            ribbon = (164, 38, 42, 255)
            shape(image, [(CX + s - 134, cy_hat + 10), (CX + s - 128, cy_hat - 68),
                          (CX + s + 128, cy_hat - 68), (CX + s + 134, cy_hat + 10)], col, 11, round_=False, shade=dk, light=hi)
            draw = ImageDraw.Draw(image)
            line(draw, [(CX + s - 130, cy_hat - 10), (CX + s + 130, cy_hat - 10)], 22, ribbon)
            line(draw, [(CX + s - 196, cy_hat + 14), (CX + s + 196, cy_hat + 14)], 22, INK)
            line(draw, [(CX + s - 192, cy_hat + 14), (CX + s + 192, cy_hat + 14)], 12, col)
        elif hat == "watch_cap":
            col, dk, hi = (54, 58, 68, 255), (28, 30, 38, 255), (92, 98, 114, 255)
            dome = [(CX + s + x, cy_hat + y) for x, y in [
                (-148, 22), (-142, -52), (-84, -104), (0, -118), (84, -104), (142, -52), (148, 22)
            ]]
            shape(image, dome, col, 11, shade=dk, light=hi)
            cuff = [(CX + s - 152, cy_hat + 24), (CX + s - 148, cy_hat - 18),
                    (CX + s + 148, cy_hat - 18), (CX + s + 152, cy_hat + 24)]
            shape(image, cuff, _mix(col, 14), 9, shade=dk)
        else:  # flat 1910s work cap
            col, dk, hi = (108, 92, 74, 255), (68, 56, 44, 255), (146, 128, 104, 255)
            cap = [(CX + s - 150, cy_hat + 16), (CX + s - 134, cy_hat - 62),
                   (CX + s + 10, cy_hat - 78), (CX + s + 148, cy_hat - 36), (CX + s + 152, cy_hat + 16)]
            shape(image, cap, col, 11, shade=dk, light=hi)
            if not back:
                draw = ImageDraw.Draw(image)
                visor = curve((CX + s - 122, cy_hat + 18), (CX + s + 18, cy_hat + 36), (CX + s + 132, cy_hat + 14))
                line(draw, visor, 22, INK)
                line(draw, visor, 12, dk)
    elif hat == "feathered_band":
        # Woven geometric headband & twin upright feathers for Morgan's Plains disguise ('Big Chief Mason')
        band_y = cy_hat + 22
        draw = ImageDraw.Draw(image)
        for fx, fa in ((-64, -18), (-22, -6)):
            bx, by = CX + s + fx, band_y - 12
            tip_x = bx + int(115 * math.sin(math.radians(fa)))
            tip_y = by - int(115 * math.cos(math.radians(fa)))
            poly = [(bx - 16, by), (tip_x - 10, tip_y + 18), (tip_x, tip_y),
                    (tip_x + 14, tip_y + 22), (bx + 16, by)]
            shape(image, poly, (242, 236, 224, 255), 8, shade=(194, 186, 172, 255))
            draw = ImageDraw.Draw(image)
            line(draw, [(tip_x - 6, tip_y + 6), (tip_x, tip_y), (tip_x + 8, tip_y + 10)], 10, (36, 30, 28, 255))
        draw.rounded_rectangle(box(CX + s - 148, band_y - 14, CX + s + 148, band_y + 22),
                               radius=8 * SS, fill=(164, 52, 42, 255), outline=INK, width=7 * SS)
        for kx in range(-108, 120, 44):
            draw.polygon(pts([(CX + s + kx, band_y - 8), (CX + s + kx + 14, band_y + 4),
                              (CX + s + kx, band_y + 16), (CX + s + kx - 14, band_y + 4)]),
                         fill=(236, 198, 92, 255), outline=INK, width=3 * SS)


def _draw_mustache(image, style, ex, my_top, col):
    if not style:
        return
    draw = ImageDraw.Draw(image)
    if style == "neat":
        pts_m = [(ex + x, my_top + y) for x, y in [(-58, 10), (-26, -8), (0, -4), (26, -8), (58, 10), (24, 14), (0, 8), (-24, 14)]]
        shape(image, pts_m, col, 7, shade=_mix(col, -25))
    elif style == "walrus":
        pts_m = [(ex + x, my_top + y) for x, y in [(-72, 24), (-44, -12), (0, -6), (44, -12), (72, 24), (42, 30), (0, 14), (-42, 30)]]
        shape(image, pts_m, col, 8, shade=_mix(col, -25))
    elif style == "pencil":
        line(draw, curve((ex - 46, my_top + 6), (ex - 16, my_top - 4), (ex, my_top)), 10, col)
        line(draw, curve((ex, my_top), (ex + 16, my_top - 4), (ex + 46, my_top + 6)), 10, col)


def _draw_eyes(draw, expr, ex, ey, skin, eye_col=(36, 26, 22, 255), lashes=False):
    pair = ((ex - 64, ey, 1), (ex + 64, ey, -1))
    if expr == "blink":
        for x, y, _ in pair:
            line(draw, curve((x - 28, y - 2), (x, y + 10), (x + 28, y - 2)), 9)
        return
    wide = {
        "neutral": (28, 20), "proud": (28, 22), "determined": (28, 18),
        "alert": (32, 30), "skeptical": (28, 17), "somber": (28, 16), "anxious": (30, 25),
    }[expr]
    look = {
        "skeptical": (-6, 4), "somber": (0, 7), "anxious": (-4, -3),
        "determined": (4, 0), "alert": (0, 0), "proud": (0, 0), "neutral": (0, 2),
    }[expr]
    pupil = 10 if expr != "alert" else 8
    for x, y, d in pair:
        draw.ellipse(box(x - wide[0], y - wide[1], x + wide[0], y + wide[1]),
                     fill=WHITE, outline=INK, width=6 * SS)
        px, py = x + look[0], y + look[1]
        draw.ellipse(box(px - pupil, py - pupil, px + pupil, py + pupil), fill=eye_col)
        draw.ellipse(box(px + 1, py - pupil + 2, px + 5, py - pupil + 6), fill=WHITE)
        if expr in ("skeptical", "somber"):
            draw.chord(box(x - wide[0] - 2, y - wide[1] - 2, x + wide[0] + 2, y + wide[1] + 2),
                       180, 360, fill=skin)
            tilt_y = 2 if expr == "skeptical" else 4
            line(draw, [(x - 32, y - tilt_y), (x + 32, y + (tilt_y * -d if expr == "skeptical" else tilt_y))], 9)
        elif expr == "determined":
            line(draw, [(x - 32 * d, y - 16), (x + 32 * d, y - 6)], 9)
        elif lashes:
            line(draw, curve((x - 30, y - 14), (x + 8, y - 22), (x + 34, y - 24)), 8)


def _draw_mouth(image, expr, mouth, mx, my, skin, lips_col=None):
    draw = ImageDraw.Draw(image)
    if mouth == "open":
        rx, ry = {
            "alert": (42, 54), "proud": (46, 40), "determined": (42, 36),
            "somber": (38, 34), "anxious": (40, 40), "skeptical": (38, 32),
        }.get(expr, (42, 38))
        draw.ellipse(box(mx - rx, my - ry * 0.25, mx + rx, my + ry), fill=MOUTH, outline=INK, width=8 * SS)
        if expr in ("proud", "determined", "alert"):
            teeth, inside = Image.new("L", image.size, 0), Image.new("L", image.size, 0)
            ImageDraw.Draw(teeth).rectangle(box(mx - rx * 0.80, my - ry * 0.22, mx + rx * 0.80, my + ry * 0.20), fill=255)
            ImageDraw.Draw(inside).ellipse(box(mx - rx, my - ry * 0.25, mx + rx, my + ry), fill=255)
            image.paste(WHITE, (0, 0), ImageChops.darker(teeth, inside))
            draw = ImageDraw.Draw(image)
            line(draw, [(mx - rx * 0.80, my + ry * 0.20), (mx + rx * 0.80, my + ry * 0.20)], 4)
        draw.chord(box(mx - rx * 0.62, my + ry * 0.36, mx + rx * 0.62, my + ry * 0.94), 0, 180, fill=TONGUE)
        draw.ellipse(box(mx - rx, my - ry * 0.25, mx + rx, my + ry), outline=INK, width=8 * SS)
        return
    if expr == "proud":
        # Clean crescent beaming teeth smile separated cleanly below mustache
        draw.chord(box(mx - 36, my - 18, mx + 36, my + 24), 0, 180, fill=WHITE, outline=INK, width=5 * SS)
        return
    shapes = {
        "neutral": [(-32, 4), (0, 10), (32, 4)],
        "determined": [(-32, 6), (0, 0), (32, 6)],
        "alert": [(-24, 10), (0, 4), (24, 10)],
        "skeptical": [(-32, 12), (0, 4), (34, -10)],
        "somber": [(-32, 14), (0, 0), (32, 14)],
        "anxious": [(-32, 14), (-10, 4), (10, 8), (32, 14)],
        "blink": [(-32, 4), (0, 10), (32, 4)],
    }[expr]
    if shapes is None:
        draw.ellipse(box(mx - 18, my - 6, mx + 18, my + 26), fill=MOUTH, outline=INK, width=7 * SS)
    else:
        col = lips_col if lips_col else INK
        line(draw, curve(*[(mx + x, my + y) for x, y in shapes]), 9, col)


def _head_base(cfg, facing):
    turn = FACINGS[facing]
    skin, shade = cfg["skin"], cfg["skin_shade"]
    light = _mix(skin, 34)
    image = canvas(HW, HH)
    _draw_ears(image, turn, skin, shade)
    shape(image, _egg(jaw=cfg.get("jaw", 0.26)), skin, 13, shade=shade, light=light)
    if cfg.get("soot"):
        ex = CX + turn
        smudge = Image.new("L", image.size, 0)
        sd = ImageDraw.Draw(smudge)
        for sx, sy, sr in ((ex - 72, CY + 54, 34), (ex + 54, CY - 62, 26), (ex + 38, CY + 82, 28)):
            sd.ellipse(box(sx - sr, sy - sr * 0.7, sx + sr, sy + sr * 0.7), fill=95)
        layer = Image.new("RGBA", image.size, (46, 38, 34, 255))
        layer.putalpha(smudge.filter(ImageFilter.GaussianBlur(12 * SS)))
        image.alpha_composite(layer)
    elif cfg.get("blush"):
        ex = CX + turn
        face_mask = Image.new("L", image.size, 0)
        ImageDraw.Draw(face_mask).polygon(pts(smooth(_egg(jaw=cfg.get("jaw", 0.26)))), fill=255)
        for x in (ex - 88, ex + 88):
            blush = Image.new("L", image.size, 0)
            ImageDraw.Draw(blush).ellipse(box(x - 26, CY + 38, x + 26, CY + 66), fill=58)
            clipped = ImageChops.darker(blush.filter(ImageFilter.GaussianBlur(9 * SS)), face_mask)
            layer = Image.new("RGBA", image.size, (226, 112, 114, 255))
            layer.putalpha(clipped)
            image.alpha_composite(layer)
    _draw_hair_top(image, cfg.get("hair_style", "parted"), cfg["hair"], cfg["hair_hi"], cfg["hair_dk"], turn)
    _draw_hat(image, cfg.get("hat"), turn)
    return image


def draw_head(cfg, facing, expr, mouth, base_img):
    if facing == "back":
        image = canvas(HW, HH)
        shape(image, _egg(jaw=cfg.get("jaw", 0.24)), cfg["skin_shade"], 12)
        _draw_hair_top(image, cfg.get("hair_style", "parted"), cfg["hair"], cfg["hair_hi"], cfg["hair_dk"], 0, back=True)
        _draw_hat(image, cfg.get("hat"), 0, back=True)
        return image

    turn = FACINGS[facing]
    skin, shade = cfg["skin"], cfg["skin_shade"]
    image = base_img.copy()
    ex, ey = CX + turn, CY - 26
    draw = ImageDraw.Draw(image)
    nose = [(ex + x, ey + y) for x, y in [(-10, 22), (16, 42), (24, 78), (4, 94), (-22, 82), (-24, 52)]]
    shape(image, nose, skin, 8, shade=shade, light=_mix(skin, 28))
    draw = ImageDraw.Draw(image)
    _draw_eyes(draw, expr, ex, ey, skin, eye_col=cfg.get("eye", (36, 26, 22, 255)), lashes=cfg.get("lashes", False))
    lo, li, ri, ro = BROWS[expr]
    brow_col = cfg.get("brow", cfg["hair_dk"])
    for a, b in (((ex - 96, ey + lo), (ex - 26, ey + li)), ((ex + 26, ey + ri), (ex + 96, ey + ro))):
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 5)
        line(draw, curve(a, mid, b), 22, INK)
        line(draw, curve(a, mid, b), 13, brow_col)
    mouth_y = CY + 104
    _draw_mouth(image, expr, mouth, ex + turn * 0.05, mouth_y, skin, lips_col=cfg.get("lips"))
    _draw_mustache(image, cfg.get("mustache"), ex + turn * 0.04, mouth_y - 26, cfg.get("mustache_col", cfg["hair_dk"]))
    return image


def draw_torso(variant, cfg, back=False):
    """540x760 torso card (or longer skirt/coat silhouette mapped onto 540x760/1040)."""
    long_hem = variant in ("woman_coat", "disguise_coat", "rescue_coat", "night_coat", "disguise_tunic")
    tw, th = 540, (980 if long_hem else 760)
    image = canvas(tw, th)
    coat_palettes = {
        "suit": ((52, 54, 62, 255), (28, 30, 36, 255), (92, 96, 112, 255)),
        "charcoal_suit": ((66, 62, 60, 255), (38, 34, 34, 255), (104, 98, 94, 255)),
        "disguise_coat": ((118, 92, 66, 255), (72, 54, 38, 255), (156, 126, 94, 255)),
        "night_coat": ((34, 42, 64, 255), (18, 22, 36, 255), (62, 74, 108, 255)),
        "rescue_coat": ((42, 46, 56, 255), (20, 22, 28, 255), (78, 84, 100, 255)),
        "rescue_olive": ((52, 128, 88, 255), (28, 76, 52, 255), (84, 172, 124, 255)),
        "bowler_grey": ((116, 118, 124, 255), (74, 76, 82, 255), (156, 158, 166, 255)),
        "bowler_tan": ((156, 128, 92, 255), (104, 82, 56, 255), (192, 162, 122, 255)),
        "salesman": ((62, 86, 122, 255), (36, 52, 78, 255), (98, 130, 174, 255)),
        "uniform": ((28, 44, 84, 255), (16, 24, 48, 255), (54, 78, 136, 255)),
        "miner": ((124, 142, 162, 255), (74, 88, 106, 255), (168, 186, 206, 255)),
        "volunteer": ((182, 54, 46, 255), (116, 28, 24, 255), (222, 92, 82, 255)),
        "rescuer": ((54, 102, 174, 255), (28, 58, 114, 255), (92, 146, 222, 255)),
        "rescuer_gold": ((198, 144, 44, 255), (134, 92, 22, 255), (234, 182, 84, 255)),
        "survivor": ((148, 138, 122, 255), (96, 88, 76, 255), (186, 174, 158, 255)),
        "woman_coat": ((48, 94, 104, 255), (28, 56, 64, 255), (82, 136, 148, 255)),
        "disguise_tunic": ((178, 134, 86, 255), (124, 88, 52, 255), (216, 172, 118, 255)),
    }
    col, dk, hi = coat_palettes.get(variant, coat_palettes["suit"])
    bot = th - 36
    if long_hem:
        body = [
            (204, 66), (270, 56), (336, 66), (402, 114), (412, 260),
            (416, 510), (442, bot), (270, bot + 10), (98, bot), (124, 510),
            (128, 260), (138, 114),
        ]
    else:
        body = [
            (204, 68), (270, 56), (336, 68), (404, 118), (414, 265),
            (398, 520), (408, bot), (270, bot + 8), (132, bot), (142, 520),
            (126, 265), (136, 118),
        ]
    shape(image, body, col, 15, shade=dk, light=hi)
    draw = ImageDraw.Draw(image)

    if back:
        # True rear coat/tunic view: clean center back tailoring seam & waist vent (no tie, shirt V, or front buttons)
        line(draw, [(270, 88), (270, bot - 42)], 7, dk)
        line(draw, [(168, 468), (372, 468)], 7, dk)
        if variant == "uniform":
            draw.rectangle(box(126, 470, 414, 514), fill=(36, 24, 18, 255), outline=INK, width=6 * SS)
        elif variant == "miner":
            line(draw, [(198, 72), (342, 236)], 18, (76, 84, 104, 255))
            line(draw, [(342, 72), (198, 236)], 18, (76, 84, 104, 255))
        neck = [(222, 6), (318, 6), (326, 86), (270, 96), (214, 86)]
        shape(image, neck, cfg["skin_shade"], 10, shade=_mix(cfg["skin_shade"], -22))
        collar = [(196, 54), (270, 74), (344, 54), (350, 92), (270, 110), (190, 92)]
        shape(image, collar, col, 9, shade=dk)
        return image

    # Shirt / Tie / Coat lapel V (drawn right onto torso card so sleeves & pointing arms never fight a 3D collar!)
    if variant == "miner":
        # Muddy denim bib overalls over flannel shirt
        shirt_v = [(208, 72), (270, 118), (332, 72), (356, 220), (184, 220)]
        shape(image, shirt_v, (124, 108, 92, 255), 8)
        bib = [(182, 210), (358, 210), (368, 490), (172, 490)]
        shape(image, bib, (76, 84, 104, 255), 10, shade=(46, 52, 68, 255))
        for bx in (198, 342):
            line(draw, [(bx, 104), (bx, 220)], 20, (76, 84, 104, 255))
            draw.ellipse(box(bx - 12, 214, bx + 12, 238), fill=(214, 174, 74, 255), outline=INK, width=4 * SS)
    elif variant == "night_coat":
        # Striped nightshirt V under open thrown-on coat
        shirt = [(208, 74), (332, 74), (304, 490), (236, 490)]
        shape(image, shirt, (236, 228, 212, 255), 8)
        for sx in (232, 258, 284, 308):
            line(draw, [(sx, 86), (sx, 470)], 5, (148, 168, 198, 255))
        line(draw, [(228, 78), (212, 490)], 11)
        line(draw, [(312, 78), (328, 490)], 11)
    elif variant == "uniform":
        # Double-breasted brass police buttons + shiny patrol shield badge + crisp high collar
        line(draw, [(270, 86), (270, bot - 24)], 9)
        for y in range(175, 510, 68):
            for sx in (-44, 44):
                draw.ellipse(box(270 + sx - 12, y - 12, 270 + sx + 12, y + 12),
                             fill=(238, 192, 72, 255), outline=INK, width=4 * SS)
        # 5-point star / shield police badge on left chest
        draw.polygon(pts([(198, 174), (216, 162), (234, 174), (228, 212), (216, 226), (204, 212)]),
                     fill=(242, 200, 82, 255), outline=INK, width=5 * SS)
        # Heavy leather waist belt & brass buckle
        draw.rectangle(box(126, 470, 414, 514), fill=(36, 24, 18, 255), outline=INK, width=6 * SS)
        draw.rectangle(box(244, 466, 296, 518), fill=(228, 182, 66, 255), outline=INK, width=5 * SS)
    elif variant == "woman_coat":
        # Burgundy pleated lower skirt peeking cleanly at bottom hem + warm shoulder shawl clipped to body contour
        body_mask = Image.new("L", image.size, 0)
        ImageDraw.Draw(body_mask).polygon(pts(smooth(body)), fill=255)
        skirt_layer = canvas(tw, th)
        ImageDraw.Draw(skirt_layer).polygon(pts([(110, 680), (430, 680), (455, bot + 15), (85, bot + 15)]),
                                            fill=(116, 44, 52, 255))
        sdraw = ImageDraw.Draw(skirt_layer)
        for px in (185, 240, 298, 355):
            line(sdraw, [(px, 685), (px + (px - 270) * 0.12, bot + 5)], 5, (72, 24, 30, 255))
        line(sdraw, [(110, 680), (430, 680)], 9)
        image.paste(skirt_layer, (0, 0), ImageChops.darker(body_mask, skirt_layer.split()[3]))
        draw = ImageDraw.Draw(image)
        line(draw, smooth(body) + smooth(body)[:2], 15)
        shawl = [(150, 82), (270, 128), (390, 82), (402, 206), (270, 268), (138, 206)]
        shape(image, shawl, (186, 142, 114, 255), 10, shade=(136, 98, 76, 255))
        draw = ImageDraw.Draw(image)
        line(draw, [(270, 268), (270, 680)], 9)
    elif variant == "disguise_tunic":
        # Suede fringed tunic with beaded V bib & hem fringe
        bib = [(174, 86), (366, 86), (270, 265)]
        draw = shape(image, bib, (148, 48, 40, 255), 8, shade=(104, 32, 28, 255))
        for kx in range(196, 354, 32):
            draw.ellipse(box(kx - 7, 118, kx + 7, 132), fill=(242, 206, 98, 255), outline=INK, width=3 * SS)
        for fx in range(136, 410, 26):
            line(draw, [(fx, bot - 42), (fx, bot)], 6, (112, 78, 44, 255))
    else:
        # Tailored coat lapel, crisp shirt bib & tie
        shirt_v = [(214, 72), (326, 72), (296, 260), (244, 260)]
        shape(image, shirt_v, LINEN, 8, shade=LINEN_SHADE)
        tie_col = (146, 42, 46, 255) if variant in ("suit", "salesman") else (48, 52, 64, 255)
        draw.polygon(pts([(258, 92), (282, 92), (290, 245), (270, 275), (250, 245)]),
                     fill=tie_col, outline=INK, width=4 * SS)
        for sx in (-1, 1):
            lapel = [(270 + sx * 52, 74), (270 + sx * 86, 140), (270 + sx * 44, 220), (270 + sx * 18, 274)]
            line(draw, lapel, 9)
        line(draw, [(270, 274), (270, bot - 28)], 9)
        for y in range(290, 500, 66):
            draw.ellipse(box(262, y - 9, 278, y + 9), fill=(40, 34, 32, 255), outline=INK, width=4 * SS)
        if variant == "suit":
            # Gold pocket watch chain across waistcoat
            line(draw, curve((186, 348), (228, 382), (270, 368)), 7, (226, 182, 72, 255))
            line(draw, curve((270, 368), (312, 382), (354, 348)), 7, (226, 182, 72, 255))

    # Inked skin neck column rising smoothly behind chin (eliminates any head/collar gap)
    neck = [(222, 6), (318, 6), (326, 86), (270, 96), (214, 86)]
    shape(image, neck, cfg["skin"], 10, shade=cfg["skin_shade"], light=_mix(cfg["skin"], 24))

    # White shirt collar ring at neck top
    collar = [(200, 52), (270, 68), (340, 52), (350, 88), (270, 108), (190, 88)]
    shape(image, collar, LINEN, 9, shade=LINEN_SHADE)
    return image


def draw_shoe(boot=False):
    """240x160 1910s leather boot/shoe resting cleanly with flat bottom."""
    image = canvas(240, 160)
    col, hi = ((42, 32, 26, 255), (92, 72, 58, 255)) if boot else ((32, 28, 30, 255), (86, 80, 88, 255))
    top_y = 22 if boot else 48
    shape(image, [(42, top_y), (128, top_y), (156, 80), (224, 110), (220, 142), (124, 148), (42, 144)],
          col, 12, light=hi)
    return image


def _draw_hand(pose, skin, shade):
    """320x320 clean hand without protruding square sleeves so sleek sleeve tubes meet the wrist cleanly."""
    image = canvas(320, 320)

    def digit(points, width):
        draw = ImageDraw.Draw(image)
        line(draw, points, width + 18)
        line(draw, points, width, skin)

    if pose == "grip":
        digit(curve((92, 134), (144, 82), (202, 88)), 34)
        shape(image, [(46, 134), (112, 108), (168, 122), (176, 194), (120, 226), (46, 188)], skin, 11, shade=shade)
        for (y, reach), droop in zip(((128, 228), (160, 242), (192, 234), (222, 212)), (12, 16, 18, 18)):
            digit(curve((128, y), (reach - 32, y - 2), (reach, y + droop)), 26)
    elif pose == "cup":
        digit(curve((96, 128), (140, 74), (198, 62)), 32)
        shape(image, [(46, 134), (112, 104), (170, 118), (180, 200), (122, 228), (46, 188)], skin, 11, shade=shade)
        for y, reach in ((126, 262), (158, 280), (190, 274), (220, 246)):
            digit(curve((132, y), (reach - 56, y - 8), (reach - 18, y), (reach, y + 20)), 25)
    elif pose == "point":
        shape(image, [(46, 134), (112, 110), (168, 130), (176, 198), (118, 222), (46, 188)], skin, 11, shade=shade)
        for y in (172, 200):
            digit([(128, y), (184, y + 4), (168, y + 20)], 26)
        digit([(128, 136), (210, 132), (272, 132)], 31)
        digit([(92, 140), (146, 156), (182, 160)], 28)
    elif pose == "open":
        for end in ((254, 76), (290, 122), (292, 174), (258, 224)):
            digit([(148, 150 + (end[1] - 150) * 0.4), end], 32)
        digit([(98, 124), (130, 64), (162, 42)], 34)
        shape(image, [(46, 134), (112, 100), (182, 110), (200, 168), (176, 220), (108, 222), (46, 186)], skin, 0,
              shade=shade)
        line(ImageDraw.Draw(image), curve((122, 206), (96, 168), (104, 128)), 7)
    else:
        draw = shape(image, [(46, 130), (124, 94), (208, 114), (218, 188), (148, 230), (46, 190)], skin, 12, shade=shade)
        for y in (134, 164, 194):
            line(draw, [(166, y), (210, y)], 9)
        digit([(96, 122), (148, 134), (170, 154)], 28)
    # Clean wrist contour tab (matches sleek 5.6cm sleeve entry without boxy cuff artifacts)
    shape(image, [(28, 140), (58, 134), (58, 188), (28, 182)], skin, 9, round_=False, shade=shade)
    return image


def draw_character(folder, char_id, cfg, head_tag="", body=True):
    """Draw and save all PNG parts for one 1910s character under `<char_id>_*.png`."""
    tag = f"_{head_tag}" if head_tag else ""
    bases = {facing: _head_base(cfg, facing) for facing in FACINGS}
    for facing in FACINGS:
        for expr in EXPRESSIONS:
            for mouth in ("closed", "open"):
                save(draw_head(cfg, facing, expr, mouth, bases[facing]),
                     folder / f"{char_id}_head{tag}_{facing}_{expr}_{mouth}.png")
    save(draw_head(cfg, "back", "neutral", "closed", None), folder / f"{char_id}_head{tag}_back.png")

    if not body:
        return

    for variant in cfg["outfits"]:
        save(draw_torso(variant, cfg, back=False), folder / f"{char_id}_torso_{variant}.png")
        save(draw_torso(variant, cfg, back=True), folder / f"{char_id}_torso_{variant}_back.png")

    for pose in ("grip", "cup", "point", "open", "fist"):
        save(_draw_hand(pose, skin=cfg["skin"], shade=cfg["skin_shade"]),
             folder / f"{char_id}_hand_{pose}.png")

    save(draw_shoe(boot=cfg.get("boot", False)), folder / f"{char_id}_shoe.png")
    _shadow().save(folder / f"{char_id}_shadow.png")


# ---- shared handheld props (person_1910s_*.png) -------------------------------------------------

def prop_pocket_watch():
    """Brass pocket watch dial with ink rim, 256x256."""
    image = canvas(256, 256)
    draw = ImageDraw.Draw(image)
    # Crown winding stem at top
    draw.rectangle(box(114, 12, 142, 48), fill=(214, 168, 58, 255), outline=INK, width=6 * SS)
    draw.ellipse(box(102, 2, 154, 34), outline=INK, width=7 * SS)
    # Brass bezel & crisp enamel watch dial
    draw.ellipse(box(30, 38, 226, 234), fill=(224, 178, 68, 255), outline=INK, width=10 * SS)
    draw.ellipse(box(48, 56, 208, 216), fill=(250, 242, 222, 255), outline=INK, width=6 * SS)
    for k in range(12):
        a = k * math.tau / 12
        r0 = 66 if k % 3 == 0 else 72
        line(draw, [(128 + r0 * math.cos(a), 136 + r0 * math.sin(a)),
                    (128 + 78 * math.cos(a), 136 + 78 * math.sin(a))], 5 if k % 3 == 0 else 3)
    return image


def prop_lantern():
    """Brass oil storm lantern with warm amber flame globe, 256x320."""
    image = canvas(256, 320)
    draw = ImageDraw.Draw(image)
    # Wire bail handle
    draw.arc(box(52, 16, 204, 140), 180, 360, fill=INK, width=7 * SS)
    # Top brass ventilator cap
    draw.polygon(pts([(82, 86), (174, 86), (156, 52), (100, 52)]),
                 fill=(196, 148, 56, 255), outline=INK, width=7 * SS)
    # Warm glowing amber glass globe
    draw.ellipse(box(68, 86, 188, 224), fill=(255, 208, 92, 255), outline=INK, width=8 * SS)
    draw.ellipse(box(98, 126, 158, 204), fill=(255, 248, 198, 255))
    # Brass base fuel reservoir
    draw.rounded_rectangle(box(62, 218, 194, 286), radius=12 * SS,
                           fill=(182, 134, 48, 255), outline=INK, width=8 * SS)
    return image


def prop_pickaxe():
    """Iron tunnel pickaxe head + ash handle, 384x256."""
    image = canvas(384, 256)
    draw = ImageDraw.Draw(image)
    # Wooden handle down right/vertical
    draw.rounded_rectangle(box(176, 52, 208, 248), radius=8 * SS,
                           fill=(136, 94, 56, 255), outline=INK, width=7 * SS)
    # Curved forged steel pick head across top
    pick = [(18, 72), (106, 48), (192, 42), (278, 48), (366, 72),
            (284, 78), (192, 74), (100, 78)]
    shape(image, pick, (76, 82, 92, 255), 8, shade=(42, 46, 52, 255), light=(142, 150, 164, 255))
    return image


def prop_crate():
    """Small slatted wood shipping box, 256x256."""
    image = canvas(256, 256)
    draw = ImageDraw.Draw(image)
    draw.rectangle(box(18, 18, 238, 238), fill=(164, 118, 72, 255), outline=INK, width=10 * SS)
    for y in (72, 128, 184):
        line(draw, [(18, y), (238, y)], 6)
    line(draw, [(34, 34), (222, 222)], 12, (132, 92, 54, 255))
    line(draw, [(34, 34), (222, 222)], 4)
    return image


def draw(folder):
    """Shared person_1910s prop cards (`person_1910s_*.png`)."""
    save(prop_pocket_watch(), folder / "person_1910s_watch.png")
    save(prop_lantern(), folder / "person_1910s_lantern.png")
    save(prop_pickaxe(), folder / "person_1910s_pickaxe.png")
    save(prop_crate(), folder / "person_1910s_crate.png")
    _shadow().save(folder / "person_1910s_shadow.png")
