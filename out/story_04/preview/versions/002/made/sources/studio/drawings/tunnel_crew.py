"""Drawings for tunnel_crew: 1916 miners, volunteers, earlier rescuers, and survivors."""

from studio.drawings.characters_1910s import draw_character

BASE = {
    "skin": (236, 198, 174, 255),
    "skin_shade": (182, 142, 122, 255),
    "hair": (76, 56, 42, 255),
    "hair_hi": (118, 90, 68, 255),
    "hair_dk": (44, 32, 24, 255),
    "hair_style": "parted",
    "jaw": 0.24,
    "sleeve": (124, 142, 162, 255),
    "dark_cuff": True,
    "outfits": ["miner", "volunteer", "rescuer", "rescuer_gold", "survivor"],
    "boot": True,
}

ROLES = {
    "miner": {**BASE, "hat": "work_cap", "mustache": "neat", "soot": True},
    "miner_alt": {
        **BASE,
        "skin": (212, 168, 138, 255),
        "skin_shade": (162, 120, 96, 255),
        "hair": (38, 30, 26, 255),
        "hair_hi": (68, 54, 46, 255),
        "hair_dk": (20, 16, 14, 255),
        "jaw": 0.30,
        "hat": "watch_cap",
        "mustache": "walrus",
        "soot": True,
    },
    "rescuer": {**BASE, "hat": "watch_cap", "mustache": "walrus", "soot": False},
    "survivor": {**BASE, "hat": None, "mustache": None, "soot": True},
}


def draw(folder):
    for idx, (role, cfg) in enumerate(ROLES.items()):
        draw_character(folder, "tunnel_crew", cfg, head_tag=role, body=(idx == 0))
