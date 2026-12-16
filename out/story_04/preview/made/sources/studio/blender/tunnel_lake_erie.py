"""Asset: tunnel_lake_erie, 1916 Lake Erie waterworks disaster set.

Supports all five visual configurations required by story_04:
    "lake_night"      Wide moonlit night Lake Erie water surface, distant illuminated intake crib,
                      and subsurface cross-section showing vertical shaft beneath lakebed (s12).
    "portal_staging"  Lantern-lit staging platform & boardwalk outside the brick-arched tunnel mouth
                      with mine rails, headframe timbers, hanging oil lanterns, and wooden crate
                      for staging safety hoods (s01, s02, s17-s21, s34).
    "tunnel_intact"   Cramped arched dark brick underground passage with repeating arch ribs, timber
                      struts, mine rails & sleepers, hanging lanterns, and damp clay heading wall
                      with animated cracking natural-gas fissure (s13, s30, s33).
    "tunnel_rubble"   Post-explosion scorched tunnel passage with fallen splintered timbers, clay/brick
                      rubble heaps, blast jolt animation, and tilted glowing floor lantern (s14, s15,
                      s31, s32).
    "tunnel_cutaway"  Open-front architectural cross-section of the brick-arched tunnel revealing the
                      floor rails, upper ceiling arch, and pale-blue clean floor air zone strip for
                      Mechanism Shots (s22-s29).

Place settings:
    mode          "lake_night" | "portal_staging" | "tunnel_intact" | "tunnel_rubble" | "tunnel_cutaway"
                  (also accepts descriptive names containing those terms)
    light         "night" (default night/tunnel), "dawn" (warm sunrise light for s01/s34), or "cutaway"
    crack         keys: 0.0..1.0 fissure opening & broken clay chunks at heading ("tunnel_intact")
    blast         keys: 0.0..1.0 post-explosion jolt settling falling timbers ("tunnel_rubble")
    lanterns      keys: multiplier for warm oil lantern energy (e.g. dimming in s15)
    contacts      [[x, y, z, size], ...]: soft contact shadow decals on floor/boardwalk

Publishes empties (updated every frame):
    <name>.mouth        <name>.crate_top     <name>.fissure
    <name>.spark_spot   <name>.lantern
"""

import math
import random

import bpy
from mathutils import Matrix, Vector

import common as c
import workshop_parts as w


def _normalize_mode(raw):
    text = str(raw or "tunnel_intact").lower().replace("-", "_").replace(" ", "_")
    if "lake" in text or "crib" in text:
        return "lake_night"
    if "portal" in text or "staging" in text:
        return "portal_staging"
    if "cut" in text or "section" in text:
        return "tunnel_cutaway"
    if "rubble" in text or "blast" in text:
        return "tunnel_rubble"
    return "tunnel_intact"


def _quad(verts, mat, uv_scale=(1.0, 1.0), name="quad", parent=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], [tuple(range(len(verts)))])
    mesh.materials.append(mat)
    layer = mesh.uv_layers.new()
    su, sv = uv_scale
    if len(verts) == 4:
        uvs = [(0, 0), (su, 0), (su, sv), (0, sv)]
    else:
        uvs = [(0, 0), (su, 0), (su * 0.5, sv)]
    for loop, uv in zip(layer.data, uvs):
        loop.uv = uv
    mesh.update()
    return c.link(bpy.data.objects.new(name, mesh), parent)


def _setup_world_and_light(name, mode, light_style):
    scene = bpy.context.scene
    world = bpy.data.worlds.new(f"{name}_world")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]

    if light_style == "fire_blast":
        bg.inputs["Color"].default_value = c.rgb("321108")
        bg.inputs["Strength"].default_value = 0.85
        sun_col, sun_en = (1.0, 0.56, 0.18), 3.6
        fill_col, fill_en = (1.0, 0.62, 0.24), 165.0
    elif light_style == "cold_tunnel":
        bg.inputs["Color"].default_value = c.rgb("0d1c30")
        bg.inputs["Strength"].default_value = 0.55
        sun_col, sun_en = (0.58, 0.82, 1.0), 1.55
        fill_col, fill_en = (0.64, 0.86, 1.0), 82.0
    elif light_style == "xray_blueprint":
        bg.inputs["Color"].default_value = c.rgb("16263d")
        bg.inputs["Strength"].default_value = 0.78
        sun_col, sun_en = (0.94, 0.97, 1.0), 2.15
        fill_col, fill_en = (0.90, 0.96, 1.0), 145.0
    elif light_style in ("dawn", "golden_dawn"):
        bg.inputs["Color"].default_value = c.rgb("a88a88")
        bg.inputs["Strength"].default_value = 1.05
        sun_col, sun_en = (1.0, 0.84, 0.60), 2.9
        fill_col, fill_en = (1.0, 0.94, 0.86), 105.0
    elif mode == "lake_night" or (mode == "portal_staging" and light_style == "night"):
        bg.inputs["Color"].default_value = c.rgb("0d1629")
        bg.inputs["Strength"].default_value = 0.72
        sun_col, sun_en = (0.62, 0.78, 1.0), 1.65
        fill_col, fill_en = (0.82, 0.90, 1.0), 92.0
    elif mode == "tunnel_cutaway":
        bg.inputs["Color"].default_value = c.rgb("1a1b24")
        bg.inputs["Strength"].default_value = 0.65
        sun_col, sun_en = (0.90, 0.94, 1.0), 1.85
        fill_col, fill_en = (0.96, 0.94, 0.90), 118.0
    else:
        bg.inputs["Color"].default_value = c.rgb("161214")
        bg.inputs["Strength"].default_value = 0.48
        sun_col, sun_en = (1.0, 0.84, 0.64), 1.25
        fill_col, fill_en = (0.96, 0.90, 0.84), 76.0

    sun = bpy.data.lights.new(f"{name}_key_sun", "SUN")
    sun.color, sun.energy = sun_col, sun_en
    sun.angle = math.radians(16)
    s_obj = c.link(bpy.data.objects.new(f"{name}_key_sun", sun))
    s_obj.rotation_euler = (math.radians(48), math.radians(-18), math.radians(22))

    # Dramatic keyed front fill so characters & hero props pop against backgrounds
    fill = bpy.data.lights.new(f"{name}_fill_area", "AREA")
    fill.color = fill_col
    fill.energy = fill_en
    fill.size = 5.5
    fill.use_shadow = False
    f_obj = c.link(bpy.data.objects.new(f"{name}_fill_area", fill))
    f_obj.location = (-0.6, -4.4, 2.3)
    f_obj.rotation_euler = (math.radians(78), 0, 0)


