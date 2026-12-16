"""Asset: Garrett Morgan's Safety Hood (Hero Object, Patent US1113675A).

A flexible cream-tan canvas dome (~0.34 m wide) with curved ink creases, wide transparent
mica viewport framed in stitched leather and brass trim (leaving eyes and mouth 100% readable),
downward rear coat-tucking flap, twin corrugated side intake tubes looping over the shoulders
and uniting behind the waist at a Y-junction into one central rear air tube hanging down to a
flared brass/copper sponge cup containing a porous dry/wet sponge; plus a cutaway mode revealing
the internal mouthpiece, rising exhaust pipe, top outlet chamber and buoyant ball valve.

Place settings (times are seconds from the start of the Shot; "keys" means one value or
[[seconds, value], ...]):

    at             keys: [x, y, z] or empty name where the hood sits (default [0, 0, 1.25] standalone,
                   or [0, 0, 0] foot height when worn without follow)
    anchor         "center" (head center, default when worn=false), "crown" (inside top of dome, for
                   stands/racks), or "skirt" (bottom shoulder rim)
    yaw, pitch, roll  keys: degrees (when worn=false, rotates the hood)
    scale          overall scale factor (default 1.0)
    worn           true/false: wears the hood in standing proportions (lower sponge cup ~10 cm off floor)
    follow         "<char_name>": tracks a placed character's head and hips (list safety_hood after
                   that character in Shot place list)
    follow_yaw     true (default) rotates hood with followed character; false uses place yaw
    tucked         true/false: tucks rear flap subtly inward toward coat collar (default matches worn)
    cutaway        false (default), true / "front", "back", "left", "right": slices dome & valve open
    cup_cutaway    defaults to cutaway: slices lower flared sponge cup open to show porous sponge inside
    exhale         keys: 0.0 (ball valve seated closed) to 1.0 (ball valve lifted open venting exhaust)
    wet            keys: 0.0 (pale dry sponge) to 1.0 (saturated amber wet sponge)
    mouth_x        horizontal offset (m) for inner mouthpiece in cutaway profile (default 0.0)
    cup_clearance  metres above floor_z for lower sponge cup when worn (default 0.10 m, in 8-12 cm range)
    floor_z        floor elevation in metres (default 0.0)
    rest_z         optional tabletop/bench surface Z: lower rear tube curves gracefully to rest on it
    sway           keys or amplitude of gentle lower-tube pendulum sway (default 0.0)

Publishes empties (updated every frame):
    <name>.crown       <name>.waist_join   <name>.sponge_cup   <name>.valve_top
    <name>.mouth_in    <name>.hold_left    <name>.hold_right
"""

import math

import bpy
from mathutils import Euler, Matrix, Vector

import common as c
import workshop_parts as w

WALL = 0.010
DOME_RX = 0.172
DOME_RY = 0.164
WIN_HALF_ANG = math.radians(46.0)
WIN_Z0, WIN_Z1 = -0.072, 0.118
CROWN_Z = 0.232
VALVE_SEAT_Z = 0.246
VALVE_TOP_Z = 0.302


def _painted_camera_mat(textures, name, tex_file, overlay_file=None):
    """Lit 2.5D material driven by camera_right/camera_up normal lookup, optionally multiplied
    by a UV-mapped ink-crease/canvas pattern."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    geometry = nodes.new("ShaderNodeNewGeometry")
    facing = nodes.new("ShaderNodeCombineXYZ")
    for index, axis in enumerate(("camera_right", "camera_up")):
        dot = nodes.new("ShaderNodeVectorMath")
        dot.name, dot.operation = axis, "DOT_PRODUCT"
        links.new(geometry.outputs["Normal"], dot.inputs[0])
        links.new(dot.outputs["Value"], facing.inputs[index])
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (0.49, 0.49, 0.0)
    mapping.inputs["Location"].default_value = (0.5, 0.5, 0.0)
    links.new(facing.outputs[0], mapping.inputs["Vector"])
    picture = nodes.new("ShaderNodeTexImage")
    picture.image = bpy.data.images.load(str(textures / tex_file))
    picture.extension = "EXTEND"
    links.new(mapping.outputs[0], picture.inputs["Vector"])
    colour = picture.outputs["Color"]

    if overlay_file:
        uv_tex = nodes.new("ShaderNodeTexImage")
        uv_tex.image = bpy.data.images.load(str(textures / overlay_file))
        uv_tex.extension = "REPEAT"
        uv_coord = nodes.new("ShaderNodeTexCoord")
        links.new(uv_coord.outputs["UV"], uv_tex.inputs["Vector"])
        mix = nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 0.85
        links.new(colour, mix.inputs[6])
        links.new(uv_tex.outputs["Color"], mix.inputs[7])
        colour = mix.outputs[2]

    emission = nodes.new("ShaderNodeEmission")
    links.new(colour, emission.inputs["Color"])
    links.new(emission.outputs[0], nodes["Material Output"].inputs["Surface"])
    return mat


def _sponge_material(textures, name):
    """Porous sponge material that smoothly transitions from dry buff to saturated amber wet,
    using Object-projected (X, Z) coords so sliced cutaway faces show crisp sponge pores."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    tex_coord = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    comb = nodes.new("ShaderNodeCombineXYZ")
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (12.0, 12.0, 1.0)
    mapping.inputs["Location"].default_value = (0.5, 0.9, 0.0)
    links.new(tex_coord.outputs["Object"], sep.inputs[0])
    links.new(sep.outputs["X"], comb.inputs["X"])
    links.new(sep.outputs["Z"], comb.inputs["Y"])
    links.new(comb.outputs[0], mapping.inputs["Vector"])

    dry_tex = nodes.new("ShaderNodeTexImage")
    dry_tex.image = bpy.data.images.load(str(textures / "safety_hood_sponge_dry.png"))
    wet_tex = nodes.new("ShaderNodeTexImage")
    wet_tex.image = bpy.data.images.load(str(textures / "safety_hood_sponge_wet.png"))
    links.new(mapping.outputs[0], dry_tex.inputs["Vector"])
    links.new(mapping.outputs[0], wet_tex.inputs["Vector"])

    wet_mix = nodes.new("ShaderNodeMix")
    wet_mix.name = "wet_mix"
    wet_mix.data_type = "RGBA"
    wet_mix.inputs[0].default_value = 0.0
    links.new(dry_tex.outputs["Color"], wet_mix.inputs[6])
    links.new(wet_tex.outputs["Color"], wet_mix.inputs[7])
    shader = nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.85
    shader.inputs["Specular IOR Level"].default_value = 0.15
    links.new(wet_mix.outputs[2], shader.inputs["Base Color"])
    links.new(wet_mix.outputs[2], shader.inputs["Emission Color"])
    shader.inputs["Emission Strength"].default_value = 0.36
    return mat


