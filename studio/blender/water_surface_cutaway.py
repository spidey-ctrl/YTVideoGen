"""Asset: water_surface_cutaway, the Mechanism picture for moving water and an oil film.

One flat, ink-outlined, shaded-in-bands drawing of water that is animated frame by frame: the
shapes are meshes whose points are recomputed every frame from a wave formula, so the surface
really travels. It has two views, chosen by `view`:

    "side"  a see-through slice (a glass tank) seen from the side, the surface line across it.
            Tiny wind ripples at the left grow into rounded waves at the right. A thin gold film
            can lie on the surface; the water under it is flat and smooth. Faces -y (the camera's
            side); the slice is 2.0 m wide, the water 0.9 m deep, the surface at z = 0.
    "top"   the same water seen from straight above (camera over it looking down), dark blue with
            small pale crests drifting downwind (+x). A gold drop lands in the middle and a gold
            film spreads out from it, wiping the crests smooth; gold dots inside it push apart.

Place settings (times are seconds from the start of the Shot; "keys" means one value or
[[seconds, value], ...] eased between):

    view     "side" (default) or "top"
    at       [x, y, z] where the middle of the surface stands (default 0, 0, 0)
    span     seconds. If given, the picture's own clock is span x the share of the Shot gone by, so
             that a Shot that runs longer than planned still shows its planned motion
    lambda_max  longest wavelength in metres at the right (default 0.435)
    ripple   keys: height in metres of the wind ripples at the left of a side view (default 0.006)
    wave     keys: height of the waves at the right (default 0.07). In between they grow smoothly
    film     keys: side view [x0, x1], the film's two ends in metres from the middle (default none);
             top view: the film's radius in metres (default 0)
    dots     number of gold dots riding on the film (default 0)
    arrows   keys 0..1: size of the gold push arrows beside the dots (default 0)
    leaf     keys: x of a small leaf floating on the surface (side view; default none)
    rough    keys 0..1: how many crests the top view shows outside the film (default 1)
    drop     seconds at which the gold drop lands (top view; default none)
    streaks  {"lanes": [z, ...], "speed": 0.9, "length": 0.5, "seed": 1}: long flat pale wind streaks that run
             left to right just above the surface and the film (side view; a drawn stand-in for air_marks
             wisps, which cannot be stretched). Over the film the water under them stays flat
    glass    false leaves out the front pane and its frame (side view)

It publishes empties, updated every frame, for air_marks:
    <name>.film_left  <name>.film_right  <name>.film_middle    the film's ends on the surface (side)
    <name>.surface    the middle of the surface

The shared helper classes below (Ribbons, Fans, Instances, flat_vertex_material) are reused by
derwent_water.
"""

import math
import random

import bpy
import numpy as np

import common as c

W, DEPTH, SKY_H = 2.0, 0.55, 0.5
COLUMNS = 220
INK, GOLD, GOLD_LIGHT, GOLD_DARK = "140f12", "f0bd22", "ffe790", "a8700a"


def smooth(x, a, b):
    u = np.clip((np.asarray(x, dtype=float) - a) / (b - a), 0.0, 1.0)
    return u * u * (3 - 2 * u)


def flat_vertex_material(name):
    """A flat emission colour read from the mesh's 'Col' vertex colours."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    colour = nodes.new("ShaderNodeVertexColor")
    colour.layer_name = "Col"
    emission = nodes.new("ShaderNodeEmission")
    links.new(colour.outputs["Color"], emission.inputs["Color"])
    links.new(emission.outputs[0], nodes["Material Output"].inputs["Surface"])
    return mat


def glass_material(name, opacity, colour="ffffff"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    emission = nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = c.rgb(colour)
    clear = nodes.new("ShaderNodeBsdfTransparent")
    mix = nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = opacity
    links.new(clear.outputs[0], mix.inputs[1])
    links.new(emission.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], nodes["Material Output"].inputs["Surface"])
    mat.surface_render_method = "BLENDED"
    return mat


def soft_glass_material(name, colour):
    """Translucent colour whose opacity is the vertex colour's alpha ('Col'), so an edge can fade to nothing."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    vertex = nodes.new("ShaderNodeVertexColor")
    vertex.layer_name = "Col"
    emission = nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = c.rgb(colour)
    clear = nodes.new("ShaderNodeBsdfTransparent")
    mix = nodes.new("ShaderNodeMixShader")
    links.new(vertex.outputs["Alpha"], mix.inputs["Fac"])
    links.new(clear.outputs[0], mix.inputs[1])
    links.new(emission.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], nodes["Material Output"].inputs["Surface"])
    mat.surface_render_method = "BLENDED"
    return mat


class SoftFilm:
    """The oil: a thin glossy pale-gold sheen. A disc of `rings` x `rim` points whose opacity is `opacity` in the
    middle and fades to nothing at the edge, so it has a soft edge, shows the water through it and no outline.
    set() takes the points (rings + 1, rim, 3), the first row being the middle."""

    def __init__(self, name, rings, rim, colour, opacity, core=0.45):
        self.rings, self.rim = rings, rim
        r = np.linspace(0, 1, rings + 1)
        alpha = opacity * (1 - smooth(r, core, 1.0))
        colours = np.ones((rings + 1, rim, 4), dtype=np.float32)
        colours[..., 3] = alpha[:, None]
        faces = [(i * rim + k, i * rim + (k + 1) % rim, (i + 1) * rim + (k + 1) % rim, (i + 1) * rim + k)
                 for i in range(rings) for k in range(rim)]
        self.obj = _make(name, np.zeros(((rings + 1) * rim, 3)), faces, soft_glass_material(name, colour), colours.reshape(-1, 4))

    def set(self, verts):
        _push(self.obj, np.asarray(verts).reshape(-1, 3))

    def disc(self, centre, rx, ry, z, angles=None, wobble=None):
        """Fill the film as an ellipse (radii rx, ry) about centre; z is a number or a function of (x, y)."""
        a = np.linspace(0, math.tau, self.rim, endpoint=False)
        k = np.linspace(0, 1, self.rings + 1)[:, None]
        wob = 1.0 if wobble is None else wobble(a)[None, :]
        x = centre[0] + rx * k * np.cos(a)[None, :] * wob
        y = centre[1] + ry * k * np.sin(a)[None, :] * wob
        h = z(x, y) if callable(z) else np.full_like(x, z)
        self.set(np.stack([x, y, h], axis=-1))

    def hide(self, hidden=True):
        self.obj.hide_render = hidden


