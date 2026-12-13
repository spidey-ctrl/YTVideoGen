"""Asset: teaspoon, a small silver spoon (drawn big and bold, a card that faces the camera) holding gold oil
that slides to the lip as the spoon tips, bulges into a bead and drips, with rings spreading where each
drop lands.

Place settings (times in seconds from the start of the Shot; "keys" is one value or [[seconds, value], ...]):

    at       keys: [x, y, z], where the spoon is held (on the handle, 0.06 m from the middle of the spoon)
    tilt     keys: degrees clockwise in the picture (0 handle level, the dish at the right; 25 dips it)
    fill     keys 0..1: how much of the dish the oil fills (default 0.5)
    bead     keys 0..1: a bead of oil hanging over the lip (default 0)
    drip     {"at": second the first drop leaves, "every": 0.55, "count": 3, "to_z": height of the water below
             (default 0), "size": 1, "straight": true: with "to", a straight path that never rises on screen,
             "bold_ring": true: an ink line round each ring}: drops that fall from the lip, each with rings where it lands
    size     scale (default 1; the drawing is already 1.4 times life size)

It publishes empties: <name>.grip (the held spot on the handle), <name>.lip (where the oil spills), <name>.bowl
(the middle of the dish). A hand that holds it goes to <name>.grip with "angle": the spoon's tilt minus 90
(a hand closes round a stick that stands across it; the handle is that stick).
"""

import math

import bpy  # noqa: F401
import numpy as np
from mathutils import Matrix, Vector

import common as c

PER_METRE = 4000.0
W, H = 1100, 400
CARD = (W / PER_METRE, H / PER_METRE)
DISH = ((880 - W / 2) / PER_METRE, 0.0, 150 / PER_METRE, 84 / PER_METRE)  # centre x, z and half width, height
GRIP = ((300 - W / 2) / PER_METRE, 0.0)
GOLD, GOLD_LIGHT, INK = "f6d878", "fff4c4", "140f12"
OIL_EDGE = "c99a3a"  # the oil is pale and glossy, edged with a darker gold line, not black ink
import water_surface_cutaway as ws
G = 9.8


def _clip_area(poly, level, heights):
    """The part of a convex outline whose height is at most `level`; returns (points, area)."""
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        hp, hq = heights[i], heights[(i + 1) % n]
        if hp <= level:
            out.append(p)
        if (hp <= level) != (hq <= level):
            u = (level - hp) / (hq - hp)
            out.append(p + (q - p) * u)
    if len(out) < 3:
        return out, 0.0
    xs, zs = np.array([p[0] for p in out]), np.array([p[1] for p in out])
    return out, 0.5 * abs(np.dot(xs, np.roll(zs, -1)) - np.dot(zs, np.roll(xs, -1)))


def _fan(obj, outline, centre, y):
    """Fill a convex outline (local card coordinates) as a triangle fan about its centre."""
    verts = [(centre[0], y, centre[1])] + [(p[0], y, p[1]) for p in outline]
    faces = [(0, 1 + i, 1 + (i + 1) % len(outline)) for i in range(len(outline))]
    mats = list(obj.data.materials)
    obj.data.clear_geometry()
    obj.data.from_pydata(verts, [], faces)
    if not obj.data.materials:
        for mat in mats:
            obj.data.materials.append(mat)
    obj.data.update()


