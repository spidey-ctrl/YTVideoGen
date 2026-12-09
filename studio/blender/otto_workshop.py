"""Asset: Otto's 17th-century workshop: plank floor, plastered walls with timber, a window with a
slanting shaft of light, shelves of jars and books, a wall chart, a rug, crates, a stool, a bench
with a glass flask, the drawing sheet and compass, a measuring cord, a candle and a pot of wax,
and a bucket.

Otto's spot is the origin on the rug; the back wall is at y 2.8 (the camera looks toward +y), the
side walls at x -3.6 and 3.6, the floor is z 0. The window and its light are at the back right.
Place settings (times are seconds from the start of the Shot; "keys" means one value or
[[seconds, value], ...]; a point is [x, y, z]):

    bench     [x, y]: where the middle of the workbench stands (default [-1.5, 1.5]); its top is at z 0.92
    flask     keys: point where the glass flask stands (its foot); default on the bench's left end
    flask_tilt keys: degrees the flask is turned in the picture (0 upright, 180 upside down)
    sheet     keys: "blank", "arc_1", "arc_2", "arc_3", "circle" or "split": what is drawn on the
              sheet on the bench; "none" lifts it away. The sheet lies at the middle of the bench
              unless "sheet_at" [x, y] says so
    compass   keys: degrees round the circle where the pencil foot of the standing compass is (0 right,
              90 away); leave out and the compass lies on the sheet's far corner
    cord      {"a": keys point, "b": keys point}: a knotted measuring cord stretched between two points;
              leave out and it lies coiled on the bench
    candle    [x, y, z]: where the candle's foot is (default right end of the bench); its flame flickers
    bucket    [x, y]: where the wooden bucket stands (default [2.3, 0.6])
    water     keys: 0 empty, 1 full, the water's level in the bucket
    leather_ring  {"at": keys point, "radius": metres (default 0.262), "width": band width (default 0.045)}: a
              flat waxed leather ring lying at that point, round the rim of the bowl below. Leave out for none
    contacts  [[x, y, z, size], ...]: soft contact shadows laid on a surface at z (a closed ball on the bench)
    lamp      keys: 0..1 brightness of the window light's shaft (default 1)

It publishes empties, updated every frame, for hands and for other assets:
    <name>.flask_body  the middle of the flask's belly      <name>.flask_neck  its neck
    <name>.sheet       the middle of the drawing sheet      <name>.compass_pencil the pencil foot
    <name>.compass_top the hinge of the compass, where a hand holds it
    <name>.cord_a, <name>.cord_b  the ends of the cord       <name>.candle  the top of the candle
    <name>.bench_top   the middle of the workbench's top     <name>.bucket_top  the middle of its mouth
"""

import math
import random

import bpy
from mathutils import Matrix, Vector

import common as c
import workshop_parts as w

WALL_Y, SIDE_X, WALL_TOP = 2.8, 3.6, 5.4
BENCH_TOP, BENCH_SIZE = 0.92, (1.9, 0.8)
WINDOW = (0.9, 1.75, 0.95, 1.3)  # x, z of the middle, width, height
SHEET = (0.88, 0.66)


def _plane(points, mat, tile=None, name="plane"):
    """A flat face; with tile=(w, h) its drawing repeats every w by h metres, else it fills it once."""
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


def _world_and_lights(candle_at):
    scene = bpy.context.scene
    world = bpy.data.worlds.new("workshop_air")
    world.use_nodes = True
    background = world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = c.rgb("c9a98a")
    background.inputs["Strength"].default_value = 0.85
    scene.world = world
    for name, color, energy, rotation, shadows in (("window_sun", (1.0, 0.86, 0.62), 3.4, (-52, 0, -28), True),
                                                   ("front_fill", (1.0, 0.93, 0.82), 1.7, (50, 0, 22), False)):
        light = bpy.data.lights.new(name, "SUN")
        light.color, light.energy, light.angle = color, energy, math.radians(3)
        light.use_shadow = shadows
        obj = c.link(bpy.data.objects.new(name, light))
        obj.rotation_euler = tuple(math.radians(v) for v in rotation)
    glow = bpy.data.lights.new("candle_glow", "POINT")
    glow.color, glow.energy, glow.shadow_soft_size = (1.0, 0.62, 0.3), 40, 0.12
    glow.use_shadow = False
    spot = c.link(bpy.data.objects.new("candle_glow", glow))
    spot.location = candle_at + Vector((0, -0.12, 0.3))
    return spot


