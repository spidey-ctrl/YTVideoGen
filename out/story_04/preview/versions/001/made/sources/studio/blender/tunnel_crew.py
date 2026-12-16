"""Asset: tunnel_crew, 1916 Lake Erie miners, volunteers, earlier rescuers, and survivors."""

import person_1910s as p

SPEC = {
    "prefix": "tunnel_crew",
    "default_outfit": "miner",
    "outfits": ("miner", "volunteer", "rescuer", "survivor"),
    "roles": ("miner", "miner_alt", "rescuer", "survivor"),
    "default_role": "miner",
    "sleeve_hex": "684c36",
    "trouser_hex": "32363e",
    "shadow": 0.70,
}


def build(textures, place):
    outfit = place.get("outfit", place.get("role", "miner"))
    role = place.get("role", "rescuer" if outfit == "rescuer" else ("survivor" if outfit == "survivor" else "miner"))
    if role == "volunteer":
        role = "miner"
    sleeve = {"miner": "7c6c5c", "volunteer": "684c36", "rescuer": "3a424c", "survivor": "948a7a"}.get(outfit, "684c36")
    return p.build(textures, {**place, "outfit": outfit, "role": role}, {**SPEC, "sleeve_hex": sleeve})
