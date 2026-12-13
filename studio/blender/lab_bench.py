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

    backdrop  (opt-in, for a chest-up head) {"slate": [x, y, z], "slate_size": 1.0, "lamp": [x, y, z]}: a plain wall with the
              tall window only, the slate (its bottom middle) and the gas lamp with a flickering flame where given,
              and no bench or anything on it
    insert    (opt-in) true: the bench seen from above for a close insert: planks, the tray of blue rippled water
              with a mirror patch spreading over it (film radius, metres), the dropper bottle and jar behind it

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
    size = float(spec.get("slate_size", 1.0))
    slate = c.image_material(f"{name}_slate", textures / "numeral_board_slate.png", flat=True)
    sx, sy, sz = spec["slate"]
    quiet(c.card(f"{name}_slate", 0.62 * size, 0.434 * size, slate, location=(sx, sy, sz + 0.217 * size)))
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


def _insert(textures, place, name, drawn, quiet):
    tx, ty = place.get("tray_at", (1.0, 2.0))
    planks = drawn("planks")
    next(n for n in planks.node_tree.nodes if n.type == "TEX_IMAGE").extension = "REPEAT"
    quiet(c.mesh_object(f"{name}_top", [(tx - 3, ty - 3, BENCH_Z), (tx + 3, ty - 3, BENCH_Z), (tx + 3, ty + 4, BENCH_Z), (tx - 3, ty + 4, BENCH_Z)],
                        [(0, 1, 2, 3)], planks, uvs=[(0, 0), (6, 0), (6, 7), (0, 7)]))
    w, d = 0.62, 0.44

    def sheet(label, grow, z, colour):
        hw, hd = w / 2 + grow, d / 2 + grow
        quiet(c.mesh_object(f"{name}_{label}", [(tx - hw, ty - hd, z), (tx + hw, ty - hd, z), (tx + hw, ty + hd, z), (tx - hw, ty + hd, z)],
                            [(0, 1, 2, 3)], c.flat_material(f"{name}_{label}", colour)))

    sheet("tray_ink", 0.052, BENCH_Z + 0.004, "231d1a")
    sheet("tray", 0.043, BENCH_Z + 0.006, "f6f4ee")
    sheet("tray_inner", 0.008, BENCH_Z + 0.008, "8c9aa2")
    sheet("water", 0.0, BENCH_Z + 0.010, "4f86a6")
    rng = np.random.default_rng(4)
    gx, gy = np.meshgrid(np.linspace(-0.43, 0.43, 7), np.linspace(-0.42, 0.42, 8))
    homes = np.stack([tx + gx.ravel() * w + rng.uniform(-0.02, 0.02, gx.size), ty + gy.ravel() * d + rng.uniform(-0.012, 0.012, gx.size)], axis=1)
    strokes = ws.Strokes(name, homes, 0.17)
    for ribbons in (strokes.dark, strokes.pale):
        ribbons.obj.location.z = BENCH_Z - 0.019
    mirror = ws.MirrorSheet(f"{name}_mirror", tx - w / 2, tx + w / 2, ty - d / 2, ty + d / 2, nx=200, ny=150, z=BENCH_Z + 0.015,
                            sky=((0, (240, 236, 218)), (45, (214, 232, 242)), (90, (176, 208, 232))))
    # the dropper stands in its bottle; a second, empty jar beside it
    for label, file, x, y, z, cw, ch in (("bottle", "dropper", tx - 0.15, ty + 0.37, 0.2, 0.15, 0.39), ("bottle_glass", "jar", tx - 0.15, ty + 0.36, 0.11, 0.21, 0.24),
                                         ("jar", "jar", tx + 0.17, ty + 0.36, 0.09, 0.18, 0.2)):
        quiet(c.card(f"{name}_{label}", cw, ch, drawn(file), location=(x, y, BENCH_Z + z)))

    def animate(view):
        t = ws.clock(place, view)
        radius = float(c.track((place.get("film") or {}).get("radius", 0.0), t))
        shapes = [{"oval": [tx, ty, radius, radius * 0.75]}]
        mask = ws.mirror_mask(shapes, mirror.x, mirror.y, t * 0.3, 0.008) if radius > 0.02 else np.zeros_like(mirror.x)
        if radius > 0.42:
            mask = np.ones_like(mirror.x)
        # the window's frame, mirrored in the still water
        mirror.set(view["camera"], mask, (), t)
        if not mirror.obj.hide_render:
            u, v = (mirror.x - tx) / w, (mirror.y - ty) / d
            bars = (np.abs(u - 0.17 - 0.25 * v) < 0.11) & (np.abs(v - 0.12) < 0.3)
            frame = bars & ~((np.abs(u - 0.17 - 0.25 * v) < 0.012) | (np.abs(v - 0.12) < 0.016))
            colours = mirror.colours.reshape(*mirror.x.shape, 4)
            colours[frame, :3] = colours[frame, :3] * 0.25 + 0.75
            mirror.obj.data.color_attributes["Col"].data.foreach_set("color", mirror.colours.ravel())
            mirror.obj.data.update()

        def mask_at(x, y):
            return ws.mirror_mask(shapes, x, y, t * 0.3, 0.008) if radius > 0.02 else np.zeros_like(x)

        strokes.set(t, (1.0, 0.0), mask_at, drift=0.05)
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

    if place.get("insert"):
        return _insert(textures, place, name, drawn, quiet)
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
