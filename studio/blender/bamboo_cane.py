"""Asset: bamboo_cane, the Hero Object of the Franklin Story: a yellow-green bamboo walking cane, 1 m long,
with dark rings at each joint, an iron-shod foot and a hollow top joint closed by a cork.

Two views, chosen by `view`:

  "cane" (default)  the whole cane, a drawn card that always faces the camera, so that it reads from full
                    height down to a tiny figure far away. It can stand, tilt, lean, pour a gold oil stream
                    and let a gold drop fall.
  "cutaway"         the top joint cut open along its length, lying across the frame with its cork at the
                    right: pale bamboo wall, hollow chamber, oil that sloshes, the cork that twists out, and
                    a gold bead gathering at the rim.

Place settings, "cane" view (times in seconds from the start of the Shot; "keys" is one value or
[[seconds, value], ...]):

    tip         keys: [x, y, z], where the foot stands. Leave z at the ground height: the cane is never left
                hovering. OR
    at          keys: [x, y, z], where the stick is held, `hold` metres up from its foot (default 0.8)
    tilt        keys: degrees from upright toward screen right (90 lies flat, 180 is upside down)
    cork        keys: "in" (default) or "out"
    stream      keys 0..1: the gold oil stream that runs from the open top and falls (needs cork "out")
    drop        {"at": second the first drop leaves the mouth, "to_z": height of the water it falls to
                (default 0), "width" of the stream (0.011 m), "drop_size" and "ring_size" (1 each; 0 draws no rings), "soft": true for the translucent tapering
                thread with soft rings, and "bend": metres the lower end of that thread is blown to screen right}; the stream's head follows it
                down, and rings spread over the water where it lands
    bead        keys 0..1: a gold bead at the top rim
    bead_style  "gold": the bead is a round drop of gold oil standing on the open mouth, not a sparkle
    cork_hide_in  true: the loose cork of cork_at is drawn only once the cork is "out"
    handle      size (1): a walking cane's head on the top: silver collar, big cork knob, cord and tassel
    lie         {"foot": [x, y, z], "top": [x, y, z]}: the whole cane lies flat on a surface, with a contact shadow
    dim         (default 1) darkens the stick, e.g. 0.45 for a dark brown cane against bark
    scale       (default 1) a shorter cane, e.g. 0.7, for a close crop; hold is metres of the full cane and scales with it
    girth       how much fatter the cane is drawn than life (default 1), to make the open mouth read
    spill       opt-in keys 0..1: the open top, on which the cork tips over and stays seated on the rim, then oil
                wells out of the dark hollow as a see-through dome and runs down to the first ring (cork is ignored);
                spill_wide (1) widens the top
    cork_at     [x, y, z] (and cork_size): where the cork that came out lies or is held, drawn there; keys fly it
    cork_spin   degrees per second the loose cork turns in the picture (default 0)

It publishes empties other assets can hold on to: <name>.grip (where a hand closes on it, `hold` metres from
the foot), <name>.tip (the foot), <name>.mouth (the top), <name>.joint (the middle of the top joint), <name>.knock and <name>.knock2 (two spots low on the stick, to tap from). A hand
holding a tilted cane takes "angle": -tilt.

Place settings, "cutaway" view:

    at          [x, y, z] the middle of the joint (default [0, 0, 0]); the camera looks along +y
    tilt        keys: degrees, right end up
    fill        how full of oil the chamber is, 0..1 (default 0.9)
    slosh       {"t": second the cane is tipped, "amp": radians (default 0.22), "freq": 7.0}
    cork        keys 0..1: how far the cork has twisted out
    bead        keys 0..1: the gold bead at the mouth
    size        scale (default 1; drawn at half of it)
    fat         how much taller the chamber and wall are drawn than life (default 1), for a clear diagram
    backdrop    "room" (default: window, table) or "none", to stand the joint in front of another set
    open        true: no cork in the mouth; the mouth is drawn open, a dark hollow in a gold rim
    stalk       how much stalk shows left of the joint (default 0.2; 0 draws none, the joint ends in its closed node)
    reach       with tube: how much longer the tube runs to the left of the usual joint (default 0)
    tube        true (with open): the joint is drawn as a solid bamboo tube, not cut open: dark node rings along its
                length and an open mouth that is a dark hollow in a bamboo rim; no oil inside (the oil only pours)
    pour        {"at", "to_z", "width", "drop_size", "ring_size", "sideways"} as the cane's "drop": the oil runs from
                the open mouth in a stream, with a drop and rings where it lands; "stream" keys 0..1 as the cane's
    cork_at     [x, y, z] (and cork_size): a loose cork drawn there, e.g. held in a hand
"""

import math
import random

import bpy
from mathutils import Matrix, Vector

import common as c
import scholar
import water_surface_cutaway as ws

LENGTH = 1.0
CARD_W = LENGTH * 180 / 3000
MOUTH_AT, JOINT_AT, GRIP_AT = 0.985, 0.84, 0.80
G = 9.8

# Cutaway sizes, in metres: the chamber's half height, the wall's thickness, the joint's length.
RAD, WALL, LONG = 0.075, 0.022, 0.34
BAMBOO, SHADE, LIGHT = "c8ce5a", "94a03a", "eef08e"
INK, RING = "140f12", "54381a"
HOLLOW, OIL, OIL_LIGHT = "f6ecc2", "f3c650", "ffec9c"
CORK, CORK_DARK = "d2a468", "966a3e"


def _setup(obj, mat=None):
    obj.visible_shadow = False
    return obj


