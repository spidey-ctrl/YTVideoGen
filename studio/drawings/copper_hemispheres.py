"""Drawings for copper_hemispheres: painted light on copper (looked up by surface direction) and the
knock burst."""

import math

import numpy as np
from PIL import Image, ImageDraw


def _mix(a, b, w):
    return a + (np.array(b, float) - a) * np.clip(w, 0, 1)[..., None]


def ball_light(dark, mid, bright, glint):
    """A 512 px picture of a lit copper ball seen head on: sun from the upper right, ground bounce
    below, sky on top."""
    n = 512
    y, x = np.mgrid[0:n, 0:n]
    x, y = (x - n / 2) / (n / 2), (n / 2 - y) / (n / 2)
    z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1))
    normal = np.stack([x, y, z], -1)

    def toward(v):
        v = np.array(v, float)
        return np.clip(normal @ (v / np.linalg.norm(v)), 0, 1)

    sun = toward((0.55, 0.55, 0.62))
    image = np.zeros((n, n, 3)) + np.array(dark, float)
    image = _mix(image, mid, (sun - 0.12) * 1.9)
    image = _mix(image, bright, (sun - 0.72) * 4.5)
    # A hard-edged glint and its small partner, as a drawing would have them.
    image = _mix(image, glint, (sun - 0.965) * 90)
    image = _mix(image, glint, (toward((0.18, 0.72, 0.62)) - 0.992) * 200)
    # Warm bounce from the ground along the lower left, cool sky along the top edge.
    rim = np.clip(1 - z, 0, 1)
    image = _mix(image, (244, 148, 76), rim ** 2 * np.clip(-y - x * 0.4, 0, 1) * 1.7)
    image = _mix(image, (190, 190, 220), rim ** 3 * np.clip(y - x * 0.3, 0, 1) * 1.1)
    # A dark band where the horizon would be mirrored.
    band = np.exp(-(((y + 0.18 - 0.12 * x * x) / 0.11) ** 2))
    image = _mix(image, dark, band * 0.55)
    return Image.fromarray(image.astype(np.uint8), "RGB")


def knock():
    """Ink-edged gold wedges shown for a moment where the two halves meet. They keep off the top,
    where a face may be."""
    size = 512
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    for degrees in (28, 152, 244, 270, 296):
        a = math.radians(degrees)

        def at(r, side):
            return (size / 2 + r * math.cos(a) - side * math.sin(a), size / 2 - r * math.sin(a) - side * math.cos(a))

        wedge = [at(168, 0), at(240, 17), at(250, 0), at(240, -17)]
        draw.polygon(wedge, fill=(255, 232, 120, 255))
        draw.line(wedge + wedge[:2], fill=(24, 16, 14, 255), width=7, joint="curve")
    return image


def draw(folder):
    ball_light((112, 42, 26), (214, 106, 54), (252, 172, 104), (255, 242, 216)).save(
        folder / "copper_hemispheres_outer.png")
    ball_light((84, 34, 26), (150, 70, 42), (204, 118, 70), (232, 168, 112)).save(
        folder / "copper_hemispheres_inner.png")
    ball_light((150, 66, 34), (236, 142, 74), (255, 208, 138), (255, 250, 232)).save(
        folder / "copper_hemispheres_rim.png")
    ball_light((92, 62, 22), (204, 154, 56), (250, 212, 108), (255, 248, 210)).save(
        folder / "copper_hemispheres_brass.png")
    knock().save(folder / "copper_hemispheres_knock.png")
