"""Asset: morgan, Garrett Morgan (1877-1963), protagonist and inventor of the Safety Hood."""

import person_1910s as p

SPEC = {
    "prefix": "morgan",
    "default_outfit": "suit",
    "outfits": ("suit", "disguise_coat", "disguise_tunic", "night_coat", "rescue_coat"),
    "roles": ("chief",),
    "sleeve_hex": "34363e",
    "trouser_hex": "26282e",
    "shadow": 0.72,
}


def build(textures, place):
    outfit = place.get("outfit", "suit")
    sleeve = {"disguise_coat": "765c42", "disguise_tunic": "946c42", "night_coat": "222a40", "rescue_coat": "2a2e38"}.get(outfit, "34363e")
    return p.build(textures, place, {**SPEC, "sleeve_hex": sleeve})
