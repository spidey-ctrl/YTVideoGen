"""Asset: the Hero Object, a perforated board on a stand, and the hand brace drill."""

import math
import random

from mathutils import Vector

import common as c


SPOTS = 6  # holes in the row being drilled


def spot_x(index):
    return -0.2 + index * 0.08


def build(textures, hole, axis):
    """hole: world point being drilled. axis: unit vector from the hole back to the driller."""
    hole, axis = Vector(hole), Vector(axis).normalized()
    along = Vector((-axis.y, axis.x, 0)).normalized()
    wood = c.image_material("board_wood", textures / "wood.png")
    face = c.image_material("board_face", textures / "board_face.png")
    edge = c.material("board_edge", "e0a838", rough=0.5, noise=0.15, noise_scale=14)
    black = c.material("board_black", "1c1c22", rough=0.42)
    bronze = c.material("bronze", "c67a36", rough=0.38, metal=0.25)
    iron = c.material("drill_iron", "17171c", rough=0.22, metal=0.85)
    steel = c.material("drill_steel", "dfe3ec", rough=0.18, metal=0.92)
    groove = c.material("bit_groove", "464a56", rough=0.35, metal=0.55)

    # Local frame: x across the board, y into it, z up. Front face is at y = 0.
    root = c.empty("hero_board", (hole.x, hole.y, 0))
    root.rotation_euler = (0, 0, math.atan2(along.y, along.x))
    c.box("slab", (0.68, 0.1, 0.58), (0, 0.055, 0.56), wood, root, bevel=0.008)
    c.card("perforated", 0.66, 0.56, face, root, (0, -0.002, 0.56))
    for side in (-0.37, 0.37):
        c.box("end", (0.075, 0.125, 0.62), (side, 0.056, 0.56), edge, root)
        for z in (0.29, 0.40, 0.85):
            c.box("end_band", (0.085, 0.135, 0.082), (side, 0.056, z), black, root, bevel=0.006)
        for z in (0.40, 0.85):
            c.cylinder("stud", 0.017, 0.012, (side + (0.045 if side > 0 else -0.045), 0.056, z),
                       bronze, root, rotation=(0, math.pi / 2, 0))
        for y in (-0.045, 0.155):
            c.box("post", (0.080, 0.060, 0.68), (side * 0.84, y, 0.34), wood, root)
            c.box("post_band", (0.090, 0.068, 0.035), (side * 0.84, y, 0.58), black, root, bevel=0.003)
        c.box("foot", (0.13, 0.42, 0.11), (side * 0.90, 0.055, 0.075), wood, root, bevel=0.018)
    c.box("sill", (0.74, 0.09, 0.07), (0, 0.055, 0.24), wood, root)
    hole_mark = c.material("fresh_hole", "1a0f08", rough=1.0)
    rim = c.material("hole_rim", "f4dba6", rough=0.9)
    pilot_mat = c.material("pilot_dimple", "8c6438", rough=0.95)

    def make_hole(x, z, radius=0.016):
        disc = c.cylinder("hole", radius, 0.007, (x, -0.004, z), hole_mark, root,
                          rotation=(math.pi / 2, 0, 0), segments=18)
        ring = c.tube("hole_rim", [(x + radius * 1.35 * math.cos(i * math.tau / 12), -0.004,
                                    z + radius * 1.35 * math.sin(i * math.tau / 12)) for i in range(13)],
                      0.0042, rim, root)
        disc.visible_shadow = ring.visible_shadow = False
        return disc, ring

    def make_pilot(x, z, radius=0.008):
        dot = c.cylinder("pilot", radius, 0.003, (x, -0.003, z), pilot_mat, root,
                         rotation=(math.pi / 2, 0, 0), segments=12)
        dot.visible_shadow = False
        return dot

    for row in range(1, 5):
        for i in range(SPOTS):
            make_hole(spot_x(i), hole.z - 0.08 * row)
    top_row = [make_hole(spot_x(i), hole.z) for i in range(SPOTS)]
    top_pilots = [make_pilot(spot_x(i), hole.z) for i in range(SPOTS)]

    # Sawdust mist puffs used cleanly for mechanical wood breakthrough (no flat comic sticker)
    dust_mat = c.image_material("wood_dust", textures / "wood_dust.png", flat=True)
    dust_mat.surface_render_method = "BLENDED"
    break_puffs = []
    puff_rng = random.Random(41)
    for k in range(8):
        p_card = c.card("break_dust", 0.24, 0.24, dust_mat)
        p_card.visible_shadow = False
        p_card.hide_render = p_card.hide_viewport = True
        a = k * math.tau / 8 + puff_rng.uniform(-0.2, 0.2)
        p_vec = axis * puff_rng.uniform(0.06, 0.22) + along * (0.28 * math.cos(a)) + Vector((0, 0, 0.24 * math.sin(a)))
        break_puffs.append((p_card, p_vec, puff_rng.uniform(0.65, 1.15)))

    # Drill frame: local +X runs from the hole back toward the driller.
    drill = c.empty("drill", hole)
    drill.rotation_euler = axis.to_track_quat("X", "Z").to_euler()
    spin = c.empty("drill_spin", (0, 0, 0), drill)
    along_x = (0, math.pi / 2, 0)
    c.cylinder("bit", 0.010, 0.165, (0.0725, 0, 0), groove, spin, rotation=along_x, segments=14)
    for i in range(15):
        a = i * 1.45
        c.box("flute", (0.006, 0.032, 0.0085), (0.006 + i * 0.0095, 0, 0), steel, spin,
              bevel=0.002, rotation=(a, 0, 0))
    c.cylinder("chuck", 0.042, 0.054, (0.180, 0, 0), iron, spin, rotation=along_x)
    c.cylinder("nose", 0.020, 0.026, (0.150, 0, 0), iron, spin, rotation=along_x, radius2=0.032)
    for i in range(12):
        a = i * math.tau / 12
        c.box("tooth", (0.012, 0.009, 0.009), (0.174, 0.042 * math.cos(a), 0.042 * math.sin(a)), steel,
              spin, bevel=0.0015, rotation=(a, 0, 0))
    c.tube("crank", [(0.195, 0, 0), (0.245, 0, 0.008), (0.260, 0, 0.105), (0.305, 0, 0.120),
                     (0.350, 0, 0.105), (0.365, 0, 0.008), (0.392, 0, 0)], 0.017, iron, spin)
    grip = c.empty("crank_grip", (0.305, 0, 0.120), spin)
    c.cylinder("grip_wrap", 0.0235, 0.094, (0, 0, 0), bronze, grip, rotation=along_x)
    # Rounded rear pommel knob finishing cleanly inside the cupping fist (x=0.442) with zero tail protrusion
    c.cylinder("knob_collar", 0.021, 0.012, (0.392, 0, 0), iron, drill, rotation=along_x)
    c.cylinder("knob_neck", 0.022, 0.034, (0.415, 0, 0), bronze, drill, rotation=along_x, radius2=0.027)
    c.cylinder("knob", 0.027, 0.016, (0.436, 0, 0), bronze, drill, rotation=along_x, radius2=0.022)

    chip_mat = c.material("chip", "f2d49a", rough=0.8)
    splinter_mat = c.material("splinter", "dfad64", rough=0.85)
    rng = random.Random(23)
    chips = []
    for i in range(44):
        mat_c = splinter_mat if i % 3 == 0 else chip_mat
        sz = (0.030, 0.007, 0.003) if i % 3 == 0 else (0.020, 0.008, 0.0035)
        chip = c.box("wood_chip", sz, hole, mat_c, bevel=0)
        chip.visible_shadow = False
        velocity = axis * rng.uniform(0.12, 0.48) + along * rng.uniform(-0.36, 0.36)
        velocity.z = rng.uniform(-0.08, 0.58)
        chips.append((chip, velocity, rng.uniform(0, 0.55), rng.uniform(8, 20)))

    splinters = []
    for i in range(28):
        sp = c.box("break_splinter", (rng.uniform(0.042, 0.095), 0.012, 0.0055), hole,
                   chip_mat if i % 2 else splinter_mat, bevel=0)
        sp.visible_shadow = False
        sp.hide_render = sp.hide_viewport = True
        a = i * math.tau / 28 + rng.uniform(-0.12, 0.12)
        radial = rng.uniform(0.55, 0.95)
        v = axis * rng.uniform(0.32, 0.90) + along * (radial * math.cos(a)) + Vector((0, 0, radial * math.sin(a) + 0.16))
        splinters.append((sp, v, rng.uniform(10, 26), (rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3))))

    def animate(t, angle, cranking, spot, depth, burst=None, camera=None, pull=0.0):
        """Pose the drill at hole number spot; returns the world positions of (grip, knob).

        spot may be fractional while smoothly transitioning holes; pull (0..1) backs the bit out
        smoothly before sinking again. Earlier holes stay finished; stopped depth never advances.
        """
        spin.rotation_euler = (angle, 0, 0)
        target = hole + along * spot_x(spot)
        pulled = 0.070 * pull
        if burst is not None:
            # On breakthrough the spiral bit punches firmly into the board while arms hold natural bend.
            sunk = axis * (-0.072)
        else:
            sunk = axis * (pulled - 0.028 * depth * (1.0 - pull))
        drill.location = target + sunk
        for i, parts in enumerate(top_row):
            done = i < math.floor(spot + 1e-6) or (
                abs(i - spot) < 0.35 and (depth > 0.15 or burst is not None)
            )
            for part in parts:
                part.hide_render = part.hide_viewport = not done
            top_pilots[i].hide_render = top_pilots[i].hide_viewport = done

        show_burst = burst is not None and burst < 0.55
        for p_card, p_vec, p_scale in break_puffs:
            p_card.hide_render = p_card.hide_viewport = not show_burst
            if show_burst and camera is not None:
                toward = (camera - target).normalized()
                p_card.location = target + p_vec * (0.15 + burst * 1.9) + toward * 0.04
                p_card.rotation_euler = toward.to_track_quat("-Y", "Z").to_euler()
                sc = p_scale * (0.35 + burst * 1.7)
                p_card.scale = (sc, sc, sc)

        for chip, velocity, offset, tumble in chips:
            age = (t + offset) % 0.55
            chip.hide_render = chip.hide_viewport = not cranking or pull > 0.25 or burst is not None
            chip.location = target + velocity * age + Vector((0, 0, -1.4 * age * age))
            chip.rotation_euler = (age * tumble, age * tumble * 0.7, offset * 9)

        for sp, vel, tumble, rot0 in splinters:
            active_sp = burst is not None and burst < 0.65
            sp.hide_render = sp.hide_viewport = not active_sp
            if active_sp:
                sp.location = target + vel * (burst * 0.85 + 0.13) + Vector((0, 0, -1.2 * burst * burst))
                sp.rotation_euler = (rot0[0] + burst * tumble, rot0[1] + burst * tumble * 0.6, rot0[2])

        grip_local = Vector((0.305, -0.120 * math.sin(angle), 0.120 * math.cos(angle)))
        turn = drill.rotation_euler.to_matrix()
        return target + sunk + turn @ grip_local, target + sunk + turn @ Vector((0.440, 0, 0))

    return animate
