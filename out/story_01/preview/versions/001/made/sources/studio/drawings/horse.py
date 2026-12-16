"""Drawings for horse: a draught horse in three coats, drawn in parts so that it can be posed.

Side view, facing right: body, neck with head (three faces), fore and hind legs in two joints,
tail, leather collar with its trace strap, buckle. Rear view: a body with head up or low, a hind leg
and a tail. Everything is drawn 500 px to the metre in model coordinates: x forward, z up, the
ground at z = 0 and the middle of the barrel at x = 0. studio/blender/horse.py holds the same
PARTS table (where each part's top left corner is, and how big it is).
"""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

PPM = 500
SS = 2
INK = (30, 21, 21, 255)

# name: (x of the left edge, z of the top edge, width, height) in metres, in the part's own frame.
PARTS = {
    "body": (-1.4, 1.85, 2.4, 1.2),
    "neck": (-0.5, 1.1, 1.5, 1.55),
    "upper_fore": (-0.24, 0.14, 0.48, 0.74),
    "lower_fore": (-0.3, 0.1, 0.56, 0.8),
    "upper_hind": (-0.34, 0.22, 0.66, 0.86),
    "lower_hind": (-0.34, 0.12, 0.6, 0.82),
    "tail": (-0.3, 0.12, 0.56, 1.16),
    "collar": (-0.12, 1.84, 1.14, 1.06),
    "buckle": (-0.1, 0.11, 0.2, 0.22),
    "shadow": (-1.8, 0.5, 3.6, 1.0),
    "rear_up": (-0.75, 2.12, 1.7, 1.7),
    "rear_low": (-0.75, 2.12, 1.7, 1.7),
    "rear_leg": (-0.3, 0.2, 0.6, 1.4),
}

COATS = {
    # body, shade, light, hair (mane, tail), hair light, feathers, muzzle, blaze
    "bay": dict(body=(142, 86, 54), shade=(102, 58, 40), light=(184, 124, 82), hair=(46, 32, 30),
                hair_light=(96, 72, 64), feather=(242, 232, 212), muzzle=(84, 62, 52), blaze=True, dapple=None),
    "chestnut": dict(body=(190, 106, 54), shade=(146, 72, 40), light=(228, 148, 88), hair=(232, 196, 130),
                     hair_light=(250, 228, 176), feather=(250, 234, 190), muzzle=(150, 96, 70), blaze=True,
                     dapple=None),
    "grey": dict(body=(184, 190, 198), shade=(134, 142, 156), light=(228, 232, 238), hair=(98, 104, 120),
                 hair_light=(150, 156, 170), feather=(232, 234, 240), muzzle=(120, 112, 118), blaze=False,
                 dapple=(150, 158, 170)),
}
HOOF = (68, 52, 48, 255)
HOOF_LIGHT = (118, 96, 84, 255)
LEATHER = (116, 68, 38, 255)
LEATHER_DARK = (74, 44, 28, 255)
LEATHER_LIGHT = (164, 104, 62, 255)
STITCH = (240, 218, 172, 255)
IRON = (150, 154, 164, 255)
IRON_LIGHT = (222, 226, 232, 255)
WHITE = (255, 255, 255, 255)
EYE = (28, 20, 24, 255)
MOUTH = (110, 36, 44, 255)


