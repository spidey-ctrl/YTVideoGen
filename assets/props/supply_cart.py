"""Rustic medieval wooden Supply Cart prop asset for the Fort Courtyard.

Exports:
    build_supply_cart(name="SupplyCart", collection=None) -> bpy.types.Object

Preview CLI:
    blender -b --python assets/props/supply_cart.py -- --preview out/look_test/previews/supply_cart.png
"""

from __future__ import annotations

import argparse
import math
import random
import sys
import time
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector


def _ensure_collection(name: str, parent: bpy.types.Collection | None = None) -> bpy.types.Collection:
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        target_parent = parent if parent is not None else bpy.context.scene.collection
        target_parent.children.link(col)
    return col


def _link_obj(obj: bpy.types.Object, collection: bpy.types.Collection) -> None:
    if obj.name not in collection.objects:
        collection.objects.link(obj)


def _add_beveled_box(
    bm: bmesh.types.BMesh,
    center: tuple[float, float, float],
    size: tuple[float, float, float],
    bevel: float = 0.006,
    rot_euler: tuple[float, float, float] = (0.0, 0.0, 0.0),
    mat_index: int = 0,
    tint_layer=None,
    tint_val: float = 0.5,
) -> None:
    """Create a beveled box inside ``bm`` with optional face tint & material index."""
    sx, sy, sz = size
    m_rot = Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    m_loc = Matrix.Translation(Vector(center))
    xform = m_loc @ m_rot

    res = bmesh.ops.create_cube(bm, size=1.0)
    verts = res["verts"]
    for v in verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz

    edges_set = set()
    faces_set = set()
    for v in verts:
        for e in v.link_edges:
            edges_set.add(e)
        for f in v.link_faces:
            faces_set.add(f)

    if bevel > 0.0:
        b_res = bmesh.ops.bevel(
            bm,
            geom=list(edges_set),
            offset=min(bevel, min(sx, sy, sz) * 0.25),
            offset_type="OFFSET",
            segments=1,
            profile=0.5,
            affect="EDGES",
        )
        for f in b_res.get("faces", []):
            faces_set.add(f)
        for v in b_res.get("verts", []):
            for f in v.link_faces:
                faces_set.add(f)

    # Collect all vertices connected to these faces after bevel and transform
    all_verts = set()
    for f in list(faces_set):
        if f.is_valid:
            f.material_index = mat_index
            f.smooth = False
            if tint_layer is not None:
                f[tint_layer] = tint_val
            for v in f.verts:
                all_verts.add(v)
    for v in all_verts:
        v.co = xform @ v.co


def _add_cylinder_part(
    bm: bmesh.types.BMesh,
    center: tuple[float, float, float],
    radius1: float,
    radius2: float,
    depth: float,
    segments: int = 18,
    rot_euler: tuple[float, float, float] = (0.0, 0.0, 0.0),
    mat_index: int = 0,
    tint_layer=None,
    tint_val: float = 0.5,
    smooth: bool = True,
) -> None:
    """Create a capped cylinder inside ``bm`` with transform and material assignment."""
    m_rot = Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    xform = Matrix.Translation(Vector(center)) @ m_rot
    res = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=radius1,
        radius2=radius2,
        depth=depth,
    )
    verts = res["verts"]
    faces = set()
    for v in verts:
        v.co = xform @ v.co
        for f in v.link_faces:
            faces.add(f)
    for f in faces:
        f.material_index = mat_index
        f.smooth = smooth
        if tint_layer is not None:
            f[tint_layer] = tint_val


