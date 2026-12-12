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
    banks   true: wide flats of wet and drying mud at the pond's two ends, the right (leeward) and left (windward) rim,
            where the film can pile up or leave. Left out by default
    film    {"left": keys, "right": keys, "y": [low, high], "lanes": 9, "fill": keys}: a thin glossy pale-gold film that
            the wind can drive across the pond, drawn as `lanes` side-by-side strips between two world x positions
            (left, right: edges of the film; they stop at the bank, so a film pushed right bunches against it), each
            kept inside the pond. `y` is the span across the pond as offsets from its middle (default [-2.0, 2.0]);
            `fill` 0..1 how much of each lane is covered (1 is one smooth patch, 0.4 thin streaks). The chop is
            wiped out where the film lies and its front edge has a faint gold lip. Publishes <name>.film_edge
    oak     {"at": [x, y], "size": 6.0}: one more bare oak, drawn big and near; the right face of its trunk at about
            1 m up is at x + 0.05 m, where a cane can lean (it publishes <name>.trunk, on that face at 0.9 m)
    leaves  {"count": 6, "speed": 1.4, "x": [-4, 6], "y": [4, 7], "size": 0.16, "seed": 1}: dry leaves that tumble
            along the ground in the wind (left to right) with a hop and a spin
    dusk    keys 0..1: a warm amber late-afternoon light over everything (default 0)
    wide_sky   true: more sky cards in a ring, so that a camera looking far to the side does not see black
    soft_chop  true: the chop crests are thin pale lines with no dark ink (for low close views, where inked crests
            would read as black wave strokes)

