"""Drawings for buyer: 1914 fairground businessman/buyer in bowler hat and wool suit."""

from studio.drawings.characters_1910s import draw_character

CFG = {
    "skin": (246, 214, 190, 255),
    "skin_shade": (196, 158, 138, 255),
    "hair": (108, 86, 72, 255),
    "hair_hi": (152, 128, 110, 255),
    "hair_dk": (68, 52, 42, 255),
    "hair_style": "parted",
    "mustache": "walrus",
    "mustache_col": (98, 76, 62, 255),
    "hat": "bowler_dark",
    "jaw": 0.22,
    "blush": True,
    "sleeve": (116, 118, 124, 255),
    "outfits": ["bowler_grey", "bowler_tan"],
    "boot": False,
}


def draw(folder):
    draw_character(folder, "buyer", CFG)
