"""Asset: Garrett Morgan's 1914 Cleveland workshop: oiled plank floor, brick-and-plaster walls,
sunlit multi-pane industrial workshop window with sunbeam shaft and floating dust motes,
carpenter workbench (top z=0.92), draped canvas bolts, tailor shears, foreground sewing
spools, carved wooden hood stand, and an animated rolling/unrolling US Patent line-drawing
sheet with red wax seal and brass stamp.

Place settings (times are seconds from the start of the Shot; "keys" means one value or
[[seconds, value], ...]):

    bench        [x, y]: workbench center (default [0.0, 0.95]); top is at z=0.92
    stand        [x, y] or false: carved wooden hood stand on bench (default [bx-0.42, by-0.04])
    sheet        keys: "rolled", "unrolled", "stamped", or "none"
    sheet_at     [x, y]: center of patent sheet on bench (default [bx+0.20, by-0.04])
    unroll       keys: 0.0 (rolled scroll) to 1.0 (flat unrolled); overrides sheet's roll if given
    seal         keys: 0.0 (unpressed) to 1.0 (embossed wax seal); overrides sheet's seal if given
    stamp_press  keys: 0.0 (resting beside sheet) to 1.0 (pressed down onto the red wax seal)
    stamp_at     keys: [x, y, z] explicit world position for brass stamp base
    lamp         keys: 0..1 brightness of window sunbeam shaft (default 1.0)
    contacts     [[x, y, z, size], ...]: soft contact shadows on bench/floor

Publishes empties (updated every frame):
    <name>.bench_top      <name>.stand_top      <name>.patent_sheet      <name>.stamp
"""

import math
import random

import bpy
from mathutils import Vector

import common as c
import workshop_parts as w

WALL_Y, SIDE_X, WALL_TOP = 2.8, 3.6, 5.4
BENCH_TOP, BENCH_SIZE = 0.92, (2.0, 0.86)
WINDOW = (1.15, 1.85, 1.04, 1.28)  # x, z center, width, height
SHEET_W, SHEET_H = 0.58, 0.435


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


def _world_and_lights(name):
    scene = bpy.context.scene
    world = bpy.data.worlds.new(f"{name}_air")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = c.rgb("d4b696")
    bg.inputs["Strength"].default_value = 0.90
    scene.world = world

    for lname, color, energy, rot, shadows in (
        (f"{name}_window_sun", (1.0, 0.88, 0.68), 3.1, (-48, 0, -24), True),
        (f"{name}_front_fill", (1.0, 0.94, 0.86), 1.85, (52, 0, 18), False),
    ):
        light = bpy.data.lights.new(lname, "SUN")
        light.color, light.energy, light.angle = color, energy, math.radians(4)
        light.use_shadow = shadows
        obj = c.link(bpy.data.objects.new(lname, light))
        obj.rotation_euler = tuple(math.radians(v) for v in rot)