def _add_ring_band(
    bm: bmesh.types.BMesh,
    center: tuple[float, float, float],
    r_inner: float,
    r_outer: float,
    width: float,
    segments: int = 32,
    axis: str = "X",
    mat_index: int = 0,
    tint_layer=None,
    tint_val: float = 0.5,
) -> None:
    """Build a beveled hollow ring (wheel rim / iron tire / barrel hoop)."""
    rot = (0.0, math.pi * 0.5, 0.0) if axis == "X" else (0.0, 0.0, 0.0)
    m_rot = Euler(rot, "XYZ").to_matrix().to_4x4()
    xform = Matrix.Translation(Vector(center)) @ m_rot

    hw = width * 0.5
    ring_verts_in_top = []
    ring_verts_in_bot = []
    ring_verts_out_top = []
    ring_verts_out_bot = []

    for i in range(segments):
        ang = (2.0 * math.pi * i) / segments
        ca, sa = math.cos(ang), math.sin(ang)
        v_it = bm.verts.new(xform @ Vector((r_inner * ca, r_inner * sa, hw)))
        v_ib = bm.verts.new(xform @ Vector((r_inner * ca, r_inner * sa, -hw)))
        v_ot = bm.verts.new(xform @ Vector((r_outer * ca, r_outer * sa, hw)))
        v_ob = bm.verts.new(xform @ Vector((r_outer * ca, r_outer * sa, -hw)))
        ring_verts_in_top.append(v_it)
        ring_verts_in_bot.append(v_ib)
        ring_verts_out_top.append(v_ot)
        ring_verts_out_bot.append(v_ob)

    new_faces = []
    for i in range(segments):
        j = (i + 1) % segments
        # Outer surface
        f1 = bm.faces.new((ring_verts_out_bot[i], ring_verts_out_bot[j], ring_verts_out_top[j], ring_verts_out_top[i]))
        # Inner surface
        f2 = bm.faces.new((ring_verts_in_top[i], ring_verts_in_top[j], ring_verts_in_bot[j], ring_verts_in_bot[i]))
        # Side caps
        f3 = bm.faces.new((ring_verts_in_top[i], ring_verts_out_top[i], ring_verts_out_top[j], ring_verts_in_top[j]))
        f4 = bm.faces.new((ring_verts_out_bot[i], ring_verts_in_bot[i], ring_verts_in_bot[j], ring_verts_out_bot[j]))
        new_faces.extend((f1, f2, f3, f4))

    for f in new_faces:
        f.material_index = mat_index
        f.smooth = True
        if tint_layer is not None:
            f[tint_layer] = tint_val


