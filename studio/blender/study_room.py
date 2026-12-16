"""Asset: study_room, an 18th-century interior in three dressings, chosen with `dressing`:

    "study"     a minister's study: a heavy desk with drawers, a chair, a window with a shaft of light, tall shelves of
                books, a candle on the desk and a globe-less corner. Back wall at y 2.8, side walls at x -3.6 and 3.6.
                A seated man sits behind the desk: stand him at y = desk y + 0.62 (the desk hides his lap)
    "society"   the hall of the Royal Society: a dark red curtain and three tall arched windows on the back wall
                (y 6.0), a carved lectern at (0, 2.2), long benches down both sides and two tiers of benches across
                the back, wall lamps. Seat men on the benches with gentleman's "seated" setting
    "print"     a printing-shop corner: a wooden screw press whose bar can be pulled, a type case, a bound volume on a
                table, printed sheets hung to dry, a window and wall lamps. Back wall at y 2.8

The floor is z 0 and the camera looks toward +y. Place settings (times in seconds from the start of the Shot;
"keys" means one value or [[seconds, value], ...]; a point is [x, y, z]):

    dressing  "study" (default), "society" or "print"
    desk      [x, y]: where the middle of the desk stands (study; default [0.75, 1.5]); its top is at z 0.76
    candle    [x, y, z]: where the candle's foot is (study: on the desk's left end; print: on the table)
    press     [x, y]: where the middle of the press stands (print; default [-0.5, 1.9])
    bar       keys 0..1: how far the press bar has been pulled toward the viewer (print; default 0): its end sweeps from
              [px - 0.78, py - 0.48] to [px - 0.23, py - 0.48] while the platen goes down with it
    lamp      keys: 0..1 brightness of the window light (default 1)

    plain     true (study): no bookshelves, books or chair: a bare wall, the window, the desk and the candle
    pedestal  true: a slim wooden stand carries the candle where it is
    front_panel  true (study): a panel closes the gap between the desk's pedestals
    apron     metres the desk top reaches farther toward the viewer (0), so that its front is out of a close picture
    no_desk   true: no desk either
    night     true (study): a night-blue window with the candle's reflection, and the daylight turned down
    chair_back  [x, y, top_z, width] (study): a tall drawn chair back, for a man seated in front of it
    planks    true (study): the desk top is dark planks drawn from above, seams running away, with a warm candle pool

It publishes empties, updated every frame, for hands and for other assets (only those that the dressing has):
    <name>.desk_top  the middle of the desk's top       <name>.candle  the top of the candle
    <name>.lectern_top  the middle of the lectern's sloped top (its front edge is <name>.lectern_edge)
    <name>.press_bar  the end of the press bar nearest the viewer      <name>.bed  the middle of the type bed
    <name>.table_top  the middle of the table's top       <name>.volume  the top of the bound volume
"""

import math
import random

import bpy
from mathutils import Matrix, Vector

import numpy as np

import common as c
import water_surface_cutaway as ws
import workshop_parts as w

BOOK_COLOURS = ("7a2a2a", "2f4f7a", "4a6a3a", "8a6a2a", "5a3a2a", "3a3a5a", "9a7a4a")


def _plane(points, mat, tile=None, name="plane"):
    points = [Vector(p) for p in points]
    if tile:
        along = (points[1] - points[0]).normalized()
        normal = along.cross(points[-1] - points[0]).normalized()
        up = normal.cross(along)
        uvs = [((p - points[0]).dot(along) / tile[0], (p - points[0]).dot(up) / tile[1]) for p in points]
    else:
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)][:len(points)]
    obj = c.mesh_object(name, points, [tuple(range(len(points)))], mat, uvs=uvs)
    obj.visible_shadow = False
    return obj


