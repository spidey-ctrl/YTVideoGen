"""Asset: ship_at_sea, the sea set for the sailors' oil Shots: an old wooden sailing ship under sail with small drawn
sailors on deck, open sea in daylight or a stormy sea with heavy swell, a stone quay with a small boat, and the deck
and rail of a ship in a storm. The sea is one mesh whose points are recomputed every frame from a few travelling
swells (shaded in soft bands, white-capped in a storm, hazed toward a far horizon), with no wave strokes. A thin
pale-gold film can open on it: a smooth glossy patch where the swell is flattened, edged with a faint gold lip
(the same film as water_surface_cutaway and clapham_pond).

The sea level is z = 0 and the camera looks toward +y. Place settings (times in seconds from the start of the Shot;
"keys" is one value or [[seconds, value], ...]; a point is [x, y, z]):

    scene     "sea" (default: sea, sky and optionally the ship), "quay" (a stone quay at the camera's side of the
              sea, a small boat beyond it), "deck" (a planked deck, a wooden rail and a mast with ropes behind it,
              the sea 2.2 m below the rail) or "hull" (the same ship seen from outboard: a planked side wall at
              y = 1.4 rising from the sea to the rail, the deck behind it; men stand on the deck behind the rail)
    weather   "day" (default) or "storm" (dark sky, heavy swell, white caps)
    span      seconds: if given, the set's own clock is span x the share of the Shot gone by
    scale     (default 1) shrinks the sea and its swell (a low close view of a drop falling on a big swell)
    swell     keys: how tall the swell is, 1 = the weather's own (default 1)
    ship      {"at": [x, y], "size": 1.0, "storm": false (reefed sails)}: the ship, bow to the right, 14 m long at
              size 1, rolling over the swell; it stands in the sea at <name>.ship. Leave out for no ship
    film      {"at": [x, y], "radius": keys, "wide": 1.0, "thin": true (fainter, paler)}: the smooth gold-edged patch (radius in metres, 0 leaves it
              out). The swell inside it is flattened. If "follow_ship" is true the patch is centred on the ship
    drop      {"at": second, "from_z": height, "x", "y"}: a gold drop that falls and lands at x, y (where a film opens)
    deck_z    (deck) height of the deck above the sea (default 2.2); rail_height (default 0.85) of the rail above it
    rigging   (deck) {"at": [x, y, z], "size": 8.0}: the mast and ropes behind the captain

    flat      true: the FLAT sea, built from drawn cards in the same flat inked style as clapham_pond, with no 3D swell: the
              sea is six layers of drawn swell (far and pale to near and dark) that scroll sideways at their own pace,
              a ship in it stays level (it only bobs, and rocks under 4 degrees), and the camera is meant to be level.
              Nothing below is pitched or upside down. With flat these settings change or are added:
                scene     "sea", "quay" (a stone quay, its edge, piles and a boat; sea beyond), "deck" (a planked deck, a
                          wooden rail with a mast and rigging behind it; sea beyond) or "hull" (the outer side of the ship
                          with its rail along the top, at `hull_y` (default 4.0); put the two nearest swell layers in front
                          of it with `layers`, and the sea's foam climbs its foot)
                sea_z     the sea's level (default 0); the quay top is 1.4 above it and the deck `deck_z` above it
                layers    the eight distances of the swell layers (default 60, 44, 32, 23, 17, 12.5, 9, 6.5); `near_cut`: how many
                          of the nearest to leave out (default 0)
                swell     keys: stretches the swell up and down (default 1; the storm's 1.0 is already big)
                ship      as above (the ship stands in the sea at <name>.ship, bow right); `at` x, y: its y decides which
                          layers pass in front of its hull
                film      as above, but the patch is a drawn glossy pale-gold oval card low over the water, soft at its
                          edge, behind the ship's hull; it hides the swell layers behind it
                props     a list of {"item": "barrel" | "coil", "at": [x, y, z] (its foot), "size": 1.0}
                rail_y    (deck) distance of the rail (default 3.4); the rail top is 1.0 above the deck
                mirror    (opt-in) the oil as a mirror patch: {"u", "v", "w", "h": keys, its middle and size in pixels of a
                          540 x 960 frame, "depth": metres from the camera (6.2: in front of every swell layer)}: smooth water
                          with no wave lines, the sky's light and a warm tint, a soft ragged edge. A ship given "front": depth
                          is drawn at that depth (it looks the same) so that it floats on the patch, with its reflection
                wall      (opt-in) {"y": distance, "top": z}: a low stone harbour wall across the view
                brighten  (opt-in) keys 0..1: the sky lightens
                rigging.swing (opt-in) degrees the rigging sways
It publishes empties updated every frame: <name>.ship (the ship's waterline middle), <name>.hand (the fist of the
leaning sailor at the rail, for a jar), <name>.film (the middle of the patch), <name>.rail (the middle of the top
of the rail: deck scene) and <name>.deck (the deck floor, where a man stands).
"""

import math

import bpy  # noqa: F401  (the rig runs inside Blender)
import numpy as np
from mathutils import Matrix, Vector

import common as c
import water_surface_cutaway as ws

