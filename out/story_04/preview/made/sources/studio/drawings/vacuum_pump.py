"""Drawings for vacuum_pump: the wood of its stand and beam, the pale inside of its cut-away
cylinder, and a contact shadow."""

import random

from PIL import Image, ImageDraw, ImageFilter

INK = (36, 26, 24, 255)


def wood():
    rng = random.Random(81)
    image = Image.new("RGBA", (512, 512), (138, 94, 56, 255))
    draw = ImageDraw.Draw(image)
    for _ in range(300):
        x, y = rng.randrange(-80, 512), rng.randrange(512)
        d = rng.randint(-30, 30)
        draw.line([(x, y), (x + rng.randint(60, 240), y + rng.randint(-4, 4))],
                  fill=(138 + d, 94 + d, 56 + d, 255), width=rng.randint(2, 6))
    for y in range(0, 512, 170):
        draw.line([(0, y + 3), (512, y + 3)], fill=INK, width=5)
    return image.filter(ImageFilter.GaussianBlur(0.7))


def inside():
    """The wall seen inside the cut-away cylinder: pale warm metal, darker at both edges."""
    image = Image.new("RGBA", (256, 256), (0, 0, 0, 255))
    draw = ImageDraw.Draw(image)
    for x in range(256):
        t = abs(x - 128) / 128
        shade = 1 - 0.45 * t ** 2
        draw.line([(x, 0), (x, 256)], fill=(int(250 * shade), int(236 * shade), int(206 * shade), 255))
    draw.line([(150, 0), (150, 256)], fill=(255, 252, 238, 255), width=8)
    return image


def shadow():
    mask = Image.new("L", (256, 256), 0)
    ImageDraw.Draw(mask).ellipse([30, 70, 226, 186], fill=180)
    image = Image.new("RGBA", mask.size, (24, 16, 10, 255))
    image.putalpha(mask.filter(ImageFilter.GaussianBlur(22)))
    return image


def draw(folder):
    for name, picture in {"wood": wood(), "inside": inside(), "shadow": shadow()}.items():
        picture.save(folder / f"vacuum_pump_{name}.png")