def _lights(window_x, wall_y):
    scene = bpy.context.scene
    world = bpy.data.worlds.new("study_air")
    world.use_nodes = True
    background = world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = c.rgb("bfa88c")
    background.inputs["Strength"].default_value = 0.85
    scene.world = world
    for name, color, energy, rotation, shadows in (("window_sun", (1.0, 0.9, 0.7), 3.2, (-52, 0, 28), True),
                                                   ("front_fill", (1.0, 0.94, 0.84), 1.8, (50, 0, -22), False)):
        light = bpy.data.lights.new(name, "SUN")
        light.color, light.energy, light.angle = color, energy, math.radians(3)
        light.use_shadow = shadows
        obj = c.link(bpy.data.objects.new(name, light))
        obj.rotation_euler = tuple(math.radians(v) for v in rotation)


def _glow(at, energy=40):
    glow = bpy.data.lights.new("flame_glow", "POINT")
    glow.color, glow.energy, glow.shadow_soft_size = (1.0, 0.62, 0.3), energy, 0.12
    glow.use_shadow = False
    spot = c.link(bpy.data.objects.new("flame_glow", glow))
    spot.location = Vector(at) + Vector((0, -0.12, 0.3))
    return spot


def _flame(parent_at, size=1.0):
    """A teardrop flame (a bright core inside an amber body), pointing up, with its foot at parent_at."""
    outline = [(0.0, 0.0), (0.019, 0.011), (0.028, 0.03), (0.02, 0.056), (0.007, 0.082), (0.0, 0.105), (-0.007, 0.082),
               (-0.02, 0.056), (-0.028, 0.03), (-0.019, 0.011)]
    flame = c.mesh_object("flame", [(x * size, 0.0, z * size) for x, z in outline], [tuple(range(len(outline)))],
                          c.flat_material("flame", "ffa826"))
    core = [(0.0, 0.004), (0.011, 0.014), (0.015, 0.03), (0.008, 0.05), (0.0, 0.066), (-0.008, 0.05), (-0.015, 0.03), (-0.011, 0.014)]
    inner = c.mesh_object("flame_core", [(x * size, -0.002, z * size) for x, z in core], [tuple(range(len(core)))],
                          c.flat_material("flame_core", "fff3b8"))
    inner.parent = flame
    flame.location = parent_at
    flame.visible_shadow = False
    inner.visible_shadow = False
    return flame


def _candle(at):
    wax = w.lit("candle_wax", "f2e6c4", rough=0.6, glow=0.6)
    brass = w.lit("candle_brass", "b78a3a", rough=0.4)
    root = c.empty("candle", at)
    w.lathe("candle_dish", [(0.0, 0.0, 0), (0.07, 0.0, 0), (0.075, 0.02, 0), (0.0, 0.02, 0)], [brass], root, outline=0.004,
            segments=20)
    c.hull(c.cylinder("candle_stick", 0.03, 0.2, (0, 0, 0.12), wax, root), 0.004)
    flame = _flame(Vector(at) + Vector((0, 0, 0.23)), 1.3)
    return root, flame


def _books(rng, x0, x1, y, z, mats, tall=(0.2, 0.32)):
    x = x0
    while x < x1 - 0.06:
        thick, height = rng.uniform(0.035, 0.07), rng.uniform(*tall)
        w.inked_box("book", (thick, 0.22, height), (x + thick / 2, y, z + height / 2), rng.choice(mats), bevel=0.004, ink=0.003)
        x += thick + 0.004


def _room(textures, rng, wall_y, side_x, top, mats):
    wall = w.picture("room_wall", textures / "study_room_wall.png", rough=0.95, glow=0.2)
    boards = w.picture("room_floor", textures / "study_room_floor.png", rough=0.8, glow=0.1)
    _plane([(-side_x, -5, 0), (side_x, -5, 0), (side_x, wall_y, 0), (-side_x, wall_y, 0)], boards, (2.0, 2.0), "floor")
    _plane([(-side_x, wall_y, 0), (side_x, wall_y, 0), (side_x, wall_y, top), (-side_x, wall_y, top)], wall, (2.0, 2.0), "back_wall")
    _plane([(-side_x, -5, 0), (-side_x, wall_y, 0), (-side_x, wall_y, top), (-side_x, -5, top)], wall, (2.0, 2.0), "left_wall")
    _plane([(side_x, wall_y, 0), (side_x, -5, 0), (side_x, -5, top), (side_x, wall_y, top)], wall, (2.0, 2.0), "right_wall")


