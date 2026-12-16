"""Drawings for story_graphics: crisp 1914 patent blueprint, 20-minute brass stopwatch dial,
Cleveland / Lake Erie map + July 24, 1916 banner, cutaway mechanism badges, and museum finale plaque.
"""

import math
from PIL import Image, ImageDraw, ImageFont

from studio.config import REPO_ROOT

SS = 2
INK = (26, 20, 18, 255)
FONT_PATH = str(REPO_ROOT / "assets" / "fonts" / "Poppins-ExtraBold.ttf")


def _font(size):
    return ImageFont.truetype(FONT_PATH, size * SS)


def _save(img, name, folder):
    img.resize((img.width // SS, img.height // SS), Image.Resampling.LANCZOS).save(
        folder / f"story_graphics_{name}.png"
    )


def _centered(draw, cx, cy, text, size, fill, outline=None, ow=3):
    f = _font(size)
    if outline:
        for dx in range(-ow * SS, ow * SS + 1, SS):
            for dy in range(-ow * SS, ow * SS + 1, SS):
                if dx or dy:
                    draw.text((cx * SS + dx, cy * SS + dy), text, font=f, fill=outline, anchor="mm")
    draw.text((cx * SS, cy * SS), text, font=f, fill=fill, anchor="mm")


def patent_blueprint():
    """1914 Garrett Morgan U.S. Patent blueprint card, 768x1024."""
    w, h = 768, 1024
    img = Image.new("RGBA", (w * SS, h * SS), (236, 224, 194, 255))
    draw = ImageDraw.Draw(img)
    # Parchment outer margin + deep cyan-blue blueprint inner field
    draw.rectangle([20 * SS, 20 * SS, (w - 20) * SS, (h - 20) * SS], outline=INK, width=6 * SS)
    draw.rectangle([48 * SS, 52 * SS, (w - 48) * SS, (h - 52) * SS], fill=(24, 72, 114, 255), outline=INK, width=5 * SS)
    # Technical grid
    for gx in range(72, w - 50, 48):
        draw.line([(gx * SS, 54 * SS), (gx * SS, (h - 54) * SS)], fill=(44, 104, 152, 120), width=2)
    for gy in range(80, h - 54, 48):
        draw.line([(50 * SS, gy * SS), ((w - 50) * SS, gy * SS)], fill=(44, 104, 152, 120), width=2)
    draw.rectangle([62 * SS, 66 * SS, (w - 62) * SS, (h - 66) * SS], outline=(228, 240, 252, 230), width=3 * SS)

    # Header plate
    _centered(draw, w // 2, 118, "U.S. PATENT NO. 1,090,936", 34, (255, 224, 118, 255))
    _centered(draw, w // 2, 162, "GARRETT A. MORGAN  •  1914", 24, (230, 244, 255, 255))
    draw.line([(90 * SS, 192 * SS), ((w - 90) * SS, 192 * SS)], fill=(230, 244, 255, 200), width=3 * SS)

    # Crisp white schematic diagram of safety hood in middle
    cx, cy = w // 2, 460
    # Canvas dome
    draw.arc([(cx - 120) * SS, (cy - 190) * SS, (cx + 120) * SS, (cy + 50) * SS], 180, 360, fill=(244, 250, 255, 255), width=6 * SS)
    draw.line([((cx - 120) * SS, (cy - 70) * SS), ((cx - 128) * SS, (cy + 90) * SS)], fill=(244, 250, 255, 255), width=6 * SS)
    draw.line([((cx + 120) * SS, (cy - 70) * SS), ((cx + 128) * SS, (cy + 90) * SS)], fill=(244, 250, 255, 255), width=6 * SS)
    draw.arc([(cx - 128) * SS, (cy + 58) * SS, (cx + 128) * SS, (cy + 122) * SS], 0, 180, fill=(244, 250, 255, 255), width=6 * SS)
    # Visor box & brass valve ball
    draw.rounded_rectangle([(cx - 66) * SS, (cy - 115) * SS, (cx + 66) * SS, (cy - 22) * SS],
                           radius=12 * SS, outline=(255, 224, 118, 255), width=5 * SS)
    draw.ellipse([(cx - 22) * SS, (cy - 224) * SS, (cx + 22) * SS, (cy - 180) * SS],
                 outline=(255, 224, 118, 255), width=5 * SS)
    # Twin breathing tubes + sponge cup
    draw.arc([(cx - 190) * SS, (cy + 10) * SS, (cx - 18) * SS, (cy + 275) * SS], 90, 220, fill=(230, 246, 255, 255), width=6 * SS)
    draw.arc([(cx + 18) * SS, (cy + 10) * SS, (cx + 190) * SS, (cy + 275) * SS], -40, 90, fill=(230, 246, 255, 255), width=6 * SS)
    draw.polygon([((cx - 50) * SS, (cy + 258) * SS), ((cx + 50) * SS, (cy + 258) * SS),
                  ((cx + 70) * SS, (cy + 322) * SS), ((cx - 70) * SS, (cy + 322) * SS)],
                 outline=(152, 240, 182, 255), width=5 * SS)

    # Clear diagram callout annotations
    for lx, ly, tx, ty, label in (
        (170, 250, cx - 22, cy - 196, "BALL VALVE"),
        (600, 340, cx + 120, cy - 30, "CANVAS HOOD"),
        (165, 585, cx - 140, cy + 150, "TWIN TUBES"),
        (605, 765, cx + 68, cy + 292, "WET SPONGE"),
    ):
        draw.line([(lx * SS, ly * SS), (tx * SS, ty * SS)], fill=(255, 224, 118, 230), width=3 * SS)
        _centered(draw, lx, ly - 18, label, 20, (255, 232, 148, 255))

    # Red-wax patent seal bottom right
    sx, sy = w - 150, h - 148
    draw.ellipse([(sx - 56) * SS, (sy - 56) * SS, (sx + 56) * SS, (sy + 56) * SS],
                 fill=(182, 38, 34, 255), outline=(255, 212, 110, 255), width=5 * SS)
    _centered(draw, sx, sy, "1914", 26, (255, 228, 138, 255))
    return img


def stopwatch_face():
    """Cream antique 20-minute circular pocket stopwatch dial face (transparent corners), 512x512."""
    w = 512
    img = Image.new("RGBA", (w * SS, w * SS), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx = cy = w // 2
    draw.ellipse([22 * SS, 22 * SS, (w - 22) * SS, (w - 22) * SS], fill=(246, 238, 214, 255), outline=INK, width=5 * SS)
    # 20 major ticks around dial
    for m in range(20):
        a = -math.pi / 2 + m * math.tau / 20
        r_out = 214
        r_in = 184 if m % 5 == 0 else 198
        width = 7 if m % 5 == 0 else 4
        draw.line([((cx + r_in * math.cos(a)) * SS, (cy + r_in * math.sin(a)) * SS),
                   ((cx + r_out * math.cos(a)) * SS, (cy + r_out * math.sin(a)) * SS)], fill=INK, width=width * SS)
    for m in (0, 5, 10, 15):
        a = -math.pi / 2 + m * math.tau / 20
        tx = cx + 148 * math.cos(a)
        ty = cy + 148 * math.sin(a)
        _centered(draw, tx, ty, "20" if m == 0 else str(m), 38, INK)
    # Highlight "20:00" brass plaque badge cleanly centered below pivot
    draw.rounded_rectangle([(cx - 82) * SS, (cy + 42) * SS, (cx + 82) * SS, (cy + 94) * SS],
                           radius=10 * SS, fill=(182, 44, 34, 255), outline=INK, width=4 * SS)
    _centered(draw, cx, cy + 68, "20:00", 34, (255, 242, 200, 255))
    return img


def date_map():
    """Cleveland & Lake Erie illustrated shoreline map + bright July 24, 1916 banner, 896x640."""
    w, h = 896, 640
    img = Image.new("RGBA", (w * SS, h * SS), (242, 232, 206, 255))
    draw = ImageDraw.Draw(img)
    draw.rectangle([16 * SS, 16 * SS, (w - 16) * SS, (h - 16) * SS], outline=INK, width=6 * SS)
    # Top half: Lake Erie indigo-teal waves
    draw.rectangle([30 * SS, 30 * SS, (w - 30) * SS, 396 * SS], fill=(34, 88, 138, 255), outline=INK, width=4 * SS)
    # Shoreline curve + warm Ohio land strip bottom
    draw.polygon([(30 * SS, 396 * SS), (30 * SS, 610 * SS), ((w - 30) * SS, 610 * SS),
                  ((w - 30) * SS, 355 * SS), (640 * SS, 388 * SS), (360 * SS, 405 * SS)],
                 fill=(218, 194, 146, 255), outline=INK, width=4 * SS)
    # Subtle Cleveland grid lines
    for x in range(120, w - 80, 90):
        draw.line([(x * SS, 420 * SS), (x * SS, 595 * SS)], fill=(176, 152, 112, 180), width=2 * SS)
    for y in range(445, 585, 55):
        draw.line([(60 * SS, y * SS), ((w - 60) * SS, y * SS)], fill=(176, 152, 112, 180), width=2 * SS)
    _centered(draw, 220, 500, "CLEVELAND, OHIO", 34, INK)
    _centered(draw, 690, 290, "LAKE ERIE", 36, (186, 226, 255, 255), outline=INK, ow=2)

    # Dashed underwater tunnel route from shore to Crib
    tx, ty = 448, 214
    for step in range(8):
        y0 = 425 - step * 26
        draw.line([(tx * SS, y0 * SS), (tx * SS, (y0 - 15) * SS)], fill=(255, 214, 72, 255), width=6 * SS)
    # Crib ring & glowing red star beacon
    draw.ellipse([(tx - 44) * SS, (ty - 44) * SS, (tx + 44) * SS, (ty + 44) * SS],
                 outline=(255, 92, 64, 255), width=6 * SS)
    draw.ellipse([(tx - 22) * SS, (ty - 22) * SS, (tx + 22) * SS, (ty + 22) * SS],
                 fill=(238, 66, 44, 255), outline=(255, 240, 190, 255), width=4 * SS)
    _centered(draw, tx, ty - 62, "WATER INTAKE CRIB (5 MILES)", 24, (255, 246, 210, 255), outline=INK, ow=2)

    # Top crisp Date Card Ribbon
    draw.rounded_rectangle([140 * SS, 42 * SS, (w - 140) * SS, 118 * SS],
                           radius=14 * SS, fill=(196, 46, 36, 255), outline=INK, width=5 * SS)
    _centered(draw, w // 2, 80, "JULY 24, 1916", 46, (255, 246, 218, 255), outline=INK, ow=2)
    return img


def label_badge(text, bg, fg, border=INK):
    """High-contrast 384x112 cartoon inked callout badge."""
    w, h = 384, 112
    img = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([10 * SS, 10 * SS, (w - 10) * SS, (h - 10) * SS],
                           radius=18 * SS, fill=bg, outline=border, width=6 * SS)
    _centered(draw, w // 2, h // 2, text, 38, fg, outline=INK if fg != INK else None, ow=2)
    return img


def museum_plaque():
    """Hero finale brushed brass museum plaque, 768x288."""
    w, h = 768, 288
    img = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([12 * SS, 12 * SS, (w - 12) * SS, (h - 12) * SS],
                           radius=18 * SS, fill=(48, 30, 20, 255), outline=INK, width=6 * SS)
    draw.rounded_rectangle([32 * SS, 30 * SS, (w - 32) * SS, (h - 30) * SS],
                           radius=12 * SS, fill=(214, 174, 82, 255), outline=INK, width=5 * SS)
    draw.rounded_rectangle([46 * SS, 44 * SS, (w - 46) * SS, (h - 44) * SS],
                           radius=8 * SS, outline=(96, 68, 22, 255), width=3 * SS)
    _centered(draw, w // 2, 108, "1914 SAFETY HOOD", 46, (34, 22, 12, 255))
    _centered(draw, w // 2, 184, "SAVED LIVES  •  LAKE ERIE 1916", 30, (124, 34, 22, 255))
    return img


def draw(folder):
    _save(patent_blueprint(), "patent", folder)
    _save(stopwatch_face(), "stopwatch_face", folder)
    _save(date_map(), "date_map", folder)
    _save(museum_plaque(), "museum_plaque", folder)
    badges = {
        "rear_flap": ("REAR FLAP", (246, 232, 194, 255), INK),
        "waist_tube": ("WAIST TUBE", (246, 232, 194, 255), INK),
        "wet_sponge": ("WET SPONGE", (244, 198, 92, 255), INK),
        "ball_valve": ("BALL VALVE", (246, 232, 194, 255), INK),
        "smoke_in": ("SMOKE IN", (156, 208, 44, 255), (255, 252, 226, 255)),
        "clean_air": ("CLEAN AIR", (66, 176, 242, 255), (255, 255, 255, 255)),
        "stale_air": ("STALE AIR", (174, 212, 54, 255), (255, 252, 226, 255)),
        "fresh_air": ("FRESH AIR", (66, 176, 242, 255), (255, 255, 255, 255)),
    }
    for key, (txt, bg, fg) in badges.items():
        _save(label_badge(txt, bg, fg), f"lbl_{key}", folder)
