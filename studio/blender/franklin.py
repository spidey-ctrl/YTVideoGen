"""Asset: franklin, Benjamin Franklin in a brown 18th-century coat over a cream waistcoat, with a white
neck-cloth, grey shoulder-length hair, small round spectacles and no hat. A drawn puppet like otto (it uses
the scholar's rig), with posable arms and hands that hold a cane, quill, letter or spoon, and stockinged legs.
His mouth moves only during his own Dialogue Line: studio.short sends the face as `<expression>_open` while he
speaks (a dark open mouth with tongue, front-on) and `<expression>_closed` otherwise. Give the entry
`expressions` and name it in the Shots file's `characters` (`{"franklin": "franklin"}`) to make him speak.

Place settings (all optional but name; times are seconds from the start of the Shot; "keys" means one
value or [[seconds, value], ...]):

    at          keys: where he stands, [x, y, z]; give two keys to walk in
    march       keys: 0 stands, 1 walks: a bounce, a sway and feet that step
    cues        [[seconds, expression]] replaces the expression from then on; blinks are kept
    facing      keys: front, right or left (three-quarter turns, the way the face looks on screen), or
                profile_right / profile_left (nearly side on), or wind_a / wind_b (front-on in a wind from screen
                left: hair and neck-cloth ends stream to screen right; wind_b streams less, so keys that swap them
                every 0.15 s or so make them flutter). Opt-in drawn turns, the way the face looks on screen:
                  three_quarter_right / three_quarter_left   a turned head, narrower far lens and cheek, nose in
                      three-quarter view, on the front coat
                  side_right / side_left   a true side view: one edge-on lens with its arm to the ear, nose, lips
                      and chin in profile, ear, wig swept back from a side parting, neck and neck-cloth, on a
                      side-on coat; the legs stand side by side and both shoes point the way he faces. The arm on
                      the side he faces (screen right for side_right) is his near arm, its shoulder at the middle
                      of his chest; the other arm is left out unless `hands` names it. Everything else (hands,
                      cane, cuffs) works as in front view.
                  front_curl   front-on with tidy hair: it hangs close to the head and ends in curls, no flaps
                      (wind_a / wind_b and the side views use the same tidy hair)
    true_coat   true: with side_left the side coat is mirrored too (buttons and waistcoat in front)
    lean, bob, tilt   keys: body lean to screen right, body lift, head tilt
    hands       {"left": keys, "right": keys}, screen left and right. Each value is a hand:
                {"to": point | object name (e.g. "cane.grip") | "@preset", "pose": grip|cup|point|open|fist,
                 "body": [out, up] from where he stands, which follows him when he walks,
                 "angle": degrees on screen (0 right, 90 up), "elbow": [out, up] on screen}
                Arms and hands are drawn in front of whatever he holds, so a sleeve is never cut.
                A grip closes round a stick that stands across the hand: to hold a cane tilted `tilt`
                degrees to screen right, give the hand "angle": -tilt.
                Presets: @rest, @hip, @point, @chop_up, @chop_down, @wide, @folded, @shrug, @chest, @chin, @brow

    seated      true: he sits (hips 0.13 m lower), his legs and shoes are left out, so a desk in front of him has to
                hide his lap. "at" is the floor under the seat

Expressions: neutral, wry_smile, raised_brow, thoughtful, satisfied_smile, reading (eyes down, lids low,
for a letter or a page), watching (eyes wide, looking down at something falling), frustrated (brows pulled down
toward the nose, mouth set with the corners down). Every one comes in every facing, with _open and _closed mouths.
In side_right / side_left only: musing (eyes up, a brow lifted) and puzzled (musing with the mouth turned down).
"""

import bpy  # noqa: F401  (the rig runs inside Blender)

import scholar

# The face boxes of the sideways faces, for the rig's caption-clearing corners.
scholar.FACINGS.update({"front_curl": 0, "profile_right": 150, "profile_left": -150, "wind_a": 0, "wind_b": 0,
                        "three_quarter_right": 40, "three_quarter_left": -40, "side_right": 70, "side_left": -70})
SIDE = {"side_right": 1, "side_left": -1}
scholar.PRESET_POSE.update({"@chest": "fist", "@chin": "fist", "@brow": "open"})