SHIP_PX, SHIP_W, SHIP_H, SHIP_WATER = 100.0, 1400, 1100, 800
SHIP_HAND = (1005, 560)
FAR = 320.0
# Travelling swells: (wavelength, height, direction in degrees, speed in rad/s), for the day and the storm.
SWELLS = {
    "day": ((14.0, 0.5, 0, 0.8), (8.0, 0.24, 25, 1.0), (4.5, 0.10, -30, 1.3), (2.2, 0.04, 60, 1.7)),
    "storm": ((26.0, 1.25, 0, 0.9), (15.0, 0.7, 20, 1.15), (8.0, 0.34, -35, 1.5), (4.0, 0.14, 60, 1.9)),
}
SEA = {  # trough, crest, foam, horizon colour
    "day": ("1c5a84", "7cc4d8", "f2fafc", "e2eef4"),
    "storm": ("22465a", "6c94a8", "d6dee2", "aab2bc"),
}


def _lin(hex_color):
    return np.array(c.rgb(hex_color)[:3])


def _grid(scale):
    """Points of the sea in 'unit' coordinates (dense near the middle, coarse far away); returns x, y arrays."""
    nx, ny = 150, 170
    ux = np.linspace(-1, 1, nx)
    uy = np.linspace(-1, 1, ny)
    xs = 5.0 * np.sinh(ux * math.asinh(260 / 5.0))
    ys = 12.0 + 14.0 * np.sinh(uy * math.asinh(FAR / 14.0 * 1.15))
    return xs, ys


def _height(x, y, t, weather, swell):
    """The swell's height at world points (x, y); x, y in unit coordinates of the sea already divided by scale."""
    h = np.zeros_like(x)
    for wavelength, height, direction, speed in SWELLS[weather]:
        a = math.radians(direction)
        k = math.tau / wavelength
        phase = k * (x * math.cos(a) + y * math.sin(a)) - speed * t
        h += height * (np.sin(phase) + 0.18 * np.sin(2 * phase + 0.7))
    return h * swell


