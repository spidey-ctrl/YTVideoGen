"""Asset: 1914 public demonstration & sales ground: fairground plaza, exhibition trade table
with striped cloth canopy and pleated drape, side privacy curtain, stacked wooden shipping
crates, wooden 4-peg hood display rack, and an enclosed dark canvas smoke demonstration tent
with parting doorway flaps and interior cutaway showing the glowing ember brazier.

Place settings (times are seconds from the start of the Shot; "keys" means one value or
[[seconds, value], ...]):

    table       [x, y]: center of trade table (default [0.0, 0.25]); top is z=0.84
    booth       true/false: show trade booth, canopy, crates & rack (defaults true unless
                tent=="interior")
    rack        [x, y, z] or false: 4-peg wooden hood display rack (default right end of table)
    rack_peg    0..3: which peg <name>.rack_spot targets (default 1)
    curtain     keys: 0.0 (drawn closed) to 1.0 (pulled open at left edge, default 0.35)
    tent        keys: "closed", "parting", or "interior" (cutaway front wall revealing brazier)
    tent_at     [x, y]: tent center (defaults [2.25, 0.85] outside, [0.0, 0.55] in "interior")
    flap        keys: 0.0 (shut) to 1.0 (wide parted); overrides default for tent mode
    brazier_at  [x, y, z]: explicit position of ember brazier inside tent
    contacts    [[x, y, z, size], ...]: soft contact shadows

Publishes empties (updated every frame):
    <name>.table_top     <name>.rack_spot     <name>.tent_door     <name>.brazier
"""

import math
import random

import bpy
from mathutils import Euler, Matrix, Vector

import common as c
import workshop_parts as w

TABLE_TOP = 0.84
TABLE_SIZE = (1.70, 0.78)


def _quad(points, mat, tile=None, name="face"):
    points = [Vector(p) for p in points]
    if tile:
        along = (points[1] - points[0]).normalized()
        normal = along.cross(points[-1] - points[0]).normalized()
        upward = normal.cross(along)
        uvs = [((p - points[0]).dot(along) / tile[0], (p - points[0]).dot(upward) / tile[1]) for p in points]
    else:
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)][:len(points)]
    obj = c.mesh_object(name, points, [tuple(range(len(points)))], mat, uvs=uvs)
    obj.visible_shadow = False
    return obj


