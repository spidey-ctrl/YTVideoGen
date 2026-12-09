"""Fort Courtyard Set asset (beveled stone fortress, arch, watchtower, banners, grass, hills, sunbeam).

Exports:
    build_fort_courtyard(collection=None) -> bpy.types.Object
    animate_courtyard(set_rig, frame) -> None

Preview CLI:
    blender -b --python assets/sets/fort_courtyard.py -- --preview out/look_test/previews/fort_courtyard.png
"""

from __future__ import annotations

import argparse
import math
import random
import subprocess
import sys
import time
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

REPO_ROOT = Path(__file__).resolve().parents[2]
FORT_TEX_DIR = Path(__file__).resolve().parent / "fort_tex"
FORT_TEXTURES_SCRIPT = Path(__file__).resolve().parent / "fort_textures.py"

# Must stay synchronized with assets/sets/fort_textures.py
GROUND_MIN_X = -10.0
GROUND_MAX_X = 10.0
GROUND_MIN_Y = -6.0
GROUND_MAX_Y = 14.0

# Exact coordinate_contract constants from shorts/look_test/shots.json
ARCH_CENTER = Vector((-2.35, 4.35, 0.0))
WALL_CORNER = Vector((0.15, 3.85, 0.0))
RIGHT_WING_END = Vector((6.80, 2.10, 0.0))


def _ensure_textures_exist() -> dict[str, Path]:
    """Ensure banner_tiger.png and ground_mask.png exist, invoking system python if missing."""
    banner = FORT_TEX_DIR / "banner_tiger.png"
    gmask = FORT_TEX_DIR / "ground_mask.png"
    if not banner.exists() or not gmask.exists():
        subprocess.run(["python", str(FORT_TEXTURES_SCRIPT)], check=True)
    return {"banner_tiger": banner, "ground_mask": gmask}


def _ensure_collection(name: str, parent: bpy.types.Collection | None = None) -> bpy.types.Collection:
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        target = parent if parent is not None else bpy.context.scene.collection
        target.children.link(col)
    return col


def _link_obj(obj: bpy.types.Object, collection: bpy.types.Collection) -> None:
    if obj.name not in collection.objects:
        collection.objects.link(obj)