def _fill(obj, points, faces):
    mats = list(obj.data.materials)
    obj.data.clear_geometry()
    obj.data.from_pydata(points, [], faces)
    if not obj.data.materials:
        for mat in mats:
            obj.data.materials.append(mat)
    obj.data.update()


def _grow(poly, width):
    """The polygon pushed out by `width` all round, for an ink line behind it."""
    count, out = len(poly), []
    for i, (x, y) in enumerate(poly):
        px, py = poly[i - 1]
        nx, ny = poly[(i + 1) % count]
        a, b = (x - px, y - py), (nx - x, ny - y)
        la, lb = math.hypot(*a) or 1.0, math.hypot(*b) or 1.0
        na, nb = (a[1] / la, -a[0] / la), (b[1] / lb, -b[0] / lb)
        mx, my = na[0] + nb[0], na[1] + nb[1]
        lm = math.hypot(mx, my) or 1.0
        out.append((x + mx / lm * width * 1.1, y + my / lm * width * 1.1))
    return out


def _signed_area(poly):
    return sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1])) / 2


def _outward(poly, width):
    return _grow(poly if _signed_area(poly) > 0 else poly[::-1], width)


def _rect(u0, v0, u1, v1, r=0.0, steps=5):
    if r <= 0:
        return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    out = []
    for (cx, cy, a0) in ((u1 - r, v0 + r, -90), (u1 - r, v1 - r, 0), (u0 + r, v1 - r, 90), (u0 + r, v0 + r, 180)):
        for k in range(steps + 1):
            a = math.radians(a0 + 90 * k / steps)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def _circle(cx, cy, rx, ry, count=24):
    return [(cx + rx * math.cos(i * math.tau / count), cy + ry * math.sin(i * math.tau / count)) for i in range(count)]


_SOFT = []


def soft_ring_material():
    """The ring where a drop lands, as a thin translucent line (no ink edge): used when a drop says "soft": true."""
    if not _SOFT:
        _SOFT.append(ws.glass_material("soft_ripple", 0.32, "f6f8f4"))
    return _SOFT[0]


def oil_thread(stream, stream_ink, path, width, t, camera, right, bend=0.0):
    """The shared look of a pour: a translucent pale-gold thread that is thickest at the mouth, tapers as it falls,
    wavers sideways a little and ends in a fine point; a fainter wider edge round it, no hard outline and no stick."""
    n = len(path)
    radii, wavy = [], []
    for i, p in enumerate(path):
        u = i / max(1, n - 1)
        taper = 0.75 * (1 - u) ** 0.8 + 0.12
        radii.append(width * taper * (0.6 + 0.4 * math.sin(math.pi * min(1.0, u * 1.2 + 0.1))) if i < n - 1 else width * 0.1)
        wavy.append(p + right * (width * 1.1 * u * math.sin(8.0 * u - 7.0 * t) + bend * u * u))
    wnx = right
    scholar._ribbon(stream, wavy, radii, wnx, Vector((0, 0, 1)))
    scholar._ribbon(stream_ink, wavy, [r * 1.9 + 0.0012 for r in radii], wnx, Vector((0, 0, 1)))
    stream.hide_render = stream_ink.hide_render = False


def oil_materials(name):
    """Translucent gold for the thread and its faint halo."""
    return (ws.glass_material(f"{name}_oil", 0.78, "f6d672"), ws.glass_material(f"{name}_oil_halo", 0.22, "e8b94a"))


def turn_toward(camera, point):
    return (camera - point).normalized()


def build(textures, place):
    if place.get("view", "cane") == "cutaway":
        return _cutaway(textures, place)
    return _cane(textures, place)


# ---- the whole cane ------------------------------------------------------------------------------------