def _uv_crate(name, size, location, mat, rotation=(0, 0, 0)):
    """Wooden crate with clean per-face 0..1 UVs and ink outline."""
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    corners = [
        (-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
        (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz),
    ]
    quads = [
        (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0),
    ]
    verts, faces, uvs = [], [], []
    for q in quads:
        base = len(verts)
        for idx in q:
            verts.append(corners[idx])
        faces.append((base, base + 1, base + 2, base + 3))
        uvs.extend([(0, 0), (1, 0), (1, 1), (0, 1)])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    layer = mesh.uv_layers.new()
    for poly in mesh.polygons:
        for li, vi in zip(poly.loop_indices, poly.vertices):
            layer.data[li].uv = uvs[vi]
    mesh.update()
    obj = c.link(bpy.data.objects.new(name, mesh))
    obj.location = location
    obj.rotation_euler = rotation
    c.hull(obj, 0.005)
    return obj


def _sky_and_lights(name, interior_mode):
    scene = bpy.context.scene
    world = bpy.data.worlds.new(f"{name}_sky")
    world.use_nodes = True
    nodes, links = world.node_tree.nodes, world.node_tree.links
    bg = nodes["Background"]

    if interior_mode:
        bg.inputs["Color"].default_value = c.rgb("3a302a")
        bg.inputs["Strength"].default_value = 0.55
        scene.world = world
        for lname, col, energy, rot in (
            (f"{name}_lantern_fill", (1.0, 0.84, 0.62), 1.4, (45, 0, -20)),
            (f"{name}_cool_rim", (0.65, 0.75, 0.90), 0.7, (-45, 0, 150)),
        ):
            light = bpy.data.lights.new(lname, "SUN")
            light.color, light.energy, light.angle = col, energy, math.radians(8)
            light.use_shadow = False
            obj = c.link(bpy.data.objects.new(lname, light))
            obj.rotation_euler = tuple(math.radians(v) for v in rot)
    else:
        coords = nodes.new("ShaderNodeTexCoord")
        mapping = nodes.new("ShaderNodeMapping")
        mapping.inputs["Scale"].default_value = (1.0, 1.0, 3.0)
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 4.0
        noise.inputs["Detail"].default_value = 8.0
        links.new(coords.outputs["Generated"], mapping.inputs["Vector"])
        links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
        split = nodes.new("ShaderNodeSeparateXYZ")
        links.new(coords.outputs["Generated"], split.inputs[0])
        sky = nodes.new("ShaderNodeValToRGB")
        ramp = sky.color_ramp
        ramp.elements[0].position, ramp.elements[0].color = 0.0, c.rgb("f4e0be")
        ramp.elements[1].position, ramp.elements[1].color = 0.10, c.rgb("9cc8f0")
        ramp.elements.new(0.36).color = c.rgb("4988d6")
        links.new(split.outputs["Z"], sky.inputs["Fac"])
        cover = nodes.new("ShaderNodeMapRange")
        cover.inputs["From Min"].default_value, cover.inputs["From Max"].default_value = 0.52, 0.68
        cover.clamp = True
        links.new(noise.outputs["Fac"], cover.inputs["Value"])
        clouded = nodes.new("ShaderNodeMix")
        clouded.data_type = "RGBA"
        links.new(cover.outputs["Result"], clouded.inputs[0])
        links.new(sky.outputs["Color"], clouded.inputs[6])
        clouded.inputs[7].default_value = c.rgb("fff5e8")
        seen = nodes.new("ShaderNodeLightPath")
        pick = nodes.new("ShaderNodeMix")
        pick.data_type = "RGBA"
        pick.inputs[6].default_value = c.rgb("b8a89a")
        links.new(seen.outputs["Is Camera Ray"], pick.inputs[0])
        links.new(clouded.outputs[2], pick.inputs[7])
        links.new(pick.outputs[2], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 0.92
        scene.world = world

        for lname, col, energy, rot, shadows in (
            (f"{name}_sun", (1.0, 0.88, 0.68), 3.1, (48, 28, 0), True),
            (f"{name}_fill", (0.76, 0.84, 1.0), 1.4, (-48, -30, 0), False),
        ):
            light = bpy.data.lights.new(lname, "SUN")
            light.color, light.energy, light.angle = col, energy, math.radians(3)
            light.use_shadow = shadows
            obj = c.link(bpy.data.objects.new(lname, light))
            obj.rotation_euler = tuple(math.radians(v) for v in rot)


def _pleated_panel(name, x0, x1, y0, y1, z_top, z_bot, mat, parent, folds=10, amp=0.015, u_rep=2.0):
    """Draped cloth panel with gentle vertical pleats."""
    nx = folds * 2
    verts, faces, uvs = [], [], []
    for j in range(2):
        z = z_top if j == 1 else z_bot
        v = 1.0 if j == 1 else 0.0
        for i in range(nx + 1):
            u = i / nx
            px = x0 + (x1 - x0) * u
            py = y0 + (y1 - y0) * u
            dx, dy = (x1 - x0), (y1 - y0)
            length = math.hypot(dx, dy) or 1.0
            nx_dir, ny_dir = dy / length, -dx / length
            wave = amp * math.sin(u * folds * math.pi) * (1.0 if j == 0 else 0.35)
            verts.append((px + nx_dir * wave, py + ny_dir * wave, z))
            uvs.append((u * u_rep, v))
    for i in range(nx):
        a = i
        b = i + 1
        c_i = nx + 1 + i + 1
        d = nx + 1 + i
        faces.append((a, b, c_i, d))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    layer = mesh.uv_layers.new()
    for poly in mesh.polygons:
        poly.use_smooth = True
        for li, vi in zip(poly.loop_indices, poly.vertices):
            layer.data[li].uv = uvs[vi]
    mesh.update()
    obj = c.link(bpy.data.objects.new(name, mesh), parent)
    obj.visible_shadow = False
    return obj


def _build_booth_and_crates(name, textures, tx, ty, wood_mat, stripe_mat, crate_mat, shade_mat):
    """Trade table with striped cloth drape & overhead canopy, side curtain, and stacked crates."""
    root = c.empty(f"{name}_booth")
    tw, td = TABLE_SIZE

    # Trade table top & corner legs
    w.inked_box(f"{name}_table_top", (tw, td, 0.06), (tx, ty, TABLE_TOP - 0.03), wood_mat, root, bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            w.inked_box(f"{name}_table_leg", (0.075, 0.075, TABLE_TOP - 0.06),
                        (tx + sx * (tw / 2 - 0.08), ty + sy * (td / 2 - 0.08), (TABLE_TOP - 0.06) / 2),
                        wood_mat, root, bevel=0.008, ink=0.004)

    # Pleated striped cloth table drape around front & sides
    drape_top = TABLE_TOP - 0.01
    drape_bot = 0.08
    x_l, x_r = tx - tw / 2 - 0.015, tx + tw / 2 + 0.015
    y_f, y_b = ty - td / 2 - 0.015, ty + td / 2 + 0.015
    _pleated_panel(f"{name}_drape_front", x_l, x_r, y_f, y_f, drape_top, drape_bot, stripe_mat, root, folds=12, u_rep=2.5)
    _pleated_panel(f"{name}_drape_left", x_l, x_l, y_b, y_f, drape_top, drape_bot, stripe_mat, root, folds=6, u_rep=1.2)
    _pleated_panel(f"{name}_drape_right", x_r, x_r, y_f, y_b, drape_top, drape_bot, stripe_mat, root, folds=6, u_rep=1.2)
    _pleated_panel(f"{name}_drape_back", x_r, x_l, y_b, y_b, drape_top, drape_bot, stripe_mat, root, folds=12, u_rep=2.5)

    # Overhead trade booth wooden posts & striped awning canopy
    post_h = 2.32
    bx0, bx1 = tx - 1.05, tx + 1.05
    by0, by1 = ty - 0.65, ty + 0.72
    for px in (bx0, bx1):
        for py in (by0, by1):
            post = w.inked_box(f"{name}_booth_post", (0.065, 0.065, post_h), (px, py, post_h / 2),
                               wood_mat, root, bevel=0.008, ink=0.004)
            post.visible_shadow = False
    # Canopy pitched roof & scalloped front valance
    ridge_y, ridge_z = ty + 0.04, 2.74
    roof_f = _quad([(bx0 - 0.12, by0 - 0.14, post_h - 0.02), (bx1 + 0.12, by0 - 0.14, post_h - 0.02),
                    (bx1 + 0.12, ridge_y, ridge_z), (bx0 - 0.12, ridge_y, ridge_z)],
                   stripe_mat, (1.1, 1.0), f"{name}_canopy_front")
    roof_f.parent = root
    roof_b = _quad([(bx1 + 0.12, by1 + 0.10, post_h - 0.02), (bx0 - 0.12, by1 + 0.10, post_h - 0.02),
                    (bx0 - 0.12, ridge_y, ridge_z), (bx1 + 0.12, ridge_y, ridge_z)],
                   stripe_mat, (1.1, 1.0), f"{name}_canopy_back")
    roof_b.parent = root
    valance = _pleated_panel(f"{name}_canopy_valance", bx0 - 0.12, bx1 + 0.12, by0 - 0.14, by0 - 0.14,
                             post_h - 0.02, post_h - 0.24, stripe_mat, root, folds=14, amp=0.012, u_rep=3.0)

    # Side privacy curtain on brass rod at left edge of booth (s06 backstage pass)
    brass = w.lit(f"{name}_curtain_rod_brass", "d29e38", rough=0.35, glow=0.25)
    rod = c.cylinder(f"{name}_curtain_rod", 0.016, by1 - by0, (bx0 + 0.02, (by0 + by1) / 2, post_h - 0.10),
                     brass, root, rotation=(math.pi / 2, 0, 0), segments=14)
    rod.visible_shadow = False
    curtain_mat = w.lit(f"{name}_curtain_cloth", "6e2428", rough=0.85, glow=0.20)
    curtain = _pleated_panel(f"{name}_side_curtain", bx0 + 0.03, bx0 + 0.03, by0 + 0.05, by1 - 0.05,
                             post_h - 0.10, 0.08, curtain_mat, root, folds=8, amp=0.025, u_rep=1.0)

    # Contact shadow under table
    under = c.card(f"{name}_table_shadow", 2.4, 1.4, shade_mat, root, (tx, ty, 0.012))
    under.rotation_euler = (math.pi / 2, 0, 0)
    under.visible_shadow = False

    # Stacked wooden shipping crates beside the booth (s11)
    crate_specs = [
        ((0.68, 0.56, 0.52), (tx + 1.18, ty + 0.45, 0.26), (0, 0, 0.12)),
        ((0.58, 0.48, 0.44), (tx + 1.15, ty + 0.48, 0.74), (0, 0, -0.18)),
        ((0.62, 0.52, 0.48), (tx + 0.65, ty + 0.92, 0.24), (0, 0, 0.04)),
        ((0.64, 0.54, 0.50), (tx - 1.38, ty + 0.78, 0.25), (0, 0, -0.14)),
    ]
    for k, (sz, loc, rot) in enumerate(crate_specs):
        cr = _uv_crate(f"{name}_crate_{k}", sz, loc, crate_mat, rotation=rot)
        cr.parent = root
        cr.visible_shadow = False

    return root, curtain, (bx0 + 0.03, by0 + 0.05, by1 - 0.05, post_h - 0.10)


def _build_rack(name, rack_pos, wood_mat, brass_mat, tall=False):
    """Wooden 4-peg safety hood display rack resting on the trade table."""
    rx, ry, rz = rack_pos
    root = c.empty(f"{name}_rack", (rx, ry, rz))
    h_post = 0.96 if tall else 0.59
    bar_z = h_post - 0.01
    # Horizontal runner base, two upright posts, upper crossbar & 4 turned pegs
    w.inked_box(f"{name}_rack_base", (0.58, 0.20, 0.035), (0, 0, 0.0175), wood_mat, root, bevel=0.006, ink=0.0035)
    for sx in (-0.23, 0.23):
        w.inked_box(f"{name}_rack_post", (0.042, 0.045, h_post), (sx, 0.04, 0.02 + h_post * 0.5), wood_mat, root, bevel=0.005, ink=0.0035)
    w.inked_box(f"{name}_rack_bar", (0.60, 0.048, 0.050), (0, 0.04, bar_z), wood_mat, root, bevel=0.006, ink=0.0035)

    peg_xs = (-0.20, -0.068, 0.068, 0.20)
    peg_tips = []
    for k, px in enumerate(peg_xs):
        peg = c.cylinder(f"{name}_rack_peg_{k}", 0.014, 0.14, (px, -0.035, bar_z + 0.005),
                         wood_mat, root, rotation=(math.radians(80), 0, 0), segments=14)
        c.hull(peg, 0.003)
        knob = c.cylinder(f"{name}_rack_knob_{k}", 0.020, 0.020, (px, -0.105, bar_z + 0.018),
                          brass_mat, root, rotation=(math.radians(80), 0, 0), segments=14)
        c.hull(knob, 0.0025)
        peg_tips.append(Vector((rx + px, ry - 0.11, rz + bar_z + 0.02)))
    w.no_shadows(f"{name}_rack")
    return root, peg_tips


def _build_tent_and_brazier(name, textures, wood_mat, tent_mat, dark_iron, interior_mode):
    """Enclosed dark canvas smoke demonstration tent with parting front flaps & interior glowing brazier."""
    root = c.empty(f"{name}_tent")
    tw, td = 2.35, 2.35
    eave_z, peak_z = 1.56, 2.46
    hw, hd = tw / 2, td / 2

    # Back (+Y), left (-X), right (+X) dark canvas walls and pitched roof
    _quad([(-hw, hd, 0), (hw, hd, 0), (hw, hd, eave_z), (-hw, hd, eave_z)], tent_mat, (1.2, 1.2), f"{name}_tent_back").parent = root
    _quad([(-hw, hd, eave_z), (hw, hd, eave_z), (0, hd, peak_z)], tent_mat, (1.2, 1.2), f"{name}_tent_back_gable").parent = root
    _quad([(-hw, -hd, 0), (-hw, hd, 0), (-hw, hd, eave_z), (-hw, -hd, eave_z)], tent_mat, (1.2, 1.2), f"{name}_tent_left").parent = root
    _quad([(hw, hd, 0), (hw, -hd, 0), (hw, -hd, eave_z), (hw, hd, eave_z)], tent_mat, (1.2, 1.2), f"{name}_tent_right").parent = root
    # Roof slopes
    _quad([(-hw - 0.06, -hd - 0.06, eave_z - 0.02), (-hw - 0.06, hd + 0.06, eave_z - 0.02),
           (0, hd + 0.06, peak_z), (0, -hd - 0.06, peak_z)], tent_mat, (1.2, 1.2), f"{name}_tent_roof_l").parent = root
    _quad([(hw + 0.06, hd + 0.06, eave_z - 0.02), (hw + 0.06, -hd - 0.06, eave_z - 0.02),
           (0, -hd - 0.06, peak_z), (0, hd + 0.06, peak_z)], tent_mat, (1.2, 1.2), f"{name}_tent_roof_r").parent = root

    # Wooden tent ridge & corner poles (inked)
    ridge = c.cylinder(f"{name}_tent_ridge", 0.030, td + 0.18, (0, 0, peak_z - 0.02), wood_mat, root,
                       rotation=(math.pi / 2, 0, 0), segments=14)
    c.hull(ridge, 0.004)
    for sx in (-hw, hw):
        for sy in (-hd, hd):
            pole = c.cylinder(f"{name}_tent_pole", 0.025, eave_z + 0.04, (sx, sy, eave_z / 2), wood_mat, root, segments=12)
            c.hull(pole, 0.0035)
    # Front wall cheeks & parting doorway flaps (-Y face, hidden in "interior" cutaway mode)
    front_parts = []
    # Center front/back tall tent poles (hide front center pole in interior cutaway mode)
    for sy in (-hd, hd):
        center_pole = c.cylinder(f"{name}_tent_midpole", 0.028, peak_z, (0, sy, peak_z / 2), wood_mat, root, segments=14)
        c.hull(center_pole, 0.0035)
        if sy < 0:
            front_parts.append(center_pole)
    door_hw = 0.56
    for sx, x0, x1 in ((-1, -hw, -door_hw), (1, door_hw, hw)):
        cheek = _quad([(x0, -hd, 0), (x1, -hd, 0), (x1, -hd, eave_z), (x0, -hd, eave_z)],
                      tent_mat, (1.0, 1.2), f"{name}_tent_cheek_{sx}")
        cheek.parent = root
        front_parts.append(cheek)
    gable_l = _quad([(-hw, -hd, eave_z), (-door_hw, -hd, eave_z), (0, -hd, peak_z)],
                    tent_mat, (1.0, 1.0), f"{name}_tent_gable_l")
    gable_r = _quad([(door_hw, -hd, eave_z), (hw, -hd, eave_z), (0, -hd, peak_z)],
                    tent_mat, (1.0, 1.0), f"{name}_tent_gable_r")
    gable_l.parent = gable_r.parent = root
    front_parts.extend([gable_l, gable_r])

    # Left & right hinged doorway canvas flaps (leave small upper vent triangle for smoke curling out in s09)
    flaps = []
    for side, hx, w_flap in ((-1, -door_hw, door_hw + 0.04), (1, door_hw, -(door_hw + 0.04))):
        hinge = c.empty(f"{name}_tent_flap_hinge_{side}", (hx, -hd - 0.015, 0), root)
        panel = _quad([(0, 0, 0), (w_flap, 0, 0), (w_flap, 0, eave_z + 0.12), (0, 0, eave_z + 0.25)],
                      tent_mat, (0.8, 1.2), f"{name}_tent_flap_{side}")
        panel.parent = hinge
        flaps.append((side, hinge))
        front_parts.append(panel)

    if interior_mode:
        for obj in front_parts:
            obj.hide_render = True
            for child in obj.children:
                child.hide_render = True

    # Glowing cast-iron smoke brazier inside the tent
    brazier = c.empty(f"{name}_brazier_obj", parent=root)
    ember_mat = w.picture(f"{name}_embers", textures / "demo_ground_embers.png", rough=0.7, glow=1.65)
    brazier_prof = [
        (0.0, 0.22, 0), (0.14, 0.22, 0), (0.20, 0.36, 0), (0.22, 0.56, 0),
        (0.24, 0.58, 0), (0.19, 0.58, 0), (0.17, 0.44, 0), (0.0, 0.44, 0),
    ]
    w.lathe(f"{name}_brazier_bowl", brazier_prof, [dark_iron], brazier, segments=22, outline=0.0045, height=0.58)
    for k in range(3):
        a = k * math.tau / 3 + 0.4
        leg = c.cylinder(f"{name}_brazier_leg_{k}", 0.016, 0.34, (0.14 * math.cos(a), 0.14 * math.sin(a), 0.16),
                         dark_iron, brazier, rotation=(-0.18 * math.sin(a), 0.18 * math.cos(a), 0), segments=10)
        c.hull(leg, 0.003)
    coal_bed = w.lathe(f"{name}_brazier_coals", [
        (0.0, 0.54, 0), (0.18, 0.53, 0), (0.12, 0.59, 0), (0.0, 0.61, 0),
    ], [ember_mat], brazier, segments=18, outline=0.003, height=0.1)

    # Warm ember glow light on brazier
    glow = bpy.data.lights.new(f"{name}_brazier_glow", "POINT")
    glow.color, glow.energy, glow.shadow_soft_size = (1.0, 0.46, 0.16), 36.0, 0.18
    glow.use_shadow = False
    glow_obj = c.link(bpy.data.objects.new(f"{name}_brazier_glow", glow), brazier)
    glow_obj.location = (0, 0, 0.72)

    w.no_shadows(f"{name}_tent")
    w.no_shadows(f"{name}_brazier")
    return root, hd, flaps, brazier, glow


def _background(name, textures):
    """Distant fairground pavilions & trees in soft depth behind the booth and tent."""
    for idx, (x, y, w_h, h_h, img) in enumerate((
        (-4.2, 8.8, 3.6, 2.7, "demo_ground_hall_0.png"),
        (0.2, 9.8, 4.0, 3.0, "demo_ground_hall_1.png"),
        (4.6, 8.6, 3.6, 2.7, "demo_ground_hall_0.png"),
    )):
        card = c.card(f"{name}_bg_hall_{idx}", w_h, h_h, w.flat(f"{name}_hall_mat_{idx}", textures / img),
                      location=(x, y, h_h * 0.49))
        card.visible_shadow = False

    tree_mats = [w.flat(f"{name}_tree_mat_{i}", textures / f"demo_ground_tree_{i}.png") for i in range(2)]
    for idx, (x, y, sz) in enumerate(((-6.2, 7.2, 2.6), (-2.1, 8.2, 2.2), (2.4, 8.5, 2.1), (6.5, 7.4, 2.5))):
        card = c.card(f"{name}_bg_tree_{idx}", sz, sz * 1.2, tree_mats[idx % 2], location=(x, y, sz * 0.58))
        card.visible_shadow = False


def build(textures, place):
    name = place["name"]
    tent_init = c.track(place.get("tent", "closed"), 0.0)
    interior_mode = tent_init == "interior"
    _sky_and_lights(name, interior_mode)

    ground_mat = w.picture(f"{name}_ground", textures / "demo_ground_ground.png", rough=0.95, glow=0.14)
    wood_mat = w.picture(f"{name}_wood", textures / "demo_ground_wood.png", rough=0.78, glow=0.18)
    stripe_mat = w.picture(f"{name}_stripe", textures / "demo_ground_stripe.png", rough=0.85, glow=0.22)
    crate_mat = w.picture(f"{name}_crate", textures / "demo_ground_crate.png", rough=0.82, glow=0.18)
    tent_mat = w.picture(f"{name}_tent_canvas", textures / "demo_ground_tent.png", rough=0.92, glow=0.16)
    brass_mat = w.lit(f"{name}_brass", "d6a135", rough=0.35, glow=0.30)
    dark_iron = w.lit(f"{name}_iron", "303238", rough=0.55, glow=0.18)
    shade_mat = w.flat(f"{name}_shade", textures / "demo_ground_shadow.png", blended=True)

    _quad([(-22, -8, 0), (22, -8, 0), (22, 18, 0), (-22, 18, 0)], ground_mat, (4.0, 4.0), f"{name}_ground")
    if not interior_mode:
        _background(name, textures)

    tx, ty = place.get("table", (0.0, 0.25))
    show_booth = place.get("booth", not interior_mode)

    booth_root = curtain = curtain_geom = None
    rack_root = None
    peg_tips = [Vector((tx + 0.50, ty - 0.11, TABLE_TOP + 0.60))]
    if show_booth:
        booth_root, curtain, curtain_geom = _build_booth_and_crates(
            name, textures, tx, ty, wood_mat, stripe_mat, crate_mat, shade_mat)
        rack_cfg = place.get("rack", (tx + 0.54, ty - 0.04, TABLE_TOP))
        if rack_cfg is not False:
            rack_pos = (rack_cfg[0], rack_cfg[1], rack_cfg[2] if len(rack_cfg) > 2 else TABLE_TOP)
            rack_root, peg_tips = _build_rack(name, rack_pos, wood_mat, brass_mat, tall=bool(place.get("tall_rack", False)))

    for k, (cx, cy, cz, size) in enumerate(place.get("contacts", [])):
        spot = c.card(f"{name}_contact_{k}", size, size, shade_mat, location=(cx, cy, cz + 0.004))
        spot.rotation_euler = (math.pi / 2, 0, 0)
        spot.visible_shadow = False

    tent_default = (0.0, 0.55) if interior_mode else (2.25, 0.85)
    tent_xy = place.get("tent_at", tent_default)
    tent_root, tent_hd, flaps, brazier, brazier_glow = _build_tent_and_brazier(
        name, textures, wood_mat, tent_mat, dark_iron, interior_mode)
    tent_root.location = (tent_xy[0], tent_xy[1], 0.0)

    brazier_default = (tent_xy[0] - 0.52, tent_xy[1] + 0.36, 0.0)
    brazier_at = Vector(place.get("brazier_at", brazier_default))
    # Brazier parented to tent_root -> local coords
    brazier.location = brazier_at - Vector((tent_xy[0], tent_xy[1], 0.0))

    marks = {label: c.empty(f"{name}.{label}") for label in ("table_top", "rack_spot", "tent_door", "brazier")}
    marks["table_top"].location = (tx, ty, TABLE_TOP)
    peg_idx = max(0, min(len(peg_tips) - 1, int(place.get("rack_peg", 1))))
    marks["rack_spot"].location = peg_tips[peg_idx]
    marks["tent_door"].location = (tent_xy[0], tent_xy[1] - tent_hd, 0.0)
    marks["brazier"].location = brazier_at + Vector((0, 0, 0.60))

    def animate(view):
        t = view["t"]
        tent_mode = c.track(place.get("tent", "closed"), t)
        default_flap = {"closed": 0.0, "parting": 0.72, "interior": 1.0}.get(tent_mode, 0.0)
        flap_open = min(1.0, max(0.0, float(c.track(place.get("flap", default_flap), t))))
        for side, hinge in flaps:
            # Swing flaps outward and sideways to open the doorway cleanly
            hinge.rotation_euler = (0.0, 0.0, side * math.radians(130.0) * flap_open)

        if curtain is not None and curtain_geom is not None:
            open_c = min(1.0, max(0.0, float(c.track(place.get("curtain", 0.35), t))))
            cx_c, y0_c, y1_c, z_top_c = curtain_geom
            # Slide back edge toward +y_b as curtain opens
            cur_y0 = y0_c + (y1_c - y0_c) * 0.55 * open_c
            curtain.scale = (1.0, max(0.25, (y1_c - cur_y0) / (y1_c - y0_c)), 1.0)
            curtain.location = (0.0, y1_c * (1.0 - curtain.scale.y), 0.0)

        # Gentle brazier coal pulse inside tent
        brazier_glow.energy = (48.0 if tent_mode == "interior" else 28.0) * (0.88 + 0.14 * math.sin(t * 11.0))
        return None

    return animate
