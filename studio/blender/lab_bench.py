"""Asset: lab_bench, a plain laboratory of 1890: a pale wall with a tall plain window, a brass gas lamp and a slate painted
1890, a long plain wooden bench, a shallow white tray of still water that takes a thin gold film, a clear glass dropper
bottle and a glass jar. No candles, no wigs, no bookshelves. The viewer stands at about (0.8, -1.5, 1.5) looking +y.

Place settings (times in seconds from the start of the Shot; "keys" is one value or [[seconds, value], ...]):

    span      seconds: if given, the set's own clock is span x the share of the Shot gone by
    tray_at   [x, y] the middle of the tray on the bench (default [1.0, 2.0]); the bench top is at z = 0.9
    dropper   {"at": keys [x, y, z] where the held spot (the glass, a third of the way down) is, "tilt": keys degrees from
              upright toward screen right (default 0), "drop_at": second a drop leaves its tip and falls to the water}.
              Leave it out for no dropper in hand (it stands in the jar's place)
    film      {"radius": keys}: the thin gold film on the tray's water, growing from where the drop landed (0 leaves it out)
    jar       false to leave the glass jar off the bench
    jar_at    [x, y]: where the jar stands (default [-0.1, 1.95])

    backdrop  (opt-in, for a chest-up head) {"shelf": [x, y, z], "lamp": [x, y, z]}: a plain wall with the tall window
              only, the wall shelves and the gas lamp with a flickering flame where given (also "slate": [x, y, z] its
              bottom middle, with "slate_size"), and no bench or anything on it
    corner    (opt-in) true: the room's corner in depth for a chest-up head, painted for a camera at (0.6, 0.6, 1.39)
              looking level along +y at 35 mm: the back wall with window and lamp and the receding side wall with its
              shelves behind the figure (at y 2.4), and the near end of the bench with tray, dropper bottle and jar in
              front of him; the lamp's glow flickers and glints blink on the water and the glass
    still     (opt-in) true: a straight-on close insert for a camera at (1.0, 0.0, 1.5): the 1890 slate leaning on the
              wall, a dropper bottle and a jar standing on the bench with their shadows, the gas lamp; its light flickers
              and a glint runs along the bottle
    shelf     in `backdrop`: [x, y, z] the middle of three wall shelves of glass bottles and flasks

It publishes empties updated every frame: <name>.grip (the held spot of the dropper), <name>.tip, <name>.tray (the middle of
the water) and <name>.bench (the middle of the bench's top edge).
"""

import math

import bpy  # noqa: F401  (the rig runs inside Blender)
import numpy as np
from mathutils import Matrix, Vector

import common as c
import water_surface_cutaway as ws

PER_METRE = 1000.0
BENCH_Z = 0.9


def _backdrop(textures, place, name, drawn, quiet):
    spec = place["backdrop"]
    quiet(c.card(f"{name}_wall", 8.0, 4.0, drawn("wall_plain"), location=(0.8, 3.4, 2.0)))
    quiet(c.card(f"{name}_foot", 8.0, 1.2, c.flat_material(f"{name}_foot", "5c6c64"), location=(0.8, 3.41, -0.55)))  # no gap below it
    if spec.get("slate"):
        size = float(spec.get("slate_size", 1.0))
        slate = c.image_material(f"{name}_slate", textures / "numeral_board_slate.png", flat=True)
        sx, sy, sz = spec["slate"]
        quiet(c.card(f"{name}_slate", 0.62 * size, 0.434 * size, slate, location=(sx, sy, sz + 0.217 * size)))
    if spec.get("shelf"):
        quiet(c.card(f"{name}_shelf", 0.56, 0.9, drawn("shelf"), location=tuple(spec["shelf"])))
    lx, ly, lz = spec["lamp"]
    quiet(c.card(f"{name}_lamp", 0.3, 0.42, drawn("lamp"), location=(lx, ly, lz)))
    glow_mat = ws.soft_glass_material(f"{name}_glow", "ffe9a0")
    ring = 32
    verts = [(lx, ly - 0.005, lz + 0.05)] + [(lx + 0.2 * math.cos(a), ly - 0.005, lz + 0.05 + 0.2 * math.sin(a))
                                             for a in np.linspace(0, math.tau, ring, endpoint=False)]
    cols = [(1, 1, 1, 0.55)] + [(1, 1, 1, 0.0)] * ring
    glow = ws._make(f"{name}_glow", verts, [(0, 1 + i, 1 + (i + 1) % ring) for i in range(ring)], glow_mat, cols)

    def animate(view):
        t = ws.clock(place, view)
        flicker = 0.8 + 0.35 * math.sin(t * 11.0) * math.sin(t * 4.1 + 1.0) + 0.2 * math.sin(t * 6.3)
        glow.scale = (1, 1, 1)
        colours = np.array(cols, dtype=np.float32)
        colours[0, 3] = 0.55 * flicker
        glow.data.color_attributes["Col"].data.foreach_set("color", colours.ravel())
        glow.data.update()
        return None

    return animate


