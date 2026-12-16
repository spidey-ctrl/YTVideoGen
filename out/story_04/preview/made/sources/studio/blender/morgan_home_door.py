"""Asset: morgan_home_door, Garrett Morgan's 1916 Cleveland home front porch & doorway.

Moonlit night residential brick-and-clapboard porch with stone entry step, warm leaded
glass transom, glowing brass wall porch lantern, and an animated swinging paneled front
door opening inward to spill warm golden hallway light onto Morgan and the police officer.

Place settings:
    door_open     keys: 0.0 (door closed) to 1.0 (swung open inward revealing warm hallway)
    lamp          keys: multiplier for porch & hallway warm light energy (default 1.0)
    contacts      [[x, y, z, size], ...]: soft floor contact shadows on porch decking

Publishes empties (updated every frame):
    <name>.door_knock     <name>.threshold     <name>.porch_lamp
"""

import math

import bpy
from mathutils import Vector

import common as c
import workshop_parts as w


def _quad(verts, mat, uv_scale=(1.0, 1.0), name="quad", parent=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], [(0, 1, 2, 3)])
    mesh.materials.append(mat)
    layer = mesh.uv_layers.new()
    su, sv = uv_scale
    for loop, uv in zip(layer.data, [(0, 0), (su, 0), (su, sv), (0, sv)]):
        loop.uv = uv
    mesh.update()
    return c.link(bpy.data.objects.new(name, mesh), parent)


def _setup_night_lights(name):
    scene = bpy.context.scene
    world = bpy.data.worlds.new(f"{name}_world")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = c.rgb("081024")
    bg.inputs["Strength"].default_value = 0.42

    moon = bpy.data.lights.new(f"{name}_moonlight", "SUN")
    moon.color, moon.energy = (0.48, 0.68, 1.0), 1.65
    moon.angle = math.radians(14)
    m_obj = c.link(bpy.data.objects.new(f"{name}_moonlight", moon))
    m_obj.rotation_euler = (math.radians(48), math.radians(-24), math.radians(28))

    fill = bpy.data.lights.new(f"{name}_night_fill", "AREA")
    fill.color, fill.energy, fill.size = (0.44, 0.58, 0.92), 34.0, 4.5
    fill.use_shadow = False
    f_obj = c.link(bpy.data.objects.new(f"{name}_night_fill", fill))
    f_obj.location = (-1.1, -3.6, 2.0)
    f_obj.rotation_euler = (math.radians(78), 0, 0)