def _build_room(name, textures, rng):
    wall = w.picture(f"{name}_wall", textures / "morgan_workshop_wall.png", rough=0.92, glow=0.20)
    boards = w.picture(f"{name}_floor", textures / "morgan_workshop_floor.png", rough=0.78, glow=0.14)
    wood = w.picture(f"{name}_wood", textures / "morgan_workshop_wood.png", rough=0.78, glow=0.18)

    _plane([(-SIDE_X, -4, 0), (SIDE_X, -4, 0), (SIDE_X, WALL_Y, 0), (-SIDE_X, WALL_Y, 0)], boards, (2.0, 2.0),
           f"{name}_floor")
    _plane([(-SIDE_X, WALL_Y, 0), (SIDE_X, WALL_Y, 0), (SIDE_X, WALL_Y, WALL_TOP), (-SIDE_X, WALL_Y, WALL_TOP)],
           wall, (2.0, 2.0), f"{name}_back_wall")
    _plane([(-SIDE_X, -4, 0), (-SIDE_X, WALL_Y, 0), (-SIDE_X, WALL_Y, WALL_TOP), (-SIDE_X, -4, WALL_TOP)],
           wall, (2.0, 2.0), f"{name}_left_wall")
    _plane([(SIDE_X, WALL_Y, 0), (SIDE_X, -4, 0), (SIDE_X, -4, WALL_TOP), (SIDE_X, WALL_Y, WALL_TOP)],
           wall, (2.0, 2.0), f"{name}_right_wall")
    _plane([(-SIDE_X, WALL_Y - 0.01, 0), (SIDE_X, WALL_Y - 0.01, 0), (SIDE_X, WALL_Y - 0.01, 0.16),
            (-SIDE_X, WALL_Y - 0.01, 0.16)], wood, (1.0, 0.16), f"{name}_skirting")

    # Sunlit multi-pane industrial workshop window
    wx, wz, ww, wh = WINDOW
    glass = c.card(f"{name}_window", ww, wh, w.flat(f"{name}_window", textures / "morgan_workshop_window.png"),
                   location=(wx, WALL_Y - 0.03, wz))
    glass.visible_shadow = False
    for label, size, at in (
        ("sill", (ww + 0.18, 0.18, 0.07), (wx, WALL_Y - 0.09, wz - wh / 2 - 0.03)),
        ("lintel", (ww + 0.18, 0.12, 0.07), (wx, WALL_Y - 0.06, wz + wh / 2 + 0.03)),
    ):
        obj = w.inked_box(f"{name}_win_{label}", size, at, wood, bevel=0.01, ink=0.005)
        obj.visible_shadow = False

    # Back wall shelf with brass oil can, thread cones & pattern chart
    brass = w.lit(f"{name}_brass", "d49f35", rough=0.35, glow=0.32)
    spool_mats = [w.lit(f"{name}_thread_{i}", col, rough=0.8, glow=0.25)
                  for i, col in enumerate(("a8322c", "e6d8b4", "2b4568", "4d6b44"))]
    jar_mats = [c.flat_material(f"{name}_jar_{i}", col) for i, col in enumerate(("c9602e", "4f8f6a", "d9b24a"))]
    for shelf_z, x0, x1 in ((1.52, -3.0, -0.3), (2.12, -3.0, -0.3)):
        w.inked_box(f"{name}_shelf", (x1 - x0, 0.30, 0.05), ((x0 + x1) / 2, WALL_Y - 0.17, shelf_z),
                    wood, bevel=0.008, ink=0.005)
        for bx in (x0 + 0.16, x1 - 0.16):
            w.inked_box(f"{name}_bracket", (0.05, 0.22, 0.20), (bx, WALL_Y - 0.12, shelf_z - 0.12),
                        wood, bevel=0.006, ink=0.004)
        at = x0 + 0.14
        while at < x1 - 0.14:
            if rng.random() < 0.5:
                r = rng.uniform(0.042, 0.062)
                h = rng.uniform(0.14, 0.22)
                prof = [(0.0, 0.0, 0), (r, 0.0, 0), (r * 0.95, h * 0.72, 0),
                        (r * 0.5, h * 0.88, 0), (r * 0.5, h, 0), (0.0, h, 0)]
                obj = w.lathe(f"{name}_shelf_jar", prof, [rng.choice(jar_mats)], outline=0.004, segments=16)
                obj.location = (at + r, WALL_Y - 0.17, shelf_z + 0.025)
                at += r * 2 + rng.uniform(0.06, 0.12)
            else:
                r = rng.uniform(0.038, 0.052)
                h = rng.uniform(0.11, 0.16)
                prof = [(0.0, 0.0, 0), (r * 1.15, 0.0, 0), (r, 0.015, 0), (r * 0.82, h - 0.015, 0),
                        (r * 1.05, h, 0), (0.0, h, 0)]
                obj = w.lathe(f"{name}_shelf_cone", prof, [rng.choice(spool_mats)], outline=0.0035, segments=16)
                obj.location = (at + r, WALL_Y - 0.17, shelf_z + 0.025)
                at += r * 2 + rng.uniform(0.05, 0.11)

    # Brass oil can on lower shelf
    oil_can = w.lathe(f"{name}_oil_can", [(0.0, 0.0, 0), (0.055, 0.0, 0), (0.045, 0.06, 0),
                                          (0.012, 0.08, 0), (0.006, 0.17, 0), (0.0, 0.17, 0)],
                      [brass], outline=0.0035, segments=18)
    oil_can.location = (-0.55, WALL_Y - 0.17, 1.545)

    # Wall tailor blueprint chart & workshop crates in corner
    chart = c.card(f"{name}_chart", 0.62, 0.83, w.flat(f"{name}_chart", textures / "morgan_workshop_wall_chart.png"),
                   location=(-0.05, WALL_Y - 0.03, 2.20))
    chart.visible_shadow = False

    crate_mat = w.picture(f"{name}_crate_wood", textures / "morgan_workshop_wood.png", rough=0.8, glow=0.16)
    w.inked_box(f"{name}_crate_a", (0.60, 0.48, 0.48), (-2.85, 2.25, 0.24), crate_mat, bevel=0.014, rotation=(0, 0, 0.10))
    w.inked_box(f"{name}_crate_b", (0.48, 0.40, 0.38), (-2.82, 2.22, 0.67), crate_mat, bevel=0.014, rotation=(0, 0, -0.18))
    w.inked_box(f"{name}_crate_c", (0.52, 0.42, 0.42), (2.65, 2.30, 0.21), crate_mat, bevel=0.014, rotation=(0, 0, -0.12))

    # Workshop stool
    stool = w.lathe(f"{name}_stool_seat", [(0.0, 0.46, 0), (0.17, 0.46, 0), (0.17, 0.51, 0), (0.0, 0.51, 0)],
                    [wood], outline=0.005, segments=24)
    stool.location = (-2.35, 1.25, 0)
    for k in range(3):
        a = k * math.tau / 3 + 0.35
        leg = c.cylinder(f"{name}_stool_leg", 0.017, 0.47, (-2.35 + 0.11 * math.cos(a), 1.25 + 0.11 * math.sin(a), 0.235),
                         wood, rotation=(0.1 * math.sin(a), -0.1 * math.cos(a), 0))
        c.hull(leg, 0.004)


