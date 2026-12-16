"""Asset: figure, the second character rig (opt-in beside `gentleman`), on the scholar's puppet rig: a person drawn in
true front, three-quarter and side views, on a coat with shoulders, with attached posable arms and hands.

Persons: captain, minister, bishop, rayleigh, friend_a, friend_b (see studio/drawings/figure.py).

Place settings are the scholar rig's (at, facing, cues, lean, bob, tilt, march, hands, no_legs, wrists ...) plus:

    person    which one (default "captain")
    facing    keys: front, three_quarter_right / three_quarter_left, side_right / side_left (the way the face looks on
              screen). The coat turns with the head. In a side view the arm on the side he faces is his near arm; the
              far arm is hidden unless `hands` names it.

Hands left out of `hands` hang at his sides. With "bust": true (a chest-up Shot) they are not drawn at all: the body
is the person's chest-up one, with his own shoulders and collar, and the legs are left out. With "formed": true as
well ("long": true instead: the side bust drawn longer, bishop and traveller), the shoulders are formed, the body runs out of the frame's foot and an asked hand is on a shaped arm ("elbow_at":
[right, up] in metres on screen places the elbow). "barrel": {"at": [x, y, top], "w"} stands a barrel before him. A hand holds or touches by giving it "to" (a point or an object's name) or
"body": [out, up] from where he stands, and a "pose": grip|cup|point|open|fist.

Expressions: neutral, listening, intent, surprised, reading, smile, blink, down. Nobody speaks.
Opt-in, the minister side views only: lowered (eyes cast well down), aghast (wide eyes, raised brows; the mouth stays as in lowered).
"""

import math

import bpy  # noqa: F401  (the rig runs inside Blender)

import common as c
import scholar

scholar.FACINGS.update({"three_quarter_right": 40, "three_quarter_left": -40, "side_right": 70, "side_left": -70})

FIGURE = {
    "pixel": 0.00108, "head_drop": 50,
    "hips": 0.66, "shoulder_up": 0.385, "soft_shoulder": True, "shoulder_out": 0.19, "neck_rise": 0.52, "head_rise": 0.30,
    "torso_px": (600, 900), "torso_m": 0.00104, "torso_up": 0.089, "torso_file": "coat_front",
    "sleeve": 0.047, "sleeve_taper": 0.22, "hand": 0.19, "front": 0.72,
    "legs": {"color": "e6dcc4", "top_x": 0.085, "foot_x": 0.12, "foot_z": 0.1, "width": 0.036, "shoe_drop": -0.038},
    "shoe": (0.2, 0.134), "shoe_x": 0.12, "shoe_z": 0.05, "shadow": (0.85, 0.5),
    "presets": {"@rest": (0.3, 0.6), "@hip": (0.25, 0.74), "@point": (0.7, 1.12), "@chop_up": (0.4, 1.78),
                "@chop_down": (0.52, 0.82), "@wide": (0.78, 1.36), "@folded": (-0.1, 0.98), "@shrug": (0.55, 1.08),
                "@chest": (0.14, 0.96), "@chin": (0.14, 1.2), "@brow": (0.3, 1.58)},
    "face_box": ((-160, 160), (-190, 190)),
}
# Each arm's sleeve: a shade lighter than its coat, so that it stands off the body.
SLEEVES = {"captain": "2b3c6e", "minister": "383646", "bishop": "66427a", "rayleigh": "3a383f", "friend_a": "427650",
           "friend_b": "8a603a", "traveller": "637a48"}
# The shaped arm's cloth: the coat's own colour, a shade lighter so that it reads against the body.
SHAPED = {"captain": "2c3d6d", "bishop": "694279", "traveller": "637a48", "minister": "3e3c4c", "rayleigh": "424047",
          "friend_a": "477e59", "friend_b": "94663c"}
SHOULDER = {"front": 0.185, "three_quarter": 0.15, "side": 0.0}