def _still(textures, place, name, drawn, quiet):
    """The close insert, straight on: the plate of wall and bench, the slate, a dropper bottle and a jar standing on the
    bench, the gas lamp, its light flickering over slate and glass, and a glint that runs along the bottle."""
    plane, per_metre = 2.0, 466.5  # the plate stands at y = 2; a camera at (1.0, 0.0, 1.5) sees it at this many pixels

    def spot(u, v, nearer=0.0):
        # screen pixel (u, v) of the 540 x 960 frame, on a plane `nearer` metres in front of the plate
        k = (plane - nearer) / plane
        return (1.0 + (u - 270) / per_metre * k, plane - nearer, 1.5 + (480 - v) / per_metre * k)

    def card(label, mat, u, v, wide, tall, nearer=0.0):
        k = (plane - nearer) / plane
        return quiet(c.card(f"{name}_{label}", wide / per_metre * k, tall / per_metre * k, mat, location=spot(u, v, nearer)))

    card("plate", drawn("still"), 270, 480, 640, 1100)
    slate = c.image_material(f"{name}_slate", textures / "numeral_board_slate.png", flat=True)
    card("slate", slate, 270, 368, 378, 265, 0.01)
    card("bottle", drawn("bottle"), 122, 500, 74, 148, 0.03)
    card("jar", drawn("jar_solid"), 437, 517, 108, 122, 0.03)
    card("lamp", drawn("lamp"), 446, 139, 90, 126, 0.02)

    def glow(label, u, v, ru, rv, strength, nearer):
        ring = 40
        k = (plane - nearer) / plane
        centre = spot(u, v, nearer)
        verts = [centre] + [(centre[0] + ru / per_metre * k * math.cos(a), centre[1], centre[2] + rv / per_metre * k * math.sin(a))
                            for a in np.linspace(0, math.tau, ring, endpoint=False)]
        cols = [(1, 1, 1, strength)] + [(1, 1, 1, 0.0)] * ring
        obj = ws._make(f"{name}_{label}", verts, [(0, 1 + i, 1 + (i + 1) % ring) for i in range(ring)],
                       ws.soft_glass_material(f"{name}_{label}", "ffe29a"), cols)
        return obj, np.array(cols, dtype=np.float32)

    glows = [(glow("halo", 446, 130, 150, 150, 0.6, 0.015), 0.6), (glow("warm", 340, 330, 250, 200, 0.34, 0.05), 0.34)]
    glint = glow("glint", 103, 526, 6, 26, 0.95, 0.06)[0]
    home = glint.location.copy()
    star = [glow("star_up", 122, 500, 5, 26, 1.0, 0.07)[0], glow("star_side", 122, 500, 26, 5, 1.0, 0.07)[0]]
    homes = [part.location.copy() for part in star]

    def animate(view):
        t = ws.clock(place, view)
        share = view["p"]
        flicker = 0.75 + 0.45 * math.sin(t * 13.0) * math.sin(t * 5.3 + 1.0) + 0.25 * math.sin(t * 8.1)
        for (obj, cols), strength in glows:
            colours = cols.copy()
            colours[0, 3] = max(0.0, strength * flicker)
            obj.data.color_attributes["Col"].data.foreach_set("color", colours.ravel())
            obj.data.update()
        rise = (share * 28) / per_metre  # the glint climbs the bottle, then a star flashes at its shoulder
        glint.location = home + Vector((0, 0, rise))
        flash = max(0.0, 1 - abs(share - 0.75) / 0.3)
        for part, where in zip(star, homes):
            part.hide_render = flash <= 0
            part.location = where
        return None

    return animate