def _make_wood_material(name: str, base_rgb: tuple[float, float, float], dark_rgb: tuple[float, float, float]) -> bpy.types.Material:
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name)
    if not mat.use_nodes:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.74
    bsdf.inputs["Specular IOR Level"].default_value = 0.28

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (12.0, 2.2, 12.0)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 7.5
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.65

    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "plank_tint"

    # Combine plank tint and wood grain noise
    grain_mix = nt.nodes.new("ShaderNodeMix")
    grain_mix.data_type = "FLOAT"
    grain_mix.inputs["Factor"].default_value = 0.45

    col_ramp = nt.nodes.new("ShaderNodeValToRGB")
    col_ramp.color_ramp.elements[0].position = 0.15
    col_ramp.color_ramp.elements[0].color = (*dark_rgb, 1.0)
    col_ramp.color_ramp.elements[1].position = 0.85
    col_ramp.color_ramp.elements[1].color = (*base_rgb, 1.0)

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.16

    ao_mix = nt.nodes.new("ShaderNodeMix")
    ao_mix.data_type = "RGBA"
    ao_mix.blend_type = "MULTIPLY"
    ao_mix.inputs["Factor"].default_value = 0.45

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.10
    bump.inputs["Distance"].default_value = 0.008

    nt.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(attr.outputs["Factor"], grain_mix.inputs["A"])
    nt.links.new(noise.outputs["Fac"], grain_mix.inputs["B"])
    nt.links.new(grain_mix.outputs["Result"], col_ramp.inputs["Fac"])

    nt.links.new(col_ramp.outputs["Color"], ao_mix.inputs["A"])
    nt.links.new(ao.outputs["Color"], ao_mix.inputs["B"])
    nt.links.new(ao_mix.outputs["Result"], bsdf.inputs["Base Color"])

    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _make_iron_material(name: str = "CartWroughtIron") -> bpy.types.Material:
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name)
    if not mat.use_nodes:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.095, 0.100, 0.112, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.76

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 5.0

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.38, 0.38, 0.38, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.62, 0.62, 0.62, 1.0)

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.004

    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_supply_cart(name: str = "SupplyCart", collection: bpy.types.Collection | None = None) -> bpy.types.Object:
    """Build the rustic medieval wooden Supply Cart with spoked wheels, shafts & cargo.

    Origin is at ``z = 0.0`` centered between both wheels; local ``+Y`` is forward.
    """
    col = collection if collection is not None else _ensure_collection("Props")
    rng = random.Random(409)

    root = bpy.data.objects.new(name, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 0.3
    _link_obj(root, col)

    mat_oak = _make_wood_material(
        "CartOakWood",
        base_rgb=(0.305, 0.198, 0.112),
        dark_rgb=(0.155, 0.095, 0.052),
    )
    mat_crate = _make_wood_material(
        "CartCratePine",
        base_rgb=(0.415, 0.290, 0.160),
        dark_rgb=(0.245, 0.165, 0.085),
    )
    mat_iron = _make_iron_material("CartWroughtIron")

    bm = bmesh.new()
    tint_layer = bm.faces.layers.float.new("plank_tint")

    def rtint(lo: float = 0.25, hi: float = 0.85) -> float:
        return rng.uniform(lo, hi)

    wheel_r = 0.42
    wheel_x = 0.54
    axle_z = wheel_r

    # 1) Axle beam & chassis stringers
    _add_beveled_box(bm, (0.0, 0.0, axle_z), (wheel_x * 2.0 + 0.16, 0.085, 0.085), 0.007, mat_index=0, tint_layer=tint_layer, tint_val=0.35)
    for sx in (-0.36, 0.36):
        _add_beveled_box(bm, (sx, 0.05, axle_z + 0.06), (0.072, 1.56, 0.065), 0.006, mat_index=0, tint_layer=tint_layer, tint_val=rtint())

    # 2) Two spoked wooden wheels with iron tires & rivets
    for side_sign in (-1.0, 1.0):
        wx = side_sign * wheel_x
        # Outer dark iron tire rim
        _add_ring_band(bm, (wx, 0.0, axle_z), r_inner=0.395, r_outer=wheel_r, width=0.068, segments=32, axis="X", mat_index=2, tint_layer=tint_layer, tint_val=0.5)
        # Wooden felloe rim
        _add_ring_band(bm, (wx, 0.0, axle_z), r_inner=0.342, r_outer=0.396, width=0.060, segments=32, axis="X", mat_index=0, tint_layer=tint_layer, tint_val=rtint(0.4, 0.7))
        # Turned wooden hub + outer iron hub collar + protruding axle cap
        _add_cylinder_part(bm, (wx, 0.0, axle_z), 0.095, 0.095, 0.16, segments=16, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=0, tint_layer=tint_layer, tint_val=0.38)
        _add_cylinder_part(bm, (wx + side_sign * 0.075, 0.0, axle_z), 0.072, 0.066, 0.04, segments=16, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=2, tint_layer=tint_layer, tint_val=0.5)
        _add_cylinder_part(bm, (wx + side_sign * 0.115, 0.0, axle_z), 0.036, 0.032, 0.055, segments=12, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=2, tint_layer=tint_layer, tint_val=0.5)

        # 10 radial spokes + rim bolts
        n_spokes = 10
        for i in range(n_spokes):
            ang = (2.0 * math.pi * i) / n_spokes
            mid_r = 0.215
            sy = mid_r * math.cos(ang)
            sz = axle_z + mid_r * math.sin(ang)
            _add_beveled_box(
                bm,
                (wx, sy, sz),
                (0.028, 0.27, 0.034),
                bevel=0.004,
                rot_euler=(ang, 0.0, 0.0),
                mat_index=0,
                tint_layer=tint_layer,
                tint_val=rtint(0.35, 0.75),
            )
            # Rivet bolt on iron tire
            by = 0.418 * math.cos(ang + 0.15)
            bz = axle_z + 0.418 * math.sin(ang + 0.15)
            _add_beveled_box(bm, (wx, by, bz), (0.022, 0.014, 0.014), bevel=0.002, rot_euler=(ang + 0.15, 0.0, 0.0), mat_index=2, tint_layer=tint_layer, tint_val=0.5)

    # 3) Beveled oak plank bed (7 longitudinal planks + front/rear end beams)
    bed_z = axle_z + 0.115
    n_planks = 7
    bed_w = 0.88
    plank_w = (bed_w / n_planks) - 0.006
    for i in range(n_planks):
        px = -bed_w * 0.5 + (i + 0.5) * (bed_w / n_planks)
        _add_beveled_box(
            bm,
            (px, 0.0, bed_z),
            (plank_w, 1.48, 0.036),
            bevel=0.005,
            mat_index=0,
            tint_layer=tint_layer,
            tint_val=rtint(0.2, 0.88),
        )
    for ey in (-0.74, 0.74):
        _add_beveled_box(bm, (0.0, ey, bed_z), (bed_w + 0.04, 0.06, 0.048), 0.006, mat_index=0, tint_layer=tint_layer, tint_val=0.35)

    # 4) Front pull shafts (sloping gently forward-down) & rear resting props
    shaft_pitch = -0.17  # slopes gently down toward front (+Y)
    for sx in (-0.36, 0.36):
        _add_beveled_box(
            bm,
            (sx, 1.16, bed_z - 0.11),
            (0.056, 0.98, 0.052),
            bevel=0.006,
            rot_euler=(shaft_pitch, 0.0, 0.0),
            mat_index=0,
            tint_layer=tint_layer,
            tint_val=rtint(0.35, 0.65),
        )
    # Front crossbar connecting pull shafts
    _add_beveled_box(bm, (0.0, 1.48, bed_z - 0.16), (0.80, 0.045, 0.045), 0.005, mat_index=0, tint_layer=tint_layer, tint_val=0.45)
    # Short rear support prop legs (resting near ground so cart sits level when parked)
    for sx in (-0.36, 0.36):
        _add_beveled_box(bm, (sx, -0.66, (bed_z - 0.02) * 0.5), (0.05, 0.05, bed_z - 0.02), 0.005, mat_index=0, tint_layer=tint_layer, tint_val=0.32)
        _add_beveled_box(bm, (sx, -0.66, 0.03), (0.062, 0.062, 0.04), 0.003, mat_index=2, tint_layer=tint_layer, tint_val=0.5)

    # 5) Open timber side rails, posts, iron corner brackets & upper canopy frame (f5_046/f5_050 look)
    post_h = 0.68
    post_zc = bed_z + post_h * 0.5 + 0.015
    for sx in (-0.43, 0.43):
        for py in (-0.70, 0.0, 0.70):
            _add_beveled_box(bm, (sx, py, post_zc), (0.052, 0.052, post_h), 0.005, mat_index=0, tint_layer=tint_layer, tint_val=rtint(0.3, 0.7))
        # Side horizontal rails (lower, middle, top)
        for rz in (bed_z + 0.22, bed_z + 0.44, bed_z + post_h - 0.02):
            _add_beveled_box(bm, (sx, 0.0, rz), (0.042, 1.46, 0.052), 0.005, mat_index=0, tint_layer=tint_layer, tint_val=rtint(0.28, 0.8))
        # Iron corner brackets on corner posts
        for py in (-0.70, 0.70):
            _add_beveled_box(bm, (sx, py, bed_z + 0.06), (0.064, 0.064, 0.055), 0.003, mat_index=2, tint_layer=tint_layer, tint_val=0.5)

    # Rear & front upper crossbeams + pitched slatted canopy rack on top
    for py in (-0.70, 0.70):
        _add_beveled_box(bm, (0.0, py, bed_z + 0.22), (0.86, 0.042, 0.052), 0.005, mat_index=0, tint_layer=tint_layer, tint_val=0.4)
        _add_beveled_box(bm, (0.0, py, bed_z + post_h - 0.02), (0.90, 0.052, 0.055), 0.005, mat_index=0, tint_layer=tint_layer, tint_val=0.45)
    # Upper cargo shelf planks at top rear half (visible in f5_046.png / f5_050.png)
    for i in range(4):
        px = -0.32 + i * 0.215
        _add_beveled_box(bm, (px, -0.22, bed_z + post_h + 0.02), (0.19, 0.94, 0.026), 0.004, mat_index=1, tint_layer=tint_layer, tint_val=rtint(0.35, 0.85))

    # 6) Cargo inside bed: Wooden supply crate + Coopered barrel
    # Crate (rear-left)
    cz = bed_z + 0.02 + 0.19
    cx, cy = -0.15, -0.30
    _add_beveled_box(bm, (cx, cy, cz), (0.44, 0.44, 0.36), 0.007, rot_euler=(0.0, 0.0, 0.08), mat_index=1, tint_layer=tint_layer, tint_val=0.65)
    # Crate corner framing battens & lid planks
    for bx in (-0.20, 0.20):
        for by in (-0.20, 0.20):
            lx = cx + bx * math.cos(0.08) - by * math.sin(0.08)
            ly = cy + bx * math.sin(0.08) + by * math.cos(0.08)
            _add_beveled_box(bm, (lx, ly, cz), (0.05, 0.05, 0.37), 0.004, rot_euler=(0.0, 0.0, 0.08), mat_index=0, tint_layer=tint_layer, tint_val=0.42)
    _add_beveled_box(bm, (cx, cy, cz + 0.19), (0.46, 0.46, 0.03), 0.004, rot_euler=(0.0, 0.0, 0.08), mat_index=1, tint_layer=tint_layer, tint_val=0.75)

    # Coopered wooden barrel (front-right)
    bx_pos, by_pos = 0.14, 0.26
    bz_base = bed_z + 0.018
    # Bulged barrel body built from 3 stacked frustums
    _add_cylinder_part(bm, (bx_pos, by_pos, bz_base + 0.09), 0.17, 0.21, 0.18, segments=16, mat_index=1, tint_layer=tint_layer, tint_val=0.52)
    _add_cylinder_part(bm, (bx_pos, by_pos, bz_base + 0.26), 0.21, 0.21, 0.16, segments=16, mat_index=1, tint_layer=tint_layer, tint_val=0.55)
    _add_cylinder_part(bm, (bx_pos, by_pos, bz_base + 0.43), 0.21, 0.17, 0.18, segments=16, mat_index=1, tint_layer=tint_layer, tint_val=0.48)
    # 3 dark iron barrel hoops
    for hz, hr in ((bz_base + 0.06, 0.182), (bz_base + 0.26, 0.215), (bz_base + 0.46, 0.182)):
        _add_ring_band(bm, (bx_pos, by_pos, hz), r_inner=hr - 0.008, r_outer=hr + 0.005, width=0.028, segments=20, axis="Z", mat_index=2, tint_layer=tint_layer, tint_val=0.5)

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(f"{name}_Body", mesh)
    obj.data.materials.append(mat_oak)
    obj.data.materials.append(mat_crate)
    obj.data.materials.append(mat_iron)
    _link_obj(obj, col)
    obj.parent = root

    return root


def _setup_preview_scene(out_path: Path) -> None:
    """Build a crisp standalone preview render of the Supply Cart."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100
    scene.eevee.taa_render_samples = 16
    scene.view_settings.view_transform = "AgX"
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(out_path)

    # Clean sky background
    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    if not world.use_nodes:
        world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out_w = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.38, 0.62, 0.92, 1.0)
    bg.inputs["Strength"].default_value = 0.95
    nt.links.new(bg.outputs["Background"], out_w.inputs["Surface"])

    # Ground disc
    bpy.ops.mesh.primitive_plane_add(size=14.0, location=(0.0, 0.0, 0.0))
    ground = bpy.context.active_object
    gmat = bpy.data.materials.new("PreviewGround")
    if not gmat.use_nodes:
        gmat.use_nodes = True
    gmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.28, 0.22, 0.15, 1.0)
    gmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    ground.data.materials.append(gmat)

    cart = build_supply_cart("SupplyCart", scene.collection)
    cart.rotation_euler = (0.0, 0.0, math.radians(18.0))

    # Key Sun + Soft Sky Fill
    sun_data = bpy.data.lights.new("Sun", type="SUN")
    sun_data.energy = 3.6
    sun_data.color = (1.0, 0.95, 0.86)
    sun_data.angle = math.radians(2.5)
    sun_obj = bpy.data.objects.new("Sun", sun_data)
    sun_obj.rotation_euler = (math.radians(42.0), math.radians(18.0), math.radians(-35.0))
    scene.collection.objects.link(sun_obj)

    fill_data = bpy.data.lights.new("SkyFill", type="AREA")
    fill_data.energy = 80.0
    fill_data.size = 4.0
    fill_data.color = (0.65, 0.82, 1.0)
    fill_obj = bpy.data.objects.new("SkyFill", fill_data)
    fill_obj.location = (-2.2, -2.8, 2.5)
    direction = Vector((0.0, 0.2, 0.6)) - fill_obj.location
    fill_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(fill_obj)

    # 3/4 Preview Camera framing the entire cart
    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 45.0
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    cam_obj.location = (2.15, -2.55, 1.45)
    look_dir = Vector((0.0, 0.22, 0.62)) - cam_obj.location
    cam_obj.rotation_euler = look_dir.to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    t0 = time.perf_counter()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.render.render(write_still=True)
    dt = time.perf_counter() - t0
    print(f"SupplyCart preview rendered to {out_path} in {dt:.3f}s")


def main() -> int:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Build or preview SupplyCart asset")
    parser.add_argument("--preview", type=Path, help="Output PNG path for standalone preview")
    args = parser.parse_args(argv)
    if args.preview:
        _setup_preview_scene(args.preview.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
