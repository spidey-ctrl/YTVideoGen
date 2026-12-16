"""Asset: actor, hired white 1914 fairground salesman actor in straw boater and vest."""

import person_1910s as p

SPEC = {
    "prefix": "actor",
    "default_outfit": "salesman",
    "outfits": ("salesman",),
    "sleeve_hex": "3e567a",
    "trouser_hex": "2b3240",
    "shadow": 0.68,
}


def build(textures, place):
    return p.build(textures, place, SPEC)