def _jar(textures, rng, x, y, z, mats):
    height, radius = rng.uniform(0.14, 0.24), rng.uniform(0.04, 0.065)
    profile = [(0.0, z, 0), (radius, z, 0), (radius * 1.02, z + height * 0.7, 0), (radius * 0.6, z + height * 0.88, 0),
               (radius * 0.55, z + height, 0), (radius * 0.4, z + height, 0), (0.0, z + height, 0)]
    obj = w.lathe("jar", profile, [rng.choice(mats)], outline=0.004, segments=20)
    obj.location = (x, y, 0)
    return obj, radius


def _build_room(textures, rng):
    wall = w.picture("workshop_wall", textures / "otto_workshop_wall.png", rough=0.95, glow=0.18)
    boards = w.picture("workshop_floor", textures / "otto_workshop_floor.png", rough=0.8, glow=0.1)
    wood = w.picture("workshop_wood", textures / "otto_workshop_wood.png", rough=0.8, glow=0.16)
    dark = c.flat_material("workshop_dark", "2a1f26")
    _plane([(-SIDE_X, -4, 0), (SIDE_X, -4, 0), (SIDE_X, WALL_Y, 0), (-SIDE_X, WALL_Y, 0)], boards, (2.0, 2.0), "floor")
    _plane([(-SIDE_X, WALL_Y, 0), (SIDE_X, WALL_Y, 0), (SIDE_X, WALL_Y, WALL_TOP), (-SIDE_X, WALL_Y, WALL_TOP)],
           wall, (2.0, 2.0), "back_wall")
    _plane([(-SIDE_X, -4, 0), (-SIDE_X, WALL_Y, 0), (-SIDE_X, WALL_Y, WALL_TOP), (-SIDE_X, -4, WALL_TOP)],
           wall, (2.0, 2.0), "left_wall")
    _plane([(SIDE_X, WALL_Y, 0), (SIDE_X, -4, 0), (SIDE_X, -4, WALL_TOP), (SIDE_X, WALL_Y, WALL_TOP)],
           wall, (2.0, 2.0), "right_wall")
    # A low plinth of timber along the foot of the walls, so that the floor meets them.
    for points in (((-SIDE_X, WALL_Y - 0.01, 0), (SIDE_X, WALL_Y - 0.01, 0), (SIDE_X, WALL_Y - 0.01, 0.2),
                    (-SIDE_X, WALL_Y - 0.01, 0.2)),):
        _plane(points, wood, (1.0, 0.2), "skirting")
    # Window on the back wall.
    x, z, width, height = WINDOW
    glass = c.card("window", width, height, w.flat("workshop_window", textures / "otto_workshop_window.png"),
                   location=(x, WALL_Y - 0.03, z))
    glass.visible_shadow = False
    for label, size, at in (("sill", (width + 0.16, 0.18, 0.07), (x, WALL_Y - 0.09, z - height / 2 - 0.03)),
                            ("lintel", (width + 0.16, 0.12, 0.07), (x, WALL_Y - 0.06, z + height / 2 + 0.03))):
        obj = w.inked_box(f"window_{label}", size, at, wood, bevel=0.01, ink=0.005)
        obj.visible_shadow = False
    # Shelves on the back wall with jars and books.
    jar_mats = [c.flat_material(f"jar_{i}", color) for i, color in enumerate(("c9602e", "4f8f6a", "d9b24a", "7a4f8f"))]
    book_mats = [c.flat_material(f"book_{i}", color) for i, color in enumerate(("7a2a2a", "2f4f7a", "4a6a3a", "8a6a2a"))]
    for shelf_z, x0, x1 in ((1.45, -3.1, -0.4), (2.05, -3.1, -0.4)):
        plank = w.inked_box("shelf", (x1 - x0, 0.3, 0.05), ((x0 + x1) / 2, WALL_Y - 0.17, shelf_z), wood, bevel=0.008,
                            ink=0.005)
        for bx in (x0 + 0.15, x1 - 0.15):
            w.inked_box("bracket", (0.05, 0.22, 0.2), (bx, WALL_Y - 0.12, shelf_z - 0.12), wood, bevel=0.006, ink=0.004)
        at = x0 + 0.12
        while at < x1 - 0.1:
            if rng.random() < 0.55:
                jar, radius = _jar(textures, rng, at + 0.06, WALL_Y - 0.17, shelf_z + 0.025, jar_mats)
                at += radius * 2 + rng.uniform(0.04, 0.1)
            else:
                book_height, thick = rng.uniform(0.17, 0.26), rng.uniform(0.04, 0.07)
                w.inked_box("book", (thick, 0.17, book_height), (at + thick / 2, WALL_Y - 0.17, shelf_z + 0.025 + book_height / 2),
                            rng.choice(book_mats), bevel=0.004, ink=0.003)
                at += thick + 0.005
    # Wall chart and a few pegs.
    c.card("chart", 0.62, 0.83, w.flat("workshop_chart", textures / "otto_workshop_chart.png"), location=(1.0, WALL_Y - 0.03, 2.4))
    # Crates in the corner and a stool.
    crate = w.picture("workshop_crate", textures / "otto_workshop_wood.png")
    w.inked_box("crate_a", (0.62, 0.5, 0.5), (-2.95, 2.3, 0.25), crate, bevel=0.015, rotation=(0, 0, 0.12))
    w.inked_box("crate_b", (0.5, 0.42, 0.4), (-2.9, 2.28, 0.7), crate, bevel=0.015, rotation=(0, 0, -0.2))
    w.inked_box("crate_c", (0.5, 0.44, 0.44), (-2.3, 2.5, 0.22), crate, bevel=0.015, rotation=(0, 0, 0.05))
    stool = w.lathe("stool_seat", [(0.0, 0.45, 0), (0.17, 0.45, 0), (0.17, 0.5, 0), (0.0, 0.5, 0)], [wood], outline=0.005,
                    segments=24)
    stool.location = (-2.7, 0.9, 0)
    for k in range(3):
        a = k * math.tau / 3 + 0.3
        leg = c.cylinder("stool_leg", 0.017, 0.46, (-2.7 + 0.11 * math.cos(a), 0.9 + 0.11 * math.sin(a), 0.23), wood,
                         rotation=(0.1 * math.sin(a), -0.1 * math.cos(a), 0))
        c.hull(leg, 0.004)
    # A rug under Otto and a patch of window light on the floor.
    rug = c.card("rug", 2.6, 1.95, w.flat("workshop_rug", textures / "otto_workshop_rug.png", blended=True))
    rug.rotation_euler = (-math.pi / 2, 0, 0)
    rug.location = (0.2, 0.7, 0.008)
    rug.visible_shadow = False


