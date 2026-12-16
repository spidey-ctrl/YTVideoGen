"""Asset: the valley below the fort, with fields, a road, trees, hills and a marching army."""

import math
import random

import common as c

FLOOR = -9.0
HEAD_Y = 22.0


def road_x(y):
    return 9.0 + 6.0 * math.sin(y * 0.055)


def build(textures):
    """Returns animate(t), which marches the army toward the fort."""
    rng = random.Random(31)

    def drawn(name):
        return c.image_material(name, textures / f"{name}.png", flat=True)

    def quad(x0, x1, y0, y1, z, mat):
        c.mesh_object("patch", [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], mat)

    def standing(name, width, height, mat, x, y, base=0.0):
        card = c.card(name, width, height, mat, location=(x, y, FLOOR + base + height / 2))
        card.visible_shadow = False
        return card

    grass = c.material("valley_grass", "74b830", rough=1.0, noise=0.3, noise_scale=0.25)
    quad(-120, 120, 6, 190, FLOOR, grass)
    slope = c.mesh_object("slope", [(-40, 6.1, -0.05), (40, 6.1, -0.05), (40, 15, FLOOR), (-40, 15, FLOOR)],
                  [(0, 1, 2, 3)], grass)
    slope.visible_shadow = False
    fields = [c.material(f"field{i}", col, rough=1.0, noise=0.3, noise_scale=1.6) for i, col in
              enumerate(["8cc63a", "c2bc4c", "58a232", "a4cc46"])]
    for i in range(16):
        for j in range(14):
            x, y = -64 + i * 8, 30 + j * 8.5
            if abs(x + 3.4 - road_x(y)) > 7 and rng.random() < 0.7:
                quad(x, x + 6.8, y, y + 7.2, FLOOR + 0.03 + rng.random() * 0.02, rng.choice(fields))
    road = c.material("road", "bd9260", rough=1.0, noise=0.3, noise_scale=1.4)
    for k in range(84):
        y0, y1 = 10 + k * 2, 12.05 + k * 2
        c.mesh_object("road", [(road_x(y0) - 2.1, y0, FLOOR + 0.08), (road_x(y0) + 2.1, y0, FLOOR + 0.08),
                               (road_x(y1) + 2.1, y1, FLOOR + 0.08), (road_x(y1) - 2.1, y1, FLOOR + 0.08)],
                      [(0, 1, 2, 3)], road)

    blades = [c.flat_material(f"verge{i}", col) for i, col in enumerate(["6fb82a", "8fd03a"])]
    buckets = [([], []) for _ in blades]
    for _ in range(5200):
        y = rng.uniform(13, 40)
        x = road_x(y) + rng.choice((-1, 1)) * rng.uniform(2.1, 7.0)
        verts, faces = rng.choice(buckets)
        base, h = len(verts), rng.uniform(0.18, 0.5)
        verts.extend([(x - 0.04, y, FLOOR), (x + 0.04, y, FLOOR), (x + rng.uniform(-0.15, 0.15), y, FLOOR + h)])
        faces.append((base, base + 1, base + 2))
    for (verts, faces), mat in zip(buckets, blades):
        c.mesh_object("verge", verts, faces, mat)

    trees = [drawn(f"tree_{i}") for i in range(3)]
    for _ in range(620):
        x, y = rng.uniform(-70, 70), rng.uniform(17, 128)
        if abs(x - road_x(y)) > 7.5:
            s = rng.uniform(1.3, 2.8)
            standing("tree", s, s * 1.07, rng.choice(trees), x, y)
    standing("hills", 270, 24, drawn("hills"), 0, 132)
    standing("mountains", 360, 54, drawn("mountains"), 0, 176)

    marching = []
    soldiers = [drawn("soldier_0"), drawn("soldier_1")]

    def soldier(x, y):
        card = standing("soldier", 0.95, 1.9, soldiers[0], x, y)
        marching.append((card, y, card.location.z, rng.randrange(2)))

    for rank in range(18):
        for file in range(5):
            y = HEAD_Y + 3 + rank * 1.5
            soldier(road_x(y) - 1.5 + file * 0.75, y)
    centre = road_x(HEAD_Y)
    for dx in (-1.35, 1.35):
        soldier(centre + dx, HEAD_Y - 1.3)

    red = c.material("litter_red", "b32a20", rough=0.6)
    gold = c.material("litter_gold", "e6b43a", rough=0.4)
    litter = c.empty("litter", (centre, HEAD_Y, FLOOR))
    c.box("platform", (2.1, 0.9, 0.22), (0, 0, 1.25), red, litter)
    c.box("trim", (2.2, 0.95, 0.07), (0, 0, 1.38), gold, litter)
    for x in (-0.92, 0.92):
        c.box("leg", (0.1, 0.1, 1.2), (x, -0.35, 0.62), gold, litter)
    lord = c.card("commander", 1.9, 2.44, drawn("commander"), litter, (0, -0.1, 2.55))
    lord.visible_shadow = False
    c.cylinder("pole", 0.05, 3.4, (-0.85, 0.2, 3.0), gold, litter, segments=8)
    c.cylinder("parasol_rim", 1.5, 0.12, (-0.5, 0.2, 4.55), gold, litter, segments=20)
    c.cylinder("parasol", 1.42, 0.55, (-0.5, 0.2, 4.86), red, litter, radius2=0.08, segments=20)

    puff = drawn("dust")
    puff.surface_render_method = "BLENDED"
    for _ in range(46):
        y = rng.uniform(HEAD_Y + 12, HEAD_Y + 34)
        s = rng.uniform(1.4, 3.6)
        standing("dust", s, s, puff, road_x(y) + rng.choice((-1, 1)) * rng.uniform(1.2, 3.4), y)

    def animate(t):
        step = -0.55 * t
        for card, y, z, phase in marching:
            beat = t * 3.2 + phase * 0.5
            card.location.y = y + step
            card.location.z = z + 0.07 * abs(math.sin(beat * math.pi))
            card.data.materials[0] = soldiers[int(beat) % 2]
        litter.location.y = HEAD_Y + step
        litter.location.z = FLOOR + 0.05 * abs(math.sin(t * 3.2 * math.pi))

    return animate
