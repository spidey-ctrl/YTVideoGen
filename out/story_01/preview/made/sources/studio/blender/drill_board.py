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
    bronze = c.material("bronze", "8a5424", rough=0.35, metal=0.8)
    iron = c.material("drill_iron", "17171c", rough=0.22, metal=0.85)
    steel = c.material("drill_steel", "c8ccd4", rough=0.25, metal=1.0)

    # Local frame: x across the board, y into it, z up. Front face is at y = 0.
    root = c.empty("hero_board", (hole.x, hole.y, 0))
    root.rotation_euler = (0, 0, math.atan2(along.y, along.x))
    c.box("slab", (0.62, 0.1, 0.62), (0, 0.055, 0.6), wood, root, bevel=0.008)
    c.card("perforated", 0.6, 0.6, face, root, (0, -0.002, 0.6))
    for side in (-0.34, 0.34):
        c.box("end", (0.075, 0.125, 0.66), (side, 0.056, 0.6), edge, root)
        for z in (0.31, 0.42, 0.9):
            c.box("end_band", (0.085, 0.135, 0.085), (side, 0.056, z), black, root, bevel=0.006)
        for z in (0.42, 0.9):
            c.cylinder("stud", 0.017, 0.012, (side + (0.045 if side > 0 else -0.045), 0.056, z),
                       bronze, root, rotation=(0, math.pi / 2, 0))
        for y in (-0.045, 0.155):
            c.box("post", (0.085, 0.062, 0.7), (side * 0.82, y, 0.35), wood, root)
            c.box("post_band", (0.095, 0.07, 0.035), (side * 0.82, y, 0.6), black, root, bevel=0.003)
        c.box("foot", (0.13, 0.42, 0.11), (side * 0.9, 0.055, 0.075), wood, root, bevel=0.018)
    c.box("sill", (0.68, 0.09, 0.07), (0, 0.055, 0.26), wood, root)
    hole_mark = c.material("fresh_hole", "2a1a10", rough=1.0)
    rim = c.material("hole_rim", "f3d9a4", rough=0.9)

    def make_hole(x, z, radius=0.016):
        disc = c.cylinder("hole", radius, 0.006, (x, -0.004, z), hole_mark, root,
                          rotation=(math.pi / 2, 0, 0))
        ring = c.tube("hole_rim", [(x + radius * 1.35 * math.cos(i * math.tau / 12), -0.004,
                                    z + radius * 1.35 * math.sin(i * math.tau / 12)) for i in range(13)],
                      0.004, rim, root)
        return disc, ring

    for row in range(1, 5):
        for i in range(SPOTS):
            make_hole(spot_x(i), hole.z - 0.08 * row)
    top_row = [make_hole(spot_x(i), hole.z) for i in range(SPOTS)]

    flash = c.card("spark", 0.26, 0.26, c.image_material("spark", textures / "spark.png", flat=True))
    flash.visible_shadow = False

    # Drill frame: local +X runs from the hole back toward the driller.
    drill = c.empty("drill", hole)
    drill.rotation_euler = axis.to_track_quat("X", "Z").to_euler()
    spin = c.empty("drill_spin", (0, 0, 0), drill)
    along_x = (0, math.pi / 2, 0)
    c.cylinder("bit", 0.009, 0.11, (0.05, 0, 0), steel, spin, rotation=along_x, segments=10)
    for i in range(9):
        a = i * 1.9
        c.box("flute", (0.006, 0.03, 0.009), (0.008 + i * 0.01, 0, 0), steel, spin,
              bevel=0.002, rotation=(a, 0, 0))
    c.cylinder("chuck", 0.042, 0.055, (0.125, 0, 0), iron, spin, rotation=along_x)
    c.cylinder("nose", 0.02, 0.025, (0.095, 0, 0), iron, spin, rotation=along_x, radius2=0.03)
    for i in range(12):
        a = i * math.tau / 12
        c.box("tooth", (0.012, 0.009, 0.009), (0.12, 0.042 * math.cos(a), 0.042 * math.sin(a)), steel,
              spin, bevel=0.0015, rotation=(a, 0, 0))
    c.tube("crank", [(0.14, 0, 0), (0.19, 0, 0.008), (0.205, 0, 0.1), (0.25, 0, 0.115),
                     (0.295, 0, 0.1), (0.31, 0, 0.008), (0.36, 0, 0)], 0.018, iron, spin)
    grip = c.empty("crank_grip", (0.25, 0, 0.115), spin)
    c.cylinder("grip_wrap", 0.022, 0.07, (0, 0, 0), bronze, grip, rotation=along_x)
    c.cylinder("knob", 0.034, 0.04, (0.375, 0, 0), bronze, drill, rotation=along_x)

    chip_mat = c.material("chip", "f2d49a", rough=0.8)
    rng = random.Random(23)
    chips = []
    for i in range(34):
        chip = c.box("wood_chip", (0.022, 0.008, 0.003), hole, chip_mat, bevel=0)
        velocity = axis * rng.uniform(0.1, 0.45) + along * rng.uniform(-0.35, 0.35)
        velocity.z = rng.uniform(-0.05, 0.55)
        chips.append((chip, velocity, rng.uniform(0, 0.55), rng.uniform(8, 20)))

    def animate(t, angle, cranking, spot, depth, burst=None, camera=None):
        """Pose the drill at hole number spot; returns the world positions of (grip, knob).

        spot is fractional while the drill moves to the next hole. Earlier holes are finished;
        depth (0..1) is how far into the current one the bit is. burst is seconds since breakthrough.
        """
        spin.rotation_euler = (angle, 0, 0)
        target = hole + along * spot_x(spot)
        moving = spot != int(spot)
        pulled = 0.07 if moving else 0.0
        if burst is not None:
            pulled = -0.02  # the bit lurches through and stays stuck in the board
        sunk = axis * (pulled - 0.045 * depth)
        drill.location = target + sunk
        for i, parts in enumerate(top_row):
            done = i < math.ceil(spot) or (i == spot and (depth > 0.5 or burst is not None))
            for part in parts:
                part.hide_render = part.hide_viewport = not done
        flash.hide_render = flash.hide_viewport = burst is None or burst > 0.3
        if burst is not None and camera is not None:
            toward = (camera - target).normalized()
            flash.location = target + toward * 0.12
            flash.rotation_euler = toward.to_track_quat("-Y", "Z").to_euler()
            flash.scale = (0.5 + 4 * burst,) * 3
        for chip, velocity, offset, tumble in chips:
            age = (t + offset) % 0.55
            chip.hide_render = chip.hide_viewport = not cranking or moving
            chip.location = target + velocity * age + Vector((0, 0, -1.4 * age * age))
            chip.rotation_euler = (age * tumble, age * tumble * 0.7, offset * 9)
            if burst is not None and burst < 0.6:
                chip.hide_render = chip.hide_viewport = False
                chip.location = target + velocity * burst * 2.4 + Vector((0, 0, -1.4 * burst * burst))
                chip.scale = (2, 2, 2)
            else:
                chip.scale = (1, 1, 1)
        grip_local = Vector((0.25, -0.115 * math.sin(angle), 0.115 * math.cos(angle)))
        turn = drill.rotation_euler.to_matrix()
        return target + sunk + turn @ grip_local, target + sunk + turn @ Vector((0.385, 0, 0))

    return animate