def _bucket(textures, wood_mat):
    iron = w.lit("bucket_iron", "3d424d", rough=0.5)
    r0, r1, h = 0.12, 0.17, 0.3
    profile = [(0.0, 0.0, 0), (r0, 0.0, 0), (r1, h, 0), (r1 - 0.014, h, 0), (r0 - 0.014, 0.025, 1), (0.0, 0.025, 1)]
    inner = w.lit("bucket_inside", "3a2414", rough=0.9)
    root = c.empty("bucket")
    w.lathe("bucket_body", profile, [wood_mat, inner], root, segments=32, outline=0.005, height=h)
    for z in (0.05, 0.24):
        r = r0 + (r1 - r0) * z / h + 0.008
        w.lathe("bucket_hoop", [(r, z - 0.016, 0), (r, z + 0.016, 0), (r - 0.006, z + 0.016, 0), (r - 0.006, z - 0.016, 0)],
                [iron], root, segments=32, outline=0.003)
    surface = c.flat_material("bucket_water", "5aa8ee")
    disc = w.lathe("bucket_water", [(0.0, 0.0, 0), (r1 - 0.02, 0.0, 0), (r1 - 0.02, 0.004, 0), (0.0, 0.004, 0)], [surface],
                   root, segments=32, outline=0)
    return root, disc, (r0, r1, h)