def _lantern(name, loc, metal_mat, glass_mat, glow_mat, parent, tilt_deg=0.0, energy=52.0):
    root = c.empty(name, loc, parent)
    root.rotation_euler = (math.radians(tilt_deg), math.radians(tilt_deg * 0.4), 0)
    cap = c.cylinder(f"{name}_cap", 0.055, 0.032, (0, 0, 0.14), metal_mat, root, segments=14)
    c.hull(cap, 0.003)
    globe = c.cylinder(f"{name}_globe", 0.048, 0.11, (0, 0, 0.065), glass_mat, root, segments=16)
    c.hull(globe, 0.003)
    base = c.cylinder(f"{name}_base", 0.058, 0.036, (0, 0, 0.0), metal_mat, root, segments=14)
    c.hull(base, 0.003)
    halo = c.card(f"{name}_halo", 0.42, 0.42, glow_mat, root, location=(0, -0.04, 0.07))
    halo.visible_shadow = False

    pt = bpy.data.lights.new(f"{name}_light", "POINT")
    pt.color, pt.energy, pt.shadow_soft_size = (1.0, 0.72, 0.34), energy, 0.16
    pt.use_shadow = False
    pt_obj = c.link(bpy.data.objects.new(f"{name}_light", pt), root)
    pt_obj.location = (0, -0.05, 0.07)
    return root, pt


def _build_rails(name, y0, y1, z_floor, timber_mat, iron_mat, parent, recessed=False):
    """Narrow-gauge mine sleepers & twin steel rails along the Y axis."""
    sleepers = []
    sl_h = 0.022 if recessed else 0.045
    sl_z = z_floor + (0.011 if recessed else 0.022)
    rail_h = 0.024 if recessed else 0.042
    rail_z = z_floor + (0.028 if recessed else 0.052)
    y = y0 + 0.18
    while y <= y1 - 0.1:
        sleepers.append(((0.98, 0.11, sl_h), (0.0, y, sl_z), (0, 0, 0)))
        y += 0.42
    if sleepers:
        sl = c.merged_boxes(f"{name}_sleepers", sleepers, timber_mat, parent, bevel=0.004)
        c.hull(sl, 0.0035)
    for sx in (-0.33, 0.33):
        rail = w.inked_box(f"{name}_rail_{sx:+.1f}", (0.032, y1 - y0, rail_h),
                           (sx, (y0 + y1) * 0.5, rail_z), iron_mat, parent, bevel=0.003, ink=0.003)
        rail.visible_shadow = False


def _build_arch_tunnel(name, y0, y1, radius, wall_h, brick_mat, floor_mat, timber_mat, rib_step=1.8, parent=None):
    """Brick-vaulted arch tunnel shell running along Y from y0 to y1 with timber arch ribs."""
    root = c.empty(name, parent=parent)
    length = y1 - y0
    # Curved vaulted roof + side brick walls (14 angular arch steps)
    steps = 14
    n_y = max(4, int(length / 0.9))
    verts, faces, uvs = [], [], []
    profile = [(-radius, 0.0), (-radius, wall_h)]
    for i in range(steps + 1):
        a = math.pi * (1.0 - i / steps)
        profile.append((radius * math.cos(a), wall_h + radius * math.sin(a)))
    profile.append((radius, 0.0))

    n_p = len(profile)
    for iy in range(n_y + 1):
        y = y0 + length * (iy / n_y)
        for px, pz in profile:
            verts.append((px, y, pz))
    # Reverse winding so normals point inward into the tunnel!
    for iy in range(n_y):
        v_len = (y0 + length * (iy / n_y)) * 0.45
        v_nxt = (y0 + length * ((iy + 1) / n_y)) * 0.45
        for ip in range(n_p - 1):
            a = iy * n_p + ip
            b = iy * n_p + ip + 1
            d = (iy + 1) * n_p + ip + 1
            e = (iy + 1) * n_p + ip
            faces.append((a, e, d, b))
            u0, u1 = ip / (n_p - 1) * 3.0, (ip + 1) / (n_p - 1) * 3.0
            uvs.extend([(u0, v_len), (u0, v_nxt), (u1, v_nxt), (u1, v_len)])

    mesh = bpy.data.meshes.new(f"{name}_vault")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(brick_mat)
    layer = mesh.uv_layers.new()
    for poly, idx_uv in zip(mesh.polygons, range(0, len(uvs), 4)):
        poly.use_smooth = True
        for loop, uv in zip(poly.loop_indices, uvs[idx_uv:idx_uv + 4]):
            layer.data[loop].uv = uv
    mesh.update()
    vault = c.link(bpy.data.objects.new(f"{name}_vault", mesh), root)
    vault.visible_shadow = False

    # Tunnel brick floor
    _quad([(-radius, y0, 0), (radius, y0, 0), (radius, y1, 0), (-radius, y1, 0)],
          floor_mat, (2.2, max(1.0, length * 0.55)), f"{name}_floor", root)

    # Repeating heavy timber shoring posts & overhead arch collar beams
    posts = []
    ry = y0 + 0.55
    while ry < y1 - 0.35:
        for sx in (-1, 1):
            px = sx * (radius - 0.14)
            posts.append(((0.15, 0.16, wall_h + 0.15), (px, ry, (wall_h + 0.15) * 0.5), (0, 0, 0)))
            posts.append(((0.13, 0.14, 0.72), (px - sx * 0.28, ry, wall_h + 0.35), (0, sx * math.radians(44), 0)))
        posts.append(((radius * 1.48, 0.16, 0.16), (0, ry, wall_h + radius * 0.68), (0, 0, 0)))
        ry += rib_step
    if posts:
        shoring = c.merged_boxes(f"{name}_shoring", posts, timber_mat, root, bevel=0.008)
        c.hull(shoring, 0.005)
    return root


