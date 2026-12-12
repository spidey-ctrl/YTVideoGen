"""Asset: clapham_pond, a small round pond on Clapham Common, London, in the 1770s: green grass, a dirt path that
bends round the pond, a few bare winter oaks, gorse in flower, a hazy far treeline and, at the edge of the common,
two terraces of old red-brick houses under a pale overcast sky. No fells and no reeds: it is plainly not
derwent_water. The pond's water shows chop, and a calm patch with a gold film edge.

The ground is z = 0; the viewer stands at about (0, -6, 1.2) looking toward +y. The pond is an ellipse centred at
(1.6, 8.5), 3.6 m across to each side and 2.7 m deep to each end, with a muddy bank round it. The path comes in
at the left and passes the pond's left side at about (-3.4, 8). Place settings (times in seconds from the
start of the Shot):

    span    seconds. If given, the set's own clock is span x the share of the Shot gone by
    chop    keys 0..1: how much chop the pond shows outside the calm patch (default 1)
    patch   {"at": [x, y], "radius": keys, "wide": 1.0}: the calm glassy patch (radius in metres; 0 leaves it out;
            default at the pond's middle). The chop is wiped out inside it and a gold film edge rings it
    wind    keys: [x, y] unit direction the chop drifts (default [1, 0])
    trees   "all" (default) or "none": leave the oaks out, for a close view

It publishes <name>.patch (the middle of the calm patch, on the water) and <name>.pond (the middle of the pond).
"""

import math
import random

import bpy
import numpy as np

import common as c
import water_surface_cutaway as ws

POND = (1.6, 8.5, 3.6, 2.7)  # x, y, half width, half depth
PATH = [(-3.6, -10.0), (-3.3, -3.0), (-3.0, 1.5), (-3.6, 5.5), (-5.0, 9.5), (-4.5, 13.5), (-1.0, 16.5), (4.0, 17.5), (10.0, 20.0)]
SIZES = {"oak": (1.0, 1.0), "gorse": (1.0, 0.75)}


