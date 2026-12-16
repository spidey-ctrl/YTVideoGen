"""Drawings for morgan: Garrett Morgan (1877-1963), protagonist and inventor of the Safety Hood."""

from studio.drawings.characters_1910s import draw_character

CFG = {
    "skin": (146, 98, 66, 255),
    "skin_shade": (106, 66, 42, 255),
    "hair": (28, 22, 20, 255),
    "hair_hi": (66, 54, 48, 255),
    "hair_dk": (14, 10, 10, 255),
    "hair_style": "curly",
    "mustache": "neat",
    "mustache_col": (22, 16, 14, 255),
    "hat": None,
    "jaw": 0.24,
    "sleeve": (52, 54, 62, 255),
    "outfits": ["suit", "disguise_coat", "disguise_tunic", "night_coat", "rescue_coat"],
    "boot": True,
}


def draw(folder):
    draw_character(folder, "morgan", CFG)
    draw_character(folder, "morgan", {**CFG, "hat": "feathered_band"}, head_tag="chief", body=False)