def _make(name, verts, faces, mat, colours=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(np.asarray(verts, dtype=float).reshape(-1, 3).tolist(), [], faces)
    mesh.materials.append(mat)
    if colours is not None:
        layer = mesh.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        layer.data.foreach_set("color", np.asarray(colours, dtype=np.float32).ravel())
    obj = c.link(bpy.data.objects.new(name, mesh))
    obj.visible_shadow = False
    return obj


def _push(obj, verts):
    obj.data.vertices.foreach_set("co", np.asarray(verts, dtype=np.float32).ravel())
    obj.data.update()


class Ribbons:
    """`count` ribbons of `points` points each. A ribbon is a strip between two sides, so
    set() takes an array of shape (count, points, 2, 3): the two edge points at each place."""

    def __init__(self, name, count, points, mat, colours=None):
        self.count, self.points = count, points
        faces = [(b + 2 * j, b + 2 * j + 1, b + 2 * j + 3, b + 2 * j + 2)
                 for i in range(count) for b in [i * points * 2] for j in range(points - 1)]
        self.obj = _make(name, np.zeros((count * points * 2, 3)), faces, mat, colours)

    def set(self, verts):
        _push(self.obj, verts)

    def hide(self, hidden=True):
        self.obj.hide_render = hidden


class Fans:
    """`count` filled outlines of `rim` points each, as triangle fans about a centre point.
    set() takes the rim points (count, rim, 3) and the centres (count, 3)."""

    def __init__(self, name, count, rim, mat, colours=None):
        self.count, self.rim = count, rim
        faces = [(b + rim, b + k, b + (k + 1) % rim) for i in range(count) for b in [i * (rim + 1)] for k in range(rim)]
        self.obj = _make(name, np.zeros((count * (rim + 1), 3)), faces, mat, colours)

    def set(self, rims, centres):
        rims = np.asarray(rims).reshape(self.count, self.rim, 3)
        centres = np.asarray(centres).reshape(self.count, 1, 3)
        _push(self.obj, np.concatenate([rims, centres], axis=1))

    def hide(self, hidden=True):
        self.obj.hide_render = hidden


DISC = np.array([(math.cos(a), math.sin(a)) for a in (math.tau * k / 16 for k in range(16))])
ARROW = np.array([(-0.5, -0.17), (0.08, -0.17), (0.08, -0.46), (0.5, 0.0), (0.08, 0.46), (0.08, 0.17), (-0.5, 0.17)])
ARROW_FACES = [(0, 1, 5, 6), (2, 3, 4)]
LEAF = np.array([(-0.5, 0), (-0.3, 0.14), (0.0, 0.2), (0.3, 0.12), (0.52, 0.0), (0.3, -0.07), (0.0, -0.09),
                 (-0.3, -0.06)])


class Instances:
    """Copies of one flat shape (`local`, points in a plane, with `faces`), each moved, turned and
    scaled every frame. plane "xz" stands in the picture (y is fixed); "xy" lies flat (z is fixed)."""

    def __init__(self, name, local, faces, count, mat, plane):
        self.local, self.count, self.plane = np.asarray(local, dtype=float), count, plane
        size = len(local)
        all_faces = [tuple(b + i for i in face) for k in range(count) for b in [k * size] for face in faces]
        self.obj = _make(name, np.zeros((count * size, 3)), all_faces, mat)

    def set(self, centres, angles, scales, fixed):
        """centres (count, 2) in the plane, angles in radians, scales (metres), fixed axis value."""
        centres = np.asarray(centres, dtype=float).reshape(self.count, 2)
        angles = np.broadcast_to(np.asarray(angles, dtype=float), (self.count,))
        scales = np.broadcast_to(np.asarray(scales, dtype=float), (self.count,))
        ca, sa = np.cos(angles)[:, None], np.sin(angles)[:, None]
        px = self.local[None, :, 0] * scales[:, None]
        py = self.local[None, :, 1] * scales[:, None]
        a = centres[:, 0:1] + px * ca - py * sa
        b = centres[:, 1:2] + px * sa + py * ca
        fixed = np.broadcast_to(np.asarray(fixed, dtype=float), a.shape)
        if self.plane == "xz":
            verts = np.stack([a, fixed, b], axis=-1)
        else:
            verts = np.stack([a, b, fixed], axis=-1)
        _push(self.obj, verts)

    def hide(self, hidden=True):
        self.obj.hide_render = hidden


def clock(place, view):
    return view["p"] * place["span"] if "span" in place else view["t"]


def _room(name, at, mats, wall=0.5, plain=False):
    """What the tank stands in: a tiled back wall lit from the upper left, a wooden shelf under the
    tank that sticks out toward the viewer, a soft pool of light, and a glass back to the tank."""
    rng = np.random.default_rng(3)
    cols, rows = 24, 22
    tw, th, gap = 3.6 / cols, 2.6 / rows, 0.006
    verts, faces, colours = [], [], []
    base = np.array([c.rgb("e8dcc0")[:3], c.rgb("cfe0d8")[:3]])
    for j in range(rows):
        for i in range(cols):
            x0, z0 = -1.8 + i * tw + (0 if plain else gap), -1.2 + j * th + (0 if plain else gap)
            x1, z1 = x0 + tw - (0 if plain else 2 * gap), z0 + th - (0 if plain else 2 * gap)
            tint = base[0] if (plain or rng.random() < 0.75) else base[1]
            tint = tint * rng.uniform(0.93, 1.04)
            for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1)):
                light = 1.12 - 0.22 * math.hypot((x + 0.9) / 2.2, (z - 0.9) / 2.0)
                shade = np.clip(light, 0.45, 1.15)
                colours.append(tuple(np.clip(tint * shade, 0, 1)) + (1.0,))
                verts.append((x + at[0], at[1] + wall, z + at[2]))
            k = len(verts) - 4
            faces.append((k, k + 1, k + 2, k + 3))
    _make(f"{name}_tiles", verts, faces, flat_vertex_material(f"{name}_tile"), colours)
    if not plain:
      c.box(f"{name}_grout", (3.7, 0.01, 2.7), (at[0], at[1] + wall + 0.02, at[2] + 0.1), c.flat_material(f"{name}_grout", "6d6a5e"), bevel=0)
    # A skirting board along the foot of the wall and a window-light wedge across the tiles.
    c.hull(c.box(f"{name}_skirt", (3.7, 0.06, 0.16), (at[0], at[1] + wall - 0.04, at[2] - 0.78), mats["brass"], bevel=0.01), 0.006)
    light = glass_material(f"{name}_wedge", 0.16, "fffbe8")
    wedge = c.mesh_object(f"{name}_wedge", [(-1.5, wall - 0.05, 1.2), (-0.7, wall - 0.05, 1.2), (0.5, wall - 0.05, -1.1), (-0.3, wall - 0.05, -1.1)],
                          [(0, 1, 2, 3)], light)
    wedge.location = (at[0], at[1], at[2])
    wedge.visible_shadow = False
    # The shelf the tank stands on, its top face running toward the viewer.
    shelf = c.box(f"{name}_shelf", (3.4, 0.9, 0.12), (at[0], at[1] - 0.15, at[2] - DEPTH - 0.06 - 0.055), mats["shelf"], bevel=0.012)
    c.hull(shelf, 0.008)
    c.box(f"{name}_shelf_top", (3.36, 0.86, 0.004), (at[0], at[1] - 0.15, at[2] - DEPTH - 0.055 + 0.003), mats["shelf_top"], bevel=0)
    # Tank back: a faint blue glass sheet, so the air above the water reads as inside the tank.
    c.box(f"{name}_back", (W, 0.004, SKY_H + DEPTH), (at[0], at[1] + 0.2, at[2] + (SKY_H - DEPTH) / 2),
          glass_material(f"{name}_back", 0.10, "9fd4f5"), bevel=0)


