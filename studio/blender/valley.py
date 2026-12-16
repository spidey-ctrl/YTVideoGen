"""Asset: the valley below the fort, sculpted hills, patchwork fields, road, trees and marching army."""

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import common as c

FLOOR = -9.0
HEAD_Y = 21.6


def road_x(y):
    return 9.0 + 6.0 * math.sin(y * 0.055)


def terrain_z(x, y):
    """Smooth continuous elevation from the fort bluff down into the sunlit valley floor."""
    u = min(1.0, max(0.0, (y - 4.5) / 8.0))
    base = FLOOR * (u * u * (3.0 - 2.0 * u))
    flank = min(1.0, max(0.0, (abs(x - road_x(y)) - 19.0) / 36.0))
    valley_fade = min(1.0, max(0.0, (y - 16.0) / 14.0))
    mound = (2.8 * flank + 0.65 * math.sin(x * 0.07) * math.cos(y * 0.06)) * valley_fade
    return base + mound


def _card_mesh(name, width, height):
    """Reusable vertical quad mesh centered on origin facing -Y."""
    w, h = width / 2, height / 2
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(-w, 0, -h), (w, 0, -h), (w, 0, h), (-w, 0, h)], [], [(0, 1, 2, 3)])
    layer = mesh.uv_layers.new()
    for loop, uv in zip(layer.data, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        loop.uv = uv
    mesh.update()
    return mesh


def _build_terrain():
    xs = [-120 + i * 5.0 for i in range(49)]
    # Dense sampling along the hillside slope (y=4.5..18) so road never dips or steps
    ys = ([4.5 + j * 0.85 for j in range(17)] +
          [19.0 + j * 3.5 for j in range(43)])
    nx, ny = len(xs), len(ys)
    verts = [(x, y, terrain_z(x, y)) for y in ys for x in xs]
    faces = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i)
             for j in range(ny - 1) for i in range(nx - 1)]

    # Rich painterly multi-scale meadow shader (chartreuse sunlit patches + olive shadow grain)
    grass = bpy.data.materials.new("valley_grass")
    grass.use_nodes = True
    nodes, links = grass.node_tree.nodes, grass.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.92
    coords = nodes.new("ShaderNodeNewGeometry")

    macro = nodes.new("ShaderNodeTexNoise")
    macro.inputs["Scale"].default_value = 0.22
    macro.inputs["Detail"].default_value = 6.0
    links.new(coords.outputs["Position"], macro.inputs["Vector"])

    fine = nodes.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = 2.4
    fine.inputs["Detail"].default_value = 8.0
    links.new(coords.outputs["Position"], fine.inputs["Vector"])

    blend_val = nodes.new("ShaderNodeMix")
    blend_val.data_type = "FLOAT"
    blend_val.inputs["Factor"].default_value = 0.42
    links.new(macro.outputs["Fac"], blend_val.inputs[2])
    links.new(fine.outputs["Fac"], blend_val.inputs[3])

    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.34
    ramp.color_ramp.elements[0].color = c.rgb("5a9f22")
    mid = ramp.color_ramp.elements.new(0.54)
    mid.color = c.rgb("7bc42c")
    ramp.color_ramp.elements[2].position = 0.72
    ramp.color_ramp.elements[2].color = c.rgb("96db3b")
    links.new(blend_val.outputs[0], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], shader.inputs["Base Color"])

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    bump.inputs["Distance"].default_value = 0.12
    links.new(fine.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], shader.inputs["Normal"])

    links.new(ramp.outputs["Color"], shader.inputs["Emission Color"])
    shader.inputs["Emission Strength"].default_value = 0.11

    terrain = c.mesh_object("valley_terrain", verts, faces, grass)
    terrain.visible_shadow = False
    for poly in terrain.data.polygons:
        poly.use_smooth = True


