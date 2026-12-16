"""Drawings for bystander: 1916 Cleveland woman onlooker in Gibson bun hair, wool coat, and shawl."""

from studio.drawings.characters_1910s import draw_character

CFG = {
    "skin": (244, 214, 194, 255),
    "skin_shade": (198, 158, 144, 255),
    "hair": (82, 48, 32, 255),
    "hair_hi": (128, 82, 56, 255),
    "hair_dk": (46, 26, 18, 255),
    "hair_style": "woman_bun",
    "mustache": None,
    "hat": None,
    "jaw": 0.34,
    "blush": True,
    "lashes": True,
    "lips": (164, 58, 62, 255),
    "sleeve": (48, 94, 104, 255),
    "outfits": ["woman_coat"],
    "boot": False,
}


def draw(folder):
    draw_character(folder, "bystander", CFG)