def _corner(textures, place, name, drawn, quiet):
    """The corner plates and their lights, placed by the screen pixel they cover at the first camera position."""
    eye, focal = Vector((0.6, 0.6, 1.39)), 960 * 35 / 36

    def at(u, v, depth):
        return eye + Vector(((u - 270) * depth / focal, depth, -(v - 480) * depth / focal))

    def plate(label, depth):
        quiet(c.card(f"{name}_{label}", 600 * depth / focal, 1070 * depth / focal, drawn(label), location=at(270, 480, depth)))

    plate("corner_back", 3.2)
    plate("corner_front", 1.5)

    def light(label, file, u, v, depth, size):
        mat = drawn(file)
        mat.surface_render_method = "BLENDED"
        return quiet(c.card(f"{name}_{label}", size * depth / focal, size * depth / focal, mat, location=at(u, v, depth)))

    halo = light("halo", "glow", 356, 348, 3.15, 190)
    stars = [(light("star_water", "star", 402, 522, 1.48, 34), 0.62, 0.28),
             (light("star_bottle", "star", 456, 442, 1.48, 30), 0.82, 0.22),
             (light("star_shelf", "star", 414, 212, 3.15, 26), 0.3, 0.22)]

    def animate(view):
        t = ws.clock(place, view)
        share = view["p"]
        flicker = 1.0 + 0.16 * math.sin(t * 17.0) * math.sin(t * 5.3 + 1.0) + 0.1 * math.sin(t * 9.1)
        halo.scale = (flicker, 1, flicker)
        for star, when, span in stars:
            flash = max(0.0, 1 - abs(share - when) / span)
            star.hide_render = flash <= 0.05
            star.scale = (flash, 1, flash)
        return None

    return animate


