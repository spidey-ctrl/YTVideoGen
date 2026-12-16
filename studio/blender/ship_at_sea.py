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
                crisp     (opt-in) no faint line at the top edge of each swell card
                plain_caps (opt-in) storm swell with a lip of foam on its crests, not outlined white caps
                          (glass.soft_mirror: a finely blurred mirror; glass.rows: keys 0..1, ripple rows that recede;
                          glass.no_flecks: no spray flecks)
                glass     (opt-in) paint the sea and sky pixel by pixel in place of the swell cards and sky card, with
                          depth: {"clear": keys 0..1 how far the sky opens, "depth": metres of the picture (behind
                          everything near)}, and for a calm area that mirrors the sky and the ship: {"u", "v", "w", "h":
                          keys, its middle and size in pixels of a 540 x 960 frame, "glints": [[across, down, pixels]]}.
                          A calm area needs a ship with "front" and "afloat"; "roll_deg" and "settle": keys 0..1 give a
                          roll that dies away
                glass.look  (opt-in) "day" or "dusk": a fair sky and sea in place of the storm's (see sea_looks); glass.foam:
                          keys, how much foam the swell carries; glass.dim: keys 0..1 the whole picture darkens;
                          glass.sharp: keys 0..1 the ship's reflection stops wavering; glass.base: true fills the far sea
                          up to the horizon, for a raised camera whose swell rows stop short of it; glass.smear: degrees of
                          sky the reflection is drawn out over, up and down
                ship.flip / ship.crew  (opt-in) true: bow to the left / false: nobody aboard (with afloat)
                cards     (opt-in) a list of {"file", "u", "v", "w", "depth", "bob"}: a drawing ship_at_sea_<file>.png
                          facing the camera, its middle at pixel u, v of a 540 x 960 frame, w pixels wide, depth metres
                          away, bobbing "bob" pixels
                rigging.file  (opt-in) "clean": ropes that run down to the rail, no loose blocks