def _build_lake_night(name, textures, mats):
    """Mode 1 (s12): Full 3D Lake Erie night surface, 3D intake crib pier & brick subterranean tunnel diorama."""
    root = c.empty(f"{name}_lake_root")
    sky = c.card(f"{name}_sky", 24.0, 14.0, w.flat(f"{name}_sky_n", textures / "tunnel_lake_erie_sky_night.png"),
                 root, location=(0, 18.0, 6.2))
    sky.visible_shadow = False
    moon = c.card(f"{name}_moon", 1.7, 1.7, w.flat(f"{name}_moon", textures / "tunnel_lake_erie_moon.png", blended=True),
                  root, location=(-1.4, 17.5, 6.2))
    moon.visible_shadow = False

    # Rolling dark Lake Erie water surface (z = 1.55) + 3D stone lakebed sill & moon shimmer
    water_z = 1.55
    _quad([(-10, 3.15, water_z), (10, 3.15, water_z), (10, 17.0, water_z), (-10, 17.0, water_z)],
          mats["water"], (5.5, 5.5), f"{name}_water", root)
    beam = c.card(f"{name}_moonbeam", 2.4, 11.0, w.flat(f"{name}_beam", textures / "tunnel_lake_erie_moonbeam.png", blended=True),
                  root, location=(-0.6, 10.2, water_z + 0.012))
    beam.rotation_euler = (math.radians(90), 0, 0)
    beam.visible_shadow = False

    # 3D Cleveland waterworks intake crib sitting solidly ON a stone caisson pier at water surface (zero shaft overlapping windows!)
    stone_mat = w.picture(f"{name}_crib_stone", textures / "tunnel_lake_erie_floor.png", rough=0.86, glow=0.18)
    wood_mat = mats["timber"]
    glow_win = c.flat_material(f"{name}_crib_win", "ffd278")
    crib_x, crib_y = 0.15, 6.2
    w.inked_box(f"{name}_crib_pier", (1.65, 1.45, 0.44), (crib_x, crib_y, water_z + 0.14), stone_mat, root, bevel=0.015, ink=0.010)
    w.inked_box(f"{name}_crib_house", (1.30, 1.10, 0.62), (crib_x, crib_y, water_z + 0.64), mats["brick"], root, bevel=0.012, ink=0.008)
    # Conical lighthouse roof + cupola + glowing windows high above pier deck
    roof = c.cylinder(f"{name}_crib_roof", 0.88, 0.42, (crib_x, crib_y, water_z + 1.12), wood_mat, root, segments=6, radius2=0.14)
    c.hull(roof, 0.008)
    w.inked_box(f"{name}_crib_beacon", (0.28, 0.28, 0.24), (crib_x, crib_y, water_z + 1.44), glow_win, root, bevel=0.008, ink=0.005)
    for wx in (-0.34, 0.0, 0.34):
        w.inked_box(f"{name}_crib_win_{wx:+.1f}", (0.18, 0.04, 0.22), (crib_x + wx, crib_y - 0.56, water_z + 0.66),
                    glow_win, root, bevel=0.004, ink=0.004)

    # Underwater cutaway water slab (y = 3.10, z = 0.22..1.55) with rich deep indigo water tint
    water_cut = w.picture(f"{name}_water_wall", textures / "tunnel_lake_erie_water.png", rough=0.45, glow=0.32)
    _quad([(-6.5, 3.12, 0.24), (-0.34, 3.12, 0.24), (-0.34, 3.12, water_z), (-6.5, 3.12, water_z)],
          water_cut, (3.0, 1.2), f"{name}_sub_water_l", root)
    _quad([(0.64, 3.12, 0.24), (6.5, 3.12, 0.24), (6.5, 3.12, water_z), (0.64, 3.12, water_z)],
          water_cut, (3.0, 1.2), f"{name}_sub_water_r", root)

    # 3D geological rock & clay cutaway ledges left/right flanking vertical brick intake shaft (z = -0.92..0.28)
    strata_mat = w.picture(f"{name}_strata_clay", textures / "tunnel_lake_erie_clay.png", rough=0.88, glow=0.22)
    shale_mat = w.picture(f"{name}_strata_shale", textures / "tunnel_lake_erie_floor.png", rough=0.88, glow=0.18)
    _quad([(-5.5, 2.75, -0.15), (-0.34, 2.75, -0.15), (-0.34, 2.75, 0.28), (-5.5, 2.75, 0.28)],
          strata_mat, (2.6, 0.45), f"{name}_strata_top_l", root)
    _quad([(0.64, 2.75, -0.15), (5.5, 2.75, -0.15), (5.5, 2.75, 0.28), (0.64, 2.75, 0.28)],
          strata_mat, (2.6, 0.45), f"{name}_strata_top_r", root)
    _quad([(-5.5, 2.78, -0.92), (-0.34, 2.78, -0.92), (-0.34, 2.78, -0.15), (-5.5, 2.78, -0.15)],
          shale_mat, (3.2, 0.75), f"{name}_strata_low_l", root)
    _quad([(0.64, 2.78, -0.92), (5.5, 2.78, -0.92), (5.5, 2.78, -0.15), (0.64, 2.78, -0.15)],
          shale_mat, (3.2, 0.75), f"{name}_strata_low_r", root)
    for idx_b, (sz_b, loc_b) in enumerate((
        ((3.4, 0.45, 0.10), (-2.05, 2.95, 0.24)), ((3.4, 0.45, 0.10), (2.35, 2.95, 0.24)),
        ((3.4, 0.48, 0.10), (-2.05, 2.95, -0.15)), ((3.4, 0.48, 0.10), (2.35, 2.95, -0.15)),
    )):
        w.inked_box(f"{name}_strata_ledge_{idx_b}", sz_b, loc_b, wood_mat if loc_b[2] < 0 else stone_mat, root, bevel=0.015, ink=0.008)
    # 3D cobbled lakebed boulders along silt floor (z = 0.26)
    rng = random.Random(19169)
    for idx in range(10):
        bx = rng.uniform(-2.8, 2.8)
        if abs(bx - crib_x) < 0.55:
            continue
        w.inked_box(f"{name}_pebble_{idx}", (rng.uniform(0.18, 0.36), 0.28, 0.12),
                    (bx, 2.95, 0.26), stone_mat, root, bevel=0.018, ink=0.005, rotation=(0, 0, rng.random()))

    # Brick vertical intake shaft descending cleanly FROM beneath stone pier (z = -0.75..1.48, leaving crib unobstructed!)
    cut_brick = w.picture(f"{name}_cut_brick", textures / "tunnel_lake_erie_brick.png", rough=0.78, glow=0.22)
    shaft = c.cylinder(f"{name}_sub_shaft", 0.34, 2.38, (crib_x, 2.92, 0.34), cut_brick, root, segments=20)
    c.hull(shaft, 0.012)
    # Recessed black shaft interior core
    w.inked_box(f"{name}_shaft_bore", (0.28, 0.16, 2.20), (crib_x, 2.66, 0.28),
                c.flat_material(f"{name}_shaft_in", "141010"), root, bevel=0.005, ink=0.006)

    # Open-front 3D subterranean brick-arched tunnel along X (z = -2.18 .. -0.92, y = 2.65 .. 3.55)
    tun_y_f, tun_y_b, tun_z0, tun_zh = 2.60, 3.55, -2.18, -0.92
    _quad([(-4.5, tun_y_b, tun_z0), (4.5, tun_y_b, tun_z0), (4.5, tun_y_b, tun_zh), (-4.5, tun_y_b, tun_zh)],
          cut_brick, (3.8, 1.2), f"{name}_sub_tun_back", root)
    _quad([(-4.5, tun_y_f, tun_z0), (4.5, tun_y_f, tun_z0), (4.5, tun_y_b, tun_z0), (-4.5, tun_y_b, tun_z0)],
          mats["floor"], (3.6, 1.0), f"{name}_sub_tun_floor", root)
    # Upper cutaway ceiling brick header & heavy timber shoring ribs + narrow floor rail inside deep tunnel
    # Upper cutaway brick vault ceiling + semicircular brick collar framing shaft-tunnel T-junction
    w.inked_box(f"{name}_sub_tun_arch", (9.0, 0.95, 0.24), (0.0, 3.08, tun_zh + 0.14), cut_brick, root, bevel=0.01, ink=0.008)
    collar_r = 0.72
    for idx_v in range(8):
        a0 = (idx_v / 8) * math.pi
        a1 = ((idx_v + 1) / 8) * math.pi
        ax0, az0 = crib_x + collar_r * math.cos(a0), tun_z0 + 0.65 + collar_r * math.sin(a0)
        ax1, az1 = crib_x + collar_r * math.cos(a1), tun_z0 + 0.65 + collar_r * math.sin(a1)
        _quad([(ax0, tun_y_f - 0.02, az0), (ax1, tun_y_f - 0.02, az1),
               (crib_x + (collar_r + 0.24) * math.cos(a1), tun_y_f - 0.02, tun_z0 + 0.65 + (collar_r + 0.24) * math.sin(a1)),
               (crib_x + (collar_r + 0.24) * math.cos(a0), tun_y_f - 0.02, tun_z0 + 0.65 + (collar_r + 0.24) * math.sin(a0))],
              cut_brick, (0.3, 0.3), f"{name}_sub_collar_{idx_v}", root)
    # Deep bedrock strata cutaway extending past z=-5.5 so bottom third never exposes dark navy void
    bed_dark = c.flat_material(f"{name}_bed_deep", "242024")
    _quad([(-6.5, 2.58, -5.6), (6.5, 2.58, -5.6), (6.5, 2.58, tun_z0 + 0.02), (-6.5, 2.58, tun_z0 + 0.02)],
          shale_mat, (4.2, 2.2), f"{name}_bedrock_wall", root)
    _quad([(-6.5, 2.54, -5.6), (6.5, 2.54, -5.6), (6.5, 2.54, -3.5), (-6.5, 2.54, -3.5)],
          bed_dark, (1.0, 1.0), f"{name}_bedrock_deep", root)
    for bz in (-2.24, -2.95, -3.72, -4.48):
        w.inked_box(f"{name}_bed_seam_{abs(bz):.2f}", (11.0, 0.42, 0.11), (0.0, 2.75, bz),
                    stone_mat, root, bevel=0.015, ink=0.008)
    for tx in (-2.6, -1.3, 0.85, 2.2):
        w.inked_box(f"{name}_sub_post_{tx:+.1f}", (0.14, 0.14, tun_zh - tun_z0), (tx, 2.75, (tun_z0 + tun_zh) * 0.5),
                    wood_mat, root, bevel=0.006, ink=0.005)
    w.inked_box(f"{name}_sub_rail", (8.8, 0.08, 0.06), (0.0, 2.95, tun_z0 + 0.03), mats["iron"], root, bevel=0.004, ink=0.003)

    glow_mat = w.flat(f"{name}_lglow", textures / "tunnel_lake_erie_lantern_glow.png", blended=True)
    sub_lights = []
    for k, lx in enumerate((-1.95, -0.65, 1.55)):
        _, pt_s = _lantern(f"{name}_sub_lantern_{k}", (lx, 2.86, tun_zh - 0.18), mats["iron"], mats["glass"], glow_mat, root, energy=52.0)
        sub_lights.append(pt_s)

    sub_fill = bpy.data.lights.new(f"{name}_sub_fill", "AREA")
    sub_fill.color, sub_fill.energy, sub_fill.size = (0.76, 0.84, 1.0), 82.0, 5.0
    sub_fill.use_shadow = False
    sf_obj = c.link(bpy.data.objects.new(f"{name}_sub_fill", sub_fill), root)
    sf_obj.location = (0.0, 0.2, 0.2)
    sf_obj.rotation_euler = (math.radians(82), 0, 0)

    lantern_glow = bpy.data.lights.new(f"{name}_crib_beacon", "POINT")
    lantern_glow.color, lantern_glow.energy, lantern_glow.shadow_soft_size = (1.0, 0.72, 0.3), 140.0, 0.4
    lantern_glow.use_shadow = False
    c.link(bpy.data.objects.new(f"{name}_crib_beacon", lantern_glow), root).location = (crib_x, crib_y - 0.8, water_z + 1.2)
    return root, beam, [lantern_glow, *sub_lights], []