def _build_shears(name, steel_mat, brass_mat, dark_mat, loc):
    """Forged 1914 steel tailor shears resting flat on the workbench."""
    root = c.empty(f"{name}_shears", loc)
    root.rotation_euler = (0, 0, math.radians(-22))
    # Two slightly parted scissor blades + brass pivot rivet + looped handles
    for side, ang in ((-1, -0.07), (1, 0.08)):
        blade = c.box(f"{name}_shear_blade_{side}", (0.17, 0.022, 0.006), (0.055, side * 0.006, 0.006),
                      steel_mat, root, bevel=0.002, rotation=(0, 0, ang))
        c.hull(blade, 0.0025)
        w.inked_tube(f"{name}_shear_loop_{side}", [
            (-0.04 + 0.032 * math.cos(a), side * 0.024 + 0.020 * math.sin(a), 0.006)
            for a in (k * math.tau / 16 for k in range(17))
        ], 0.0055, dark_mat, root, ink=0.002)
    rivet = c.cylinder(f"{name}_shear_pivot", 0.007, 0.012, (-0.005, 0, 0.007), brass_mat, root, segments=14)
    c.hull(rivet, 0.002)


def _build_canvas_bolts(name, canvas_mat, trim_mat, bx, by):
    """Two rolled canvas bolts plus a draped unrolled swath cascading softly over the bench."""
    root = c.empty(f"{name}_bolts")
    # Two stacked bolts at rear-left of bench
    for idx, (pos, rot_z) in enumerate((
        ((bx - 0.74, by + 0.18, BENCH_TOP + 0.068), 0.18),
        ((bx - 0.72, by + 0.04, BENCH_TOP + 0.068), -0.08),
    )):
        bolt = c.cylinder(f"{name}_bolt_{idx}", 0.066, 0.44, pos, canvas_mat, root,
                          rotation=(0, math.pi / 2, rot_z), segments=24)
        c.hull(bolt, 0.0045)
        for end_x in (-0.21, 0.21):
            core = c.cylinder(f"{name}_bolt_core_{idx}", 0.024, 0.46, pos, trim_mat, root,
                              rotation=(0, math.pi / 2, rot_z), segments=14)
            c.hull(core, 0.0025)

    # Draped canvas swath flowing across bench edge
    nx, ny = 8, 12
    verts, faces, uvs = [], [], []
    x0, x1 = bx - 0.92, bx - 0.56
    for j in range(ny + 1):
        v = j / ny
        if v < 0.65:
            u_flat = v / 0.65
            y = by + 0.02 + u_flat * 0.40
            z = BENCH_TOP + 0.008 + 0.006 * math.sin(u_flat * math.pi * 2.5)
        else:
            u_drop = (v - 0.65) / 0.35
            y = by + 0.42 + 0.025 * math.sin(u_drop * math.pi * 0.5)
            z = BENCH_TOP + 0.008 - u_drop * 0.28
        for i in range(nx + 1):
            u = i / nx
            x = x0 + (x1 - x0) * u + 0.015 * math.sin(v * math.pi * 2)
            verts.append((x, y, z + 0.004 * math.cos(u * math.pi * 3)))
            uvs.append((u, v))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    mesh = bpy.data.meshes.new(f"{name}_canvas_drape")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(canvas_mat)
    layer = mesh.uv_layers.new()
    for poly in mesh.polygons:
        poly.use_smooth = True
        for li, vi in zip(poly.loop_indices, poly.vertices):
            layer.data[li].uv = uvs[vi]
    mesh.update()
    drape = c.link(bpy.data.objects.new(f"{name}_canvas_drape", mesh), root)
    drape.visible_shadow = False