def _add_beveled_block(
    bm: bmesh.types.BMesh,
    center: tuple[float, float, float],
    size: tuple[float, float, float],
    bevel: float = 0.015,
    rot_euler: tuple[float, float, float] = (0.0, 0.0, 0.0),
    mat_index: int = 0,
    tint_layer=None,
    tint_val: float = 0.5,
    smooth: bool = False,
) -> None:
    """Create one beveled block inside ``bm`` with per-block ``brick_tint``."""
    sx, sy, sz = size
    if sx <= 0.01 or sy <= 0.01 or sz <= 0.01:
        return
    m_rot = Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    xform = Matrix.Translation(Vector(center)) @ m_rot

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
        eff_bev = min(bevel, min(sx, sy, sz) * 0.24)
        b_res = bmesh.ops.bevel(
            bm,
            geom=list(edges_set),
            offset=eff_bev,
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

    all_verts = set()
    for f in list(faces_set):
        if f.is_valid:
            f.material_index = mat_index
            f.smooth = smooth
            if tint_layer is not None:
                f[tint_layer] = tint_val
            for v in f.verts:
                all_verts.add(v)
    for v in all_verts:
        v.co = xform @ v.co


def _add_wedge_voussoir(
    bm: bmesh.types.BMesh,
    cx: float,
    y_center: float,
    cz: float,
    r_in: float,
    r_out: float,
    depth_y: float,
    a0: float,
    a1: float,
    bevel: float = 0.012,
    mat_index: int = 0,
    tint_layer=None,
    tint_val: float = 0.72,
) -> None:
    """Create a radial beveled stone arch voussoir wedge in the XZ plane."""
    hy = depth_y * 0.5
    p_in0 = (cx + r_in * math.cos(a0), cz + r_in * math.sin(a0))
    p_in1 = (cx + r_in * math.cos(a1), cz + r_in * math.sin(a1))
    p_out1 = (cx + r_out * math.cos(a1), cz + r_out * math.sin(a1))
    p_out0 = (cx + r_out * math.cos(a0), cz + r_out * math.sin(a0))

    front_v = [bm.verts.new((px, y_center - hy, pz)) for (px, pz) in (p_in0, p_in1, p_out1, p_out0)]
    back_v = [bm.verts.new((px, y_center + hy, pz)) for (px, pz) in (p_in0, p_in1, p_out1, p_out0)]

    faces = [
        bm.faces.new((front_v[0], front_v[1], front_v[2], front_v[3])),
        bm.faces.new((back_v[3], back_v[2], back_v[1], back_v[0])),
    ]
    for k in range(4):
        kn = (k + 1) % 4
        faces.append(bm.faces.new((front_v[k], back_v[k], back_v[kn], front_v[kn])))

    edges_set = set()
    for f in faces:
        for e in f.edges:
            edges_set.add(e)

    b_res = bmesh.ops.bevel(
        bm,
        geom=list(edges_set),
        offset=bevel,
        offset_type="OFFSET",
        segments=1,
        profile=0.5,
        affect="EDGES",
    )
    all_faces = set(faces) | set(b_res.get("faces", []))
    for f in all_faces:
        if f.is_valid:
            f.material_index = mat_index
            f.smooth = False
            if tint_layer is not None:
                f[tint_layer] = tint_val


# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------

def _make_stone_material() -> bpy.types.Material:
    mat = bpy.data.materials.get("FortStoneWall")
    if mat is not None:
        return mat
    mat = bpy.data.materials.new("FortStoneWall")
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.84
    bsdf.inputs["Specular IOR Level"].default_value = 0.24

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "brick_tint"

    noise_macro = nt.nodes.new("ShaderNodeTexNoise")
    noise_macro.inputs["Scale"].default_value = 3.8
    noise_macro.inputs["Detail"].default_value = 6.0
    noise_macro.inputs["Roughness"].default_value = 0.62

    noise_fine = nt.nodes.new("ShaderNodeTexNoise")
    noise_fine.inputs["Scale"].default_value = 26.0
    noise_fine.inputs["Detail"].default_value = 8.0
    noise_fine.inputs["Roughness"].default_value = 0.68

    # Mix per-brick tint with stone noise for limestone variation (#a39b89 .. #c0b7a5)
    tint_mix = nt.nodes.new("ShaderNodeMix")
    tint_mix.data_type = "FLOAT"
    tint_mix.inputs["Factor"].default_value = 0.34

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.12
    ramp.color_ramp.elements[0].color = (0.335, 0.300, 0.232, 1.0)  # ~#9d9584 sRGB
    e_mid = ramp.color_ramp.elements.new(0.50)
    e_mid.color = (0.448, 0.405, 0.320, 1.0)                         # ~#b4ac9a sRGB
    ramp.color_ramp.elements[2].position = 0.88
    ramp.color_ramp.elements[2].color = (0.545, 0.495, 0.398, 1.0)  # ~#c4bba8 sRGB

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.24

    ao_ramp = nt.nodes.new("ShaderNodeValToRGB")
    ao_ramp.color_ramp.elements[0].position = 0.0
    ao_ramp.color_ramp.elements[0].color = (0.28, 0.25, 0.22, 1.0)
    ao_ramp.color_ramp.elements[1].position = 0.85
    ao_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

    ao_mix = nt.nodes.new("ShaderNodeMix")
    ao_mix.data_type = "RGBA"
    ao_mix.blend_type = "MULTIPLY"
    ao_mix.inputs["Factor"].default_value = 0.55

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.15
    bump.inputs["Distance"].default_value = 0.012

    nt.links.new(tex_coord.outputs["Object"], noise_macro.inputs["Vector"])
    nt.links.new(tex_coord.outputs["Object"], noise_fine.inputs["Vector"])
    nt.links.new(attr.outputs["Factor"], tint_mix.inputs["A"])
    nt.links.new(noise_macro.outputs["Fac"], tint_mix.inputs["B"])
    nt.links.new(tint_mix.outputs["Result"], ramp.inputs["Fac"])

    nt.links.new(ao.outputs["AO"], ao_ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], ao_mix.inputs["A"])
    nt.links.new(ao_ramp.outputs["Color"], ao_mix.inputs["B"])
    nt.links.new(ao_mix.outputs["Result"], bsdf.inputs["Base Color"])

    nt.links.new(noise_fine.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _make_simple_pbr(
    name: str,
    color: tuple[float, float, float],
    roughness: float = 0.7,
    metallic: float = 0.0,
    specular: float = 0.35,
    bump_strength: float = 0.05,
    noise_scale: float = 12.0,
) -> bpy.types.Material:
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Specular IOR Level"].default_value = specular

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 5.0

    col_ramp = nt.nodes.new("ShaderNodeValToRGB")
    col_ramp.color_ramp.elements[0].position = 0.2
    col_ramp.color_ramp.elements[0].color = (color[0] * 0.78, color[1] * 0.78, color[2] * 0.78, 1.0)
    col_ramp.color_ramp.elements[1].position = 0.85
    col_ramp.color_ramp.elements[1].color = (min(1.0, color[0] * 1.12), min(1.0, color[1] * 1.12), min(1.0, color[2] * 1.12), 1.0)

    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], col_ramp.inputs["Fac"])
    nt.links.new(col_ramp.outputs["Color"], bsdf.inputs["Base Color"])

    if bump_strength > 0.0:
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.008
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _make_banner_material(tex_path: Path) -> bpy.types.Material:
    mat = bpy.data.materials.get("FortTigerBanner")
    if mat is not None:
        return mat
    mat = bpy.data.materials.new("FortTigerBanner")
    mat.blend_method = "HASHED"
    mat.use_transparent_shadow = True

    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.76
    bsdf.inputs["Specular IOR Level"].default_value = 0.18
    bsdf.inputs["Sheen Weight"].default_value = 0.35

    tex = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(str(tex_path), check_existing=True)
    tex.image = img
    tex.extension = "CLIP"

    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _make_ground_material(mask_path: Path) -> bpy.types.Material:
    mat = bpy.data.materials.get("FortGroundTerrain")
    if mat is not None:
        return mat
    mat = bpy.data.materials.new("FortGroundTerrain")
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.90
    bsdf.inputs["Specular IOR Level"].default_value = 0.15

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")

    # Mask image (R=dirt path, G=grass soil, B=stone threshold pavers)
    mask_tex = nt.nodes.new("ShaderNodeTexImage")
    mask_img = bpy.data.images.load(str(mask_path), check_existing=True)
    mask_img.colorspace_settings.name = "Non-Color"
    mask_tex.image = mask_img
    mask_tex.extension = "EXTEND"

    sep = nt.nodes.new("ShaderNodeSeparateColor")

    # Dirt + gravel noise
    dirt_noise = nt.nodes.new("ShaderNodeTexNoise")
    dirt_noise.inputs["Scale"].default_value = 14.0
    dirt_noise.inputs["Detail"].default_value = 8.0
    dirt_noise.inputs["Roughness"].default_value = 0.72

    pebble_vor = nt.nodes.new("ShaderNodeTexVoronoi")
    pebble_vor.inputs["Scale"].default_value = 28.0

    dirt_ramp = nt.nodes.new("ShaderNodeValToRGB")
    dirt_ramp.color_ramp.elements[0].position = 0.20
    dirt_ramp.color_ramp.elements[0].color = (0.145, 0.095, 0.052, 1.0)
    dirt_ramp.color_ramp.elements[1].position = 0.85
    dirt_ramp.color_ramp.elements[1].color = (0.265, 0.175, 0.102, 1.0)  # ~#7d6346 sRGB

    # Sprinkle lighter pebbles on dirt
    pebble_ramp = nt.nodes.new("ShaderNodeValToRGB")
    pebble_ramp.color_ramp.elements[0].position = 0.0
    pebble_ramp.color_ramp.elements[0].color = (0.38, 0.33, 0.25, 1.0)
    pebble_ramp.color_ramp.elements[1].position = 0.22
    pebble_ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)

    dirt_peb_mix = nt.nodes.new("ShaderNodeMix")
    dirt_peb_mix.data_type = "RGBA"
    dirt_peb_mix.blend_type = "ADD"
    dirt_peb_mix.inputs["Factor"].default_value = 0.45

    # Mossy emerald grass soil (#4e7a22)
    grass_ramp = nt.nodes.new("ShaderNodeValToRGB")
    grass_ramp.color_ramp.elements[0].position = 0.20
    grass_ramp.color_ramp.elements[0].color = (0.048, 0.135, 0.015, 1.0)
    grass_ramp.color_ramp.elements[1].position = 0.80
    grass_ramp.color_ramp.elements[1].color = (0.095, 0.225, 0.025, 1.0)

    # Blend grass soil -> dirt path via R mask
    soil_dirt_mix = nt.nodes.new("ShaderNodeMix")
    soil_dirt_mix.data_type = "RGBA"

    # Blend stone pavers via B mask
    paver_brick = nt.nodes.new("ShaderNodeTexBrick")
    paver_brick.inputs["Scale"].default_value = 3.2
    paver_brick.inputs["Mortar Size"].default_value = 0.028
    paver_brick.inputs["Color1"].default_value = (0.35, 0.36, 0.35, 1.0)
    paver_brick.inputs["Color2"].default_value = (0.43, 0.44, 0.42, 1.0)
    paver_brick.inputs["Mortar"].default_value = (0.14, 0.14, 0.13, 1.0)

    final_col_mix = nt.nodes.new("ShaderNodeMix")
    final_col_mix.data_type = "RGBA"

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.28
    bump.inputs["Distance"].default_value = 0.018

    nt.links.new(tex_coord.outputs["UV"], mask_tex.inputs["Vector"])
    nt.links.new(mask_tex.outputs["Color"], sep.inputs["Color"])
    nt.links.new(tex_coord.outputs["Object"], dirt_noise.inputs["Vector"])
    nt.links.new(tex_coord.outputs["Object"], pebble_vor.inputs["Vector"])

    nt.links.new(dirt_noise.outputs["Fac"], dirt_ramp.inputs["Fac"])
    nt.links.new(pebble_vor.outputs["Distance"], pebble_ramp.inputs["Fac"])
    nt.links.new(dirt_ramp.outputs["Color"], dirt_peb_mix.inputs["A"])
    nt.links.new(pebble_ramp.outputs["Color"], dirt_peb_mix.inputs["B"])

    nt.links.new(dirt_noise.outputs["Fac"], grass_ramp.inputs["Fac"])

    nt.links.new(sep.outputs["Red"], soil_dirt_mix.inputs["Factor"])
    nt.links.new(grass_ramp.outputs["Color"], soil_dirt_mix.inputs["A"])
    nt.links.new(dirt_peb_mix.outputs["Result"], soil_dirt_mix.inputs["B"])

    nt.links.new(tex_coord.outputs["Object"], paver_brick.inputs["Vector"])
    nt.links.new(sep.outputs["Blue"], final_col_mix.inputs["Factor"])
    nt.links.new(soil_dirt_mix.outputs["Result"], final_col_mix.inputs["A"])
    nt.links.new(paver_brick.outputs["Color"], final_col_mix.inputs["B"])

    nt.links.new(final_col_mix.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(dirt_noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _make_grass_material() -> bpy.types.Material:
    mat = bpy.data.materials.get("FortGrassBlade")
    if mat is not None:
        return mat
    mat = bpy.data.materials.new("FortGrassBlade")
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.55
    bsdf.inputs["Specular IOR Level"].default_value = 0.32
    bsdf.inputs["Subsurface Weight"].default_value = 0.25
    bsdf.inputs["Subsurface Scale"].default_value = 0.03

    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "blade_t"

    obj_info = nt.nodes.new("ShaderNodeObjectInfo")

    # Root (#3a6d18) -> lush sunlit yellow-green tips (#8fd038)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.042, 0.148, 0.012, 1.0)
    e_mid = ramp.color_ramp.elements.new(0.50)
    e_mid.color = (0.145, 0.365, 0.025, 1.0)
    ramp.color_ramp.elements[2].position = 1.0
    ramp.color_ramp.elements[2].color = (0.295, 0.625, 0.045, 1.0)

    hue_sat = nt.nodes.new("ShaderNodeHueSaturation")
    hue_sat.inputs["Hue"].default_value = 0.5
    hue_sat.inputs["Saturation"].default_value = 1.08

    # Subtle per-instance value modulation
    val_map = nt.nodes.new("ShaderNodeMapRange")
    val_map.inputs["From Min"].default_value = 0.0
    val_map.inputs["From Max"].default_value = 1.0
    val_map.inputs["To Min"].default_value = 0.85
    val_map.inputs["To Max"].default_value = 1.18

    nt.links.new(attr.outputs["Factor"], ramp.inputs["Fac"])
    nt.links.new(obj_info.outputs["Random"], val_map.inputs["Value"])
    nt.links.new(val_map.outputs["Result"], hue_sat.inputs["Value"])
    nt.links.new(ramp.outputs["Color"], hue_sat.inputs["Color"])
    nt.links.new(hue_sat.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _make_sunbeam_material() -> bpy.types.Material:
    mat = bpy.data.materials.get("ArchSunbeam")
    if mat is not None:
        return mat
    mat = bpy.data.materials.new("ArchSunbeam")
    mat.surface_render_method = "BLENDED"
    mat.use_transparent_shadow = False

    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")

    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (1.0, 0.78, 0.36, 1.0)
    emit.inputs["Strength"].default_value = 1.45

    mix_s = nt.nodes.new("ShaderNodeMixShader")

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")

    # Smooth fade at both longitudinal ends (UV.y in [0..1]) and side edges (UV.x in [0..1])
    # Center-peaked bell curve: 4*t*(1-t)
    u_inv = nt.nodes.new("ShaderNodeMath")
    u_inv.operation = "SUBTRACT"
    u_inv.inputs[0].default_value = 1.0

    u_prod = nt.nodes.new("ShaderNodeMath")
    u_prod.operation = "MULTIPLY"

    u_bell = nt.nodes.new("ShaderNodeMath")
    u_bell.operation = "MULTIPLY"
    u_bell.inputs[1].default_value = 4.0

    v_fade = nt.nodes.new("ShaderNodeValToRGB")
    v_fade.color_ramp.elements[0].position = 0.0
    v_fade.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    e1 = v_fade.color_ramp.elements.new(0.20)
    e1.color = (0.85, 0.85, 0.85, 1.0)
    e2 = v_fade.color_ramp.elements.new(0.65)
    e2.color = (0.55, 0.55, 0.55, 1.0)
    v_fade.color_ramp.elements[3].position = 1.0
    v_fade.color_ramp.elements[3].color = (0.0, 0.0, 0.0, 1.0)

    # Wispy golden light shafts stretched along beam axis
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (10.0, 1.2, 4.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.2
    noise.inputs["Detail"].default_value = 4.0

    streak_ramp = nt.nodes.new("ShaderNodeValToRGB")
    streak_ramp.color_ramp.elements[0].position = 0.25
    streak_ramp.color_ramp.elements[0].color = (0.35, 0.35, 0.35, 1.0)
    streak_ramp.color_ramp.elements[1].position = 0.78
    streak_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

    # Soft Fresnel grazing fade so shell silhouette never looks hard
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    lw_inv = nt.nodes.new("ShaderNodeMath")
    lw_inv.operation = "SUBTRACT"
    lw_inv.inputs[0].default_value = 1.0

    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    m3 = nt.nodes.new("ShaderNodeMath")
    m3.operation = "MULTIPLY"
    m4 = nt.nodes.new("ShaderNodeMath")
    m4.operation = "MULTIPLY"
    m4.inputs[1].default_value = 0.24  # subtle airy mist strength

    nt.links.new(tex_coord.outputs["UV"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], u_inv.inputs[1])
    nt.links.new(sep.outputs["X"], u_prod.inputs[0])
    nt.links.new(u_inv.outputs["Value"], u_prod.inputs[1])
    nt.links.new(u_prod.outputs["Value"], u_bell.inputs[0])

    nt.links.new(sep.outputs["Y"], v_fade.inputs["Fac"])

    nt.links.new(tex_coord.outputs["UV"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], streak_ramp.inputs["Fac"])

    nt.links.new(lw.outputs["Facing"], lw_inv.inputs[1])

    nt.links.new(u_bell.outputs["Value"], m1.inputs[0])
    nt.links.new(v_fade.outputs["Color"], m1.inputs[1])
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(streak_ramp.outputs["Color"], m2.inputs[1])
    nt.links.new(m2.outputs["Value"], m3.inputs[0])
    nt.links.new(lw_inv.outputs["Value"], m3.inputs[1])
    nt.links.new(m3.outputs["Value"], m4.inputs[0])

    nt.links.new(m4.outputs["Value"], mix_s.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_s.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix_s.inputs[2])
    nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# Geometry Builders
# ---------------------------------------------------------------------------

def _build_fortress_walls(col: bpy.types.Collection, root: bpy.types.Object) -> None:
    """Build beveled stone fortress walls, arch, barrel vault, wooden doors & portcullis."""
    rng = random.Random(717)

    mat_stone = _make_stone_material()
    mat_mortar = _make_simple_pbr("FortMortar", (0.032, 0.028, 0.023), roughness=0.96, specular=0.10, bump_strength=0.04)
    mat_wood = _make_simple_pbr("FortGateWood", (0.075, 0.048, 0.030), roughness=0.78, specular=0.22, bump_strength=0.14, noise_scale=9.0)
    mat_iron = _make_simple_pbr("FortPortcullisIron", (0.045, 0.048, 0.054), roughness=0.46, metallic=0.80, specular=0.50, bump_strength=0.06)

    bm = bmesh.new()
    tint_layer = bm.faces.layers.float.new("brick_tint")

    def rtint(lo: float = 0.16, hi: float = 0.88) -> float:
        return rng.uniform(lo, hi)

    wall_h = 5.20
    arch_x = ARCH_CENTER.x      # -2.35
    arch_y = ARCH_CENTER.y      # 4.35
    arch_back_y = 7.20
    arch_hw = 1.10              # opening width = 2.20m
    arch_jamb_h = 1.75
    arch_r = 1.10               # crown z = 2.85m
    voussoir_r_out = 1.38

    # 1) Recessed mortar backing blocks so seams stay crisp dark
    # Left wall left of arch (-8.5 to -3.45) and right of arch (-1.25 to -0.55)
    _add_beveled_block(bm, (-5.98, 5.775, wall_h * 0.5), (5.05, 2.81, wall_h - 0.02), bevel=0.008, mat_index=1, tint_layer=tint_layer, tint_val=0.1)
    _add_beveled_block(bm, (-0.90, 5.775, wall_h * 0.5), (0.70, 2.81, wall_h - 0.02), bevel=0.008, mat_index=1, tint_layer=tint_layer, tint_val=0.1)
    # Above arch crown (z = 2.90 .. 5.20)
    _add_beveled_block(bm, (arch_x, 5.775, 4.05), (2.22, 2.81, 2.28), bevel=0.008, mat_index=1, tint_layer=tint_layer, tint_val=0.1)
    # Recessed step niche (-0.55 .. 0.15, y = 4.78 .. 7.20, height 3.25)
    _add_beveled_block(bm, (-0.20, 5.99, 1.62), (0.70, 2.38, 3.22), bevel=0.008, mat_index=1, tint_layer=tint_layer, tint_val=0.1)

    # 2) Front & Back running-bond beveled stone courses on Left Wall (x in [-8.50, -0.55])
    course_z = 0.0
    course_idx = 0
    while course_z < wall_h - 0.05:
        ch = 0.34 if course_idx % 3 == 0 else (0.31 if course_idx % 3 == 1 else 0.325)
        if course_z + ch > wall_h:
            ch = wall_h - course_z
        zc = course_z + ch * 0.5

        for face_y, face_sign in ((arch_y + 0.09, -1.0), (arch_back_y - 0.09, 1.0)):
            bx = -8.50 + (0.38 if (course_idx % 2 == 1) else 0.0)
            while bx < -0.55:
                bw = rng.choice((0.58, 0.72, 0.86, 0.98))
                x0 = max(-8.50, bx)
                x1 = min(-0.55, bx + bw)
                bx += bw
                if x1 - x0 < 0.12:
                    continue

                # Clip against arched gateway opening + voussoir inner circle
                segs: list[tuple[float, float]] = []
                if course_z + ch <= arch_jamb_h:
                    cut_l = arch_x - arch_hw - 0.02
                    cut_r = arch_x + arch_hw + 0.02
                    if x1 <= cut_l or x0 >= cut_r:
                        segs.append((x0, x1))
                    else:
                        if x0 < cut_l - 0.08:
                            segs.append((x0, cut_l))
                        if x1 > cut_r + 0.08:
                            segs.append((cut_r, x1))
                elif course_z < arch_jamb_h + voussoir_r_out - 0.02:
                    dz = max(0.0, course_z - arch_jamb_h)
                    # Clip to r_clip = 1.24 (comfortably behind outer voussoir r=1.38, safely outside opening r=1.10)
                    r_clip = 1.23
                    if dz < r_clip:
                        span = math.sqrt(r_clip * r_clip - dz * dz)
                        cut_l = arch_x - span
                        cut_r = arch_x + span
                        if x1 <= cut_l or x0 >= cut_r:
                            segs.append((x0, x1))
                        else:
                            if x0 < cut_l - 0.08:
                                segs.append((x0, cut_l))
                            if x1 > cut_r + 0.08:
                                segs.append((cut_r, x1))
                    else:
                        segs.append((x0, x1))
                else:
                    segs.append((x0, x1))

                for sx0, sx1 in segs:
                    w_seg = sx1 - sx0 - 0.010
                    if w_seg < 0.08:
                        continue
                    jitter_y = face_sign * rng.uniform(-0.008, 0.010)
                    _add_beveled_block(
                        bm,
                        ((sx0 + sx1) * 0.5, face_y + jitter_y, zc),
                        (w_seg, 0.22, ch - 0.010),
                        bevel=0.015,
                        mat_index=0,
                        tint_layer=tint_layer,
                        tint_val=rtint(),
                    )
        course_z += ch
        course_idx += 1

    # 3) Radial wedge voussoir stones around Front & Back arches
    n_voussoirs = 15
    for i in range(n_voussoirs):
        a0 = math.pi * i / n_voussoirs
        a1 = math.pi * (i + 1) / n_voussoirs
        v_tint = rng.uniform(0.62, 0.92)
        _add_wedge_voussoir(bm, arch_x, arch_y - 0.015, arch_jamb_h, arch_r, voussoir_r_out, 0.26, a0 + 0.008, a1 - 0.008, bevel=0.012, mat_index=0, tint_layer=tint_layer, tint_val=v_tint)
        _add_wedge_voussoir(bm, arch_x, arch_back_y + 0.015, arch_jamb_h, arch_r, voussoir_r_out, 0.26, a0 + 0.008, a1 - 0.008, bevel=0.012, mat_index=0, tint_layer=tint_layer, tint_val=v_tint)

    # 4) Barrel-vault stone tunnel: jamb walls, arched ceiling courses & stone flagstone floor
    # Interior jamb courses (x = -3.45 and x = -1.25, y = 4.45 .. 7.10)
    for jx in (arch_x - arch_hw - 0.09, arch_x + arch_hw + 0.09):
        jz = 0.0
        ji = 0
        while jz < arch_jamb_h:
            ch = 0.29
            if jz + ch > arch_jamb_h:
                ch = arch_jamb_h - jz
            jy = 4.45 + (0.28 if ji % 2 == 1 else 0.0)
            while jy < 7.10:
                jw = min(0.55, 7.10 - jy)
                if jw > 0.12:
                    _add_beveled_block(
                        bm,
                        (jx, jy + jw * 0.5, jz + ch * 0.5),
                        (0.20, jw - 0.01, ch - 0.01),
                        bevel=0.012,
                        mat_index=0,
                        tint_layer=tint_layer,
                        tint_val=rtint(0.2, 0.7),
                    )
                jy += 0.55
            jz += ch
            ji += 1

    # Curved barrel-vault ceiling stone rings (y = 4.42 .. 7.12)
    n_vault_rings = 9
    n_vault_segs = 14
    ring_dy = (7.12 - 4.42) / n_vault_rings
    for ry_i in range(n_vault_rings):
        yc = 4.42 + (ry_i + 0.5) * ring_dy
        for seg_i in range(n_vault_segs):
            ang = math.pi * (seg_i + 0.5) / n_vault_segs
            vx = arch_x + (arch_r + 0.08) * math.cos(ang)
            vz = arch_jamb_h + (arch_r + 0.08) * math.sin(ang)
            arc_w = (math.pi * arch_r) / n_vault_segs
            _add_beveled_block(
                bm,
                (vx, yc, vz),
                (arc_w - 0.012, ring_dy - 0.014, 0.20),
                bevel=0.010,
                rot_euler=(0.0, -(ang - math.pi * 0.5), 0.0),
                mat_index=0,
                tint_layer=tint_layer,
                tint_val=rtint(0.25, 0.65),
            )

    # Flagstone threshold pavers inside tunnel (z = 0.006, y = 3.95 .. 7.65)
    for row_i, py0 in enumerate([3.95 + k * 0.46 for k in range(8)]):
        py_c = py0 + 0.22
        offset = 0.22 if row_i % 2 == 1 else 0.0
        px = arch_x - 1.10 + offset
        while px < arch_x + 1.08:
            pw = min(0.46, (arch_x + 1.10) - px)
            if pw > 0.14:
                _add_beveled_block(
                    bm,
                    (px + pw * 0.5, py_c, 0.008),
                    (pw - 0.014, 0.44, 0.032),
                    bevel=0.008,
                    mat_index=0,
                    tint_layer=tint_layer,
                    tint_val=rng.uniform(0.55, 0.85),
                )
            px += 0.46

    # 5) Heavy dark wooden inner gates swung open flat against jamb walls + iron hinges
    for side_s in (-1.0, 1.0):
        gx = arch_x + side_s * (arch_hw - 0.06)
        # Gate plank leaf (y = 5.05 .. 6.75, z = 0.02 .. 2.20)
        for p_idx in range(6):
            pz = 0.20 + p_idx * 0.34
            _add_beveled_block(
                bm,
                (gx, 5.90, pz),
                (0.085, 1.66, 0.32),
                bevel=0.006,
                mat_index=2,
                tint_layer=tint_layer,
                tint_val=0.35,
            )
        # Dark iron strap hinges across gate leaf
        for hz in (0.42, 1.15, 1.85):
            _add_beveled_block(bm, (gx - side_s * 0.048, 5.90, hz), (0.022, 1.56, 0.065), bevel=0.003, mat_index=3)

    # 6) Dark iron portcullis teeth hanging at top of outer archway (f5_045.png!)
    port_y = arch_y + 0.26
    _add_beveled_block(bm, (arch_x, port_y, 2.70), (1.76, 0.045, 0.065), bevel=0.005, mat_index=3)
    for tx in (-0.64, -0.38, -0.13, 0.13, 0.38, 0.64):
        _add_beveled_block(bm, (arch_x + tx, port_y, 2.52), (0.036, 0.036, 0.44), bevel=0.004, mat_index=3)
    _add_beveled_block(bm, (arch_x, port_y, 2.40), (1.50, 0.035, 0.038), bevel=0.004, mat_index=3)

    # 7) Recessed Gallery Step (x = -0.55 .. 0.15, y_front = 4.78, stone height 3.25 + open wood frame window)
    cz = 0.0
    ci = 0
    while cz < 3.25:
        ch = 0.325
        zc = cz + ch * 0.5
        _add_beveled_block(bm, (-0.20, 4.88, zc), (0.68, 0.22, ch - 0.01), bevel=0.015, mat_index=0, tint_layer=tint_layer, tint_val=rtint())
        # Side return cheek at x = -0.55 (y = 4.35 .. 4.78)
        _add_beveled_block(bm, (-0.56, 4.56, zc), (0.20, 0.46, ch - 0.01), bevel=0.014, mat_index=0, tint_layer=tint_layer, tint_val=rtint())
        cz += ch
        ci += 1
    # Top cheek above recessed window up to 5.2m at x=-0.55
    while cz < wall_h - 0.05:
        ch = min(0.325, wall_h - cz)
        _add_beveled_block(bm, (-0.56, 4.56, cz + ch * 0.5), (0.20, 0.46, ch - 0.01), bevel=0.014, mat_index=0, tint_layer=tint_layer, tint_val=rtint())
        cz += ch
    # Dark wood window frame inside recessed parapet gallery (z = 3.25 .. 4.55)
    _add_beveled_block(bm, (-0.20, 4.86, 3.28), (0.76, 0.14, 0.08), bevel=0.006, mat_index=2)
    _add_beveled_block(bm, (-0.20, 4.86, 4.46), (0.76, 0.14, 0.10), bevel=0.006, mat_index=2)
    for wx_p in (-0.50, -0.18, 0.12):
        _add_beveled_block(bm, (wx_p, 4.86, 3.88), (0.075, 0.10, 1.16), bevel=0.005, mat_index=2)

    # 8) Corner Pier & Right Angled Wing: (0.15, 3.85) -> (6.80, 2.10)
    corner_p = Vector((WALL_CORNER.x, WALL_CORNER.y, 0.0))
    end_p = Vector((RIGHT_WING_END.x, RIGHT_WING_END.y, 0.0))
    dir_v = (end_p - corner_p)
    wing_len = dir_v.length
    wing_ux = dir_v / wing_len
    wing_yaw = math.atan2(wing_ux.y, wing_ux.x)
    wing_h = 4.85
    wing_thick = 2.05

    # Corner mortar core & return pier from y=4.78 forward to y=3.85
    _add_beveled_block(
        bm,
        (0.15 + wing_ux.x * (wing_len * 0.5) - wing_ux.y * (wing_thick * 0.5),
         3.85 + wing_ux.y * (wing_len * 0.5) + wing_ux.x * (wing_thick * 0.5),
         wing_h * 0.5),
        (wing_len - 0.04, wing_thick - 0.04, wing_h - 0.02),
        bevel=0.01,
        rot_euler=(0.0, 0.0, wing_yaw),
        mat_index=1,
        tint_layer=tint_layer,
        tint_val=0.1,
    )
    # Left return mortar core behind corner (x = 0.15 .. 0.45, y = 3.85 .. 4.95)
    _add_beveled_block(bm, (0.30, 4.40, wing_h * 0.5), (0.32, 1.12, wing_h - 0.02), bevel=0.01, mat_index=1, tint_layer=tint_layer, tint_val=0.1)

    # Interlocking stone courses along left return cheek (x = 0.15, y = 3.85 .. 4.95) AND angled right wing
    cz = 0.0
    ci = 0
    while cz < wing_h - 0.04:
        ch = 0.34 if ci % 3 == 0 else (0.30 if ci % 3 == 1 else 0.32)
        if cz + ch > wing_h:
            ch = wing_h - cz
        zc = cz + ch * 0.5

        # Left return cheek courses (facing -X into the recessed alcove, visible in f5_001.png!)
        quoin_len = 0.54 if (ci % 2 == 0) else 0.36
        _add_beveled_block(
            bm,
            (0.24, 3.85 + quoin_len * 0.5, zc),
            (0.22, quoin_len - 0.008, ch - 0.010),
            bevel=0.015,
            mat_index=0,
            tint_layer=tint_layer,
            tint_val=rtint(0.35, 0.85),
        )
        # Remainder of return cheek back to y=4.95
        rem_y0 = 3.85 + quoin_len
        if rem_y0 < 4.95:
            rem_len = 4.95 - rem_y0
            _add_beveled_block(
                bm,
                (0.24, rem_y0 + rem_len * 0.5, zc),
                (0.22, rem_len - 0.008, ch - 0.010),
                bevel=0.015,
                mat_index=0,
                tint_layer=tint_layer,
                tint_val=rtint(),
            )

        # Front face courses along angled right wing (starting flush at corner (0.15, 3.85))
        u_pos = 0.0
        b_idx = 0
        while u_pos < wing_len:
            if b_idx == 0:
                bw = 0.38 if (ci % 2 == 0) else 0.56  # interlocking corner quoins!
            else:
                bw = rng.choice((0.58, 0.74, 0.88, 1.02))
            u1 = min(wing_len, u_pos + bw)
            seg_w = u1 - u_pos
            if seg_w > 0.12:
                uc = (u_pos + u1) * 0.5
                # Front face sits slightly inward by 0.09m along normal
                nx, ny = -wing_ux.y, wing_ux.x
                jitter = rng.uniform(-0.007, 0.009)
                wx = corner_p.x + wing_ux.x * uc + nx * (0.09 + jitter)
                wy = corner_p.y + wing_ux.y * uc + ny * (0.09 + jitter)
                _add_beveled_block(
                    bm,
                    (wx, wy, zc),
                    (seg_w - 0.010, 0.22, ch - 0.010),
                    bevel=0.015,
                    rot_euler=(0.0, 0.0, wing_yaw),
                    mat_index=0,
                    tint_layer=tint_layer,
                    tint_val=rtint(),
                )
            u_pos = u1
            b_idx += 1

        cz += ch
        ci += 1

    # 9) Crenellated Battlements along Left Wall top (z = 5.20 .. 5.72) and Right Wing top (z = 4.85 .. 5.36)
    mx = -8.2
    while mx < -0.7:
        _add_beveled_block(bm, (mx + 0.40, 4.56, 5.46), (0.78, 0.42, 0.52), bevel=0.015, mat_index=0, tint_layer=tint_layer, tint_val=rtint(0.45, 0.85))
        _add_beveled_block(bm, (mx + 0.40, 4.56, 5.75), (0.84, 0.48, 0.09), bevel=0.012, mat_index=0, tint_layer=tint_layer, tint_val=rtint(0.55, 0.90))
        mx += 1.25

    mu = 0.25
    while mu < wing_len - 0.5:
        nx, ny = -wing_ux.y, wing_ux.x
        cx_m = corner_p.x + wing_ux.x * (mu + 0.40) + nx * 0.20
        cy_m = corner_p.y + wing_ux.y * (mu + 0.40) + ny * 0.20
        _add_beveled_block(bm, (cx_m, cy_m, wing_h + 0.25), (0.78, 0.42, 0.50), bevel=0.015, rot_euler=(0.0, 0.0, wing_yaw), mat_index=0, tint_layer=tint_layer, tint_val=rtint(0.45, 0.85))
        _add_beveled_block(bm, (cx_m, cy_m, wing_h + 0.53), (0.84, 0.48, 0.09), bevel=0.012, rot_euler=(0.0, 0.0, wing_yaw), mat_index=0, tint_layer=tint_layer, tint_val=rtint(0.55, 0.90))
        mu += 1.25

    # Walkway stone floor slabs atop walls
    _add_beveled_block(bm, (-4.50, 5.80, wall_h - 0.04), (8.00, 2.78, 0.12), bevel=0.01, mat_index=0, tint_layer=tint_layer, tint_val=0.55)
    _add_beveled_block(
        bm,
        (corner_p.x + wing_ux.x * (wing_len * 0.5) - wing_ux.y * (wing_thick * 0.5),
         corner_p.y + wing_ux.y * (wing_len * 0.5) + wing_ux.x * (wing_thick * 0.5),
         wing_h - 0.04),
        (wing_len, wing_thick, 0.12),
        bevel=0.01,
        rot_euler=(0.0, 0.0, wing_yaw),
        mat_index=0,
        tint_layer=tint_layer,
        tint_val=0.55,
    )

    mesh = bpy.data.meshes.new("FortressWalls_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("FortressWalls", mesh)
    obj.data.materials.append(mat_stone)
    obj.data.materials.append(mat_mortar)
    obj.data.materials.append(mat_wood)
    obj.data.materials.append(mat_iron)
    _link_obj(obj, col)
    obj.parent = root


def _build_watchtower(col: bpy.types.Collection, root: bpy.types.Object) -> None:
    """Build the red-pillared Chinese-style curved slate-tiled watchtower parapet."""
    mat_red = _make_simple_pbr("WatchtowerRedLacquer", (0.405, 0.022, 0.028), roughness=0.36, specular=0.48, bump_strength=0.03)  # ~#a8242b
    mat_darkwood = _make_simple_pbr("WatchtowerDarkWood", (0.042, 0.028, 0.020), roughness=0.68, specular=0.25, bump_strength=0.08)
    mat_slate = _make_simple_pbr("WatchtowerSlateRoof", (0.038, 0.042, 0.050), roughness=0.44, specular=0.40, bump_strength=0.10, noise_scale=16.0)
    mat_plinth = _make_simple_pbr("WatchtowerStonePlinth", (0.50, 0.48, 0.44), roughness=0.80, specular=0.25, bump_strength=0.08)

    bm = bmesh.new()

    cx, cy = -2.65, 5.85
    base_z = 5.20
    eave_z = 7.05
    ridge_z = 8.45

    # 1) Warm wooden floor deck inside watchtower
    _add_beveled_block(bm, (cx, cy, base_z + 0.03), (4.05, 2.45, 0.08), bevel=0.01, mat_index=1)

    # 2) Crimson red wooden columns + stone plinth bases
    pillar_xs = (-4.40, -2.65, -0.90)
    pillar_ys = (4.72, 6.98)
    for px in pillar_xs:
        for py in pillar_ys:
            # Cylindrical stone plinth base (f5_013.png!)
            res_p = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=0.16, radius2=0.14, depth=0.14)
            for v in res_p["verts"]:
                v.co += Vector((px, py, base_z + 0.09))
                for f in v.link_faces:
                    f.material_index = 3
                    f.smooth = True
            # Crimson pillar
            res_c = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=0.095, radius2=0.090, depth=eave_z - base_z - 0.05)
            for v in res_c["verts"]:
                v.co += Vector((px, py, (base_z + eave_z) * 0.5 + 0.05))
                for f in v.link_faces:
                    f.material_index = 0
                    f.smooth = True

    # Red eaves tie beams & ornamental red crossbeams
    for py in pillar_ys:
        _add_beveled_block(bm, (cx, py, eave_z - 0.12), (3.85, 0.14, 0.16), bevel=0.008, mat_index=0)
    for px in pillar_xs:
        _add_beveled_block(bm, (px, cy, eave_z - 0.12), (0.14, 2.50, 0.16), bevel=0.008, mat_index=0)

    # 3) Dark wood railing & balusters around front & sides (f5_012.png!)
    rail_h = 0.78
    for (rx0, rx1, ry0, ry1, is_x) in [
        (-4.40, -0.90, 4.72, 4.72, True),
        (-4.40, -0.90, 6.98, 6.98, True),
        (-4.40, -4.40, 4.72, 6.98, False),
        (-0.90, -0.90, 4.72, 6.98, False),
    ]:
        if is_x:
            span = rx1 - rx0
            _add_beveled_block(bm, ((rx0 + rx1) * 0.5, ry0, base_z + rail_h), (span, 0.075, 0.065), bevel=0.005, mat_index=1)
            _add_beveled_block(bm, ((rx0 + rx1) * 0.5, ry0, base_z + 0.16), (span, 0.065, 0.055), bevel=0.004, mat_index=1)
            n_bal = 14
            for bi in range(1, n_bal):
                bx = rx0 + span * bi / n_bal
                _add_beveled_block(bm, (bx, ry0, base_z + rail_h * 0.5 + 0.05), (0.042, 0.042, rail_h - 0.14), bevel=0.003, mat_index=1)
        else:
            span = ry1 - ry0
            _add_beveled_block(bm, (rx0, (ry0 + ry1) * 0.5, base_z + rail_h), (0.075, span, 0.065), bevel=0.005, mat_index=1)
            _add_beveled_block(bm, (rx0, (ry0 + ry1) * 0.5, base_z + 0.16), (0.065, span, 0.055), bevel=0.004, mat_index=1)
            n_bal = 9
            for bi in range(1, n_bal):
                by = ry0 + span * bi / n_bal
                _add_beveled_block(bm, (rx0, by, base_z + rail_h * 0.5 + 0.05), (0.042, 0.042, rail_h - 0.14), bevel=0.003, mat_index=1)

    # Small hanging red lanterns under front eaves (f5_012.png!)
    for lx in (-3.55, -1.75):
        res_l = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.13)
        for v in res_l["verts"]:
            v.co.z *= 1.20
            v.co += Vector((lx, 4.55, eave_z - 0.34))
            for f in v.link_faces:
                f.material_index = 0
                f.smooth = True

    # 4) Sweeping curved Chinese hipped slate roof (concave profile + upturned eaves + tile ribs!)
    hx, hy = 2.48, 1.72
    ridge_hx = 0.65

    def roof_z(dx: float, dy: float) -> float:
        u = min(1.0, abs(dx) / hx)
        v = min(1.0, abs(dy) / hy)
        # Hipped ridge: short central ridge along X
        u_ridge = max(0.0, (abs(dx) - ridge_hx) / (hx - ridge_hx))
        d = max(u_ridge, v)
        # Concave swooping roof slope + upturned corner wing tips
        z_slope = ridge_z - (ridge_z - eave_z) * (d ** 0.72)
        corner_lift = 0.38 * ((u * v) ** 1.65) + 0.08 * (d ** 3.2)
        return z_slope + corner_lift

    nx_grid, ny_grid = 28, 22
    top_grid = []
    bot_grid = []
    roof_thick = 0.09
    for ix in range(nx_grid + 1):
        row_t = []
        row_b = []
        dx = -hx + (2.0 * hx * ix) / nx_grid
        for iy in range(ny_grid + 1):
            dy = -hy + (2.0 * hy * iy) / ny_grid
            rz = roof_z(dx, dy)
            row_t.append(bm.verts.new((cx + dx, cy + dy, rz)))
            row_b.append(bm.verts.new((cx + dx, cy + dy, rz - roof_thick)))
        top_grid.append(row_t)
        bot_grid.append(row_b)

    for ix in range(nx_grid):
        for iy in range(ny_grid):
            f_top = bm.faces.new((top_grid[ix][iy], top_grid[ix + 1][iy], top_grid[ix + 1][iy + 1], top_grid[ix][iy + 1]))
            f_top.material_index = 2
            f_top.smooth = True
            f_bot = bm.faces.new((bot_grid[ix][iy + 1], bot_grid[ix + 1][iy + 1], bot_grid[ix + 1][iy], bot_grid[ix][iy]))
            f_bot.material_index = 1
            f_bot.smooth = True

    # Perimeter fascia rim
    for ix in range(nx_grid):
        f1 = bm.faces.new((bot_grid[ix][0], bot_grid[ix + 1][0], top_grid[ix + 1][0], top_grid[ix][0]))
        f2 = bm.faces.new((top_grid[ix][ny_grid], top_grid[ix + 1][ny_grid], bot_grid[ix + 1][ny_grid], bot_grid[ix][ny_grid]))
        for f in (f1, f2):
            f.material_index = 2
    for iy in range(ny_grid):
        f1 = bm.faces.new((top_grid[0][iy], top_grid[0][iy + 1], bot_grid[0][iy + 1], bot_grid[0][iy]))
        f2 = bm.faces.new((bot_grid[nx_grid][iy], bot_grid[nx_grid][iy + 1], top_grid[nx_grid][iy + 1], top_grid[nx_grid][iy]))
        for f in (f1, f2):
            f.material_index = 2

    # 3D corrugated slate tile ribs running down front & back slopes (f5_012.png & f5_013.png!)
    for ix in range(1, nx_grid, 2):
        dx = -hx + (2.0 * hx * ix) / nx_grid
        for s_y in (-1.0, 1.0):
            pts_rib = []
            for step in range(8):
                t = step / 7.0
                dy = s_y * (0.04 + t * (hy - 0.04))
                if abs(dx) / hx <= max(0.28, t):
                    pts_rib.append(Vector((cx + dx, cy + dy, roof_z(dx, dy) + 0.025)))
            for p0, p1 in zip(pts_rib[:-1], pts_rib[1:]):
                mid = (p0 + p1) * 0.5
                seg = p1 - p0
                ang_x = math.atan2(seg.z, math.hypot(seg.x, seg.y))
                _add_beveled_block(
                    bm,
                    (mid.x, mid.y, mid.z),
                    (0.052, seg.length + 0.02, 0.042),
                    bevel=0.008,
                    rot_euler=(ang_x if s_y > 0 else -ang_x, 0.0, 0.0),
                    mat_index=2,
                    smooth=True,
                )

    # Central roof ridge beam & 4 upturned hip ridges
    _add_beveled_block(bm, (cx, cy, ridge_z + 0.06), (ridge_hx * 2.05, 0.14, 0.16), bevel=0.02, mat_index=2)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            p_start = Vector((cx + sx * ridge_hx, cy, ridge_z + 0.04))
            p_end = Vector((cx + sx * hx, cy + sy * hy, roof_z(sx * hx, sy * hy) + 0.06))
            for k in range(7):
                t0, t1 = k / 7.0, (k + 1) / 7.0
                dx0, dy0 = sx * (ridge_hx + t0 * (hx - ridge_hx)), sy * t0 * hy
                dx1, dy1 = sx * (ridge_hx + t1 * (hx - ridge_hx)), sy * t1 * hy
                q0 = Vector((cx + dx0, cy + dy0, roof_z(dx0, dy0) + 0.055))
                q1 = Vector((cx + dx1, cy + dy1, roof_z(dx1, dy1) + 0.055))
                seg = q1 - q0
                mid = (q0 + q1) * 0.5
                yaw = math.atan2(seg.y, seg.x)
                pitch = -math.atan2(seg.z, math.hypot(seg.x, seg.y))
                _add_beveled_block(bm, (mid.x, mid.y, mid.z), (seg.length + 0.03, 0.11, 0.11), bevel=0.018, rot_euler=(0.0, pitch, yaw), mat_index=2)

    # 5) Secondary small red-roofed corner pavilion accent atop the far-right wing (visible in top-right of f5_001.png!)
    rx2, ry2, rz2 = 3.85, 3.85, 4.85
    for px2 in (3.15, 4.55):
        for py2 in (3.25, 4.45):
            res_c = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=0.09, radius2=0.085, depth=1.65)
            for v in res_c["verts"]:
                v.co += Vector((px2, py2, rz2 + 0.82))
                for f in v.link_faces:
                    f.material_index = 0
                    f.smooth = True
    _add_beveled_block(bm, (rx2, ry2, rz2 + 1.85), (2.25, 1.85, 0.35), bevel=0.06, rot_euler=(0.0, 0.0, -0.26), mat_index=2)
    _add_beveled_block(bm, (rx2, ry2, rz2 + 2.25), (1.35, 0.95, 0.42), bevel=0.06, rot_euler=(0.0, 0.0, -0.26), mat_index=2)

    mesh = bpy.data.meshes.new("Watchtower_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("Watchtower", mesh)
    obj.data.materials.append(mat_red)
    obj.data.materials.append(mat_darkwood)
    obj.data.materials.append(mat_slate)
    obj.data.materials.append(mat_plinth)
    _link_obj(obj, col)
    obj.parent = root


def _create_banner_wind_geonodes(name: str, phase_offset: float) -> tuple[bpy.types.NodeTree, bpy.types.Node]:
    """Create a Geometry Nodes modifier that sways banner vertices smoothly while pinning the top."""
    gn = bpy.data.node_groups.new(name, "GeometryNodeTree")
    gn.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    gn.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    gi = gn.nodes.new("NodeGroupInput")
    go = gn.nodes.new("NodeGroupOutput")
    sp = gn.nodes.new("GeometryNodeSetPosition")
    pos = gn.nodes.new("GeometryNodeInputPosition")
    sep = gn.nodes.new("ShaderNodeSeparateXYZ")

    # Local Z in [-1.14 .. +1.14]: pin at top (+1.14), max sway at bottom (-1.14)
    pin_map = gn.nodes.new("ShaderNodeMapRange")
    pin_map.inputs["From Min"].default_value = 1.14
    pin_map.inputs["From Max"].default_value = -1.14
    pin_map.inputs["To Min"].default_value = 0.0
    pin_map.inputs["To Max"].default_value = 1.0

    # Phase input node updated by animate_courtyard(set_rig, frame)
    phase_val = gn.nodes.new("ShaderNodeValue")
    phase_val.name = "WindPhase"
    phase_val.outputs[0].default_value = phase_offset

    add_off = gn.nodes.new("ShaderNodeMath")
    add_off.operation = "ADD"
    add_off.inputs[1].default_value = phase_offset

    # Wave argument: phase + z * 2.4 + x * 1.9
    mul_z = gn.nodes.new("ShaderNodeMath")
    mul_z.operation = "MULTIPLY"
    mul_z.inputs[1].default_value = 2.4

    mul_x = gn.nodes.new("ShaderNodeMath")
    mul_x.operation = "MULTIPLY"
    mul_x.inputs[1].default_value = 1.9

    a1 = gn.nodes.new("ShaderNodeMath")
    a1.operation = "ADD"
    a2 = gn.nodes.new("ShaderNodeMath")
    a2.operation = "ADD"

    sin_n = gn.nodes.new("ShaderNodeMath")
    sin_n.operation = "SINE"

    # Amplitude ~ 0.055m * pin_factor^1.4
    pow_pin = gn.nodes.new("ShaderNodeMath")
    pow_pin.operation = "POWER"
    pow_pin.inputs[1].default_value = 1.4

    amp_mul = gn.nodes.new("ShaderNodeMath")
    amp_mul.operation = "MULTIPLY"
    amp_mul.inputs[1].default_value = 0.055

    y_off = gn.nodes.new("ShaderNodeMath")
    y_off.operation = "MULTIPLY"

    comb = gn.nodes.new("ShaderNodeCombineXYZ")

    gn.links.new(gi.outputs["Geometry"], sp.inputs["Geometry"])
    gn.links.new(pos.outputs["Position"], sep.inputs["Vector"])
    gn.links.new(sep.outputs["Z"], pin_map.inputs["Value"])
    gn.links.new(pin_map.outputs["Result"], pow_pin.inputs[0])
    gn.links.new(pow_pin.outputs["Value"], amp_mul.inputs[0])

    gn.links.new(phase_val.outputs[0], add_off.inputs[0])
    gn.links.new(sep.outputs["Z"], mul_z.inputs[0])
    gn.links.new(sep.outputs["X"], mul_x.inputs[0])
    gn.links.new(add_off.outputs["Value"], a1.inputs[0])
    gn.links.new(mul_z.outputs["Value"], a1.inputs[1])
    gn.links.new(a1.outputs["Value"], a2.inputs[0])
    gn.links.new(mul_x.outputs["Value"], a2.inputs[1])
    gn.links.new(a2.outputs["Value"], sin_n.inputs[0])

    gn.links.new(sin_n.outputs["Value"], y_off.inputs[0])
    gn.links.new(amp_mul.outputs["Value"], y_off.inputs[1])
    gn.links.new(y_off.outputs["Value"], comb.inputs["Y"])
    gn.links.new(comb.outputs["Vector"], sp.inputs["Offset"])
    gn.links.new(sp.outputs["Geometry"], go.inputs["Geometry"])

    return gn, phase_val


def _build_banners(col: bpy.types.Collection, root: bpy.types.Object, tex_path: Path) -> list[bpy.types.Object]:
    """Build hanging royal-blue Tiger Banners at (-1.05, 4.18, 3.75) and (-4.10, 4.18, 3.75)."""
    mat_banner = _make_banner_material(tex_path)
    mat_iron = _make_simple_pbr("BannerIronBracket", (0.045, 0.048, 0.054), roughness=0.45, metallic=0.80, specular=0.50)

    banner_objs: list[bpy.types.Object] = []
    positions = [
        ("Banner_Corner", (-1.05, 4.18, 3.75), 0.0),
        ("Banner_Left", (-4.10, 4.18, 3.75), 1.35),
    ]

    w, h = 0.76, 2.28  # exact 1:3 aspect matching 512x1536 texture
    nx, nz = 12, 36

    for bname, (bx, by, bz), phase_off in positions:
        # Subdivided cloth mesh centered at local (0,0,0)
        bm = bmesh.new()
        uv_layer = bm.loops.layers.uv.new("UVMap")
        grid = []
        for ix in range(nx + 1):
            u = ix / nx
            lx = (u - 0.5) * w
            row = []
            for iz in range(nz + 1):
                v = iz / nz
                lz = (v - 0.5) * h
                row.append(bm.verts.new((lx, 0.0, lz)))
            grid.append(row)

        for ix in range(nx):
            for iz in range(nz):
                f = bm.faces.new((grid[ix][iz], grid[ix + 1][iz], grid[ix + 1][iz + 1], grid[ix][iz + 1]))
                f.smooth = True
                uvs = [
                    (ix / nx, iz / nz),
                    ((ix + 1) / nx, iz / nz),
                    ((ix + 1) / nx, (iz + 1) / nz),
                    (ix / nx, (iz + 1) / nz),
                ]
                for loop, uv in zip(f.loops, uvs):
                    loop[uv_layer].uv = uv

        mesh = bpy.data.meshes.new(f"{bname}_Mesh")
        bm.to_mesh(mesh)
        bm.free()

        obj = bpy.data.objects.new(bname, mesh)
        obj.data.materials.append(mat_banner)
        obj.location = (bx, by, bz)
        _link_obj(obj, col)
        obj.parent = root

        # Attach wind GeoNodes
        gn, _ = _create_banner_wind_geonodes(f"{bname}_WindGN", phase_off)
        mod = obj.modifiers.new("BannerWind", "NODES")
        mod.node_group = gn
        banner_objs.append(obj)

        # Wrought-iron top mounting pole & bottom tie bracket mounted into wall y=4.35
        bm_b = bmesh.new()
        # Top rod
        res_rod = bmesh.ops.create_cone(bm_b, cap_ends=True, cap_tris=False, segments=10, radius1=0.018, radius2=0.018, depth=w + 0.14)
        rot_x = Euler((0.0, math.pi * 0.5, 0.0), "XYZ").to_matrix().to_4x4()
        for v in res_rod["verts"]:
            v.co = (rot_x @ v.co) + Vector((0.0, 0.0, h * 0.5 + 0.01))
        # Wall stand-off brackets from y=4.18 to y=4.40
        for sx in (-0.28, 0.28):
            _add_beveled_block(bm_b, (sx, 0.12, h * 0.5 + 0.01), (0.028, 0.28, 0.028), bevel=0.004)
        # Lower L-bracket visible just under banner bottom (f5_001.png & f5_012.png!)
        _add_beveled_block(bm_b, (0.0, 0.10, -h * 0.5 - 0.14), (0.030, 0.26, 0.030), bevel=0.004)
        _add_beveled_block(bm_b, (0.0, -0.02, -h * 0.5 - 0.14), (0.026, 0.026, 0.16), bevel=0.004)

        mb = bpy.data.meshes.new(f"{bname}_BracketMesh")
        bm_b.to_mesh(mb)
        bm_b.free()
        bo = bpy.data.objects.new(f"{bname}_Bracket", mb)
        bo.data.materials.append(mat_iron)
        bo.location = (bx, by, bz)
        _link_obj(bo, col)
        bo.parent = root

    return banner_objs


def _sample_mask_bilinear(pixels, w: int, h: int, wx: float, wy: float) -> float:
    """Sample green grass density channel from ground_mask image pixels (flattened RGBA)."""
    u = (wx - GROUND_MIN_X) / (GROUND_MAX_X - GROUND_MIN_X)
    v = (wy - GROUND_MIN_Y) / (GROUND_MAX_Y - GROUND_MIN_Y)
    u = max(0.0, min(0.9999, u))
    v = max(0.0, min(0.9999, v))
    px = int(u * (w - 1))
    py = int(v * (h - 1))  # Blender image buffer row 0 = bottom (v=0)
    idx = (py * w + px) * 4 + 1
    return float(pixels[idx])


def _create_grass_tuft_collection(col: bpy.types.Collection) -> bpy.types.Collection:
    """Build 4 varied 3D curved tapered grass tuft prototypes in a dedicated collection."""
    tuft_col = _ensure_collection("GrassTufts", parent=col)
    tuft_col.hide_viewport = True
    tuft_col.hide_render = True

    mat_grass = _make_grass_material()
    rng = random.Random(303)

    for v_idx in range(4):
        bm = bmesh.new()
        t_layer = bm.verts.layers.float.new("blade_t")
        n_blades = 7
        for b_idx in range(n_blades):
            ang = (2.0 * math.pi * b_idx / n_blades) + rng.uniform(-0.32, 0.32)
            rad_off = rng.uniform(0.005, 0.032)
            bx0 = math.cos(ang) * rad_off
            by0 = math.sin(ang) * rad_off
            bh = rng.uniform(0.14, 0.28)
            lean = rng.uniform(0.04, 0.13)
            bw_base = rng.uniform(0.013, 0.021)

            # Side tangent perpendicular to radial direction
            tx, ty = -math.sin(ang), math.cos(ang)
            rx, ry = math.cos(ang), math.sin(ang)

            # 3 segments + tip vertex along curved arc
            rings = []
            for s in range(3):
                t = s / 3.0
                cur_lean = lean * (t ** 1.55)
                cur_z = bh * (t - 0.14 * (t ** 2.2))
                cur_w = bw_base * (1.0 - t * 0.72)
                cx = bx0 + rx * cur_lean
                cy = by0 + ry * cur_lean
                vl = bm.verts.new((cx - tx * cur_w, cy - ty * cur_w, cur_z))
                vr = bm.verts.new((cx + tx * cur_w, cy + ty * cur_w, cur_z))
                vl[t_layer] = t
                vr[t_layer] = t
                rings.append((vl, vr))

            tip_x = bx0 + rx * lean * 1.15
            tip_y = by0 + ry * lean * 1.15
            tip_z = bh * 0.92
            v_tip = bm.verts.new((tip_x, tip_y, tip_z))
            v_tip[t_layer] = 1.0

            for s in range(2):
                f = bm.faces.new((rings[s][0], rings[s][1], rings[s + 1][1], rings[s + 1][0]))
                f.smooth = True
            f_tip = bm.faces.new((rings[2][0], rings[2][1], v_tip))
            f_tip.smooth = True

        mesh = bpy.data.meshes.new(f"GrassTuft_{v_idx:02d}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(f"GrassTuft_{v_idx:02d}", mesh)
        obj.data.materials.append(mat_grass)
        _link_obj(obj, tuft_col)

    return tuft_col


def _create_grass_geonodes(tuft_col: bpy.types.Collection) -> tuple[bpy.types.NodeTree, bpy.types.Node]:
    """Build Geometry Nodes tree instancing 3D grass tufts with Poisson spacing & wind wave."""
    gn = bpy.data.node_groups.new("CourtyardGrassGN", "GeometryNodeTree")
    gn.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    gn.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    gi = gn.nodes.new("NodeGroupInput")
    go = gn.nodes.new("NodeGroupOutput")

    dens_attr = gn.nodes.new("GeometryNodeInputNamedAttribute")
    dens_attr.data_type = "FLOAT"
    dens_attr.inputs["Name"].default_value = "grass_density"

    dist = gn.nodes.new("GeometryNodeDistributePointsOnFaces")
    dist.distribute_method = "POISSON"
    dist.inputs["Distance Min"].default_value = 0.056
    dist.inputs["Density Max"].default_value = 260.0
    dist.inputs["Seed"].default_value = 17

    col_info = gn.nodes.new("GeometryNodeCollectionInfo")
    col_info.inputs["Collection"].default_value = tuft_col
    col_info.separate_children = True
    col_info.reset_children = True

    inst = gn.nodes.new("GeometryNodeInstanceOnPoints")
    inst.inputs["Pick Instance"].default_value = True

    # Random Z rotation + scale modulated by grass_density
    rand_rot = gn.nodes.new("FunctionNodeRandomValue")
    rand_rot.data_type = "FLOAT"
    rand_rot.inputs["Min"].default_value = 0.0
    rand_rot.inputs["Max"].default_value = 2.0 * math.pi
    rand_rot.inputs["Seed"].default_value = 41

    comb_rot = gn.nodes.new("ShaderNodeCombineXYZ")

    rand_sc = gn.nodes.new("FunctionNodeRandomValue")
    rand_sc.data_type = "FLOAT"
    rand_sc.inputs["Min"].default_value = 0.72
    rand_sc.inputs["Max"].default_value = 1.28
    rand_sc.inputs["Seed"].default_value = 83

    dens_scale = gn.nodes.new("ShaderNodeMapRange")
    dens_scale.inputs["From Min"].default_value = 0.0
    dens_scale.inputs["From Max"].default_value = 1.0
    dens_scale.inputs["To Min"].default_value = 0.45
    dens_scale.inputs["To Max"].default_value = 1.05

    mul_sc = gn.nodes.new("ShaderNodeMath")
    mul_sc.operation = "MULTIPLY"

    # Travelling wind sway using ShaderNodeValue "WindPhase"
    wind_val = gn.nodes.new("ShaderNodeValue")
    wind_val.name = "WindPhase"
    wind_val.outputs[0].default_value = 0.0

    pos = gn.nodes.new("GeometryNodeInputPosition")
    sep_pos = gn.nodes.new("ShaderNodeSeparateXYZ")
    mul_px = gn.nodes.new("ShaderNodeMath")
    mul_px.operation = "MULTIPLY"
    mul_px.inputs[1].default_value = 1.3
    mul_py = gn.nodes.new("ShaderNodeMath")
    mul_py.operation = "MULTIPLY"
    mul_py.inputs[1].default_value = 0.9

    add_w1 = gn.nodes.new("ShaderNodeMath")
    add_w1.operation = "ADD"
    add_w2 = gn.nodes.new("ShaderNodeMath")
    add_w2.operation = "ADD"

    sin_w = gn.nodes.new("ShaderNodeMath")
    sin_w.operation = "SINE"

    tilt_mul = gn.nodes.new("ShaderNodeMath")
    tilt_mul.operation = "MULTIPLY"
    tilt_mul.inputs[1].default_value = 0.11  # subtle natural ~6 deg wind sway

    wind_rot_comb = gn.nodes.new("ShaderNodeCombineXYZ")
    rot_inst = gn.nodes.new("GeometryNodeRotateInstances")
    rot_inst.inputs["Local Space"].default_value = False

    gn.links.new(gi.outputs["Geometry"], dist.inputs["Mesh"])
    gn.links.new(dens_attr.outputs["Attribute"], dist.inputs["Density Factor"])

    gn.links.new(dist.outputs["Points"], inst.inputs["Points"])
    gn.links.new(col_info.outputs["Instances"], inst.inputs["Instance"])
    gn.links.new(rand_rot.outputs["Value"], comb_rot.inputs["Z"])
    gn.links.new(comb_rot.outputs["Vector"], inst.inputs["Rotation"])

    gn.links.new(dens_attr.outputs["Attribute"], dens_scale.inputs["Value"])
    gn.links.new(rand_sc.outputs["Value"], mul_sc.inputs[0])
    gn.links.new(dens_scale.outputs["Result"], mul_sc.inputs[1])
    gn.links.new(mul_sc.outputs["Value"], inst.inputs["Scale"])

    gn.links.new(pos.outputs["Position"], sep_pos.inputs["Vector"])
    gn.links.new(sep_pos.outputs["X"], mul_px.inputs[0])
    gn.links.new(sep_pos.outputs["Y"], mul_py.inputs[0])
    gn.links.new(wind_val.outputs[0], add_w1.inputs[0])
    gn.links.new(mul_px.outputs["Value"], add_w1.inputs[1])
    gn.links.new(add_w1.outputs["Value"], add_w2.inputs[0])
    gn.links.new(mul_py.outputs["Value"], add_w2.inputs[1])
    gn.links.new(add_w2.outputs["Value"], sin_w.inputs[0])
    gn.links.new(sin_w.outputs["Value"], tilt_mul.inputs[0])
    gn.links.new(tilt_mul.outputs["Value"], wind_rot_comb.inputs["X"])

    gn.links.new(inst.outputs["Instances"], rot_inst.inputs["Instances"])
    gn.links.new(wind_rot_comb.outputs["Vector"], rot_inst.inputs["Rotation"])
    gn.links.new(rot_inst.outputs["Instances"], go.inputs["Geometry"])

    return gn, wind_val


def _build_ground_and_grass(col: bpy.types.Collection, root: bpy.types.Object, mask_path: Path) -> bpy.types.Object:
    """Build textured courtyard ground mesh and dense Geometry Nodes 3D grass."""
    mat_ground = _make_ground_material(mask_path)

    # 1) Main courtyard ground mesh (20m x 20m matching ground_mask.png bounds)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    nx, ny = 96, 96
    grid = []
    for ix in range(nx + 1):
        u = ix / nx
        wx = GROUND_MIN_X + u * (GROUND_MAX_X - GROUND_MIN_X)
        row = []
        for iy in range(ny + 1):
            v = iy / ny
            wy = GROUND_MIN_Y + v * (GROUND_MAX_Y - GROUND_MIN_Y)
            # Keep hero work zone (x in [-2, 1.5], y in [-1, 2]) strictly flat at z=0.0
            fade = max(0.0, min(1.0, (math.hypot(wx, wy) - 2.2) * 0.4))
            wz = 0.012 * math.sin(wx * 0.7) * math.cos(wy * 0.6) * fade
            row.append(bm.verts.new((wx, wy, wz)))
        grid.append(row)

    for ix in range(nx):
        for iy in range(ny):
            f = bm.faces.new((grid[ix][iy], grid[ix + 1][iy], grid[ix + 1][iy + 1], grid[ix][iy + 1]))
            f.smooth = True
            uvs = [
                (ix / nx, iy / ny),
                ((ix + 1) / nx, iy / ny),
                ((ix + 1) / nx, (iy + 1) / ny),
                (ix / nx, (iy + 1) / ny),
            ]
            for loop, uv in zip(f.loops, uvs):
                loop[uv_layer].uv = uv

    g_mesh = bpy.data.meshes.new("CourtyardGround_Mesh")
    bm.to_mesh(g_mesh)
    bm.free()

    g_obj = bpy.data.objects.new("CourtyardGround", g_mesh)
    g_obj.data.materials.append(mat_ground)
    _link_obj(g_obj, col)
    g_obj.parent = root

    # 2) GrassEmitter covering visible courtyard region with baked vertex 'grass_density'
    mask_img = bpy.data.images.load(str(mask_path), check_existing=True)
    img_w, img_h = mask_img.size[0], mask_img.size[1]
    pixels = list(mask_img.pixels)

    bm_e = bmesh.new()
    dens_layer = bm_e.verts.layers.float.new("grass_density")
    ex0, ex1 = -4.8, 5.2
    ey0, ey1 = -3.8, 4.6
    enx, eny = 120, 100
    e_grid = []
    for ix in range(enx + 1):
        wx = ex0 + (ex1 - ex0) * ix / enx
        row = []
        for iy in range(eny + 1):
            wy = ey0 + (ey1 - ey0) * iy / eny
            v = bm_e.verts.new((wx, wy, 0.002))
            v[dens_layer] = _sample_mask_bilinear(pixels, img_w, img_h, wx, wy)
            row.append(v)
        e_grid.append(row)

    for ix in range(enx):
        for iy in range(eny):
            bm_e.faces.new((e_grid[ix][iy], e_grid[ix + 1][iy], e_grid[ix + 1][iy + 1], e_grid[ix][iy + 1]))

    e_mesh = bpy.data.meshes.new("GrassEmitter_Mesh")
    bm_e.to_mesh(e_mesh)
    bm_e.free()

    e_obj = bpy.data.objects.new("GrassEmitter", e_mesh)
    e_obj.show_instancer_for_render = False
    e_obj.show_instancer_for_viewport = False
    _link_obj(e_obj, col)
    e_obj.parent = root

    tuft_col = _create_grass_tuft_collection(col)
    gn, _ = _create_grass_geonodes(tuft_col)
    mod = e_obj.modifiers.new("GrassScatter", "NODES")
    mod.node_group = gn
    return e_obj


def _build_distant_hills(col: bpy.types.Collection, root: bpy.types.Object) -> None:
    """Build rolling sunlit green hills & road beyond the archway (y = 8m .. 130m)."""
    mat_hills = bpy.data.materials.new("DistantRollingHills")
    nt = mat_hills.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.88
    bsdf.inputs["Specular IOR Level"].default_value = 0.12

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.14
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.6

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.045, 0.165, 0.025, 1.0)
    e_mid = ramp.color_ramp.elements.new(0.55)
    e_mid.color = (0.115, 0.315, 0.045, 1.0)
    ramp.color_ramp.elements[2].position = 0.88
    ramp.color_ramp.elements[2].color = (0.185, 0.425, 0.065, 1.0)

    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    bm = bmesh.new()
    nx, ny = 48, 36
    x0, x1 = -65.0, 65.0
    y0, y1 = 8.5, 125.0
    grid = []
    for ix in range(nx + 1):
        wx = x0 + (x1 - x0) * ix / nx
        row = []
        for iy in range(ny + 1):
            t = iy / ny
            wy = y0 + (y1 - y0) * (t ** 1.3)
            # Rolling hills rising cleanly behind fort archway (never empty void!)
            base_rise = max(0.0, (wy - 14.0) * 0.16)
            waves = (
                2.8 * math.sin(wx * 0.08 + 0.5) * math.cos(wy * 0.07)
                + 1.6 * math.sin(wx * 0.19 - wy * 0.11)
                + 3.5 * math.exp(-((wx + 6.0) ** 2) / 280.0) * min(1.0, (wy - 18.0) / 35.0)
            )
            road_dip = 1.0 - 0.65 * math.exp(-((wx + 2.35) ** 2) / 4.5)
            wz = max(-0.2, (base_rise + waves * min(1.0, (wy - 10.0) / 14.0)) * road_dip)
            row.append(bm.verts.new((wx, wy, wz)))
        grid.append(row)

    for ix in range(nx):
        for iy in range(ny):
            f = bm.faces.new((grid[ix][iy], grid[ix + 1][iy], grid[ix + 1][iy + 1], grid[ix][iy + 1]))
            f.smooth = True

    mesh = bpy.data.meshes.new("DistantHills_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("DistantHills", mesh)
    obj.data.materials.append(mat_hills)
    _link_obj(obj, col)
    obj.parent = root


def _build_arch_sunbeam(col: bpy.types.Collection, root: bpy.types.Object) -> bpy.types.Object:
    """Build diagonal golden sunbeam volume/shafts streaming through the archway onto the path."""
    mat_beam = _make_sunbeam_material()
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    # Multiple nested feathered translucent beam sheets / flared prism from arch crown down to path
    # Arch top/mid (y=6.1, z=1.9..2.65) -> Courtyard path (y=2.2, z=0.05..0.55)
    for w_scale, z_off in ((1.0, 0.0), (0.68, 0.10), (0.45, -0.08)):
        n_segs = 10
        hw_top = 0.88 * w_scale
        hw_bot = 1.08 * w_scale
        for side_ang in (-0.32, 0.0, 0.32):
            cs, sn = math.cos(side_ang), math.sin(side_ang)
            prev_pair = None
            for i in range(n_segs + 1):
                v = i / n_segs
                cx = ARCH_CENTER.x + 0.45 * v
                cy = 6.25 - 4.05 * v
                cz = 2.05 - 1.92 * v + z_off
                hw = hw_top + (hw_bot - hw_top) * v
                dx = hw * cs
                dz = hw * sn * 0.45
                vl = bm.verts.new((cx - dx, cy, cz - dz))
                vr = bm.verts.new((cx + dx, cy, cz + dz))
                if prev_pair is not None:
                    f = bm.faces.new((prev_pair[0], prev_pair[1], vr, vl))
                    f.smooth = True
                    uvs = [(0.0, (i - 1) / n_segs), (1.0, (i - 1) / n_segs), (1.0, v), (0.0, v)]
                    for loop, uv in zip(f.loops, uvs):
                        loop[uv_layer].uv = uv
                prev_pair = (vl, vr)

    mesh = bpy.data.meshes.new("ArchSunbeam_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("ArchSunbeam", mesh)
    obj.data.materials.append(mat_beam)
    obj.visible_shadow = False
    _link_obj(obj, col)
    obj.parent = root
    return obj


def _build_sky_and_lighting(col: bpy.types.Collection, root: bpy.types.Object) -> None:
    """Create saturated blue sky world shader with fluffy clouds, warm Sun, sky fill & arch spot."""
    scene = bpy.context.scene
    world = bpy.data.worlds.get("FortSkyWorld")
    if world is None:
        world = bpy.data.worlds.new("FortSkyWorld")
    scene.world = world

    nt = world.node_tree
    nt.nodes.clear()
    out_w = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.05

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")

    # Sky blue gradient: #8fc2ec horizon -> #2e6ec8 zenith
    sky_ramp = nt.nodes.new("ShaderNodeValToRGB")
    sky_ramp.color_ramp.elements[0].position = 0.0
    sky_ramp.color_ramp.elements[0].color = (0.275, 0.535, 0.845, 1.0)
    sky_ramp.color_ramp.elements[1].position = 0.55
    sky_ramp.color_ramp.elements[1].color = (0.032, 0.155, 0.580, 1.0)  # ~#2e6ec8 sRGB

    # Soft fluffy procedural cumulus clouds projected onto upper sky dome
    div_z = nt.nodes.new("ShaderNodeMath")
    div_z.operation = "MAXIMUM"
    div_z.inputs[1].default_value = 0.14

    cloud_proj = nt.nodes.new("ShaderNodeVectorMath")
    cloud_proj.operation = "SCALE"

    inv_z = nt.nodes.new("ShaderNodeMath")
    inv_z.operation = "DIVIDE"
    inv_z.inputs[0].default_value = 1.0

    cloud_noise = nt.nodes.new("ShaderNodeTexNoise")
    cloud_noise.inputs["Scale"].default_value = 0.65
    cloud_noise.inputs["Detail"].default_value = 6.0
    cloud_noise.inputs["Roughness"].default_value = 0.58

    cloud_ramp = nt.nodes.new("ShaderNodeValToRGB")
    cloud_ramp.color_ramp.elements[0].position = 0.48
    cloud_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cloud_ramp.color_ramp.elements[1].position = 0.72
    cloud_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

    # Fade clouds near horizon & ground
    horiz_fade = nt.nodes.new("ShaderNodeMapRange")
    horiz_fade.inputs["From Min"].default_value = 0.04
    horiz_fade.inputs["From Max"].default_value = 0.25

    cloud_fac = nt.nodes.new("ShaderNodeMath")
    cloud_fac.operation = "MULTIPLY"

    cloud_mix = nt.nodes.new("ShaderNodeMix")
    cloud_mix.data_type = "RGBA"
    cloud_mix.inputs["B"].default_value = (0.94, 0.96, 1.0, 1.0)

    nt.links.new(tex_coord.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], sky_ramp.inputs["Fac"])
    nt.links.new(sep.outputs["Z"], div_z.inputs[0])
    nt.links.new(div_z.outputs["Value"], inv_z.inputs[1])
    nt.links.new(tex_coord.outputs["Generated"], cloud_proj.inputs[0])
    nt.links.new(inv_z.outputs["Value"], cloud_proj.inputs["Scale"])
    nt.links.new(cloud_proj.outputs["Vector"], cloud_noise.inputs["Vector"])
    nt.links.new(cloud_noise.outputs["Fac"], cloud_ramp.inputs["Fac"])
    nt.links.new(sep.outputs["Z"], horiz_fade.inputs["Value"])
    nt.links.new(cloud_ramp.outputs["Color"], cloud_fac.inputs[0])
    nt.links.new(horiz_fade.outputs["Result"], cloud_fac.inputs[1])
    nt.links.new(cloud_fac.outputs["Value"], cloud_mix.inputs["Factor"])
    nt.links.new(sky_ramp.outputs["Color"], cloud_mix.inputs["A"])
    nt.links.new(cloud_mix.outputs["Result"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out_w.inputs["Surface"])

    # Warm directional Sun light (color=(1.0, 0.95, 0.86), energy=3.8, angle=2.5 deg)
    sun_data = bpy.data.lights.new("CourtyardSun", type="SUN")
    sun_data.color = (1.0, 0.95, 0.86)
    sun_data.energy = 3.8
    sun_data.angle = math.radians(2.5)
    sun_obj = bpy.data.objects.new("CourtyardSun", sun_data)
    sun_dir = Vector((-0.42, 0.62, -0.68)).normalized()
    sun_obj.rotation_euler = sun_dir.to_track_quat("-Z", "Y").to_euler()
    _link_obj(sun_obj, col)
    sun_obj.parent = root

    # Gentle blue sky fill / bounce light
    fill_data = bpy.data.lights.new("SkyFillLight", type="AREA")
    fill_data.color = (0.64, 0.82, 1.0)
    fill_data.energy = 115.0
    fill_data.size = 6.0
    fill_obj = bpy.data.objects.new("SkyFillLight", fill_data)
    fill_obj.location = (-2.5, -3.5, 4.5)
    fill_dir = Vector((-0.5, 2.5, 1.5)) - fill_obj.location
    fill_obj.rotation_euler = fill_dir.to_track_quat("-Z", "Y").to_euler()
    _link_obj(fill_obj, col)
    fill_obj.parent = root

    # Warm golden Spot light streaming through archway onto dirt path
    arch_spot_data = bpy.data.lights.new("ArchSunbeamSpot", type="SPOT")
    arch_spot_data.color = (1.0, 0.83, 0.48)
    arch_spot_data.energy = 680.0
    arch_spot_data.spot_size = math.radians(46.0)
    arch_spot_data.spot_blend = 0.55
    arch_spot_data.shadow_soft_size = 0.35
    arch_spot = bpy.data.objects.new("ArchSunbeamSpot", arch_spot_data)
    arch_spot.location = (ARCH_CENTER.x - 0.15, 7.35, 3.35)
    spot_dir = Vector((-1.75, 2.15, 0.0)) - arch_spot.location
    arch_spot.rotation_euler = spot_dir.to_track_quat("-Z", "Y").to_euler()
    _link_obj(arch_spot, col)
    arch_spot.parent = root


# ---------------------------------------------------------------------------
# Public Entrypoints
# ---------------------------------------------------------------------------

def build_fort_courtyard(collection: bpy.types.Collection | None = None) -> bpy.types.Object:
    """Build the complete Fort Courtyard Set and return its root object."""
    tex_paths = _ensure_textures_exist()
    col = collection if collection is not None else _ensure_collection("FortCourtyard")

    root = bpy.data.objects.new("FortCourtyard", None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 0.5
    _link_obj(root, col)

    _build_fortress_walls(col, root)
    _build_watchtower(col, root)
    _build_banners(col, root, tex_paths["banner_tiger"])
    _build_ground_and_grass(col, root, tex_paths["ground_mask"])
    _build_distant_hills(col, root)
    _build_arch_sunbeam(col, root)
    _build_sky_and_lighting(col, root)

    return root


def animate_courtyard(set_rig: bpy.types.Object, frame: float) -> None:
    """Animate gentle banner wind wave and subtle grass wind ripple for ``frame``."""
    phase = float(frame) * (2.0 * math.pi / 72.0)
    targets = [set_rig, *list(set_rig.children_recursive)]
    for obj in targets:
        for mod in obj.modifiers:
            if mod.type == "NODES" and mod.node_group is not None:
                val_node = mod.node_group.nodes.get("WindPhase")
                if val_node is not None:
                    val_node.outputs[0].default_value = phase
                    obj.update_tag()


def _render_preview(out_path: Path) -> None:
    """Render a standalone 1080x1920 preview of the Fort Courtyard Set."""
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

    set_rig = build_fort_courtyard(scene.collection)
    animate_courtyard(set_rig, 15)

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 30.0
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    cam_obj.location = (-0.78, -3.20, 1.48)
    look_dir = Vector((-1.25, 4.10, 2.75)) - cam_obj.location
    cam_obj.rotation_euler = look_dir.to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    t0 = time.perf_counter()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.render.render(write_still=True)
    dt = time.perf_counter() - t0
    print(f"FortCourtyard preview rendered to {out_path} in {dt:.3f}s")


def main() -> int:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Build or preview Fort Courtyard Set")
    parser.add_argument("--preview", type=Path, help="Output PNG path for standalone preview")
    args = parser.parse_args(argv)
    if args.preview:
        _render_preview(args.preview.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