def _build_portal_staging(name, textures, mats, light_style):
    """Mode 2 (s01, s02, s17-21, s34): Shaft portal staging area, boardwalk, rails, crate & tunnel mouth."""
    root = c.empty(f"{name}_portal_root")
    sky_file = "tunnel_lake_erie_sky_dawn.png" if light_style == "dawn" else "tunnel_lake_erie_sky_night.png"
    sky = c.card(f"{name}_sky", 24.0, 14.0, w.flat(f"{name}_sky_p", textures / sky_file),
                 root, location=(0, 15.0, 5.2))
    sky.visible_shadow = False

    # Foreground wooden staging boardwalk (z = 0.0, -5.0..+1.1 m) + backdrop retaining wall around arch
    _quad([(-8.0, -5.5, 0), (8.0, -5.5, 0), (8.0, 1.2, 0), (-8.0, 1.2, 0)],
          mats["boardwalk"], (4.0, 2.6), f"{name}_boardwalk", root)
    _build_rails(name, -3.5, 7.2, 0.0, mats["timber"], mats["iron"], root, recessed=True)

    # Recessed tunnel inside behind portal (y = 1.0 .. 7.5 m)
    _build_arch_tunnel(f"{name}_portal_inner", 1.0, 7.5, 1.52, 1.45,
                       mats["brick"], mats["floor"], mats["timber"], rib_step=1.7, parent=root)

    # Masonry portal face cheeks, arch spandrels & lintel around tunnel opening (at y = 1.0)
    arch_r, wall_h = 1.52, 1.45
    _quad([(-8.0, 1.0, 0), (-arch_r, 1.0, 0), (-arch_r, 1.0, 4.6), (-8.0, 1.0, 4.6)],
          mats["brick"], (2.5, 2.2), f"{name}_portal_wall_l", root)
    _quad([(arch_r, 1.0, 0), (8.0, 1.0, 0), (8.0, 1.0, 4.6), (arch_r, 1.0, 4.6)],
          mats["brick"], (2.5, 2.2), f"{name}_portal_wall_r", root)
    _quad([(-arch_r, 1.0, wall_h + arch_r - 0.08), (arch_r, 1.0, wall_h + arch_r - 0.08),
           (arch_r, 1.0, 4.6), (-arch_r, 1.0, 4.6)], mats["brick"], (1.4, 0.9), f"{name}_portal_lintel", root)
    top_sp = wall_h + arch_r + 0.04
    for i in range(10):
        a0 = (i / 10) * (math.pi * 0.5)
        a1 = ((i + 1) / 10) * (math.pi * 0.5)
        px0, pz0 = arch_r * math.cos(a0), wall_h + arch_r * math.sin(a0)
        px1, pz1 = arch_r * math.cos(a1), wall_h + arch_r * math.sin(a1)
        _quad([(px0, 1.005, pz0), (arch_r, 1.005, top_sp), (px1, 1.005, top_sp), (px1, 1.005, pz1)],
              mats["brick"], (0.35, 0.35), f"{name}_spandrel_r_{i}", root)
        _quad([(-px1, 1.005, pz1), (-px1, 1.005, top_sp), (-arch_r, 1.005, top_sp), (-px0, 1.005, pz0)],
              mats["brick"], (0.35, 0.35), f"{name}_spandrel_l_{i}", root)

    # Heavy timber portal headframe & keystone arch posts
    beam = w.inked_box(f"{name}_headbeam", (3.65, 0.24, 0.26), (0.0, 0.94, wall_h + arch_r + 0.02),
                       mats["timber"], root, bevel=0.01, ink=0.006)
    for sx in (-1.60, 1.60):
        w.inked_box(f"{name}_post_{sx:+.1f}", (0.24, 0.24, wall_h + arch_r + 0.1),
                    (sx, 0.94, (wall_h + arch_r + 0.1) * 0.5), mats["timber"], root, bevel=0.01, ink=0.006)

    # Wooden staging crate pushed cleanly to the outer wings so staging characters have clear floor room
    w.inked_box(f"{name}_stage_crate", (0.76, 0.56, 0.54), (1.48, 0.25, 0.27),
                mats["crate"], root, bevel=0.01, ink=0.006)
    w.inked_box(f"{name}_stage_crate_2", (0.58, 0.48, 0.44), (-1.45, 0.38, 0.22),
                mats["crate"], root, bevel=0.01, ink=0.006)

    # Hanging oil lanterns outer/higher on posts so they never crown foreground speakers
    glow_mat = w.flat(f"{name}_lglow", textures / "tunnel_lake_erie_lantern_glow.png", blended=True)
    lights = []
    for k, loc, en in ((0, (-1.66, 0.85, 2.38), 64.0), (1, (1.66, 0.85, 2.38), 64.0), (2, (-0.95, 2.8, 2.05), 44.0)):
        _, pt = _lantern(f"{name}_lantern_{k}", loc, mats["iron"], mats["glass"], glow_mat, root, energy=en)
        lights.append((pt, en))

    # Warm portal interior light vs moody dark smoke depth backdrop
    end_col = "8e6e54" if light_style in ("dawn", "golden_dawn") else "1c1514"
    end_cap = _quad([(-1.6, 7.45, 0), (1.6, 7.45, 0), (1.6, 7.45, 3.1), (-1.6, 7.45, 3.1)],
                    c.flat_material(f"{name}_end_dark", end_col),
                    (1, 1), f"{name}_portal_end", root)
    end_cap.visible_shadow = False
    return root, beam, lights, []


