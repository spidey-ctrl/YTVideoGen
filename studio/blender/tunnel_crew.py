"""Asset: tunnel_crew, 1916 Lake Erie miners, volunteers, earlier rescuers, and survivors."""

import person_1910s as p

SPEC = {
    "prefix": "tunnel_crew",
    "default_outfit": "miner",
    "outfits": ("miner", "volunteer", "rescuer", "rescuer_gold", "survivor"),
    "roles": ("miner", "miner_alt", "rescuer", "survivor"),
    "default_role": "miner",
    "sleeve_hex": "7c8ea2",
    "trouser_hex": "32363e",
    "shadow": 0.70,
}


def build(textures, place):
    outfit = place.get("outfit", place.get("role", "miner"))
    role = place.get("role", "rescuer" if outfit in ("rescuer", "rescuer_gold") else ("survivor" if outfit == "survivor" else "miner"))
    if role == "volunteer":
        role = "miner"
    sleeve = {
        "miner": "7c8ea2",
        "volunteer": "b6362e",
        "rescuer": "3666ae",
        "rescuer_gold": "c6902c",
        "survivor": "948a7a",
    }.get(outfit, "b6362e")
    return p.build(textures, {**place, "outfit": outfit, "role": role}, {**SPEC, "sleeve_hex": sleeve})
