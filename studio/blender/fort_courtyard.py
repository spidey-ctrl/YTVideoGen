"""Asset: stone fort courtyard with arch gate, watchtower, banner, grass, cart and sky."""

import math
import random

import bpy
from mathutils import Vector

import common as c
import valley

ARCH_X, ARCH_HALF, ARCH_SPRING = -1.45, 0.72, 1.45
WALL_Y, WALL_TOP = 4.35, 4.1
BLOCK_W, BLOCK_H, GAP = 0.56, 0.27, 0.014


def _stones():
    colors = ["bda983", "ab9878", "cab68e", "9e8e72", "b49f7a", "c2b296"]
    return [c.material(f"stone{i}", col, rough=0.92, noise=0.28, noise_scale=4.5, bump=0.5)
            for i, col in enumerate(colors)]


def _arch_half_at(z):
    if z <= ARCH_SPRING:
        return ARCH_HALF
    h = z - ARCH_SPRING
    return math.sqrt(max(0.0, ARCH_HALF ** 2 - h ** 2))


def _course(rng, batches, x0, x1, z, y, depth, gate):
    x = x0 - rng.random() * BLOCK_W
    while x < x1:
        width = BLOCK_W * rng.uniform(0.75, 1.25)
        spans = [(max(x, x0), min(x + width, x1))]
        if gate:
            half = _arch_half_at(z - BLOCK_H / 2)
            if half > 0:
                lo, hi = ARCH_X - half - 0.17, ARCH_X + half + 0.17
                a, b = spans[0]
                spans = [(a, min(b, lo)), (max(a, hi), b)]
        for a, b in spans:
            if b - a > 0.05:
                idx = rng.randrange(len(batches))
                batches[idx].append(((b - a - GAP, depth, BLOCK_H - GAP),
                                     ((a + b) / 2, y + rng.uniform(-0.012, 0.012), z), (0, 0, 0)))
        x += width


def _walls(rng, stones):
    batches = [[] for _ in stones]
    for row in range(int(WALL_TOP / BLOCK_H)):
        z = row * BLOCK_H + BLOCK_H / 2
        _course(rng, batches, -6.0, 6.0, z, WALL_Y, 0.4, True)
        _course(rng, batches, 0.55, 1.75, z, WALL_Y - 0.5, 0.6, False)
    mortar = c.material("mortar", "6f685b", rough=1.0)
    c.box("back_left", (6.0 - ARCH_HALF + ARCH_X, 0.1, WALL_TOP),
          ((-6.0 + ARCH_X - ARCH_HALF) / 2, WALL_Y + 0.17, WALL_TOP / 2), mortar, bevel=0)
    c.box("back_right", (6.0 - ARCH_X - ARCH_HALF, 0.1, WALL_TOP),
          ((6.0 + ARCH_X + ARCH_HALF) / 2, WALL_Y + 0.17, WALL_TOP / 2), mortar, bevel=0)
    top = ARCH_SPRING + ARCH_HALF
    c.box("back_over", (ARCH_HALF * 2, 0.1, WALL_TOP - top),
          (ARCH_X, WALL_Y + 0.17, (WALL_TOP + top) / 2), mortar, bevel=0)
    c.box("buttress_core", (1.16, 0.5, WALL_TOP - 0.12), (1.15, WALL_Y - 0.45, (WALL_TOP - 0.12) / 2), mortar, bevel=0)
    c.box("buttress_cap", (1.20, 0.62, 0.14), (1.15, WALL_Y - 0.48, WALL_TOP - 0.04), stones[0], bevel=0.02)
    x = -5.9
    while x < 6.0:
        idx = rng.randrange(len(stones))
        batches[idx].append(((0.34, 0.4, 0.34), (x, WALL_Y, WALL_TOP + 0.16), (0, 0, 0)))
        x += 0.6
    return batches