def build(textures, place):
    rng = random.Random(1665)
    bx, by = place.get("bench", (-1.5, 1.5))
    candle_default = Vector((bx + 0.72, by + 0.12, BENCH_TOP))
    candle_at = Vector(place.get("candle", candle_default))
    glow = _world_and_lights(candle_at)
    _build_room(textures, rng)

    wood = w.picture("bench_wood", textures / "otto_workshop_wood.png", rough=0.8, glow=0.16)
    # Workbench.
    w.inked_box("bench_top", (*BENCH_SIZE[:1], BENCH_SIZE[1], 0.08), (bx, by, BENCH_TOP - 0.04), wood, bevel=0.012)
    for sx in (-1, 1):
        for sy in (-1, 1):
            w.inked_box("bench_leg", (0.1, 0.1, BENCH_TOP - 0.08), (bx + sx * 0.82, by + sy * 0.3, (BENCH_TOP - 0.08) / 2), wood,
                        bevel=0.01, ink=0.005)
    w.inked_box("bench_shelf", (1.7, 0.7, 0.05), (bx, by, 0.28), wood, bevel=0.01, ink=0.005)
    shade = w.flat("bench_shade", textures / "otto_workshop_shadow.png", blended=True)
    under = c.card("bench_shadow", 2.6, 1.6, shade, location=(bx, by, 0.01))
    under.rotation_euler = (math.pi / 2, 0, 0)
    under.visible_shadow = False
    # Soft contact shadows on the bench top, so that what stands on it is seen to touch it.
    for k, (cx, cy, cz, size) in enumerate(place.get("contacts", [])):
        spot = c.card(f"contact_{k}", size, size, shade, location=(cx, cy, cz + 0.004))
        spot.rotation_euler = (math.pi / 2, 0, 0)
        spot.visible_shadow = False

    # The flask.
    flask_mat = bpy.data.materials.new("flask_glass_alpha")
    flask_mat.use_nodes = True
    nodes, links = flask_mat.node_tree.nodes, flask_mat.node_tree.links
    emission, clear, mix = nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeBsdfTransparent"), nodes.new("ShaderNodeMixShader")
    emission.inputs["Color"].default_value = c.rgb("d6f2f2")
    mix.inputs["Fac"].default_value = 0.38
    links.new(clear.outputs[0], mix.inputs[1])
    links.new(emission.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], nodes["Material Output"].inputs["Surface"])
    flask_mat.surface_render_method = "BLENDED"
    flask = c.empty("flask")
    belly = 0.085
    profile = [(0.0, 0.0, 0)]
    for deg in range(-90, 41, 15):
        a = math.radians(deg)
        profile.append((belly * math.cos(a), belly + belly * math.sin(a), 0))
    profile += [(0.03, 0.2, 0), (0.026, 0.25, 0), (0.026, 0.3, 0), (0.036, 0.31, 0), (0.0, 0.31, 0)]
    profile = [(max(r, 0.0), z, m) for r, z, m in profile]
    w.lathe("flask_glass", profile, [flask_mat], flask, segments=28, outline=0.0035, height=0.3)
    ink_ring = c.tube("flask_rim", [(0.034 * math.cos(k * math.tau / 12), 0.034 * math.sin(k * math.tau / 12), 0.31)
                                    for k in range(13)], 0.004, c.flat_material("flask_ink", "2a5a66"), flask)
    glint_mat = w.flat("flask_glint", textures / "otto_workshop_glint.png", blended=True)
    glint = c.card("flask_glint", 0.04, 0.16, glint_mat, flask, (-0.04, -belly - 0.012, 0.1))
    glint.rotation_euler = (0, 0.18, 0)
    for obj in (glint,):
        obj.visible_shadow = False
    w.no_shadows("flask")

    # The drawing sheet, in its states, with the compass beside it.
    sheet_mats = {state: w.flat(f"sheet_{state}", textures / f"otto_workshop_sheet_{state}.png")
                  for state in ("blank", "arc_1", "arc_2", "arc_3", "circle", "split")}
    sheet = c.card("sheet", *SHEET, sheet_mats["blank"])
    sheet.rotation_euler = (-math.pi / 2, 0, 0)
    sheet.visible_shadow = False
    steel = w.lit("compass_steel", "6a7078", rough=0.4)
    legs = [w.inked_tube(f"compass_leg_{i}", [(0, 0, 0), (0, 0, 0.1)], 0.011, steel, None, ink=0.005) for i in range(2)]
    hinge_ball = c.cylinder("compass_hinge", 0.022, 0.04, (0, 0, 0), steel)
    c.hull(hinge_ball, 0.003)

    # The cord, the candle, the pot of wax and the bucket.
    hemp = c.flat_material("cord_hemp", "c9a05a")
    cord = w.inked_tube("cord", [(0, 0, 0)] * 8, 0.0075, hemp, None, ink=0.0035)
    knots = [c.box(f"knot_{k}", (0.026, 0.026, 0.026), (0, 0, 0), hemp, bevel=0.008) for k in range(6)]
    for knot in knots:
        c.hull(knot, 0.003)
    wax = w.lit("candle_wax", "f2e6c4", rough=0.6, glow=0.6)
    holder = w.lit("candle_holder", "b78a3a", rough=0.4)
    candle = c.empty("candle", candle_at)
    w.lathe("candle_dish", [(0.0, 0.0, 0), (0.07, 0.0, 0), (0.075, 0.02, 0), (0.0, 0.02, 0)], [holder], candle, outline=0.004,
            segments=20)
    c.hull(c.cylinder("candle_stick", 0.028, 0.16, (0, 0, 0.1), wax, candle), 0.004)
    flame_points = [(0.0, 0.0, 0.07), (0.022, 0.0, 0.0), (0.03, 0.0, 0.025), (0.014, 0.0, 0.06), (0.0, 0.0, 0.09),
                    (-0.014, 0.0, 0.06), (-0.03, 0.0, 0.025), (-0.022, 0.0, 0.0)]
    flame = c.mesh_object("flame", [(x, y, z) for x, y, z in flame_points], [tuple(range(8))],
                          c.flat_material("flame", "ffd45a"), candle)
    flame.location = (0, 0, 0.18)
    flame.scale = (1.1, 1.1, 1.0)
    flame.visible_shadow = False
    pot_at = candle_at + Vector((-0.2, 0.02, 0))
    clay = w.lit("wax_pot", "7a4f35", rough=0.8)
    pot = c.empty("pot", pot_at)
    w.lathe("pot_body", [(0.0, 0.0, 0), (0.06, 0.0, 0), (0.08, 0.05, 0), (0.07, 0.1, 0), (0.0, 0.1, 0)], [clay], pot,
            outline=0.004, segments=24)
    c.hull(c.cylinder("pot_wax", 0.066, 0.01, (0, 0, 0.098), w.lit("wax_top", "e8c458", rough=0.5, glow=0.5), pot), 0.0035)

    ring_spec = place.get("leather_ring")
    ring = None
    if ring_spec:
        r_out = ring_spec.get("radius", 0.262)
        r_in = r_out - ring_spec.get("width", 0.045)
        ring = c.empty("leather_ring")
        w.lathe("leather_ring_band", [(r_in, 0.0, 0), (r_out, 0.0, 0), (r_out, 0.022, 0), (r_in, 0.022, 0)],
                [w.lit("seal_ring_leather", "3a2112", rough=0.4, glow=0.15)], ring, outline=0.004, segments=64)
        w.no_shadows("leather_ring")

    bucket_mat = w.picture("bucket_wood", textures / "otto_workshop_wood.png", rough=0.8, glow=0.15)
    bucket, water_disc, (br0, br1, bh) = _bucket(textures, bucket_mat)

    # Dust in the shaft of window light.
    mote_mat = c.flat_material("mote", "fff0c4")
    motes = []
    for _ in range(46):
        at = Vector((rng.uniform(0.3, 2.4), rng.uniform(0.4, 2.4), rng.uniform(0.5, 2.5)))
        motes.append((c.box("mote", (0.011,) * 3, at, mote_mat, bevel=0.004), at, rng.random() * math.tau))
    patch_mat = w.flat("patch", textures / "otto_workshop_light.png", blended=True)
    patch = c.card("light_patch", 1.3, 2.4, patch_mat)
    patch.rotation_euler = (-math.pi / 2, 0, 0.0)
    patch.location = (WINDOW[0] - 0.9, 1.9, 0.02)
    patch.visible_shadow = False

    names = ("flask_body", "flask_neck", "sheet", "compass_pencil", "compass_top", "cord_a", "cord_b", "candle", "bench_top",
             "bucket_top")
    marks = {label: c.empty(f"{place['name']}.{label}") for label in names}
    bx_, by_ = bx, by
    sheet_default = place.get("sheet_at", (bx_ - 0.02, by_ - 0.03))
    flask_default = (bx_ - 0.62, by_ - 0.05, BENCH_TOP)
    bucket_xy = place.get("bucket", (2.3, 0.6))
    bucket.location = (*bucket_xy, 0)
    marks["bucket_top"].location = (bucket_xy[0], bucket_xy[1], bh)
    marks["bench_top"].location = (bx_, by_, BENCH_TOP)
    marks["candle"].location = candle_at + Vector((0, 0, 0.2))

    def animate(view):
        t = view["t"]
        if ring is not None:
            ring.location = Vector(c.track(ring_spec["at"], t))
        # Flask.
        at = Vector(c.track(place.get("flask", flask_default), t))
        tilt = math.radians(c.track(place.get("flask_tilt", 0.0), t))
        flask.location = at
        flask.rotation_euler = (0, tilt, 0)
        turned = Matrix.Translation(at) @ Matrix.Rotation(tilt, 4, "Y")
        marks["flask_body"].location = turned @ Vector((0, 0, 0.085))
        marks["flask_neck"].location = turned @ Vector((0, 0, 0.24))
        # A tipped flask lifts its foot: when upside down its neck is at the bottom, so it is held, not stood.
        # Sheet and compass.
        state = c.track(place.get("sheet", "blank"), t)
        sheet.hide_render = state == "none"
        for part in (*legs[0], *legs[1], hinge_ball):
            part.hide_render = state == "none"  # the compass goes with the sheet
        if state != "none":
            sheet.data.materials[0] = sheet_mats[state]
        sx, sy = sheet_default
        sheet.location = (sx, sy, BENCH_TOP + 0.003)
        marks["sheet"].location = (sx, sy, BENCH_TOP + 0.003)
        centre = Vector((sx, sy, BENCH_TOP + 0.004))
        radius = 0.205
        angle = c.track(place.get("compass", None), t) if "compass" in place else None
        if angle is not None:
            a = math.radians(angle)
            foot_a = centre
            foot_b = centre + Vector((radius * math.cos(a), radius * math.sin(a), 0))
            mid = foot_a.lerp(foot_b, 0.5)
            top = mid + Vector((0, 0, 0.30))
        else:
            foot_a = Vector((sx + 0.22, sy + 0.2, BENCH_TOP + 0.004))
            foot_b = Vector((sx + 0.36, sy + 0.12, BENCH_TOP + 0.004))
            top = foot_a.lerp(foot_b, 0.5) + Vector((0, 0, 0.24))
        c_tube = lambda pair, pts: w.set_inked_tube(pair, pts)
        c_tube(legs[0], [foot_a, top])
        c_tube(legs[1], [foot_b, top])
        hinge_ball.location = top
        marks["compass_pencil"].location = foot_b
        marks["compass_top"].location = top
        # Cord.
        if "cord" in place:
            a_pt = Vector(c.track(place["cord"]["a"], t))
            b_pt = Vector(c.track(place["cord"]["b"], t))
            slack = place["cord"].get("sag", 0.04)
        else:
            a_pt = Vector((bx_ + 0.2, by_ + 0.34, BENCH_TOP + 0.01))
            b_pt = Vector((bx_ + 0.5, by_ + 0.35, BENCH_TOP + 0.01))
            slack = 0.0
        pts = [a_pt.lerp(b_pt, k / 7) + Vector((0, 0.04 * math.sin(k * 2.2) if slack == 0.0 else 0, -slack * math.sin(math.pi * k / 7)))
               for k in range(8)]
        w.set_inked_tube(cord, pts)
        for k, knot in enumerate(knots):
            knot.location = a_pt.lerp(b_pt, (k + 0.5) / 6) + Vector((0, 0, -slack * math.sin(math.pi * (k + 0.5) / 6)))
        marks["cord_a"].location, marks["cord_b"].location = a_pt, b_pt
        # Flame.
        flicker = 1 + 0.12 * math.sin(t * 13) + 0.08 * math.sin(t * 7.3 + 1)
        flame.scale = (1.1 * (1 + 0.1 * math.sin(t * 9 + 2)), 1, flicker)
        glow.data.energy = 40 * (0.9 + 0.1 * math.sin(t * 11))
        # Bucket water.
        level = c.track(place.get("water", 0.0), t)
        water_disc.hide_render = level <= 0.01
        water_disc.location = (0, 0, 0.035 + (bh - 0.09) * level)
        # Window dust.
        for obj, home, phase in motes:
            obj.location = home + Vector((0.05 * math.sin(t * 0.8 + phase), 0.03 * math.sin(t * 0.6 + phase),
                                          -0.05 * ((t * 0.4 + phase) % 1.5) / 1.5 + 0.04 * math.sin(t * 1.7 + phase)))
        return None

    return animate