def _build_tunnel_passage(name, textures, mats, rubble_mode):
    """Modes 3 & 4: Intact clay-heading tunnel (s13, s30, s33) & post-blast rubble tunnel (s14, s15, s31, s32)."""
    root = c.empty(f"{name}_tunnel_root")
    brick_mat = mats["brick_scorch"] if rubble_mode else mats["brick"]
    _build_arch_tunnel(f"{name}_main_tun", -4.2, 8.4, 1.65, 1.48, brick_mat, mats["floor"], mats["timber"],
                       rib_step=1.65, parent=root)
    _build_rails(name, -4.0, 6.2, 0.0, mats["timber"], mats["iron"], root)

    # Clay excavation face wall at y = 6.2 m
    _quad([(-1.75, 6.2, 0), (1.75, 6.2, 0), (1.75, 6.2, 3.2), (-1.75, 6.2, 3.2)],
          mats["clay"], (1.2, 1.2), f"{name}_clay_heading", root)

    crack_card = c.card(f"{name}_crack_decal", 1.8, 2.1,
                        w.flat(f"{name}_crack_mat", textures / "tunnel_lake_erie_clay_crack.png", blended=True),
                        root, location=(0.25, 6.17, 1.35))
    crack_card.visible_shadow = False

    rng = random.Random(19168)
    clay_chunks = []
    for idx in range(7):
        sz = (rng.uniform(0.10, 0.22), rng.uniform(0.10, 0.18), rng.uniform(0.08, 0.15))
        home = Vector((rng.uniform(-0.35, 0.55), rng.uniform(5.65, 6.08), rng.uniform(0.06, 0.14)))
        chunk = w.inked_box(f"{name}_clay_chunk_{idx}", sz, home, mats["clay"], root,
                            bevel=0.015, ink=0.004, rotation=(rng.random(), rng.random(), rng.random()))
        clay_chunks.append(chunk)

    glow_mat = w.flat(f"{name}_lglow", textures / "tunnel_lake_erie_lantern_glow.png", blended=True)
    lights = []
    for k, loc, en in ((0, (-1.35, 1.05, 2.12), 54.0), (1, (1.35, 3.15, 2.12), 52.0), (2, (-1.30, 5.10, 2.08), 48.0)):
        _, pt = _lantern(f"{name}_lantern_{k}", loc, mats["iron"], mats["glass"], glow_mat, root, energy=en)
        lights.append((pt, en))

    rubble_parts = []
    if rubble_mode:
        # Tilted floor oil lantern on mine rail (s15)
        _, pt_fl = _lantern(f"{name}_floor_lantern", (-0.34, 1.55, 0.08), mats["iron"], mats["glass"],
                            glow_mat, root, tilt_deg=26.0, energy=44.0)
        lights.append((pt_fl, 44.0))

        # Fallen broken timber struts & scattered brick/clay rubble mounds across the rails
        fallen_specs = [
            ((0.18, 0.18, 2.15), (-0.42, 2.55, 0.42), (math.radians(66), math.radians(18), math.radians(28)), mats["timber"]),
            ((0.16, 0.16, 1.85), (0.55, 3.20, 0.28), (math.radians(78), math.radians(-22), math.radians(-16)), mats["timber"]),
            ((0.16, 0.16, 1.75), (-0.15, 4.15, 0.34), (math.radians(70), math.radians(12), math.radians(-32)), mats["timber"]),
        ]
        for idx, (sz, loc, rot, m) in enumerate(fallen_specs):
            beam_obj = w.inked_box(f"{name}_fallen_timber_{idx}", sz, loc, m, root, bevel=0.008, ink=0.005, rotation=rot)
            rubble_parts.append((beam_obj, Vector(loc), Vector(rot)))
        for idx in range(12):
            m = mats["brick_scorch"] if idx % 2 == 0 else mats["clay"]
            sz = (rng.uniform(0.14, 0.32), rng.uniform(0.14, 0.28), rng.uniform(0.10, 0.22))
            loc = Vector((rng.uniform(-1.05, 1.05), rng.uniform(1.6, 5.4), sz[2] * 0.45))
            rot = (rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), rng.uniform(0, 3.14))
            rb = w.inked_box(f"{name}_rubble_{idx}", sz, loc, m, root, bevel=0.015, ink=0.004, rotation=rot)
            rubble_parts.append((rb, loc, Vector(rot)))

    return root, crack_card, lights, (clay_chunks, rubble_parts)