def _gate(rng, stones, batches, textures):
    for i in range(13):
        a = math.pi * (i + 0.5) / 13
        r = ARCH_HALF + 0.11
        batches[rng.randrange(len(stones))].append((
            (0.24, 0.5, 0.21),
            (ARCH_X + r * math.cos(a), WALL_Y - 0.06, ARCH_SPRING + r * math.sin(a)),
            (0, math.pi / 2 - a, 0),
        ))
    for side in (-1, 1):
        for row in range(int(ARCH_SPRING / BLOCK_H)):
            batches[rng.randrange(len(stones))].append((
                (0.22, 0.5, BLOCK_H - GAP),
                (ARCH_X + side * (ARCH_HALF + 0.11), WALL_Y - 0.06, row * BLOCK_H + BLOCK_H / 2),
                (0, 0, 0),
            ))
    dark = c.material("tunnel", "4a3d2c", rough=1.0)
    for side in (-1, 1):
        c.box("tunnel_side", (0.1, 1.6, 2.4), (ARCH_X + side * (ARCH_HALF + 0.05), WALL_Y + 1.0, 1.2), dark)
    c.box("tunnel_roof", (1.7, 1.6, 0.1), (ARCH_X, WALL_Y + 1.0, 2.35), dark)
    c.card("gate_view", 1.5, 2.3, c.image_material("gate_view", textures / "gate_view.png", flat=True),
           location=(ARCH_X, WALL_Y + 1.75, 1.15))
    iron = c.material("iron", "26262a", rough=0.4, metal=0.8)
    for i in range(7):
        x = ARCH_X - 0.6 + i * 0.2
        top = ARCH_SPRING + _arch_half_at(ARCH_SPRING + abs(x - ARCH_X))
        c.box("portcullis", (0.028, 0.028, 0.46), (x, WALL_Y + 0.2, top - 0.2), iron, bevel=0.004)
    c.box("portcullis_bar", (1.3, 0.028, 0.035), (ARCH_X, WALL_Y + 0.2, 1.8), iron)
    lamp = bpy.data.lights.new("gate_glow", "AREA")
    lamp.color, lamp.energy, lamp.size = (1.0, 0.72, 0.36), 18.0, 1.2
    obj = c.link(bpy.data.objects.new("gate_glow", lamp))
    obj.location, obj.rotation_euler = (ARCH_X, WALL_Y + 0.35, 1.5), (math.radians(-90), 0, 0)


def _watchtower():
    red = c.material("lacquer", "a8281e", rough=0.45)
    tile = c.material("tile", "3a3d46", rough=0.55, noise=0.3, noise_scale=9)
    cx, base = -1.7, WALL_TOP + 0.05
    c.box("deck", (3.2, 1.2, 0.16), (cx, WALL_Y + 0.2, base), c.material("deck", "6a3a26", noise=0.2))
    for dx in (-1.35, -0.45, 0.45, 1.35):
        c.cylinder("pillar", 0.085, 1.25, (cx + dx, WALL_Y - 0.2, base + 0.7), red)
    c.box("rail", (3.0, 0.07, 0.07), (cx, WALL_Y - 0.3, base + 0.45), red)
    balusters = [((0.035, 0.035, 0.38), (cx - 1.35 + i * 0.15, WALL_Y - 0.3, base + 0.26), (0, 0, 0))
                 for i in range(19)]
    c.merged_boxes("balusters", balusters, red)
    c.box("beam", (3.2, 0.7, 0.16), (cx, WALL_Y, base + 1.34), red)
    c.box("attic", (2.7, 0.6, 0.55), (cx, WALL_Y + 0.05, base + 1.68), c.material("attic", "4a1f18"))
    brackets = [((0.09, 0.78, 0.09), (cx - 1.44 + i * 0.24, WALL_Y - 0.06, base + 1.46), (0, 0, 0))
                for i in range(13)]
    c.merged_boxes("brackets", brackets, red)

    def roof_point(u, t):
        half = 2.1 - 0.85 * t
        lift = 0.34 * abs(u) ** 3 * (1 - t)
        z = base + 1.36 + 0.95 * (t ** 1.5) + lift
        y = WALL_Y - 0.85 + 0.85 * t
        return (cx + u * half, y, z)

    nu, nt = 40, 8
    verts = [roof_point(i / nu * 2 - 1, j / nt) for j in range(nt + 1) for i in range(nu + 1)]
    faces = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i)
             for j in range(nt) for i in range(nu)]
    c.mesh_object("roof", verts, faces, tile)
    for i in range(0, nu + 1, 2):
        u = i / nu * 2 - 1
        c.tube("tile_rib", [roof_point(u, j / 4) for j in range(5)], 0.028, tile)
    c.tube("ridge", [roof_point(u / 4, 1) for u in range(-4, 5)], 0.07, tile)
    c.tube("eave", [roof_point(u / 8, 0) for u in range(-8, 9)], 0.045, tile)


