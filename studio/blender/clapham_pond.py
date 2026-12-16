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
    leaves  {"lift": 0 (height above the ground), "count": 6, "speed": 1.4, "x": [-4, 6], "y": [4, 7], "size": 0.16, "seed": 1, "phase": 0..1 (where along x it starts; default random)}: dry leaves that tumble
            along the ground in the wind (left to right) with a hop and a spin
    dusk    keys 0..1: a warm amber late-afternoon light over everything (default 0)
    skip_oaks  [index, ...]: leave out some of the eight background oaks (0 left near, 1 right near, ...), e.g. to keep one from
               being cut by the frame's edge
    reeds   {"x": [x0, x1], "y": [y0, y1], "n": 160, "height": 0.35}: a rim of tall grass blades (a soft ragged strip, no bank slab)
    far        "all" (default), "line" (only the hazy tree line: no houses or gorse) or "none" (sky and ground only)
    wide_sky   true: more sky cards in a ring, so that a camera looking far to the side does not see black
    pond_at    [x, y]: where the middle of the pond is (default [1.6, 8.5]), to bring the water to the feet of a close
               view. Bank, film, patch and leaves keep to the pond's own middle, so give them in the moved coordinates
    thin_film  true: the patch and the film are fainter and paler (a thin sheen the water shows through)
    dots    {"at": [x, y], "n": 5, "gap": 0.14, "r": 0.03}: small gold beads resting on the water in an even row along x
    film.strength  multiplies the film's opacity (default 1)
    film.sheen true: the film is one soft pale-gold sheen with a soft edge and a slow shimmer, no lanes or stripes
    gold_edge  {"oval": [cx, cy, rx, ry], "width": 0.1}: a thin gold line round that water, the rim of an oil film
    mirror  true (with film): where the film lies the water turns glassy and pale, like a mirror of the sky
    soft_chop  true: the chop crests are thin pale lines with no dark ink (for low close views, where inked crests
            would read as black wave strokes)

Opt-in, for oil shown as a mirror patch (each leaves a Shot without it unchanged):
    calm    a list of shapes (see water_surface_cutaway.mirror_mask): where the water is smooth and reflects the sky and
            oaks. It brings bold ripple strokes over the rest of the water; `ripples` sets their {"size", "n", "speed"}
    cloud   keys: [cx, cy, rx, ry] a cloud reflected in the mirror
    calm_soft  how soft the mirror's edge is, in metres (default 0.16)
    glass   opt-in, with calm: paint all the water pixel by pixel; the mirror has a ragged edge and no outline:
            {"oval": [cx, cy, rx, ry] (the same water as calm), "streaks": [[bearing, height, half width, half depth,
            strength], ...] cloud light drawn out on the mirror, in degrees of mirrored sky, "film": {"at": [x, y],
            "size": [x, y], "strength"} a faint rainbow sheen (in the oval's own units), "glints": [[across, along,
            pixels], ...]}; leaves become the lobed, stalked floating leaf, resting in the water
    rim     "soft": a thin ragged earth-and-grass rim with tufts and pebbles, in place of the inked bank rings
    soft_grass  true: the grass is drawn with soft tufts, not inked blades
    no_path true: leave out the dirt path
    pond_size [half width, half depth]: a bigger or smaller pond for this Shot
    oaks    [{"at": [x, y], "size": 6, "file": 0, "sway": degrees}]: more oaks, which a mirror patch reflects
    leaves.once true: a leaf crosses once and stays where it lands; leaves.spread_z: they fly at different heights;
            leaves.float true: they lie flat on the water with their reflection under them
    reeds.sway  metres the reed tips swing with the gusts

Opt-in, for time passing:
    wash    keys [r, g, b]: the light over everything, as multipliers 0..1 ([1, 1, 1] is day)
    orbs    [{"at": keys [u, v] in pixels of a 540 x 960 frame, "r": pixels, "colour": hex, "alpha": keys}]: flat discs
            in front of the wash (a sun, a moon, stars)

    painted {...} the whole picture is painted pixel by pixel instead, with an irregular shore (see painted_pond); every
            other setting here is then ignored

