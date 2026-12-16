"""Asset: oil_vessel, the two vessels of the oil-at-sea Shots, drawn big as cards that face the camera:

    "flask"  a small round glass flask of gold oil with a narrow neck, closed by a cork. The oil is a see-through
             gold mesh behind the glass; it pools at the low side as the flask tips and sloshes after a shake.
    "jar"    a stout terracotta olive-oil jar with two ear handles and a wide neck, closed by a rag stopper. Opaque.

Place settings (times in seconds from the start of the Shot; "keys" is one value or [[seconds, value], ...]):

    item     "flask" (default) or "jar"
    at       keys: [x, y, z], where the held spot is (the neck), or the name of an empty to ride on (e.g. "sea.hand",
             the leaning sailor's fist on ship_at_sea; with `offset` [x, y, z] from it). A hand that holds it goes
             to <name>.grip
    tilt     keys: degrees from upright toward screen right (90 lies flat, 150 is tipped over to pour). A hand
             that holds a tilted vessel takes "angle": -tilt
    cork     keys: "in" (default) or "out" (the mouth open)
    fill     keys 0..1: how full the flask's round body is with oil (default 0.6; the jar shows none)
    slosh    {"t": second it is shaken, "amp": radians (default 0.3), "freq": 7.0, "decay": 1.2}: the oil rocks
    stream   keys 0..1: the thin gold stream from the open mouth (needs cork "out"); with
    drop     {"at", "to_z", "width", "drop_size", "ring_size", "sideways"} as the cane's (the stream runs
             from the mouth and rings spread where it lands)
    bead     keys 0..1: a gold bead gathering at the rim
    plain    (opt-in) true: the open jar wears a painted olive sprig in place of the green label
    size     scale (default 1; the flask is 0.46 m tall, the jar 0.42 m, bold for the screen)
    cork_at  [x, y, z]: a loose cork drawn there, e.g. held in the other hand
    shadow   (opt-in) true: a soft contact shadow under the flask's foot, moving with it
    glint    (opt-in) keys: size of a white star that blinks on the glass (0 hides it)

It publishes empties: <name>.grip (the held spot on the neck), <name>.mouth, <name>.base (the middle of the
belly), <name>.left and <name>.right (the sides of the belly, for a second hand to touch).
"""

import math

import bpy  # noqa: F401  (the rig runs inside Blender)
import numpy as np
from mathutils import Matrix, Vector

import bamboo_cane as bc
import common as c
import teaspoon as ts

PER_METRE = 1000.0
SIZES = {"flask": (300, 460), "jar": (380, 420)}
GRIPS = {"flask": (150, 160), "jar": (190, 150)}
MOUTHS = {"flask": (150, 84), "jar": (190, 100)}
BASES = {"flask": (150, 330), "jar": (190, 280)}
SIDES = {"flask": 118, "jar": 150}
FLASK_BODY = (150, 330, 106)  # the round body's inside: centre x, y and radius, in card pixels
GOLD, GOLD_LIGHT = "f6c93a", "ffe790"


def _local(item, px, py):
    gx, gy = GRIPS[item]
    return ((px - gx) / PER_METRE, (gy - py) / PER_METRE)