def _cane(textures, place):
    name = place.get("name", "cane")
    materials = {}

    def drawn(file):
        if file not in materials:
            materials[file] = c.image_material(file, textures / f"{file}.png", flat=True,
                                                 strength=float(place.get("dim", 1.0)) if "stick" in file else 1.0)
        return materials[file]

    root = c.empty(f"{name}_root")
    scale = float(place.get("scale", 1.0))  # a shorter cane, for a crop where a whole metre of stick would not fit
    stick = c.card(f"{name}_stick", CARD_W * place.get("girth", 1.0), LENGTH * scale, drawn("bamboo_cane_stick_cork"), root,
                   (0, 0, LENGTH * scale / 2))
    stick.visible_shadow = False
    grip, tip, mouth, joint, knock, knock2 = (c.empty(f"{name}.{label}") for label in ("grip", "tip", "mouth", "joint", "knock", "knock2"))
    drop = c.card(f"{name}_drop", 0.05, 0.075, drawn("bamboo_cane_drop"))
    gold_bead = place.get("bead_style") == "gold"
    bead = c.card(f"{name}_bead", 0.09, 0.09, drawn("bamboo_cane_goldbead" if gold_bead else "bamboo_cane_glint"))  # a soft sparkle, not a teardrop
    knob = None
    if place.get("handle"):  # opt-in: a walking cane's head: a silver collar, a big cork and a cord with a tassel
        knob = c.card(f"{name}_handle", 0.16, 0.32, drawn("bamboo_cane_handle"))
        knob.visible_shadow = False
    loose_ink = c.card(f"{name}_loose_ink", 0.001, 0.001, c.flat_material(f"{name}_loose_ink", INK))
    loose = c.card(f"{name}_loose", 0.05, 0.0667, drawn("bamboo_cane_cork"))
    for obj in (loose_ink, loose):
        obj.hide_render = True
    if (place.get("drop") or {}).get("soft"):
        gold, outline = oil_materials(name)  # a translucent pale-gold thread with a faint halo
    else:
        gold = c.flat_material(f"{name}_oil", "f7d874")  # a thin pale-gold stream with a thin darker edge
        outline = c.flat_material(f"{name}_oil_ink", "b98a2e")
    stream = c.mesh_object(f"{name}_stream", [], [], gold)
    stream_ink = c.mesh_object(f"{name}_stream_ink", [], [], outline)
    ripples = [(c.mesh_object(f"{name}_ripple{k}", [], [], c.flat_material(f"{name}_ripple{k}", "f2f8fb")),
                c.mesh_object(f"{name}_ripple_ink{k}", [], [], c.flat_material(f"{name}_ripple_ink{k}", "8fb0c4")))
               for k in range(2)]
    for obj in (drop, bead, stream, stream_ink, *[o for pair in ripples for o in pair]):
        obj.visible_shadow = False
    hold = place.get("hold", GRIP_AT) * scale
    if "lie" in place:
        return _lying(place, root, stick, drawn)
    spill = None
    if "spill" in place:
        spill = c.card(f"{name}_spill", 0.16, 0.384, drawn("bamboo_cane_spill_00"), None)
        spill.visible_shadow = False
    glint = None
    if "glint" in place:
        glint = c.card(f"{name}_glint", 0.09, 0.09, drawn("bamboo_cane_glint"))
        glint.visible_shadow = False

    def animate(view):
        t, camera = view["t"], view["camera"]
        tilt = math.radians(c.track(place.get("tilt", 0.0), t))
        axis_local = Vector((math.sin(tilt), 0.0, math.cos(tilt)))
        reference = Vector(c.track(place["tip"] if "tip" in place else place["at"], t))
        toward = camera - reference
        yaw = math.atan2(toward.x, -toward.y)
        turn = Matrix.Rotation(yaw, 3, "Z")
        axis = turn @ axis_local
        foot_pos = reference if "tip" in place else reference - axis * hold
        root.matrix_world = Matrix.Translation(foot_pos) @ turn.to_4x4() @ Matrix.Rotation(tilt, 4, "Y")
        stick.data.materials[0] = drawn(f"bamboo_cane_stick_{'open' if spill is not None or c.track(place.get('cork', 'in'), t) == 'out' else 'cork'}")
        tip.location = foot_pos
        grip.location = foot_pos + axis * hold
        mouth_pos = foot_pos + axis * MOUTH_AT * scale
        mouth.location = mouth_pos
        joint.location = foot_pos + axis * JOINT_AT * scale
        knock.location = foot_pos + axis * 0.52 * scale
        knock2.location = foot_pos + axis * 0.62 * scale
        right = turn @ Vector((1, 0, 0))

        # The oil: a drop that falls from the mouth, with a stream running after it.
        spec = place.get("drop")
        stream_amount = c.track(place.get("stream", 0.0), t)
        drop.hide_render = True
        for obj in (stream, stream_ink, *[o for pair in ripples for o in pair]):
            obj.hide_render = True
        if spec is not None and stream_amount > 0:
            water = spec.get("to_z", 0.0)
            height = mouth_pos.z - water
            flight = math.sqrt(2 * max(height, 0.05) / G)
            fall = t - spec["at"]
            sideways = right * spec.get("sideways", 0.45) * (1 if axis.dot(right) >= 0 else -1) * (1 if abs(tilt) > 0.2 else 0.0)

            goal = spec.get("to")  # opt-in: the pour is aimed at this point (to land farther off than it would fall)

            def along(tau):
                if goal:
                    u = tau / flight
                    return Vector((mouth_pos.x + (goal[0] - mouth_pos.x) * u, mouth_pos.y + (goal[1] - mouth_pos.y) * u,
                                   mouth_pos.z - 0.5 * G * tau * tau))
                return mouth_pos + sideways * tau + Vector((0, 0, -0.5 * G * tau * tau))

            if 0 <= fall < flight:
                drop.hide_render = False
                eye = along(fall)
                yawd = math.atan2(camera.x - eye.x, -(camera.y - eye.y))
                drop.matrix_world = (Matrix.Translation(eye) @ Matrix.Rotation(yawd, 4, "Z")
                                     @ Matrix.Scale(spec.get("drop_size", 1.0), 4))
            head = min(max(fall - 0.07, 0.0), flight)
            if head > 0.01:
                path = [along(head * i / 22) for i in range(23)]
                if spec.get("soft"):
                    oil_thread(stream, stream_ink, path, spec.get("width", 0.011) * stream_amount, t, camera, right, spec.get("bend", 0.0))
                else:
                    nx, nz = right, Vector((0, 0, 1))
                    width = spec.get("width", 0.011) * stream_amount
                    radii = [width * (1 - 0.55 * i / 22) for i in range(23)]
                    scholar._ribbon(stream, path, radii, nx, nz)
                    behind = [p + Vector((camera - p)).normalized() * -0.004 for p in path]
                    scholar._ribbon(stream_ink, behind, [r + 0.0018 for r in radii], nx, nz)
                    stream.hide_render = stream_ink.hide_render = False
            if fall > flight and spec.get("ring_size", 1.0) > 0:
                # Where the stream lands: rings spread out over the water, one after the other.
                land = along(flight)
                land.z = water + 0.004
                for k, (fill, edge) in enumerate(ripples):
                    since = fall - flight - 0.22 * k
                    if since <= 0:
                        continue
                    radius = (0.05 + 0.26 * (1 - math.exp(-2.0 * since))) * spec.get("ring_size", 1.0)
                    thick = 0.005 * spec.get("ring_size", 1.0)
                    for obj, grow in (((fill, thick * 0.7),) if spec.get("soft") else ((edge, thick + 0.002), (fill, thick))):
                        if spec.get("soft"):
                            fill.data.materials[0] = soft_ring_material()
                        count = 40
                        verts, faces = [], []
                        for i in range(count):
                            a = i * math.tau / count
                            for r in (radius - grow, radius + grow):
                                verts.append(land + Vector((r * math.cos(a), r * math.sin(a), 0.0 if obj is fill else -0.002)))
                        for i in range(count):
                            j = (i + 1) % count
                            faces.append((2 * i, 2 * i + 1, 2 * j + 1, 2 * j))
                        _fill(obj, verts, faces)
                        obj.hide_render = False
        if glint is not None:  # opt-in: a sparkle that blinks on the cork
            top = foot_pos + axis * LENGTH * scale
            since = t - float(place["glint"])
            grow = max(0.0, math.sin(min(1.0, max(0.0, since / 0.7)) * math.pi)) * 3.0
            glint.hide_render = grow < 0.05
            glint.matrix_world = (Matrix.Translation(top + turn_toward(camera, top) * 0.05) @ Matrix.Rotation(yaw, 4, "Z")
                                  @ Matrix.Rotation(since * 1.5, 4, "Y") @ Matrix.Scale(grow, 4))
        if knob is not None:
            top = foot_pos + axis * LENGTH * scale
            wide = float(place["handle"])
            face_yaw = math.atan2(camera.x - top.x, -(camera.y - top.y))
            knob.matrix_world = (Matrix.Translation(top + turn_toward(camera, top) * 0.02) @ Matrix.Rotation(face_yaw, 4, "Z")
                                 @ Matrix.Rotation(tilt, 4, "Y") @ Matrix.Scale(wide, 4) @ Matrix.Translation((0, 0, -0.04)))
        spot = place.get("cork_at")
        if spot is not None and not (place.get("cork_hide_in") and c.track(place.get("cork", "in"), t) == "in"):
            # The cork that came out of the top, lying or held where the Shot says.
            eye = Vector(c.track(spot, t))
            yawd = math.atan2(camera.x - eye.x, -(camera.y - eye.y))
            for k, obj in enumerate((loose_ink, loose)):
                obj.hide_render = False
                obj.matrix_world = (Matrix.Translation(eye + Vector((0, 0, 0.02)) + turn_toward(camera, eye) * (0.01 * k))
                                    @ Matrix.Rotation(yawd, 4, "Z") @ Matrix.Rotation(0.4 + math.radians(place.get("cork_spin", 0.0)) * t, 4, "Y")
                                    @ Matrix.Scale(place.get("cork_size", 1.0), 4))
        if spill is not None:
            top = foot_pos + axis * 0.968 * scale
            face_yaw = math.atan2(camera.x - top.x, -(camera.y - top.y))
            stage = round(24 * min(1.0, max(0.0, c.track(place["spill"], t))))
            spill.data.materials[0] = drawn(f"bamboo_cane_spill_{stage:02d}")
            spill.matrix_world = (Matrix.Translation(top + turn_toward(camera, top) * 0.012) @ Matrix.Rotation(face_yaw, 4, "Z")
                                  @ Matrix.Rotation(tilt, 4, "Y") @ Matrix.Diagonal((place.get("girth", 1.0) / 1.3 * place.get("spill_wide", 1.0), 1, scale, 1))
                                  @ Matrix.Translation((0, 0, -0.112)))
        size = c.track(place.get("bead", 0.0), t)
        bead.hide_render = size <= 0.02
        if not bead.hide_render:
            eye = mouth_pos + axis * 0.008 * size + turn_toward(camera, mouth_pos) * 0.03 if gold_bead else mouth_pos - axis * 0.03
            yawd = math.atan2(camera.x - eye.x, -(camera.y - eye.y))
            bead.matrix_world = (Matrix.Translation(eye + Vector((0, 0, 0))) @ Matrix.Rotation(yawd, 4, "Z")
                                 @ Matrix.Scale(size * 0.7, 4))
        return None

    return animate