def build(textures, place):
    if place.get("view", "side") == "top":
        return _top(place)
    return _side(place)


# ---------------------------------------------------------------------------------------- side view

def _side(place):
    name = place.get("name", "water")
    at = np.array(place.get("at", (0.0, 0.0, 0.0)), dtype=float)
    xs = np.linspace(-W / 2, W / 2, COLUMNS)
    u = (xs + W / 2) / W
    # The wavelength grows to the right; the phase is the running sum of the wave number.
    wavelength = 0.075 + (place.get("lambda_max", 0.435) - 0.075) * u ** 1.1
    phase0 = np.concatenate([[0.0], np.cumsum(math.tau / wavelength[1:] * np.diff(xs))])
    omega = math.tau * 1.15

    mats = {key: c.flat_material(f"{name}_{key}", value) for key, value in {
        "sky": "d8eefa", "sky_low": "eaf7fc", "light": "78bdf4", "mid": "4d9ce2", "deep": "2f78c6",
        "ink": INK, "foam": "e6f6ff", "gold": GOLD, "gold_light": GOLD_LIGHT, "gold_dark": GOLD_DARK,
        "leaf": "6dbb3c", "leaf_dark": "3d7a22", "frame": "2b2226", "brass": "a9772e", "brass_light": "e6b85c", "shelf": "8a5a34", "shelf_top": "b17a47"}.items()}
    glass = glass_material(f"{name}_glass", 0.03)
    glare = glass_material(f"{name}_glare", 0.10)

    _room(name, at, mats, place.get("wall", 1.8), place.get("plain", False))  # the wall stands well back, so a wide lens blurs it

    body_light = Ribbons(f"{name}_light", 1, COLUMNS, mats["light"])
    body_mid = Ribbons(f"{name}_mid", 1, COLUMNS, mats["mid"])
    body_deep = Ribbons(f"{name}_deep", 1, COLUMNS, mats["deep"])
    ink_line = Ribbons(f"{name}_ink", 1, COLUMNS, mats["ink"])
    foam_line = Ribbons(f"{name}_foam", 1, COLUMNS, mats["foam"])
    film_points = 90
    # The oil is a thin glossy sheen: see-through pale gold with a thin gold edge, never a solid slab or an ink outline.
    film_ink = Ribbons(f"{name}_film_ink", 1, film_points, mats["gold"] if place.get("soft") else mats["gold_dark"])
    film_gold = Ribbons(f"{name}_film", 1, film_points, glass_material(f"{name}_film_glass", 0.62, "f6d870"))
    film_shine = Ribbons(f"{name}_film_shine", 1, film_points, glass_material(f"{name}_film_gloss", 0.8, "fff6cc"))
    dot_count = int(place.get("dots", 0))
    dot_rng = random.Random(5)
    dot_u = np.array(sorted(dot_rng.uniform(0.04, 0.96) for _ in range(dot_count))) if dot_count else np.zeros(0)
    dot_ink = Instances(f"{name}_dot_ink", DISC, [tuple(range(16))], max(dot_count, 1), mats["gold_dark"], "xz")
    dot_gold = Instances(f"{name}_dot", DISC, [tuple(range(16))], max(dot_count, 1), mats["gold"], "xz")
    arrow_ink = Instances(f"{name}_arrow_ink", ARROW, ARROW_FACES, 2, mats["gold_dark"], "xz")
    arrow_gold = Instances(f"{name}_arrow", ARROW, ARROW_FACES, 2, mats["gold_light"], "xz")
    leaf_ink = Instances(f"{name}_leaf_ink", LEAF, [tuple(range(8))], 1, mats["ink"], "xz")
    leaf_body = Instances(f"{name}_leaf", LEAF, [tuple(range(8))], 1, mats["leaf"], "xz")
    leaf_vein = Instances(f"{name}_leaf_vein", np.array([(-0.42, 0.0), (0.4, 0.0), (0.4, 0.012), (-0.42, 0.012)]),
                          [(0, 1, 2, 3)], 1, mats["leaf_dark"], "xz")
    if not dot_count:
        dot_ink.hide()
        dot_gold.hide()

    if place.get("glass", True):
        pane_h = DEPTH + SKY_H
        # Glass front, a glare streak and the dark frame round the slice.
        c.box(f"{name}_pane", (W, 0.004, pane_h), (at[0], at[1] - 0.05, at[2] + (SKY_H - DEPTH) / 2), glass, bevel=0)
        for k, (x0, wid) in enumerate(((-0.62, 0.07), (-0.5, 0.025))):
            streak = c.mesh_object(f"{name}_glare{k}", [(x0, -0.052, SKY_H * 0.9), (x0 + wid, -0.052, SKY_H * 0.9),
                                                         (x0 + wid - 0.35, -0.052, -DEPTH * 0.1),
                                                         (x0 - 0.35, -0.052, -DEPTH * 0.1)], [(0, 1, 2, 3)], glare)
            streak.location = (at[0], at[1], at[2])
            streak.visible_shadow = False
        t_f = 0.055
        for label, size, loc in (("left", (t_f, 0.1, DEPTH + SKY_H + t_f), (-W / 2 - t_f / 2, (SKY_H - DEPTH) / 2)),
                                 ("right", (t_f, 0.1, DEPTH + SKY_H + t_f), (W / 2 + t_f / 2, (SKY_H - DEPTH) / 2)),
                                 ("bottom", (W + 2 * t_f, 0.1, t_f), (0, -DEPTH - t_f / 2)),
                                 ("top", (W + 2 * t_f, 0.1, t_f), (0, SKY_H + t_f / 2))):
            beam = c.box(f"{name}_frame_{label}", size, (at[0] + loc[0], at[1] - 0.05, at[2] + loc[1]), mats["brass"], bevel=0.008)
            c.hull(beam, 0.007)
            c.box(f"{name}_frame_hi_{label}", (size[0] * 0.96, 0.004, size[2] * 0.2), (at[0] + loc[0], at[1] - 0.102, at[2] + loc[1] + size[2] * 0.22),
                  mats["brass_light"], bevel=0)

    streak_spec = place.get("streaks")
    if streak_spec:
        lanes = list(streak_spec.get("lanes", [0.08, 0.12, 0.17]))
        streak_points = 24
        streak_ink = Ribbons(f"{name}_streak_ink", len(lanes), streak_points, mats["ink"])
        streak_fill = Ribbons(f"{name}_streak", len(lanes), streak_points, c.flat_material(f"{name}_streak_fill", "cfe9ff"))
        streak_rng = np.random.default_rng(streak_spec.get("seed", 1))
        streak_off = streak_rng.random(len(lanes))
    marks = {label: c.empty(f"{name}.{label}") for label in ("film_left", "film_right", "film_middle", "surface")}

    def surface(t, film):
        amp = c.track(place.get("ripple", 0.006), t) + (c.track(place.get("wave", 0.07), t)
                                                         - c.track(place.get("ripple", 0.006), t)) * u ** 1.5
        theta = phase0 - omega * t
        raw = amp * (np.sin(theta) - 0.22 * np.cos(2 * theta) + 0.30 * np.sin(1.7 * theta + 1.3 - 0.35 * omega * t)
                     + 0.12 * np.sin(3.1 * phase0 + 0.5 * t))
        if film is None:
            return raw, np.zeros_like(xs)
        covered = smooth(xs, film[0] - 0.06, film[0] + 0.06) * (1 - smooth(xs, film[1] - 0.06, film[1] + 0.06))
        return raw * (1 - covered), covered

    def band(strip, top, bottom, y):
        v = np.empty((1, COLUMNS, 2, 3))
        v[0, :, 0, 0] = v[0, :, 1, 0] = xs + at[0]
        v[0, :, :, 1] = at[1] + y
        v[0, :, 0, 2] = at[2] + top
        v[0, :, 1, 2] = at[2] + bottom
        strip.set(v)

    def animate(view):
        t = clock(place, view)
        film = c.track(place.get("film"), t) if "film" in place else None
        if film is not None and film[1] - film[0] < 0.02:
            film = None
        h, covered = surface(t, film)
        depth_decay = lambda d, k: h * math.exp(-k * d)  # waves die away with depth
        bottom_light = -0.12 + depth_decay(0.12, 5.0)
        bottom_mid = -0.30 + depth_decay(0.30, 5.0)
        band(body_light, h, bottom_light, 0.0)
        band(body_mid, bottom_light, bottom_mid, 0.0)
        band(body_deep, bottom_mid, np.full_like(xs, -DEPTH), 0.0)
        band(ink_line, h + 0.0075, h - 0.0075, -0.004)
        band(foam_line, h - 0.011, h - 0.026, -0.006)

        marks["surface"].location = at
        if film is not None:
            fx = np.linspace(film[0], film[1], film_points)
            fh = np.interp(fx, xs, h)
            bulge = 1 - (2 * np.linspace(0, 1, film_points) - 1) ** 8
            v = np.empty((1, film_points, 2, 3))
            thick = 0.25 + 0.75 * bulge
            for strip, top, bot, y in ((film_ink, 0.016, -0.004, -0.009), (film_gold, 0.012, 0.0, -0.011),
                                       (film_shine, 0.010, 0.006, -0.013)):
                v[0, :, :, 0] = (fx + at[0])[:, None]
                v[0, :, :, 1] = at[1] + y
                v[0, :, 0, 2] = at[2] + fh + top * thick
                v[0, :, 1, 2] = at[2] + fh + bot * thick
                strip.set(v)
            for strip in (film_ink, film_gold, film_shine):
                strip.hide(False)
            middle = (film[0] + film[1]) / 2
            marks["film_left"].location = at + (film[0], 0, 0.03)
            marks["film_right"].location = at + (film[1], 0, 0.03)
            marks["film_middle"].location = at + (middle, 0, 0.03)
            if dot_count:
                dx = film[0] + dot_u * (film[1] - film[0])
                dz = np.interp(dx, xs, h) + 0.058 + 0.004 * np.sin(t * 3 + dot_u * 40)
                pos = np.stack([dx + at[0], dz + at[2]], axis=1)
                dot_ink.set(pos, 0, 0.0245, at[1] - 0.016)
                dot_gold.set(pos, 0, 0.0165, at[1] - 0.018)
                dot_ink.hide(False)
                dot_gold.hide(False)
            size = float(c.track(place.get("arrows", 0.0), t))
            centre_h = float(np.interp(middle, xs, h))
            span = film[1] - film[0]
            spots = np.array([[middle - 0.10 * span - 0.1 * size, 0.0], [middle + 0.10 * span + 0.1 * size, 0.0]])
            spots[:, 1] = centre_h + 0.16
            pos = spots + np.array([at[0], at[2]])
            arrow_ink.set(pos, [math.pi, 0], 0.30 * size + 1e-4, at[1] - 0.020)
            arrow_gold.set(pos, [math.pi, 0], 0.25 * size + 1e-4, at[1] - 0.022)
            arrow_ink.hide(size < 0.02)
            arrow_gold.hide(size < 0.02)
        else:
            for strip in (film_ink, film_gold, film_shine, dot_ink, dot_gold, arrow_ink, arrow_gold):
                strip.hide()

        if streak_spec:
            speed = streak_spec.get("speed", 0.9)
            length = streak_spec.get("length", 0.5)
            along = np.linspace(0.0, 1.0, streak_points)
            reach = W + 2 * length
            head = (-W / 2 - length + ((t * speed + streak_off * reach) % reach))
            fade = np.sin(math.pi * np.clip((head + length + W / 2) / reach, 0, 1)) ** 0.5
            gate = np.clip(fade * 3.0 - 0.3, 0.0, 1.0)[:, None]
            for ribbon, grow, y in ((streak_ink, 0.021, -0.030), (streak_fill, 0.014, -0.032)):
                v = np.empty((len(lanes), streak_points, 2, 3))
                xk = head[:, None] - (1 - along)[None, :] * length
                lift = np.interp(xk, xs, h) * 0.6 + np.array(lanes)[:, None] + 0.012 * np.sin(xk * 9 + t * 3)
                body = (0.15 + along ** 0.7)[None, :] * (1 - along ** 12)[None, :]
                width = (grow * body * fade[:, None]) * gate + 1e-5
                v[..., 0] = (xk + at[0])[:, :, None]
                v[..., 1] = at[1] + y
                v[:, :, 0, 2] = at[2] + lift + width
                v[:, :, 1, 2] = at[2] + lift - width
                ribbon.set(v)

        if "leaf" in place:
            lx = float(c.track(place["leaf"], t))
            lx = float(np.clip(lx, -W / 2 + 0.1, W / 2 - 0.1))
            lh = float(np.interp(lx, xs, h))
            slope = float(np.interp(lx, xs, np.gradient(h, xs)))
            pos = np.array([[lx + at[0], lh + 0.035 + at[2]]])
            angle = math.atan(slope) * 0.9 - 0.18
            leaf_ink.set(pos, angle, 0.185, at[1] - 0.012)
            leaf_body.set(pos, angle, 0.16, at[1] - 0.014)
            leaf_vein.set(pos, angle, 0.14, at[1] - 0.016)
            for part in (leaf_ink, leaf_body, leaf_vein):
                part.hide(False)
        else:
            for part in (leaf_ink, leaf_body, leaf_vein):
                part.hide()
        return None

    return animate