def _build_spools(name, wood_mat, bx, by):
    """Foreground sewing thread spools & pin cushion (for s03 foreground dolly)."""
    colors = ("b2342e", "f2e6c8", "284672")
    offsets = ((-0.80, -0.32), (-0.70, -0.35), (-0.75, -0.24))
    for i, ((dx, dy), col) in enumerate(zip(offsets, colors)):
        thread_mat = w.lit(f"{name}_spool_thread_{i}", col, rough=0.85, glow=0.25)
        prof = [
            (0.0, 0.0, 0), (0.028, 0.0, 0), (0.028, 0.010, 0), (0.022, 0.012, 1),
            (0.022, 0.068, 1), (0.028, 0.070, 0), (0.028, 0.080, 0), (0.0, 0.080, 0),
        ]
        sp = w.lathe(f"{name}_fg_spool_{i}", prof, [wood_mat, thread_mat], outline=0.003, segments=18, height=0.08)
        sp.location = (bx + dx, by + dy, BENCH_TOP)


def _build_hood_stand(name, wood_mat):
    """Carved wooden hat-block / safety-hood stand resting on the workbench (height 0.46 m)."""
    root = c.empty(f"{name}_hood_stand")
    prof = [
        (0.0, 0.0, 0),
        (0.115, 0.0, 0),
        (0.115, 0.026, 0),
        (0.082, 0.042, 0),
        (0.036, 0.068, 0),
        (0.028, 0.240, 0),
        (0.036, 0.355, 0),
        (0.072, 0.395, 0),
        (0.086, 0.430, 0),
        (0.064, 0.452, 0),
        (0.0, 0.460, 0),
    ]
    w.lathe(f"{name}_stand_lathe", prof, [wood_mat], root, segments=28, outline=0.005, height=0.46)
    return root


