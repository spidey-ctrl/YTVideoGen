"""Drawings for air_marks: the one flat blue hand-drawn style for air and water marks.

Air is pale blue with a deeper blue line; water is the same line with a stronger blue fill.
Every mark is drawn pointing right or upright, so that the asset can turn it on screen.
"""

import math

from PIL import Image, ImageDraw

SS = 4
LINE = (46, 104, 188, 255)
AIR = (190, 228, 255, 255)
AIR_LIGHT = (240, 250, 255, 255)
WATER = (86, 164, 238, 255)
WATER_LIGHT = (176, 220, 255, 255)


def _canvas(w, h):
    return Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))


def _save(image, name, folder):
    image.resize((image.width // SS, image.height // SS), Image.Resampling.LANCZOS).save(
        folder / f"air_marks_{name}.png")


def _s(points):
    return [(x * SS, y * SS) for x, y in points]


def _brush(draw, path, widths, fill):
    """A round brush drawn along a path, with a width at every point."""
    for (x, y), w in zip(path, widths):
        r = w * SS / 2
        draw.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=fill)


def _stroke(image, path, width, taper, fill=AIR, line=LINE, edge=5, shine=True):
    """A tapered stroke with a line round it and a pale streak along its top."""
    n = len(path)
    widths = [max(2.0, width * (1 - taper * i / (n - 1))) for i in range(n)]
    draw = ImageDraw.Draw(image)
    _brush(draw, _fine(path), _fine(widths, True, edge * 2), line)
    _brush(draw, _fine(path), _fine(widths, True), fill)
    if shine:
        top = [(x - width * 0.12, y - width * 0.18) for x, y in path]
        _brush(draw, _fine(top), _fine([w * 0.28 for w in widths], True), AIR_LIGHT)


def _fine(values, scalars=False, add=0.0):
    """Many points between the given ones, so a brush leaves no gaps."""
    out = []
    for i in range(len(values) - 1):
        for k in range(10):
            u = k / 10
            if scalars:
                out.append(values[i] + (values[i + 1] - values[i]) * u + add)
            else:
                out.append((values[i][0] + (values[i + 1][0] - values[i][0]) * u,
                            values[i][1] + (values[i + 1][1] - values[i][1]) * u))
    if scalars:
        out.append(values[-1] + add)
    else:
        out.append(values[-1])
    return out


def _curve(points, steps=14):
    """Catmull-Rom through the points."""
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for k in range(steps):
            u = k / steps
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u
                                    + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in (0, 1)))
    out.append(points[-1])
    return out


def wisp(kind):
    """A soft curl of moving air, 256 x 128, thick at the head and thin at the tail."""
    image = _canvas(256, 128)
    shapes = {
        0: [(16, 86), (70, 96), (130, 70), (190, 44), (226, 54), (232, 80), (210, 84)],
        1: [(14, 40), (64, 30), (112, 58), (160, 88), (210, 82), (236, 56), (222, 36), (204, 48)],
        2: [(14, 70), (60, 50), (112, 62), (150, 90), (190, 96), (230, 74), (240, 46)],
    }[kind]
    _stroke(image, _curve(shapes), 26, 0.78)
    return image


def dot():
    """One air particle: a round bead with a shine, 128 x 128."""
    image = _canvas(128, 128)
    draw = ImageDraw.Draw(image)
    draw.ellipse([10 * SS, 10 * SS, 118 * SS, 118 * SS], fill=LINE)
    draw.ellipse([20 * SS, 20 * SS, 108 * SS, 108 * SS], fill=AIR)
    draw.ellipse([30 * SS, 28 * SS, 62 * SS, 52 * SS], fill=AIR_LIGHT)
    draw.ellipse([72 * SS, 78 * SS, 92 * SS, 94 * SS], fill=(150, 206, 250, 255))
    return image


def arrow():
    """A fat push arrow pointing right, 320 x 160: shaft, wide head, line and shine."""
    image = _canvas(320, 160)
    draw = ImageDraw.Draw(image)
    body = [(14, 52), (176, 52), (176, 16), (306, 80), (176, 144), (176, 108), (14, 108)]
    draw.polygon(_s(body), fill=LINE)
    pts = _s([(30, 62), (190, 62), (190, 40), (268, 80), (190, 120), (190, 98), (30, 98)])
    draw.polygon(pts, fill=AIR)
    draw.rounded_rectangle([36 * SS, 64 * SS, 170 * SS, 72 * SS], radius=4 * SS, fill=AIR_LIGHT)
    # Joins drawn over the outline so that the whole is one shape.
    draw.line(_s([(190, 62), (190, 98)]), fill=AIR, width=3 * SS)
    return image


def drop():
    """A drop of water standing on its end, 96 x 128."""
    image = _canvas(96, 128)
    draw = ImageDraw.Draw(image)

    # A circle body with a point on top, built as one polygon.
    def shape(grow):
        pts = [(48, 6 - grow * 1.4)]
        for k in range(0, 41):
            a = math.radians(-60 + 300 * k / 40)
            pts.append((48 + (34 + grow) * math.cos(a), 88 + (34 + grow) * math.sin(a)))
        return pts

    draw.polygon(_s(shape(5)), fill=LINE)
    draw.polygon(_s(shape(0)), fill=WATER)
    draw.ellipse([28 * SS, 70 * SS, 44 * SS, 94 * SS], fill=WATER_LIGHT)
    draw.ellipse([58 * SS, 100 * SS, 70 * SS, 110 * SS], fill=(130, 190, 246, 255))
    return image


def bubble():
    """An air bubble: a ring with a shine and a faint fill, 128 x 128."""
    image = _canvas(128, 128)
    draw = ImageDraw.Draw(image)
    draw.ellipse([8 * SS, 8 * SS, 120 * SS, 120 * SS], fill=LINE)
    draw.ellipse([19 * SS, 19 * SS, 109 * SS, 109 * SS], fill=(214, 238, 255, 255))
    draw.ellipse([30 * SS, 28 * SS, 60 * SS, 50 * SS], fill=(255, 255, 255, 255))
    draw.arc([30 * SS, 30 * SS, 100 * SS, 100 * SS], 20, 80, fill=(150, 206, 250, 255), width=5 * SS)
    return image


def draw(folder):
    for kind in range(3):
        _save(wisp(kind), f"wisp_{kind}", folder)
    _save(dot(), "dot", folder)
    _save(arrow(), "arrow", folder)
    _save(drop(), "drop", folder)
    _save(bubble(), "bubble", folder)