def _window(textures, x, z, width, height, wall_y, file, wood):
    glass = c.card("window", width, height, w.flat(f"window_{file}", textures / f"study_room_{file}.png"), location=(x, wall_y - 0.04, z))
    glass.visible_shadow = False
    w.inked_box("window_sill", (width + 0.2, 0.2, 0.07), (x, wall_y - 0.1, z - height / 2 - 0.02), wood, bevel=0.01, ink=0.005)
    patch = c.card("light_patch", 1.3, 2.4, w.flat("patch", textures / "study_room_light.png", blended=True))
    patch.rotation_euler = (-math.pi / 2, 0, 0)
    patch.location = (x - 0.9, wall_y - 1.4, 0.02)
    patch.visible_shadow = False
    return patch


def _lamp(x, y, z, side, wall_mats):
    """A wall lamp: a brass bracket, a candle and a flame, with its glow."""
    brass = w.lit("lamp_brass", "b78a3a", rough=0.4)
    w.inked_box("lamp_plate", (0.05, 0.12, 0.3) if side else (0.12, 0.05, 0.3), (x, y, z), brass, bevel=0.01, ink=0.004)
    off = (-0.1 * side, 0, 0) if side else (0, -0.1, 0)
    w.inked_box("lamp_arm", (0.14, 0.04, 0.04) if side else (0.04, 0.14, 0.04), (x + off[0], y + off[1], z + 0.02), brass, bevel=0.006, ink=0.003)
    wax = w.lit("lamp_wax", "f2e6c4", rough=0.6, glow=0.6)
    top = (x + off[0] * 1.8, y + off[1] * 1.8, z + 0.1)
    c.hull(c.cylinder("lamp_candle", 0.025, 0.16, top, wax), 0.004)
    flame = _flame((top[0], top[1], top[2] + 0.1), 1.2)
    _glow(top, 22)
    return flame


def _desk_study(textures, rng, dx, dy, wood, mats, plain=False, apron=0.0):
    top_z = 0.76
    marks = {}
    w.inked_box("desk_top", (1.9, 0.9 + apron, 0.07), (dx, dy - apron / 2, top_z - 0.035), wood, bevel=0.012)
    for side, sx in (("left", -0.62), ("right", 0.62)):  # pedestals with drawers facing the viewer
        w.inked_box(f"desk_{side}", (0.56, 0.8, 0.69), (dx + sx, dy - apron, 0.345), wood, bevel=0.012)
        for k in range(3):
            zc = 0.12 + k * 0.2
            w.inked_box("drawer", (0.46, 0.03, 0.17), (dx + sx, dy - 0.41 - apron, zc + 0.05), wood, bevel=0.01, ink=0.004)
            c.hull(c.cylinder("knob", 0.02, 0.03, (dx + sx, dy - 0.45 - apron, zc + 0.05), w.lit("knob", "c8a040", rough=0.3),
                              rotation=(math.pi / 2, 0, 0)), 0.003)
    w.inked_box("desk_modesty", (0.7, 0.05, 0.55), (dx, dy + 0.3, 0.35), wood, bevel=0.01, ink=0.005)
    # A leather inlay on the top, a stack of books and a pewter plate.
    leather = w.lit("desk_leather", "3a4a3a", rough=0.8, glow=0.15)
    w.inked_box("inlay", (1.4, 0.62 + apron, 0.012), (dx, dy - 0.02 - apron / 2, top_z + 0.004), leather, bevel=0.004, ink=0.003)
    for k, (bw, bd, bh) in enumerate(() if plain else ((0.34, 0.24, 0.07), (0.3, 0.22, 0.06), (0.26, 0.2, 0.05))):
        w.inked_box("stack", (bw, bd, bh), (dx + 0.6 + 0.02 * (k % 2), dy + 0.05, top_z + 0.05 + sum((0.07, 0.06, 0.05)[:k])),
                    c.flat_material(f"stack{k}", BOOK_COLOURS[k]), bevel=0.006, ink=0.004)
    marks["desk_top"] = (dx, dy, top_z)
    return marks


