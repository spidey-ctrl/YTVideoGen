"""Drawings for actor: hired 1914 white salesman actor demonstrating at fairground booths."""

from studio.drawings.characters_1910s import draw_character

CFG = {
    "skin": (244, 208, 184, 255),
    "skin_shade": (194, 154, 136, 255),
    "hair": (74, 52, 36, 255),
    "hair_hi": (122, 92, 66, 255),
    "hair_dk": (44, 30, 20, 255),
    "hair_style": "parted",
    "mustache": "pencil",
    "mustache_col": (62, 42, 28, 255),
    "hat": "boater",
    "jaw": 0.28,
    "blush": True,
    "sleeve": (62, 86, 122, 255),
    "outfits": ["salesman"],
    "boot": False,
}


def draw(folder):
    draw_character(folder, "actor", CFG)