# ----------------------------------------------------------------------------------------- top view

CREST_POINTS = 6


def _top(place):
    name = place.get("name", "water")
    at = np.array(place.get("at", (0.0, 0.0, 0.0)), dtype=float)
    mats = {key: c.flat_material(f"{name}_{key}", value) for key, value in {
        "water": "2c66b6", "water_dark": "255aa6", "crest": "bfe2ff", "ink": INK, "gold": GOLD,
        "gold_light": GOLD_LIGHT, "gold_dark": GOLD_DARK, "splash": "e6f6ff"}.items()}
    half = 4.0
    c.mesh_object(f"{name}_sheet", [(-half, -half, -0.02), (half, -half, -0.02), (half, half, -0.02), (-half, half, -0.02)],
                  [(0, 1, 2, 3)], mats["water"]).location = tuple(at)

    # Depth: soft pools of light and a darker rim over the flat blue, so the water is not one slab.
    for label, radius, opacity, colour, z in (("pool_a", 3.4, 0.22, "8ec8f4", 0.0004), ("pool_b", 2.0, 0.2, "b4defa", 0.0008),
                                              ("pool_c", 1.0, 0.18, "dcf0ff", 0.0012)):
        pool = glass_material(f"{name}_{label}", opacity, colour)
        angles_p = np.linspace(0, math.tau, 48, endpoint=False)
        ring_pts = [(radius * math.cos(a), radius * 0.8 * math.sin(a), z) for a in angles_p]
        disc = c.mesh_object(f"{name}_{label}", [(0, 0, z)] + ring_pts, [(0, i + 1, (i + 1) % 48 + 1) for i in range(48)], pool)
        disc.location = tuple(at)
        disc.visible_shadow = False

    # Crests: short curved dashes, each living for a cycle: it grows, drifts downwind (+x) and fades.
    rng = np.random.default_rng(11)
    count = 760
    home = np.stack([rng.uniform(-1.8, 1.8, count), rng.uniform(-2.6, 2.6, count)], axis=1)
    length = rng.uniform(0.09, 0.24, count)
    tilt = rng.normal(0.0, 0.35, count)
    bulge = rng.uniform(0.2, 0.5, count)
    offset = rng.random(count)
    rate = rng.uniform(0.45, 0.8, count)
    crest_ink = Ribbons(f"{name}_crest_ink", count, CREST_POINTS, mats["ink"])
    crest = Ribbons(f"{name}_crest", count, CREST_POINTS, mats["crest"])
    s = np.linspace(-0.5, 0.5, CREST_POINTS)

    film_rim = 72
    angles = np.linspace(0, math.tau, film_rim, endpoint=False)
    # The oil is a thin glossy sheen: see-through pale gold with a thin gold edge, never a solid slab or an ink outline.
    film_ink = Ribbons(f"{name}_film_edge", 1, film_rim + 1, mats["gold"])  # a thin gold edge, not a solid disc
    film_gold = Fans(f"{name}_film", 1, film_rim, glass_material(f"{name}_film_glass", 0.72, "ffe27a"))
    film_shine = Fans(f"{name}_film_shine", 1, film_rim, glass_material(f"{name}_film_gloss", 0.55, "ffffff"))
    ring_rng = random.Random(9)
    dot_count = int(place.get("dots", 0))
    dots_rho = np.array([math.sqrt(ring_rng.uniform(0.04, 0.8)) for _ in range(dot_count)]) if dot_count else np.zeros(1)
    dots_theta = np.array([ring_rng.uniform(0, math.tau) for _ in range(dot_count)]) if dot_count else np.zeros(1)
    dot_ink = Instances(f"{name}_dot_ink", DISC, [tuple(range(16))], max(dot_count, 1), mats["gold_dark"], "xy")
    dot_gold = Instances(f"{name}_dot", DISC, [tuple(range(16))], max(dot_count, 1), mats["gold_light"], "xy")
    arrows = 8
    arrow_ink = Instances(f"{name}_arrow_ink", ARROW, ARROW_FACES, arrows, mats["gold_dark"], "xy")
    arrow_fill = Instances(f"{name}_arrow", ARROW, ARROW_FACES, arrows, mats["gold_light"], "xy")
    drop_ink = Instances(f"{name}_drop_ink", DISC, [tuple(range(16))], 1, mats["ink"], "xy")
    drop_gold = Instances(f"{name}_drop", DISC, [tuple(range(16))], 1, mats["gold"], "xy")
    drop_shine = Instances(f"{name}_drop_shine", DISC, [tuple(range(16))], 1, mats["gold_light"], "xy")
    splash_ink = Instances(f"{name}_splash_ink", DISC, [tuple(range(16))], 1, mats["ink"], "xy")
    splash = Instances(f"{name}_splash", DISC, [tuple(range(16))], 1, mats["splash"], "xy")
    splash_hole = Instances(f"{name}_splash_hole", DISC, [tuple(range(16))], 1, mats["water"], "xy")
    for part in (dot_ink, dot_gold):
        if not dot_count:
            part.hide()

    def rim_of(radius, t, grow=1.0):
        r = radius * (1 + 0.045 * np.sin(3 * angles + 0.7 * t) + 0.03 * np.sin(5 * angles - 1.1 * t + 1.0)) * grow
        return r

    def animate(view):
        t = clock(place, view)
        radius = float(c.track(place.get("film", 0.0), t))
        rough = float(c.track(place.get("rough", 1.0), t))
        land = place.get("drop")

        phase = (t * rate + offset) % 1.0
        life = np.sin(math.pi * phase) ** 0.7
        pos = home + np.stack([0.30 * phase, np.zeros(count)], axis=1)
        pos[:, 0] = (pos[:, 0] + 1.8) % 3.6 - 1.8
        distance = np.hypot(pos[:, 0], pos[:, 1])
        near = smooth(distance, radius * 1.0 + 0.02, radius * 1.0 + 0.22) if radius > 0.02 else np.ones(count)
        size = life * near * min(1.0, rough)
        along = np.stack([np.sin(tilt), np.cos(tilt)], axis=1)
        across = np.stack([np.cos(tilt), -np.sin(tilt)], axis=1)
        taper = (1 - (2 * s) ** 2) ** 0.6
        for ribbon, wid, z in ((crest_ink, 0.016, 0.001), (crest, 0.0075, 0.002)):
            arc = (bulge * length * size)[:, None] * (1 - (2 * s) ** 2)[None, :] * 0.4
            centre = pos[:, None, :] + along[:, None, :] * (s[None, :, None] * (length * size)[:, None, None]) \
                + across[:, None, :] * arc[:, :, None]
            half_w = (wid * (0.3 + 0.7 * size)[:, None] * taper[None, :] + 1e-5)[:, :, None]
            side = across[:, None, :] * half_w
            v = np.empty((count, CREST_POINTS, 2, 3))
            v[:, :, 0, :2] = centre + side
            v[:, :, 1, :2] = centre - side
            v[:, :, :, 2] = z
            v[:, :, :, :2] += at[:2]
            v[:, :, :, 2] += at[2]
            ribbon.set(v)

        have_film = radius > 0.012
        for part in (film_ink, film_gold, film_shine):
            part.hide(not have_film)
        if have_film:
            edge_r = np.append(rim_of(radius, t), rim_of(radius, t)[0])
            closed = np.append(angles, angles[0])
            ev = np.zeros((1, film_rim + 1, 2, 3))
            for k, scale_r in enumerate((1.0, 0.975)):
                ev[0, :, k, 0] = at[0] + edge_r * scale_r * np.cos(closed)
                ev[0, :, k, 1] = at[1] + edge_r * scale_r * np.sin(closed)
                ev[0, :, k, 2] = at[2] + 0.0065
            film_ink.set(ev)
            for fan, grow, z, shift in ((film_gold, 1.0, 0.005, 0.0), (film_shine, 0.0, 0.006, 0.0)):
                if fan is film_gold:
                    r = rim_of(radius, t)
                else:
                    r = rim_of(radius * 0.5, t, 1.0)
                centre = np.array([0.0, 0.0])
                if fan is film_shine:
                    centre = np.array([-0.16, 0.17]) * radius
                v = np.zeros((1, film_rim, 3))
                v[0, :, 0] = centre[0] + r * np.cos(angles) * (1.0 if fan is not film_shine else 0.9)
                v[0, :, 1] = centre[1] + r * np.sin(angles) * (1.0 if fan is not film_shine else 0.6)
                v[0, :, 2] = z
                v += np.array([at[0], at[1], at[2]])
                fan.set(v, np.array([[centre[0] + at[0], centre[1] + at[1], z + at[2]]]))
            if dot_count:
                edge = rim_of(radius, t)
                bearing = (np.floor(dots_theta / math.tau * film_rim).astype(int)) % film_rim
                reach = dots_rho * edge[bearing] * 0.92
                p = np.stack([reach * np.cos(dots_theta) + at[0], reach * np.sin(dots_theta) + at[1]], axis=1)
                dot_ink.set(p, 0, 0.026, 0.009 + at[2])
                dot_gold.set(p, 0, 0.018, 0.010 + at[2])
                dot_ink.hide(False)
                dot_gold.hide(False)
            grow = float(c.track(place.get("arrows", 0.0), t))
            if grow > 0.02:
                theta = np.arange(arrows) * math.tau / arrows + 0.3
                inner = 0.5 * radius
                mid = np.stack([np.cos(theta), np.sin(theta)], axis=1) * inner
                length_a = 0.30 * radius * grow
                p = mid + at[:2]
                arrow_ink.set(p, theta, length_a * 1.2 + 1e-4, 0.0075 + at[2])
                arrow_fill.set(p, theta, length_a + 1e-4, 0.0080 + at[2])
                arrow_ink.hide(False)
                arrow_fill.hide(False)
            else:
                arrow_ink.hide()
                arrow_fill.hide()
        else:
            for part in (dot_ink, dot_gold, arrow_ink, arrow_fill):
                part.hide()

        # The gold drop: a ball falling toward us onto the water, a ring of splash as it lands.
        if land is not None and land - 0.45 <= t <= land + 0.9:
            fall = (t - (land - 0.45)) / 0.45
            if fall <= 1.0:
                grow_size = 0.115 - 0.060 * fall * fall
                drop_ink.set([at[:2]], 0, grow_size + 0.012, 0.020 + at[2])
                drop_gold.set([at[:2]], 0, grow_size, 0.021 + at[2])
                drop_shine.set([at[:2] + np.array([-0.012, 0.014])], 0, grow_size * 0.42, 0.022 + at[2])
                for part in (drop_ink, drop_gold, drop_shine):
                    part.hide(False)
                splash_ink.hide()
                splash.hide()
                splash_hole.hide()
            else:
                after = t - land
                ring = 0.05 + 0.5 * (1 - math.exp(-after * 3.0))
                for part in (drop_ink, drop_gold, drop_shine):
                    part.hide()
                if after < 0.8:
                    splash_ink.set([at[:2]], 0, ring + 0.012, 0.0035 + at[2])
                    splash.set([at[:2]], 0, ring, 0.0040 + at[2])
                    splash_hole.set([at[:2]], 0, max(ring - 0.014, 0.001), 0.0045 + at[2])
                    for part in (splash_ink, splash, splash_hole):
                        part.hide(False)
                else:
                    for part in (splash_ink, splash, splash_hole):
                        part.hide()
        else:
            for part in (drop_ink, drop_gold, drop_shine, splash_ink, splash, splash_hole):
                part.hide()
        return None

    return animate