def _chair(wood, x, y):
    w.inked_box("chair_seat", (0.55, 0.5, 0.08), (x, y, 0.45), wood, bevel=0.01, ink=0.005)
    w.inked_box("chair_back", (0.5, 0.06, 0.62), (x, y + 0.26, 0.9), wood, bevel=0.012, ink=0.005)
    for sx in (-0.23, 0.23):
        w.inked_box("chair_leg", (0.06, 0.06, 0.42), (x + sx, y + 0.2, 0.21), wood, bevel=0.008, ink=0.004)


def _study(textures, rng, place, wood, mats):
    wall_y = 2.8
    dx, dy = place.get("desk", (0.75, 1.5))
    # Shelves on the back wall, full of books.
    plain = bool(place.get("plain"))
    for z in (() if plain else (0.12, 0.74, 1.36, 1.98)):
        w.inked_box("shelf", (3.0, 0.34, 0.05), (-0.8, wall_y - 0.19, z), wood, bevel=0.008, ink=0.005)
        _books(rng, -2.25, 0.65, wall_y - 0.2, z + 0.025, mats)
    for x in (() if plain else (-2.3, 0.7)):
        w.inked_box("shelf_side", (0.06, 0.34, 2.3), (x, wall_y - 0.19, 1.15), wood, bevel=0.008, ink=0.005)
    if not plain:
        w.inked_box("shelf_top", (3.12, 0.38, 0.1), (-0.8, wall_y - 0.2, 2.32), wood, bevel=0.01, ink=0.005)
    night = bool(place.get("night"))
    patch = _window(textures, 1.9, 1.85, 0.95, 1.42, wall_y, "window_night" if night else "window", wood)
    if night:  # opt-in: no daylight: the sun and the air are turned down, and no patch of light lies on the floor
        patch.hide_render = True
        bpy.context.scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.45
        for light in ("window_sun", "front_fill"):
            bpy.data.objects[light].data.energy *= 0.5
    back = place.get("chair_back")  # opt-in: [x, y, z of its top, width]: a tall drawn chair back behind a seated man
    if back:
        x, y, top, width = back
        high = width * 700 / 560
        card = c.card("chair_tall", width, high, w.flat("chair_tall", textures / "study_room_chair.png"),
                      location=(x, y, top - high / 2))
        card.visible_shadow = False
    marks = {"desk_top": (dx, dy, 0.76)} if place.get("no_desk") else _desk_study(textures, rng, dx, dy, wood, mats, plain, float(place.get("apron", 0.0)))
    if place.get("front_panel"):  # opt-in: the gap between the pedestals is closed, so that nothing shows under the desk
        w.inked_box("front_panel", (0.7, 0.04, 0.69), (dx, dy - 0.38 - float(place.get("apron", 0.0)), 0.345), wood, bevel=0.01, ink=0.005)
    if not plain:
        _chair(wood, dx, dy + 0.78)
    if place.get("planks"):  # opt-in: the desk top is bare dark planks, drawn from above, with the candle's pool
        y0, y1 = dy - 0.45 - float(place.get("apron", 0.0)), dy + 0.45
        _plane([(dx - 0.95, y0, 0.771), (dx + 0.95, y0, 0.771), (dx + 0.95, y1, 0.771), (dx - 0.95, y1, 0.771)],
               w.flat("desk_planks", textures / "study_room_desktop.png"), name="desk_planks")
    stand = place.get("stand")
    if stand:  # a small round table that carries a candle in the foreground, away from the desk
        sx_, sy_ = stand
        w.inked_box("stand_top", (0.5, 0.5, 0.05), (sx_, sy_, 0.745), wood, bevel=0.02, ink=0.005)
        w.inked_box("stand_stem", (0.08, 0.08, 0.72), (sx_, sy_, 0.36), wood, bevel=0.01, ink=0.004)
        w.inked_box("stand_foot", (0.4, 0.4, 0.04), (sx_, sy_, 0.02), wood, bevel=0.01, ink=0.004)
    candle_at = Vector(place.get("candle", (dx - 0.62, dy - 0.05, 0.77)))
    if place.get("pedestal"):
        w.inked_box("pedestal", (0.09, 0.09, candle_at.z), (candle_at.x, candle_at.y, candle_at.z / 2), wood, bevel=0.01, ink=0.004)
        w.inked_box("pedestal_top", (0.2, 0.2, 0.04), (candle_at.x, candle_at.y, candle_at.z - 0.02), wood, bevel=0.01, ink=0.004)
    flames = [(_candle(candle_at))]
    glow = _glow(candle_at)
    c.card("picture", 0.55, 0.7, w.flat("picture", textures / "study_room_panel.png"), location=(-2.9, wall_y - 0.03, 1.6)).visible_shadow = False
    rug = w.picture("rug", textures / "study_room_curtain.png", rough=0.9, glow=0.15)
    _plane([(dx - 1.4, dy - 1.5, 0.01), (dx + 1.4, dy - 1.5, 0.01), (dx + 1.4, dy + 1.2, 0.01), (dx - 1.4, dy + 1.2, 0.01)],
           rug, (1.4, 1.4), "rug")
    return marks, [(flames[0][0], flames[0][1], candle_at)], glow, patch