def build(textures, place):
    name = place.get("name", "lab")
    camera = bpy.context.scene.camera.data
    camera.clip_start, camera.clip_end = 0.05, 200.0

    def drawn(file):
        return c.image_material(f"{name}_{file}", textures / f"lab_bench_{file}.png", flat=True)

    def quiet(obj):
        obj.visible_shadow = False
        return obj

    if place.get("corner"):
        return _corner(textures, place, name, drawn, quiet)
    if place.get("still"):
        return _still(textures, place, name, drawn, quiet)
    if place.get("backdrop") is not None:
        return _backdrop(textures, place, name, drawn, quiet)
    quiet(c.card(f"{name}_wall", 8.0, 4.0, drawn("wall"), location=(0.8, 3.4, 2.0)))
    floor = c.flat_material(f"{name}_floor", "5a4636")
    quiet(c.mesh_object(f"{name}_floor", [(-6, -6, 0), (8, -6, 0), (8, 3.4, 0), (-6, 3.4, 0)], [(0, 1, 2, 3)], floor))
    wood = c.flat_material(f"{name}_bench", "8a6440")
    top = quiet(c.box(f"{name}_bench_top", (4.2, 0.8, 0.08), (0.8, 2.0, BENCH_Z - 0.04), wood, bevel=0.02))
    c.hull(top, 0.02)
    front = quiet(c.box(f"{name}_bench_front", (4.0, 0.06, 0.8), (0.8, 1.64, 0.4), c.flat_material(f"{name}_bench_front", "6a4a2c"), bevel=0.01))
    c.hull(front, 0.02)
    for x in (-1.1, 2.7):
        leg = quiet(c.box(f"{name}_leg{x}", (0.1, 0.1, 0.8), (x, 1.7, 0.4), wood, bevel=0.01))
        c.hull(leg, 0.015)

    tx, ty = place.get("tray_at", (1.0, 2.0))
    tray_w, tray_d = 0.62, 0.4
    tray_mat = c.flat_material(f"{name}_tray", "f2f2ee")
    rim_h = 0.045
    tray = quiet(c.box(f"{name}_tray_base", (tray_w, tray_d, 0.02), (tx, ty, BENCH_Z + 0.01), tray_mat, bevel=0.004))
    c.hull(tray, 0.012)
    for dx, dy, sx, sy in ((0, -tray_d / 2, tray_w, 0.02), (0, tray_d / 2, tray_w, 0.02), (-tray_w / 2, 0, 0.02, tray_d), (tray_w / 2, 0, 0.02, tray_d)):
        quiet(c.box(f"{name}_tray_rim{dx}{dy}", (sx, sy, rim_h), (tx + dx, ty + dy, BENCH_Z + rim_h / 2), tray_mat, bevel=0.003))
    water_z = BENCH_Z + 0.032
    quiet(c.mesh_object(f"{name}_water", [(tx - tray_w / 2 + 0.01, ty - tray_d / 2 + 0.01, water_z), (tx + tray_w / 2 - 0.01, ty - tray_d / 2 + 0.01, water_z),
                                          (tx + tray_w / 2 - 0.01, ty + tray_d / 2 - 0.01, water_z), (tx - tray_w / 2 + 0.01, ty + tray_d / 2 - 0.01, water_z)],
                        [(0, 1, 2, 3)], c.flat_material(f"{name}_water", "bcd8e2")))
    glass = ws.SoftFilm(f"{name}_film", 8, 48, "f2cf6e", 0.5, core=0.4)
    gloss = ws.SoftFilm(f"{name}_film_gloss", 5, 48, "fff3c0", 0.4, core=0.2)
    ring_ink = ws.Ribbons(f"{name}_ring", 1, 40, ws.glass_material(f"{name}_ring", 0.5, "ffffff"))

    jar = None
    if place.get("jar", True):
        jar = quiet(c.card(f"{name}_jar", 0.3, 0.34, drawn("jar"), location=(*place.get("jar_at", (-0.1, 1.95)), BENCH_Z + 0.17)))
    spec = place.get("dropper")
    dropper = quiet(c.card(f"{name}_dropper", 0.2, 0.52, drawn("dropper")))
    drop = quiet(c.card(f"{name}_drop", 0.03, 0.045, c.image_material(f"{name}_drop", textures / "bamboo_cane_drop.png", flat=True)))
    drop.hide_render = True
    marks = {label: c.empty(f"{name}.{label}") for label in ("grip", "tip", "tray", "bench")}
    marks["tray"].location = (tx, ty, water_z)
    marks["bench"].location = (0.8, 1.64, BENCH_Z)

    def animate(view):
        t = ws.clock(place, view)
        cam = view["camera"]
        drop.hide_render = True
        if spec:
            at = Vector(c.track(spec["at"], t))
            tilt = math.radians(float(c.track(spec.get("tilt", 0.0), t)))
            yaw = math.atan2(cam.x - at.x, -(cam.y - at.y))
            anchor = Vector((0, 0, (0.5 - 0.30) * 0.52 * 1.0 - 0.0))  # the held spot: 30% down from the top of the card, centre at z=0
            grip_local = Vector((0, 0, 0.52 * (0.5 - 0.35)))
            dropper.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(-tilt, 4, "Y") @ Matrix.Translation(-grip_local)
            tip_local = Vector((0, 0, -0.26))
            tip = dropper.matrix_world @ tip_local
            marks["grip"].location = at
            marks["tip"].location = tip
            fall_at = spec.get("drop_at")
            if fall_at is not None:
                fall = t - fall_at
                flight = math.sqrt(2 * max(tip.z - water_z, 0.02) / 9.8)
                if 0 <= fall < flight:
                    drop.hide_render = False
                    eye = Vector((tip.x, tip.y, tip.z - 0.5 * 9.8 * fall * fall))
                    drop.matrix_world = Matrix.Translation(eye) @ Matrix.Rotation(math.atan2(cam.x - eye.x, -(cam.y - eye.y)), 4, "Z")
        else:
            dropper.matrix_world = Matrix.Translation((0.2, 1.9, BENCH_Z + 0.26))
        film = place.get("film") or {}
        radius = float(c.track(film.get("radius", 0.0), t))
        have = radius > 0.01
        for part in (glass, gloss):
            part.hide(not have)
        if have:
            rx, ry = min(radius, tray_w / 2 - 0.02), min(radius * 0.7, tray_d / 2 - 0.02)
            wob = lambda a_: 1 + 0.04 * np.sin(2 * a_ + 0.5 * t)
            glass.disc((tx, ty), rx, ry, water_z + 0.003, wobble=wob)
            gloss.disc((tx - 0.2 * rx, ty + 0.15 * ry), 0.5 * rx, 0.3 * ry, water_z + 0.005, wobble=wob)
        ring_ink.hide(True)
        return None

    return animate