def _lying(place, root, stick, drawn):
    """opt-in "lie": {"foot": [x, y, z], "top": [x, y, z]}: the whole cane lies flat on a surface from foot to top, with
    a soft dark line of contact shadow along it. It does nothing else."""
    foot, top = Vector(place["lie"]["foot"]), Vector(place["lie"]["top"])
    axis = top - foot
    length = axis.length
    axis.normalize()
    across = axis.cross(Vector((0, 0, 1))).normalized()
    half = CARD_W * place.get("girth", 1.0) / 2
    stick.parent = None
    stick.matrix_world = Matrix.Identity(4)
    stick.data.materials[0] = drawn("bamboo_cane_stick_cork")
    for vertex, (u, v) in zip(stick.data.vertices, ((-1, 0), (1, 0), (1, 1), (-1, 1))):
        vertex.co = foot + across * (u * half) + axis * (v * length)
    stick.data.update()
    shade = c.flat_material(f"{stick.name}_shade", "1c100c")
    under = Vector((0.012, -0.016, -0.0015))
    ends = (foot + axis * 0.02 * length, foot + axis * 0.99 * length)
    corners = [ends[0] - across * half * 0.62, ends[0] + across * half * 0.62, ends[1] + across * half * 0.62,
               ends[1] - across * half * 0.62]
    c.mesh_object(f"{stick.name}_contact", [p + under for p in corners], [(0, 1, 2, 3)], shade).visible_shadow = False

    def animate(view):
        return None

    return animate