# ---- the mirror patch: oil on water, drawn as smooth water that reflects what stands behind it ----

# Sky colours of a reflection, by the height of the reflected ray in degrees.
MIRROR_SKY = ((0, (238, 234, 214)), (8, (222, 231, 228)), (22, (196, 218, 234)), (45, (170, 202, 228)), (90, (146, 184, 218)))


def card_reflector(path, y, x_centre, width, z0, height, tint=None):
    """An upright drawn card facing -Y, as a thing a mirror patch can reflect. tint mixes its colour with the water's."""
    image = bpy.data.images.load(str(path), check_existing=True)
    w, h = image.size
    pixels = np.empty(w * h * 4, dtype=np.float32)
    image.pixels.foreach_get(pixels)
    return {"y": y, "x0": x_centre - width / 2, "width": width, "z0": z0, "height": height, "pixels": pixels.reshape(h, w, 4),
            "tint": tint}


class MirrorSheet:
    """A grid lying just over the water. Where its mask is on, it shows what a flat mirror would: the reflected sky,
    trees and hills, a little warm, with a soft edge and no outline. set() takes the camera and the mask."""

    def __init__(self, name, x0, x1, y0, y1, nx=320, ny=260, z=0.037, warm=0.09, sky=MIRROR_SKY):
        self.x, self.y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny))
        self.z, self.warm, self.sky = z, warm, sky
        faces = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
        self.colours = np.zeros((nx * ny, 4), dtype=np.float32)
        verts = np.stack([self.x, self.y, np.full_like(self.x, z)], axis=-1).reshape(-1, 3)
        self.obj = _make(name, verts, faces, soft_glass_material(f"{name}_mirror", "ffffff"), self.colours)
        material = self.obj.data.materials[0]
        nodes = material.node_tree.nodes
        emission = next(n for n in nodes if n.type == "EMISSION")
        vertex = next(n for n in nodes if n.type == "VERTEX_COLOR")
        material.node_tree.links.new(vertex.outputs["Color"], emission.inputs["Color"])

    def colour(self, eye, reflectors, t):
        """The sRGB colour (0..255) of the mirrored view at every point of the grid."""
        dx, dy, dz = self.x - eye[0], self.y - eye[1], self.z - eye[2]  # the ray from the camera to the water
        up = np.degrees(np.arctan2(-dz, np.hypot(dx, dy)))
        out = np.stack([np.interp(up, [s[0] for s in self.sky], [s[1][i] for s in self.sky]) for i in range(3)], axis=-1)
        # A very slow waver, so that the reflections are alive but the water stays smooth.
        waver = 0.012 * np.sin(self.y * 9.0 + t * 2.2) + 0.008 * np.sin(self.x * 7.0 - t * 1.6)
        for r in sorted(reflectors, key=lambda r: -r["y"]):
            ahead = np.where(dy > 1e-3, (r["y"] - self.y) / np.where(dy > 1e-3, dy, 1.0), -1.0)
            u = (self.x + ahead * dx + waver - r["x0"]) / r["width"]
            v = (ahead * -dz - r["z0"]) / r["height"]
            hit = (ahead > 0) & (u >= 0) & (u < 1) & (v >= 0) & (v < 1)
            if not hit.any():
                continue
            h, w = r["pixels"].shape[:2]
            texel = r["pixels"][(v[hit] * h).astype(int), (u[hit] * w).astype(int)]  # image rows run bottom up
            colour = texel[:, :3] * 255.0
            if r["tint"]:
                colour = colour * (1 - r["tint"][1]) + np.array(r["tint"][0]) * r["tint"][1]
            alpha = texel[:, 3:4]
            out[hit] = out[hit] * (1 - alpha) + colour * alpha
        return out

    def set(self, eye, mask, reflectors=(), t=0.0, clouds=()):
        show = mask.max() > 0.004
        self.obj.hide_render = not show
        if not show:
            return
        rgb_ = self.colour(eye, reflectors, t)
        for cx, cy, rx, ry in clouds:  # a reflected cloud: a few soft white puffs lying on the mirror
            for ox, oy, size in ((0.0, 0.0, 0.8), (-0.85, -0.2, 0.52), (0.82, -0.22, 0.56), (0.28, 0.55, 0.55), (-0.38, 0.45, 0.48)):
                d = np.hypot((self.x - cx - ox * rx) / (rx * size), (self.y - cy - oy * ry) / (ry * size))
                puff = 0.82 * (1 - smooth(d, 0.82, 1.08))[..., None]
                rgb_ = rgb_ * (1 - puff) + np.array((252, 250, 244)) * puff
        rgb_ = rgb_ * (1 - self.warm) + np.array((250, 214, 130)) * self.warm
        s = np.clip(rgb_ / 255.0, 0, 1)
        linear = np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)
        self.colours[:, :3] = linear.reshape(-1, 3)
        self.colours[:, 3] = np.clip(mask, 0, 1).ravel() * 0.97
        self.obj.data.color_attributes["Col"].data.foreach_set("color", self.colours.ravel())
        self.obj.data.update()