def build(textures, place):
    name = place.get("name", "oil")
    item = place.get("item", "flask")
    materials = {}

    def drawn(file):
        if file not in materials:
            materials[file] = c.image_material(file, textures / f"{file}.png", flat=True)
        return materials[file]

    w, h = SIZES[item]
    root = c.empty(f"{name}_root")
    gx, gy = GRIPS[item]
    card = c.mesh_object(f"{name}_card", [(-gx / PER_METRE, 0, (gy - h) / PER_METRE), ((w - gx) / PER_METRE, 0, (gy - h) / PER_METRE),
                                          ((w - gx) / PER_METRE, 0, gy / PER_METRE), (-gx / PER_METRE, 0, gy / PER_METRE)],
                         [(0, 1, 2, 3)], drawn(f"oil_vessel_{item}_{'cork' if item == 'flask' else 'stopper'}"), root,
                         uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    card.visible_shadow = False
    marks = {label: c.empty(f"{name}.{label}") for label in ("grip", "mouth", "base", "left", "right")}
    oil = c.mesh_object(f"{name}_oil", [], [], c.flat_material(f"{name}_oil", GOLD), root)
    shine = c.mesh_object(f"{name}_oil_shine", [], [], c.flat_material(f"{name}_oil_shine", GOLD_LIGHT), root)
    if (place.get("drop") or {}).get("soft"):
        gold, outline = bc.oil_materials(name)
    else:
        gold = c.flat_material(f"{name}_stream", "f7d874")
        outline = c.flat_material(f"{name}_stream_ink", "b98a2e")
    stream = c.mesh_object(f"{name}_stream", [], [], gold)
    stream_ink = c.mesh_object(f"{name}_stream_ink", [], [], outline)
    drop = c.card(f"{name}_drop", 0.05, 0.075, drawn("bamboo_cane_drop"))
    bead = c.card(f"{name}_bead", 0.09, 0.09, drawn("bamboo_cane_glint"))
    ripples = [(c.mesh_object(f"{name}_ripple{k}", [], [], c.flat_material(f"{name}_ripple{k}", "f2f8fb")),
                c.mesh_object(f"{name}_ripple_ink{k}", [], [], c.flat_material(f"{name}_ripple_ink{k}", "8fb0c4")))
               for k in range(2)]
    loose = c.card(f"{name}_loose", 0.06, 0.08, drawn("oil_vessel_cork"))
    loose.hide_render = True
    contact = star = None
    if place.get("shadow"):
        soft = drawn("oil_vessel_shadow")
        soft.surface_render_method = "BLENDED"
        contact = c.card(f"{name}_contact", 0.3, 0.08, soft)
        contact.visible_shadow = False
    if place.get("glint") is not None:
        star = c.card(f"{name}_star", 0.09, 0.09, drawn("oil_vessel_glint"))
        star.visible_shadow = False
    for obj in (drop, bead, stream, stream_ink, *[o for pair in ripples for o in pair]):
        obj.visible_shadow = False

    cx, cy, r = FLASK_BODY
    angles = np.linspace(0, math.tau, 40, endpoint=False)
    body = [np.array(_local("flask", cx + r * math.cos(a), cy + r * math.sin(a))) for a in angles]
    body_area = math.pi * (r / PER_METRE) ** 2

    def animate(view):
        t, camera = view["t"], view["camera"]
        where = c.track(place.get("at", (0, 0, 0)), t)
        if isinstance(where, str):  # held at another asset's empty, e.g. "sea.hand"
            at = bpy.data.objects[where].location.copy() + Vector(place.get("offset", (0, -0.02, 0)))
        else:
            at = Vector(where)
        tilt_deg = c.track(place.get("tilt", 0.0), t)
        tilt = math.radians(tilt_deg)
        size = place.get("size", 1.0)
        yaw = math.atan2(camera.x - at.x, -(camera.y - at.y))
        turn = Matrix.Rotation(yaw, 3, "Z")
        root.matrix_world = Matrix.Translation(at) @ turn.to_4x4() @ Matrix.Rotation(tilt, 4, "Y") @ Matrix.Scale(size, 4)
        world = root.matrix_world
        cork_out = c.track(place.get("cork", "in"), t) == "out"
        card.data.materials[0] = drawn("oil_vessel_flask_open" if cork_out else "oil_vessel_flask_cork") if item == "flask" \
            else drawn(("oil_vessel_jar_plain" if place.get("plain") else "oil_vessel_jar_open") if cork_out
                       else "oil_vessel_jar_stopper")
        axis = turn @ Vector((math.sin(tilt), 0, math.cos(tilt)))
        mouth_local = _local(item, *MOUTHS[item])
        mouth_pos = world @ Vector((mouth_local[0], 0, mouth_local[1]))
        marks["grip"].location = at
        marks["mouth"].location = mouth_pos
        base_local = _local(item, *BASES[item])
        marks["base"].location = world @ Vector((base_local[0], 0, base_local[1]))
        for side, sign in (("left", -1), ("right", 1)):
            marks[side].location = world @ Vector((base_local[0] + sign * SIDES[item] / PER_METRE, 0, base_local[1] + 0.02))

        # The oil in the flask: the round body's part below a level that holds the wanted share.
        wanted = min(0.98, max(0.0, float(c.track(place.get("fill", 0.6), t)))) * body_area if item == "flask" else 0.0
        for part in (oil, shine):
            part.hide_render = wanted < 1e-6
        if wanted >= 1e-6:
            rock = 0.0
            spec = place.get("slosh")
            if spec and t >= spec["t"]:
                since = t - spec["t"]
                rock = spec.get("amp", 0.3) * math.exp(-spec.get("decay", 1.2) * since) * math.sin(spec.get("freq", 7.0) * since)
            lean = tilt + rock
            heights = [-p[0] * math.sin(lean) + p[1] * math.cos(lean) for p in body]
            low, high = min(heights), max(heights)
            for _ in range(28):
                mid = (low + high) / 2
                if ts._clip_area(body, mid, heights)[1] < wanted:
                    low = mid
                else:
                    high = mid
            outline_pts, _ = ts._clip_area(body, high, heights)
            if len(outline_pts) >= 3:
                centre = np.mean(outline_pts, axis=0)
                ts._fan(oil, outline_pts, centre, 0.003)
                gleam = [centre + np.array([-0.03 + 0.016 * math.cos(a), 0.012 + 0.006 * math.sin(a)]) for a in angles[::5]]
                ts._fan(shine, gleam, centre + np.array([-0.03, 0.012]), 0.0025)

        # The stream from the open mouth, with its drop and rings.
        amount = float(c.track(place.get("stream", 0.0), t))
        spec = place.get("drop")
        if spec and cork_out and amount > 0:
            bc._pour(spec, view, mouth_pos, amount, stream, stream_ink, drop, ripples)
        else:
            drop.hide_render = True
            for obj in (stream, stream_ink, *[o for pair in ripples for o in pair]):
                obj.hide_render = True
        size_b = float(c.track(place.get("bead", 0.0), t))
        bead.hide_render = size_b <= 0.02
        if not bead.hide_render:
            eye = mouth_pos - axis * 0.02
            yawd = math.atan2(camera.x - eye.x, -(camera.y - eye.y))
            bead.matrix_world = Matrix.Translation(eye) @ Matrix.Rotation(yawd, 4, "Z") @ Matrix.Scale(size_b * 0.6, 4)
        if contact is not None:  # the flask's foot is 276 card pixels below the held neck
            foot = at - Vector((0, 0, 0.274 * size))
            contact.matrix_world = Matrix.Translation(foot + turn @ Vector((0, 0.006, 0))) @ turn.to_4x4() \
                @ Matrix.Scale(size, 4)
        if star is not None:
            twinkle = float(c.track(place["glint"], t))
            star.hide_render = twinkle <= 0.02
            spot_local = _local(item, 92, 290)
            star.matrix_world = world @ Matrix.Translation((spot_local[0], -0.01, spot_local[1])) @ Matrix.Scale(max(twinkle, 0.02), 4)
        spot = place.get("cork_at")
        loose.hide_render = spot is None
        if spot is not None:
            eye = Vector(c.track(spot, t))
            yawd = math.atan2(camera.x - eye.x, -(camera.y - eye.y))
            loose.matrix_world = Matrix.Translation(eye) @ Matrix.Rotation(yawd, 4, "Z") @ Matrix.Rotation(0.4, 4, "Y") @ Matrix.Scale(size, 4)
        return None

    return animate
