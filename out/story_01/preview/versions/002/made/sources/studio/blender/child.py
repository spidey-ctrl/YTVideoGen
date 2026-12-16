"""Asset: the child, a small girl in a 17th-century dress, white apron and linen cap, with long loose
hair. A drawn puppet like the scholar (it uses the same rig) but about two thirds his height, with
short legs in stockings, big eyes and a cap that can come off.

Place settings (all optional but name and expressions; times are seconds from the start of the
Shot; "keys" means one value or [[seconds, value], ...]):

    at          keys: where she stands, [x, y, z]
    march       keys: 0 stands, 1 hops along
    cues        [[seconds, expression]] replaces the expression from then on; blinks and the
                talking mouth are kept
    facing      keys: front, right or left (the way the face looks on screen)
    lean, bob, tilt   keys: body lean to screen right, body lift, head tilt
    hands       {"left": keys, "right": keys}, screen left and right. Each value is a hand:
                {"to": point | object name | "@preset", "pose": grip|cup|point|open|fist,
                 "angle": degrees on screen (0 right, 90 up), "elbow": [out, up] on screen}
                Presets: @rest, @hip, @point, @chop_up, @chop_down, @wide, @folded, @shrug
    cap         keys: "on" (default), "off" (gone), "left" or "right" (held in that hand)
    wind        keys: 0 hair hangs, 1 it streams out sideways; "wind_dir": "left" or "right", the way it blows
                on screen (default "right")

Expressions: neutral, curious, concentrating (tongue out), beaming.
"""

import math

import bpy
from mathutils import Matrix, Vector

import common as c
import scholar

PIXEL = 0.00083

CHILD = {
    "prefix": "child", "pixel": PIXEL, "head_drop": 50,
    "hips": 0.40, "shoulder_up": 0.27, "shoulder_out": 0.12, "neck_rise": 0.33, "head_rise": 0.19,
    "torso_px": (520, 600), "torso_m": 0.00095, "torso_up": 0.095, "torso_file": "dress",
    "sleeve": 0.022, "sleeve_taper": 0.2, "sleeve_color": "bc4434", "hand": 0.13, "front": 0.45,
    "legs": {"color": "f0e6ce", "top_x": 0.07, "foot_x": 0.09, "foot_z": 0.075, "width": 0.021, "shoe_drop": -0.03},
    "shoe": (0.14, 0.095), "shoe_x": 0.09, "shoe_z": 0.05, "shadow": (0.62, 0.38),
    "presets": {"@rest": (0.24, 0.42), "@hip": (0.18, 0.5), "@point": (0.45, 0.8), "@chop_up": (0.28, 1.15),
                "@chop_down": (0.36, 0.55), "@wide": (0.55, 0.9), "@folded": (-0.06, 0.58), "@shrug": (0.4, 0.74)},
    "face_box": ((-140, 140), (-200, 150)),
}
HAIR_SIZE = (1700 * PIXEL, 1500 * PIXEL)
HAIR_BELOW = (210 + CHILD["head_drop"]) * PIXEL  # the hair card's middle, below the head card's


def _extras(ctx):
    place, drawn, head = ctx["place"], ctx["drawn"], ctx["head"]
    hair = c.card(f"{ctx['name']}_hair", *HAIR_SIZE, drawn("child_hair_front_still"), head, (0, 0.09, -HAIR_BELOW))
    cap = c.card(f"{ctx['name']}_cap", 800 * PIXEL, 900 * PIXEL, drawn("child_cap_front"), head, (0, -0.012, 0))
    held = c.card(f"{ctx['name']}_cap_held", 360 * 0.0006, 280 * 0.0006, drawn("child_cap_held"))
    for obj in (hair, cap, held):
        obj.visible_shadow = False

    def after(state):
        t, facing = state["t"], state["facing"]
        wind = c.track(place.get("wind", 0.0), t)
        way = place.get("wind_dir", "right")
        hair.data.materials[0] = drawn(f"child_hair_{facing}_{'still' if wind < 0.35 else 'blown_' + way}")
        hair.rotation_euler = (0, 0.04 * wind * math.sin(t * 15), 0)
        where = c.track(place.get("cap", "on"), t)
        cap.hide_render = held.hide_render = True
        if where == "on":
            cap.hide_render = False
            cap.data.materials[0] = drawn(f"child_cap_{facing}")
        elif where in ("left", "right"):
            held.hide_render = False
            point = state["targets"][where]
            held.matrix_world = (Matrix.Translation(point + state["above"] * 0.05)
                                 @ Matrix.Rotation(state["turn"].to_euler().z, 4, "Z"))

    return None, after


def build(textures, place):
    return scholar.rig(textures, {**place}, CHILD, _extras)