def _build_tunnel_cutaway(name, textures, mats, light_style="night", place=None):
    """Mode 5 (s22-s29): Architectural side-open cross-section or clean blueprint study."""
    root = c.empty(f"{name}_cutaway_root")
    place = place or {}
    xray = light_style == "xray_blueprint"
    # Longitudinal side cutaway: extend floor forward past camera (-4.8) so no bottom void appears
    x0, x1, y_back, y_front = -4.6, 4.6, 1.05, -4.8
    wall_h, arch_r = 1.48, 1.45

    floor_mat = c.flat_material(f"{name}_bp_floor", "182a42") if xray else mats["floor"]
    wall_mat = c.flat_material(f"{name}_bp_wall", "1c304b") if xray else mats["brick"]
    upper_mat = c.flat_material(f"{name}_bp_upper", "15243a") if xray else mats["brick"]

    # Floor along x0..x1
    _quad([(x0, y_front, 0), (x1, y_front, 0), (x1, y_back, 0), (x0, y_back, 0)],
          floor_mat, (4.6, 2.8), f"{name}_cut_floor", root)

    # Crisp flat-UV rear wall + overhead header
    _quad([(x0, y_back, 0.0), (x1, y_back, 0.0), (x1, y_back, 2.38), (x0, y_back, 2.38)],
          wall_mat, (4.2, 2.1), f"{name}_cut_back_wall", root)
    _quad([(x0, y_back - 0.22, 2.38), (x1, y_back - 0.22, 2.38), (x1, y_back - 0.22, 3.45), (x0, y_back - 0.22, 3.45)],
          upper_mat, (4.2, 1.0), f"{name}_cut_upper_wall", root)
    if not xray:
        vault = w.inked_box(f"{name}_cut_header", (x1 - x0 + 0.4, 0.55, 0.34), (0.0, y_back - 0.24, 2.38),
                            mats["timber"], root, bevel=0.01, ink=0.006)
        vault.visible_shadow = False

    # Rear timber posts & cutaway section edge framing along rear wall
    if not xray:
        for sx in (-3.2, -1.6, 0.0, 1.6, 3.2):
            w.inked_box(f"{name}_cut_post_{sx:+.1f}", (0.14, 0.14, 2.25), (sx, y_back - 0.10, 1.125),
                        mats["timber"], root, bevel=0.008, ink=0.005)
        rail = w.inked_box(f"{name}_cut_rail", (x1 - x0, 0.05, 0.05), (0, 0.18, 0.025), mats["iron"], root, bevel=0.004, ink=0.003)
        rail.visible_shadow = False

    # Optional subtle clean floor air highlight (off by default in xray or when hide_air_band set)
    air_band = c.card(f"{name}_clean_air_band", x1 - x0, 0.24,
                      w.flat(f"{name}_air_band_mat", textures / "tunnel_lake_erie_air_band.png", blended=True),
                      root, location=(0.0, 0.96, 0.12))
    air_band.visible_shadow = False
    if xray or place.get("hide_air_band", True):
        air_band.hide_render = True

    glow_mat = w.flat(f"{name}_lglow", textures / "tunnel_lake_erie_lantern_glow.png", blended=True)
    lights = []
    if not xray:
        for k, loc in ((0, (-1.8, 0.72, 1.95)), (1, (1.8, 0.72, 1.95))):
            _, pt = _lantern(f"{name}_lantern_{k}", loc, mats["iron"], mats["glass"], glow_mat, root, energy=48.0)
            lights.append((pt, 48.0))
    return root, air_band, lights, []