def _society(textures, rng, place, wood, mats):
    wall_y = 6.0
    curtain = w.picture("hall_curtain", textures / "study_room_curtain.png", rough=0.9, glow=0.25)
    _plane([(-2.6, wall_y - 0.05, 0), (2.6, wall_y - 0.05, 0), (2.6, wall_y - 0.05, 3.6), (-2.6, wall_y - 0.05, 3.6)], curtain, (0.9, 1.8), "curtain")
    for k, x in enumerate((-3.5, 3.5)):
        _window(textures, x, 2.4, 1.0, 2.0, wall_y, "window_tall", wood)
    # Lectern at the front: a sloping top on a panelled body.
    w.inked_box("lectern_body", (0.8, 0.5, 0.74), (0, 2.2, 0.37), wood, bevel=0.012)
    c.card("lectern_crest", 0.42, 0.42, w.flat("lectern_crest", textures / "study_room_panel.png"), location=(0, 2.2 - 0.27, 0.4)).visible_shadow = False
    slope = w.inked_box("lectern_top", (0.95, 0.5, 0.06), (0, 2.2, 0.84), wood, bevel=0.01, ink=0.005, rotation=(math.radians(-14), 0, 0))
    w.inked_box("lectern_lip", (0.95, 0.04, 0.06), (0, 2.2 - 0.22, 0.8), wood, bevel=0.008, ink=0.004)
    w.inked_box("lectern_step", (1.3, 0.8, 0.12), (0, 2.25, 0.06), wood, bevel=0.01, ink=0.005)
    # Benches: long seats with backs. Side benches face the middle, the back benches face the viewer.
    def bench(label, x, y, length, along_x, z0, facing):
        size = (length, 0.46, 0.06) if along_x else (0.46, length, 0.06)
        w.inked_box(f"{label}_seat", size, (x, y, z0 + 0.43), wood, bevel=0.01, ink=0.005)
        front = (length, 0.05, 0.4) if along_x else (0.05, length, 0.4)
        off = (0, -0.22 * facing, 0) if along_x else (-0.22 * facing, 0, 0)
        w.inked_box(f"{label}_front", front, (x + off[0], y + off[1], z0 + 0.2), wood, bevel=0.008, ink=0.004)
        back = (length, 0.05, 0.5) if along_x else (0.05, length, 0.5)
        boff = (0, 0.22 * facing, 0) if along_x else (0.22 * facing, 0, 0)
        w.inked_box(f"{label}_back", back, (x + boff[0], y + boff[1], z0 + 0.72), wood, bevel=0.01, ink=0.005)
        w.inked_box(f"{label}_feet", (length, 0.5, 0.04) if along_x else (0.5, length, 0.04), (x, y, z0 + 0.02), wood, bevel=0.006, ink=0.003)
    bench("bench_left", -2.7, 3.6, 4.2, False, 0.0, 1)
    bench("bench_right", 2.7, 3.6, 4.2, False, 0.0, -1)
    w.inked_box("tier", (4.8, 1.2, 0.25), (0, 5.15, 0.125), wood, bevel=0.01, ink=0.005)
    bench("bench_back_high", 0, 5.3, 4.4, True, 0.25, -1)
    bench("bench_back_low", 0, 4.45, 4.6, True, 0.0, -1)
    flames = []
    for x, y, side in ((-4.15, 1.8, 1), (4.15, 1.8, -1), (-4.15, 4.4, 1), (4.15, 4.4, -1)):
        flames.append((None, _lamp(x, y, 2.2, side, mats), None))
    marks = {"lectern_top": (0, 2.2, 0.88), "lectern_edge": (0, 1.98, 0.83)}
    return marks, flames, None, None


