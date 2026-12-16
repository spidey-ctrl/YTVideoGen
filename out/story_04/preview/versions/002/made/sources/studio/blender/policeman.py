"""Asset: policeman, 1916 Cleveland police officer in navy brass-buttoned tunic and peaked cap."""

import person_1910s as p

SPEC = {
    "prefix": "policeman",
    "default_outfit": "uniform",
    "outfits": ("uniform",),
    "sleeve_hex": "1c2c54",
    "trouser_hex": "18223d",
    "shadow": 0.72,
}


def build(textures, place):
    return p.build(textures, place, SPEC)