def _build_patent_sheet(name, sheet_mat):
    """Subdivided patent sheet mesh that curls cleanly from rolled scroll to flat vellum."""
    nx, ny = 28, 4
    verts = [(0.0, 0.0, 0.0)] * ((nx + 1) * (ny + 1))
    faces, uvs = [], []
    for j in range(ny + 1):
        v = j / ny
        for i in range(nx + 1):
            u = i / nx
            uvs.append((u, v))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    mesh = bpy.data.meshes.new(f"{name}_patent_sheet")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(sheet_mat)
    layer = mesh.uv_layers.new()
    for poly in mesh.polygons:
        poly.use_smooth = True
        for li, vi in zip(poly.loop_indices, poly.vertices):
            layer.data[li].uv = uvs[vi]
    mesh.update()
    obj = c.link(bpy.data.objects.new(f"{name}_patent_sheet", mesh))
    obj.visible_shadow = False

    def set_unroll(center_x, center_y, z_base, unroll):
        u_flat = min(1.0, max(0.04, unroll))
        left_x = center_x - SHEET_W * 0.5
        roll_x = left_x + SHEET_W * u_flat
        r_roll = 0.022 + 0.010 * (1.0 - u_flat)
        buf = [0.0] * ((nx + 1) * (ny + 1) * 3)
        for j in range(ny + 1):
            y = center_y + (j / ny - 0.5) * SHEET_H
            for i in range(nx + 1):
                u = i / nx
                x_flat = left_x + u * SHEET_W
                if x_flat <= roll_x:
                    px, pz = x_flat, z_base
                else:
                    arc = (x_flat - roll_x) / r_roll
                    # Tight spiral curl wrapping upward & backward
                    r_cur = r_roll * (1.0 - 0.14 * min(arc / math.tau, 2.0))
                    px = roll_x + r_cur * math.sin(arc)
                    pz = z_base + r_roll - r_cur * math.cos(arc)
                idx = (j * (nx + 1) + i) * 3
                buf[idx], buf[idx + 1], buf[idx + 2] = px, y, pz
        mesh.vertices.foreach_set("co", buf)
        mesh.update()

    return obj, set_unroll