def _print(textures, rng, place, wood, mats):
    wall_y = 2.8
    px, py = place.get("press", (-0.5, 1.9))
    iron = w.lit("press_iron", "2a2f38", rough=0.45)
    pw = w.lit("press_wood", "d29a5c", rough=0.7, glow=0.25)
    # The press: a bed on legs, two posts, a head beam, a screw with its bar and a platen that goes down.
    w.inked_box("press_bed", (0.9, 0.62, 0.12), (px, py, 0.82), pw, bevel=0.012, ink=0.009)
    for sx in (-0.38, 0.38):
        for sy in (-0.24, 0.24):
            w.inked_box("press_leg", (0.1, 0.1, 0.76), (px + sx, py + sy, 0.38), pw, bevel=0.01, ink=0.008)
    for sx in (-0.5, 0.5):
        w.inked_box("press_post", (0.14, 0.18, 1.0), (px + sx, py + 0.28, 1.36), pw, bevel=0.012, ink=0.009)
    w.inked_box("press_head", (1.24, 0.22, 0.2), (px, py + 0.28, 1.96), pw, bevel=0.012, ink=0.009)
    w.inked_box("press_back", (1.1, 0.16, 0.14), (px, py + 0.28, 0.98), pw, bevel=0.01, ink=0.008)
    forme = w.picture("press_forme", textures / "study_room_case.png", rough=0.7, glow=0.2)
    w.inked_box("press_forme", (0.58, 0.44, 0.04), (px, py, 0.9), forme, bevel=0.006, ink=0.004)
    screw = c.cylinder("screw", 0.06, 1.0, (px, py + 0.28, 1.5), iron)
    c.hull(screw, 0.005)
    platen = w.inked_box("platen", (0.6, 0.48, 0.07), (px, py, 1.1), pw, bevel=0.008, ink=0.008)
    bar_root = c.empty("bar", (px, py + 0.28, 1.3))
    bar = w.inked_box("bar", (1.1, 0.09, 0.09), (0.0, 0, 0), iron, bar_root, bevel=0.01, ink=0.008)
    knob = c.cylinder("bar_knob", 0.075, 0.14, (-0.58, 0, 0), pw, bar_root, rotation=(0, math.pi / 2, 0))
    c.hull(knob, 0.005)
    # The type case on the right wall, a table with a bound volume and an ink slab.
    case_mat = w.flat("type_case", textures / "study_room_case.png")
    case = c.card("type_case", 1.0, 0.66, case_mat, location=(1.9, wall_y - 0.3, 1.15))
    case.rotation_euler = (math.radians(-35), 0, 0)
    case.visible_shadow = False
    w.inked_box("case_stand", (1.1, 0.5, 0.8), (1.9, wall_y - 0.35, 0.4), wood, bevel=0.01, ink=0.005)
    tx, ty = 0.9, 1.7
    w.inked_box("table_top", (0.9, 0.6, 0.06), (tx, ty, 0.82), wood, bevel=0.01)
    for sx in (-0.4, 0.4):
        for sy in (-0.25, 0.25):
            w.inked_box("table_leg", (0.07, 0.07, 0.8), (tx + sx, ty + sy, 0.4), wood, bevel=0.008, ink=0.004)
    leather = w.lit("volume_leather", "5a2e1e", rough=0.7, glow=0.2)
    cream = w.lit("volume_pages", "efe2c2", rough=0.9, glow=0.3)
    w.inked_box("volume_pages", (0.34, 0.24, 0.13), (tx - 0.1, ty, 0.88 + 0.065), cream, bevel=0.004, ink=0.004)
    w.inked_box("volume_cover_low", (0.36, 0.26, 0.025), (tx - 0.1, ty, 0.88 + 0.0125), leather, bevel=0.006, ink=0.004)
    w.inked_box("volume_cover_top", (0.36, 0.26, 0.025), (tx - 0.1, ty, 0.88 + 0.13 + 0.0125), leather, bevel=0.006, ink=0.004)
    w.inked_box("volume_spine", (0.025, 0.26, 0.18), (tx - 0.1 - 0.18, ty, 0.88 + 0.09), leather, bevel=0.006, ink=0.004)
    gold = w.lit("volume_gold", "d8b040", rough=0.3, glow=0.3)
    w.inked_box("volume_label", (0.02, 0.12, 0.05), (tx - 0.1 - 0.192, ty, 0.88 + 0.1), gold, bevel=0.003, ink=0.003)
    ink_mat = c.flat_material("ink_slab", "1c1618")
    w.inked_box("ink_slab", (0.3, 0.22, 0.02), (tx + 0.2, ty + 0.1, 0.86), ink_mat, bevel=0.004, ink=0.003)
    for k in (0, 1):
        c.hull(c.cylinder("dabber", 0.05, 0.05, (tx + 0.12 + 0.14 * k, ty + 0.1, 0.9), w.lit("dabber", "6a4a30", rough=0.7)), 0.004)
    # Printed sheets hung to dry on a line across the back.
    rope = c.tube("drying_line", [(-3.0, wall_y - 0.3, 2.35), (-1.0, wall_y - 0.3, 2.28), (1.0, wall_y - 0.3, 2.28), (3.0, wall_y - 0.3, 2.35)], 0.008,
                  c.flat_material("rope", "9a7a4a"))
    sheet_mat = w.flat("hung_sheet", textures / "study_room_sheet.png")
    for k, x in enumerate((-1.85, -1.3, 0.3, 0.85)):
        sheet = c.card(f"hung{k}", 0.42, 0.55, sheet_mat, location=(x, wall_y - 0.32, 2.0))
        sheet.visible_shadow = False
    patch = _window(textures, -1.0, 1.7, 0.95, 1.42, wall_y, "window", wood)
    flames = []
    flames.append((None, _lamp(3.55, 1.5, 1.9, -1, mats), None))
    flames.append((None, _lamp(-3.55, 1.5, 1.9, 1, mats), None))
    candle_at = Vector(place.get("candle", (tx + 0.3, ty - 0.1, 0.85)))
    cn, flame = _candle(candle_at)
    flames.append((cn, flame, candle_at))
    glow = _glow(candle_at)
    marks = {"bed": (px, py, 0.93), "table_top": (tx, ty, 0.85), "volume": (tx - 0.1, ty, 1.04)}
    return marks, flames, glow, patch, (platen, bar_root, (px, py))


