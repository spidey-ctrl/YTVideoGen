"""Asset: bystander, 1916 woman onlooker in Gibson bun hair, tailored wool coat, skirt, and shawl."""

import person_1910s as p

SPEC = {
    "prefix": "bystander",
    "default_outfit": "woman_coat",
    "outfits": ("woman_coat",),
    "sleeve_hex": "305e68",
    "trouser_hex": "522228",
    "leg_width": 0.052,
    "shadow": 0.68,
}


def build(textures, place):
    return p.build(textures, place, SPEC)
