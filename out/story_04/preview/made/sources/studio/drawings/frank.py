"""Drawings for frank: Frank Morgan, Garrett Morgan's brother and fellow rescue pioneer."""

from studio.drawings.characters_1910s import draw_character

CFG = {
    "skin": (158, 108, 74, 255),
    "skin_shade": (116, 74, 48, 255),
    "hair": (32, 26, 24, 255),
    "hair_hi": (72, 60, 54, 255),
    "hair_dk": (16, 12, 12, 255),
    "hair_style": "parted",
    "mustache": "pencil",
    "mustache_col": (24, 18, 16, 255),
    "hat": None,
    "jaw": 0.18,
    "sleeve": (52, 128, 88, 255),
    "outfits": ["rescue_olive", "charcoal_suit"],
    "boot": True,
}


def draw(folder):
    draw_character(folder, "frank", CFG)