def _shaft(place):
    """A soft shaft of window light from the window down to the floor, with dust motes drifting in it (study only).
    Place setting `shaft`: true, or {"motes": 46, "strength": 1.0}."""
    spec = place["shaft"] if isinstance(place["shaft"], dict) else {}
    wall_y = 2.8
    top = [(1.43, wall_y - 0.05, 1.2), (2.37, wall_y - 0.05, 1.2), (2.37, wall_y - 0.05, 2.56), (1.43, wall_y - 0.05, 2.56)]
    floor = [(0.15, 1.15, 0.03), (1.35, 1.15, 0.03), (1.35, 2.05, 0.03), (0.15, 2.05, 0.03)]
    # Beam faces: window rectangle to floor rectangle, each opaque at the window and clear at the floor.
    strength = float(spec.get("strength", 1.0))
    verts, faces, cols = [], [], []
    for i in range(4):
        j = (i + 1) % 4
        quad = [top[i], top[j], floor[j], floor[i]]
        base = len(verts)
        verts += quad
        cols += [(1, 1, 1, 0.20 * strength), (1, 1, 1, 0.20 * strength), (1, 1, 1, 0.03 * strength), (1, 1, 1, 0.03 * strength)]
        faces.append((base, base + 1, base + 2, base + 3))
    ws._make("shaft", verts, faces, ws.soft_glass_material("shaft", "ffe9a8"), cols)
    count = int(spec.get("motes", 46))
    rng2 = np.random.default_rng(4)
    u = rng2.random(count)  # how far down the beam (0 window, 1 floor)
    a, b = rng2.random(count), rng2.random(count)
    top_c, floor_c = np.array(top), np.array(floor)
    motes = ws.Instances("motes", ws.DISC, [tuple(range(16))], count, c.flat_material("motes", "fff2c0"), "xz")
    phase = rng2.random(count) * 6.28

    def move(t):
        r = u[:, None]
        p0 = top_c[0] + (top_c[1] - top_c[0]) * a[:, None] + (top_c[3] - top_c[0]) * b[:, None]
        p1 = floor_c[0] + (floor_c[1] - floor_c[0]) * a[:, None] + (floor_c[3] - floor_c[0]) * b[:, None]
        pos = p0 + (p1 - p0) * r
        pos[:, 0] += 0.04 * np.sin(t * 0.7 + phase)
        pos[:, 2] += 0.03 * np.sin(t * 0.9 + phase * 1.7) - 0.02 * t % 0.2
        motes.set(np.stack([pos[:, 0], pos[:, 2]], axis=1), 0, 0.0075, pos[:, 1][:, None])

    return move


