"""Asset: buyer, 1914 fairground businessman/buyer in bowler hat and wool suit."""

import person_1910s as p

SPEC = {
    "prefix": "buyer",
    "default_outfit": "bowler_grey",
    "outfits": ("bowler_grey", "bowler_tan"),
    "sleeve_hex": "74767c",
    "trouser_hex": "36383e",
    "shadow": 0.70,
}


def build(textures, place):
    outfit = place.get("outfit", "bowler_grey")
    spec = {**SPEC, "sleeve_hex": "9c805c" if outfit == "bowler_tan" else "74767c"}
    return p.build(textures, place, spec)