class Sheet:
    """A part's canvas, with model coordinates in metres."""

    def __init__(self, name):
        self.x0, self.z1, w, h = PARTS[name]
        self.image = Image.new("RGBA", (round(w * PPM) * SS, round(h * PPM) * SS), (0, 0, 0, 0))

    def p(self, x, z):
        return ((x - self.x0) * PPM * SS, (self.z1 - z) * PPM * SS)

    def pts(self, points):
        return [self.p(x, z) for x, z in points]

    def save(self, path):
        self.image.resize((self.image.width // SS, self.image.height // SS), Image.Resampling.LANCZOS).save(path)


def smooth(points, closed=True, steps=8):
    """Catmull-Rom through the points, so drawn shapes have no corners."""
    n, out = len(points), []
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = (points[(i + k) % n] if closed else points[max(0, min(n - 1, i + k))]
                          for k in (-1, 0, 1, 2))
        for s in range(steps):
            u = s / steps
            out.append(tuple(0.5 * (2 * p1[a] + (p2[a] - p0[a]) * u
                                    + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * u * u
                                    + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * u ** 3) for a in (0, 1)))
    if not closed:
        out.append(points[-1])
    return out


def line(sheet, points, width, fill=INK, curve=False):
    """A stroke of `width` metres through model points."""
    if curve:
        points = smooth(list(points), closed=False)
    p = sheet.pts(points)
    draw = ImageDraw.Draw(sheet.image)
    w = max(1, int(width * PPM * SS))
    draw.line(p, fill=fill, width=w, joint="curve")
    r = w / 2
    for x, y in (p[0], p[-1]):
        draw.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def shape(sheet, points, fill, outline=0.02, round_=True, shade=None, light=None, dapple=None, seed=0):
    """A flat inked shape, with a soft shadow on its lower left and a light on its upper right."""
    edge = smooth(points) if round_ else list(points)
    pixels = sheet.pts(edge)
    ImageDraw.Draw(sheet.image).polygon(pixels, fill=fill)
    mask = Image.new("L", sheet.image.size, 0)
    ImageDraw.Draw(mask).polygon(pixels, fill=255)
    bounds = mask.getbbox()
    if bounds and (shade or light or dapple):
        part = mask.crop(bounds)
        empty = Image.new("L", part.size, 0)
        big = max(part.size) / (PPM * SS)
        for color, offset in ((shade, (-0.05, -0.06)), (light, (0.045, 0.05))):
            if color:
                moved = empty.copy()
                moved.paste(part, (round(offset[0] * PPM * SS), round(-offset[1] * PPM * SS)))
                rim = Image.composite(empty, part, moved).filter(ImageFilter.GaussianBlur(0.025 * PPM * SS))
                layer = Image.new("RGBA", part.size, color)
                layer.putalpha(Image.composite(rim, empty, part))
                sheet.image.alpha_composite(layer, bounds[:2])
        if dapple:
            rng = random.Random(seed)
            layer = Image.new("RGBA", part.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(layer)
            for _ in range(int(22 * big * big + 6)):
                x, y = rng.randrange(part.width), rng.randrange(part.height)
                r = rng.uniform(0.025, 0.055) * PPM * SS
                d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=dapple + (170,))
            clipped = Image.new("RGBA", part.size, (0, 0, 0, 0))
            clipped.paste(layer, (0, 0), part)
            sheet.image.alpha_composite(clipped, bounds[:2])
    if outline:
        line(sheet, edge + edge[:2], outline)


def ellipse(sheet, cx, cz, rx, rz, fill, outline=0.0):
    x, y = sheet.p(cx, cz)
    draw = ImageDraw.Draw(sheet.image)
    box = [x - rx * PPM * SS, y - rz * PPM * SS, x + rx * PPM * SS, y + rz * PPM * SS]
    if outline:
        grow = outline * PPM * SS
        draw.ellipse([box[0] - grow, box[1] - grow, box[2] + grow, box[3] + grow], fill=INK)
    draw.ellipse(box, fill=fill)


def rotated(points, angle, about=(0, 0)):
    c, s = math.cos(angle), math.sin(angle)
    return [(about[0] + (x - about[0]) * c - (z - about[1]) * s, about[1] + (x - about[0]) * s + (z - about[1]) * c)
            for x, z in points]


def hair(sheet, base, spikes, color, light, width=0.02):
    """Hair mass as a polygon with tufted ends, ink edged, with a few strands."""
    shape(sheet, base, color, outline=width, shade=None, light=light)


# --- side view -----------------------------------------------------------------------------------

def body(coat):
    k = COATS[coat]
    s = Sheet("body")
    outline = [(0.6, 1.66), (0.25, 1.62), (-0.15, 1.54), (-0.5, 1.57), (-0.85, 1.65), (-1.1, 1.62), (-1.27, 1.48),
               (-1.32, 1.27), (-1.25, 1.05), (-1.08, 0.9), (-0.7, 0.85), (-0.3, 0.77), (0.2, 0.75), (0.56, 0.79),
               (0.84, 0.95), (0.93, 1.2), (0.88, 1.46), (0.76, 1.62)]
    shape(s, outline, k["body"] + (255,), 0.022, shade=k["shade"] + (255,), light=k["light"] + (255,),
          dapple=k["dapple"], seed=3)
    # Muscle lines of the haunch, the flank and the shoulder.
    line(s, [(-1.1, 1.5), (-0.95, 1.3), (-0.88, 1.08)], 0.012, k["shade"] + (255,), curve=True)
    line(s, [(-0.55, 1.45), (-0.5, 1.2), (-0.4, 0.95)], 0.01, k["shade"] + (255,), curve=True)
    line(s, [(0.3, 1.45), (0.4, 1.2), (0.38, 0.95)], 0.01, k["shade"] + (255,), curve=True)
    return s


def foot(s, k, top, side, feather_back=True):
    """A cannon bone with fetlock feathers and a hoof, hanging from (0, top) to the hoof's sole at top - 0.6."""
    base = top - 0.6
    leg = [(-0.075, top + 0.06), (0.085, top + 0.06), (0.08, top - 0.3), (0.105, top - 0.42), (0.11, top - 0.5),
           (-0.06, top - 0.5), (-0.07, top - 0.3)]
    shape(s, leg, k["body"] + (255,) if k["dapple"] is None else (130, 136, 150, 255), 0.02,
          shade=k["shade"] + (255,), round_=False)
    tuft = [(-0.09, top - 0.22), (0.085, top - 0.3), (0.12, top - 0.5), (0.135, base + 0.05), (0.02, base + 0.015),
            (-0.1, base + 0.01), (-0.2, base + 0.04), (-0.15, base + 0.1), (-0.23, base + 0.16),
            (-0.15, base + 0.22), (-0.21, base + 0.3), (-0.12, base + 0.34), (-0.15, top - 0.3)]
    shape(s, tuft, k["feather"] + (255,), 0.018, round_=False, shade=(190, 180, 170, 255))
    for x in (-0.12, -0.04, 0.04, 0.1):
        line(s, [(x, base + 0.3), (x - 0.02, base + 0.12)], 0.007, (150, 140, 130, 255))
    hoof = [(-0.1, base + 0.12), (0.12, base + 0.12), (0.19, base), (-0.14, base)]
    shape(s, hoof, HOOF, 0.018, round_=False, light=HOOF_LIGHT)
    return s


def upper_fore(coat):
    k = COATS[coat]
    s = Sheet("upper_fore")
    colour = k["body"] + (255,)
    arm = [(-0.17, 0.1), (0.1, 0.12), (0.2, -0.1), (0.16, -0.35), (0.11, -0.52), (-0.04, -0.57), (-0.1, -0.4),
           (-0.19, -0.12)]
    shape(s, arm, colour, 0.022, shade=k["shade"] + (255,), light=k["light"] + (255,),
          dapple=k["dapple"], seed=7)
    line(s, [(-0.03, -0.18), (0.02, -0.3), (0.0, -0.45)], 0.01, k["shade"] + (255,), curve=True)
    ellipse(s, 0.03, -0.52, 0.075, 0.07, colour, 0.02)
    return s


def lower_fore(coat):
    k = COATS[coat]
    s = Sheet("lower_fore")
    ellipse(s, 0.0, 0.0, 0.082, 0.07, k["body"] + (255,) if not k["dapple"] else (130, 136, 150, 255), 0.02)
    foot(s, k, 0.0, 1)
    return s


def upper_hind(coat):
    k = COATS[coat]
    s = Sheet("upper_hind")
    colour = k["body"] + (255,)
    thigh = [(-0.3, 0.16), (0.1, 0.21), (0.28, 0.06), (0.3, -0.16), (0.2, -0.4), (0.1, -0.54), (-0.02, -0.6),
             (-0.14, -0.55), (-0.18, -0.35), (-0.32, -0.12)]
    shape(s, thigh, colour, 0.022, shade=k["shade"] + (255,), light=k["light"] + (255,),
          dapple=k["dapple"], seed=9)
    line(s, [(-0.2, 0.05), (-0.08, -0.15), (-0.05, -0.38)], 0.01, k["shade"] + (255,), curve=True)
    return s


def lower_hind(coat):
    k = COATS[coat]
    s = Sheet("lower_hind")
    # The hock's point stands out behind.
    point = [(-0.16, 0.06), (-0.02, 0.1), (0.08, 0.05), (0.08, -0.1), (-0.07, -0.16), (-0.15, -0.06)]
    shape(s, point, k["body"] + (255,) if not k["dapple"] else (130, 136, 150, 255), 0.02, shade=k["shade"] + (255,))
    foot(s, k, 0.0, -1)
    return s


def tail(coat):
    k = COATS[coat]
    s = Sheet("tail")
    mass = [(-0.06, 0.1), (0.08, 0.06), (0.14, -0.2), (0.2, -0.5), (0.17, -0.82), (0.07, -1.02), (-0.02, -0.9),
            (-0.1, -0.7), (-0.14, -0.4), (-0.12, -0.12)]
    shape(s, mass, k["hair"] + (255,), 0.02, light=k["hair_light"] + (255,))
    for dx, bottom in ((-0.06, -0.78), (0.0, -0.9), (0.07, -0.86), (0.13, -0.7)):
        line(s, [(dx, -0.06), (dx + 0.02, -0.4), (dx + 0.04, bottom)], 0.012, k["hair_light"] + (255,), curve=True)
    return s


def neck(coat, face):
    k = COATS[coat]
    s = Sheet("neck")
    body_colour, shade, light = k["body"] + (255,), k["shade"] + (255,), k["light"] + (255,)
    hair_colour, hair_light = k["hair"] + (255,), k["hair_light"] + (255,)
    # The mane lies behind the crest and falls over the far side.
    crest = [(-0.37, 0.2), (-0.1, 0.4), (0.15, 0.56), (0.38, 0.7), (0.5, 0.76)]
    mane = crest + [(0.45, 0.85), (0.3, 0.84), (0.2, 0.74), (0.1, 0.66), (0.02, 0.6), (-0.08, 0.5), (-0.2, 0.42),
                    (-0.32, 0.38), (-0.44, 0.3), (-0.5, 0.12), (-0.4, 0.1)]
    shape(s, mane, hair_colour, 0.02, round_=True, light=hair_light)
    outline = [(-0.45, -0.3), (-0.4, 0.18), (-0.3, 0.17), (-0.1, 0.35), (0.15, 0.52), (0.38, 0.67), (0.5, 0.72),
               (0.6, 0.7), (0.69, 0.52), (0.79, 0.3), (0.87, 0.15), (0.92, 0.06), (0.93, -0.03), (0.86, -0.09),
               (0.77, -0.06), (0.69, 0.04), (0.6, 0.2), (0.5, 0.29), (0.4, 0.1), (0.3, -0.1),
               (0.2, -0.32), (0.05, -0.42), (-0.2, -0.42)]
    shape(s, outline, body_colour, 0.022, shade=shade, light=light, dapple=k["dapple"], seed=5)
    if k["blaze"]:
        blaze = [(0.57, 0.67), (0.63, 0.66), (0.78, 0.36), (0.9, 0.1), (0.86, 0.06), (0.74, 0.28), (0.62, 0.5)]
        shape(s, blaze, (252, 248, 240, 255), 0.0, round_=True)
    # Muzzle and the soft nose.
    muzzle = [(0.82, 0.14), (0.92, 0.06), (0.935, -0.03), (0.86, -0.09), (0.77, -0.06), (0.78, 0.04)]
    shape(s, muzzle, k["muzzle"] + (255,), 0.0, round_=True, light=(200, 170, 150, 255))
    line(s, outline[7:15], 0.022, INK, curve=True)
    # Forelock, ears.
    if face == "calm":
        ears = [[(0.4, 0.7), (0.38, 0.97), (0.47, 0.98), (0.54, 0.74)], [(0.5, 0.72), (0.52, 0.97), (0.6, 0.94),
                                                                         (0.62, 0.7)]]
    elif face == "strain":
        ears = [[(0.38, 0.72), (0.2, 0.84), (0.25, 0.92), (0.45, 0.8)], [(0.46, 0.72), (0.3, 0.9), (0.36, 0.97),
                                                                        (0.55, 0.78)]]
    else:
        ears = [[(0.4, 0.7), (0.22, 0.78), (0.2, 0.86), (0.46, 0.78)], [(0.5, 0.72), (0.42, 0.9), (0.52, 0.93),
                                                                       (0.6, 0.73)]]
    for pts in ears:
        shape(s, pts, body_colour, 0.02, shade=shade)
    ear = ears[0]
    shape(s, [(ear[0][0] + 0.03, ear[0][1] + 0.05), (ear[1][0] + 0.03, ear[1][1] - 0.04),
              (ear[2][0] - 0.02, ear[2][1] - 0.04), (ear[3][0] - 0.02, ear[3][1] + 0.04)], (212, 156, 150, 255), 0)
    fore = [(0.42, 0.8), (0.52, 0.88), (0.64, 0.74), (0.7, 0.55), (0.62, 0.62), (0.56, 0.7)]
    shape(s, fore, hair_colour, 0.016, light=hair_light)
    # Head collar: a brow band, cheek strap and nose band, in leather.
    for pts, width in (([(0.5, 0.66), (0.62, 0.62), (0.7, 0.5)], 0.034), ([(0.52, 0.64), (0.6, 0.44), (0.74, 0.12)],
                                                                         0.028),
                       ([(0.7, 0.48), (0.86, 0.14)], 0.0), ([(0.76, 0.2), (0.88, 0.1)], 0.04)):
        if width:
            line(s, pts, width + 0.014, INK, curve=len(pts) > 2)
            line(s, pts, width, LEATHER, curve=len(pts) > 2)
    s_ring = (0.6, 0.45)
    ellipse(s, *s_ring, 0.022, 0.022, IRON, 0.012)
    # Eye and mouth by face.
    ex, ez = 0.66, 0.47
    if face == "calm":
        ellipse(s, ex, ez, 0.036, 0.04, EYE, 0.012)
        ellipse(s, ex + 0.012, ez + 0.014, 0.011, 0.011, WHITE)
        line(s, [(ex - 0.05, ez + 0.07), (ex, ez + 0.09), (ex + 0.05, ez + 0.07)], 0.012, INK, curve=True)
        line(s, [(0.74, -0.02), (0.84, -0.04)], 0.012, INK)
        ellipse(s, 0.89, 0.04, 0.012, 0.018, INK)
    elif face == "strain":
        ellipse(s, ex, ez, 0.046, 0.05, WHITE, 0.012)
        ellipse(s, ex + 0.006, ez - 0.004, 0.03, 0.034, EYE)
        ellipse(s, ex + 0.014, ez + 0.01, 0.01, 0.01, WHITE)
        line(s, [(ex - 0.08, ez + 0.1), (ex - 0.01, ez + 0.075), (ex + 0.07, ez + 0.07)], 0.018, INK)
        # Open mouth, bared teeth, wide nostril.
        mouth = [(0.72, 0.03), (0.86, -0.0), (0.93, -0.04), (0.9, -0.13), (0.78, -0.12), (0.7, -0.02)]
        shape(s, mouth, MOUTH, 0.014, round_=True)
        shape(s, [(0.77, 0.0), (0.88, -0.02), (0.89, -0.05), (0.78, -0.04)], WHITE, 0.0, round_=False)
        ellipse(s, 0.89, 0.075, 0.022, 0.03, INK)
        line(s, [(0.62, 0.4), (0.7, 0.3), (0.76, 0.2)], 0.01, shade, curve=True)
    else:
        ellipse(s, ex, ez, 0.036, 0.04, EYE, 0.012)
        shape(s, [(ex - 0.06, ez + 0.0), (ex + 0.06, ez + 0.0), (ex + 0.05, ez + 0.07), (ex - 0.05, ez + 0.07)],
              body_colour, 0.012, round_=True)
        line(s, [(ex - 0.06, ez), (ex + 0.06, ez)], 0.014, INK)
        line(s, [(ex - 0.06, ez + 0.1), (ex + 0.02, ez + 0.06)], 0.012, INK)
        line(s, [(0.74, -0.03), (0.82, -0.06), (0.88, -0.05)], 0.012, INK, curve=True)
        ellipse(s, 0.89, 0.04, 0.012, 0.02, INK)
    # A few mane strands.
    for i in range(6):
        t = i / 5
        x, z = -0.3 + 0.75 * t, 0.3 + 0.45 * t
        line(s, [(x, z + 0.04), (x - 0.06, z - 0.04), (x - 0.1, z - 0.12)], 0.008, hair_light, curve=True)
    return s


def collar():
    """The padded leather collar with its hame, a ring where the rope is tied, a trace strap and a strap across."""
    s = Sheet("collar")
    pad = rotated([(0.62, 1.74), (0.84, 1.68), (0.94, 1.3), (0.86, 0.96), (0.7, 0.88), (0.56, 1.0), (0.5, 1.3),
                   (0.52, 1.6)], math.radians(8), (0.7, 1.3))
    shape(s, pad, LEATHER, 0.024, shade=LEATHER_DARK, light=LEATHER_LIGHT)
    inner = rotated([(0.64, 1.64), (0.76, 1.6), (0.82, 1.3), (0.76, 1.04), (0.66, 1.0), (0.6, 1.1), (0.58, 1.34),
                     (0.6, 1.56)], math.radians(8), (0.7, 1.3))
    shape(s, inner, (140, 84, 48, 255), 0.0, light=LEATHER_LIGHT)
    # Stitching down the middle of the pad.
    centre = rotated([(0.7, 1.7), (0.74, 1.3), (0.7, 0.94)], math.radians(8), (0.7, 1.3))
    pts = smooth(centre, closed=False, steps=12)
    for i in range(0, len(pts) - 1, 2):
        line(s, [pts[i], pts[i + 1]], 0.011, STITCH)
    # The hame: an iron bar along the outside of the pad with a ring at its middle.
    bar = rotated([(0.9, 1.7), (0.97, 1.3), (0.9, 0.98)], math.radians(8), (0.7, 1.3))
    line(s, bar, 0.04, INK, curve=True)
    line(s, bar, 0.024, IRON, curve=True)
    line(s, [(bar[0][0] - 0.01, bar[0][1] - 0.02), (bar[1][0] - 0.01, bar[1][1]), ], 0.006, IRON_LIGHT)
    ring = (0.92, 1.2)
    ellipse(s, *ring, 0.05, 0.05, IRON, 0.02)
    ellipse(s, *ring, 0.026, 0.026, (0, 0, 0, 0))
    # Trace strap from the ring back along the flank, with a hole row, to its end ring.
    strap = [(0.9, 1.2), (0.6, 1.19), (0.3, 1.18), (0.02, 1.17)]
    line(s, strap, 0.082, INK)
    line(s, strap, 0.058, LEATHER)
    line(s, [(0.9, 1.215), (0.02, 1.19)], 0.01, LEATHER_LIGHT)
    for x in (0.12, 0.2, 0.28, 0.36, 0.44):
        ellipse(s, x, 1.17, 0.01, 0.01, LEATHER_DARK)
    ellipse(s, 0.03, 1.17, 0.05, 0.05, IRON, 0.02)
    ellipse(s, 0.03, 1.17, 0.025, 0.025, (0, 0, 0, 0))
    # Breast strap over the top of the pad, down the front.
    over = [(0.5, 1.72), (0.72, 1.76), (0.9, 1.5), (0.96, 1.3)]
    line(s, over, 0.05, INK, curve=True)
    line(s, over, 0.032, LEATHER_DARK, curve=True)
    return s


def buckle():
    s = Sheet("buckle")
    shape(s, [(-0.075, 0.075), (0.075, 0.075), (0.075, -0.075), (-0.075, -0.075)], IRON, 0.02, round_=False,
          light=IRON_LIGHT)
    shape(s, [(-0.045, 0.045), (0.045, 0.045), (0.045, -0.045), (-0.045, -0.045)], LEATHER, 0.012, round_=False)
    line(s, [(-0.07, 0.0), (0.07, 0.0)], 0.018, INK)
    line(s, [(-0.065, 0.0), (0.065, 0.0)], 0.01, IRON_LIGHT)
    return s


def shadow():
    s = Sheet("shadow")
    mask = Image.new("L", s.image.size, 0)
    w, h = mask.size
    ImageDraw.Draw(mask).ellipse([w * 0.1, h * 0.25, w * 0.9, h * 0.75], fill=200)
    mask = mask.filter(ImageFilter.GaussianBlur(0.1 * PPM * SS))
    s.image = Image.new("RGBA", s.image.size, (22, 18, 10, 255))
    s.image.putalpha(mask)
    return s


# --- rear view -----------------------------------------------------------------------------------

def rear(coat, low):
    k = COATS[coat]
    s = Sheet("rear_low" if low else "rear_up")
    body_colour, shade, light = k["body"] + (255,), k["shade"] + (255,), k["light"] + (255,)
    hair_colour, hair_light = k["hair"] + (255,), k["hair_light"] + (255,)
    # Far fore legs, standing under the barrel.
    for x in (0.42, 0.88):
        leg = [(x - 0.12, 1.0), (x + 0.12, 1.0), (x + 0.09, 0.5), (x + 0.11, 0.1), (x + 0.15, 0.0), (x - 0.15, 0.0),
               (x - 0.1, 0.1), (x - 0.08, 0.5)]
        shape(s, leg, tuple(int(c * 0.82) for c in k["body"]) + (255,), 0.018, round_=False)
        shape(s, [(x - 0.15, 0.2), (x + 0.15, 0.2), (x + 0.17, 0.0), (x - 0.17, 0.0)], k["feather"] + (255,), 0.016,
              round_=False)
        shape(s, [(x - 0.14, 0.04), (x + 0.14, 0.04), (x + 0.16, 0.0), (x - 0.16, 0.0)], HOOF, 0.012,
              round_=False)
    # The barrel and shoulder, running away to the right.
    barrel = [(0.15, 1.66), (0.55, 1.78), (1.0, 1.7), (1.12, 1.35), (1.05, 1.0), (0.7, 0.92), (0.2, 1.0)]
    shape(s, barrel, tuple(int(c * 0.9) for c in k["body"]) + (255,), 0.022, shade=shade, dapple=k["dapple"],
          seed=11)
    # The rump seen from behind.
    rump = [(-0.46, 1.42), (-0.4, 1.68), (-0.1, 1.78), (0.22, 1.74), (0.44, 1.62), (0.5, 1.4), (0.44, 1.14),
            (0.28, 0.98), (-0.2, 0.98), (-0.4, 1.12)]
    shape(s, rump, body_colour, 0.024, shade=shade, light=light, dapple=k["dapple"], seed=13)
    line(s, [(0.0, 1.76), (0.02, 1.5), (0.0, 1.2)], 0.012, shade, curve=True)
    # Neck and head from behind: a column with mane down its back and two ears, or only the crest.
    if low:
        neck = [(0.4, 1.7), (0.52, 1.84), (0.82, 1.86), (0.98, 1.72), (0.95, 1.55), (0.6, 1.5)]
        shape(s, neck, body_colour, 0.022, shade=shade)
        mane = [(0.42, 1.74), (0.52, 1.9), (0.85, 1.94), (1.0, 1.78), (0.9, 1.72), (0.7, 1.78), (0.52, 1.7)]
        shape(s, mane, hair_colour, 0.02, light=hair_light)
        for x, z in ((0.58, 1.98), (0.88, 2.02)):
            shape(s, [(x - 0.05, z - 0.14), (x - 0.02, z + 0.1), (x + 0.04, z + 0.1), (x + 0.07, z - 0.14)], body_colour,
                  0.018, round_=False)
    else:
        neck = [(0.42, 1.62), (0.5, 2.0), (0.62, 2.1), (0.82, 2.08), (0.92, 1.95), (1.02, 1.6), (0.7, 1.5)]
        shape(s, neck, body_colour, 0.022, shade=shade)
        mane = [(0.5, 1.66), (0.56, 2.0), (0.66, 2.1), (0.78, 2.06), (0.86, 1.8), (0.8, 1.6), (0.64, 1.5)]
        shape(s, mane, hair_colour, 0.02, light=hair_light)
        for x in (0.56, 0.78):
            shape(s, [(x - 0.05, 2.0), (x - 0.03, 2.22), (x + 0.03, 2.22), (x + 0.06, 2.0)], body_colour, 0.018,
                  round_=False)
    # Collar round the neck's foot, seen from behind and above.
    ring = [(0.34, 1.52), (0.5, 1.66), (0.82, 1.7), (1.04, 1.56), (1.08, 1.34), (0.9, 1.22), (0.52, 1.24), (0.36, 1.34)]
    shape(s, ring, LEATHER, 0.024, shade=LEATHER_DARK, light=LEATHER_LIGHT)
    pts = smooth([(0.4, 1.42), (0.55, 1.58), (0.82, 1.62), (1.0, 1.48)], closed=False, steps=12)
    for i in range(0, len(pts) - 1, 2):
        line(s, [pts[i], pts[i + 1]], 0.01, STITCH)
    line(s, [(0.36, 1.36), (0.52, 1.25), (0.9, 1.25), (1.06, 1.38)], 0.035, INK, curve=True)
    line(s, [(0.36, 1.36), (0.52, 1.25), (0.9, 1.25), (1.06, 1.38)], 0.02, IRON, curve=True)
    return s


def rear_leg(coat):
    k = COATS[coat]
    s = Sheet("rear_leg")
    colour = k["body"] + (255,) if not k["dapple"] else (146, 152, 166, 255)
    thigh = [(-0.2, 0.2), (0.2, 0.2), (0.27, -0.1), (0.2, -0.4), (0.15, -0.55), (0.1, -0.6), (-0.1, -0.6), (-0.15, -0.55),
             (-0.2, -0.4), (-0.27, -0.1)]
    shape(s, thigh, colour, 0.022, shade=k["shade"] + (255,), dapple=k["dapple"], seed=17)
    shape(s, [(-0.07, -0.55), (0.07, -0.55), (0.065, -1.0), (-0.065, -1.0)], colour, 0.018, round_=False)
    feather = [(-0.16, -0.82), (0.16, -0.82), (0.19, -1.1), (-0.19, -1.1)]
    shape(s, feather, k["feather"] + (255,), 0.018, round_=False, shade=(190, 180, 170, 255))
    for x in (-0.1, -0.03, 0.04, 0.11):
        line(s, [(x, -0.88), (x, -1.06)], 0.007, (150, 140, 130, 255))
    shape(s, [(-0.15, -1.08), (0.15, -1.08), (0.18, -1.12), (-0.18, -1.12)], HOOF, 0.016, round_=False)
    return s


def rear_tail(coat):
    return tail(coat)


def dust():
    rng = random.Random(4)
    mask = Image.new("L", (256, 256), 0)
    draw = ImageDraw.Draw(mask)
    for _ in range(14):
        x, y, r = rng.randint(70, 186), rng.randint(90, 180), rng.randint(24, 50)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=rng.randint(110, 180))
    image = Image.new("RGBA", mask.size, (226, 204, 164, 255))
    image.putalpha(mask.filter(ImageFilter.GaussianBlur(12)))
    return image


def draw(folder):
    dust().save(folder / "horse_dust.png")
    shadow().save(folder / "horse_shadow.png")
    collar().save(folder / "horse_collar.png")
    buckle().save(folder / "horse_buckle.png")
    for coat in COATS:
        for face in ("calm", "strain", "tired"):
            neck(coat, face).save(folder / f"horse_{coat}_neck_{face}.png")
        for name, make in (("body", body), ("upper_fore", upper_fore), ("lower_fore", lower_fore),
                           ("upper_hind", upper_hind), ("lower_hind", lower_hind), ("tail", tail),
                           ("rear_leg", rear_leg)):
            make(coat).save(folder / f"horse_{coat}_{name}.png")
        rear(coat, False).save(folder / f"horse_{coat}_rear_up.png")
        rear(coat, True).save(folder / f"horse_{coat}_rear_low.png")