def _tiled(textures, name):
    mat = c.image_material(name, textures / f"clapham_pond_{name}.png", flat=True)
    next(n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE").extension = "REPEAT"
    return mat


def _cutout(textures, file):
    return c.image_material(file, textures / f"clapham_pond_{file}.png", flat=True)


def _ring_ellipse(count, scale_a, scale_b):
    angles = np.linspace(0, math.tau, count, endpoint=False)
    return np.stack([POND[0] + POND[2] * scale_a * np.cos(angles), POND[1] + POND[3] * scale_b * np.sin(angles)], axis=1)


def _band(name, inner, outer, z, colour):
    """A flat ribbon of colour between two closed outlines of equal length."""
    n = len(inner)
    ring = ws.Ribbons(name, 1, n + 1, c.flat_material(name, colour))
    v = np.empty((1, n + 1, 2, 3))
    for side, pts in ((0, inner), (1, outer)):
        closed = np.vstack([pts, pts[:1]])
        v[0, :, side, 0], v[0, :, side, 1], v[0, :, side, 2] = closed[:, 0], closed[:, 1], z
    ring.set(v)
    return ring


def build(textures, place):
    name = place.get("name", "pond")
    camera = bpy.context.scene.camera.data
    camera.clip_start, camera.clip_end = 0.1, 600.0
    rng = random.Random(1773)

    # Sky and the hazy far treeline.
    sky = c.card(f"{name}_sky", 400, 200, _cutout(textures, "sky"), location=(0, 140, 100))
    sky.visible_shadow = False
    tree_mat = _cutout(textures, "treeline")
    for k, x in enumerate((-60, 0, 60)):
        far = c.card(f"{name}_treeline{k}", 60, 9.4, tree_mat, location=(x, 41, 4.7))
        far.visible_shadow = False

    # Grass, with the path laid over it.
    grass_mat = _tiled(textures, "grass")
    half = 140.0
    ground = c.mesh_object(f"{name}_ground", [(-half, -40, 0), (half, -40, 0), (half, 90, 0), (-half, 90, 0)], [(0, 1, 2, 3)],
                           grass_mat, uvs=[(-half / 2.4, -40 / 2.4), (half / 2.4, -40 / 2.4), (half / 2.4, 90 / 2.4),
                                           (-half / 2.4, 90 / 2.4)])
    ground.visible_shadow = False
    route = np.array([p for p in PATH], dtype=float)
    dense = np.array([c.spline([tuple(p) + (0,) for p in route], u)[:2] for u in np.linspace(0, 1, 60)])
    tangents = np.gradient(dense, axis=0)
    tangents /= np.linalg.norm(tangents, axis=1)[:, None]
    normals = np.stack([-tangents[:, 1], tangents[:, 0]], axis=1)
    width = np.linspace(1.5, 1.9, len(dense)) * (1 + 0.12 * np.sin(np.linspace(0, 9, len(dense))))
    left, right = dense - normals * width[:, None], dense + normals * width[:, None]
    verts, faces, uvs = [], [], []
    for i, (a, b) in enumerate(zip(left, right)):
        verts += [(a[0], a[1], 0.012), (b[0], b[1], 0.012)]
    for i in range(len(dense) - 1):
        faces.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    for face in faces:
        uvs += [(verts[k][0] / 1.6, verts[k][1] / 1.6) for k in face]
    c.mesh_object(f"{name}_path", verts, faces, _tiled(textures, "path"), uvs=uvs).visible_shadow = False
    for side, pts in ((0, left), (1, right)):  # worn edges with an ink line
        edge = ws.Ribbons(f"{name}_path_edge{side}", 1, len(pts), c.flat_material(f"{name}_path_edge{side}", "3a2c22"))
        v = np.empty((1, len(pts), 2, 3))
        v[0, :, 0, :2], v[0, :, 1, :2] = pts, pts + normals * (0.07 if side == 0 else -0.07)
        v[0, :, :, 2] = 0.014
        edge.set(v)

    # The pond: muddy bank, ink line, water, a pale sky reflection on the far side.
    n = 96
    _band(f"{name}_bank_ink", _ring_ellipse(n, 1.04, 1.04), _ring_ellipse(n, 1.17, 1.17), 0.006, "2a2018")
    _band(f"{name}_bank", _ring_ellipse(n, 1.07, 1.07), _ring_ellipse(n, 1.14, 1.14), 0.008, "7a6a3c")
    _band(f"{name}_bank_lit", _ring_ellipse(n, 1.07, 1.07), _ring_ellipse(n, 1.1, 1.1), 0.010, "b49e5e")
    angles = np.linspace(0, math.tau, n, endpoint=False)
    water_ink = ws.Fans(f"{name}_water_ink", 1, n, c.flat_material(f"{name}_water_ink", "1a2a34"))
    water = ws.Fans(f"{name}_water", 1, n, c.flat_material(f"{name}_water", "6e96a8"))
    rim = _ring_ellipse(n, 1.0, 1.0)
    ink_rim = _ring_ellipse(n, 1.035, 1.035)
    centre = np.array([[POND[0], POND[1], 0.02]])
    water_ink.set(np.concatenate([ink_rim, np.full((n, 1), 0.016)], axis=1)[None], centre - [[0, 0, 0.004]])
    water.set(np.concatenate([rim, np.full((n, 1), 0.02)], axis=1)[None], centre)
    sheen_outer = np.stack([POND[0] + POND[2] * 0.95 * np.cos(np.linspace(0.3, math.pi - 0.3, 40)),
                            POND[1] + POND[3] * 0.95 * np.sin(np.linspace(0.3, math.pi - 0.3, 40))], axis=1)
    sheen_inner = sheen_outer.copy()
    sheen_inner[:, 1] -= 0.8 * np.sin(np.linspace(0.0, math.pi, 40)) + 0.05
    sheen = ws.Ribbons(f"{name}_sheen", 1, 40, c.flat_material(f"{name}_sheen", "9fc0cf"))
    v = np.empty((1, 40, 2, 3))
    v[0, :, 0, :2], v[0, :, 1, :2], v[0, :, :, 2] = sheen_outer, sheen_inner, 0.023
    sheen.set(v)

    # Oaks, gorse and houses as upright drawn cards (their foot is the card's bottom edge).
    def stand(label, file, x, y, width, height, lift=0.0):
        card = c.card(f"{name}_{label}", width, height, _cutout(textures, file), location=(x, y, height / 2 + lift))
        card.visible_shadow = False
        return card

    if place.get("trees", "all") == "all":
        for k, (x, y, size, file) in enumerate(((-7.5, 7.0, 9.0, "oak_0"), (8.6, 6.0, 8.6, "oak_1"), (-3.0, 15.0, 8.5, "oak_2"),
                                                (4.5, 13.5, 7.5, "oak_0"), (10.0, 19.0, 9.5, "oak_2"), (-9.0, 19.0, 9.0, "oak_1"),
                                                (0.5, 24.0, 10.0, "oak_1"), (-14.0, 26.0, 10.0, "oak_0"))):
            stand(f"oak{k}", file, x, y, size, size)
    for k, (x, y, size, file) in enumerate(((-2.0, 0.6, 1.5, "gorse_0"), (5.8, 3.4, 1.9, "gorse_1"), (-4.4, 11.0, 1.4, "gorse_1"),
                                            (5.6, 12.2, 1.2, "gorse_0"), (-1.2, 15.0, 1.5, "gorse_1"), (8.2, 7.0, 1.3, "gorse_0"),
                                            (-8.0, 7.0, 1.6, "gorse_0"), (11.0, 14.0, 1.8, "gorse_1"))):
        stand(f"gorse{k}", file, x, y, size, size * 0.75)
    for k, (x, file) in enumerate(((-30.0, "houses_0"), (4.0, "houses_1"), (38.0, "houses_0"))):
        stand(f"houses{k}", file, x, 52.0, 34.0, 34.0 * 700 / 2048)

    # Chop: short pale crests on the water that come and go, drifting downwind.
    crest_n, points = 120, 5
    nprng = np.random.default_rng(7)
    u = np.sqrt(nprng.random(crest_n)) * 0.92
    th = nprng.uniform(0, math.tau, crest_n)
    cx = POND[0] + POND[2] * u * np.cos(th)
    cy = POND[1] + POND[3] * u * np.sin(th)
    length = nprng.uniform(0.38, 0.8, crest_n)
    offset = nprng.random(crest_n)
    rate = nprng.uniform(0.25, 0.5, crest_n)
    s = np.linspace(-0.5, 0.5, points)
    taper = (1 - (2 * s) ** 2) ** 0.6
    crest_ink = ws.Ribbons(f"{name}_crest_ink", crest_n, points, c.flat_material(f"{name}_crest_ink", "1d3040"))
    crest = ws.Ribbons(f"{name}_crest", crest_n, points, c.flat_material(f"{name}_crest", "e8f4f8"))

    # The calm patch: a smooth lighter disc with a few long sheen lines and a gold film edge.
    rim_n = 72
    pangles = np.linspace(0, math.tau, rim_n, endpoint=False)
    pclosed = np.append(pangles, pangles[0])
    glass = ws.Fans(f"{name}_patch", 1, rim_n, ws.glass_material(f"{name}_patch_glass", 0.38, "f0e2a8"))
    ring_ink = ws.Ribbons(f"{name}_ring_ink", 1, rim_n + 1, c.flat_material(f"{name}_ring_ink", ws.INK))
    ring = ws.Ribbons(f"{name}_ring", 1, rim_n + 1, ws.glass_material(f"{name}_ring", 0.55, "f4dc8a"))
    ring_shine = ws.Ribbons(f"{name}_ring_shine", 1, rim_n + 1, ws.glass_material(f"{name}_ring_shine", 0.5, "fff6d0"))
    streak_n = 5
    streaks = ws.Ribbons(f"{name}_streak", streak_n, 8, c.flat_material(f"{name}_streak", "f4fbff"))
    marker = c.empty(f"{name}.patch")
    pond_mark = c.empty(f"{name}.pond", (POND[0], POND[1], 0.02))

    def animate(view):
        t = ws.clock(place, view)
        spec = place.get("patch", {})
        centre_p = np.array(spec.get("at", (POND[0], POND[1])), dtype=float)
        radius = float(c.track(spec.get("radius", 0.0), t))
        wide = float(spec.get("wide", 1.0))
        chop = float(c.track(place.get("chop", 1.0), t))
        wind = np.array(c.track(place.get("wind", [1.0, 0.0]), t), dtype=float)

        phase = (t * rate + offset) % 1.0
        life = np.sin(math.pi * phase) ** 0.8
        xc = cx + wind[0] * phase * 0.5
        yc = cy + wind[1] * phase * 0.5
        if radius > 0.05:
            dx, dy = (xc - centre_p[0]) / wide, yc - centre_p[1]
            mask = ws.smooth(np.hypot(dx, dy), radius * 0.98, radius * 1.25 + 0.2)
        else:
            mask = np.ones(crest_n)
        size = life * mask * min(1.0, chop)
        run = length * size
        high = 0.05 * size
        deep = 0.07 * size
        xk = xc[:, None] + s[None, :] * run[:, None]
        for ribbon, grow, lift in ((crest_ink, 1.5, 0.0), (crest, 0.7, 0.003)):
            vv = np.empty((crest_n, points, 2, 3))
            vv[:, :, :, 0] = xk[:, :, None]
            vv[:, :, 0, 1] = yc[:, None] - deep[:, None] * grow * taper[None, :] * 0.5
            vv[:, :, 1, 1] = yc[:, None] + deep[:, None] * grow * taper[None, :] * 0.5
            vv[:, :, :, 2] = 0.03 + lift + high[:, None, None] * 0.0
            ribbon.set(vv)

        have = radius > 0.05
        for part in (glass, ring, ring_shine, streaks):
            part.hide(not have)
        ring_ink.hide(True)  # the oil sheen has no ink outline
        marker.location = (centre_p[0], centre_p[1], 0.03)
        if have:
            r = radius * (1 + 0.05 * np.sin(2 * pangles + 0.4 * t) + 0.03 * np.sin(5 * pangles - 0.9 * t + 1.0))
            px, py = centre_p[0] + wide * r * np.cos(pangles), centre_p[1] + r * np.sin(pangles)
            glass.set(np.stack([px, py, np.full(rim_n, 0.032)], axis=1)[None], np.array([[centre_p[0], centre_p[1], 0.032]]))
            rr = np.append(r, r[0])
            px = centre_p[0] + wide * rr * np.cos(pclosed)
            py = centre_p[1] + rr * np.sin(pclosed)
            bumpy = 1 + 0.3 * np.sin(7 * pclosed + 0.8 * t) + 0.2 * np.sin(13 * pclosed - 1.3 * t + 2.0)
            lip = (0.010 * bumpy) * (0.6 + 0.4 * radius / 1.5)
            for ribbon, low_, high_, y_shift in ((ring_ink, -0.2, 1.5, 0.0), (ring, 0.0, 1.1, 0.0), (ring_shine, 0.72, 1.0, -0.012)):
                vr = np.empty((1, rim_n + 1, 2, 3))
                vr[0, :, :, 0] = px[:, None]
                vr[0, :, :, 1] = (py + y_shift)[:, None]
                vr[0, :, 0, 2] = 0.034 + lip * low_
                vr[0, :, 1, 2] = 0.034 + lip * high_ + 0.03
                ribbon.set(vr)
            # Long thin pale sheen lines across the patch.
            along = np.linspace(-1, 1, 8)
            vs = np.zeros((streak_n, 8, 2, 3))
            for i in range(streak_n):
                yy = centre_p[1] + radius * (-0.6 + 0.3 * i)
                half_len = wide * radius * math.sqrt(max(0.05, 1 - ((yy - centre_p[1]) / radius) ** 2)) * 0.7
                wob = 0.012 * np.sin(along * 4 + t * 1.5 + i)
                vs[i, :, :, 0] = (centre_p[0] + along * half_len)[:, None]
                vs[i, :, 0, 1] = yy + 0.025 * (1 - along ** 2) + wob
                vs[i, :, 1, 1] = yy - 0.025 * (1 - along ** 2) + wob
                vs[i, :, :, 2] = 0.036
            streaks.set(vs)
        return None

    return animate