def mirror_mask(shapes, x, y, t, soft=0.16):
    """Where a mirror patch lies, 0..1, on the grid points (x, y). shapes: a list, each one of
    {"box": [x0, x1, y0, y1]} (each a number or keys), {"oval": [cx, cy, rx, ry]} (the same) or {"all": true}.
    Every edge wanders a little, so that no patch is a drawn shape."""
    ragged = 0.09 * np.sin(y * 3.7 + 0.8 * t) + 0.05 * np.sin(y * 8.3 + x * 2.0 + 1.0) + 0.07 * np.sin(x * 3.1 - 0.6 * t + 2.0)
    mask = np.zeros_like(x, dtype=float)
    for spec in shapes:
        if spec.get("all"):
            one = np.ones_like(mask)
        elif "box" in spec:
            x0, x1, y0, y1 = (float(c.track(v, t)) for v in spec["box"])
            d = np.maximum(np.maximum(x0 - x, x - x1), np.maximum(y0 - y, y - y1)) + ragged
            one = 1 - smooth(d, -soft, soft)
        else:
            cx, cy, rx, ry = (float(c.track(v, t)) for v in spec["oval"])
            if min(rx, ry) <= 0.02:
                continue
            d = (np.hypot((x - cx) / rx, (y - cy) / ry) - 1) * min(rx, ry) + ragged
            one = 1 - smooth(d, -soft, soft)
        mask = np.maximum(mask, one)
    return mask


