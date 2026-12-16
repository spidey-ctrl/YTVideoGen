"""Drawings for morgan_home_door: moonlit 1916 Cleveland front porch & welcoming doorway textures.

Generates crisp 2.5D hand-drawn textures for brick/clapboard facade, wooden porch planks,
paneled oak front door with frosted glass window, warm illuminated hallway interior, leaded
transom glass, night sky, amber porch lantern halo, and contact shadow.
"""

import random

from PIL import Image, ImageDraw, ImageFilter

INK = (24, 18, 18, 255)


def brick():
    """Cleveland residential dark red-brown masonry brick wall, 1024x1024."""
    rng = random.Random(19163)
    n = 1024
    image = Image.new("RGBA", (n, n), (52, 42, 40, 255))
    draw = ImageDraw.Draw(image)
    palette = [(126, 58, 46), (112, 48, 40), (138, 66, 52), (104, 48, 44)]
    rows, bw = 16, 128
    bh = n // rows
    for row in range(rows):
        y = row * bh
        x_off = -(row % 2) * (bw // 2)
        for col in range(-1, n // bw + 2):
            x = x_off + col * bw
            base = rng.choice(palette)
            d = rng.randint(-10, 10)
            col_rgb = tuple(max(0, min(255, v + d)) for v in base) + (255,)
            hi = tuple(min(255, v + 22) for v in col_rgb[:3]) + (255,)
            for dx in (0, n, -n):
                draw.rounded_rectangle([x + dx + 4, y + 4, x + dx + bw - 4, y + bh - 4],
                                       radius=5, fill=col_rgb, outline=INK, width=4)
                draw.line([(x + dx + 8, y + 7), (x + dx + bw - 10, y + 7)], fill=hi, width=3)
    return image


def clapboard():
    """Painted slate-cream clapboard house trim & lower wainscoting, 512x512."""
    rng = random.Random(19164)
    n = 512
    image = Image.new("RGBA", (n, n), (186, 174, 154, 255))
    draw = ImageDraw.Draw(image)
    bh = 64
    for row in range(n // bh):
        y = row * bh
        shade = 172 + rng.randint(-8, 8)
        col = (shade + 12, shade + 4, shade - 12, 255)
        draw.rectangle([0, y, n, y + bh], fill=col)
        draw.line([(0, y + bh - 2), (n, y + bh - 2)], fill=INK, width=4)
        draw.line([(0, y + 3), (n, y + 3)], fill=(214, 204, 186, 255), width=3)
    return image


def porch_wood():
    """Weathered painted grey-oak porch decking planks, 1024x1024."""
    rng = random.Random(19165)
    n = 1024
    image = Image.new("RGBA", (n, n), (84, 72, 64, 255))
    draw = ImageDraw.Draw(image)
    pw = 128
    for i in range(n // pw):
        x = i * pw
        d = rng.randint(-10, 10)
        col = (94 + d, 82 + d, 74 + d, 255)
        draw.rectangle([x + 2, 0, x + pw - 2, n], fill=col)
        draw.line([(x, 0), (x, n)], fill=INK, width=4)
        for _ in range(18):
            gx = x + rng.randint(14, pw - 14)
            gy = rng.randrange(n)
            draw.line([(gx, gy), (gx + rng.randint(-2, 2), gy + rng.randint(40, 110))],
                      fill=(68, 58, 50, 160), width=3)
    return image


def front_door():
    """Warm walnut paneled 1916 front door with leaded upper window pane, 512x1024."""
    w, h = 512, 1024
    image = Image.new("RGBA", (w, h), (96, 58, 34, 255))
    draw = ImageDraw.Draw(image)
    # Outer wood grain & bevel border
    draw.rectangle([0, 0, w - 1, h - 1], outline=INK, width=10)
    # Upper warm glowing frosted glass pane (with brass grid)
    draw.rectangle([76, 86, w - 76, 420], fill=(246, 202, 112, 255), outline=INK, width=10)
    draw.rectangle([94, 104, w - 94, 402], fill=(255, 224, 148, 255), outline=(146, 98, 46, 255), width=5)
    draw.line([(w // 2, 86), (w // 2, 420)], fill=INK, width=7)
    draw.line([(76, 253), (w - 76, 253)], fill=INK, width=7)
    # Lower raised recessed wood panels
    for py0, py1 in ((480, 680), (730, 940)):
        draw.rounded_rectangle([80, py0, w - 80, py1], radius=8, fill=(78, 46, 26, 255), outline=INK, width=8)
        draw.rounded_rectangle([98, py0 + 16, w - 98, py1 - 16], radius=4, fill=(108, 66, 40, 255),
                               outline=(52, 30, 18, 255), width=4)
    # Brass keyhole & escutcheon plate on left stile
    draw.rounded_rectangle([26, 515, 62, 625], radius=8, fill=(214, 164, 58, 255), outline=INK, width=5)
    draw.ellipse([36, 540, 52, 556], fill=INK)
    return image


def transom():
    """Glowing warm amber leaded glass transom window above door, 512x192."""
    w, h = 512, 192
    image = Image.new("RGBA", (w, h), (250, 204, 108, 255))
    draw = ImageDraw.Draw(image)
    draw.rectangle([10, 10, w - 10, h - 10], fill=(255, 224, 138, 255), outline=INK, width=8)
    for x in (130, 256, 382):
        draw.line([(x, 10), (x, h - 10)], fill=INK, width=6)
    draw.line([(10, h // 2), (w - 10, h // 2)], fill=INK, width=5)
    return image


def hall_interior():
    """Warm golden interior entryway wallpaper & coat-rack hint seen when door opens, 512x768."""
    w, h = 512, 768
    image = Image.new("RGBA", (w, h), (196, 136, 68, 255))
    draw = ImageDraw.Draw(image)
    for y in range(h):
        k = y / h
        col = (int(242 - 72 * k), int(186 - 68 * k), int(102 - 48 * k), 255)
        draw.line([(0, y), (w, y)], fill=col)
    # Warm wainscoting trim and subtle doorway molding inside
    draw.rectangle([0, 480, w, h], fill=(116, 70, 42, 255), outline=INK, width=6)
    for x in range(44, w, 88):
        draw.rectangle([x, 512, x + 52, h - 32], fill=(98, 58, 34, 255), outline=INK, width=4)
    # Illustrated oak hallstand mirror with beveled reflections, coat hooks & stair rail hint
    draw.rounded_rectangle([148, 96, 364, 480], radius=12, fill=(92, 54, 32, 255), outline=INK, width=8)
    draw.rounded_rectangle([176, 128, 336, 336], radius=8, fill=(214, 206, 186, 255), outline=INK, width=6)
    draw.line([(194, 206), (256, 144)], fill=(252, 248, 232, 255), width=8)
    draw.line([(206, 246), (308, 144)], fill=(252, 248, 232, 255), width=5)
    for hx in (176, 256, 336):
        draw.ellipse([hx - 9, 362, hx + 9, 380], fill=(218, 174, 64, 255), outline=INK, width=4)
    return image


def sky_night():
    """Deep starry indigo night sky backdrop, 1024x1024."""
    w, h = 1024, 1024
    rng = random.Random(19166)
    image = Image.new("RGBA", (w, h), (16, 26, 48, 255))
    draw = ImageDraw.Draw(image)
    for y in range(h):
        k = y / h
        col = (int(12 + 20 * k), int(20 + 28 * k), int(40 + 42 * k), 255)
        draw.line([(0, y), (w, y)], fill=col)
    for _ in range(45):
        x, y = rng.randrange(w), rng.randrange(int(h * 0.65))
        r = rng.randint(1, 3)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(238, 244, 255, rng.randint(130, 230)))
    return image


def porch_glow():
    """Warm amber radial porch lantern halo, 256x256 RGBA."""
    image = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    for r, col in ((118, (255, 168, 54, 48)), (82, (255, 198, 86, 112)), (42, (255, 232, 152, 185))):
        draw.ellipse([128 - r, 128 - r, 128 + r, 128 + r], fill=col)
    return image.filter(ImageFilter.GaussianBlur(14))


def shadow():
    mask = Image.new("L", (256, 256), 0)
    ImageDraw.Draw(mask).ellipse([36, 36, 220, 220], fill=170)
    image = Image.new("RGBA", mask.size, (18, 16, 24, 255))
    image.putalpha(mask.filter(ImageFilter.GaussianBlur(24)))
    return image


def draw(folder):
    pictures = {
        "brick": brick(),
        "clapboard": clapboard(),
        "porch": porch_wood(),
        "door": front_door(),
        "transom": transom(),
        "hall": hall_interior(),
        "sky": sky_night(),
        "glow": porch_glow(),
        "shadow": shadow(),
    }
    for name, picture in pictures.items():
        picture.save(folder / f"morgan_home_door_{name}.png")