def build(textures, place):
    name = place["name"]
    _setup_night_lights(name)

    brick_mat = w.picture(f"{name}_brick", textures / "morgan_home_door_brick.png", rough=0.86, glow=0.14)
    clap_mat = w.picture(f"{name}_clap", textures / "morgan_home_door_clapboard.png", rough=0.78, glow=0.18)
    porch_mat = w.picture(f"{name}_porch", textures / "morgan_home_door_porch.png", rough=0.82, glow=0.16)
    door_mat = w.picture(f"{name}_door_tex", textures / "morgan_home_door_door.png", rough=0.62, glow=0.28)
    trim_mat = w.lit(f"{name}_trim", "dfd5c2", rough=0.65, glow=0.22)
    wood_mat = w.lit(f"{name}_wood", "5a3822", rough=0.65, glow=0.18)
    stone_mat = w.lit(f"{name}_stone", "7d7c82", rough=0.85, glow=0.14)
    brass_mat = w.lit(f"{name}_brass", "dba53a", rough=0.35, glow=0.30)
    iron_mat = w.lit(f"{name}_iron", "2a2c32", rough=0.5, glow=0.16)
    transom_mat = w.flat(f"{name}_transom_mat", textures / "morgan_home_door_transom.png")
    hall_mat = w.flat(f"{name}_hall_mat", textures / "morgan_home_door_hall.png")
    glow_mat = w.flat(f"{name}_glow_mat", textures / "morgan_home_door_glow.png", blended=True)
    shade_mat = w.flat(f"{name}_shade_mat", textures / "morgan_home_door_shadow.png", blended=True)

    root = c.empty(f"{name}_porch_root")
    sky = c.card(f"{name}_sky", 20.0, 12.0, w.flat(f"{name}_sky_mat", textures / "morgan_home_door_sky.png"),
                 root, location=(0, 10.0, 4.8))
    sky.visible_shadow = False

    # Porch floor (z = 0.0) & foreground stone entry steps descending into night walkway
    _quad([(-3.2, -1.35, 0), (3.2, -1.35, 0), (3.2, 0.95, 0), (-3.2, 0.95, 0)],
          porch_mat, (3.2, 1.4), f"{name}_porch_deck", root)
    w.inked_box(f"{name}_porch_step_1", (6.4, 0.45, 0.22), (0, -1.55, -0.11), stone_mat, root, bevel=0.01, ink=0.005)
    w.inked_box(f"{name}_porch_walk", (8.0, 3.6, 0.20), (0, -3.55, -0.32), stone_mat, root, bevel=0.01, ink=0.005)

    # Porch overhang & corner wood posts (framing upper porch nicely)
    _quad([(-3.4, -1.42, 2.86), (3.4, -1.42, 2.86), (3.4, 0.95, 3.05), (-3.4, 0.95, 3.05)],
          trim_mat, (1, 1), f"{name}_porch_eave", root)
    for sx in (-1.65, 1.65):
        w.inked_box(f"{name}_porch_col_{sx:+.1f}", (0.16, 0.16, 2.88), (sx, -1.24, 1.44),
                    trim_mat, root, bevel=0.008, ink=0.005)

    # House facade at y = 0.85 m leaving doorway opening (-0.48..+0.48, z = 0..2.14) and transom (z = 2.22..2.54)
    wy = 0.85
    door_hw, door_h = 0.48, 2.14
    _quad([(-3.6, wy, 0), (-door_hw, wy, 0), (-door_hw, wy, 3.4), (-3.6, wy, 3.4)],
          brick_mat, (1.6, 2.0), f"{name}_facade_l", root)
    _quad([(door_hw, wy, 0), (3.6, wy, 0), (3.6, wy, 3.4), (door_hw, wy, 3.4)],
          brick_mat, (1.6, 2.0), f"{name}_facade_r", root)
    _quad([(-door_hw, wy, door_h + 0.44), (door_hw, wy, door_h + 0.44), (door_hw, wy, 3.4), (-door_hw, wy, 3.4)],
          brick_mat, (0.6, 0.5), f"{name}_facade_top", root)
    # Clapboard lower porch wainscot panel & side parlor window
    w.inked_box(f"{name}_wainscot_l", (2.4, 0.06, 0.88), (-1.75, wy - 0.02, 0.44), clap_mat, root, bevel=0.006, ink=0.004)
    w.inked_box(f"{name}_wainscot_r", (2.4, 0.06, 0.88), (1.75, wy - 0.02, 0.44), clap_mat, root, bevel=0.006, ink=0.004)
    # Side parlor glow window at left of door
    _quad([(-1.72, wy - 0.02, 1.12), (-0.88, wy - 0.02, 1.12), (-0.88, wy - 0.02, 2.06), (-1.72, wy - 0.02, 2.06)],
          transom_mat, (1.0, 1.5), f"{name}_side_win", root)
    w.inked_box(f"{name}_side_sill", (0.94, 0.12, 0.06), (-1.30, wy - 0.04, 1.09), trim_mat, root, bevel=0.005, ink=0.004)

    # Door casing & illuminated transom
    for sx in (-door_hw - 0.05, door_hw + 0.05):
        w.inked_box(f"{name}_jamb_{sx:+.1f}", (0.10, 0.14, 2.60), (sx, wy - 0.02, 1.30), trim_mat, root, bevel=0.005, ink=0.004)
    w.inked_box(f"{name}_lintel", (door_hw * 2 + 0.22, 0.14, 0.08), (0, wy - 0.02, door_h + 0.04),
                trim_mat, root, bevel=0.005, ink=0.004)
    w.inked_box(f"{name}_top_trim", (door_hw * 2 + 0.24, 0.16, 0.10), (0, wy - 0.02, door_h + 0.44),
                trim_mat, root, bevel=0.005, ink=0.004)
    _quad([(-door_hw, wy - 0.01, door_h + 0.08), (door_hw, wy - 0.01, door_h + 0.08),
           (door_hw, wy - 0.01, door_h + 0.39), (-door_hw, wy - 0.01, door_h + 0.39)],
          transom_mat, (1.0, 1.0), f"{name}_transom", root)

    # Illuminated interior hallway backing (y = 2.05 m inside house behind open doorway)
    hall_back = _quad([(-1.6, 2.15, 0), (1.6, 2.15, 0), (1.6, 2.15, 2.55), (-1.6, 2.15, 2.55)],
                      hall_mat, (1.0, 1.0), f"{name}_hall_wall", root)
    hall_back.visible_shadow = False
    _quad([(-1.6, 0.85, 0), (1.6, 0.85, 0), (1.6, 2.15, 0), (-1.6, 2.15, 0)],
          porch_mat, (1.6, 1.0), f"{name}_hall_floor", root)

    # Hinged wooden front door (pivots from +door_hw inward +Y cleanly!)
    door_hinge = c.empty(f"{name}_door_hinge", (door_hw, wy, 0.0), root)
    dw = door_hw * 2.0
    door_slab = w.inked_box(f"{name}_door_slab", (dw, 0.055, door_h), (-door_hw, 0.0, door_h * 0.5),
                            wood_mat, door_hinge, bevel=0.004, ink=0.0045)
    # Drawn front face & inner panel face on the slab
    _quad([(-dw + 0.01, -0.032, 0.01), (-0.01, -0.032, 0.01), (-0.01, -0.032, door_h - 0.01),
           (-dw + 0.01, -0.032, door_h - 0.01)], door_mat, (1.0, 1.0), f"{name}_door_front", door_hinge)
    # Brass doorknob (at knock/latch height on hinge-opposite left edge of door)
    knob = c.cylinder(f"{name}_doorknob", 0.032, 0.075, (-dw + 0.09, -0.055, 0.98), brass_mat,
                      door_hinge, rotation=(math.radians(90), 0, 0), segments=14)
    c.hull(knob, 0.003)

    # Porch amber wall lantern beside right door jamb
    lx, ly, lz = 0.78, wy - 0.14, 1.72
    c.box(f"{name}_lamp_arm", (0.04, 0.14, 0.04), (lx, ly + 0.06, lz + 0.04), iron_mat, root, bevel=0.004)
    lamp_body = c.cylinder(f"{name}_lamp_body", 0.065, 0.16, (lx, ly, lz), brass_mat, root, segments=14)
    c.hull(lamp_body, 0.0035)
    halo = c.card(f"{name}_lamp_halo", 0.62, 0.62, glow_mat, root, location=(lx, ly - 0.04, lz))
    halo.visible_shadow = False

    porch_pt = bpy.data.lights.new(f"{name}_porch_light", "POINT")
    porch_pt.color, porch_pt.energy, porch_pt.shadow_soft_size = (1.0, 0.72, 0.34), 68.0, 0.18
    porch_pt.use_shadow = False
    c.link(bpy.data.objects.new(f"{name}_porch_light", porch_pt), root).location = (lx, ly - 0.08, lz)

    hall_pt = bpy.data.lights.new(f"{name}_hall_light", "POINT")
    hall_pt.color, hall_pt.energy, hall_pt.shadow_soft_size = (1.0, 0.78, 0.40), 115.0, 0.25
    hall_pt.use_shadow = False
    c.link(bpy.data.objects.new(f"{name}_hall_light", hall_pt), root).location = (0.0, 1.35, 1.75)

    for k, (cx, cy, cz, size) in enumerate(place.get("contacts", [])):
        spot = c.card(f"{name}_contact_{k}", size, size, shade_mat, location=(cx, cy, cz + 0.004))
        spot.rotation_euler = (math.pi / 2, 0, 0)
        spot.visible_shadow = False

    w.no_shadows(f"{name}_sky")
    w.no_shadows(f"{name}_lamp_halo")
    w.no_shadows(f"{name}_transom")
    w.no_shadows(f"{name}_side_win")

    # Keep door-opening & warm interior spill high against cool blue night exterior
    hall_pt.energy = 145.0
    marks = {label: c.empty(f"{name}.{label}") for label in ("door_knock", "threshold", "porch_lamp")}
    marks["door_knock"].location = (-0.18, wy - 0.06, 1.38)
    marks["threshold"].location = (0.02, wy + 0.16, 0.0)
    marks["porch_lamp"].location = (lx, ly, lz)

    def animate(view):
        t = view["t"]
        open_val = min(1.0, max(0.0, float(c.track(place.get("door_open", 0.8), t))))
        door_hinge.rotation_euler = (0.0, 0.0, -math.radians(96.0) * open_val)
        lamp_mult = float(c.track(place.get("lamp", 1.0), t))
        flicker = 0.94 + 0.08 * math.sin(t * 9.0)
        porch_pt.energy = 58.0 * lamp_mult * flicker
        hall_pt.energy = 145.0 * lamp_mult * (0.25 + 0.75 * open_val)
        return None

    return animate