# ---- the top joint cut open ----------------------------------------------------------------------------

def _cutaway(textures, place):
    name = place.get("name", "joint")
    # Drawn at half the size the setting says (long-standing: s05 was tuned with this).
    size = float(place.get("size", 1.0)) * 0.5
    fat = float(place.get("fat", 1.0))
    rad, thick = RAD * fat, WALL * fat
    centre = Vector(place.get("at", (0, 0, 0)))
    layers = []

    def part(label, colour):
        obj = c.mesh_object(f"{name}_{label}", [], [], c.flat_material(f"{name}_{label}", colour))
        obj.visible_shadow = False
        layers.append(obj)
        return obj

    # Back to front: each part sits a little nearer the camera (smaller y) than the one before it.
    # The stalk carries on to the left of the joint, with a second ring, and breaks off in a jagged cut.
    ink_stub, stub, stub_dark = part("ink_stub", INK), part("stub", BAMBOO), part("stub_dark", SHADE)
    ink_ring2, ring2 = part("ink_ring2", INK), part("ring2", RING)
    ink_body, wall, wall_dark, wall_light = part("ink_body", INK), part("wall", BAMBOO), part("wall_dark", SHADE), \
        part("wall_light", LIGHT)
    ink_hollow, hollow = part("ink_hollow", INK), part("hollow", HOLLOW)
    ink_oil, oil, oil_shine = part("ink_oil", INK), part("oil", OIL), part("oil_shine", OIL_LIGHT)
    ink_node, node = part("ink_node", INK), part("node", RING)
    ink_cork, cork = part("ink_cork", INK), part("cork", CORK)
    cork_marks = [part(f"cork_mark_{i}", CORK_DARK) for i in range(3)]
    ink_bead, bead = part("ink_bead", INK), part("bead", OIL)
    bead_shine = part("bead_shine", OIL_LIGHT)
    half = LONG / 2
    is_open = bool(place.get("open", False))
    tube = bool(place.get("tube", False)) and is_open
    ink_rim, rim = part("ink_rim", INK), part("rim", "dfe27a" if tube else OIL)
    ink_mouth, mouth_dark = part("ink_mouth", INK), part("mouth_dark", "3a2410")
    materials = {}

    def drawn(file):
        if file not in materials:
            materials[file] = c.image_material(file, textures / f"{file}.png", flat=True)
        return materials[file]

    pour = place.get("pour")
    if pour is not None:
        stream = c.mesh_object(f"{name}_stream", [], [], c.flat_material(f"{name}_oil", OIL))
        stream_ink = c.mesh_object(f"{name}_stream_ink", [], [], c.flat_material(f"{name}_oil_ink", INK))
        drop = c.card(f"{name}_drop", 0.05, 0.075, drawn("bamboo_cane_drop"))
        ripples = [(c.mesh_object(f"{name}_ripple{k}", [], [], c.flat_material(f"{name}_ripple{k}", "f2f8fb")),
                    c.mesh_object(f"{name}_ripple_ink{k}", [], [], c.flat_material(f"{name}_ripple_ink{k}", "8fb0c4")))
                   for k in range(2)]
        for obj in (drop, stream, stream_ink, *[o for pair in ripples for o in pair]):
            obj.visible_shadow = False
    loose = None
    if place.get("cork_at") is not None:
        loose = c.card(f"{name}_loose", 0.05, 0.0667, drawn("bamboo_cane_cork"))
        loose.visible_shadow = False
    bands = [(part(f"band_ink{i}", INK), part(f"band{i}", RING)) for i in range(4)] if tube else []
    fibre = part("fibre", "a2ae44")
    fibre_stub = part("fibre_stub", "a2ae44")
    rng = random.Random(5)
    # Fine fibres along the wall, as (start, length, where across the wall strip, which strip).
    fibres = [(rng.uniform(-half + 0.02, half - 0.06), rng.uniform(0.04, 0.12), rng.random(), rng.choice((0, 1)))
              for _ in range(46)]
    # Behind: the joint lies on a wooden table in front of a window. Through the window: sky and clouds, three
    # ridges of fells, the lake and a bank with trees, all inked. The Shot's shallow depth of field blurs it.
    layer_count = [0]
    brng = random.Random(9)

    def flat(label, poly, colour, ink=None, width=0.006):
        if place.get("backdrop", "room") == "none":
            return None
        if ink:
            flat(label + "_ink", _outward(poly, width), ink)
        layer_count[0] += 1
        obj = c.mesh_object(f"{name}_{label}", [(x, 0, z) for x, z in poly], [tuple(range(len(poly)))],
                            c.flat_material(f"{name}_{label}", colour))
        obj.visible_shadow = False
        obj.location = centre + Vector((0, place.get("far", 0.9) - 0.0015 * layer_count[0], 0))
        return obj

    def ridge(base, high, seed, left=-0.9, right=0.9, step=0.05):
        r = random.Random(seed)
        top, z = [], base + high * 0.5
        x = left
        while x <= right:
            z = max(base + high * 0.15, min(base + high, z + r.uniform(-0.45, 0.45) * high * 0.5))
            top.append((x, z))
            x += step
        return top + [(right, base - 0.3), (left, base - 0.3)]

    WX0, WX1, WZ0, WZ1 = -0.5, 0.5, -0.1, 0.95
    flat("sky", _rect(WX0, WZ0, WX1, WZ1), "a8c9de")
    flat("sky_low", _rect(WX0, WZ0, WX1, 0.35), "cfe2e8")
    for k, (x, z, w) in enumerate(((-0.28, 0.72, 0.1), (0.2, 0.8, 0.12), (0.02, 0.6, 0.07))):
        parts = [(x + dx * w, z + dz * w, w * r) for dx, dz, r in ((-1, 0, 0.7), (0, 0.3, 1.0), (1, 0, 0.75), (0.4, -0.2, 0.7))]
        shape = [(cx + r * math.cos(i * math.tau / 20), cz + r * 0.7 * math.sin(i * math.tau / 20)) for cx, cz, r in parts
                 for i in range(20)]
        flat(f"cloud{k}", _circle(x, z, w * 1.6, w * 0.7, 28), "f4f8fa", "9fb4c4", 0.005)
    for k, (base, high, colour) in enumerate(((0.3, 0.30, "7d95b4"), (0.2, 0.26, "5f8a9a"), (0.12, 0.2, "4c7a58"))):
        flat(f"fell{k}", ridge(base, high, 20 + k), colour, "21303a", 0.006)
    flat("lake", _rect(WX0, WZ0, WX1, 0.16), "6f98ae")
    for k, (x, z, w) in enumerate(((-0.3, 0.1, 0.18), (0.1, 0.04, 0.24), (0.32, 0.12, 0.14), (-0.1, 0.0, 0.2))):
        flat(f"glint{k}", _rect(x - w / 2, z - 0.006, x + w / 2, z + 0.006, 0.005), "b9d3de")
    flat("bank", [(WX0, WZ0), (WX1, WZ0), (WX1, 0.0), (0.3, 0.04), (0.0, 0.0), (-0.25, 0.05), (WX0, 0.1)], "3e6b40", "1d2f20")
    for k, (x, z, tree) in enumerate(((-0.4, 0.08, 1.0), (-0.28, 0.06, 0.75), (0.38, 0.05, 0.9), (0.46, 0.0, 0.7), (0.15, 0.03, 0.5))):
        flat(f"trunk{k}", _rect(x - 0.012 * tree, z - 0.06 * tree, x + 0.012 * tree, z + 0.07 * tree), "4a3320", "1d1410", 0.004)
        for j, (dx, dz, r) in enumerate(((0, 0.15, 0.07), (-0.05, 0.1, 0.055), (0.05, 0.11, 0.055))):
            flat(f"crown{k}_{j}", _circle(x + dx * tree, z + dz * tree, r * tree, r * tree, 20), ("3f7a45", "356a3c", "4a8a4c")[j],
                 "1d2f20", 0.004)
    # The window frame and the wall around it.
    plaster = "dcc9a3"
    flat("wall_l", _rect(-3, -3, WX0, 3), plaster)
    flat("wall_r", _rect(WX1, -3, 3, 3), plaster)
    flat("wall_t", _rect(WX0, WZ1, WX1, 3), plaster)
    wood, wood_dark = "7a4e2c", "2e1c10"
    for k, (rect) in enumerate(((WX0 - 0.05, WZ0 - 0.05, WX1 + 0.05, WZ0 + 0.03), (WX0 - 0.05, WZ1 - 0.03, WX1 + 0.05, WZ1 + 0.05),
                                (WX0 - 0.05, WZ0 - 0.05, WX0 + 0.03, WZ1 + 0.05), (WX1 - 0.03, WZ0 - 0.05, WX1 + 0.05, WZ1 + 0.05),
                                (-0.012, WZ0, 0.012, WZ1), (WX0, 0.42, WX1, 0.44))):
        flat(f"frame{k}", _rect(*rect, 0.004), wood, wood_dark, 0.005)
    # The table: a top seen in perspective, its planks fanning toward the window, with a lit edge and the
    # joint's soft shadow on it.
    flat("table", [(-3, -3), (3, -3), (3, WZ0 - 0.04), (-3, WZ0 - 0.04)], "93612f", wood_dark, 0.006)
    for k in range(9):
        x = -1.2 + 0.3 * k
        flat(f"plank{k}", [(x * 0.35 - 0.004, WZ0 - 0.045), (x * 0.35 + 0.004, WZ0 - 0.045), (x * 2.6 + 0.008, -3), (x * 2.6 - 0.008, -3)],
             "5e3a1c")
    for k in range(14):
        x0 = brng.uniform(-1.2, 1.0)
        z0 = brng.uniform(-1.0, WZ0 - 0.1)
        grain = [(x0 + i * 0.05, z0 + 0.012 * math.sin(i * 0.9 + k)) for i in range(7)]
        flat(f"grain{k}", [(x, z + 0.0025) for x, z in grain] + [(x, z - 0.0025) for x, z in grain[::-1]], "b07a40")
    flat("rim", _rect(-3, WZ0 - 0.06, 3, WZ0 - 0.035, 0.008), "f0cb8e")
    flat("shade", _circle(0.0, -0.3, 0.42, 0.07, 30), "6f4521")

    def animate(view):
        t = view["t"]
        theta = math.radians(c.track(place.get("tilt", 0.0), t))
        cs, sn = math.cos(theta), math.sin(theta)
        twist = c.track(place.get("cork", 0.0), t)
        bead_size = c.track(place.get("bead", 0.0), t)
        camera = view["camera"]
        yaw = math.atan2(camera.x - centre.x, -(camera.y - centre.y))
        turn = Matrix.Rotation(yaw, 3, "Z")

        def world(u, v, depth):
            x, z = (u * cs - v * sn) * size, (u * sn + v * cs) * size
            return centre + turn @ Vector((x, -depth * 0.0008, z))

        def set_poly(obj, poly, order):
            _fill(obj, [world(u, v, order) for u, v in poly], [tuple(range(len(poly)))])

        order = iter(range(1, 60))

        def draw(obj, poly, grow=None):
            if grow is not None:
                set_poly(grow, _outward(poly, 0.0055), next(order))
            set_poly(obj, poly, next(order))

        out = twist * 0.036
        end = half - 0.045  # the chamber stops where the cork starts
        if is_open:
            end = half - 0.012
        # The stalk to the left: a stretch of bamboo with its own ring, cut off in a zigzag.
        cut = -half - float(place.get("stalk", 0.2))
        quads, quads_stub = [], []
        for u0, length, across, strip in fibres:
            v = (rad + thick * (0.15 + 0.6 * across)) * (1 if strip else -1)
            target = quads if u0 > -half + 0.03 else quads_stub
            target.append(_rect(u0, v - 0.0012, u0 + length, v + 0.0012))
        for k in range(10):
            u0 = cut + 0.03 + k * 0.014
            v = (rad + thick * (0.2 + 0.5 * ((k * 37) % 10) / 10)) * (1 if k % 2 else -1)
            quads_stub.append(_rect(u0, v - 0.0012, u0 + 0.05, v + 0.0012))
        zig = [(cut + (0.012 if k % 2 else -0.004), -rad - thick + (2 * (rad + thick)) * k / 8) for k in range(9)]
        stalk = [(-half, -rad - thick * 0.9), (-half, rad + thick * 0.9)] + zig[::-1]
        if float(place.get("stalk", 0.2)) > 0:
            draw(stub, stalk, ink_stub)
            draw(stub_dark, _rect(cut + 0.016, -rad - thick * 0.9 + 0.002, -half, -rad - thick * 0.3, 0.003))
            if quads_stub:
                d = next(order)
                _fill(fibre_stub, [world(u, v, d) for q in quads_stub for u, v in q],
                      [tuple(range(4 * i, 4 * i + 4)) for i in range(len(quads_stub))])
            r2 = -half - 0.1
            draw(ring2, _rect(r2 - 0.022, -rad - thick - 0.012, r2 + 0.022, rad + thick + 0.012, 0.012), ink_ring2)
        # Outer wall with its light and dark strips, then the hollow chamber inside it.
        left = -half - (float(place.get("reach", 0.0)) if tube else 0.0)
        draw(wall, _rect(left, -rad - thick, half + 0.004, rad + thick, 0.014), ink_body)
        draw(wall_dark, _rect(left + 0.01, -rad - thick + 0.002, half, -rad - thick * 0.45, 0.004))
        draw(wall_light, _rect(left + 0.01, rad + thick * 0.35, half, rad + thick - 0.003, 0.004))
        d = next(order)
        _fill(fibre, [world(u, v, d) for q in quads for u, v in q],
              [tuple(range(4 * i, 4 * i + 4)) for i in range(len(quads))])
        if tube:
            # A solid tube: dark node rings across the wall along its length instead of a chamber.
            for k, (ink_band, band) in enumerate(bands):
                u = left + 0.09 + 0.085 * k
                draw(band, _rect(u - 0.011, -rad - thick - 0.01, u + 0.011, rad + thick + 0.01, 0.008), ink_band)
        else:
            draw(hollow, _rect(-half + 0.016, -rad, end + 0.012, rad, 0.012), ink_hollow)

        # The oil lies level in the world while the joint tips, and sloshes after it is tipped.
        slosh = place.get("slosh", {})
        since = t - slosh.get("t", 1e9)
        decay = math.exp(-since * 1.6) if since >= 0 else 0.0
        phi = slosh.get("amp", 0.22) * decay * math.sin(slosh.get("freq", 7.0) * since) if since >= 0 else 0.0
        m = math.tan(phi)
        level = (place.get("fill", 0.9) - 0.5) * 2 * rad
        top = []
        u0, u1 = -half + 0.016, end + 0.012
        count = 36
        for i in range(count + 1):
            u = u0 + (u1 - u0) * i / count
            v = (level + u * (m * cs - sn)) / (cs + m * sn)
            v += 0.006 * decay * math.sin(26 * u + 9 * since) if since >= 0 else 0.0
            top.append((u, max(-rad, min(rad, v))))
        poly = top + [(u1, -rad), (u0, -rad)]
        if not tube:
            draw(oil, poly, ink_oil)
        shine = [(u, min(rad - 0.004, v - 0.012)) for u, v in top[6:-6] if v - 0.012 > -rad + 0.01]
        if len(shine) > 3 and not tube:
            band = [(u, v) for u, v in shine] + [(u, v - 0.006) for u, v in reversed(shine)]
            set_poly(oil_shine, band, next(order))
        else:
            set_poly(oil_shine, [(0, 0), (0, 0), (0, 0)], next(order))
        # The closed node at the left end.
        draw(node, _rect(left - 0.012, -rad - thick - 0.006, left + 0.022, rad + thick + 0.006, 0.01), ink_node)
        # The cork, twisting out of the mouth a little at a time.
        if is_open:
            # No cork: the mouth is a dark hollow inside a gold rim, seen end on.
            if tube:
                draw(rim, _circle(half + 0.004, 0, 0.04, rad + thick * 0.95, 28), ink_rim)
                draw(mouth_dark, _circle(half + 0.012, 0, 0.026, rad * 0.8, 28), ink_mouth)
            else:
                draw(rim, _circle(half + 0.004, 0, 0.034, rad + thick * 0.9, 28), ink_rim)
                draw(mouth_dark, _circle(half + 0.012, 0, 0.02, rad * 0.86, 28), ink_mouth)
        else:
            cork_poly = _rect(end - 0.004 + out, -rad * 0.96, half + 0.026 + out, rad * 0.96, 0.01)
            draw(cork, cork_poly, ink_cork)
            for k, mark in enumerate(cork_marks):
                v = rad * 0.62 * math.sin(twist * 5.0 + k * 2.1)
                set_poly(mark, _rect(end + 0.02 + out, v - 0.0035, half + 0.012 + out, v + 0.0035), next(order))
        # A gold bead gathering at the rim below the cork.
        r = 0.026 * bead_size
        if r > 0.002:
            bx, bz = half + 0.014 + out, -rad - thick - r * 0.4 / fat
            draw(bead, _circle(bx, bz, r, r * 1.25 / fat), ink_bead)
            set_poly(bead_shine, _circle(bx - r * 0.3, bz + r * 0.35 / fat, r * 0.28, r * 0.28 / fat, 12), next(order))
        else:
            set_poly(bead, [(0, 0), (0, 0), (0, 0)], next(order))
            set_poly(ink_bead, [(0, 0), (0, 0), (0, 0)], next(order))
            set_poly(bead_shine, [(0, 0), (0, 0), (0, 0)], next(order))
        if pour is not None:
            _pour(pour, view, world(half + 0.012, -rad * 0.75, 30), c.track(place.get("stream", 0.0), t),
                  stream, stream_ink, drop, ripples)
        if loose is not None:
            eye = Vector(c.track(place["cork_at"], t))
            yawd = math.atan2(camera.x - eye.x, -(camera.y - eye.y))
            loose.matrix_world = (Matrix.Translation(eye) @ Matrix.Rotation(yawd, 4, "Z")
                                  @ Matrix.Rotation(place.get("cork_roll", 0.4), 4, "Y")
                                  @ Matrix.Scale(place.get("cork_size", 1.0), 4))
        return None

    return animate


