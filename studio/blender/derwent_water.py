"""Asset: derwent_water, a first version of the lake set for the water test: grey-blue water under a
drawn sky, three ridges of wooded fells, reed clumps, a pebble shore on the left, chop that comes
and goes, and a glassy calm patch edged with a thin gold film.

The viewer stands at about (0, -3.5, 0.5) looking toward +y; the lake runs out to the fells at
y = 100 to 170. Place settings (times in seconds from the start of the Shot):

    span    seconds. If given, the set's own clock is span x the share of the Shot gone by
    chop    keys 0..1: how much chop there is outside the calm patch (default 1)
    patch   {"at": [x, y], "radius": keys, "wide": 1.5}: the calm glassy patch, as wide as `wide`
            times its depth. radius 0 leaves it out. The chop is wiped smooth inside it and a gold
            film edge rings it
    wind    keys: [x, y] unit direction the chop drifts (default [0, -1], toward the viewer)
    reeds   "all" (default), "far" (only the line along the far shore) or "none": which reeds to draw

Opt-in (a Shot without them is unchanged):
    shore_y     a natural pebble shore across the whole view, reaching out to this y with a ragged tufted edge; the
                left bank, its foam line and the inked chop are left out, and the water beyond has soft ripple strokes
    calm        a list of shapes (water_surface_cutaway.mirror_mask): a mirror patch reflecting sky and fells
    cloud_shadows  true: soft shadows slide over the fells
    reflect     0..1: how much the water's own pale colour covers the fells in the mirror (default 0.74)
    far_ragged  true: the far shore runs in and out in bays and points with bushes, not a ruled line
    calm_break  metres the calm water's edge wanders, in level tongues (0)
    points      [[file 0..2, x, y, width, height], ...] wooded points and islets in the lake, mirrored by the calm
    mirror_res  [columns, rows, x0, x1] of the mirror (420, 300, -90, 90): finer for reflections with outlines
    reflect_sky true: the drawn sky's clouds are reflected too

It publishes <name>.patch, an empty on the middle of the calm patch, for air_marks.
"""

import math
import random

import bpy
import numpy as np
from mathutils import Vector

import common as c
import water_surface_cutaway as ws

EDGE = 0.0


def _cutout(textures, file, strength=1.0):
    return c.image_material(file, textures / f"derwent_water_{file}.png", flat=True, strength=strength)