It publishes <name>.patch (the middle of the calm patch, on the water) and <name>.pond (the middle of the pond).
"""

import math
import random

import bpy
import numpy as np
from mathutils import Matrix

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
    if place.get("wide_sky"):  # a ring of skies and far trees, for views that look far to the side
        for k, a in enumerate((-80, -55, -30, 30, 55, 80)):
            r = math.radians(a)
            ring_sky = c.card(f"{name}_sky_ring{k}", 220, 110, _cutout(textures, "sky"), location=(140 * math.sin(r), 140 * math.cos(r), 55))
            ring_sky.rotation_euler = (0, 0, -r)
            ring_sky.visible_shadow = False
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

    # ---- opt-in additions for the Franklin oil Story ----
    if place.get("banks"):
        def sector(centre_index, half, scale_a, scale_b, wobble, seed):
            idx = np.arange(centre_index - half, centre_index + half + 1) % n
            a = _ring_ellipse(n, scale_a, scale_a)[idx]
            ang = angles[idx]
            wob = 1 + wobble * np.sin(ang * 7 + seed) + wobble * 0.6 * np.sin(ang * 13 + 2 * seed)
            outer = np.stack([POND[0] + POND[2] * scale_b * wob * np.cos(ang), POND[1] + POND[3] * scale_b * wob * np.sin(ang)], axis=1)
            return a, outer

        for k, (colour, scale_b, z) in enumerate((("4e3c22", 1.46, 0.0105), ("6c5530", 1.36, 0.0115), ("8e7646", 1.2, 0.0125),
                                                  ("b09a62", 1.1, 0.0135))):
            for si, centre in enumerate((0, n // 2)):
                inner, outer = sector(centre, 14, 1.07, scale_b, 0.025, 1 + si)
                rib = ws.Ribbons(f"{name}_mud{k}{si}", 1, len(inner), c.flat_material(f"{name}_mud{k}{si}", colour))
                vv = np.empty((1, len(inner), 2, 3))
                vv[0, :, 0, :2], vv[0, :, 1, :2], vv[0, :, :, 2] = inner, outer, z
                rib.set(vv)
        # stones and tufts on the mud, as small flat inked cards
        stone_mat = c.flat_material(f"{name}_mud_stone", "5a4a38")
        for si, centre in enumerate((0, n // 2)):
            for kk in range(7):
                ang = angles[(centre + kk * 3 - 9) % n]
                rr = 1.18 + 0.12 * ((kk * 37) % 5) / 4
                px, py = POND[0] + POND[2] * rr * math.cos(ang), POND[1] + POND[3] * rr * math.sin(ang)
                blob = c.cylinder(f"{name}_pebble{si}{kk}", 0.09 + 0.02 * (kk % 3), 0.02, (px, py, 0.02), stone_mat, segments=9)
                blob.visible_shadow = False

    film_spec = place.get("film")
    lanes_n, lane_pts = (int(film_spec.get("lanes", 9)), 26) if film_spec else (0, 0)
    if film_spec:
        film_glass = ws.Ribbons(f"{name}_film", lanes_n, lane_pts, ws.glass_material(f"{name}_film_glass", 0.42, "f4dc88"))
        film_lip = ws.Ribbons(f"{name}_film_lip", lanes_n, 6, ws.glass_material(f"{name}_film_lip", 0.6, "f4d870"))
        film_mark = c.empty(f"{name}.film_edge")

    oak_spec = place.get("oak")
    if oak_spec:
        size = float(oak_spec.get("size", 6.0))
        ox, oy = oak_spec["at"]
        big = c.card(f"{name}_oak_near", size, size, _cutout(textures, "oak_0"), location=(ox, oy, size / 2))
        big.visible_shadow = False
        c.empty(f"{name}.trunk", (ox + 0.05, oy, 0.9))

    leaf_spec = place.get("leaves")
    leaf_cards = []
    if leaf_spec:
        lrng = random.Random(int(leaf_spec.get("seed", 1)))
        leaf_mat = c.image_material(f"{name}_leaf", textures / "clapham_pond_leaf.png", flat=True)
        for k in range(int(leaf_spec.get("count", 6))):
            card = c.card(f"{name}_leaf{k}", 1.0, 1.0, leaf_mat)
            card.visible_shadow = False
            leaf_cards.append((card, lrng.random(), lrng.uniform(0.7, 1.3), lrng.random(), lrng.uniform(-1, 1)))

    dusk_mat = dusk_card = None
    if place.get("dusk") is not None:
        dusk_mat = ws.glass_material(f"{name}_dusk", 0.0, "ff9a3c")
        dusk_card = c.card(f"{name}_dusk", 3.0, 5.5, dusk_mat)
        dusk_card.visible_shadow = False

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
        if film_spec:
            fl = float(c.track(film_spec.get("left", -9.0), t))
            fr = float(c.track(film_spec.get("right", -9.0), t))
            fill = float(c.track(film_spec.get("fill", 1.0), t))
            ya, yb = film_spec.get("y", (-2.0, 2.0))
            pitch = (yb - ya) / max(1, lanes_n - 1)
            lane = np.clip(np.round((yc - POND[1] - ya) / pitch), 0, lanes_n - 1)
            ly = POND[1] + ya + lane * pitch
            hw = POND[2] * np.sqrt(np.clip(1 - ((ly - POND[1]) / POND[3]) ** 2, 0.02, 1)) * 0.97
            x_left = np.maximum(fl + (0.05 + 0.3 * (1 - fill)) * np.sin(lane * 2.3 + 0.5), POND[0] - hw)
            x_right = np.minimum(fr + (0.05 + 0.3 * (1 - fill)) * np.sin(lane * 1.7 + 1), POND[0] + hw)
            in_x = ws.smooth(xc, x_left - 0.05, x_left + 0.2) * (1 - ws.smooth(xc, x_right - 0.2, x_right + 0.05))
            half_w = pitch * 0.5 * max(fill, 0.05) * 1.1
            in_y = 1 - ws.smooth(np.abs(yc - ly), half_w * 0.8, half_w * 0.8 + 0.1)
            mask = mask * (1 - in_x * in_y * (fill > 0.05))
        size = life * mask * min(1.0, chop)
        run = length * size
        high = 0.05 * size
        deep = 0.07 * size
        xk = xc[:, None] + s[None, :] * run[:, None]
        soft = bool(place.get("soft_chop"))
        crest_ink.hide(soft)
        for ribbon, grow, lift in ((crest_ink, 1.5, 0.0), (crest, 0.4 if soft else 0.7, 0.003)):
            vv = np.empty((crest_n, points, 2, 3))
            vv[:, :, :, 0] = xk[:, :, None]
            vv[:, :, 0, 1] = yc[:, None] - deep[:, None] * grow * taper[None, :] * 0.5
            vv[:, :, 1, 1] = yc[:, None] + deep[:, None] * grow * taper[None, :] * 0.5
            vv[:, :, :, 2] = 0.03 + lift + high[:, None, None] * 0.0
            ribbon.set(vv)

        if film_spec:
            fl = float(c.track(film_spec.get("left", -9.0), t))
            fr = float(c.track(film_spec.get("right", -9.0), t))
            fill = float(c.track(film_spec.get("fill", 1.0), t))
            ya, yb = film_spec.get("y", (-2.0, 2.0))
            pitch = (yb - ya) / max(1, lanes_n - 1)
            vg = np.zeros((lanes_n, lane_pts, 2, 3))
            vl = np.zeros((lanes_n, 6, 2, 3))
            for i in range(lanes_n):
                ly = POND[1] + ya + i * pitch
                hw = POND[2] * math.sqrt(max(0.02, 1 - ((ly - POND[1]) / POND[3]) ** 2)) * 0.97
                jit = 0.05 + 0.3 * (1 - fill)
                x_left = max(fl + jit * math.sin(i * 2.3 + 0.5), POND[0] - hw)
                x_right = min(fr + jit * math.sin(i * 1.7 + 1), POND[0] + hw)
                visible = fill > 0.05 and x_right - x_left > 0.05
                if not visible:
                    x_left = x_right = POND[0]
                xs_ = np.linspace(x_left, x_right, lane_pts)
                half_w = pitch * 0.5 * max(fill, 0.05) * (1.0 if fill >= 0.95 else 1.1 * (1 + 0.25 * math.sin(i * 3.1 + t * 0.7))) * (1 if visible else 0)
                wob = 0.02 * np.sin(xs_ * 3.1 + i + t * 0.8) * (fill < 0.9)
                vg[i, :, 0, 0] = vg[i, :, 1, 0] = xs_
                vg[i, :, 0, 1], vg[i, :, 1, 1] = ly - half_w + wob, ly + half_w + wob
                vg[i, :, :, 2] = 0.034
                ex = np.linspace(max(x_left, x_right - 0.16), x_right, 6)
                vl[i, :, 0, 0] = vl[i, :, 1, 0] = ex
                vl[i, :, 0, 1], vl[i, :, 1, 1] = ly - half_w, ly + half_w
                vl[i, :, :, 2] = 0.036
            film_glass.set(vg)
            film_lip.set(vl)
            film_mark.location = (min(fr, POND[0] + POND[2]), POND[1], 0.03)
        for k, (card, phase, spd, hop, spin) in enumerate(leaf_cards):
            x0, x1 = leaf_spec.get("x", (-4.0, 6.0))
            y0, y1 = leaf_spec.get("y", (4.0, 7.0))
            u = (phase + t * leaf_spec.get("speed", 1.4) * spd / (x1 - x0)) % 1.0
            lx = x0 + (x1 - x0) * u
            ly = y0 + (y1 - y0) * ((k * 0.37 + 0.1) % 1.0)
            lz = 0.04 + 0.16 * abs(math.sin(t * 3.0 * spd + hop * 6))
            size_l = leaf_spec.get("size", 0.16)
            cam = view["camera"]
            yawl = math.atan2(cam.x - lx, -(cam.y - ly))
            card.matrix_world = (Matrix.Translation((lx, ly, lz)) @ Matrix.Rotation(yawl, 4, "Z")
                                 @ Matrix.Rotation(t * 5.0 * spin + hop * 6, 4, "Y") @ Matrix.Scale(size_l, 4))
        if dusk_card is not None:
            amount = float(c.track(place.get("dusk", 0.0), t))
            next(n_ for n_ in dusk_mat.node_tree.nodes if n_.type == "MIX_SHADER").inputs["Fac"].default_value = 0.34 * amount
            cam_obj = bpy.context.scene.camera
            rot = cam_obj.matrix_world.to_3x3()
            columns = (rot.col[0], -rot.col[2], rot.col[1])
            frame = Matrix([[columns[0][i], columns[1][i], columns[2][i]] for i in range(3)]).to_4x4()
            frame.translation = cam_obj.matrix_world.translation + (-rot.col[2]) * 0.5
            dusk_card.matrix_world = frame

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