def _build_fields_and_road(rng):
    # Varied agricultural crop plots & soil merged into 4 palette meshes
    field_mats = [c.material(f"field{i}", col, rough=1.0, noise=0.24, noise_scale=1.2) for i, col in
                  enumerate(["8cc63a", "c6be4c", "5ea634", "a2ca44"])]
    for mat in field_mats:
        shader = mat.node_tree.nodes["Principled BSDF"]
        shader.inputs["Emission Color"].default_value = shader.inputs["Base Color"].default_value
        shader.inputs["Emission Strength"].default_value = 0.08
    buckets = [([], []) for _ in field_mats]

    def add_field(cx, cy, w, l, skew, bucket):
        verts, faces = bucket
        b = len(verts)
        corners = [
            (cx - w / 2 + skew, cy - l / 2),
            (cx + w / 2 + skew, cy - l / 2),
            (cx + w / 2 - skew, cy + l / 2),
            (cx - w / 2 - skew, cy + l / 2),
        ]
        verts.extend([(px, py, terrain_z(px, py) + 0.05) for px, py in corners])
        faces.append((b, b + 1, b + 2, b + 3))

    for row in range(13):
        y = 40.0 + row * 6.8
        for col in range(-8, 9):
            cx = col * 7.8 + (row % 2) * 2.0
            w = rng.uniform(6.6, 7.4)
            l = rng.uniform(5.8, 6.5)
            if abs(cx - road_x(y)) > 5.8 and rng.random() < 0.96:
                add_field(cx, y, w, l, rng.uniform(-0.5, 0.5), buckets[rng.randrange(len(buckets))])
    for i, ((verts, faces), mat) in enumerate(zip(buckets, field_mats)):
        if faces:
            obj = c.mesh_object(f"fields_{i}", verts, faces, mat)
            obj.visible_shadow = False

    # Shimmering winding river across the mid-far valley (matching army_03 reference)
    river_mat = c.material("river", "488cd4", rough=0.35)
    rv_v, rv_f = [], []
    for k in range(32):
        rx = -70.0 + k * 4.5
        ry = 76.0 + 9.0 * math.sin(rx * 0.045)
        rz = terrain_z(rx, ry) + 0.07
        rv_v.extend([(rx, ry - 1.3, rz), (rx, ry + 1.3, rz)])
        if k > 0:
            b = (k - 1) * 2
            rv_f.append((b, b + 2, b + 3, b + 1))
    c.mesh_object("valley_river", rv_v, rv_f, river_mat).visible_shadow = False

    # Textured gravel/pebble dirt road winding down the valley (matching army_07 reference)
    road_mat = bpy.data.materials.new("road")
    road_mat.use_nodes = True
    rnodes, rlinks = road_mat.node_tree.nodes, road_mat.node_tree.links
    rshader = rnodes["Principled BSDF"]
    rshader.inputs["Roughness"].default_value = 0.96
    rcoords = rnodes.new("ShaderNodeNewGeometry")

    vor = rnodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 5.8
    rlinks.new(rcoords.outputs["Position"], vor.inputs["Vector"])

    dirt_noise = rnodes.new("ShaderNodeTexNoise")
    dirt_noise.inputs["Scale"].default_value = 1.6
    dirt_noise.inputs["Detail"].default_value = 8.0
    rlinks.new(rcoords.outputs["Position"], dirt_noise.inputs["Vector"])

    mix_tex = rnodes.new("ShaderNodeMix")
    mix_tex.data_type = "FLOAT"
    mix_tex.inputs["Factor"].default_value = 0.45
    rlinks.new(dirt_noise.outputs["Fac"], mix_tex.inputs[2])
    rlinks.new(vor.outputs["Distance"], mix_tex.inputs[3])

    rramp = rnodes.new("ShaderNodeValToRGB")
    rramp.color_ramp.elements[0].position = 0.25
    rramp.color_ramp.elements[0].color = c.rgb("7c5b3b")
    mid_r = rramp.color_ramp.elements.new(0.55)
    mid_r.color = c.rgb("a87e52")
    rramp.color_ramp.elements[2].position = 0.78
    rramp.color_ramp.elements[2].color = c.rgb("ceb086")
    rlinks.new(mix_tex.outputs[0], rramp.inputs["Fac"])
    rlinks.new(rramp.outputs["Color"], rshader.inputs["Base Color"])

    rbump = rnodes.new("ShaderNodeBump")
    rbump.inputs["Strength"].default_value = 0.45
    rbump.inputs["Distance"].default_value = 0.04
    rlinks.new(mix_tex.outputs[0], rbump.inputs["Height"])
    rlinks.new(rbump.outputs["Normal"], rshader.inputs["Normal"])

    rd_v, rd_f = [], []
    ry_list = [6.5 + k * 0.9 for k in range(15)] + [20.0 + k * 1.9 for k in range(72)]
    for k, ry in enumerate(ry_list):
        rx = road_x(ry)
        taper = min(1.0, max(0.0, (ry - 6.5) / 8.0))
        half = (1.35 + 0.65 * taper) if ry < 40 else 1.75
        xs_row = (rx - half, rx - half * 0.4, rx + half * 0.4, rx + half)
        for px in xs_row:
            rd_v.append((px, ry, terrain_z(px, ry) + 0.10))
        if k > 0:
            b = (k - 1) * 4
            for s in range(3):
                rd_f.append((b + s, b + s + 1, b + s + 5, b + s + 4))
    road_obj = c.mesh_object("valley_road", rd_v, rd_f, road_mat)
    road_obj.visible_shadow = False
    for poly in road_obj.data.polygons:
        poly.use_smooth = True

    # Natural rounded river pebbles scattered down foreground-midground road (no square biscuit tiles!)
    peb_mats = [c.material(f"road_peb{i}", col, rough=0.88) for i, col in enumerate(["c8b08a", "9c8058"])]
    for i, mat in enumerate(peb_mats):
        bm = bmesh.new()
        for _ in range(190):
            ry = rng.uniform(11.0, 38.0)
            rx = road_x(ry) + rng.uniform(-1.72, 1.72)
            sz = rng.uniform(0.028, 0.068)
            sub = bmesh.new()
            bmesh.ops.create_icosphere(sub, subdivisions=1, radius=sz)
            bmesh.ops.scale(sub, vec=Vector((rng.uniform(0.8, 1.3), rng.uniform(0.8, 1.3), 0.25)), verts=sub.verts)
            xf = Matrix.Translation(Vector((rx, ry, terrain_z(rx, ry) + 0.11))) @ Euler((0, 0, rng.random() * math.tau)).to_matrix().to_4x4()
            bmesh.ops.transform(sub, matrix=xf, verts=sub.verts)
            vmap = {v: bm.verts.new(v.co) for v in sub.verts}
            for face in sub.faces:
                bm.faces.new([vmap[v] for v in face.verts])
            sub.free()
        mesh = bpy.data.meshes.new(f"valley_pebbles_{i}")
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(mat)
        c.link(bpy.data.objects.new(f"valley_pebbles_{i}", mesh)).visible_shadow = False

    # Lush foreground bluff + roadside grassy verges (no flat empty green slabs!)
    blades = [c.flat_material(f"verge{i}", col) for i, col in enumerate(["6fb82a", "8fd03a", "a6e04c"])]
    v_buckets = [([], []) for _ in blades]
    for k in range(7400):
        y = rng.uniform(8.2, 42.0)
        rx = road_x(y)
        road_half = (1.35 + 0.65 * min(1.0, max(0.0, (y - 6.5) / 8.0))) if y < 40 else 1.75
        if k < 3200:
            # Dense tufted borders overlapping the dirt road shoulders & foreground flanks
            side = rng.choice((-1, 1))
            offset = rng.uniform(road_half - 0.18, road_half + 4.8)
            x = rx + side * offset
        else:
            # Wide bluff & valley slope grass carpeting the bottom-left & right foreground of Shot 3
            x = rx + rng.uniform(-24.0, 18.0)
            if abs(x - rx) < road_half - 0.15:
                continue
        z0 = terrain_z(x, y)
        verts, faces = rng.choice(v_buckets)
        for _blade in range(2):
            bx = x + rng.uniform(-0.11, 0.11)
            by = y + rng.uniform(-0.08, 0.08)
            bz = terrain_z(bx, by) if abs(bx - x) > 0.06 else z0
            base, h = len(verts), rng.uniform(0.22, 0.56)
            verts.extend([(bx - 0.045, by, bz), (bx + 0.045, by, bz),
                          (bx + rng.uniform(-0.18, 0.18), by, bz + h)])
            faces.append((base, base + 1, base + 2))
    for i, ((verts, faces), mat) in enumerate(zip(v_buckets, blades)):
        c.mesh_object(f"verge_{i}", verts, faces, mat).visible_shadow = False


