"""Colours and skies of ship_at_sea's painted sea (`glass`). "storm" is the look the sea began with; "day" and "dusk"
are opt-in (`glass.look`)."""

import numpy as np

import glass_water as gw

LOOKS = {
    "storm": {"haze": (158, 170, 182), "crest": (66, 112, 132), "trough": (16, 40, 58), "light": (136, 184, 196),
              "lip": (164, 200, 210), "foam": (236, 244, 244), "deep": (16, 54, 76), "edge": (48, 84, 104),
              "wet": (18, 50, 72), "hull": (214, 236, 238), "fleck": (172, 206, 218)},
    "day": {"haze": (184, 212, 228), "crest": (74, 156, 188), "trough": (24, 84, 132), "light": (156, 212, 224),
            "lip": (186, 228, 236), "foam": (248, 252, 252), "deep": (30, 100, 146), "edge": (92, 156, 190),
            "wet": (30, 94, 138), "hull": (240, 252, 252), "fleck": (214, 240, 246)},
    "dusk": {"haze": (206, 152, 128), "crest": (116, 96, 124), "trough": (36, 40, 72), "light": (214, 150, 128),
             "lip": (244, 186, 132), "foam": (255, 226, 188), "deep": (60, 48, 82), "edge": (150, 108, 118),
             "wet": (54, 40, 66), "hull": (255, 224, 176), "fleck": (250, 198, 140)},
}

# height in degrees -> colour
_SKY = {
    "day": ((-2, 3, 9, 16, 26, 45), ((226, 239, 244), (212, 233, 244), (184, 218, 242), (156, 201, 236), (128, 181, 228), (92, 152, 212))),
    "dusk": ((-2, 3, 9, 16, 26, 45), ((252, 204, 122), (250, 184, 104), (232, 144, 106), (186, 116, 128), (128, 94, 132), (76, 70, 116))),
}
# Flat-drawn clouds (bearing, height, half width, half depth), a few in three rows from far to near.
_CLOUDS = (
    ((-19.0, 4.6, 2.6, 0.8), (-6.0, 3.6, 1.8, 0.6), (11.0, 5.0, 3.0, 0.9), (23.0, 3.8, 2.2, 0.7)),
    ((-12.0, 10.5, 4.6, 1.7), (14.0, 12.0, 5.2, 1.9), (31.0, 9.0, 3.4, 1.3)),
    ((-22.0, 21.0, 7.0, 3.0), (7.0, 24.0, 8.0, 3.4), (30.0, 19.0, 6.0, 2.6)),
)
_TONES = {"day": ((250, 252, 252), (196, 218, 238), (255, 255, 255)),
          "dusk": ((158, 102, 120), (112, 76, 112), (255, 196, 128))}


def sky(look, eye, az, el, t):
    stops, colours = _SKY[look]
    rgb = np.stack([np.interp(el, stops, [col[i] for col in colours]) for i in range(3)], axis=-1)
    if look == "dusk":  # the low sun's glow, to the right of the middle
        reach = np.hypot((az - 6.0) / 16.0, (el - 1.0) / 9.0)
        rgb = gw.over(rgb, (255, 236, 170), np.clip(1 - reach, 0, 1) ** 1.4)
    body_c, under_c, rim_c = _TONES[look]
    for row, clouds in enumerate(_CLOUDS):
        moved = [(x + 0.2 * t * (row + 1), y, w, d) for x, y, w, d in clouds]
        body, under = gw.puffs(eye, az, el, moved)
        lit, _ = gw.puffs(eye, az, el + 0.12 * (row + 1.6), moved)
        rgb = gw.over(rgb, rim_c, body)
        rgb = gw.over(rgb, body_c, body * lit)
        rgb = gw.over(rgb, under_c, under * lit)
    return rgb