def _banner(textures):
    mat = c.image_material("banner", textures / "banner.png", flat=False)
    nodes = mat.node_tree.nodes
    tex = next(n for n in nodes if n.type == "TEX_IMAGE")
    tex.extension = "CLIP"
    mat.node_tree.links.new(tex.outputs["Alpha"], nodes["Principled BSDF"].inputs["Alpha"])
    mat.surface_render_method = "DITHERED"
    cols, rows, width, height = 8, 20, 0.6, 1.52
    verts, uvs_at, faces = [], [], []
    for j in range(rows + 1):
        for i in range(cols + 1):
            u, v = i / cols, j / rows
            verts.append(((u - 0.5) * width, 0, (v - 1.0) * height))
            uvs_at.append((u, v))
    for j in range(rows):
        for i in range(cols):
            a = j * (cols + 1) + i
            faces.append((a, a + 1, a + cols + 2, a + cols + 1))
    obj = c.mesh_object("banner", verts, faces, mat, uvs=[uvs_at[v] for f in faces for v in f])
    obj.location = (-0.12, WALL_Y - 0.27, 3.45)
    obj.visible_shadow = False
    rod = c.box("banner_rod", (0.74, 0.05, 0.05), (-0.12, WALL_Y - 0.27, 3.46), c.material("rod", "3a2a1e"))
    rod.visible_shadow = False
    return obj, [v for v in verts]


def _ground(rng):
    dirt = c.material("dirt", "9a7448", rough=1.0, noise=0.35, noise_scale=2.4, bump=0.8)
    ground = c.mesh_object("ground", [(-20, -8, 0), (20, -8, 0), (20, 5.2, 0), (-20, 5.2, 0)],
                           [(0, 1, 2, 3)], dirt)
    ground.visible_shadow = False
    pebble = c.material("pebble", "b59a72", rough=0.9)
    pebbles = []
    for _ in range(260):
        s = rng.uniform(0.012, 0.04)
        pebbles.append(((s, s, s * 0.6), (rng.uniform(-3, 3), rng.uniform(0.8, 3.8), s * 0.2),
                        (0, 0, rng.random() * 3)))
    pebble_obj = c.merged_boxes("pebbles", pebbles, pebble, bevel=0.004)
    pebble_obj.visible_shadow = False


def _grass(rng):
    mats = [c.material(f"grass{i}", col, rough=0.65)
            for i, col in enumerate(["7cc423", "9ad636", "5ea31c", "b4e64a"])]
    for mat in mats:
        shader = mat.node_tree.nodes["Principled BSDF"]
        shader.inputs["Emission Color"].default_value = shader.inputs["Base Color"].default_value
        shader.inputs["Emission Strength"].default_value = 0.16
    buckets = [([], []) for _ in mats]

    def blade(x, y, height, k):
        verts, faces = buckets[k]
        a = rng.random() * math.tau
        side = Vector((math.cos(a), math.sin(a), 0)) * rng.uniform(0.006, 0.012)
        lean = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * height * 0.45
        base = len(verts)
        for t, w in ((0, 1.0), (0.45, 0.8), (0.78, 0.5), (1.0, 0.04)):
            p = Vector((x, y, height * (t - 0.18 * t * t))) + lean * t * t
            verts.extend([p - side * w, p + side * w])
        faces.extend([(base + i, base + i + 1, base + i + 3, base + i + 2) for i in (0, 2, 4)])

    def tuft(x, y, height, count, spread):
        k = rng.randrange(len(mats))
        for _ in range(count):
            blade(x + rng.gauss(0, spread), y + rng.gauss(0, spread), height * rng.uniform(0.55, 1.15), k)

    for _ in range(1550):
        x, y = rng.uniform(-3.4, 3.0), rng.uniform(-2.4, 0.95)
        near_stand = -0.08 < x < 0.65 and -0.15 < y < 0.72
        # Rich grass tufts wrap around the craftsman's ankles so he is grounded like the reference.
        feet_patch = (x + 0.44) ** 2 + (y - 0.22) ** 2 < 0.16
        low_path = -1.6 < x < 0.0 and -1.0 < y < -0.15
        height = 0.145 if feet_patch else 0.13 if near_stand else 0.18 if low_path else 0.30
        tuft(x, y, height, 14, 0.05)
    for _ in range(130):
        tuft(rng.uniform(-5, 5), rng.uniform(3.5, 4.05), 0.3, 22, 0.08)
    for _ in range(220):
        x, y = rng.uniform(-4, 4), rng.uniform(1.0, 3.4)
        if abs(x) > 0.9 + (y - 1.0) * 0.25:
            tuft(x, y, 0.2, 14, 0.06)
    for (verts, faces), mat in zip(buckets, mats):
        g_obj = c.mesh_object("grass", verts, faces, mat)
        g_obj.visible_shadow = False