class Strokes:
    """Bold ripple strokes on open water: short dark arcs, each with a pale crest beside it, that drift with the wind.
    A mirror patch wipes them out. `where` maps (n, 2) unit randoms to water points."""

    def __init__(self, name, homes, size=1.0, seed=7, dark="1f4660", pale="e4f2f8"):
        rng = np.random.default_rng(seed)
        n = len(homes)
        self.home, self.size = np.asarray(homes, dtype=float), size
        self.length = rng.uniform(0.22, 0.46, n) * size
        self.offset, self.rate = rng.random(n), rng.uniform(0.3, 0.55, n)
        self.n, self.points = n, 7
        self.dark = Ribbons(f"{name}_stroke_dark", n, self.points, c.flat_material(f"{name}_stroke_dark", dark))
        self.pale = Ribbons(f"{name}_stroke_pale", n, self.points, c.flat_material(f"{name}_stroke_pale", pale))

    def set(self, t, wind, mask_at, drift=0.55):
        s = np.linspace(-0.5, 0.5, self.points)
        bow = 1 - (2 * s) ** 2
        taper = bow ** 0.5
        phase = (t * self.rate + self.offset) % 1.0
        life = 0.55 + 0.45 * np.sin(math.pi * phase)
        xc = self.home[:, 0] + wind[0] * (phase - 0.5) * drift
        yc = self.home[:, 1] + wind[1] * (phase - 0.5) * drift
        ends = np.maximum(mask_at(xc - self.length / 2, yc), mask_at(xc + self.length / 2, yc))
        size = life * (np.maximum(mask_at(xc, yc), ends) < 0.12)
        xk = xc[:, None] + s[None, :] * (self.length * size)[:, None]
        arc = bow[None, :] * (0.055 * self.size * size)[:, None]
        for ribbon, shift, thick in ((self.dark, 0.0, 0.05), (self.pale, 0.055, 0.032)):
            v = np.empty((self.n, self.points, 2, 3))
            v[..., 0] = xk[:, :, None]
            half = (thick * self.size * size)[:, None] * taper[None, :] / 2
            v[:, :, 0, 1] = yc[:, None] + arc + shift * self.size - half
            v[:, :, 1, 1] = yc[:, None] + arc + shift * self.size + half
            v[..., 2] = 0.0325 if shift else 0.031
            ribbon.set(v)