def _cutaway_range(mode):
    """Return (theta_start, theta_sweep) for kept dome/cup shell in local frame (-Y = -pi/2)."""
    if not mode:
        return -math.pi, math.tau
    if mode is True or mode == "front":
        return 0.0, math.pi
    if mode == "back":
        return -math.pi, math.pi
    if mode == "left":
        return -math.pi / 2, math.pi
    if mode == "right":
        return math.pi / 2, math.pi
    return 0.0, math.pi


def _build_dome(name, mats, parent, cutaway):
    """Build the flexible canvas hood dome (~0.34 m wide) with thick walls, viewport window opening
    (when not cutaway), or sliced cross-section caps (when cutaway)."""
    u_steps = 48
    profile = [
        (0.180, 0.170, -0.185),
        (0.174, 0.165, -0.145),
        (0.170, 0.161, -0.100),
        (0.171, 0.162, -0.055),
        (0.172, 0.164, 0.000),
        (0.172, 0.164, 0.055),
        (0.170, 0.162, 0.095),
        (0.164, 0.156, 0.132),
        (0.148, 0.141, 0.166),
        (0.122, 0.116, 0.194),
        (0.084, 0.080, 0.216),
        (0.044, 0.042, 0.230),
        (0.036, 0.036, CROWN_Z),
    ]
    v_steps = len(profile) - 1
    theta0, sweep = _cutaway_range(cutaway)
    closed = abs(sweep - math.tau) < 1e-5
    i_count = u_steps if closed else u_steps // 2
    angles = [theta0 + sweep * i / i_count for i in range(i_count if closed else i_count + 1)]
    rings_u = len(angles)

    def in_window(ang_mid, z_mid):
        if cutaway:
            return False
        da = (ang_mid + math.pi / 2 + math.pi) % math.tau - math.pi
        return abs(da) < WIN_HALF_ANG and WIN_Z0 < z_mid < WIN_Z1

    verts = []
    # Outer vertices: [j][i], then Inner vertices: [j][i]
    for inner in (False, True):
        for j, (rx, ry, z) in enumerate(profile):
            rx_ = max(0.020, rx - (WALL if inner else 0.0))
            ry_ = max(0.020, ry - (WALL if inner else 0.0))
            z_ = z - (WALL * 0.7 if inner and j >= 9 else 0.0)
            for a in angles:
                verts.append((rx_ * math.cos(a), ry_ * math.sin(a), z_))

    stride = (v_steps + 1) * rings_u

    def idx(inner, j, i):
        return (stride if inner else 0) + j * rings_u + (i % rings_u)

    faces, picks, uvs = [], [], []
    active = [[False] * i_count for _ in range(v_steps)]
    for j in range(v_steps):
        z_mid = 0.5 * (profile[j][2] + profile[j + 1][2])
        for i in range(i_count):
            a0 = angles[i]
            a1 = angles[(i + 1) % rings_u] if closed else angles[i + 1]
            if closed and i == i_count - 1:
                a_mid = a0 + 0.5 * (sweep / i_count)
            else:
                a_mid = 0.5 * (a0 + a1)
            active[j][i] = not in_window(a_mid, z_mid)

    def add_face(vs, mat_idx, uv_coords):
        faces.append(vs)
        picks.append(mat_idx)
        uvs.append(uv_coords)

    for j in range(v_steps):
        v0, v1 = j / v_steps, (j + 1) / v_steps
        for i in range(i_count):
            if not active[j][i]:
                continue
            i_next = (i + 1) % rings_u if closed else i + 1
            u0, u1 = i / i_count, (i + 1) / i_count
            # Outer wall
            add_face((idx(0, j, i), idx(0, j, i_next), idx(0, j + 1, i_next), idx(0, j + 1, i)),
                     0, ((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
            # Inner lining wall
            add_face((idx(1, j, i_next), idx(1, j, i), idx(1, j + 1, i), idx(1, j + 1, i_next)),
                     1, ((u1, v0), (u0, v0), (u0, v1), (u1, v1)))
            # Cap edges bordering viewport window or open cutaway
            if j == 0 or not active[j - 1][i]:
                add_face((idx(1, j, i), idx(1, j, i_next), idx(0, j, i_next), idx(0, j, i)),
                         2, ((0.5, 0.5),) * 4)
            if j == v_steps - 1 or not active[j + 1][i]:
                add_face((idx(0, j + 1, i), idx(0, j + 1, i_next), idx(1, j + 1, i_next), idx(1, j + 1, i)),
                         2, ((0.5, 0.5),) * 4)
            prev_i = (i - 1) % i_count if closed else i - 1
            if (not closed and i == 0) or (prev_i >= 0 and not active[j][prev_i]):
                add_face((idx(1, j, i), idx(0, j, i), idx(0, j + 1, i), idx(1, j + 1, i)),
                         2, ((0.5, 0.5),) * 4)
            next_i = (i + 1) % i_count if closed else i + 1
            if (not closed and i == i_count - 1) or (next_i < i_count and not active[j][next_i]):
                add_face((idx(0, j, i_next), idx(1, j, i_next), idx(1, j + 1, i_next), idx(0, j + 1, i_next)),
                         2, ((0.5, 0.5),) * 4)

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    for m in mats:
        mesh.materials.append(m)
    layer = mesh.uv_layers.new()
    for poly, pick, uv_quad in zip(mesh.polygons, picks, uvs):
        poly.material_index = pick
        poly.use_smooth = pick != 2
        for loop, uv in zip(poly.loop_indices, uv_quad):
            layer.data[loop].uv = uv
    mesh.update()
    obj = c.link(bpy.data.objects.new(name, mesh), parent)
    c.hull(obj, 0.0055)
    return obj


def _build_viewport(name, textures, leather_mat, brass_mat, parent):
    """Wide stitched leather & brass viewport bezel + clear corner-glare mica pane (leaves
    eyes and mouth 100% readable inside)."""
    bez_pts = []
    # Trace rounded-corner perimeter along the front curve of the dome
    a_min, a_max = -math.pi / 2 - WIN_HALF_ANG, -math.pi / 2 + WIN_HALF_ANG
    z_min, z_max = WIN_Z0 - 0.004, WIN_Z1 + 0.004
    steps = 10
    # Bottom edge -> right edge -> top edge -> left edge
    for k in range(steps):
        a = a_min + (a_max - a_min) * k / steps
        bez_pts.append((DOME_RX * math.cos(a), DOME_RY * math.sin(a) - 0.004, z_min))
    for k in range(steps):
        z = z_min + (z_max - z_min) * k / steps
        bez_pts.append((DOME_RX * math.cos(a_max), DOME_RY * math.sin(a_max) - 0.004, z))
    for k in range(steps):
        a = a_max - (a_max - a_min) * k / steps
        bez_pts.append((DOME_RX * math.cos(a), DOME_RY * math.sin(a) - 0.004, z_max))
    for k in range(steps):
        z = z_max - (z_max - z_min) * k / steps
        bez_pts.append((DOME_RX * math.cos(a_min), DOME_RY * math.sin(a_min) - 0.004, z))
    bez_pts.append(bez_pts[0])

    # Bezel frame as closed leather loop with ink outline
    curve = bpy.data.curves.new(f"{name}_bezel", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = 0.015
    curve.use_fill_caps = True
    sp = curve.splines.new("POLY")
    sp.points.add(len(bez_pts) - 1)
    for pt, co in zip(sp.points, bez_pts):
        pt.co = (*co, 1.0)
    sp.use_cyclic_u = True
    curve.materials.append(leather_mat)
    bezel = c.link(bpy.data.objects.new(f"{name}_bezel", curve), parent)
    bezel_ink_curve = curve.copy()
    bezel_ink_curve.bevel_depth = 0.020
    bezel_ink_curve.materials.clear()
    bezel_ink_curve.materials.append(c.ink_hull_material())
    c.link(bpy.data.objects.new(f"{name}_bezel_ink", bezel_ink_curve), parent)

    # Brass corner rivets on the viewport bezel
    for a in (a_min + 0.05, -math.pi / 2, a_max - 0.05):
        for z in (z_min, z_max):
            pos = Vector((DOME_RX * math.cos(a), DOME_RY * math.sin(a) - 0.014, z))
            rivet = c.cylinder(f"{name}_rivet", 0.007, 0.008, pos, brass_mat, parent,
                               rotation=(math.pi / 2, 0, a + math.pi / 2), segments=12)
            c.hull(rivet, 0.0025)

    # Curved subtle corner-glare mica sheet (center is alpha=0 so face is 100% crisp)
    glare_mat = w.flat(f"{name}_mica", textures / "safety_hood_mica_glare.png", blended=True)
    nx, nz = 10, 4
    verts, faces, uvs = [], [], []
    for j in range(nz + 1):
        v = j / nz
        z = WIN_Z0 + (WIN_Z1 - WIN_Z0) * v
        for i in range(nx + 1):
            u = i / nx
            a = a_min + (a_max - a_min) * u
            verts.append(((DOME_RX - 0.003) * math.cos(a), (DOME_RY - 0.003) * math.sin(a), z))
            uvs.append((u, v))
    for j in range(nz):
        for i in range(nx):
            a_i = j * (nx + 1) + i
            faces.append((a_i, a_i + 1, a_i + nx + 2, a_i + nx + 1))
    mesh = bpy.data.meshes.new(f"{name}_mica_pane")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(glare_mat)
    layer = mesh.uv_layers.new()
    for poly in mesh.polygons:
        for loop_idx, v_idx in zip(poly.loop_indices, poly.vertices):
            layer.data[loop_idx].uv = uvs[v_idx]
    mesh.update()
    pane = c.link(bpy.data.objects.new(f"{name}_mica_pane", mesh), parent)
    pane.visible_shadow = False
    visor_lt = bpy.data.lights.new(f"{name}_visor_fill", "POINT")
    visor_lt.color, visor_lt.energy, visor_lt.shadow_soft_size = (1.0, 0.92, 0.78), 7.5, 0.06
    visor_lt.use_shadow = False
    v_obj = c.link(bpy.data.objects.new(f"{name}_visor_fill", visor_lt), parent)
    v_obj.location = (0.0, -DOME_RY * 0.72, 0.055)


def _build_rear_flap(name, mats, parent, tucked, cutaway):
    """Downward rear canvas coat-tucking flap (B) hanging along the +Y nape/collar."""
    a_start, a_end = (math.radians(34), math.radians(146))
    if cutaway == "back":
        return None
    if cutaway == "left":
        a_end = math.radians(90)
    elif cutaway == "right":
        a_start = math.radians(90)

    u_steps, v_steps = 16, 6
    flap_h = 0.045 if tucked else 0.19
    tuck_in = -0.032 if tucked else 0.015
    thick = 0.006
    verts, faces, picks, uvs = [], [], [], []
    for side in (0, 1):
        for j in range(v_steps + 1):
            v = j / v_steps
            z = -0.175 - flap_h * v
            r_scale = 1.0 - 0.08 * v
            y_shift = tuck_in * (v ** 1.4)
            for i in range(u_steps + 1):
                u = i / u_steps
                a = a_start + (a_end - a_start) * u
                ripple = 0.005 * math.sin(u * math.pi * 4.0) * v
                rx = DOME_RX * r_scale + (thick if side == 0 else 0.0)
                ry = DOME_RY * r_scale + (thick if side == 0 else 0.0) + ripple
                verts.append((rx * math.cos(a), ry * math.sin(a) + y_shift, z))

    stride = (u_steps + 1) * (v_steps + 1)
    for j in range(v_steps):
        for i in range(u_steps):
            a0 = j * (u_steps + 1) + i
            a1 = a0 + 1
            b0 = a0 + (u_steps + 1)
            b1 = b0 + 1
            faces.append((a0, b0, b1, a1))
            picks.append(0)
            uvs.append(((i / u_steps, 1 - j / v_steps), (i / u_steps, 1 - (j + 1) / v_steps),
                        ((i + 1) / u_steps, 1 - (j + 1) / v_steps), ((i + 1) / u_steps, 1 - j / v_steps)))
            faces.append((stride + a0, stride + a1, stride + b1, stride + b0))
            picks.append(1)
            uvs.append(((0.5, 0.5),) * 4)

    # Bottom hem & side edge thickness stitch
    j = v_steps
    for i in range(u_steps):
        a0 = j * (u_steps + 1) + i
        faces.append((a0, stride + a0, stride + a0 + 1, a0 + 1))
        picks.append(2)
        uvs.append(((0.5, 0.5),) * 4)
    for i in (0, u_steps):
        for j in range(v_steps):
            a0 = j * (u_steps + 1) + i
            b0 = a0 + (u_steps + 1)
            if i == 0:
                faces.append((a0, a0 + stride, b0 + stride, b0))
            else:
                faces.append((a0, b0, b0 + stride, a0 + stride))
            picks.append(2)
            uvs.append(((0.5, 0.5),) * 4)

    mesh = bpy.data.meshes.new(f"{name}_rear_flap")
    mesh.from_pydata(verts, [], faces)
    for m in mats:
        mesh.materials.append(m)
    layer = mesh.uv_layers.new()
    for poly, pick, uv_quad in zip(mesh.polygons, picks, uvs):
        poly.material_index = pick
        poly.use_smooth = pick != 2
        for loop, uv in zip(poly.loop_indices, uv_quad):
            layer.data[loop].uv = uv
    mesh.update()
    obj = c.link(bpy.data.objects.new(f"{name}_rear_flap", mesh), parent)
    c.hull(obj, 0.0045)
    return obj


def _build_top_valve(name, textures, brass_mat, brass_cut_mat, rubber_mat, parent, cutaway, mouth_x):
    """Top outlet chamber (H1), circular valve seat, buoyant ball valve (H), and internal
    mouthpiece/exhaust pipe (G) revealed cleanly in cutaway mode."""
    start, sweep = _cutaway_range(cutaway)
    # Brass mounting collar & outlet chamber cage (H1)
    chamber_prof = [
        (0.024, CROWN_Z - 0.008, 0),
        (0.044, CROWN_Z - 0.008, 0),
        (0.044, VALVE_SEAT_Z, 0),
        (0.036, VALVE_SEAT_Z + 0.004, 0),
        (0.036, VALVE_TOP_Z - 0.006, 0),
        (0.042, VALVE_TOP_Z - 0.002, 0),
        (0.042, VALVE_TOP_Z + 0.008, 0),
        (0.020, VALVE_TOP_Z + 0.012, 0),
        (0.020, VALVE_TOP_Z + 0.002, 1),
        (0.030, VALVE_TOP_Z - 0.004, 1),
        (0.030, VALVE_SEAT_Z + 0.002, 1),
        (0.020, VALVE_SEAT_Z, 1),
        (0.020, CROWN_Z - 0.008, 1),
        (0.024, CROWN_Z - 0.008, 0),
    ]
    w.lathe(f"{name}_valve_chamber", chamber_prof, [brass_mat, brass_cut_mat], parent,
            start=start, sweep=sweep, segments=32, outline=0.0045, cut_mat=1, height=0.09)

    # Side exhaust vent slots on top rim (visual lugs / cap dome)
    cap_prof = [
        (0.0, VALVE_TOP_Z + 0.016, 0),
        (0.030, VALVE_TOP_Z + 0.016, 0),
        (0.022, VALVE_TOP_Z + 0.026, 0),
        (0.0, VALVE_TOP_Z + 0.028, 0),
        (0.0, VALVE_TOP_Z + 0.016, 0),
    ]
    w.lathe(f"{name}_valve_cap", cap_prof, [brass_mat, brass_cut_mat], parent,
            start=start, sweep=sweep, segments=28, outline=0.004, cut_mat=1, height=0.03)

    # Buoyant ball valve (H): ivory-cream sphere with red equatorial band + ink hull
    ball_mat = w.picture(f"{name}_ball_mat", textures / "safety_hood_valve_ball.png", rough=0.45, glow=0.35)
    r_ball = 0.019
    ball_prof = [(max(0.0, r_ball * math.sin(a)), r_ball * math.cos(a), 0)
                 for a in (math.pi * k / 16 for k in range(17))]
    ball = w.lathe(f"{name}_valve_ball", ball_prof, [ball_mat], parent, segments=24, outline=0.004, height=r_ball * 2)
    ball.location = (0, 0, VALVE_SEAT_Z + r_ball)

    # Internal mouthpiece + rising exhaust pipe (G) routed outside face/eye contour
    mouth_pt = Vector((mouth_x, -0.040, -0.030))
    bend_dir = 1.0 if mouth_x >= 0 else -1.0
    pipe_pts = [
        mouth_pt,
        Vector((mouth_x + bend_dir * 0.088, -0.028, 0.032)),
        Vector((mouth_x + bend_dir * 0.082, -0.014, 0.135)),
        Vector((bend_dir * 0.026, -0.004, 0.198)),
        Vector((0.0, 0.0, VALVE_SEAT_Z - 0.002)),
    ]
    pipe_pair = w.inked_tube(f"{name}_exhaust_pipe", pipe_pts, 0.014, rubber_mat, parent, ink=0.0038)
    # Flared rubber mouthpiece cup facing the wearer's mouth
    mouthpiece = c.cylinder(f"{name}_mouthpiece", 0.024, 0.022, mouth_pt, rubber_mat, parent,
                            rotation=(math.radians(82), 0, 0), segments=18, radius2=0.014)
    c.hull(mouthpiece, 0.0035)
    if not cutaway:
        # Keep internal pipe clean inside closed dome (visible when cutaway is active)
        mouthpiece.hide_render = True
        for obj in (*pipe_pair, *mouthpiece.children):
            obj.hide_render = True
    return ball, mouth_pt, pipe_pts[1], pipe_pts[2]


def _resample_curve(points, count):
    """Sample `count` evenly spaced points along a smooth Catmull-Rom curve."""
    pts = [Vector(points[0])] + [Vector(p) for p in points] + [Vector(points[-1])]
    dense = []
    segs = len(pts) - 3
    sub = 12
    for i in range(1, segs + 1):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for k in range(sub):
            u = k / sub
            dense.append(0.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u
                                + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3))
    dense.append(Vector(points[-1]))
    lengths = [0.0]
    for a, b in zip(dense, dense[1:]):
        lengths.append(lengths[-1] + (b - a).length)
    total = lengths[-1] or 1.0
    out = []
    idx = 0
    for s in range(count):
        target = total * s / max(1, count - 1)
        while idx < len(lengths) - 2 and lengths[idx + 1] < target:
            idx += 1
        span = lengths[idx + 1] - lengths[idx]
        u = (target - lengths[idx]) / span if span > 1e-6 else 0.0
        out.append(dense[idx].lerp(dense[idx + 1], u))
    return out


class _CorrugatedTube:
    """Fast procedural corrugated breathing tube with ink outline mesh updated in-place."""

    def __init__(self, name, samples, radial, base_radius, rib_amp, rib_freq, mat, ink_width=0.005):
        self.samples = samples
        self.radial = radial
        self.base_radius = base_radius
        self.rib_amp = rib_amp
        self.rib_freq = rib_freq
        self.ink_width = ink_width

        verts = [(0.0, 0.0, 0.0)] * (samples * radial)
        faces, uvs = [], []
        for s in range(samples - 1):
            for r in range(radial):
                rn = (r + 1) % radial
                a = s * radial + r
                b = s * radial + rn
                d = (s + 1) * radial + rn
                e = (s + 1) * radial + r
                faces.append((a, b, d, e))
                v0 = s * rib_freq / (samples - 1)
                v1 = (s + 1) * rib_freq / (samples - 1)
                uvs.append(((r / radial, v0), ((r + 1) / radial, v0),
                            ((r + 1) / radial, v1), (r / radial, v1)))

        def make_obj(suffix, m):
            mesh = bpy.data.meshes.new(name + suffix)
            mesh.from_pydata(verts, [], faces)
            mesh.materials.append(m)
            layer = mesh.uv_layers.new()
            for poly, uv_quad in zip(mesh.polygons, uvs):
                poly.use_smooth = True
                for loop, uv in zip(poly.loop_indices, uv_quad):
                    layer.data[loop].uv = uv
            mesh.update()
            obj = c.link(bpy.data.objects.new(name + suffix, mesh))
            obj.visible_shadow = False
            return obj

        self.obj = make_obj("", mat)
        self.ink = make_obj("_ink", c.ink_hull_material())
        self._buf = [0.0] * (samples * radial * 3)
        self._ink_buf = [0.0] * (samples * radial * 3)

    def update(self, ctrl_points, radius_scale=1.0):
        pts = _resample_curve(ctrl_points, self.samples)
        prev_t = (pts[1] - pts[0]).normalized() if (pts[1] - pts[0]).length > 1e-6 else Vector((0, 0, -1))
        up_ref = Vector((0, -1, 0)) if abs(prev_t.y) < 0.9 else Vector((1, 0, 0))
        normal = prev_t.cross(up_ref).normalized()
        binormal = prev_t.cross(normal).normalized()

        buf = self._buf
        ibuf = self._ink_buf
        s_max = max(1, self.samples - 1)
        for s, p in enumerate(pts):
            if s == 0:
                t = (pts[1] - pts[0]).normalized()
            elif s == s_max:
                t = (pts[s] - pts[s - 1]).normalized()
            else:
                t = (pts[s + 1] - pts[s - 1]).normalized()
            if t.length < 1e-6:
                t = prev_t
            # Parallel transport to keep cross-section rings untwisted
            axis = prev_t.cross(t)
            if axis.length > 1e-5:
                ang = prev_t.angle(t, 0.0)
                rot = Matrix.Rotation(ang, 3, axis.normalized())
                normal = (rot @ normal).normalized()
                binormal = t.cross(normal).normalized()
            prev_t = t

            rib = 1.0 + self.rib_amp * math.sin(s * math.tau * self.rib_freq / s_max)
            # Smooth collar taper at both ends
            end_fade = min(1.0, s / 2.0, (s_max - s) / 2.0)
            r_cur = self.base_radius * radius_scale * (1.0 + (rib - 1.0) * end_fade)
            r_ink = r_cur + self.ink_width * radius_scale

            base_i = s * self.radial * 3
            for r in range(self.radial):
                ang = r * math.tau / self.radial
                dir_v = normal * math.cos(ang) + binormal * math.sin(ang)
                co = p + dir_v * r_cur
                iko = p + dir_v * r_ink
                k = base_i + r * 3
                buf[k], buf[k + 1], buf[k + 2] = co.x, co.y, co.z
                ibuf[k], ibuf[k + 1], ibuf[k + 2] = iko.x, iko.y, iko.z

        self.obj.data.vertices.foreach_set("co", buf)
        self.obj.data.update()
        self.ink.data.vertices.foreach_set("co", ibuf)
        self.ink.data.update()


def _build_sponge_cup(name, brass_mat, copper_mat, brass_cut_mat, sponge_mat, cutaway):
    """Flared brass/copper bottom sponge cup housing a clearly drawn porous sponge (S)."""
    root = c.empty(f"{name}_cup")
    start, sweep = _cutaway_range(cutaway)
    # Cup extends along -Z from z=0 (tube collar) down to z=-0.088 (flared open bell mouth)
    cup_prof = [
        (0.025, 0.005, 1),
        (0.036, 0.005, 1),
        (0.036, -0.015, 1),
        (0.044, -0.032, 0),
        (0.062, -0.066, 0),
        (0.072, -0.085, 0),
        (0.068, -0.090, 0),
        (0.058, -0.085, 2),
        (0.050, -0.066, 2),
        (0.032, -0.032, 2),
        (0.025, -0.014, 2),
        (0.025, 0.005, 1),
    ]
    w.lathe(f"{name}_cup_bell", cup_prof, [copper_mat, brass_mat, brass_cut_mat], root,
            start=start, sweep=sweep, segments=32, outline=0.0045, cut_mat=2, height=0.10)

    # Porous sponge (S) sitting inside the flared bell mouth (z = -0.026 to -0.078)
    sponge_prof = [
        (0.0, -0.024, 0),
        (0.030, -0.026, 0),
        (0.045, -0.050, 0),
        (0.053, -0.074, 0),
        (0.032, -0.081, 0),
        (0.0, -0.082, 0),
        (0.0, -0.024, 0),
    ]
    w.lathe(f"{name}_sponge", sponge_prof, [sponge_mat], root,
            start=start, sweep=sweep, segments=28, outline=0.0038, cut_mat=0, height=0.06)
    return root


def _build_y_junction(name, brass_mat, leather_mat):
    """Rear waist Y-junction fitting where twin side tubes unite into one central rear tube."""
    root = c.empty(f"{name}_yjoin")
    body = w.lathe(f"{name}_yjoin_body", [
        (0.0, 0.040, 0), (0.046, 0.032, 0), (0.042, 0.0, 0), (0.034, -0.045, 0), (0.0, -0.045, 0)
    ], [leather_mat], root, segments=24, outline=0.0045, height=0.09)
    # Two upper brass socket collars + lower central brass collar
    for label, pos, rot in (
        ("in_l", (-0.030, 0.0, 0.032), (0, math.radians(-38), 0)),
        ("in_r", (0.030, 0.0, 0.032), (0, math.radians(38), 0)),
        ("out", (0.0, 0.0, -0.046), (0, 0, 0)),
    ):
        col = c.cylinder(f"{name}_y_{label}", 0.030, 0.028, pos, brass_mat, root, rotation=rot, segments=18)
        c.hull(col, 0.0035)
    return root


def _resolve_target(name):
    obj = bpy.data.objects.get(name)
    if obj is None:
        return None
    bpy.context.view_layer.update()
    return obj.matrix_world.translation.copy()


def build(textures, place):
    name = place["name"]
    cutaway = place.get("cutaway", False)
    cup_cutaway = place.get("cup_cutaway", cutaway)
    worn = place.get("worn", False)
    tucked = place.get("tucked", worn)
    mouth_x = float(place.get("mouth_x", 0.0))

    canvas_outer = _painted_camera_mat(textures, f"{name}_canvas_outer",
                                      "safety_hood_canvas_light.png", "safety_hood_canvas_uv.png")
    canvas_inner = _painted_camera_mat(textures, f"{name}_canvas_inner",
                                      "safety_hood_canvas_inner.png", "safety_hood_canvas_uv.png")
    canvas_cut = c.flat_material(f"{name}_canvas_cut", "e6d5b2")
    brass_mat = _painted_camera_mat(textures, f"{name}_brass", "safety_hood_brass.png")
    brass_cut_mat = w.lit(f"{name}_brass_cut", "d48b3c", rough=0.42, glow=0.24)
    copper_mat = _painted_camera_mat(textures, f"{name}_copper", "safety_hood_copper.png")
    leather_mat = _painted_camera_mat(textures, f"{name}_leather", "safety_hood_leather.png")
    tube_mat = w.picture(f"{name}_tube_mat", textures / "safety_hood_tube.png", rough=0.72, glow=0.28)
    rubber_mat = w.lit(f"{name}_rubber", "786a5e", rough=0.65, glow=0.30)
    sponge_mat = _sponge_material(textures, f"{name}_sponge_mat")

    hood_root = c.empty(f"{name}_hood")
    _build_dome(f"{name}_dome", [canvas_outer, canvas_inner, canvas_cut], hood_root, cutaway)
    if not cutaway:
        _build_viewport(name, textures, leather_mat, brass_mat, hood_root)
    rear_flap_obj = _build_rear_flap(name, [canvas_outer, canvas_inner, canvas_cut], hood_root, tucked, cutaway)
    valve_ball, local_mouth, local_pipe1, local_pipe2 = _build_top_valve(
        name, textures, brass_mat, brass_cut_mat, rubber_mat, hood_root, cutaway, mouth_x
    )

    # Shoulder tube ports on lower left & right sides of the dome
    for side, sx in (("l", -1), ("r", 1)):
        port = c.cylinder(f"{name}_port_{side}", 0.028, 0.030, (sx * 0.168, 0.012, -0.140),
                          brass_mat, hood_root, rotation=(0, math.radians(sx * 72), 0), segments=18)
        c.hull(port, 0.0035)

    # Corrugated tubes & lower assembly in world coordinates so they drape naturally
    tube_l = _CorrugatedTube(f"{name}_tube_left", 44, 14, 0.022, 0.14, 18.0, tube_mat, ink_width=0.0045)
    tube_r = _CorrugatedTube(f"{name}_tube_right", 44, 14, 0.022, 0.14, 18.0, tube_mat, ink_width=0.0045)
    tube_c = _CorrugatedTube(f"{name}_tube_rear", 40, 14, 0.026, 0.14, 16.0, tube_mat, ink_width=0.0050)
    y_join = _build_y_junction(name, brass_mat, leather_mat)
    cup_obj = _build_sponge_cup(name, brass_mat, copper_mat, brass_cut_mat, sponge_mat, cup_cutaway)

    empty_names = (
        "crown", "waist_join", "sponge_cup", "valve_top", "mouth_in", "exhaust_mid1", "exhaust_mid2",
        "hold_left", "hold_right", "tube_l_top", "tube_l_mid", "tube_l_low", "tube_r_top", "tube_r_mid", "tube_r_low",
    )
    marks = {label: c.empty(f"{name}.{label}") for label in empty_names}

    w.no_shadows(f"{name}_")

    def animate(view):
        t = view["t"]
        scale = c.track(place.get("scale", 1.0), t)
        floor_z = float(c.track(place.get("floor_z", 0.0), t))
        cup_clear = float(c.track(place.get("cup_clearance", 0.10), t))
        rest_z = c.track(place.get("rest_z", None), t) if "rest_z" in place else None
        sway_amp = float(c.track(place.get("sway", 0.0), t))
        sway_x = sway_amp * math.sin(t * 4.2)

        follow = place.get("follow")
        if follow:
            bpy.context.view_layer.update()
            char_root = bpy.data.objects.get(follow)
            char_head = bpy.data.objects.get(f"{follow}.head") or bpy.data.objects.get(f"{follow}_head")
            char_hips = bpy.data.objects.get(f"{follow}.hips")

            if char_root is not None:
                char_rot = char_root.matrix_world.to_euler()
                char_pos = char_root.matrix_world.translation.copy()
                foot_z = char_pos.z
            else:
                char_rot = Euler((0, 0, 0))
                char_pos = Vector((0, 0, floor_z))
                foot_z = floor_z

            if place.get("follow_yaw", True):
                yaw_rad = char_rot.z + math.radians(c.track(place.get("yaw", 0.0), t))
            else:
                yaw_rad = math.radians(c.track(place.get("yaw", 0.0), t))
            pitch_rad = math.radians(c.track(place.get("pitch", 0.0), t))
            roll_rad = math.radians(c.track(place.get("roll", 0.0), t))
            hood_rot = Euler((pitch_rad, roll_rad, yaw_rad), "XYZ")

            if char_head is not None:
                # Character head card center sits ~4.5 cm above face eye/mouth center
                head_off = Vector(c.track(place.get("head_offset", [0.0, 0.0, -0.045]), t))
                hood_pos = char_head.matrix_world.translation + hood_rot.to_matrix() @ (head_off * scale)
                # Keep viewport cleanly in front of the character head card
                hood_pos += hood_rot.to_matrix() @ Vector((0.0, -0.015 * scale, 0.0))
            else:
                hood_pos = char_pos + Vector((0, -0.04, 1.44))

            if char_hips is not None:
                hips_world = char_hips.matrix_world.translation.copy()
            else:
                hips_world = Vector((char_pos.x, char_pos.y, foot_z + 0.66))
        else:
            yaw_rad = math.radians(c.track(place.get("yaw", 0.0), t))
            pitch_rad = math.radians(c.track(place.get("pitch", 0.0), t))
            roll_rad = math.radians(c.track(place.get("roll", 0.0), t))
            hood_rot = Euler((pitch_rad, roll_rad, yaw_rad), "XYZ")

            default_at = (0.0, 0.0, floor_z) if worn else (0.0, 0.0, 1.24)
            raw_at = c.track(place.get("at", place.get("centre", default_at)), t)
            at_vec = _resolve_target(raw_at) if isinstance(raw_at, str) else Vector(raw_at)
            if at_vec is None:
                at_vec = Vector(default_at)

            anchor = place.get("anchor", "skirt" if worn else "center")
            if worn and "at" not in place and "centre" not in place:
                hood_pos = at_vec + Vector((0.0, -0.04, 1.44))
                hips_world = at_vec + Vector((0.0, 0.0, 0.66))
                foot_z = at_vec.z
            elif worn:
                hood_pos = at_vec + Vector((0.0, -0.04, 1.44))
                hips_world = at_vec + Vector((0.0, 0.0, 0.66))
                foot_z = at_vec.z
            else:
                anchor_off = {"center": 0.0, "crown": -CROWN_Z * scale, "skirt": 0.185 * scale}[anchor]
                hood_pos = at_vec + hood_rot.to_matrix() @ Vector((0.0, 0.0, anchor_off))
                hips_world = hood_pos + hood_rot.to_matrix() @ Vector((0.0, 0.0, -0.60 * scale))
                foot_z = floor_z

        hood_root.location = hood_pos
        hood_root.rotation_euler = hood_rot
        hood_root.scale = (scale, scale, scale)
        hood_xf = Matrix.Translation(hood_pos) @ hood_rot.to_matrix().to_4x4() @ Matrix.Scale(scale, 4)
        if rear_flap_obj is not None:
            cam_dir_xy = Vector((view["camera"].x - hood_pos.x, view["camera"].y - hood_pos.y))
            hood_back_xy = (hood_rot.to_matrix() @ Vector((0.0, 1.0, 0.0))).to_2d()
            hide_tuck = bool(tucked and worn and hood_back_xy.dot(cam_dir_xy) > 0.15 * cam_dir_xy.length)
            rear_flap_obj.hide_render = hide_tuck
            for ch in rear_flap_obj.children:
                ch.hide_render = hide_tuck

        # Ball valve lift (exhale 0.0 = closed, 1.0 = lifted open)
        exhale = min(1.0, max(0.0, float(c.track(place.get("exhale", 0.0), t))))
        valve_ball.location = (0.0, 0.0, VALVE_SEAT_Z + 0.019 + exhale * 0.032)

        # Wetness of sponge (0.0 dry pale buff -> 1.0 wet saturated amber)
        wet = min(1.0, max(0.0, float(c.track(place.get("wet", 0.0), t))))
        sponge_mat.node_tree.nodes["wet_mix"].inputs[0].default_value = wet

        # Update camera-aligned painted shading axes
        axes = bpy.context.scene.camera.rotation_euler.to_matrix()
        for m in (canvas_outer, canvas_inner, brass_mat, copper_mat, leather_mat):
            m.node_tree.nodes["camera_right"].inputs[1].default_value = axes.col[0]
            m.node_tree.nodes["camera_up"].inputs[1].default_value = axes.col[1]

        # Waist Y-junction behind the wearer's back
        back_rot = Euler((0.0, 0.0, yaw_rad), "XYZ").to_matrix()
        if worn:
            join_pos = Vector((hips_world.x, hips_world.y, hips_world.z + 0.04)) + back_rot @ Vector((0.0, 0.17 * scale, 0.0))
        else:
            join_pos = hood_xf @ Vector((0.0, 0.155, -0.56))
            if rest_z is not None:
                join_pos.z = max(join_pos.z, rest_z + 0.065 * scale)

        y_join.location = join_pos
        y_join.rotation_euler = (0.0, 0.0, yaw_rad)
        y_join.scale = (scale, scale, scale)

        # Twin side intake tubes (D, D) curving over shoulders & waist to unite at rear waist Y-junction
        for side, sx, tube_obj in (("l", -1, tube_l), ("r", 1, tube_r)):
            p_start = hood_xf @ Vector((sx * 0.168, 0.012, -0.142))
            if worn:
                p_shoulder = hood_xf @ Vector((sx * 0.225, 0.025, -0.25))
                p_rib = Vector((hips_world.x, hips_world.y, (hood_pos.z + hips_world.z) * 0.5)) + back_rot @ Vector(
                    (sx * 0.245 * scale, 0.055 * scale, 0.0))
                p_hip = Vector((hips_world.x, hips_world.y, hips_world.z + 0.11)) + back_rot @ Vector(
                    (sx * 0.22 * scale, 0.115 * scale, 0.0))
                p_back = join_pos + back_rot @ Vector((sx * 0.10 * scale, -0.01 * scale, 0.06 * scale))
            else:
                p_shoulder = hood_xf @ Vector((sx * 0.215, 0.018, -0.25))
                p_rib = p_shoulder.lerp(join_pos, 0.36) + back_rot @ Vector((sx * 0.19 * scale, -0.02 * scale, 0.0))
                p_hip = p_shoulder.lerp(join_pos, 0.72) + back_rot @ Vector((sx * 0.15 * scale, 0.02 * scale, -0.02))
                p_back = join_pos + back_rot @ Vector((sx * 0.075 * scale, -0.01 * scale, 0.045 * scale))
                if rest_z is not None:
                    for pt in (p_shoulder, p_rib, p_hip, p_back):
                        pt.z = max(pt.z, rest_z + 0.032 * scale)
            p_end = join_pos + back_rot @ Vector((sx * 0.028 * scale, 0.0, 0.028 * scale))
            tube_obj.update([p_start, p_shoulder, p_rib, p_hip, p_back, p_end], radius_scale=scale)
            marks[f"tube_{side}_top"].location = p_start
            marks[f"tube_{side}_mid"].location = p_rib
            marks[f"tube_{side}_low"].location = p_back

        # Single central rear tube (D2) hanging down behind the wearer to the lower sponge cup
        c_start = join_pos + back_rot @ Vector((0.0, 0.0, -0.045 * scale))
        if rest_z is not None:
            # Smoothly bend onto the bench/tabletop surface so it never clips through wood
            cup_pos = join_pos + back_rot @ Vector((0.18 * scale, 0.22 * scale, 0.0))
            cup_pos.z = rest_z + 0.068 * scale
            c_mid1 = c_start + Vector((0.0, 0.0, -0.10 * scale))
            c_mid1.z = max(c_mid1.z, rest_z + 0.042 * scale)
            c_mid2 = c_mid1.lerp(cup_pos, 0.55)
            c_mid2.z = rest_z + 0.032 * scale
            c_pre = cup_pos + Vector((0.0, 0.0, 0.055 * scale))
            c_pts = [c_start, c_mid1, c_mid2, c_pre, cup_pos]
            dir_v = (cup_pos - c_pre).normalized()
        elif worn:
            cup_z = foot_z + cup_clear + 0.088 * scale
            cup_pos = Vector((join_pos.x, join_pos.y, cup_z)) + back_rot @ Vector((sway_x, 0.03 * scale, 0.0))
            c_mid1 = c_start.lerp(cup_pos, 0.35) + back_rot @ Vector((sway_x * 0.3, 0.015 * scale, 0.0))
            c_mid2 = c_start.lerp(cup_pos, 0.72) + back_rot @ Vector((sway_x * 0.7, 0.025 * scale, 0.0))
            c_pts = [c_start, c_mid1, c_mid2, cup_pos]
            dir_v = (cup_pos - c_mid2).normalized()
        else:
            hang = float(c.track(place.get("hang_length", 0.48), t)) * scale
            cup_z = max(floor_z + 0.095 * scale, join_pos.z - hang)
            cup_pos = Vector((join_pos.x, join_pos.y, cup_z)) + back_rot @ Vector((sway_x, 0.015 * scale, 0.0))
            c_mid1 = c_start.lerp(cup_pos, 0.35) + back_rot @ Vector((sway_x * 0.3, 0.01 * scale, 0.0))
            c_mid2 = c_start.lerp(cup_pos, 0.72) + back_rot @ Vector((sway_x * 0.7, 0.015 * scale, 0.0))
            c_pts = [c_start, c_mid1, c_mid2, cup_pos]
            dir_v = (cup_pos - c_mid2).normalized() if (cup_pos - c_mid2).length > 1e-4 else Vector((0, 0, -1))

        yaw_quat = Matrix.Rotation(yaw_rad, 3, "Z").to_quaternion()
        tilt_quat = Vector((0.0, 0.0, -1.0)).rotation_difference(dir_v)
        cup_rot = (tilt_quat @ yaw_quat).to_euler()

        tube_c.update(c_pts, radius_scale=scale)
        cup_obj.location = cup_pos
        cup_obj.rotation_euler = cup_rot
        cup_obj.scale = (scale, scale, scale)

        # Published empties
        marks["crown"].location = hood_xf @ Vector((0.0, 0.0, CROWN_Z))
        marks["valve_top"].location = hood_xf @ Vector((0.0, 0.0, VALVE_TOP_Z + 0.02))
        marks["mouth_in"].location = hood_xf @ local_mouth
        marks["exhaust_mid1"].location = hood_xf @ local_pipe1
        marks["exhaust_mid2"].location = hood_xf @ local_pipe2
        marks["waist_join"].location = join_pos
        marks["sponge_cup"].location = cup_pos + cup_rot.to_matrix() @ Vector((0.0, 0.0, -0.068 * scale))
        marks["hold_left"].location = hood_xf @ Vector((-DOME_RX - 0.004, -0.028, -0.045))
        marks["hold_right"].location = hood_xf @ Vector((DOME_RX + 0.004, -0.028, -0.045))
        return None

    return animate