def build(textures, place):
    name = place["name"]
    mode = _normalize_mode(place.get("mode", "tunnel_intact"))
    light_style = place.get("light", "dawn" if place.get("dawn") else "night")
    _setup_world_and_light(name, mode, light_style)

    mats = {
        "brick": w.picture(f"{name}_brick", textures / "tunnel_lake_erie_brick.png", rough=0.86, glow=0.14),
        "brick_scorch": w.picture(f"{name}_brick_s", textures / "tunnel_lake_erie_brick_scorch.png", rough=0.90, glow=0.10),
        "floor": w.picture(f"{name}_floor", textures / "tunnel_lake_erie_floor.png", rough=0.84, glow=0.14),
        "boardwalk": w.picture(f"{name}_boardwalk", textures / "tunnel_lake_erie_boardwalk.png", rough=0.80, glow=0.18),
        "timber": w.picture(f"{name}_timber", textures / "tunnel_lake_erie_timber.png", rough=0.78, glow=0.16),
        "crate": w.picture(f"{name}_crate", textures / "tunnel_lake_erie_crate.png", rough=0.76, glow=0.20),
        "clay": w.picture(f"{name}_clay", textures / "tunnel_lake_erie_clay.png", rough=0.88, glow=0.14),
        "water": w.picture(f"{name}_water", textures / "tunnel_lake_erie_water.png", rough=0.35, glow=0.20),
        "iron": w.lit(f"{name}_iron", "383a42", rough=0.45, glow=0.18),
        "glass": w.lit(f"{name}_glass", "ffd27a", rough=0.2, glow=1.6),
    }
    shade_mat = w.flat(f"{name}_shade", textures / "tunnel_lake_erie_shadow.png", blended=True)

    for k, (cx, cy, cz, size) in enumerate(place.get("contacts", [])):
        spot = c.card(f"{name}_contact_{k}", size, size, shade_mat, location=(cx, cy, cz + 0.004))
        spot.rotation_euler = (math.pi / 2, 0, 0)
        spot.visible_shadow = False

    if mode == "lake_night":
        root, extra_obj, lights, dyn = _build_lake_night(name, textures, mats)
    elif mode == "portal_staging":
        root, extra_obj, lights, dyn = _build_portal_staging(name, textures, mats, light_style)
        if place.get("hood_stand"):
            sx, sy = place["hood_stand"]
            post_x = sx + 0.38
            w.inked_box(f"{name}_hood_base", (0.20, 0.24, 0.036), (post_x, sy, 0.018),
                        mats["timber"], root, bevel=0.006, ink=0.005)
            w.inked_box(f"{name}_hood_post", (0.062, 0.062, 1.46), (post_x, sy, 0.76),
                        mats["timber"], root, bevel=0.006, ink=0.005)
            w.inked_box(f"{name}_hood_arm", (0.46, 0.056, 0.056), (sx + 0.17, sy, 1.46),
                        mats["timber"], root, bevel=0.006, ink=0.005)
            w.inked_box(f"{name}_hood_brace", (0.042, 0.042, 0.34), (sx + 0.25, sy, 1.33),
                        mats["timber"], root, bevel=0.004, ink=0.004, rotation=(0.0, math.radians(-45), 0.0))
            peg = c.cylinder(f"{name}_hood_hook_peg", 0.014, 0.22, (sx, sy, 1.34), mats["iron"], root, segments=12)
            c.hull(peg, 0.004)
            w.inked_box(f"{name}_hood_hook_knob", (0.052, 0.052, 0.036), (sx, sy, 1.24),
                        mats["iron"], root, bevel=0.006, ink=0.004)
    elif mode == "tunnel_cutaway":
        root, extra_obj, lights, dyn = _build_tunnel_cutaway(name, textures, mats, light_style, place)
    else:
        root, extra_obj, lights, dyn = _build_tunnel_passage(name, textures, mats, rubble_mode=(mode == "tunnel_rubble"))

    w.no_shadows(f"{name}_sky")
    w.no_shadows(f"{name}_moon")
    w.no_shadows(f"{name}_crib")
    w.no_shadows(f"{name}_halo")
    w.no_shadows(f"{name}_crack_decal")
    w.no_shadows(f"{name}_clean_air_band")

    marks = {label: c.empty(f"{name}.{label}") for label in ("mouth", "crate_top", "fissure", "spark_spot", "lantern")}
    marks["mouth"].location = (0.0, 1.0, 0.0)
    marks["crate_top"].location = (1.05, -0.35, 0.54)
    marks["fissure"].location = (0.25, 6.08, 1.32)
    marks["spark_spot"].location = (0.20, 4.45, 1.15)
    marks["lantern"].location = (-1.35, 1.05, 2.10) if mode != "portal_staging" else (-1.42, 0.84, 2.18)

    def animate(view):
        t = view["t"]
        l_mult = float(c.track(place.get("lanterns", 1.0), t))
        for item in lights:
            if isinstance(item, tuple):
                pt, base_en = item
                pt.energy = base_en * l_mult * (0.92 + 0.10 * math.sin(t * 9.5 + base_en))
            else:
                item.energy = 120.0 * l_mult * (0.94 + 0.08 * math.sin(t * 6.0))

        if mode == "lake_night" and extra_obj is not None:
            extra_obj.location.x = -0.7 + 0.12 * math.sin(t * 2.2)

        if mode in ("tunnel_intact", "tunnel_rubble") and isinstance(dyn, tuple):
            clay_chunks, rubble_parts = dyn
            crack = float(c.track(place.get("crack", 1.0 if mode == "tunnel_rubble" else 0.0), t))
            if extra_obj is not None:
                extra_obj.hide_render = crack <= 0.05
                extra_obj.scale = (0.65 + 0.35 * min(1.0, crack), 1.0, 0.65 + 0.35 * min(1.0, crack))
            for chunk in clay_chunks:
                chunk.hide_render = crack < 0.35
                for ch in chunk.children:
                    ch.hide_render = crack < 0.35

            if rubble_parts and "blast" in place:
                blast = min(1.0, max(0.0, float(c.track(place.get("blast", 1.0), t))))
                drop_z = (1.0 - c.ease(blast)) * 1.15
                for obj, home, rot in rubble_parts:
                    obj.location = home + Vector((0, 0, drop_z))
                    obj.rotation_euler = (rot.x + (1.0 - blast) * 0.6, rot.y, rot.z)

        return None

    return animate