FRANKLIN = {
    "prefix": "franklin", "pixel": 0.00108, "head_drop": 50,
    "hips": 0.66, "shoulder_up": 0.42, "shoulder_out": 0.14, "neck_rise": 0.52, "head_rise": 0.30,
    "torso_px": (520, 740), "torso_m": 0.00104, "torso_up": 0.172, "torso_file": "coat",
    "sleeve": 0.040, "sleeve_taper": 0.24, "sleeve_color": "70462a", "hand": 0.19, "front": 0.72,
    "legs": {"color": "e6dcc4", "top_x": 0.085, "foot_x": 0.13, "foot_z": 0.1, "width": 0.0347, "shoe_drop": -0.038},
    "shoe": (0.2, 0.134), "shoe_x": 0.13, "shoe_z": 0.05, "shadow": (0.85, 0.5),
    "presets": {"@rest": (0.34, 0.66), "@hip": (0.24, 0.74), "@point": (0.7, 1.12), "@chop_up": (0.4, 1.78),
                "@chop_down": (0.52, 0.82), "@wide": (0.78, 1.36), "@folded": (-0.1, 0.98), "@shrug": (0.55, 1.08),
                "@chest": (0.16, 1.0), "@chin": (0.14, 1.34), "@brow": (0.3, 1.58)},
    "face_box": ((-150, 150), (-190, 170)),
}


SIT_DROP = 0.13


def _sideways(ctx, spec, seated):
    """Per-frame changes for the side_* facings only: the side-on coat, the near shoulder at his chest's middle, the far
    arm left out, legs side by side. For any other facing it changes nothing (and puts back what a side facing changed)."""
    name, drawn, place = ctx["name"], ctx["drawn"], ctx["place"]
    base_out = spec["shoulder_out"]
    base_legs = dict(spec["legs"]) if spec["legs"] else None
    kept = {"side": False}

    def arm_parts(side):
        return [f"{name}_{label}_{side}" for label in ("sleeve", "sleeve_ink", "cuff", "cuff_ink", "hand")]

    def before(state):
        direction = SIDE.get(state["facing"], 0)
        if not direction and not kept["side"]:
            return
        kept["side"] = bool(direction)
        ctx["torso"].data.materials[0] = drawn("franklin_coat_side" if direction else "franklin_coat")
        if place.get("true_coat"):  # opt-in: facing left, the coat is turned over too, so its front is in front
            layer = ctx["torso"].data.uv_layers[0]
            u0, u1 = (1.0, 0.0) if direction < 0 else (0.0, 1.0)
            for loop, uv in zip(layer.data, ((u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0))):
                loop.uv = uv
        spec["shoulder_out"] = 0.0 if direction else base_out
        if base_legs:
            spec["legs"].update({"top_x": 0.02, "foot_x": 0.045} if direction else
                                {"top_x": base_legs["top_x"], "foot_x": base_legs["foot_x"]})
        far = "left" if direction > 0 else "right"
        for side in ("left", "right"):
            shown = not direction or side != far or side in place.get("hands", {})
            for part in arm_parts(side):
                bpy.data.objects[part].hide_render = not shown

    def after(state):
        direction = SIDE.get(state["facing"], 0)
        if not direction or seated:
            return
        for i, mirror in enumerate((-1, 1)):
            shoe = bpy.data.objects[f"{name}_shoe{i}"]
            shoe.scale = (direction, 1, 1)
            shoe.location.x = 0.045 * mirror + 0.03 * direction

    return before, after


def build(textures, place):
    seated = bool(place.get("seated"))
    spec = {**FRANKLIN, "legs": dict(FRANKLIN["legs"])}
    if seated:
        spec = {**FRANKLIN, "hips": FRANKLIN["hips"] - SIT_DROP, "legs": None,
                "presets": {k: (x, z - SIT_DROP) for k, (x, z) in FRANKLIN["presets"].items()}}
    name = place["name"]

    def extras(ctx):
        if seated:
            for i in range(2):  # shoes belong to a standing man
                bpy.data.objects[f"{name}_shoe{i}"].hide_render = True
        return _sideways(ctx, spec, seated)

    return scholar.rig(textures, {**place}, spec, extras)