def build(textures, place):
    name = place.get("name", "spoon")
    root = c.empty(f"{name}_root")
    card = c.card(f"{name}_card", *CARD, c.image_material(f"{name}_card", textures / "teaspoon_spoon.png", flat=True), root)
    card.visible_shadow = False

    def layer(label, colour):
        obj = c.mesh_object(f"{name}_{label}", [], [], c.flat_material(f"{name}_{label}", colour), root)
        obj.visible_shadow = False
        return obj

    oil_ink, oil, shine = layer("oil_ink", OIL_EDGE), layer("oil", GOLD), layer("shine", GOLD_LIGHT)
    bead_ink, bead = layer("bead_ink", OIL_EDGE), layer("bead", GOLD)
    marks = {label: c.empty(f"{name}.{label}") for label in ("grip", "lip", "bowl")}
    spec = place.get("drip")
    count = int(spec.get("count", 3)) if spec else 0
    drops, rings = [], []
    teardrop = [(0.0, 0.032)] + [(0.011 * math.sin(a), -0.011 * math.cos(a))
                                 for a in np.linspace(math.pi + 0.7, 3 * math.pi - 0.7, 14)]
    for k in range(count):
        pair = []
        for label, colour, grow in (("ink", OIL_EDGE, 1.25), ("fill", GOLD, 1.0)):
            pts = [(x * grow, z * grow - (0.0 if label == "fill" else 0.002)) for x, z in teardrop]
            obj = c.mesh_object(f"{name}_drop_{label}{k}", [(x, 0.0 if label == "fill" else 0.003, z) for x, z in pts], [tuple(range(len(pts)))],
                                c.flat_material(f"{name}_drop_{label}{k}", colour))
            obj.visible_shadow = False
            pair.append(obj)
        drops.append(pair)
        rings.append([scholar_ring(f"{name}_ring_ink{k}", "2b4358"), scholar_ring(f"{name}_ring_fill{k}", "eaf5fa", soft=True)])

    ex, ez, rx, rz = DISH
    angles = np.linspace(0, math.tau, 48, endpoint=False)
    dish = [np.array([ex + rx * math.cos(a), ez + rz * math.sin(a)]) for a in angles]
    full = math.pi * rx * rz

    def animate(view):
        t, camera = view["t"], view["camera"]
        at = Vector(c.track(place.get("at", (0, 0, 0)), t))
        tilt = math.radians(c.track(place.get("tilt", 0.0), t))
        size = place.get("size", 1.0)
        yaw = math.atan2(camera.x - at.x, -(camera.y - at.y))
        turn = Matrix.Rotation(yaw, 4, "Z")
        root.matrix_world = (Matrix.Translation(at) @ turn @ Matrix.Rotation(tilt, 4, "Y") @ Matrix.Scale(size, 4)
                             @ Matrix.Translation((-GRIP[0], 0, -GRIP[1])))
        if place.get("flip"):  # opt-in: the handle at the right, the bowl at the left, for a man facing left
            root.matrix_world = (Matrix.Translation(at) @ turn @ Matrix.Scale(-1, 4, (1, 0, 0)) @ Matrix.Rotation(tilt, 4, "Y")
                                 @ Matrix.Scale(size, 4) @ Matrix.Translation((-GRIP[0], 0, -GRIP[1])))
        world = root.matrix_world
        heights = [-p[0] * math.sin(tilt) + p[1] * math.cos(tilt) for p in dish]

        # The oil: the dish's part below a level that holds the wanted share, so it pools at the low side.
        wanted = min(0.98, max(0.0, float(c.track(place.get("fill", 0.5), t)))) * full
        for part in (oil, oil_ink, shine):
            part.hide_render = wanted < 1e-6
        low, high = min(heights), max(heights)
        for _ in range(28):
            mid = (low + high) / 2
            if _clip_area(dish, mid, heights)[1] < wanted:
                low = mid
            else:
                high = mid
        outline, _ = _clip_area(dish, high, heights)
        if len(outline) >= 3:
            centre = np.mean(outline, axis=0)
            _fan(oil, outline, centre, -0.0030)
            grown = [p + (p - centre) / (np.linalg.norm(p - centre) or 1.0) * 0.0035 for p in outline]
            _fan(oil_ink, grown, centre, -0.0022)
            gleam = [centre + np.array([-0.020 + 0.012 * math.cos(a), 0.004 + 0.0045 * math.sin(a)]) for a in angles[::6]]
            _fan(shine, gleam, centre + np.array([-0.020, 0.004]), -0.0036)

        # The lip: the lowest point of the dish's right half.
        right = [i for i, p in enumerate(dish) if p[0] >= ex - 1e-9]
        lip_i = min(right, key=lambda i: heights[i])
        lip_local = dish[lip_i] + np.array([0.004, 0.0]) * 0
        down = np.array([math.sin(tilt), -math.cos(tilt)])  # screen down, in the spoon's own coordinates
        lip_world = world @ Vector((lip_local[0], 0, lip_local[1]))
        marks["grip"].location = at
        marks["lip"].location = lip_world
        marks["bowl"].location = world @ Vector((ex, 0, ez))

        # A bead of oil leaning over the lip, hanging in the direction of "down".
        size_b = float(c.track(place.get("bead", 0.0), t))
        bead.hide_render = bead_ink.hide_render = size_b < 0.03
        if size_b >= 0.03:
            length = 0.034 * size_b
            across = np.array([-down[1], down[0]])
            centre_b = lip_local + down * length * 0.35
            blob = [centre_b + across * 0.0125 * size_b * math.cos(a) + down * length * 0.6 * math.sin(a) for a in angles]
            _fan(bead, blob, centre_b, -0.0034)
            grown = [p + (p - centre_b) / (np.linalg.norm(p - centre_b) or 1.0) * 0.0035 for p in blob]
            _fan(bead_ink, grown, centre_b, -0.0027)

        # Drops that fall from the lip and the rings where they land.
        for k in range(count):
            fill_obj, ink_obj = drops[k][1], drops[k][0]
            ring_ink, ring_fill = rings[k][0], rings[k][1]
            for obj in (fill_obj, ink_obj, ring_ink, ring_fill):
                obj.hide_render = True
            if not spec:
                continue
            fall = t - spec["at"] - k * spec.get("every", 0.55)
            water = spec.get("to_z", 0.0)
            start = lip_world
            height = start.z - water
            flight = math.sqrt(2 * max(height, 0.02) / G)
            if 0 <= fall < flight:
                eye = start + Vector((0, 0, -0.5 * G * fall * fall)) + (camera - start).normalized() * 0.005
                if spec.get("to"):  # opt-in: it falls to this point on the water
                    # "straight": x and y gather pace with the fall, so the drop only ever moves down the screen
                    u = (fall / flight) ** (2 if spec.get("straight") else 1)
                    eye = Vector((start.x + (spec["to"][0] - start.x) * u, start.y + (spec["to"][1] - start.y) * u, eye.z))
                for obj in (fill_obj, ink_obj):
                    obj.hide_render = False
                    obj.matrix_world = (Matrix.Translation(eye) @ Matrix.Rotation(yaw, 4, "Z")
                                        @ Matrix.Scale(spec.get("size", 1.0) * (0.35 + 0.65 * min(1.0, fall / 0.12)), 4))
            elif fall >= flight:
                since = fall - flight
                land = Vector((start.x, start.y, water + 0.004))
                if spec.get("to"):
                    land = Vector((spec["to"][0], spec["to"][1], water + 0.02))
                radius = (0.03 + 0.17 * (1 - math.exp(-2.4 * since))) * spec.get("size", 1.0)
                fade = max(0.0, 1.0 - since / 1.6)
                if fade > 0.02:
                    bold = ((ring_ink, 0.014, -0.001),) if spec.get("bold_ring") else ()
                    for obj, grow, drop in bold + ((ring_fill, 0.004, 0.0),):
                        verts, faces = [], []
                        n = 40
                        for i in range(n):
                            a = i * math.tau / n
                            for r in (radius - grow * fade, radius + grow * fade):
                                verts.append(land + Vector((r * math.cos(a), r * math.sin(a), drop)))
                        faces = [(2 * i, 2 * i + 1, 2 * ((i + 1) % n) + 1, 2 * ((i + 1) % n)) for i in range(n)]
                        mats = list(obj.data.materials)
                        obj.data.clear_geometry()
                        obj.data.from_pydata(verts, [], faces)
                        if not obj.data.materials:
                            for mat in mats:
                                obj.data.materials.append(mat)
                        obj.data.update()
                        obj.hide_render = False
        return None

    return animate


def scholar_ring(name, colour, soft=False):
    obj = c.mesh_object(name, [], [], ws.glass_material(name, 0.5, colour) if soft else c.flat_material(name, colour))
    obj.visible_shadow = False
    return obj