def build(textures, place):
    dressing = place.get("dressing", "study")
    rng = random.Random(1774)
    _lights(0, 0)
    wood = w.picture("room_wood", textures / "study_room_wood.png", rough=0.8, glow=0.16)
    mats = [c.flat_material(f"book_{i}", col) for i, col in enumerate(BOOK_COLOURS)]
    wall_y, side_x, top = (6.0, 4.2, 4.6) if dressing == "society" else (2.8, 3.6, 3.4)
    _room(textures, rng, wall_y, side_x, top, mats)
    extra = None
    if dressing == "society":
        marks, flames, glow, patch = _society(textures, rng, place, wood, mats)
    elif dressing == "print":
        marks, flames, glow, patch, extra = _print(textures, rng, place, wood, mats)
    else:
        marks, flames, glow, patch = _study(textures, rng, place, wood, mats)
    empties = {label: c.empty(f"{place['name']}.{label}", at) for label, at in marks.items()}
    candle_at = next((f[2] for f in flames if f[2] is not None), None)
    if candle_at is not None:
        empties["candle"] = c.empty(f"{place['name']}.candle", candle_at + Vector((0, 0, 0.25)))
    if dressing == "print":
        empties["press_bar"] = c.empty(f"{place['name']}.press_bar")
    bar_spec = place.get("bar", 0.0)
    shaft_move = _shaft(place) if place.get("shaft") and dressing == "study" else None

    def animate(view):
        t = view["t"]
        if shaft_move:
            shaft_move(t)
        for k, (root, flame, at) in enumerate(flames):
            flicker = 1 + 0.12 * math.sin(t * 13 + k) + 0.08 * math.sin(t * 7.3 + 1 + k)
            flame.scale = (1.1 * (1 + 0.1 * math.sin(t * 9 + 2 + k)), 1, flicker)
        if glow is not None:
            glow.data.energy = 40 * (0.9 + 0.1 * math.sin(t * 11))
        if patch is not None:
            patch.hide_render = bool(place.get("night")) or c.track(place.get("lamp", 1.0), t) < 0.05
        if extra:
            platen, bar_root, (px, py) = extra
            pulled = c.track(bar_spec, t)
            angle = math.radians(20 + 50 * pulled)
            bar_root.rotation_euler = (0, 0, angle)
            platen.location.z = 1.1 - 0.17 * pulled
            empties["press_bar"].location = (px - 0.55 * math.cos(angle), py + 0.28 - 0.55 * math.sin(angle), 1.3)
        return None

    return animate