def _pour(spec, view, mouth_pos, amount, stream, stream_ink, drop, ripples):
    """The gold stream from a mouth, its falling drop, and the rings where it lands (as in the cane view)."""
    t, camera = view["t"], view["camera"]
    right = Vector((1, 0, 0))
    drop.hide_render = True
    for obj in (stream, stream_ink, *[o for pair in ripples for o in pair]):
        obj.hide_render = True
    if amount <= 0:
        return
    water = spec.get("to_z", 0.0)
    flight = math.sqrt(2 * max(mouth_pos.z - water, 0.05) / G)
    fall = t - spec["at"]
    sideways = right * spec.get("sideways", 0.45)

    def along(tau):
        return mouth_pos + sideways * tau + Vector((0, 0, -0.5 * G * tau * tau))

    if 0 <= fall < flight:
        drop.hide_render = False
        eye = along(fall)
        yawd = math.atan2(camera.x - eye.x, -(camera.y - eye.y))
        drop.matrix_world = Matrix.Translation(eye) @ Matrix.Rotation(yawd, 4, "Z") @ Matrix.Scale(spec.get("drop_size", 1.0), 4)
    head = min(max(fall - 0.07, 0.0), flight)
    if head > 0.01:
        path = [along(head * i / 22) for i in range(23)]
        if spec.get("soft"):
            oil_thread(stream, stream_ink, path, spec.get("width", 0.011) * amount, t, camera, right, spec.get("bend", 0.0))
        else:
            width = spec.get("width", 0.011) * amount
            radii = [width * (1 - 0.55 * i / 22) for i in range(23)]
            scholar._ribbon(stream, path, radii, right, Vector((0, 0, 1)))
            behind = [p + Vector((camera - p)).normalized() * -0.004 for p in path]
            scholar._ribbon(stream_ink, behind, [r + 0.0018 for r in radii], right, Vector((0, 0, 1)))
            stream.hide_render = stream_ink.hide_render = False
    if fall > flight and spec.get("ring_size", 1.0) > 0:
        land = along(flight)
        land.z = water + 0.004
        for k, (fill, edge) in enumerate(ripples):
            since = fall - flight - 0.22 * k
            if since <= 0:
                continue
            radius = (0.05 + 0.26 * (1 - math.exp(-2.0 * since))) * spec.get("ring_size", 1.0)
            thick = 0.005 * spec.get("ring_size", 1.0)
            for obj, grow in (((fill, thick * 0.7),) if spec.get("soft") else ((edge, thick + 0.002), (fill, thick))):
                if spec.get("soft"):
                    fill.data.materials[0] = soft_ring_material()
                count = 40
                verts, faces = [], []
                for i in range(count):
                    a = i * math.tau / count
                    for r in (radius - grow, radius + grow):
                        verts.append(land + Vector((r * math.cos(a), r * math.sin(a), 0.0 if obj is fill else -0.002)))
                for i in range(count):
                    j = (i + 1) % count
                    faces.append((2 * i, 2 * i + 1, 2 * j + 1, 2 * j))
                _fill(obj, verts, faces)
                obj.hide_render = False