def build(textures, place):
    person = place.get("person", "captain")
    name = place["name"]
    spec = {**FIGURE, "prefix": f"figure_{person}", "sleeve_color": SLEEVES[person], "legs": dict(FIGURE["legs"])}
    asked = place.get("hands", {})
    chest_up = bool(place.get("bust"))  # head and chest only, on the chest-up body: no arms unless `hands` asks
    if chest_up:
        place = {**place, "no_legs": True}
        spec.update({"torso_m": 0.0013, "torso_up": -0.03})  # a broader body, its collar at the same height
    formed = chest_up and bool(place.get("formed"))
    if formed:  # formed shoulders, a body long enough to leave the frame, and arms shaped from shoulder to wrist
        spec.update({"torso_px": (600, 1400), "torso_up": -0.355, "torso_file": "coat_formed_side_right", "shaped": True,
                     "shoulder_up": 0.30, "sleeve_color": SHAPED[person], "hand": 0.27})
    long_bust = chest_up and bool(place.get("long"))  # opt-in: the side bust drawn further down, out of the frame
    if long_bust:
        spec.update({"torso_px": (600, 1400), "torso_up": -0.355, "torso_file": "coat_long_side_right"})
    hands = {}  # filled for each frame's view: the rig reads this dict after `before` has run

    def extras(ctx):
        drawn = ctx["drawn"]

        def before(state):
            facing = state["facing"]
            view, way = ("front", "") if facing == "front" else facing.rsplit("_", 1)
            ctx["torso"].data.materials[0] = drawn(f"figure_{person}_coat_{'formed_' if formed else 'long_' if long_bust else 'bust_' if chest_up else ''}{view}" + (f"_{way}" if way else ""))
            spec["shoulder_out"] = SHOULDER[view]
            if formed:  # the near shoulder sits back of the middle in a side view, at the body's edge face on
                spec["shoulder_out"] = -0.05 if view == "side" else 0.24
            spec["legs"].update({"top_x": 0.02, "foot_x": 0.045} if view == "side" else
                                {"top_x": FIGURE["legs"]["top_x"], "foot_x": FIGURE["legs"]["foot_x"]})
            hands.clear()
            hands["left"] = {"body": [0.26, 0.42], "pose": "fist", "elbow": [0.06, -0.04]}
            hands["right"] = {"body": [0.26, 0.42], "pose": "fist", "elbow": [0.06, -0.04]}
            far = None
            if view == "side":
                near, far = ("right", "left") if way == "right" else ("left", "right")
                # "body" x is mirrored for the left hand, so a small forward reach is the same number for either near arm.
                hands[near] = {"body": [0.16, 0.45], "pose": "fist", "elbow": [-0.13, -0.05]}
            hands.update(asked)
            if formed or long_bust:  # nothing stands on a floor in a chest-up frame: its edge would cross the coat
                bpy.data.objects[f"{name}_shadow"].hide_render = True
            for side in ("left", "right"):
                for label in ("sleeve", "sleeve_ink", "cuff", "cuff_ink", "hand"):
                    bpy.data.objects[f"{name}_{label}_{side}"].hide_render = side not in asked and (chest_up or side == far)

        return before, None

    animate = scholar.rig(textures, {**place, "hands": hands}, spec, extras)
    prop = place.get("barrel")  # opt-in: a water barrel standing before him, so that he is seen from the waist up
    if not prop:
        return animate
    x, y, top = prop["at"]
    width = float(prop.get("w", 0.5))
    height = width * 760 / 520
    keg = c.card(f"{name}_barrel", width, height, c.image_material(f"{name}_barrel", textures / "figure_barrel.png", flat=True))
    keg.visible_shadow = False
    keg.location = (x, y, top - height / 2)

    def with_barrel(view):
        keg.rotation_euler = (0, 0, math.atan2(view["camera"].x - x, -(view["camera"].y - y)))
        return animate(view)

    return with_barrel