def build(textures, place):
    if place.get("flat"):
        return build_flat(textures, place)
    name = place.get("name", "sea")
    camera_data = bpy.context.scene.camera.data
    camera_data.clip_start, camera_data.clip_end = 0.05, 1500.0
    scene = place.get("scene", "sea")
    weather = place.get("weather", "day")
    scale = float(place.get("scale", 1.0))
    materials = {}

    def drawn(file, repeat=False):
        if (file, repeat) not in materials:
            mat = c.image_material(f"{name}_{file}", textures / f"ship_at_sea_{file}.png", flat=True)
            if repeat:
                next(n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE").extension = "REPEAT"
            materials[(file, repeat)] = mat
        return materials[(file, repeat)]

    # Sky: a big card at the far end of the sea, its low band the horizon colour.
    far = FAR * 1.1 * scale
    sky = c.card(f"{name}_sky", far * 9, far * 4.5, drawn(f"sky_{weather}"), location=(0, far + 12 * scale, far * 2.0))
    sky.visible_shadow = False

    xs, ys = _grid(scale)
    nx, ny = len(xs), len(ys)
    gx, gy = np.meshgrid(xs, ys)  # (ny, nx), unit coordinates
    verts = np.stack([gx * scale, gy * scale, np.zeros_like(gx)], axis=-1).reshape(-1, 3)
    faces = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    colours = np.ones((len(verts), 4), dtype=np.float32)
    sea_mat = ws.flat_vertex_material(f"{name}_water")
    sea = ws._make(f"{name}_sea", verts, faces, sea_mat, colours)
    trough, crest, foam, haze = (_lin(h) for h in SEA[weather])
    fog = ws.smooth(gy, 18.0, FAR * 0.95)

    # The film: a glossy pale-gold patch riding on the water, edged with a faint gold lip.
    rim_n = 64
    angles = np.linspace(0, math.tau, rim_n, endpoint=False)
    # The oil: a thin glossy pale-gold sheen with a soft edge and the sea showing through (no ring, no outline).
    thin = bool((place.get("film") or {}).get("thin"))  # a fainter, paler sheen
    glass = ws.SoftFilm(f"{name}_patch", 9, rim_n, "f6dc86" if thin else "f2cf6e", 0.2 if thin else 0.46, core=0.25 if thin else 0.35)
    gloss = ws.SoftFilm(f"{name}_patch_gloss", 6, rim_n, "fff6d0" if thin else "fff3c0", 0.14 if thin else 0.4, core=0.15 if thin else 0.2)
    marks = {label: c.empty(f"{name}.{label}") for label in ("ship", "hand", "film", "rail", "deck")}

    # The drop.
    drop = c.card(f"{name}_drop", 0.05, 0.075, c.image_material(f"{name}_drop", textures / "bamboo_cane_drop.png", flat=True))
    drop.visible_shadow = False
    drop.hide_render = True

    # The ship.
    ship_spec = place.get("ship")
    ship_card = None
    if ship_spec:
        file = "ship_storm" if (ship_spec.get("storm", weather == "storm")) else "ship"
        w, h = SHIP_W / SHIP_PX, SHIP_H / SHIP_PX
        z0, z1 = -(SHIP_H - SHIP_WATER) / SHIP_PX, SHIP_WATER / SHIP_PX
        ship_root = c.empty(f"{name}_ship_root")
        ship_card = c.mesh_object(f"{name}_ship", [(-w / 2, 0, z0), (w / 2, 0, z0), (w / 2, 0, z1), (-w / 2, 0, z1)],
                                  [(0, 1, 2, 3)], drawn(file), ship_root, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
        ship_card.visible_shadow = False

    # The quay.
    if scene == "quay":
        stone = drawn("stone", True)
        top_z = 1.4
        c.mesh_object(f"{name}_quay_top", [(-9, -4, top_z), (9, -4, top_z), (9, 6, top_z), (-9, 6, top_z)], [(0, 1, 2, 3)], stone,
                      uvs=[(-9 / 1.6, -4 / 1.6), (9 / 1.6, -4 / 1.6), (9 / 1.6, 6 / 1.6), (-9 / 1.6, 6 / 1.6)]).visible_shadow = False
        c.mesh_object(f"{name}_quay_face", [(-9, 6, -2.0), (9, 6, -2.0), (9, 6, top_z), (-9, 6, top_z)], [(0, 1, 2, 3)], stone,
                      uvs=[(-9 / 1.6, -2.0 / 1.6), (9 / 1.6, -2.0 / 1.6), (9 / 1.6, top_z / 1.6), (-9 / 1.6, top_z / 1.6)]).visible_shadow = False
        wood = c.flat_material(f"{name}_pile", "6a4a2e")
        for x in (-3.2, 2.6):
            pile = c.cylinder(f"{name}_pile{x}", 0.16, 1.2, (x, 5.5, top_z + 0.6), wood, segments=14)
            pile.visible_shadow = False
            c.hull(pile, 0.03)
        boat = c.card(f"{name}_boat", 5.0, 2.4, drawn("boat"), location=(3.0, 15.0, 0.9))
        boat.visible_shadow = False
        marks["deck"].location = (0, 2.0, top_z)

    # The deck, its rail and the rigging behind.
    rigging = None
    deck_z = float(place.get("deck_z", 2.2))
    if scene in ("deck", "hull"):
        planks = drawn("planks", True)
        rail_y = 1.4
        # In "deck" the deck lies on the camera's side of the rail (y < rail); in "hull" it lies beyond it (y > rail).
        y0, y1 = (-6.0, rail_y) if scene == "deck" else (rail_y, rail_y + 7.0)
        c.mesh_object(f"{name}_deck", [(-7, y0, deck_z), (7, y0, deck_z), (7, y1, deck_z), (-7, y1, deck_z)], [(0, 1, 2, 3)],
                      planks, uvs=[(-7 / 1.6, y0 / 1.6), (7 / 1.6, y0 / 1.6), (7 / 1.6, y1 / 1.6), (-7 / 1.6, y1 / 1.6)]
                      ).visible_shadow = False
        wood = c.flat_material(f"{name}_rail_wood", "8e6038")
        rail_h = float(place.get("rail_height", 0.85))
        for part in ([c.box(f"{name}_rail_top", (14, 0.22, 0.16), (0, rail_y, deck_z + rail_h), wood, bevel=0.03),
                      c.box(f"{name}_rail_low", (14, 0.16, 0.12), (0, rail_y, deck_z + rail_h * 0.4), wood, bevel=0.03)]
                     + [c.box(f"{name}_post{k}", (0.16, 0.16, rail_h), (-6.6 + 0.9 * k, rail_y, deck_z + rail_h / 2), wood, bevel=0.03)
                        for k in range(15)]):
            part.visible_shadow = False
            c.hull(part, 0.025)
        if scene == "hull":  # the side wall, seen from the sea, with a dark wale and a row of gun ports
            top = deck_z + rail_h - 0.0
            c.mesh_object(f"{name}_wall", [(-9, rail_y, -1.5), (9, rail_y, -1.5), (9, rail_y, deck_z), (-9, rail_y, deck_z)], [(0, 1, 2, 3)],
                          drawn("hull", True), uvs=[(-9 / 1.6, -1.5 / 1.6), (9 / 1.6, -1.5 / 1.6), (9 / 1.6, deck_z / 1.6), (-9 / 1.6, deck_z / 1.6)]
                          ).visible_shadow = False
            foam_line = ws.Ribbons(f"{name}_wall_foam", 3, 160, ws.glass_material(f"{name}_wall_foam", 0.35, "f4fafc"))
            port = c.flat_material(f"{name}_port", "1c1612")
            for k in range(-3, 4):
                hole = c.box(f"{name}_port{k}", (0.5, 0.02, 0.42), (k * 1.9, rail_y - 0.03, 1.2), port, bevel=0.02)
                hole.visible_shadow = False
        marks["rail"].location = (0, rail_y, deck_z + rail_h)
        marks["deck"].location = (0, 0.0 if scene == "deck" else rail_y + 1.0, deck_z)
        spec = place.get("rigging", {})
        size = spec.get("size", 8.0)
        at = spec.get("at", (1.0, 5.0, deck_z + size * 0.5))
        rigging = c.card(f"{name}_rigging", size, size, drawn("rigging"), location=tuple(at))
        rigging.visible_shadow = False

    foam_line = locals().get("foam_line")

    def animate(view):
        t = ws.clock(place, view)
        swell = float(c.track(place.get("swell", 1.0), t))
        # Everything is evaluated in unit coordinates, so that `scale` shrinks the whole sea and its swell together.
        film = place.get("film")
        patch_c, radius, wide = np.array([0.0, 0.0]), 0.0, 1.0
        if film:
            radius = float(c.track(film.get("radius", 0.0), t))
            wide = float(film.get("wide", 1.0))
        ship_at = None
        if ship_spec:
            ship_at = np.array(c.track(ship_spec.get("at", (0, 20)), t), dtype=float)
        if film:
            patch_c = np.array(c.track(film["at"], t), dtype=float) if not film.get("follow_ship") else ship_at.copy()

        def sea_at(px, py):
            """Height of the sea at world points, with the film flattening it."""
            x, y = np.asarray(px) / scale, np.asarray(py) / scale
            h = _height(x, y, t, weather, swell) * scale
            if radius > 0.02:
                d = np.hypot((np.asarray(px) - patch_c[0]) / wide, np.asarray(py) - patch_c[1])
                m = ws.smooth(d, radius * 0.72, radius * 1.18)  # 0 inside, 1 outside
                h = h * (0.06 + 0.94 * m)
            return h

        h = sea_at(gx * scale, gy * scale)
        # Light from the left and above: a slope toward the light is bright.
        dhdx = np.gradient(h, xs * scale, axis=1)
        unit = np.clip((h / (max(swell, 0.2) * scale * (1.7 if weather == "storm" else 0.75) + 1e-6) + 1) / 2, 0, 1)
        lit = np.clip(0.5 - dhdx / (scale * 0.5) * 0.45, 0, 1)
        banded = np.floor((0.55 * unit + 0.45 * lit) * 5) / 5 + 0.1
        banded = np.clip(banded, 0, 1)[..., None]
        col = trough[None, None, :] * (1 - banded) + crest[None, None, :] * banded
        if weather == "storm":
            cap = ws.smooth(unit + 0.12 * np.sin(gx * 0.9 + gy * 1.3 + 3 * t) , 0.74, 0.92)[..., None]
            col = col * (1 - cap) + foam[None, None, :] * cap
        elif swell > 0.5:
            cap = ws.smooth(unit + 0.08 * np.sin(gx * 1.2 + gy * 1.5 + 2 * t), 0.84, 0.97)[..., None] * 0.7
            col = col * (1 - cap) + foam[None, None, :] * cap
        haze_amount = fog[..., None]
        col = col * (1 - haze_amount) + haze[None, None, :] * haze_amount
        arr = np.ones((ny, nx, 4), dtype=np.float32)
        arr[..., :3] = col
        out = np.stack([gx * scale, gy * scale, h], axis=-1).reshape(-1, 3)
        ws._push(sea, out)
        sea.data.color_attributes["Col"].data.foreach_set("color", arr.reshape(-1))
        sea.data.update()

        if foam_line is not None:  # white water where the sea meets the hull
            fx = np.linspace(-9.0, 9.0, 160)
            vf = np.empty((3, 160, 2, 3))
            for k in range(3):
                wob = 0.05 * np.sin(fx * (2.1 + k) + t * (1.6 + 0.4 * k) + k)
                y0, y1 = 1.4 - 0.1 - 0.12 * k + wob, 1.4 - 0.02 * k
                vf[k, :, 0, 0] = vf[k, :, 1, 0] = fx
                vf[k, :, 0, 1], vf[k, :, 1, 1] = y0, y1
                vf[k, :, :, 2] = (sea_at(fx, 1.35) + 0.03)[:, None]
            foam_line.set(vf)

        # The film: a thin sheen riding on the water.
        have = radius > 0.02
        for part in (glass, gloss):
            part.hide(not have)
        marks["film"].location = (patch_c[0], patch_c[1], 0.0)
        if have:
            lift = 0.012 + 0.03 * scale
            wob = lambda a_: 1 + 0.05 * np.sin(2 * a_ + 0.4 * t) + 0.03 * np.sin(5 * a_ - 0.9 * t + 1.0)
            glass.disc(patch_c, wide * radius * 1.12, radius * 1.12, lambda x, y: sea_at(x, y) + lift, wobble=wob)
            gloss.disc((patch_c[0] - 0.22 * wide * radius, patch_c[1] + 0.18 * radius), 0.5 * wide * radius, 0.3 * radius,
                       lambda x, y: sea_at(x, y) + lift + 0.004, wobble=wob)

        # The ship rolling on the swell.
        if ship_card is not None:
            size = ship_spec.get("size", 1.0)
            half = 3.0 * size
            h0 = float(sea_at(ship_at[0], ship_at[1]))
            h_front, h_back = float(sea_at(ship_at[0] + half, ship_at[1])), float(sea_at(ship_at[0] - half, ship_at[1]))
            pitch = math.atan2(h_front - h_back, 2 * half)
            yaw = math.atan2(view["camera"].x - ship_at[0], -(view["camera"].y - ship_at[1]))
            ship_root.matrix_world = (Matrix.Translation((ship_at[0], ship_at[1], h0 - 0.1 * size)) @ Matrix.Rotation(yaw, 4, "Z")
                                      @ Matrix.Rotation(-pitch, 4, "Y") @ Matrix.Scale(size, 4))
            world = ship_root.matrix_world
            marks["ship"].location = world @ Vector((0, 0, 0))
            hx, hz = (SHIP_HAND[0] - SHIP_W / 2) / SHIP_PX, (SHIP_WATER - SHIP_HAND[1]) / SHIP_PX
            marks["hand"].location = world @ Vector((hx, -0.01, hz))

        # The drop.
        spec = place.get("drop")
        drop.hide_render = True
        if spec:
            fall = t - spec["at"]
            top = spec.get("from_z", 1.0)
            land = float(sea_at(spec.get("x", 0.0), spec.get("y", 0.0))) + 0.02
            flight = math.sqrt(2 * max(top - land, 0.02) / 9.8)
            if 0 <= fall < flight:
                eye = Vector((spec.get("x", 0.0), spec.get("y", 0.0), top - 0.5 * 9.8 * fall * fall))
                yawd = math.atan2(view["camera"].x - eye.x, -(view["camera"].y - eye.y))
                drop.hide_render = False
                drop.matrix_world = Matrix.Translation(eye) @ Matrix.Rotation(yawd, 4, "Z") @ Matrix.Scale(spec.get("size", 1.0), 4)
        return None

    return animate



# ---------------------------------------------------------------------------------------------- the flat sea
FLAT_YS = (60.0, 44.0, 32.0, 23.0, 17.0, 12.5, 9.0, 6.5)
FLAT_FAR = {"day": (170, 208, 226), "storm": (112, 134, 148)}
FLAT_NEAR = {"day": (30, 98, 146), "storm": (22, 50, 66)}
FLAT_TILE_FRAMES = {"day": 0.7, "storm": 1.5}  # how many frame widths one 1024 px tile covers
FLAT_SPEED = {"day": 0.025, "storm": 0.05}      # frame widths a layer scrolls per second, times its nearness


def _mixc(a, b, u):
    return tuple(round(a[i] + (b[i] - a[i]) * u) for i in range(3))


def _hexc(rgb):
    return "%02x%02x%02x" % tuple(rgb)


def _quad_uv(mesh_obj, u0, u1):
    layer = mesh_obj.data.uv_layers[0]
    layer.data.foreach_set("uv", np.array([u0, 0.0, u1, 0.0, u1, 1.0, u0, 1.0], dtype=np.float32))


def build_flat(textures, place):
    name = place.get("name", "sea")
    camera_data = bpy.context.scene.camera.data
    camera_data.clip_start, camera_data.clip_end = 0.05, 1500.0
    scene = place.get("scene", "sea")
    weather = place.get("weather", "day")
    sea_z = float(place.get("sea_z", 0.0))
    materials = {}

    def drawn(file, repeat=False):
        if (file, repeat) not in materials:
            mat = c.image_material(f"{name}_{file}_{int(repeat)}", textures / f"ship_at_sea_{file}.png", flat=True)
            if repeat:
                next(n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE").extension = "REPEAT"
            materials[(file, repeat)] = mat
        return materials[(file, repeat)]

    def nolight(obj):
        obj.visible_shadow = False
        return obj

    nolight(c.card(f"{name}_sky", 150.0, 75.0, drawn(f"sky_{weather}"), location=(0, 70.0, 37.5 + sea_z - 0.6)))

    # The swell: six layers, each a drawn tile strip that repeats sideways, with a plain fill below it.
    ys = list(place.get("layers", FLAT_YS))
    ys = ys[:len(ys) - int(place.get("near_cut", 0))]
    layers = []
    for k, y in enumerate(ys):
        frame = 0.58 * y
        tile_w = frame * FLAT_TILE_FRAMES[weather]
        total = max(frame * 3.6, 90.0)
        top_pad, bottom_pad = 150 / 1024, 362 / 1024  # the tile's top edge is 150 of its 512 px down
        mesh = c.mesh_object(f"{name}_swell{k}", [(-total / 2, 0, 0), (total / 2, 0, 0), (total / 2, 0, 1), (-total / 2, 0, 1)], [(0, 1, 2, 3)],
                             drawn(f"flat_wave_{weather}_{k}", True), uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
        nolight(mesh)
        body = _mixc(FLAT_FAR[weather], FLAT_NEAR[weather], k / 7.0)
        fill = nolight(c.mesh_object(f"{name}_swell_fill{k}", [(-total / 2, 0, 0), (total / 2, 0, 0), (total / 2, 0, 1), (-total / 2, 0, 1)],
                                     [(0, 1, 2, 3)], c.flat_material(f"{name}_fill{k}", _hexc(_mixc(body, (0, 12, 34), 0.4)))))
        layers.append((mesh, fill, y, tile_w, total, top_pad, bottom_pad))
    layer_phase = [0.37 * k for k in range(len(ys))]

    # The quay.
    if scene == "quay":
        stone = drawn("stone", True)
        top_z = sea_z + 1.4
        nolight(c.mesh_object(f"{name}_quay_top", [(-9, -4, top_z), (9, -4, top_z), (9, 6, top_z), (-9, 6, top_z)], [(0, 1, 2, 3)], stone,
                              uvs=[(-9 / 1.6, -4 / 1.6), (9 / 1.6, -4 / 1.6), (9 / 1.6, 6 / 1.6), (-9 / 1.6, 6 / 1.6)]))
        nolight(c.mesh_object(f"{name}_quay_face", [(-9, 6, sea_z - 2.0), (9, 6, sea_z - 2.0), (9, 6, top_z), (-9, 6, top_z)], [(0, 1, 2, 3)], stone,
                              uvs=[(-9 / 1.6, -2.0 / 1.6), (9 / 1.6, -2.0 / 1.6), (9 / 1.6, top_z / 1.6), (-9 / 1.6, top_z / 1.6)]))
        wood = c.flat_material(f"{name}_pile", "6a4a2e")
        for x in (-3.2, 2.6):
            pile = c.cylinder(f"{name}_pile{x}", 0.16, 1.2, (x, 5.5, top_z + 0.6), wood, segments=14)
            pile.visible_shadow = False
            c.hull(pile, 0.03)
        boat = c.card(f"{name}_boat", float(place.get("boat_size", 5.0)), float(place.get("boat_size", 5.0)) * 0.48, drawn("boat"),
                      location=tuple(place.get("boat_at", (3.0, 15.0, sea_z + 0.9))))
        nolight(boat)

    # The deck, its rail and the rigging behind.
    deck_z = sea_z + float(place.get("deck_z", 1.1))
    rail_y = float(place.get("rail_y", 3.4))
    if scene == "deck":
        planks = drawn("planks", True)
        nolight(c.mesh_object(f"{name}_deck", [(-9, -6, deck_z), (9, -6, deck_z), (9, rail_y, deck_z), (-9, rail_y, deck_z)], [(0, 1, 2, 3)], planks,
                              uvs=[(-9 / 1.6, -6 / 1.6), (9 / 1.6, -6 / 1.6), (9 / 1.6, rail_y / 1.6), (-9 / 1.6, rail_y / 1.6)]))
        tile = 3.0
        rail_mesh = nolight(c.mesh_object(f"{name}_rail", [(-15, rail_y, deck_z), (15, rail_y, deck_z), (15, rail_y, deck_z + tile * 320 / 1024),
                                                           (-15, rail_y, deck_z + tile * 320 / 1024)], [(0, 1, 2, 3)], drawn("flat_rail", True),
                                          uvs=[(0, 0), (30 / tile, 0), (30 / tile, 1), (0, 1)]))
        spec = place.get("rigging", {})
        size = spec.get("size", 8.0)
        at = spec.get("at", (-2.2, rail_y + 0.6, deck_z + size * 0.5))
        rig_card = nolight(c.card(f"{name}_rigging", size, size, drawn("rigging"), location=tuple(at)))

    if scene == "hull":
        hull_y = float(place.get("hull_y", 4.0))
        tile = 3.0
        hull_h = tile * 640 / 1024
        nolight(c.mesh_object(f"{name}_hull", [(-20, hull_y, sea_z - 0.3), (20, hull_y, sea_z - 0.3), (20, hull_y, sea_z - 0.3 + hull_h),
                                              (-20, hull_y, sea_z - 0.3 + hull_h)], [(0, 1, 2, 3)], drawn("flat_hull", True),
                              uvs=[(0, 0), (40 / tile, 0), (40 / tile, 1), (0, 1)]))

    if place.get("wall"):
        top, wy = float(place["wall"]["top"]), float(place["wall"]["y"])
        stone = drawn("stone", True)
        nolight(c.mesh_object(f"{name}_wall_face", [(-9, wy, sea_z - 2.0), (9, wy, sea_z - 2.0), (9, wy, top), (-9, wy, top)], [(0, 1, 2, 3)], stone,
                              uvs=[(-9 / 0.9, (sea_z - 2.0) / 0.9), (9 / 0.9, (sea_z - 2.0) / 0.9), (9 / 0.9, top / 0.9), (-9 / 0.9, top / 0.9)]))
        for label, colour, lo, hi, out in (("cap_ink", "231d1a", -0.075, 0.075, 0.01), ("cap", "c9bfae", -0.055, 0.055, 0.02)):
            nolight(c.mesh_object(f"{name}_wall_{label}", [(-9, wy - out, top + lo), (9, wy - out, top + lo), (9, wy - out, top + hi), (-9, wy - out, top + hi)],
                                  [(0, 1, 2, 3)], c.flat_material(f"{name}_wall_{label}", colour)))
    brighten = None
    if "brighten" in place:
        bright_mat = ws.glass_material(f"{name}_bright", 0.0, "f4f1e2")
        brighten = (nolight(c.card(f"{name}_bright", 150.0, 75.0, bright_mat, location=(0, 69.0, 37.5 + sea_z - 0.6))), bright_mat)

    props = []
    for k, spec in enumerate(place.get("props") or []):
        w, h = (0.72, 0.88) if spec.get("item") == "barrel" else (0.6, 0.3)
        file = "barrel" if spec.get("item") == "barrel" else "coil"
        size = float(spec.get("size", 1.0))
        x, y, z = spec["at"]
        props.append(nolight(c.card(f"{name}_prop{k}", w * size, h * size, drawn(file), location=(x, y, z + h * size / 2))))

    # The ship (flat card, level keel).
    ship_spec = place.get("ship")
    ship_card = None
    if ship_spec:
        file = "ship_storm" if (ship_spec.get("storm", weather == "storm")) else "ship"
        w, h = SHIP_W / SHIP_PX, SHIP_H / SHIP_PX
        z0, z1 = -(SHIP_H - SHIP_WATER) / SHIP_PX, SHIP_WATER / SHIP_PX
        ship_root = c.empty(f"{name}_ship_root")
        ship_card = nolight(c.mesh_object(f"{name}_ship", [(-w / 2, 0, z0), (w / 2, 0, z0), (w / 2, 0, z1), (-w / 2, 0, z1)], [(0, 1, 2, 3)],
                                          drawn(file), ship_root, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)]))

    mirror = place.get("mirror")
    sheet = reflection = None
    if mirror:
        nx, ny = 200, 100
        faces = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
        px, pz = np.meshgrid(np.linspace(-1.12, 1.12, nx), np.linspace(-1.12, 1.12, ny))
        colours = np.ones((nx * ny, 4), dtype=np.float32)
        sheet = (ws._make(f"{name}_mirror", np.zeros((nx * ny, 3)), faces, ws.soft_glass_material(f"{name}_mirror_mat", "ffffff"), colours),
                 px, pz, colours)
        mat = sheet[0].data.materials[0]
        nodes = mat.node_tree.nodes
        mat.node_tree.links.new(next(n for n in nodes if n.type == "VERTEX_COLOR").outputs["Color"],
                                next(n for n in nodes if n.type == "EMISSION").inputs["Color"])
        if ship_card is not None and "front" in ship_spec:
            file = "ship_storm" if (ship_spec.get("storm", weather == "storm")) else "ship"
            faint = c.image_material(f"{name}_reflect", textures / f"ship_at_sea_{file}.png", flat=True)
            tree = faint.node_tree
            mix = next(n for n in tree.nodes if n.type == "MIX_SHADER")
            tex = next(n for n in tree.nodes if n.type == "TEX_IMAGE")
            less = tree.nodes.new("ShaderNodeMath")
            less.operation = "MULTIPLY"
            less.inputs[1].default_value = 0.2
            tree.links.new(tex.outputs["Alpha"], less.inputs[0])
            tree.links.new(less.outputs[0], mix.inputs["Fac"])
            faint.surface_render_method = "BLENDED"
            w, h = SHIP_W / SHIP_PX, SHIP_H / SHIP_PX
            reflection = nolight(c.mesh_object(f"{name}_reflect", [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, -6.5), (-w / 2, 0, -6.5)], [(0, 1, 2, 3)],
                                               faint, ship_root, uvs=[(0, (SHIP_H - SHIP_WATER) / SHIP_H), (1, (SHIP_H - SHIP_WATER) / SHIP_H),
                                                                      (1, (SHIP_H - SHIP_WATER + 650) / SHIP_H), (0, (SHIP_H - SHIP_WATER + 650) / SHIP_H)]))

    # The oil: a glossy pale-gold oval low over the water.
    film = place.get("film")
    patch = nolight(c.card(f"{name}_patch", 1.0, 0.25, drawn("flat_patch"))) if film else None
    if patch is not None:
        drawn("flat_patch").surface_render_method = "BLENDED"  # a soft edge, not dithered grain
    marks = {label: c.empty(f"{name}.{label}") for label in ("ship", "hand", "film", "rail", "deck")}
    marks["rail"].location = (0, rail_y, deck_z + 1.0)
    marks["deck"].location = (0, 0.0, deck_z)

    def animate(view):
        t = ws.clock(place, view)
        swell = float(c.track(place.get("swell", 1.0), t))
        for k, (mesh, fill, y, tile_w, total, top_pad, bottom_pad) in enumerate(layers):
            sc = tile_w * swell * (1.0 + 0.0 * k)
            z_top, z_bottom = sea_z + top_pad * sc, sea_z - bottom_pad * sc
            half = total / 2
            for vertex, (x, z) in zip(mesh.data.vertices, ((-half, z_bottom), (half, z_bottom), (half, z_top), (-half, z_top))):
                vertex.co = (x, y, z)
            mesh.data.update()
            reps = total / tile_w
            speed = FLAT_SPEED[weather] * 0.58 * y * (0.5 + 0.5 * (k + 1) / len(layers)) * (-1 if k % 2 else 1)
            shift = (layer_phase[k] + t * speed / tile_w) % 1.0
            _quad_uv(mesh, shift, shift + reps)
            for vertex, (x, z) in zip(fill.data.vertices, ((-half, sea_z - 0.9 * y), (half, sea_z - 0.9 * y), (half, z_bottom + 0.02), (-half, z_bottom + 0.02))):
                vertex.co = (x, y + 0.001, z)
            fill.data.update()

        ship_at = None
        if ship_spec:
            ship_at = np.array(c.track(ship_spec.get("at", (0, 26)), t), dtype=float)
            size = float(ship_spec.get("size", 1.0))
            bob = 0.1 * size * math.sin(1.1 * t + 0.6)
            roll = math.radians(2.6) * math.sin(0.9 * t + 1.1)
            yaw = math.atan2(view["camera"].x - ship_at[0], -(view["camera"].y - ship_at[1]))
            spot = Vector((ship_at[0], ship_at[1], sea_z + bob - 0.12 * size))
            if "front" in ship_spec:  # drawn nearer along the line of sight: it looks the same, but lies over the patch
                near = float(ship_spec["front"]) / (spot - view["camera"]).length
                spot, size = view["camera"] + (spot - view["camera"]) * near, size * near
            ship_root.matrix_world = (Matrix.Translation(spot) @ Matrix.Rotation(yaw, 4, "Z")
                                      @ Matrix.Rotation(roll, 4, "Y") @ Matrix.Scale(size, 4))
            marks["ship"].location = ship_root.matrix_world @ Vector((0, 0, 0))
            hx, hz = (SHIP_HAND[0] - SHIP_W / 2) / SHIP_PX, (SHIP_WATER - SHIP_HAND[1]) / SHIP_PX
            marks["hand"].location = ship_root.matrix_world @ Vector((hx, -0.01, hz))

        if brighten is not None:
            next(n for n in brighten[1].node_tree.nodes if n.type == "MIX_SHADER").inputs["Fac"].default_value = 0.6 * float(c.track(place["brighten"], t))
        if scene == "deck" and place.get("rigging", {}).get("swing"):
            rig_card.rotation_euler = (0, math.radians(float(place["rigging"]["swing"])) * math.sin(t * 3.0), 0)
        if sheet is not None:
            obj, px, pz, colours = sheet
            u, v, w, h = (float(c.track(mirror[key], t)) for key in ("u", "v", "w", "h"))
            obj.hide_render = w < 4 or h < 2
            bpy.context.view_layer.update()
            cam_obj = bpy.context.scene.camera
            rot = cam_obj.matrix_world.to_3x3()
            right, up, ahead = rot.col[0], rot.col[1], -rot.col[2]
            f = 960.0 * cam_obj.data.lens / 36.0
            depth = float(mirror.get("depth", 6.2))
            unit = depth / f
            middle = view["camera"] + ahead * depth + right * ((u - 270) * unit) - up * ((v - 480) * unit)
            pts = (np.array(middle)[None, None, :] + px[..., None] * np.array(right) * (w / 2 * unit)
                   + pz[..., None] * np.array(up) * (h / 2 * unit))
            ws._push(obj, pts.reshape(-1, 3))
            angle = np.arctan2(pz, px)
            wobble = 1 + 0.035 * np.sin(angle * 5 + t) + 0.025 * np.sin(angle * 9 - 1.4 * t + 1.0) + 0.012 * np.sin(angle * 17)
            alpha = 0.97 * (1 - ws.smooth(np.hypot(px, pz) / wobble, 0.88, 1.03))
            far_colour, near_colour = ((212, 220, 222), (98, 134, 156)) if weather == "storm" else ((252, 242, 210), (140, 196, 226))
            mix = ws.smooth(pz + 0.12 * np.sin(px * 7 + t), -0.8, 0.8)[..., None]
            rgb_ = np.array(near_colour) * (1 - mix) + np.array(far_colour) * mix
            # a few long soft bars of light lying flat on the glassy water
            for bx_, bz_, lx_ in ((-0.35, 0.3, 0.42), (0.3, -0.12, 0.5), (-0.1, -0.5, 0.3)):
                shine = (1 - ws.smooth(np.hypot((px - bx_ - 0.03 * math.sin(t * 2)) / lx_, (pz - bz_) / 0.05), 0.75, 1.1))[..., None]
                rgb_ = rgb_ * (1 - 0.7 * shine) + np.array((250, 248, 232)) * 0.7 * shine
            # and the darker reflections of the clouds, which only still water holds
            for bx_, bz_, lx_ in ((0.15, 0.55, 0.55), (-0.3, -0.3, 0.45), (0.42, -0.55, 0.25)):
                dim = (1 - ws.smooth(np.hypot((px - bx_ - 0.05 * math.sin(t * 1.7)) / lx_, (pz - bz_) / 0.075), 0.8, 1.1))[..., None]
                rgb_ = rgb_ * (1 - 0.8 * dim) + np.array((76, 106, 130)) * 0.8 * dim
            rgb_ = rgb_ * 0.9 + np.array((250, 214, 130)) * 0.1
            s = rgb_ / 255.0
            colours[:, :3] = np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4).reshape(-1, 3)
            colours[:, 3] = alpha.ravel()
            obj.data.color_attributes["Col"].data.foreach_set("color", colours.ravel())
            obj.data.update()

        if patch is not None:
            radius = float(c.track(film.get("radius", 0.0), t))
            centre = ship_at.copy() if film.get("follow_ship") and ship_at is not None else np.array(c.track(film["at"], t), dtype=float)
            if radius < 0.05:
                patch.hide_render = True
            else:
                patch.hide_render = False
                wide = float(film.get("wide", 1.0))
                width, height = 2 * radius * wide, 2 * radius * wide / 4 * float(film.get("flat", 1.0))
                depth = float(film.get("behind", 0.5))
                for vertex, (x, z) in zip(patch.data.vertices, ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2),
                                                                (-width / 2, height / 2))):
                    vertex.co = (x, 0, z)
                patch.data.update()
                yawp = math.atan2(view["camera"].x - centre[0], -(view["camera"].y - centre[1]))
                patch.matrix_world = Matrix.Translation((centre[0], centre[1] + depth, sea_z + height * 0.28)) @ Matrix.Rotation(yawp, 4, "Z")
                marks["film"].location = (centre[0], centre[1], sea_z)
        return None

    return animate