def build(textures):
    """Returns animate(t), which marches the army and 4-bearer palanquin toward the fort."""
    rng = random.Random(31)

    def drawn(name):
        return c.image_material(name, textures / f"{name}.png", flat=True)

    _build_terrain()
    _build_fields_and_road(rng)

    # Organic tree groves instancing 4 shared card meshes
    tree_mats = [drawn(f"tree_{i}") for i in range(4)]
    tree_meshes = []
    for i, mat in enumerate(tree_mats):
        m = _card_mesh(f"tree_mesh_{i}", 1.0, 1.0625)
        m.materials.append(mat)
        tree_meshes.append(m)
    # Woodland groves concentrated along hill flanks & valley margins (clean patchwork fields matching army_03)
    clusters = [(road_x(cy) - rng.uniform(12.5, 42.0), cy, rng.randint(5, 11))
                for cy in (19.0, 27.0, 36.0, 48.0, 62.0, 78.0, 96.0, 114.0)]
    clusters += [(road_x(cy) + rng.uniform(13.5, 44.0), cy, rng.randint(5, 11))
                 for cy in (24.0, 34.0, 46.0, 58.0, 72.0, 88.0, 108.0)]
    for cx, cy, count in clusters:
        for _ in range(count):
            x = cx + rng.gauss(0, 3.6)
            y = cy + rng.gauss(0, 3.6)
            if abs(x - road_x(y)) > 11.0:
                k = rng.randrange(4)
                s = rng.uniform(2.0, 4.2)
                obj = c.link(bpy.data.objects.new(f"tree_{k}", tree_meshes[k]))
                obj.location = (x, y, terrain_z(x, y) + s * 1.0625 * 0.43)
                obj.scale = (s, 1.0, s)
                obj.visible_shadow = False

    # Atmospheric mist plane + rolling forested hills + craggy alpine mountains
    haze = drawn("dust")
    haze.surface_render_method = "BLENDED"
    for hx, hy, w, h in ((0, 128, 320, 26), (-45, 146, 220, 28), (55, 148, 220, 28)):
        mist = c.card("horizon_haze", w, h, haze, location=(hx, hy, FLOOR + h * 0.35))
        mist.visible_shadow = False

    hills = c.card("hills", 280, 38, drawn("hills"), location=(0, 134, FLOOR + 12))
    hills.visible_shadow = False
    mountains = c.card("mountains", 360, 68, drawn("mountains"), location=(0, 174, FLOOR + 23))
    mountains.visible_shadow = False

    # Soldier sprite palette (3 strides x 4 expressions + tall war banner carriers + directional bearers)
    soldier_mats = [[drawn(f"soldier_{step}_v{var}") for var in range(4)] for step in range(3)]
    banner_mats = [drawn(f"banner_soldier_{var}") for var in range(2)]
    bearer_l_mats = [drawn(f"bearer_l_{var}") for var in range(2)]
    bearer_r_mats = [drawn(f"bearer_r_{var}") for var in range(2)]
    soldier_mesh = _card_mesh("soldier_card", 1.06, 1.72)
    banner_mesh = _card_mesh("banner_card", 1.325, 2.71)

    marching = []

    def spawn_soldier(x, y, role="marcher"):
        var = rng.randrange(4)
        phase = rng.random() * 2.0
        # Raise cards 10cm so bent L-boots stand cleanly ABOVE the -8.90 dirt road surface
        base_z = FLOOR + (1.315 if role == "banner" else 0.82)
        mesh_src = banner_mesh if role == "banner" else soldier_mesh
        obj = c.link(bpy.data.objects.new("soldier", mesh_src.copy()))
        obj.data.materials.append(banner_mats[var % 2] if role == "banner" else soldier_mats[0][var])
        obj.location = (x, y, base_z)
        obj.visible_shadow = False
        marching.append((obj, x, y, var, phase, role, base_z))

    # Main undulating columns advancing along road_x(y), plus flank guards behind the rear bearers
    centre = road_x(HEAD_Y)
    for dx in (-2.08, 2.08):
        spawn_soldier(centre + dx, HEAD_Y + 2.25, role="marcher")

    for rank in range(26):
        ry = HEAD_Y + 3.1 + rank * 1.55
        rx = road_x(ry)
        files = 5 if rank < 18 else 4
        for f in range(files):
            fx = rx + (f - (files - 1) / 2) * 0.78 + rng.uniform(-0.1, 0.1)
            fy = ry + rng.uniform(-0.22, 0.22)
            # Clear spot directly behind commander's raised left sword tip so hilt fist reads sharply
            if rank == 0 and f <= 1:
                fx -= 0.35
                fy += 0.35
            is_banner = (rank == 2 and f in (0, files - 1)) or (rank in (6, 11, 16, 21) and f == files - 1)
            if is_banner and rank == 2:
                fx += -0.26 if f == 0 else 0.26
            spawn_soldier(fx, fy, role="banner" if is_banner else "marcher")

    # Ornate carried palanquin / litter with 4 synchronized pole-gripping bearers & ribbed imperial parasol
    red = c.material("litter_red", "b2261e", rough=0.55)
    gold = c.material("litter_gold", "e4b438", rough=0.38)
    wood_dark = c.material("litter_pole", "4a2e1a", rough=0.7)
    ink_dark = c.flat_material("parasol_rib", "181214")
    litter = c.empty("litter", (centre, HEAD_Y, FLOOR))

    # Ground contact shadow cleanly under the litter body (none hovering under poles)
    sh_mat = drawn("shadow")
    sh_mat.surface_render_method = "BLENDED"
    deck_shadow = c.card("litter_shadow", 2.35, 1.65, sh_mat, location=(centre, HEAD_Y, FLOOR + 0.025))
    deck_shadow.rotation_euler = (math.pi / 2, 0, 0)
    deck_shadow.visible_shadow = False

    # Crimson velvet palanquin carpet raised cleanly inside gold outer trim
    deck_trim = c.box("litter_trim", (1.98, 1.26, 0.14), (0, 0, 1.16), gold, litter, bevel=0.015)
    deck_top = c.box("litter_deck", (1.82, 1.10, 0.10), (0, 0, 1.22), red, litter, bevel=0.01)
    deck_trim.visible_shadow = deck_top.visible_shadow = False
    # Two continuous sturdy carrying poles emerging cleanly from under corners straight into all 4 bearers' fists
    for px in (-0.86, 0.86):
        pole = c.cylinder(f"litter_pole_{px}", 0.044, 3.24, (px, 0.0, 0.84), wood_dark, litter,
                          rotation=(math.pi / 2, 0, 0), segments=12)
        pole.visible_shadow = False
        for cap_y in (-1.62, 1.62):
            cap = c.cylinder("pole_tip", 0.050, 0.075, (px, cap_y, 0.84), gold, litter,
                             rotation=(math.pi / 2, 0, 0), segments=12)
            cap.visible_shadow = False
    # Railing around left, right & back sides (front kept open so commander stays cleanly centered)
    for rx in (-0.86, 0.86):
        c.box("rail_side_top", (0.06, 1.08, 0.06), (rx, 0.0, 1.56), red, litter).visible_shadow = False
        for ry in (-0.50, -0.17, 0.17, 0.50):
            c.box("rail_baluster", (0.045, 0.045, 0.28), (rx, ry, 1.41),
                  gold if abs(ry) > 0.4 else red, litter).visible_shadow = False
    c.box("rail_back_top", (1.76, 0.06, 0.06), (0, 0.52, 1.56), red, litter).visible_shadow = False
    for rx in (-0.55, -0.18, 0.18, 0.55):
        c.box("rail_back_bal", (0.045, 0.045, 0.28), (rx, 0.52, 1.41), red, litter).visible_shadow = False

    # 4 dedicated Litter Bearers placed OUTSIDE the poles (x=±1.205 -> inner hand dx=±0.345 lands cleanly on px=±0.86)
    bearers = []
    bearer_defs = (
        (-1.205, -1.36, "left"),
        (1.205, -1.36, "right"),
        (-1.205, 1.24, "left"),
        (1.205, 1.24, "right"),
    )
    for bx, by, side in bearer_defs:
        b_mesh = _card_mesh("bearer_card", 1.04, 1.66)
        b_mesh.materials.append((bearer_l_mats if side == "left" else bearer_r_mats)[0])
        b_obj = c.link(bpy.data.objects.new("bearer", b_mesh), litter)
        b_obj.location = (bx, by, 0.80)
        b_obj.visible_shadow = False
        b_shadow = c.card("bearer_shadow", 0.68, 0.36, sh_mat, litter, (bx, by, 0.03))
        b_shadow.rotation_euler = (math.pi / 2, 0, 0)
        b_shadow.visible_shadow = False
        bearers.append((b_obj, side))

    # Horned Armored Commander standing tall on the crimson carpet
    lord = c.card("commander", 1.85, 2.38, drawn("commander"), litter, (0, 0.02, 2.26))
    lord.visible_shadow = False

    # Imperial parasol dome pitched back (-14 deg) with prominent dark underside ribs & deeply scalloped gold/crimson rim
    olive = c.material("parasol_under", "968846", rough=0.72)
    parasol = c.empty("parasol_pivot", (0.08, 0.14, 4.42), litter)
    c.cylinder("parasol_pole", 0.042, 3.26, (0.82, 0.24, 2.86), wood_dark, litter, segments=10).visible_shadow = False

    def build_canopy_dome():
        parasol.rotation_euler = (math.radians(-14), 0, 0)
        n_ang, n_rings = 48, 6
        top_v, top_f = [], []
        under_v, under_f = [], []
        radii = [0.0, 0.34, 0.72, 1.08, 1.38, 1.62]
        heights = [0.54, 0.49, 0.38, 0.24, 0.09, -0.04]
        for j, (rad, hz) in enumerate(zip(radii, heights)):
            scallop = 0.085 if j == n_rings - 1 else (0.035 if j == n_rings - 2 else 0.0)
            for i in range(n_ang):
                a = i * math.tau / n_ang
                r_eff = rad * (1.0 + scallop * math.cos(12 * a))
                px, py = r_eff * math.cos(a), r_eff * math.sin(a)
                top_v.append((px, py, hz))
                under_v.append((px, py, hz - 0.032))
        for j in range(n_rings - 1):
            for i in range(n_ang):
                ni = (i + 1) % n_ang
                a, b = j * n_ang + i, j * n_ang + ni
                c0, d = (j + 1) * n_ang + ni, (j + 1) * n_ang + i
                top_f.append((a, b, c0, d))
                under_f.append((a, d, c0, b))
        c.mesh_object("parasol_dome", top_v, top_f, red, parasol).visible_shadow = False
        c.mesh_object("parasol_under", under_v, under_f, olive, parasol).visible_shadow = False
        rim_pts = [(1.63 * (1.0 + 0.085 * math.cos(12 * (i * math.tau / 72))) * math.cos(i * math.tau / 72),
                    1.63 * (1.0 + 0.085 * math.cos(12 * (i * math.tau / 72))) * math.sin(i * math.tau / 72),
                    -0.045) for i in range(73)]
        c.tube("parasol_gold_rim", rim_pts, 0.042, gold, parasol).visible_shadow = False
        c.tube("parasol_red_skirt", [(x, y, z - 0.05) for x, y, z in rim_pts], 0.026, red, parasol).visible_shadow = False
        for i in range(12):
            a = i * math.tau / 12
            r_outer = 1.60 * (1.0 + 0.085 * math.cos(12 * a))
            rib_radii = [0.10, 0.68, 1.18, r_outer]
            rib_zs = [0.44, 0.30, 0.14, -0.06]
            pts = [(rr * math.cos(a), rr * math.sin(a), rz) for rr, rz in zip(rib_radii, rib_zs)]
            c.tube(f"parasol_rib_{i}", pts, 0.022, ink_dark, parasol).visible_shadow = False
        c.cylinder("parasol_hub", 0.10, 0.08, (0, 0, 0.45), gold, parasol, segments=16).visible_shadow = False
        c.cylinder("parasol_top_finial", 0.065, 0.16, (0, 0, 0.56), gold, parasol,
                   radius2=0.015, segments=12).visible_shadow = False
        for i in range(12):
            a = i * math.tau / 12
            r_t = 1.56 * (1.0 + 0.085 * math.cos(12 * a))
            tx, ty = r_t * math.cos(a), r_t * math.sin(a)
            c.box("tassel_bead", (0.042, 0.042, 0.042), (tx, ty, -0.10), gold, parasol).visible_shadow = False
            c.cylinder("tassel", 0.026, 0.16, (tx, ty, -0.20), red, parasol,
                       radius2=0.040, segments=8).visible_shadow = False

    build_canopy_dome()

    # Restrained sunlit column dust staying strictly around mid-to-rear marching soldiers (never empty road corners)
    puff = drawn("dust")
    puff.surface_render_method = "BLENDED"
    dust_mesh = _card_mesh("dust_card", 1.0, 1.0)
    dust_mesh.materials.append(puff)
    for _ in range(36):
        y = rng.uniform(HEAD_Y + 18.0, HEAD_Y + 42.0)
        s = rng.uniform(1.8, 3.5)
        d = c.link(bpy.data.objects.new("dust", dust_mesh))
        d.location = (road_x(y) + rng.choice((-1, 1)) * rng.uniform(1.3, 3.8), y,
                      FLOOR + s * 0.28)
        d.scale = (s, 1.0, s * 0.65)
        d.visible_shadow = False

    def animate(t):
        step = -0.55 * t
        for obj, x, y, var, phase, role, base_z in marching:
            beat = t * 3.1 + phase
            stride = int(beat * 1.5) % 3
            new_y = y + step
            # Keep columns following the winding valley curve cleanly as they march
            obj.location.x = x + (road_x(new_y) - road_x(y))
            obj.location.y = new_y
            obj.location.z = base_z + 0.065 * abs(math.sin(beat * math.pi))
            if role == "banner":
                obj.data.materials[0] = banner_mats[stride % 2]
            else:
                obj.data.materials[0] = soldier_mats[stride][var]

        ly = HEAD_Y + step
        lx = road_x(ly)
        litter.location.x = lx
        litter.location.y = ly
        bounce = 0.045 * abs(math.sin(t * 3.1 * math.pi))
        litter.location.z = FLOOR + bounce
        deck_shadow.location.x = lx
        deck_shadow.location.y = ly
        for idx, (b_obj, side) in enumerate(bearers):
            step_b = (int(t * 3.1 + (0.5 if idx % 2 else 0.0))) % 2
            b_obj.data.materials[0] = (bearer_l_mats if side == "left" else bearer_r_mats)[step_b]
            b_obj.location.z = 0.80 - bounce * 0.35

    return animate