def _cart(textures):
    wood = c.image_material("cart_wood", textures / "wood_dark.png")
    iron = c.material("cart_iron", "2b2b30", rough=0.4, metal=0.7)
    root = c.empty("cart", (-1.88, 1.72, 0))
    root.rotation_euler = (0, 0, math.radians(-22))
    parts = [c.box("bed", (0.9, 0.55, 0.1), (0, 0, 0.52), wood, root)]
    for y in (-0.27, 0.27):
        parts.append(c.box("side", (0.9, 0.05, 0.22), (0, y, 0.66), wood, root))
        wheel = c.empty("wheel", (0.12, y * 1.35, 0.36), root)
        parts.append(c.tube("rim", [(0.34 * math.cos(a * math.tau / 16), 0, 0.34 * math.sin(a * math.tau / 16))
                                    for a in range(17)], 0.04, wood, wheel))
        for i in range(8):
            a = i * math.tau / 8
            parts.append(c.tube("spoke", [(0, 0, 0), (0.32 * math.cos(a), 0, 0.32 * math.sin(a))], 0.018, wood, wheel))
        parts.append(c.cylinder("hub", 0.07, 0.1, (0, 0, 0), iron, wheel, rotation=(math.pi / 2, 0, 0)))
    parts.append(c.box("shaft", (0.75, 0.06, 0.06), (-0.76, 0, 0.46), wood, root, rotation=(0, math.radians(-18), 0)))
    for p in parts:
        p.visible_shadow = False


def _sky_and_sun():
    world = bpy.data.worlds.new("sky")
    bpy.context.scene.world = world
    world.use_nodes = True
    nodes, links = world.node_tree.nodes, world.node_tree.links
    coords = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1.0, 1.0, 2.4)
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.6
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.62
    clouds = nodes.new("ShaderNodeValToRGB")
    clouds.color_ramp.elements[0].position = 0.5
    clouds.color_ramp.elements[0].color = c.rgb("4f97e6")
    clouds.color_ramp.elements[1].position = 0.68
    clouds.color_ramp.elements[1].color = c.rgb("f6f9ff")
    links.new(coords.outputs["Generated"], mapping.inputs["Vector"])
    links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], clouds.inputs["Fac"])
    background = nodes["Background"]
    # Blue cloudy sky directly; slightly cool warm sky bounce so key sunlight sculpts contrast cleanly.
    seen = nodes.new("ShaderNodeLightPath")
    pick = nodes.new("ShaderNodeMix")
    pick.data_type = "RGBA"
    pick.inputs[6].default_value = c.rgb("9298a4")
    links.new(seen.outputs["Is Camera Ray"], pick.inputs[0])
    links.new(clouds.outputs["Color"], pick.inputs[7])
    links.new(pick.outputs[2], background.inputs["Color"])
    background.inputs["Strength"].default_value = 0.85

    sun = bpy.data.lights.new("sun", "SUN")
    sun.color, sun.energy, sun.angle = (1.0, 0.87, 0.65), 4.0, math.radians(0.85)
    obj = c.link(bpy.data.objects.new("sun", sun))
    obj.rotation_euler = (math.radians(45), math.radians(-33), 0)


def build(textures):
    rng = random.Random(11)
    stones = _stones()
    stone_batches = _walls(rng, stones)
    _gate(rng, stones, stone_batches, textures)
    for i, (items, mat) in enumerate(zip(stone_batches, stones)):
        if items:
            c.merged_boxes(f"stone_batch_{i}", items, mat, bevel=0.02)
    _watchtower()
    # Shadows of the wall and tower would fall outward as a dark blot across the valley.
    for obj in bpy.context.scene.collection.objects:
        obj.visible_shadow = False
    banner, rest = _banner(textures)
    _ground(rng)
    _grass(rng)
    _cart(textures)
    march = valley.build(textures)
    _sky_and_sun()

    def animate(t):
        march(t)
        for vertex, (x, y, z) in zip(banner.data.vertices, rest):
            hang = -z / 1.52
            vertex.co.y = y + 0.055 * hang * math.sin(t * 3.2 + z * 5.0 + x * 3.0)
        banner.data.update()

    return animate