def build(textures, place):
    name = place["name"]
    rng = random.Random(1914)
    _world_and_lights(name)
    _build_room(name, textures, rng)

    bx, by = place.get("bench", (0.0, 0.95))
    wood = w.picture(f"{name}_bench_wood", textures / "morgan_workshop_wood.png", rough=0.78, glow=0.18)
    dark_wood = w.lit(f"{name}_dark_wood", "563521", rough=0.75, glow=0.20)
    canvas_mat = w.picture(f"{name}_canvas_bolt", textures / "morgan_workshop_canvas_bolt.png", rough=0.88, glow=0.22)
    steel_mat = w.lit(f"{name}_steel", "8e95a2", rough=0.35, glow=0.26)
    brass_mat = w.lit(f"{name}_brass_prop", "d6a135", rough=0.32, glow=0.30)
    dark_iron = w.lit(f"{name}_iron", "34363d", rough=0.55, glow=0.20)

    # Sturdy carpenter workbench (top at BENCH_TOP = 0.92)
    w.inked_box(f"{name}_bench_top", (*BENCH_SIZE[:1], BENCH_SIZE[1], 0.08),
                (bx, by, BENCH_TOP - 0.04), wood, bevel=0.012)
    for sx in (-1, 1):
        for sy in (-1, 1):
            w.inked_box(f"{name}_bench_leg", (0.10, 0.10, BENCH_TOP - 0.08),
                        (bx + sx * 0.86, by + sy * 0.32, (BENCH_TOP - 0.08) / 2), wood, bevel=0.01, ink=0.005)
    w.inked_box(f"{name}_bench_shelf", (1.76, 0.50, 0.05), (bx, by - 0.08, 0.28), dark_wood, bevel=0.01, ink=0.005)
    # Woodworker vise on front-right edge
    w.inked_box(f"{name}_vise_jaw", (0.20, 0.06, 0.10), (bx + 0.78, by - BENCH_SIZE[1] / 2 - 0.04, BENCH_TOP - 0.06),
                wood, bevel=0.008, ink=0.004)
    c.hull(c.cylinder(f"{name}_vise_bar", 0.012, 0.22, (bx + 0.78, by - BENCH_SIZE[1] / 2 - 0.09, BENCH_TOP - 0.06),
                      steel_mat, rotation=(math.pi / 2, math.radians(24), 0)), 0.003)

    shade = w.flat(f"{name}_shade", textures / "morgan_workshop_shadow.png", blended=True)
    under = c.card(f"{name}_bench_shadow", 2.8, 1.7, shade, location=(bx, by, 0.01))
    under.rotation_euler = (math.pi / 2, 0, 0)
    under.visible_shadow = False

    for k, (cx, cy, cz, size) in enumerate(place.get("contacts", [])):
        spot = c.card(f"{name}_contact_{k}", size, size, shade, location=(cx, cy, cz + 0.004))
        spot.rotation_euler = (math.pi / 2, 0, 0)
        spot.visible_shadow = False

    # Draped canvas bolts, tailor shears, foreground sewing spools, hood stand
    _build_canvas_bolts(name, canvas_mat, dark_wood, bx, by)
    _build_shears(name, steel_mat, brass_mat, dark_iron, (bx - 0.16, by - 0.22, BENCH_TOP + 0.004))
    _build_spools(name, wood, bx, by)
    hood_stand = _build_hood_stand(name, dark_wood)

    stand_cfg = place.get("stand", (bx - 0.44, by - 0.04))
    if stand_cfg is False:
        hood_stand.hide_render = True
        stand_xy = (bx - 0.44, by - 0.04)
    elif isinstance(stand_cfg, (list, tuple)):
        stand_xy = (stand_cfg[0], stand_cfg[1])
    else:
        stand_xy = (bx - 0.44, by - 0.04)
    hood_stand.location = (*stand_xy, BENCH_TOP)

    # US Patent sheet, red wax seal, and brass stamp
    sheet_mat = w.flat(f"{name}_patent", textures / "morgan_workshop_patent_sheet.png")
    sheet_obj, set_unroll = _build_patent_sheet(name, sheet_mat)

    wax_mat = w.lit(f"{name}_wax_red", "b82422", rough=0.35, glow=0.34)
    wax_emboss_mat = w.lit(f"{name}_wax_emboss", "8a1616", rough=0.4, glow=0.28)
    wax_seal = w.lathe(f"{name}_wax_seal", [
        (0.0, 0.0, 0), (0.040, 0.0, 0), (0.042, 0.008, 0), (0.032, 0.011, 0),
        (0.025, 0.008, 1), (0.0, 0.008, 1),
    ], [wax_mat, wax_emboss_mat], segments=20, outline=0.003, height=0.015)

    # Brass stamp with turned wooden handle
    stamp_obj = c.empty(f"{name}_stamp_obj")
    rosewood = w.lit(f"{name}_rosewood", "68281c", rough=0.55, glow=0.22)
    w.lathe(f"{name}_stamp_body", [
        (0.0, 0.0, 0), (0.026, 0.0, 0), (0.026, 0.018, 0), (0.014, 0.028, 0),
        (0.012, 0.046, 1), (0.020, 0.072, 1), (0.022, 0.098, 1), (0.012, 0.112, 1), (0.0, 0.114, 1),
    ], [brass_mat, rosewood], stamp_obj, segments=20, outline=0.0035, height=0.12)

    # Window sunbeam shaft & floating dust motes
    beam_mat = w.flat(f"{name}_beam_mat", textures / "morgan_workshop_light.png", blended=True)
    beam = c.card(f"{name}_sunbeam", 1.35, 2.55, beam_mat, location=(WINDOW[0] - 0.72, 1.85, 1.10))
    beam.rotation_euler = (math.radians(-18), math.radians(-24), math.radians(10))
    beam.visible_shadow = False
    patch = c.card(f"{name}_light_patch", 1.3, 2.2, beam_mat, location=(WINDOW[0] - 0.85, 1.75, 0.02))
    patch.rotation_euler = (-math.pi / 2, 0, 0)
    patch.visible_shadow = False

    mote_mat = c.flat_material(f"{name}_mote", "fff0c4")
    motes = []
    for _ in range(42):
        at = Vector((rng.uniform(-0.8, 2.2), rng.uniform(0.3, 2.3), rng.uniform(0.6, 2.4)))
        motes.append((c.box(f"{name}_mote", (0.010,) * 3, at, mote_mat, bevel=0.004), at, rng.random() * math.tau))

    w.no_shadows(f"{name}_win_")
    w.no_shadows(f"{name}_mote")
    w.no_shadows(f"{name}_sunbeam")
    w.no_shadows(f"{name}_light_patch")
    w.no_shadows(f"{name}_wax_")
    w.no_shadows(f"{name}_fg_spool_")
    w.no_shadows(f"{name}_shears")
    w.no_shadows(f"{name}_shear_")
    w.no_shadows(f"{name}_bolt_")
    w.no_shadows(f"{name}_canvas_")

    marks = {label: c.empty(f"{name}.{label}") for label in ("bench_top", "stand_top", "patent_sheet", "stamp")}
    marks["bench_top"].location = (bx, by, BENCH_TOP)
    marks["stand_top"].location = (*stand_xy, BENCH_TOP + 0.460)

    sheet_xy = place.get("sheet_at", (bx + 0.24, by - 0.04))

    def animate(view):
        t = view["t"]
        sx, sy = sheet_xy
        state = c.track(place.get("sheet", "unrolled"), t)
        if state == "none":
            sheet_obj.hide_render = True
            wax_seal.hide_render = True
        else:
            sheet_obj.hide_render = False
            default_unroll = 0.08 if state == "rolled" else 1.0
            unroll = float(c.track(place.get("unroll", default_unroll), t))
            set_unroll(sx, sy, BENCH_TOP + 0.004, unroll)

            seal_default = 1.0 if state == "stamped" else (0.6 if state == "unrolled" else 0.0)
            seal_val = float(c.track(place.get("seal", seal_default), t))
            wax_seal.hide_render = unroll < 0.85 or seal_val <= 0.02
            seal_pos = Vector((sx + SHEET_W * 0.36, sy - SHEET_H * 0.31, BENCH_TOP + 0.006))
            wax_seal.location = seal_pos
            wax_seal.scale = (1.0, 1.0, 0.75 + 0.35 * min(1.0, seal_val))

        seal_target = Vector((sx + SHEET_W * 0.36, sy - SHEET_H * 0.31, BENCH_TOP + 0.014))
        rest_pos = Vector((sx + SHEET_W * 0.56, sy - 0.08, BENCH_TOP))
        if "stamp_at" in place:
            stamp_pos = Vector(c.track(place["stamp_at"], t))
        else:
            press = min(1.0, max(0.0, float(c.track(place.get("stamp_press", 0.0), t))))
            # Arc smoothly over and press cleanly down onto the wax seal
            lift = math.sin(press * math.pi) * 0.11
            stamp_pos = rest_pos.lerp(seal_target, c.ease(press)) + Vector((0, 0, lift))
        stamp_obj.location = stamp_pos

        marks["patent_sheet"].location = (sx, sy, BENCH_TOP + 0.006)
        marks["stamp"].location = stamp_pos + Vector((0, 0, 0.092))

        lamp = float(c.track(place.get("lamp", 1.0), t))
        beam.hide_render = patch.hide_render = lamp <= 0.02

        for obj, home, phase in motes:
            obj.location = home + Vector((
                0.04 * math.sin(t * 0.8 + phase),
                0.03 * math.sin(t * 0.6 + phase),
                -0.04 * ((t * 0.35 + phase) % 1.5) / 1.5 + 0.03 * math.sin(t * 1.6 + phase),
            ))
        return None

    return animate
