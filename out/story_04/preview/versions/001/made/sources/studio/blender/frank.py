"""Asset: frank, Frank Morgan, Garrett Morgan's brother and rescue partner."""

import person_1910s as p

SPEC = {
    "prefix": "frank",
    "default_outfit": "rescue_olive",
    "outfits": ("rescue_olive", "charcoal_suit"),
    "sleeve_hex": "5c523e",
    "trouser_hex": "2c2b28",
    "shadow": 0.72,
}


def build(textures, place):
    outfit = place.get("outfit", "rescue_olive")
    spec = {**SPEC, "sleeve_hex": "423e3c" if outfit == "charcoal_suit" else "5c523e"}
    return p.build(textures, place, spec)