It publishes empties updated every frame: <name>.ship (the ship's waterline middle), <name>.hand (the fist of the
leaning sailor at the rail, for a jar), <name>.film (the middle of the patch), <name>.rail (the middle of the top
of the rail: deck scene) and <name>.deck (the deck floor, where a man stands).
"""

import math

import bpy  # noqa: F401  (the rig runs inside Blender)
import numpy as np
from mathutils import Matrix, Vector

import common as c
import glass_water as gw
import sea_looks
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


def _quad_uv(mesh_obj, u0, u1, inset=0.0):
    layer = mesh_obj.data.uv_layers[0]
    lo, hi = inset, 1.0 - inset
    layer.data.foreach_set("uv", np.array([u0, lo, u1, lo, u1, hi, u0, hi], dtype=np.float32))


# Clouds of the painted storm sky, by bearing and height in degrees: (bearing, height, half width, half depth). The far
# ones are small and crowded, the near ones big, so that the sky goes back into the distance.
_rng = np.random.default_rng(77)
STORM_CLOUDS = tuple(
    [(float(a + _rng.uniform(-2, 2)), float(h + _rng.uniform(-0.5, 0.5)), float(w * _rng.uniform(0.75, 1.25)), float(d))
     for a in np.arange(low, high, step)]
    for low, high, step, h, w, d in ((-34, 35, 6.0, 3.4, 2.4, 0.9), (-33, 35, 9.5, 7.6, 4.2, 1.7),
                                     (-32, 36, 13.0, 14.5, 6.4, 2.9), (-30, 40, 17.0, 25.0, 9.5, 4.6)))
CLOUD_TONES = (((142, 152, 170), (118, 128, 150), (176, 184, 194)), ((112, 122, 146), (88, 98, 124), (164, 172, 188)),
               ((88, 96, 122), (66, 72, 98), (140, 148, 168)), ((68, 76, 102), (48, 54, 80), (112, 120, 144)))


def _storm_sky(eye, az, el, clear, t):
    """A storm sky with depth that opens over the middle: a glow and shafts of light (soft), with flat-drawn clouds in
    four rows from far to near drawing apart. Used for the sky and, mirrored, for the calm water."""
    stops = (-2, 3, 9, 16, 26, 45)
    colours = ((170, 178, 186), (152, 164, 178), (124, 136, 158), (104, 114, 140), (80, 90, 116), (58, 66, 92))
    rgb = np.stack([np.interp(el, stops, [col[i] for col in colours]) for i in range(3)], axis=-1)
    reach = np.hypot(az / 17.0, (el - 10.0) / 12.0)
    glow = np.clip(1 - reach, 0, 1) ** 1.3 * (0.35 + 0.65 * clear)
    rgb = gw.over(rgb, (252, 238, 200), np.clip(glow * 1.35, 0, 1))
    bearing = np.arctan2(az, np.maximum(22.0 - el, 0.5))
    shaft = np.clip(np.sin(bearing * 13 + 0.7) * 2.2 - 1.0, 0, 1) * np.clip(1 - np.abs(bearing) / 1.3, 0, 1)
    rgb = gw.over(rgb, (246, 236, 208), shaft * np.clip((22 - el) / 14, 0, 1) * np.clip(el / 4, 0, 1) * 0.3 * clear)
    for row, (clouds, (body_c, under_c, rim_c)) in enumerate(zip(STORM_CLOUDS, CLOUD_TONES)):
        part = (1.0 + 2.2 * row) * clear
        moved = [(x + math.copysign(part * max(0.0, 1 - abs(x) / 30), x) + 0.25 * t * (row + 1), y, w, d) for x, y, w, d in clouds
                 if not (abs(x) < 3 + 2.5 * row and row > 0)]
        body, under = gw.puffs(eye, az, el, moved)
        lit, _ = gw.puffs(eye, az, el + 0.12 * (row + 1.6), moved)
        rgb = gw.over(rgb, rim_c, body)
        rgb = gw.over(rgb, body_c, body * lit)
        rgb = gw.over(rgb, under_c, under * lit)
        rgb = gw.over(rgb, (250, 236, 202), body * np.clip(glow * 0.55, 0, 1))  # the light catches the near clouds' edges
    return rgb


# The painted sea's rows of swell, by distance from the camera in metres.
SEA_ROWS = tuple(float(4.2 * 1.19 ** k) for k in range(24))


def _painted_sea(rgb, eye, horizon, height, t, swell, flatten, look=sea_looks.LOOKS["storm"], foam_k=1.0):
    """Rows of swell drawn far to near, each smaller and paler with distance. `height` is the camera above the sea;
    flatten(u, v) is 0 where the water is calm and 1 where the sea runs free."""
    u, v = eye.u, eye.v
    for k in range(len(SEA_ROWS) - 1, -1, -1):
        far = SEA_ROWS[k]
        level = horizon + eye.f * height / far
        x = (u - 270.0) / eye.f * far
        a = math.tau / (6.0 + 1.3 * math.sin(k * 2.7))
        drift = t * (1.5 + 0.4 * math.sin(k)) * (-1 if k % 2 else 1)
        peak = (1 - np.abs(np.sin(0.5 * (a * x + k * 2.4 + 0.5 * drift)))) ** 1.7
        wave = 1.9 * peak - 0.55 + 0.34 * np.sin(2.35 * a * x + k * 1.3 + drift) + 0.12 * np.sin(5.3 * a * x + k)
        free = flatten(u, np.full_like(u, level))
        crest = level - eye.f * 0.5 * swell * wave * free / far
        below = v - crest
        cover = eye.cover(-below)
        if not cover.any():
            continue
        haze = float(ws.smooth(far, 9.0, 150.0))
        def tone(colour):
            return np.array(colour, dtype=float) * (1 - haze) + np.array(look["haze"]) * haze
        band = max(eye.f * 0.9 / far, 2.0)
        deep = np.clip(below / band, 0, 1)[..., None]
        shade = tone(look["crest"]) * (1 - deep) + tone(look["trough"]) * deep
        if k % 2:
            shade = shade * 0.93
        # thin lines of light running down the face of the swell
        run = np.sin(x * 2.3 + 2.0 * np.sin(x * 0.7 + k) + below * far / eye.f * 7.0)
        face = np.clip((run - 0.86) * 9, 0, 1) * np.clip(1 - below / band, 0, 1) * np.clip(below / (band * 0.12), 0, 1)
        shade = gw.over(shade, tone(look["light"]), face * free * 0.7)
        rgb = gw.over(rgb, shade, cover)
        lip = max(eye.f * 0.05 / far, 0.8)
        rgb = gw.over(rgb, tone(look["lip"]), eye.cover(np.abs(below - lip * 0.6) - lip * 0.6) * (0.4 + 0.6 * free))
        # foam on the peaks: a ragged white lip that thins to nothing
        foam = np.clip((peak - 0.55) * 2.6, 0, 1) * (np.sin(x * 0.9 + k * 3.1 + 0.3 * drift) > -0.2) * free * foam_k
        thick = eye.f * 0.17 / far * foam * (1 + 0.45 * np.sin(x * 9.0 + k) + 0.25 * np.sin(x * 23.0))
        rgb = gw.over(rgb, tone(look["foam"]), eye.cover(np.maximum(-below, below - thick)) * (foam > 0.02))
    return rgb


def _blurred(picture, reach, axis):
    """A box blur of `reach` pixels either way along one axis, with the edge pixels carried on."""
    pad = [(0, 0)] * picture.ndim
    pad[axis] = (reach + 1, reach)
    total = np.cumsum(np.pad(picture, pad, mode="edge"), axis=axis, dtype=float)
    size, span = picture.shape[axis], 2 * reach + 1
    return (np.take(total, range(span, span + size), axis=axis) - np.take(total, range(0, size), axis=axis)) / span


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
                             drawn(f"flat_wave_{'plain_' if place.get('plain_caps') else ''}{weather}_{k}", True), uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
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
        rig_card = nolight(c.card(f"{name}_rigging", size, size, drawn("rigging_" + spec["file"] if "file" in spec else "rigging"),
                                  location=tuple(at)))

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
        if ship_spec.get("afloat"):  # opt-in: full sails, and the hull cut at the waterline
            file = "ship_storm_afloat" if ship_spec.get("crew", True) else "ship_storm_nocrew_afloat"
        afloat_file = file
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

    cards = []
    for k, spec in enumerate(place.get("cards") or []):
        mat = drawn(spec["file"])
        image = next(n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE").image
        card = nolight(c.mesh_object(f"{name}_card{k}", [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], [(0, 1, 2, 3)], mat,
                                     uvs=[(0, 0), (1, 0), (1, 1), (0, 1)]))
        cards.append((card, spec, image.size[1] / image.size[0], k))

    # Opt-in painted sea and sky (see glass_water), with a calm area that mirrors the sky and the ship.
    glass = place.get("glass")
    pane = None
    if glass:
        pane = gw.Sheet(f"{name}_glass", [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)])
        ship_picture = gw.texture(textures / f"ship_at_sea_{afloat_file}.png") if ship_spec else None
        for obj in bpy.data.objects:
            if obj.name == f"{name}_sky" or obj.name.startswith(f"{name}_swell"):
                obj.hide_render = True
        spray = np.random.default_rng(5)
        flecks = [(float(spray.uniform(0, math.tau)), float(spray.uniform(0.95, 1.3)), float(spray.uniform(9, 30)),
                   float(spray.uniform(1.0, 2.2))) for _ in range(46)]

    def paint_glass(t, swell):
        clear = float(c.track(glass.get("clear", 0.0), t))
        cam_obj = bpy.context.scene.camera
        bpy.context.view_layer.update()
        depth = float(glass.get("depth", 5.4))
        half_h = depth * 18.0 / cam_obj.data.lens * 1.04
        half_w = half_h * 0.5625
        pane.place([cam_obj.matrix_world @ Vector((x * half_w, y * half_h, -depth)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        eye = gw.View(pane)
        az, el = eye.angles()
        ahead = eye.rot @ np.array((0.0, 0.0, -1.0))
        horizon = 480.0 + eye.f * ahead[2] / math.hypot(ahead[0], ahead[1])
        calm = "u" in glass
        if calm:
            u0, v0, wide, deep = (float(c.track(glass[key], t)) for key in ("u", "v", "w", "h"))
            a, b = wide / 2, deep / 2

        def field(u, v):
            """Pixels outside the calm area's smooth edge."""
            qx, qy = (u - u0) / a, (v - v0) / b
            qy = np.where(qy < 0, qy * 1.1, qy)
            return (np.hypot(qx, qy) - 1) * b

        flatten = (lambda u, v: ws.smooth(field(u, v), -6.0, 70.0)) if calm else (lambda u, v: np.ones_like(u))
        name_ = glass.get("look", "storm")
        look = sea_looks.LOOKS[name_]
        sky_of = ((lambda a_, e_: _storm_sky(eye, a_, e_, clear, t)) if name_ == "storm"
                  else (lambda a_, e_: sea_looks.sky(name_, eye, a_, e_, t)))
        sky = sky_of(az, el)
        under = sky.copy()
        if glass.get("base"):  # opt-in: water right up to the horizon, pale there and dark nearer
            fall = np.clip((eye.v - horizon) / 170.0, 0, 1)[..., None]
            far_sea = ((np.array(look["crest"]) + np.array(look["haze"])) / 2 * (1 - fall) + np.array(look["trough"]) * fall)
            under = gw.over(under, far_sea, eye.cover(horizon - eye.v))
        sea = _painted_sea(under, eye, horizon, eye.eye[2] - sea_z, t, swell, flatten, look,
                           float(c.track(glass.get("foam", 1.0), t)))
        rgb = np.where((eye.v >= horizon - 70)[..., None], sea, sky)
        if calm:
            theta = np.arctan2((eye.v - v0) / b, (eye.u - u0) / a)
            inside, edge = gw.ragged(eye, field(eye.u, eye.v), theta, t)
            inside = inside * (eye.v > horizon + 3)
            mirrored = -el + 0.14 * np.sin(el * 8.0 + 2.0 * t)
            glassy = sky_of(az + 0.2 * np.sin(el * 5.0 - 1.6 * t), mirrored)
            smear = float(glass.get("smear", 0.0))
            if smear:  # opt-in: the mirrored sky drawn out up and down, so that its clouds are no hard dark shapes
                glassy = sum(sky_of(az + 0.2 * np.sin(el * 5.0 - 1.6 * t), mirrored + smear * o)
                             for o in (-1.0, -0.6, -0.2, 0.2, 0.6, 1.0)) / 6.0
            if glass.get("soft_mirror"):  # opt-in: the mirrored sky blurred, mostly up and down, so no steps or box shapes show
                for axis_, share in ((0, 0.11), (1, 0.05), (0, 0.11), (1, 0.05)):
                    glassy = _blurred(glassy, max(1, int(glassy.shape[axis_] * share)), axis_)
            near = np.clip((eye.v - (v0 - b)) / deep, 0, 1)
            glassy = gw.over(glassy, look["deep"], (0.22 + 0.56 * near ** 1.2) * float(glass.get("dark", 1.0)))  # opt-in: paler
            glassy = gw.over(glassy, look["edge"], edge * 0.45)  # the reflection fades toward the ripples

            if ship_spec:
                # the ship, mirrored about its waterline, on its own card
                m = np.array(ship_root.matrix_world)
                back = np.linalg.inv(m)
                origin = back[:3, :3] @ eye.eye + back[:3, 3]
                ray = eye.dir @ back[:3, :3].T
                s_ = -origin[1] / ray[..., 1]
                lx, lz = origin[0] + s_ * ray[..., 0], origin[2] + s_ * ray[..., 2]
                foot = float(glass.get("foot", -0.14))
                below = np.clip(foot - lz, 0, None)
                waver = 0.05 * (1 - 0.85 * float(c.track(glass.get("sharp", 0.0), t)))
                lx = lx + waver * np.sin(lz * 11.0 + 2.4 * t) * np.clip(below * 0.8, 0, 1)
                src = foot + below / float(glass.get("squash", 0.85))
                colour, seen = gw.sample(ship_picture, (lx * SHIP_PX + SHIP_W / 2) / SHIP_W, (src * SHIP_PX + SHIP_H - SHIP_WATER) / SHIP_H)
                seen = seen * (lz < foot)
                for level, half in ((foot - 1.5, 0.06), (foot - 2.6, 0.11), (foot - 3.5, 0.16), (foot - 4.3, 0.2)):
                    seen = seen * (1 - eye.cover(eye.pixels_from(np.abs(lz - level) - half)))  # bars of glassy light
                seen = seen * np.clip(1 - (below - 2.5) / 4.5, 0, 1)
                glassy = gw.over(glassy, colour * 0.7 + np.array(look["wet"]) * 0.3, seen)
            rgb = gw.over(rgb, glassy, inside)
            # a few level strokes of light where the hull meets the water, and round the calm area's edge
            if ship_spec:
                foot_u, foot_v = eye.project(m[:3, :3] @ np.array((0.1, 0.0, foot)) + m[:3, 3])
                long = 6.0 * np.linalg.norm(m[:3, 0]) * eye.f / np.linalg.norm(m[:3, 3] - eye.eye)
                hull = [(foot_u + o * long, foot_v + d + 1.5 * math.sin(3 * t + o * 9), w * long, h) for o, d, w, h in
                        ((-0.72, 1.0, 0.22, 2.2), (-0.22, 3.0, 0.17, 1.6), (0.3, 1.5, 0.24, 2.0), (0.82, -1.0, 0.16, 2.4),
                         (-0.5, 7.0, 0.1, 1.2), (0.6, 8.0, 0.12, 1.2))]
                rgb = gw.dashes(rgb, eye, hull, look["hull"], 0.9)
            around = [(u0 + a * r * math.cos(q), v0 + b * r * math.sin(q), half, thick) for q, r, half, thick in flecks
                      if v0 + b * r * math.sin(q) > horizon + 8]
            if not glass.get("no_flecks"):
                rgb = gw.dashes(rgb, eye, around, look["fleck"], 0.8)
            if glass.get("rows"):  # opt-in: long low ripples in rows that crowd toward the horizon, so the calm water recedes
                seeded = np.random.default_rng(31)
                shown = float(c.track(glass["rows"], t))
                pale, dark_ = [], []
                drop = 9.0
                while drop < 560.0:
                    for _ in range(3):
                        u_ = float(seeded.uniform(-60, 600)) + 6.0 * t
                        half = drop * float(seeded.uniform(0.12, 0.34)) + 6.0
                        v_ = horizon + drop * float(seeded.uniform(0.94, 1.08))
                        pale.append((u_, v_, half, 0.7 + drop * 0.006))
                        dark_.append((u_ + half * 0.3, v_ + 1.6 + drop * 0.014, half * 0.8, 0.7 + drop * 0.007))
                    drop *= 1.17
                rgb = gw.dashes(rgb, eye, dark_, look["deep"], 0.5 * shown)
                rgb = gw.dashes(rgb, eye, pale, (214, 226, 232), 0.55 * shown)
            spots = [(u0 + ox * a, v0 + oy * b, size) for ox, oy, size in glass.get("glints", ())]
            rgb = gw.glints(rgb, eye, spots, t, inside)
        if "dim" in glass:
            rgb = rgb * (1 - float(c.track(glass["dim"], t))) + np.array((24, 26, 44)) * float(c.track(glass["dim"], t))
        pane.paint(rgb, np.ones_like(az))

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
            _quad_uv(mesh, shift, shift + reps, 0.002 if place.get("crisp") else 0.0)  # crisp: no bleed across the top
            for vertex, (x, z) in zip(fill.data.vertices, ((-half, sea_z - 0.9 * y), (half, sea_z - 0.9 * y), (half, z_bottom + 0.02), (-half, z_bottom + 0.02))):
                vertex.co = (x, y + 0.001, z)
            fill.data.update()

        ship_at = None
        if ship_spec:
            ship_at = np.array(c.track(ship_spec.get("at", (0, 26)), t), dtype=float)
            size = float(ship_spec.get("size", 1.0))
            bob = 0.1 * size * math.sin(1.1 * t + 0.6)
            roll = math.radians(float(ship_spec.get("roll_deg", 2.6))) * math.sin(3.1 * t if "roll_deg" in ship_spec else 0.9 * t + 1.1)
            if "settle" in ship_spec:  # opt-in keys 0..1: the roll and bob die away
                calmed = 1 - float(c.track(ship_spec["settle"], t))
                roll, bob = roll * calmed, bob * calmed
            yaw = math.atan2(view["camera"].x - ship_at[0], -(view["camera"].y - ship_at[1]))
            spot = Vector((ship_at[0], ship_at[1], sea_z + bob - 0.12 * size))
            if "front" in ship_spec:  # drawn nearer along the line of sight: it looks the same, but lies over the patch
                near = float(ship_spec["front"]) / (spot - view["camera"]).length
                spot, size = view["camera"] + (spot - view["camera"]) * near, size * near
            ship_root.matrix_world = (Matrix.Translation(spot) @ Matrix.Rotation(yaw, 4, "Z")
                                      @ Matrix.Rotation(roll, 4, "Y") @ Matrix.Scale(size, 4))
            if ship_spec.get("flip"):
                ship_root.matrix_world = ship_root.matrix_world @ Matrix.Scale(-1, 4, (1, 0, 0))
            marks["ship"].location = ship_root.matrix_world @ Vector((0, 0, 0))
            hx, hz = (SHIP_HAND[0] - SHIP_W / 2) / SHIP_PX, (SHIP_WATER - SHIP_HAND[1]) / SHIP_PX
            marks["hand"].location = ship_root.matrix_world @ Vector((hx, -0.01, hz))

        if glass:
            paint_glass(t, swell)
        if cards:
            bpy.context.view_layer.update()
            cam_world = bpy.context.scene.camera.matrix_world
            f = 960.0 * bpy.context.scene.camera.data.lens / 36.0
            for card, spec, ratio, k in cards:
                depth = float(spec.get("depth", 3.0))
                wide = float(c.track(spec["w"], t))
                u, v = float(c.track(spec["u"], t)), float(c.track(spec["v"], t))
                v += float(spec.get("bob", 0.0)) * math.sin(3.2 * t + k)
                for vertex, (x, y) in zip(card.data.vertices, ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))):
                    pu, pv = u + x * wide, v - y * wide * ratio
                    vertex.co = cam_world @ Vector(((pu - 270) * depth / f, (480 - pv) * depth / f, -depth))
                card.data.update()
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