It publishes <name>.patch (the middle of the calm patch, on the water) and <name>.pond (the middle of the pond).
"""

import math
import random

import bpy
import numpy as np
from mathutils import Matrix

import common as c
import glass_water as gw
import water_surface_cutaway as ws

# What a glass patch shows, by the height in degrees of the mirrored ray: pale at the far side, deep near the viewer.
GLASS_SKY = ((0, (188, 208, 212)), (16, (164, 196, 210)), (28, (110, 158, 188)), (45, (54, 102, 138)), (62, (24, 62, 94)),
             (90, (12, 40, 66)))

DEFAULT_POND = POND = (1.6, 8.5, 3.6, 2.7)  # x, y, half width, half depth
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


def _soft_rim(name):
    """A thin ragged rim of earth and grass round the pond, with tufts and pebbles: no thick dark ring, no kerb."""
    n = 180
    angles = np.linspace(0, math.tau, n, endpoint=False)
    rng = np.random.default_rng(31)
    wobble = 1 + 0.012 * np.sin(angles * 11 + 1.0) + 0.009 * np.sin(angles * 23 + 2.0) + 0.006 * np.sin(angles * 47)

    def ring(grow, rough=1.0):  # metres out from the water's edge
        sx, sy = POND[2] + grow, POND[3] + grow
        w = 1 + (wobble - 1) * rough
        return np.stack([POND[0] + sx * w * np.cos(angles), POND[1] + sy * w * np.sin(angles)], axis=1)

    _band(f"{name}_rim_grass", ring(0.16), ring(0.36, 2.2), 0.021, "6f8c40")
    _band(f"{name}_rim_earth", ring(-0.03, 0.4), ring(0.21, 1.6), 0.022, "96804e")
    _band(f"{name}_rim_wet", ring(-0.045, 0.4), ring(0.045, 0.8), 0.024, "6b5a38")
    _band(f"{name}_rim_lit", ring(0.07, 1.0), ring(0.13, 1.3), 0.025, "b09a62")
    count = 230
    blades = 5
    for k, colour in enumerate(("4f6e2c", "7c9c44")):
        rib = ws.Ribbons(f"{name}_tuft{k}", count * blades, 3, c.flat_material(f"{name}_tuft{k}", colour))
        a = rng.uniform(0, math.tau, count)
        out = rng.uniform(0.17, 0.42, count)
        bx = POND[0] + (POND[2] + out) * np.cos(a)
        by = POND[1] + (POND[3] + out) * np.sin(a)
        v = np.zeros((count * blades, 3, 2, 3))
        for b in range(blades):
            lean = (b - 2) * 0.035 + rng.uniform(-0.015, 0.015, count)
            tall = rng.uniform(0.07, 0.15, count) * (1.0 if k else 0.8)
            for j, (u, width) in enumerate(((0.0, 0.016), (0.55, 0.01), (1.0, 0.001))):
                x = bx + (b - 2) * 0.018 + lean * u ** 2 * 2
                for side, sign in ((0, -1), (1, 1)):
                    v[b::blades, j, side] = np.stack([x + sign * width, by - 0.001 * k, 0.026 + tall * u], axis=1)
        rib.set(v)
    stone = c.flat_material(f"{name}_rim_stone", "b7ab90")
    for k in range(46):
        a = rng.uniform(0, math.tau)
        out = rng.uniform(0.02, 0.2)
        blob = c.cylinder(f"{name}_rim_pebble{k}", rng.uniform(0.022, 0.045), 0.016,
                          (POND[0] + (POND[2] + out) * math.cos(a), POND[1] + (POND[3] + out) * math.sin(a), 0.032), stone, segments=8)
        blob.visible_shadow = False


def build(textures, place):
    if place.get("painted"):  # opt-in: the whole picture is painted instead (see painted_pond)
        import painted_pond
        return painted_pond.build(textures, place)
    global POND
    POND = DEFAULT_POND  # each Shot builds its own set; pond_at moves the water for this Shot only
    if place.get("pond_at"):
        POND = (float(place["pond_at"][0]), float(place["pond_at"][1]), POND[2], POND[3])
    if place.get("pond_size"):
        POND = (POND[0], POND[1], float(place["pond_size"][0]), float(place["pond_size"][1]))
    calm = place.get("calm")
    soft_rim = place.get("rim") == "soft"
    name = place.get("name", "pond")
    camera = bpy.context.scene.camera.data
    camera.clip_start, camera.clip_end = 0.1, 600.0
    rng = random.Random(1773)

    # Sky and the hazy far treeline.
    if place.get("wide_sky"):
        # One curved sky all the way round the far side, drawn once and repeated, so it has no seam and no cut cloud.
        segments, a0, a1, radius, top = 72, math.radians(-110), math.radians(110), 150.0, 120.0
        verts, faces, uvs = [], [], []
        rows = ((-30.0, 0.0), (0.0, 0.0), (top, 1.0))
        for k in range(segments + 1):
            a = a0 + (a1 - a0) * k / segments
            for z, v in rows:
                verts.append((radius * math.sin(a), radius * math.cos(a), z))
                uvs.append((k / segments * 2.0, v))
        rn = len(rows)
        faces, uv_loops = [], []
        for k in range(segments):
            for j in range(rn - 1):
                face = (rn * k + j, rn * (k + 1) + j, rn * (k + 1) + j + 1, rn * k + j + 1)
                faces.append(face)
                uv_loops += [uvs[i] for i in face]
        uvs = uv_loops
        sky_mat = _tiled(textures, "sky_wide")
        c.mesh_object(f"{name}_sky_ring", verts, faces, sky_mat, uvs=uvs).visible_shadow = False
    else:
        sky = c.card(f"{name}_sky", 400, 200, _cutout(textures, "sky"), location=(0, 140, 100))
        sky.visible_shadow = False
    tree_mat = _cutout(textures, "treeline")
    far_stuff = place.get("far", "all")  # "all" (default), "line" (the hazy tree line only) or "none" (sky and ground only)
    if far_stuff == "none":
        pass
    elif place.get("wide_sky"):  # hazy far trees all the way round, so that no card ends in the picture
        for k, a in enumerate(range(-120, 121, 20)):
            r = math.radians(a)
            far = c.card(f"{name}_treeline{k}", 60, 9.4, tree_mat, location=(41 * math.sin(r), 41 * math.cos(r), 4.7))
            far.rotation_euler = (0, 0, -r)
            far.visible_shadow = False
    else:
        for k, x in enumerate((-60, 0, 60)):
            far = c.card(f"{name}_treeline{k}", 60, 9.4, tree_mat, location=(x, 41, 4.7))
            far.visible_shadow = False

    # Grass, with the path laid over it.
    grass_mat = _tiled(textures, "grass_soft" if place.get("soft_grass") else "grass")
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
    if place.get("no_path"):
        left, right, dense = left[:0], right[:0], dense[:0]
    for i, (a, b) in enumerate(zip(left, right)):
        verts += [(a[0], a[1], 0.012), (b[0], b[1], 0.012)]
    for i in range(len(dense) - 1):
        faces.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    for face in faces:
        uvs += [(verts[k][0] / 1.6, verts[k][1] / 1.6) for k in face]
    if faces:
        c.mesh_object(f"{name}_path", verts, faces, _tiled(textures, "path"), uvs=uvs).visible_shadow = False
    for side, pts in (((0, left), (1, right)) if faces else ()):  # worn edges with an ink line
        edge = ws.Ribbons(f"{name}_path_edge{side}", 1, len(pts), c.flat_material(f"{name}_path_edge{side}", "3a2c22"))
        v = np.empty((1, len(pts), 2, 3))
        v[0, :, 0, :2], v[0, :, 1, :2] = pts, pts + normals * (0.07 if side == 0 else -0.07)
        v[0, :, :, 2] = 0.014
        edge.set(v)

    # The pond: muddy bank, ink line, water, a pale sky reflection on the far side.
    n = 96
    if not soft_rim:
     _band(f"{name}_bank_ink", _ring_ellipse(n, 1.04, 1.04), _ring_ellipse(n, 1.17, 1.17), 0.006, "2a2018")
    if not soft_rim:
     _band(f"{name}_bank", _ring_ellipse(n, 1.07, 1.07), _ring_ellipse(n, 1.14, 1.14), 0.008, "7a6a3c")
    if not soft_rim:
     _band(f"{name}_bank_lit", _ring_ellipse(n, 1.07, 1.07), _ring_ellipse(n, 1.1, 1.1), 0.010, "b49e5e")
    angles = np.linspace(0, math.tau, n, endpoint=False)
    water_ink = ws.Fans(f"{name}_water_ink", 1, n, c.flat_material(f"{name}_water_ink", "1a2a34"))
    water = ws.Fans(f"{name}_water", 1, n, c.flat_material(f"{name}_water", "4f7d99" if calm is not None else "6e96a8"))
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
    if calm is not None or soft_rim:
        sheen.hide()
    if soft_rim:
        water_ink.hide()
        _soft_rim(name)

    # Oaks, gorse and houses as upright drawn cards (their foot is the card's bottom edge).
    def stand(label, file, x, y, width, height, lift=0.0):
        card = c.card(f"{name}_{label}", width, height, _cutout(textures, file), location=(x, y, height / 2 + lift))
        card.visible_shadow = False
        return card

    if place.get("trees", "all") == "all":
        for k, (x, y, size, file) in enumerate(((-7.5, 7.0, 9.0, "oak_0"), (8.6, 6.0, 8.6, "oak_1"), (-3.0, 15.0, 8.5, "oak_2"),
                                                (4.5, 13.5, 7.5, "oak_0"), (10.0, 19.0, 9.5, "oak_2"), (-9.0, 19.0, 9.0, "oak_1"),
                                                (0.5, 24.0, 10.0, "oak_1"), (-14.0, 26.0, 10.0, "oak_0"))):
            if k not in place.get("skip_oaks", ()):
                stand(f"oak{k}", file, x, y, size, size)
    extra_oaks = []
    for k, spec_o in enumerate(place.get("oaks", ())):
        size = float(spec_o.get("size", 6.0))
        file = f"oak_{int(spec_o.get('file', 0))}"
        extra_oaks.append((stand(f"more_oak{k}", file, *spec_o["at"], size, size), spec_o, file))
    for k, (x, y, size, file) in enumerate(() if far_stuff != "all" else ((-2.0, 0.6, 1.5, "gorse_0"), (5.8, 3.4, 1.9, "gorse_1"), (-4.4, 11.0, 1.4, "gorse_1"),
                                            (5.6, 12.2, 1.2, "gorse_0"), (-1.2, 15.0, 1.5, "gorse_1"), (8.2, 7.0, 1.3, "gorse_0"),
                                            (-8.0, 7.0, 1.6, "gorse_0"), (11.0, 14.0, 1.8, "gorse_1"))):
        stand(f"gorse{k}", file, x, y, size, size * 0.75)
    for k, (x, file) in enumerate(() if far_stuff != "all" else ((-30.0, "houses_0"), (4.0, "houses_1"), (38.0, "houses_0"))):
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
    # The oil is a thin glossy pale-gold sheen with a soft edge and the water showing through; no ring, no outline.
    faint = bool(place.get("thin_film"))  # a fainter, paler sheen
    glass = ws.SoftFilm(f"{name}_patch", 8, rim_n, "f6dc86" if faint else "f2cf6e", 0.2 if faint else 0.5, core=0.25 if faint else 0.4)
    gloss = ws.SoftFilm(f"{name}_patch_gloss", 5, rim_n, "fff6d0" if faint else "fff3c0", 0.14 if faint else 0.42, core=0.15 if faint else 0.2)
    ring_ink = ring = ring_shine = None
    streak_n = 5
    streaks = ws.Ribbons(f"{name}_streak", streak_n, 8, ws.glass_material(f"{name}_streak", 0.3, "fff2c0"))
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
            taper = (np.sin(np.linspace(0.0, math.pi, len(idx))) ** 0.55)[:, None]  # the bank fades into the grass at both ends
            return a, a + (outer - a) * taper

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

    rise = place.get("bank_rise")
    if rise:
        # A low earth bank round the leeward rim: a sloped wet face, a lit lip and a flat top of mud and tufts, in
        # bands of mud colour that fade into the grass at both ends, so it reads as land and not as a cut-out.
        height, half = float(rise.get("height", 0.3)), int(rise.get("half", 20))
        centre_i = int(rise.get("at", 0))
        idx = np.arange(centre_i - half, centre_i + half + 1) % n
        ang = angles[idx]
        rise_taper = np.sin(np.linspace(0.0, math.pi, len(idx))) ** 0.6
        rows = ((1.0, 0.0, "2c2216"), (1.03, 0.03, "4e3c22"), (1.08, 0.55, "6c5530"), (1.13, 0.92, "8a7242"), (1.19, 1.0, "b49e5e"),
                (1.27, 0.97, "9a8450"), (1.45, 0.9, "7a6638"), (1.75, 0.4, "5e7a3a"))
        verts, faces, cols = [], [], []
        wob = 1 + 0.03 * np.sin(ang * 9 + 1.0) + 0.02 * np.sin(ang * 17)
        for r_scale, h_frac, colour in rows:
            rgb = c.rgb(colour)
            for a_, tp, wb in zip(ang, rise_taper, wob):
                r_eff = 1.0 + (r_scale - 1.0) * tp * wb
                verts.append((POND[0] + POND[2] * r_eff * math.cos(a_), POND[1] + POND[3] * r_eff * math.sin(a_),
                              0.012 + height * h_frac * tp))
                cols.append((*rgb[:3], 1.0))
        m = len(idx)
        for ri in range(len(rows) - 1):
            for k in range(m - 1):
                faces.append((ri * m + k, ri * m + k + 1, (ri + 1) * m + k + 1, (ri + 1) * m + k))
        ws._make(f"{name}_bank_rise", verts, faces, ws.flat_vertex_material(f"{name}_bank_rise"), cols)
        crumbs = np.random.default_rng(11)
        for kk in range(26):  # tufts and stones along the top
            a_ = ang[int(crumbs.integers(3, m - 3))]
            r_ = 1.12 + 0.3 * crumbs.random()
            px, py = POND[0] + POND[2] * r_ * math.cos(a_), POND[1] + POND[3] * r_ * math.sin(a_)
            c.cylinder(f"{name}_rise_stone{kk}", 0.05 + 0.04 * crumbs.random(), 0.04, (px, py, 0.012 + height * 0.95), c.flat_material(f"{name}_rise_stone{kk}", "5a4a38"), segments=8).visible_shadow = False

    swaying = []
    reed_spec = place.get("reeds")
    if reed_spec:
        # A rim of tall grass and reeds: tapering curved blades in two crossing planes, so that they read from any side,
        # dark behind and green in front. Its edges are ragged: blades vary in height and thin out at both ends.
        rr = np.random.default_rng(int(reed_spec.get("seed", 3)))
        count, pts_n = int(reed_spec.get("n", 160)), 7
        x0, x1 = reed_spec["x"]
        y0, y1 = reed_spec["y"]
        hmax = float(reed_spec.get("height", 0.35))
        bx = rr.uniform(x0, x1, count)
        by = rr.uniform(y0, y1, count)
        edge = np.clip(1.0 - np.abs((bx - (x0 + x1) / 2) / max(1e-6, (x1 - x0) / 2)) ** 3, 0.25, 1.0)
        bh = hmax * rr.uniform(0.35, 1.0, count) * edge
        lean = rr.uniform(0.04, 0.2, count) * hmax * float(reed_spec.get("lean", 1.0))
        u = np.linspace(0, 1, pts_n)
        edge_colour, fills = ("56682c", ("8c9c44", "a8ac52")) if place.get("soft_grass") else ("2c3a1c", ("5e7a32", "6f8a3c"))
        for plane in (0, 1):
            for ink, (grow, colour, lift) in enumerate(((1.7, edge_colour, 0.0), (1.0, fills[plane], 0.001))):
                rib = ws.Ribbons(f"{name}_reed{plane}{ink}", count, pts_n, c.flat_material(f"{name}_reed{plane}{ink}", colour))
                v = np.zeros((count, pts_n, 2, 3))
                width = 0.012 * (1 - u) ** 0.7 * grow
                along = lean[:, None] * u[None, :] ** 2 * (1 if plane == 0 else 0.3)
                v[:, :, :, 2] = (bh[:, None] * u[None, :])[:, :, None] + 0.02
                for side, sgn in ((0, -1), (1, 1)):
                    if plane == 0:
                        v[:, :, side, 0] = bx[:, None] + along + sgn * width[None, :]
                        v[:, :, side, 1] = by[:, None] + lift
                    else:
                        v[:, :, side, 0] = bx[:, None] + along * 0.5 + lift
                        v[:, :, side, 1] = by[:, None] + sgn * width[None, :]
                rib.set(v)
                if reed_spec.get("sway"):
                    swaying.append((rib, v.copy(), bh, u))

    film_spec = place.get("film")
    if film_spec:
        gx_n, gy_n = 150, 112
        film_x = np.linspace(POND[0] - POND[2] * 1.02, POND[0] + POND[2] * 1.02, gx_n)
        film_y = np.linspace(POND[1] - POND[3] * 1.02, POND[1] + POND[3] * 1.02, gy_n)
        film_gx, film_gy = np.meshgrid(film_x, film_y)
        film_faces = [(j * gx_n + i, j * gx_n + i + 1, (j + 1) * gx_n + i + 1, (j + 1) * gx_n + i)
                      for j in range(gy_n - 1) for i in range(gx_n - 1)]
        film_cols = np.ones((gx_n * gy_n, 4), dtype=np.float32)
        film_cols[:, 3] = 0.0
        film_glass = ws._make(f"{name}_film", np.stack([film_gx, film_gy, np.full_like(film_gx, 0.034)], axis=-1).reshape(-1, 3),
                              film_faces, ws.soft_glass_material(f"{name}_film_glass", "f6dc86" if place.get("thin_film") else "f2cf6e"), film_cols)
        film_mark = c.empty(f"{name}.film_edge")
        mirror_cols = np.ones((gx_n * gy_n, 4), dtype=np.float32)
        mirror_cols[:, 3] = 0.0
        mirror_glass = None
        if place.get("mirror"):  # the water the film has calmed turns glassy and shows the pale sky
            mirror_glass = ws._make(f"{name}_mirror", np.stack([film_gx, film_gy - 40.0, np.full_like(film_gx, 0.033)], axis=-1).reshape(-1, 3),
                                    film_faces, ws.soft_glass_material(f"{name}_mirror_glass", "e6f0f4"), mirror_cols)
            mirror_glass.location = (0.0, 40.0, 0.0)  # its middle lies farther away, so that the gold film is drawn over it
        film_inside = 1 - ws.smooth(np.hypot((film_gx - POND[0]) / POND[2], (film_gy - POND[1]) / POND[3]), 0.9, 0.985)

    oak_spec = place.get("oak")
    if oak_spec:
        size = float(oak_spec.get("size", 6.0))
        ox, oy = oak_spec["at"]
        big = c.card(f"{name}_oak_near", size, size, _cutout(textures, "oak_0"), location=(ox, oy, size / 2))
        big.visible_shadow = False
        c.empty(f"{name}.trunk", (ox + 0.05, oy, 0.9))

    dot_spec = place.get("dots")
    if dot_spec:
        dot_ink = c.flat_material(f"{name}_dot_ink", "7a5a1a")
        dot_gold = c.flat_material(f"{name}_dot", "e8b84a")
        for k in range(int(dot_spec.get("n", 5))):
            dx_ = dot_spec["at"][0] + (k - (int(dot_spec.get("n", 5)) - 1) / 2) * dot_spec.get("gap", 0.14)
            r_ = float(dot_spec.get("r", 0.03))
            c.cylinder(f"{name}_dot_ink{k}", r_ * 1.25, r_ * 0.9, (dx_, dot_spec["at"][1], 0.036), dot_ink, segments=14).visible_shadow = False
            c.cylinder(f"{name}_dot{k}", r_, r_ * 0.9, (dx_, dot_spec["at"][1] - 0.002, 0.039), dot_gold, segments=14).visible_shadow = False

    leaf_spec = place.get("leaves")
    leaf_cards, under = [], {}
    if leaf_spec:
        lrng = random.Random(int(leaf_spec.get("seed", 1)))
        leaf_mat = c.image_material(f"{name}_leaf", textures / "clapham_pond_leaf.png", flat=True)
        for k in range(int(leaf_spec.get("count", 6))):
            card = c.card(f"{name}_leaf{k}", 1.0, 1.0, leaf_mat)
            card.visible_shadow = False
            leaf_cards.append((card, lrng.random(), lrng.uniform(0.7, 1.3), lrng.random(), lrng.uniform(-1, 1)))
            if leaf_spec.get("float"):
                shade = c.image_material(f"{name}_leaf_under", textures / "clapham_pond_leaf.png", flat=True, strength=0.25)
                under[k] = c.card(f"{name}_leaf_under{k}", 1.0, 1.0, shade)
                under[k].visible_shadow = False

    mirror_sheet = strokes = None
    if calm is not None:
        ripple = place.get("ripples", {})
        count = int(ripple.get("n", 420))
        srng = np.random.default_rng(int(ripple.get("seed", 17)))
        # Spread evenly over the pond: a jittered sunflower pattern.
        k = np.arange(count) + 0.5
        rr = np.sqrt(k / count) * 0.93
        th = k * 2.39996 + srng.uniform(-0.25, 0.25, count)
        homes = np.stack([POND[0] + POND[2] * rr * np.cos(th), POND[1] + POND[3] * rr * np.sin(th)], axis=1)
        strokes = ws.Strokes(name, homes, float(ripple.get("size", 1.0)))
        mirror_sheet = ws.MirrorSheet(f"{name}_calm", POND[0] - POND[2], POND[0] + POND[2], POND[1] - POND[3], POND[1] + POND[3])
        sides = ((-7.5, 7.0, 9.0, 0), (8.6, 6.0, 8.6, 1), (-3.0, 15.0, 8.5, 2), (4.5, 13.5, 7.5, 0), (10.0, 19.0, 9.5, 2),
                 (-9.0, 19.0, 9.0, 1), (0.5, 24.0, 10.0, 1), (-14.0, 26.0, 10.0, 0))
        stood = [(x, y, size, f) for k_, (x, y, size, f) in enumerate(sides)
                 if place.get("trees", "all") == "all" and k_ not in place.get("skip_oaks", ())]
        stood += [(*o["at"], float(o.get("size", 6.0)), int(o.get("file", 0))) for o in place.get("oaks", ())]
        reflectors = [ws.card_reflector(textures / f"clapham_pond_oak_{f}.png", y, x, size, 0.0, size, ((88, 118, 138), 0.22))
                      for x, y, size, f in stood]
        if far_stuff != "none":
            reflectors += [ws.card_reflector(textures / "clapham_pond_treeline.png", 41.0, x, 60.0, 0.0, 9.4, ((140, 160, 170), 0.3))
                           for x in (-60.0, 0.0, 60.0)]
        inside = 1 - ws.smooth(np.hypot((mirror_sheet.x - POND[0]) / POND[2], (mirror_sheet.y - POND[1]) / POND[3]), 0.965, 0.995)

    if place.get("gold_edge"):  # opt-in: a thin gold line round the smooth water, the edge of the film of oil
        spec_g = place["gold_edge"]
        cx_, cy_, rx_, ry_ = spec_g["oval"]
        turns = np.linspace(0, math.tau, 145)
        wob = 1 + 0.025 * np.sin(5 * turns + 1.0) + 0.015 * np.sin(11 * turns)
        line_ = np.stack([cx_ + rx_ * wob * np.cos(turns), cy_ + ry_ * wob * np.sin(turns)], axis=1)
        for label, half_w, colour, lift in (("shade", 0.6, "a9761e", 0.052), ("lit", 0.36, "ffd860", 0.055)):
            rib = ws.Ribbons(f"{name}_gold_{label}", 1, len(turns), c.flat_material(f"{name}_gold_{label}", colour))
            wide_ = float(spec_g.get("width", 0.1)) * half_w
            v_ = np.empty((1, len(turns), 2, 3))
            radial = np.stack([np.cos(turns), np.sin(turns)], axis=1)
            v_[0, :, 0, :2], v_[0, :, 1, :2], v_[0, :, :, 2] = line_ - radial * wide_, line_ + radial * wide_, lift
            rib.set(v_)

    glass_spec = place.get("glass") if calm is not None else None
    pane = None
    if glass_spec:  # opt-in: all the water is painted pixel by pixel instead (see glass_water)
        mirror_sheet.obj.hide_render = True
        pane = gw.Sheet(f"{name}_glass", [(POND[0] - POND[2], POND[1] - POND[3], 0.037), (POND[0] + POND[2], POND[1] - POND[3], 0.037),
                                          (POND[0] + POND[2], POND[1] + POND[3], 0.037), (POND[0] - POND[2], POND[1] + POND[3], 0.037)])
        leaf_picture = gw.texture(textures / "clapham_pond_leaf_floating.png")
        floating = c.image_material(f"{name}_leaf_floating", textures / "clapham_pond_leaf_floating.png", flat=True)
        for card_, *_ in leaf_cards:
            card_.data.materials[0] = floating
        jitter = np.random.default_rng(41)
        chop_homes = [(gx_ + jitter.uniform(-0.07, 0.07), gy_ + jitter.uniform(-0.04, 0.04))
                      for j_, gy_ in enumerate(np.arange(6.3, 9.4, 0.11))
                      for gx_ in np.arange(glass_spec["oval"][0] - 0.95, glass_spec["oval"][0] + 0.95, 0.16) + 0.08 * (j_ % 2)]
        flecks = [(float(jitter.uniform(0, math.tau)), float(jitter.uniform(1.04, 1.34)), float(jitter.uniform(10, 34)),
                   float(jitter.uniform(1.0, 2.4))) for _ in range(40)]

    def paint_glass(t):
        eye = gw.View(pane)
        x, y, hit = eye.on_level(0.037)
        cx, cy, rx, ry = glass_spec["oval"]
        theta = np.arctan2((y - cy) / ry, (x - cx) / rx)
        field = (np.hypot((x - cx) / rx, (y - cy) / ry) - 1) * min(rx, ry)
        out = eye.pixels_from(field)
        inside, edge = gw.ragged(eye, out, theta, t, 96.0)
        inside = inside * hit
        # open water: paler far off, deeper close by, so that the pond goes back into the distance
        water = np.stack([np.interp(y, (6.4, 7.1, 7.9, 9.2), col) for col in ((52, 66, 84, 118), (94, 112, 134, 166),
                                                                              (118, 138, 158, 186))], axis=-1)

        def field_at(px, py):
            return (math.hypot((px - cx) / rx, (py - cy) / ry) - 1) * min(rx, ry)

        water, _ = gw.chop(water, np.ones_like(field), eye, chop_homes, 0.037, field_at, t)

        az, down = eye.angles()
        high = -down  # the height in the sky that the mirror shows at this pixel
        az = az + 0.22 * np.sin(high * 1.9 + 2.0 * t) + 0.12 * np.sin(high * 4.3 - 1.3 * t)  # a slow glassy waver
        stops = [s_[0] for s_ in GLASS_SKY]
        rgb = np.stack([np.interp(high, stops, [s_[1][i_] for s_ in GLASS_SKY]) for i_ in range(3)], axis=-1)
        # the pale sky's clouds, drawn out into level strokes by the water
        for az0, el0, half, thick, strength in glass_spec.get("streaks", ()):
            d = np.maximum(np.abs(high - el0 - 0.25 * np.sin(az * 0.5 + az0)) - thick * np.clip(1 - ((az - az0 - 0.4 * t) / half) ** 2, 0, 1),
                           np.abs(az - az0 - 0.4 * t) - half)
            soft = np.clip(0.5 - eye.pixels_from(d) / 14.0, 0, 1)  # drawn out by the water, with no cut edge
            rgb = gw.over(rgb, (196, 220, 230), soft * strength)
        # the oil is very thin: faint rainbow bands, like a soap film, over part of the calm water and with no outline
        film = glass_spec.get("film")
        if film:
            fx, fy = (x - cx) / rx, (y - cy) / ry
            warp = fy + 0.55 * fx + 0.13 * np.sin(fx * 4.0 + 0.5 * t) + 0.08 * np.sin(fy * 7.0 - 0.4 * t + 1.0)
            patchy = np.clip(1 - np.hypot((fx - film["at"][0] - 0.05 * t) / film["size"][0], (fy - film["at"][1]) / film["size"][1]), 0, 1)
            fade = np.clip(patchy * 2.2, 0, 1) * film.get("strength", 0.42)
            for k_, colour in enumerate(((236, 160, 200), (244, 214, 140), (150, 224, 186), (150, 184, 246),
                                         (226, 168, 226), (240, 220, 156), (146, 220, 208))):
                band = np.clip(1.5 - np.abs(warp * 9.0 - (k_ - 3) * 1.25) * 2.0, 0, 1)
                rgb = gw.over(rgb, colour, band * fade)
        rgb = gw.over(rgb, water, edge * 0.8)  # the mirror fades into the water round it

        for card_, *_ in leaf_cards:  # each floating leaf lies on the mirror: its soft image under it and a waterline
            m = np.array(card_.matrix_world)
            back = np.linalg.inv(m)
            lx = back[0, 0] * (x - m[0, 3]) + back[0, 1] * (y - m[1, 3])
            lz = back[2, 0] * (x - m[0, 3]) + back[2, 1] * (y - m[1, 3])
            picture, cover = gw.sample(leaf_picture, lx + 0.5, lz + 0.5)
            solid = cover > 0.5
            if not solid.any():
                continue
            height = solid.shape[0]
            row = np.arange(height)[:, None]
            # the lowest point of the leaf in each column of the picture: it is mirrored about that line
            low = np.where(solid.any(axis=0), height - 1 - np.argmax(solid[::-1], axis=0), -1)
            below = (row - low[None, :]).astype(float) / eye.k  # in the 540x960 units the Shot is composed in
            source = np.clip(np.round(low[None, :] - (row - low[None, :]) / 0.8).astype(int), 0, height - 1)
            shift = np.round((2.6 * np.sin(eye.v * 0.34 + 3.1 * t) + 1.2 * np.sin(eye.v * 0.8 - 2.0 * t))
                             * np.clip(below / 30, 0, 1) * eye.k).astype(int)
            column = np.clip(np.arange(solid.shape[1])[None, :] + shift, 0, solid.shape[1] - 1)
            from_column = low[column]
            source = np.clip(np.round(from_column - (row - low[None, :]) / 0.8).astype(int), 0, height - 1)
            image = picture[source, column]
            seen = cover[source, column] * ((below > 0) & (low[None, :] >= 0) & (from_column >= 0))
            span = max(1.0, (np.nonzero(solid.any(axis=1))[0][-1] - np.nonzero(solid.any(axis=1))[0][0]) / eye.k)
            fade = np.clip(1 - below / (span * 0.8), 0, 1) * (0.78 + 0.22 * np.sin(below * 0.55 + 2.0 * t))
            soft = seen.copy()
            for step in (2, 4):  # softened sideways, as moving water smears it
                n = int(round(step * eye.k))
                soft += np.roll(seen, n, axis=1) + np.roll(seen, -n, axis=1)
            seen = soft / 5
            rgb = gw.over(rgb, image * 0.62 + np.array((34, 74, 104)) * 0.38, np.clip(seen * fade * 1.05, 0, 1))
            # the waterline: the water stands up a little where it meets the leaf
            n = max(1, int(round(1.8 * eye.k)))
            ring = np.zeros_like(cover)
            for dy, dx in ((n, 0), (-n, 0), (0, n), (0, -n), (n, n), (n, -n)):
                ring = np.maximum(ring, np.roll(cover, (dy, dx), axis=(0, 1)))
            ring = np.clip(ring - cover, 0, 1)
            lower = np.clip((row / eye.k - np.nonzero(solid.any(axis=1))[0].mean() / eye.k) / (span * 0.35), 0, 1)
            broken = np.clip(0.75 + 0.6 * np.sin(eye.u * 0.16 + 2.5 * t) * np.sin(eye.u * 0.053 + eye.v * 0.07), 0, 1)
            rgb = gw.over(rgb, (178, 214, 228), ring * lower * broken * 0.8)
            u0, v0 = eye.project((m[0, 3], m[1, 3], 0.037))
            wide = eye.project((m[0, 3] + 0.5 * np.linalg.norm(m[:3, 0]), m[1, 3], 0.037))[0] - u0
            # short level ripples that the leaf's edge has stirred
            touches = [(u0 + o * wide, v0 + d * wide + 1.5 * math.sin(4 * t + o * 7), w * wide, h) for o, d, w, h in
                       ((-1.02, 0.12, 0.3, 1.5), (1.04, 0.3, 0.26, 1.4))]
            rgb = gw.dashes(rgb, eye, touches, (196, 224, 236), 0.9)
        rgb = water * (1 - inside[..., None]) + rgb * inside[..., None]
        spray = []
        for q, r, half, thick in flecks:  # level slivers of light where the mirror breaks up
            u_, v_ = eye.project((cx + rx * r * math.cos(q), cy + ry * r * math.sin(q), 0.037))
            spray.append((u_, v_, half, thick))
        rgb = gw.dashes(rgb, eye, spray, (176, 210, 226), 0.75)
        spots = [(*eye.project((cx + ox * rx, cy + oy * ry, 0.037)), size) for ox, oy, size in glass_spec.get("glints", ())]
        rgb = gw.glints(rgb, eye, spots, t, inside)
        pane.paint(rgb, hit.astype(float))

    dusk_mat = dusk_card = None
    if place.get("dusk") is not None:
        dusk_mat = ws.glass_material(f"{name}_dusk", 0.0, "ff9a3c")
        dusk_card = c.card(f"{name}_dusk", 3.0, 5.5, dusk_mat)
        dusk_card.visible_shadow = False

    wash_card = wash_colour = None
    if place.get("wash"):  # opt-in: a clear glass before the lens that multiplies the light, for time passing
        mat = bpy.data.materials.new(f"{name}_wash")
        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        clear = nodes.new("ShaderNodeBsdfTransparent")
        mat.node_tree.links.new(clear.outputs[0], nodes["Material Output"].inputs["Surface"])
        mat.surface_render_method = "BLENDED"
        wash_colour = clear.inputs["Color"]
        wash_card = c.card(f"{name}_wash", 3.0, 5.5, mat)
        wash_card.visible_shadow = False
    orbs = []
    for k, spec_b in enumerate(place.get("orbs", ())):
        mat = ws.glass_material(f"{name}_orb{k}", 1.0, spec_b.get("colour", "ffffff"))
        verts = [(math.cos(math.tau * i / 40), 0.0, math.sin(math.tau * i / 40)) for i in range(40)]
        disc = c.mesh_object(f"{name}_orb{k}", verts, [tuple(range(40))], mat)
        disc.visible_shadow = False
        orbs.append((spec_b, disc, next(n_ for n_ in mat.node_tree.nodes if n_.type == "MIX_SHADER").inputs["Fac"]))

    def before_lens(t):
        bpy.context.view_layer.update()  # the camera was just aimed; read its new pose
        cam_obj = bpy.context.scene.camera
        world = cam_obj.matrix_world
        rot = world.to_3x3()
        right, up, ahead = rot.col[0], rot.col[1], -rot.col[2]
        turn = Matrix([[right[i], ahead[i], up[i]] for i in range(3)]).to_4x4()
        if wash_card is not None:
            wash_colour.default_value = tuple(c.track(place["wash"], t)) + (1.0,)
            turn.translation = world.translation + ahead * 0.5
            wash_card.matrix_world = turn
        f = 960.0 * cam_obj.data.lens / 36.0
        for spec_b, disc, fac in orbs:
            u, v = c.track(spec_b["at"], t)
            deep = 0.45
            fac.default_value = float(c.track(spec_b.get("alpha", 1.0), t))
            r = spec_b["r"] / f * deep
            disc.matrix_world = turn
            disc.location = world.translation + ahead * deep + right * ((u - 270) / f * deep) + up * ((480 - v) / f * deep)
            disc.scale = (r, r, r)

    def animate(view):
        t = ws.clock(place, view)
        if wash_card is not None or orbs:
            before_lens(t)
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
            lanes_n = int(film_spec.get("lanes", 9))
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
        crest_ink.hide(soft or calm is not None)
        if calm is not None:  # the bold strokes and the mirror patch take the place of the little crests
            size, run, high, deep = size * 0, run * 0, high * 0, deep * 0
            xk = xc[:, None] + s[None, :] * run[:, None]

            def mask_at(x, y):
                return ws.mirror_mask(calm, x, y, t, float(place.get("calm_soft", 0.16)))

            strokes.set(t * float(place.get("ripples", {}).get("speed", 1.0)), wind, mask_at)
            clouds = [c.track(place["cloud"], t)] if "cloud" in place else []
            if pane is None:
                mirror_sheet.set(view["camera"], mask_at(mirror_sheet.x, mirror_sheet.y) * inside, reflectors, t, clouds)
            crest.hide(True)
        for rib, rest, tall, along in swaying:
            moved = rest.copy()
            gust = 0.6 * math.sin(t * 5.0) + 0.4 * math.sin(t * 8.3 + 1.0)
            moved[:, :, :, 0] += (float(reed_spec["sway"]) * (1 + gust) * along[None, :] ** 2 * tall[:, None] / max(tall.max(), 1e-6))[:, :, None]
            rib.set(moved)
        for card_, spec_o, _ in extra_oaks:
            if spec_o.get("sway"):
                lean = math.radians(float(spec_o["sway"])) * (0.6 + 0.4 * math.sin(t * 4.3 + spec_o["at"][0]))
                size_o = float(spec_o.get("size", 6.0))
                foot = Matrix.Translation((spec_o["at"][0], spec_o["at"][1], 0.0))
                card_.matrix_world = foot @ Matrix.Rotation(lean, 4, "Y") @ Matrix.Translation((0, 0, size_o / 2))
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
            lanes_n = int(film_spec.get("lanes", 9))
            pitch = (yb - ya) / max(1, lanes_n - 1)
            hold = POND[0] + POND[2] * 0.96  # the film stops at the bank and bunches there
            fr_c = min(fr, hold)
            wavy = 0.08 * np.sin(film_gy * 3.1 + 0.7 * t) + 0.05 * np.sin(film_gy * 7.3 + 1.0)
            in_x = ws.smooth(film_gx, fl - 0.35 + wavy, fl + 0.45 + wavy) * (1 - ws.smooth(film_gx, fr_c - 0.1 + wavy, fr_c + 0.25 + wavy))
            in_y = ws.smooth(film_gy, POND[1] + ya - 0.3, POND[1] + ya + 0.3) * (1 - ws.smooth(film_gy, POND[1] + yb - 0.3, POND[1] + yb + 0.3))
            lane = 0.5 + 0.5 * np.sin((film_gy - POND[1] - ya) / pitch * math.tau + 1.7 * np.sin(film_gx * 1.3 + 0.4 * t))
            thin = ws.smooth(lane, 0.15, 0.7)
            body = fill + (1 - fill) * thin
            if film_spec.get("sheen"):  # one soft sheen: no lanes, only a slow shimmer; it spreads as left/right/fill change
                lane = 0.75 + 0.25 * np.sin(film_gx * 2.1 + film_gy * 3.3 + 0.6 * t)
                body = np.full_like(film_gx, max(fill, 0.05))
            pile = 1 + 0.9 * np.exp(-((film_gx - fr_c) / 0.45) ** 2) * (fr >= hold - 0.6)
            cover = np.clip(in_x * in_y * film_inside * body, 0, 1)
            strength = float(film_spec.get("strength", 1.0))
            alpha = np.clip((0.2 if faint else 0.36) * strength * cover * pile * (0.75 + 0.25 * lane), 0, (0.45 if faint else 0.82) * max(1.0, strength))
            film_cols[:, 3] = alpha.ravel()
            film_glass.data.color_attributes["Col"].data.foreach_set("color", film_cols.ravel())
            film_glass.data.update()
            if mirror_glass is not None:
                sky_gradient = np.clip((film_gy - POND[1] + POND[3]) / (2 * POND[3]), 0, 1)
                mirror_cols[:, 3] = np.clip((0.3 if film_spec.get("sheen") else 0.5) * cover * (0.45 + 0.55 * sky_gradient), 0, 0.7).ravel()
                mirror_glass.data.color_attributes["Col"].data.foreach_set("color", mirror_cols.ravel())
                mirror_glass.data.update()
            film_mark.location = (min(fr, POND[0] + POND[2]), POND[1], 0.03)
        for k, (card, phase, spd, hop, spin) in enumerate(leaf_cards):
            x0, x1 = leaf_spec.get("x", (-4.0, 6.0))
            y0, y1 = leaf_spec.get("y", (4.0, 7.0))
            u = leaf_spec.get("phase", phase) + t * leaf_spec.get("speed", 1.4) * spd / (x1 - x0)
            if leaf_spec.get("once"):  # one crossing: they start in a loose flock and stop where they land
                u = min(phase * 0.45 + t * leaf_spec.get("speed", 1.4) * spd / (x1 - x0), 0.8 + 0.2 * ((k * 0.61) % 1.0))
            else:
                u %= 1.0
            lx = x0 + (x1 - x0) * u
            ly = y0 + (y1 - y0) * ((k * 0.37 + 0.1) % 1.0)
            lz = 0.04 + leaf_spec.get("lift", 0.0) + 0.16 * abs(math.sin(t * 3.0 * spd + hop * 6))
            if leaf_spec.get("spread_z"):
                lz += leaf_spec["spread_z"] * ((k * 0.53 + 0.2) % 1.0)
            if leaf_spec.get("once"):  # comes to rest on the ground
                settle = float(ws.smooth(u, 0.55, 0.8))
                lz = lz * (1 - settle) + 0.05 * settle
                spin *= 1 - settle
            size_l = leaf_spec.get("size", 0.16)
            cam = view["camera"]
            yawl = math.atan2(cam.x - lx, -(cam.y - ly))
            card.matrix_world = (Matrix.Translation((lx, ly, lz)) @ Matrix.Rotation(yawl, 4, "Z")
                                 @ Matrix.Rotation(t * 5.0 * spin + hop * 6, 4, "Y") @ Matrix.Scale(size_l, 4))
            if leaf_spec.get("float"):  # flat on the water, turning slowly, with its reflection under it
                flat = Matrix.Rotation(0.5 + t * 0.5 * spin, 4, "Z") @ Matrix.Rotation(math.radians(-90), 4, "X")
                lx = x0 + (x1 - x0) * u
                height = 0.075 if pane is None else 0.0385  # on the painted water the leaf lies in it, not over it
                card.matrix_world = Matrix.Translation((lx, ly, height)) @ flat @ Matrix.Scale(size_l, 4)
                under[k].matrix_world = Matrix.Translation((lx + 0.02, ly - 0.07, 0.048)) @ flat @ Matrix.Scale(size_l, 4)
        if pane is not None:
            for spare in under.values():  # the leaf's contact is painted on the water itself
                spare.hide_render = True
            strokes.dark.hide(True)
            strokes.pale.hide(True)
            paint_glass(t)
        if dusk_card is not None:
            amount = float(c.track(place.get("dusk", 0.0), t))
            next(n_ for n_ in dusk_mat.node_tree.nodes if n_.type == "MIX_SHADER").inputs["Fac"].default_value = 0.34 * amount
            bpy.context.view_layer.update()  # the camera was just aimed; read its new pose
            cam_obj = bpy.context.scene.camera
            rot = cam_obj.matrix_world.to_3x3()
            columns = (rot.col[0], -rot.col[2], rot.col[1])
            frame = Matrix([[columns[0][i], columns[1][i], columns[2][i]] for i in range(3)]).to_4x4()
            frame.translation = cam_obj.matrix_world.translation + (-rot.col[2]) * 0.5
            dusk_card.matrix_world = frame

        have = radius > 0.05
        for part in (glass, gloss, streaks):
            part.hide(not have)
        marker.location = (centre_p[0], centre_p[1], 0.03)
        if have:
            wob = lambda a_: 1 + 0.05 * np.sin(2 * a_ + 0.4 * t) + 0.03 * np.sin(5 * a_ - 0.9 * t + 1.0)
            glass.disc(centre_p, wide * radius * 1.1, radius * 1.1, 0.032, wobble=wob)
            gloss.disc((centre_p[0] - 0.2 * wide * radius, centre_p[1] + 0.15 * radius), 0.5 * wide * radius, 0.3 * radius, 0.034, wobble=wob)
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
