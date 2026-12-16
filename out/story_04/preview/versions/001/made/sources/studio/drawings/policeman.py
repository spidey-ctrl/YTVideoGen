"""Drawings for policeman: 1916 Cleveland police patrolman in navy tunic, badge, and peaked cap."""

from studio.drawings.characters_1910s import draw_character

CFG = {
    "skin": (238, 200, 176, 255),
    "skin_shade": (188, 146, 128, 255),
    "hair": (88, 56, 38, 255),
    "hair_hi": (128, 86, 62, 255),
    "hair_dk": (52, 32, 22, 255),
    "hair_style": "parted",
    "mustache": "walrus",
    "mustache_col": (84, 52, 34, 255),
    "hat": "police_cap",
    "jaw": 0.20,
    "blush": True,
    "sleeve": (28, 44, 84, 255),
    "dark_cuff": True,
    "outfits": ["uniform"],
    "boot": True,
}


def draw(folder):
    draw_character(folder, "policeman", CFG)