def _tiled(textures, file):
    mat = c.image_material(file, textures / f"derwent_water_{file}.png", flat=True)
    next(n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE").extension = "REPEAT"
    return mat


def _vertex_colours(colours):
    return [c.rgb(h)[:3] + (1.0,) for h in colours]


def _gradient_sheet(name, x0, x1, rows, mat):
    """A flat sheet crossing y = rows[i][0] at height rows[i][1] with colour rows[i][2]."""
    verts, colours, faces = [], [], []
    for y, z, hexcol in rows:
        for x in (x0, x1):
            verts.append((x, y, z))
            colours.append(c.rgb(hexcol)[:3] + (1.0,))
    for i in range(len(rows) - 1):
        faces.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    return ws._make(name, verts, faces, mat, colours)


def _mirror(name, x_centre, y, width, lower, height, mat):
    """The part of a standing card that is above the water, as its reflection: flipped, below z = 0.
    lower is the card's bottom edge; its picture is mapped over `height`."""
    top = lower + height
    v0 = min(max((0 - lower) / height, 0.0), 1.0)
    half = width / 2
    obj = c.mesh_object(name, [(x_centre - half, y, 0), (x_centre + half, y, 0), (x_centre + half, y, -top), (x_centre - half, y, -top)],
                        [(0, 1, 2, 3)], mat, uvs=[(0, v0), (1, v0), (1, 1), (0, 1)])
    obj.visible_shadow = False
    return obj, x_centre


BANK_MARGIN = 0.12  # the calm patch and its gold edge stay on the water, this far off the bank


def shore_x(y):
    return -7.5 + 2.4 * np.sin(0.13 * y + 0.5) + 0.03 * y


def build(textures, place):
    name = place.get("name", "lake")
    camera = bpy.context.scene.camera.data
    camera.clip_start, camera.clip_end = 0.3, 1200.0
    vertex_mat = ws.flat_vertex_material(f"{name}_vc")

    # Sky.
    sky = c.card(f"{name}_sky", 900, 450, c.image_material(f"{name}_sky", textures / "derwent_water_sky.png", flat=True),
                 location=(0, 300, 160))
    sky.visible_shadow = False

    # Water: colour changes with distance, deeper grey-blue near, pale at the horizon. It is a sheet with a
    # hole where the calm patch is, so that through the hole the mirrored scenery below shows.
    spec0 = place.get("patch", {})
    centre0 = np.array(spec0.get("at", (0.0, 3.0)), dtype=float)
    wide0 = float(spec0.get("wide", 1.5))
    fractions = np.array([0, .004, .012, .03, .06, .1, .18, .3, .5, .75, 1.0])
    rim = 96
    angles = np.linspace(0, math.tau, rim, endpoint=False)
    closed = np.append(angles, angles[0])
    rows = [(-8, "46687f"), (4, "4f7790"), (20, "62899f"), (60, "86a9bb"), (140, "b3cbd6"), (320, "d6e3e6")]
    row_y = np.array([r[0] for r in rows], dtype=float)
    row_c = np.array([c.rgb(r[1])[:3] for r in rows])

    def water_rings(centre, wide, r):
        """(rings, rim + 1, 2): from the patch's edge out to a huge ellipse."""
        rr = np.append(r, r[0])
        iy = centre[1] + rr * np.sin(closed)
        inner = np.stack([np.maximum(centre[0] + wide * rr * np.cos(closed), shore_x(iy) + BANK_MARGIN), iy], axis=1)
        outer = np.stack([centre[0] + 900 * np.cos(closed), centre[1] + 330 * np.sin(closed)], axis=1)
        return inner[None] + (outer - inner)[None] * fractions[:, None, None]

    rest = water_rings(centre0, wide0, np.full(rim, float(c.track(spec0.get("radius", 0.01), 0.0)) or 0.01))
    colours = []
    for k in range(len(fractions) - 1):
        for j in range(rim + 1):
            for ring_index in (k, k + 1):
                y = rest[ring_index, j, 1]
                colours.append(tuple(np.interp(y, row_y, row_c[:, i]) for i in range(3)) + (1.0,))
    water = ws.Ribbons(f"{name}_water", len(fractions) - 1, rim + 1, vertex_mat, colours)
    # Far shore: dark land under the fells (and its mirror image under the water).
    land_rows = [(90, 0.02, "304a38"), (96, 0.3, "3a5a40"), (200, 6, "476a4c")]
    _gradient_sheet(f"{name}_far_land", -600, 600, land_rows, vertex_mat)
    _gradient_sheet(f"{name}_far_land_mirror", -600, 600, [(y, -z, col) for y, z, col in land_rows], vertex_mat)
    # Fells, with their mirror images below the water for the calm patch to show.
    mirrors = []
    fell_mats = [_cutout(textures, f"fell_{i}") for i in range(3)]
    for index, (y, wide, high) in enumerate(((190, 640, 120), (150, 520, 88), (110, 420, 56))):
        z_centre = high * 0.5 - high * 0.30 + 2 * index
        x_centre = index * 37 - 40
        card = c.card(f"{name}_fell_{index}", wide, high, fell_mats[index], location=(x_centre, y, z_centre))
        card.visible_shadow = False
        mirrors.append(_mirror(f"{name}_fell_mirror_{index}", x_centre, y, wide, z_centre - high / 2, high, fell_mats[index]))
    sky_mat = c.image_material(f"{name}_sky_m", textures / "derwent_water_sky.png", flat=True)
    mirrors.append(_mirror(f"{name}_sky_mirror", 0, 300, 900, 160 - 225, 450, sky_mat))

    rng = random.Random(4)
    if place.get("shore_y") is None:
        # Pebble shore on the left, with a dark wet edge and grass banks behind.
        ys = np.linspace(-8, 96, 70)
        edge = shore_x(ys)
        pebbles = _tiled(textures, "pebbles")
        inner = edge - 6.5 - 0.05 * ys
        verts, faces, uvs = [], [], []
        for y, e, i in zip(ys, edge, inner):
            verts += [(i, y, 0.02), (e, y, 0.01)]
        for k in range(len(ys) - 1):
            faces.append((2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2))
        mesh_uvs = []
        for k in range(len(ys) - 1):
            for corner in (2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2):
                mesh_uvs.append((verts[corner][0] / 1.4, verts[corner][1] / 1.4))
        c.mesh_object(f"{name}_pebbles", verts, faces, pebbles, uvs=mesh_uvs).visible_shadow = False
        # The shoreline: a band of wet dark stones that fades toward the water, then a thin pale foam line where the water meets it.
        for label, colour, lo, hi, z in (("wet", "7c8a90", -0.09, 0.04, 0.012), ("foam", "d8e8ee", -0.015, 0.04, 0.014)):
            strip = ws.Ribbons(f"{name}_{label}", 1, len(ys), c.flat_material(f"{name}_{label}", colour))
            wv = np.empty((1, len(ys), 2, 3))
            wv[0, :, 0, 0], wv[0, :, 1, 0] = edge + lo, edge + hi
            wv[0, :, :, 1] = ys[:, None]
            wv[0, :, :, 2] = z
            strip.set(wv)
        bank = c.flat_material(f"{name}_bank", "55783c")
        grass = [(-600, -8, 0.4), (float(inner[0]), -8, 0.4)] + [(float(i - 0.2), float(y), 0.4 + 0.02 * float(y)) for y, i in zip(ys, inner)] \
            + [(float(inner[-1]), 96, 2.0), (-600, 96, 2.0)]
        c.mesh_object(f"{name}_bank", [(x, y, z) for x, y, z in grass], [tuple(range(len(grass)))], bank).visible_shadow = False

    # Reeds: clumps by the shore, a bed out in the water, and a line along the far shore.
    reed_mats = [_cutout(textures, f"reeds_{i}") for i in range(3)]
    spots = []
    for y in np.linspace(-1, 70, 34):
        spots.append((shore_x(y) + rng.uniform(-0.4, 1.2), y, rng.uniform(0.9, 1.5) * (1 + y * 0.025)))
    for _ in range(22):
        spots.append((rng.uniform(5.0, 15.0), rng.uniform(9, 40), rng.uniform(0.8, 1.5) * 1.5))
    for x in np.linspace(-70, 70, 38):
        spots.append((x + rng.uniform(-2, 2), 93 + rng.uniform(-1, 2), rng.uniform(3.0, 4.6)))
    for x, y, size in sorted(spots, key=lambda s: -s[1]):
        reed = rng.choice(reed_mats)
        keep = place.get("reeds", "all")
        if place.get("shore_y") is not None and y <= 85:
            continue
        if keep == "none" or (keep == "far" and y <= 85):
            continue
        card = c.card(f"{name}_reeds", size, size, reed, location=(x, y, size * 0.5 - 0.02))
        card.visible_shadow = False
        if y > 85:
            image = c.card(f"{name}_reeds_mirror", size, size, reed, location=(x, y, -(size * 0.5 - 0.02)))
            image.scale = (1, 1, -1)
            image.visible_shadow = False

    # Chop: small raised crests lying across the view. Front slope in a darker grey-blue, light cap.
    nprng = np.random.default_rng(5)
    count = 900
    depth = np.exp(nprng.uniform(math.log(1.2), math.log(95), count))  # metres in front of the viewer
    ycrest = depth - 3.5
    scale = 0.05 + 0.028 * depth
    xcrest = nprng.uniform(-1, 1, count) * (3.0 + 0.9 * depth)
    length = scale * nprng.uniform(1.6, 4.2, count)
    offset = nprng.random(count)
    rate = nprng.uniform(0.18, 0.4, count)
    points = 5
    s = np.linspace(-0.5, 0.5, points)
    taper = (1 - (2 * s) ** 2) ** 0.55
    body = ws.Ribbons(f"{name}_chop", count, points, c.flat_material(f"{name}_chop", "4d6f88"))
    ink = ws.Ribbons(f"{name}_chop_ink", count, points, c.flat_material(f"{name}_chop_ink", ws.INK))
    cap = ws.Ribbons(f"{name}_chop_cap", count, points, c.flat_material(f"{name}_chop_cap", "dcebf3"))

    # Wind streaks over the calm: long pale tapered lines running across the view, high above the water.
    streak_spec = place.get("streaks")
    if streak_spec:
        n_streak, k_streak = int(streak_spec.get("count", 6)), 22
        srng = np.random.default_rng(streak_spec.get("seed", 3))
        s_lane_z = srng.uniform(*streak_spec.get("z", [0.25, 0.8]), n_streak)
        s_lane_y = srng.uniform(*streak_spec.get("y", [0.8, 2.4]), n_streak)
        if "z_per_y" in streak_spec:
            s_lane_z = streak_spec.get("z0", 0.1) + streak_spec["z_per_y"] * s_lane_y
        s_off = srng.random(n_streak)
        s_ink = ws.Ribbons(f"{name}_streak_ink", n_streak, k_streak, c.flat_material(f"{name}_streak_ink", ws.INK))
        s_fill = ws.Ribbons(f"{name}_streak", n_streak, k_streak, c.flat_material(f"{name}_streak_fill", "f4fbff"))

    # The calm patch: a hole in the water that shows the mirrored scenery, under a faint dark glass so that the
    # reflection is softened and darker, a few shimmer lines across it, and a gold edge round it.
    glass = ws.Fans(f"{name}_patch", 1, rim, ws.glass_material(f"{name}_patch_glass", 0.30, "8fa6a4"))
    shimmer_n, shimmer_k = 22, 9
    srng = np.random.default_rng(12)
    shimmer_home = np.stack([srng.uniform(-1, 1, shimmer_n), srng.uniform(-0.9, 0.9, shimmer_n)], axis=1)
    shimmer_off = srng.random(shimmer_n)
    shimmer = ws.Ribbons(f"{name}_shimmer", shimmer_n, shimmer_k, c.flat_material(f"{name}_shimmer", "c9dde8"))
    ring_ink = ws.Ribbons(f"{name}_ring_ink", 1, rim + 1, c.flat_material(f"{name}_ring_ink", ws.INK))
    ring = ws.Ribbons(f"{name}_ring", 1, rim + 1, ws.glass_material(f"{name}_ring", 0.55, "f4dc8a"))
    ring_shine = ws.Ribbons(f"{name}_ring_shine", 1, rim + 1, ws.glass_material(f"{name}_ring_shine", 0.5, "fff6d0"))
    marker = c.empty(f"{name}.patch")
    view_y = float(place.get("viewer", [0.0, -3.5])[1])
    shore_y = place.get("shore_y")
    calm = place.get("calm")
    strokes = mirror_sheet = None
    shadows = []
    if place.get("far_ragged"):
        frng = np.random.default_rng(17)
        xs = np.linspace(-200, 200, 640)
        out = 90 - 7 * np.maximum(0, np.sin(xs * 0.11 + 1.0)) - 4 * np.maximum(0, np.sin(xs * 0.29)) - 1.2 * np.sin(xs * 0.9)
        ribbon = ws.Ribbons(f"{name}_far_edge", 1, len(xs), c.flat_material(f"{name}_far_edge", "35523a"))
        v = np.empty((1, len(xs), 2, 3))
        v[0, :, :, 0] = xs[:, None]
        v[0, :, 0, 1], v[0, :, 1, 1] = out, 97.0
        v[0, :, :, 2] = 0.06
        ribbon.set(v)
        for k, colour in enumerate(("2c4632", "466a44", "5c7e48")):
            for i in range(150):
                x = frng.uniform(-110, 110)
                at = float(np.interp(x, xs, out)) + frng.uniform(-0.4, 2.0)
                size = frng.uniform(0.5, 1.5) * (1.0 - 0.2 * k)
                bush = c.cylinder(f"{name}_bush{k}_{i}", size, 0.05, (x + 0.3 * k, at - 0.06 * k, size * 0.45 + 0.1 * k),
                                  c.flat_material(f"{name}_bush{k}_{i}", colour), segments=9, rotation=(math.pi / 2, 0, 0))
                bush.visible_shadow = False
    if shore_y is not None:
        shore_y = float(shore_y)
        xs = np.linspace(-70, 60, 520)
        edge_y = shore_y + 0.22 * np.sin(xs * 1.7) + 0.13 * np.sin(xs * 4.3 + 1.0) + 0.35 * np.sin(xs * 0.45 + 2.0)
        tile = _tiled(textures, "pebbles")
        for label, z, out, mat in (("wet", 0.014, 0.16, c.flat_material(f"{name}_wet_edge", "4f5a52")),
                                   ("shingle", 0.016, 0.0, tile)):
            verts, faces, uvs = [], [], []
            for x, y in zip(xs, edge_y):
                verts += [(x, -12.0, z), (x, y + out, z)]
            for k in range(len(xs) - 1):
                faces.append((2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1))
                uvs += [(verts[i][0] / 1.4, verts[i][1] / 1.4) for i in (2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1)]
            c.mesh_object(f"{name}_front_{label}", verts, faces, mat, uvs=uvs).visible_shadow = False
        trng = np.random.default_rng(21)
        tuft_n = 520
        bx = trng.uniform(-30, 22, tuft_n)
        by = np.interp(bx, xs, edge_y) - trng.uniform(0.05, 0.5, tuft_n) ** 1.0
        for k, colour in enumerate(("4f6e2c", "87a24a")):
            rib = ws.Ribbons(f"{name}_front_tuft{k}", tuft_n * 3, 3, c.flat_material(f"{name}_front_tuft{k}", colour))
            v = np.zeros((tuft_n * 3, 3, 2, 3))
            for b in range(3):
                lean, tall = (b - 1) * 0.05, trng.uniform(0.07, 0.16, tuft_n) * (1.0 if k else 0.75)
                for j, (u, width) in enumerate(((0.0, 0.018), (0.55, 0.011), (1.0, 0.001))):
                    for side, sign in ((0, -1), (1, 1)):
                        v[b::3, j, side] = np.stack([bx + (b - 1) * 0.025 + lean * u * u + sign * width, by - 0.002 * k,
                                                     0.018 + tall * u], axis=1)
            rib.set(v)
        stroke_n = 420
        d = np.exp(np.random.default_rng(8).uniform(math.log(0.3), math.log(70), stroke_n))
        homes = np.stack([np.random.default_rng(9).uniform(-1, 1, stroke_n) * (3.0 + 0.7 * (d + shore_y - view_y)), shore_y + 0.5 + d], axis=1)
        strokes = ws.Strokes(name, homes, 1.0, dark="3a627e", pale="cfe2ee")
        strokes.length = strokes.length * (1 + 0.05 * (homes[:, 1] - shore_y))
    broken = float(place.get("calm_break", 0.0))  # opt-in: the calm water's edge wanders, in level tongues

    def calm_mask(x, y, t, soft):
        if broken:
            y = y + broken * (0.55 * np.sin(x * 0.55 + y * 0.21 + 0.7 * t) + 0.3 * np.sin(x * 1.7 - y * 0.6 + 2.0)
                              + 0.25 * np.sin(x * 0.19 + 1.0))
            x = x + broken * 0.8 * np.sin(y * 0.9 - t)
        return ws.mirror_mask(calm or [], x, y, t, soft)

    wooded = []  # opt-in: [[file, x, y, width, height], ...] wooded points and islets standing in the lake
    for k, (file, x, y, wide, high) in enumerate(place.get("points", ())):
        card = c.card(f"{name}_point{k}", wide, high, _cutout(textures, f"point_{int(file)}"), location=(x, y, high / 2))
        card.visible_shadow = False
        wooded.append((int(file), x, y, wide, high))
    if calm is not None:
        columns, rows, left, right = place.get("mirror_res", [420, 300, -90.0, 90.0])
        mirror_sheet = ws.MirrorSheet(f"{name}_calm", float(left), float(right), shore_y + 0.3, 100.0, nx=int(columns),
                                      ny=int(rows), z=0.03,
                                      sky=((0, (228, 228, 214)), (10, (206, 222, 232)), (40, (160, 196, 224)), (90, (126, 176, 214))))
        reflectors = []
        if place.get("reflect_sky"):  # opt-in: the drawn clouds lie in the water too
            reflectors.append(ws.card_reflector(textures / "derwent_water_sky.png", 300, 0, 900, 160 - 225, 450))
        for file, x, y, wide, high in wooded:
            reflectors.append(ws.card_reflector(textures / f"derwent_water_point_{file}.png", y, x, wide, 0.0, high,
                                                ((150, 184, 208), 0.12)))
        for index, (y, wide, high) in enumerate(((190, 640, 120), (150, 520, 88), (110, 420, 56))):
            reflectors.append(ws.card_reflector(textures / f"derwent_water_fell_{index}.png", y, index * 37 - 40, wide,
                                                high * 0.5 - high * 0.30 + 2 * index - high / 2, high,
                                                ((206, 224, 236), float(place.get("reflect", 0.74)))))
    if place.get("cloud_shadows"):
        dark = ws.soft_glass_material(f"{name}_cloud_shadow", "0c1830")
        for k, (x, z, rx, rz) in enumerate(((-34, 18, 22, 8), (8, 26, 30, 10), (46, 14, 18, 7))):
            film = ws.SoftFilm(f"{name}_shadow{k}", 6, 40, "0c1830", 0.6, core=0.3)
            a = np.linspace(0, math.tau, 40, endpoint=False)
            u = np.linspace(0, 1, 7)[:, None]
            film.set(np.stack([x + rx * u * np.cos(a), np.full((7, 40), 108.0), z + rz * u * np.sin(a)], axis=-1))
            shadows.append(film)

    def animate(view):
        t = ws.clock(place, view)
        spec = place.get("patch", {})
        centre = np.array(spec.get("at", (0.0, 3.0)), dtype=float)
        radius = float(c.track(spec.get("radius", 0.0), t))
        wide = float(spec.get("wide", 1.5))
        chop = float(c.track(place.get("chop", 1.0), t))
        wind = np.array(c.track(place.get("wind", [0.0, -1.0]), t), dtype=float)

        phase = (t * rate + offset) % 1.0
        life = np.sin(math.pi * phase) ** 0.8
        xc = xcrest + wind[0] * phase * scale * 4
        yc = ycrest + wind[1] * phase * scale * 3
        if radius > 0.05:
            dx, dy = (xc - centre[0]) / wide, yc - centre[1]
            dist = np.hypot(dx, dy) - length / (2 * wide)
            mask = ws.smooth(dist, radius * 0.97, radius * 1.18 + 0.3)
        else:
            mask = np.ones(count)
        size = life * mask * min(1.0, chop)
        if place.get("clip_chop", True):
            size = size * (xc - length / 2 > shore_x(yc) + BANK_MARGIN)  # crests only on the water, never on the bank
        run = length * size
        high = scale * 0.22 * size
        deep = scale * 0.6 * size
        taper_k = taper[None, :]
        xk = xc[:, None] + s[None, :] * run[:, None]
        hk = high[:, None] * taper_k
        for ribbon, lower, upper, grow, y_shift in ((ink, -0.05, 1.1, 0.4, 0.006), (body, 0.0, 1.0, 0.0, 0.0),
                                                      (cap, 0.58, 1.0, 0.0, 0.0)):
            v = np.empty((count, points, 2, 3))
            v[:, :, :, 0] = xk[:, :, None]
            base_y = yc[:, None] + 0.0
            front_y = base_y + 0.0
            peak_y = base_y + (deep * 0.7)[:, None] * taper_k
            v[:, :, 0, 1] = front_y + (peak_y - front_y) * lower
            v[:, :, 1, 1] = front_y + (peak_y - front_y) * upper
            v[:, :, 0, 2] = 0.003 + hk * lower
            v[:, :, 1, 2] = 0.003 + hk * upper + (0.5 * scale * 0.1 * size)[:, None] * grow * taper_k
            v[:, :, :, 1] += y_shift * (scale * size)[:, None, None] * 8
            ribbon.set(v)

        if streak_spec:
            s_len = streak_spec.get("length", 1.6)
            s_span = streak_spec.get("range", 7.0)
            s_speed = streak_spec.get("s_speed", 1.3)
            s_head = -s_span / 2 - s_len + ((t * s_speed + s_off * (s_span + 2 * s_len)) % (s_span + 2 * s_len))
            s_fade = np.sin(math.pi * np.clip((s_head + s_len + s_span / 2) / (s_span + 2 * s_len), 0, 1)) ** 0.5
            s_along = np.linspace(0.0, 1.0, k_streak)
            s_gate = np.clip(s_fade * 3.0 - 0.3, 0.0, 1.0)[:, None]
            s_body = ((0.15 + s_along ** 0.7) * (1 - s_along ** 12))[None, :]
            s_xk = s_head[:, None] - (1 - s_along)[None, :] * s_len
            for ribbon, s_grow, y in ((s_ink, 0.026, 0.02), (s_fill, 0.017, 0.0)):
                v = np.empty((n_streak, k_streak, 2, 3))
                s_width = (s_grow * (1 + 0.5 * s_lane_y))[:, None] * 0 + s_grow * s_body * s_fade[:, None] * s_gate * (1 + 0.5 * s_lane_y)[:, None] + 1e-5
                s_lift = s_lane_z[:, None] + 0.05 * np.sin(s_xk * 2.2 + t * 2)
                v[..., 0] = s_xk[:, :, None]
                v[..., 1] = (s_lane_y + y)[:, None, None]
                v[:, :, 0, 2] = s_lift + s_width
                v[:, :, 1, 2] = s_lift - s_width
                ribbon.set(v)

        for k, film in enumerate(shadows):
            film.obj.location.x = 16.0 * t + 2.0 * k
        if strokes is not None:
            for ribbon in (body, ink, cap):
                ribbon.hide(True)

            def mask_at(x, y):
                return calm_mask(x, y, t, 0.8)

            strokes.set(t, wind, mask_at)
        if mirror_sheet is not None:
            eye = view["camera"]
            mirror_sheet.set(eye, calm_mask(mirror_sheet.x, mirror_sheet.y, t, 1.2), reflectors, t)

        have = radius > 0.3
        glass.hide(not have)
        for part in (ring, ring_shine, shimmer):
            part.hide(not have)
        ring_ink.hide(True)  # the oil sheen has no ink outline
        marker.location = (centre[0], centre[1], 0.0)
        r = max(radius, 0.01) * (1 + 0.06 * np.sin(2 * angles + 0.4 * t) + 0.035 * np.sin(5 * angles - 0.9 * t + 1.0)
                                 + 0.03 * np.sin(3 * angles + 0.6 * t))
        rings = water_rings(centre, wide, r)
        v = np.zeros((len(fractions) - 1, rim + 1, 2, 3))
        v[:, :, 0, :2] = rings[:-1]
        v[:, :, 1, :2] = rings[1:]
        water.set(v)
        # The reflections waver a little from side to side.
        for k, (obj, x0) in enumerate(mirrors):
            obj.location.x = 1.6 * math.sin(t * 1.9 + k * 1.3)
        if have:
            px, py = centre[0] + wide * r * np.cos(angles), centre[1] + r * np.sin(angles)
            px = np.maximum(px, shore_x(py) + BANK_MARGIN)
            glass.set(np.stack([px, py, np.full(rim, 0.003)], axis=1)[None], np.array([[centre[0], centre[1], 0.003]]))
            # Shimmer: thin pale lines that grow and fade where the water is gently stirred, kept inside the patch.
            life = np.sin(math.pi * ((t * 0.5 + shimmer_off) % 1.0)) ** 1.2
            sx = centre[0] + shimmer_home[:, 0] * radius * wide * 0.8
            sy = centre[1] + shimmer_home[:, 1] * radius * 0.8
            depth = np.maximum(sy - view_y, 0.3)
            half = (0.12 + 0.10 * depth) * life
            wid = (0.015 + 0.012 * depth) * life + 1e-5
            along = np.linspace(-1, 1, shimmer_k)
            vv = np.zeros((shimmer_n, shimmer_k, 2, 3))
            vv[:, :, :, 0] = (sx[:, None] + along[None, :] * half[:, None])[:, :, None]
            wob = 0.35 * wid[:, None] * np.sin(along[None, :] * 5 + t * 2 + shimmer_off[:, None] * 6)
            vv[:, :, 0, 1] = sy[:, None] + wid[:, None] * (1 - along[None, :] ** 2) + wob
            vv[:, :, 1, 1] = sy[:, None] - wid[:, None] * (1 - along[None, :] ** 2) + wob
            vv[:, :, :, 2] = 0.005
            shimmer.set(vv)
            # The gold film edge: a thin raised ridge all the way round, a little uneven, with a lighter lip.
            rr = np.append(r, r[0])
            away = np.abs(centre[1] + rr * np.sin(closed) - view_y)
            bumpy = 1 + 0.38 * np.sin(7 * closed + 0.8 * t) + 0.22 * np.sin(13 * closed - 1.3 * t + 2.0)
            lip = np.minimum((0.004 + 0.003 * away) * bumpy, 0.014)
            px = centre[0] + wide * rr * np.cos(closed)
            py = centre[1] + rr * np.sin(closed)
            lip = np.where(px < shore_x(py) + BANK_MARGIN, 0.0, lip)  # no gold edge on the bank
            px = np.maximum(px, shore_x(py) + BANK_MARGIN)
            for ribbon, low, high, y_shift, sway in ((ring_ink, 0.0, 1.45, 0.012, 1.0), (ring, 0.1, 1.05, 0.0, 1.0),
                                                      (ring_shine, 0.72, 1.0, -0.006, 1.0)):
                vr = np.empty((1, rim + 1, 2, 3))
                vr[0, :, :, 0] = px[:, None]
                vr[0, :, :, 1] = (py + y_shift * away)[:, None]
                vr[0, :, 0, 2] = 0.004 + lip * low
                vr[0, :, 1, 2] = 0.004 + lip * high
                ribbon.set(vr)
        return None

    return animate
