"""Asset: open field outside 1650s Magdeburg, with town wall, gate tower, gabled roofs, the
cathedral's twin spires, trees, hills, a flag in the wind, drifting clouds and dust.

Otto's spot is the origin; the town lies toward +y. Place settings:

    trestle  [x, y, top]: a wooden stand whose cradle top is at that height (leave out for none)
    dust     [{"at": [x, y, z], "start": seconds, "size": metres}]: puffs that swell and fade
"""

import math
import random

import bpy
from mathutils import Vector

import common as c

WALL_Y, WALL_TOP = 9.0, 1.9


def _textured(textures, name, rough=0.9, glow=0.0):
    mat = c.image_material(name, textures / f"magdeburg_field_{name}.png")
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Specular IOR Level"].default_value = 0.15
    if glow:
        picture = next(n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE")
        mat.node_tree.links.new(picture.outputs["Color"], shader.inputs["Emission Color"])
        shader.inputs["Emission Strength"].default_value = glow
    return mat


def _cutout(textures, name, strength=1.0):
    return c.image_material(name, textures / f"magdeburg_field_{name}.png", flat=True, strength=strength)


def _quad(points, mat, tile=None, name="face"):
    """A face whose texture repeats every `tile` metres (width, height), or fills it once."""
    points = [Vector(p) for p in points]
    if tile:
        along = (points[1] - points[0]).normalized()
        normal = along.cross(points[-1] - points[0]).normalized()
        upward = normal.cross(along)
        uvs = [((p - points[0]).dot(along) / tile[0], (p - points[0]).dot(upward) / tile[1]) for p in points]
    else:
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)][:len(points)]
    return c.mesh_object(name, points, [tuple(range(len(points)))], mat, uvs=uvs)


def _block(x0, x1, y0, y1, z0, z1, mat, tile):
    """The faces of a box that can be seen from the field."""
    _quad([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], mat, tile)
    _quad([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], mat, tile)
    _quad([(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], mat, tile)
    _quad([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], mat, tile)


def _spire(x, y, base, half, height, mat, sides=4, turn=math.pi / 4):
    corners = [(x + half * math.cos(turn + i * math.tau / sides), y + half * math.sin(turn + i * math.tau / sides), base)
               for i in range(sides)]
    for i in range(sides):
        _quad([corners[i], corners[(i + 1) % sides], (x, y, base + height)], mat, (1.0, 1.0))


def _town(rng, stone, tiles, textures):
    dark = c.flat_material("opening", "2a1f26")
    gold = c.material("finial", "e0b040", rough=0.35, metal=0.6)
    # The wall, with its walk and merlons.
    _block(-18, 14, WALL_Y, WALL_Y + 0.6, 0, WALL_TOP, stone, (2.0, 2.0))
    _block(-18, 14, WALL_Y - 0.08, WALL_Y + 0.6, WALL_TOP, WALL_TOP + 0.12, stone, (1.1, 1.1))
    x = -17.8
    while x < 14:
        _block(x, x + 0.34, WALL_Y - 0.06, WALL_Y + 0.2, WALL_TOP + 0.12, WALL_TOP + 0.42, stone, (0.8, 0.8))
        x += 0.62

    def arch(x, y, half, spring, mat):
        edge = [(x - half, y, 0), (x + half, y, 0)]
        edge += [(x + half * math.cos(a), y, spring + half * math.sin(a))
                 for a in (math.pi * i / 10 for i in range(11))]
        c.mesh_object("arch", edge, [tuple(range(len(edge)))], mat)

    # Gate tower.
    gx = -3.5
    _block(gx - 0.75, gx + 0.75, WALL_Y - 0.5, WALL_Y + 0.8, 0, 3.0, stone, (1.8, 1.8))
    arch(gx, WALL_Y - 0.52, 0.42, 0.9, dark)
    for dx in (-0.3, 0.3):
        arch_window = [(gx + dx + ex, WALL_Y - 0.52, z) for ex, z in ((-0.1, 2.15), (0.1, 2.15), (0.1, 2.55),
                                                                    (0, 2.68), (-0.1, 2.55))]
        c.mesh_object("window", arch_window, [(0, 1, 2, 3, 4)], dark)
    _spire(gx, WALL_Y + 0.15, 3.0, 1.2, 1.0, tiles)
    c.cylinder("knob", 0.07, 0.26, (gx, WALL_Y + 0.15, 4.06), gold)
    # Round towers.
    for tx, radius, height in ((1.9, 0.62, 2.8), (-8.0, 0.7, 2.7), (7.5, 0.7, 2.9)):
        ring = [(tx + radius * math.cos(math.pi + math.pi * i / 10), WALL_Y - radius * 0.2
                 + radius * math.sin(math.pi + math.pi * i / 10)) for i in range(11)]
        for (ax, ay), (bx, by) in zip(ring, ring[1:]):
            _quad([(ax, ay, 0), (bx, by, 0), (bx, by, height), (ax, ay, height)], stone, (1.4, 1.4))
        _spire(tx, WALL_Y - radius * 0.2, height, radius * 1.3, 1.35, tiles, sides=10, turn=0)
        _quad([(tx - 0.08, WALL_Y - radius * 1.22, 1.9), (tx + 0.08, WALL_Y - radius * 1.22, 1.9),
               (tx + 0.08, WALL_Y - radius * 1.22, 2.3), (tx - 0.08, WALL_Y - radius * 1.22, 2.3)], dark)
        c.cylinder("knob", 0.05, 0.2, (tx, WALL_Y - radius * 0.2, height + 1.4), gold)

    # Gabled houses behind the wall.
    fronts = [_textured(textures, f"house_{i}", glow=0.12) for i in range(3)]
    for row, (y, low, high) in enumerate(((10.4, 2.1, 2.9), (12.6, 2.7, 3.7))):
        x = -13.0 + row * 0.5
        while x < 11.0:
            width = rng.uniform(0.85, 1.35)
            eave = rng.uniform(low, high)
            ridge = eave + width * rng.uniform(0.5, 0.75)
            front = rng.choice(fronts)
            near = y + rng.uniform(-0.25, 0.25)
            _quad([(x, near, 0), (x + width, near, 0), (x + width, near, eave), (x, near, eave)], front,
                  (width * 1.02, 1.7))
            middle = x + width / 2
            _quad([(x, near, eave), (x + width, near, eave), (middle, near, ridge)], front, (width * 1.02, 1.7))
            over = 0.1
            for side, edge in ((-1, x - over), (1, x + width + over)):
                _quad([(edge, near - over, eave - 0.1), (edge, near + 1.4, eave - 0.1),
                       (middle, near + 1.4, ridge + 0.05), (middle, near - over, ridge + 0.05)], tiles, (1.3, 1.3))
                c.tube("barge", [(edge, near - over, eave - 0.1), (middle, near - over, ridge + 0.05)], 0.035,
                       dark)
            if rng.random() < 0.6:
                cx = x + width * 0.22
                _block(cx, cx + 0.16, near + 0.1, near + 0.3, eave, ridge + 0.12, stone, (0.7, 0.7))
            x += width + rng.uniform(0.02, 0.18)

    # The cathedral's two towers.
    pale = _textured(textures, "stone", glow=0.22)
    slate = c.material("slate", "3f6f72", rough=0.55, noise=0.25, noise_scale=5)
    for sx in (-1.75, -0.65):
        _block(sx - 0.42, sx + 0.42, 17.0, 17.8, 0, 5.1, pale, (1.7, 1.7))
        for z in (3.7, 4.55):
            for dx in (-0.18, 0.18):
                c.mesh_object("lancet", [(sx + dx + ex, 16.98, z + ez) for ex, ez in
                                         ((-0.08, 0), (0.08, 0), (0.08, 0.38), (0, 0.52), (-0.08, 0.38))],
                              [(0, 1, 2, 3, 4)], dark)
        _spire(sx, 17.4, 5.1, 0.62, 2.1, slate, sides=8, turn=math.pi / 8)
        c.cylinder("knob", 0.05, 0.3, (sx, 17.4, 7.3), gold)
    _block(-1.4, -1.0, 17.3, 17.9, 0, 4.3, pale, (1.7, 1.7))


def _grass(rng):
    mats = []
    for i, color in enumerate(("6f9e22", "93bf2e", "527f1d", "b9c944", "c2a64c")):
        mat = c.material(f"field_grass{i}", color, rough=0.7)
        shader = mat.node_tree.nodes["Principled BSDF"]
        shader.inputs["Emission Color"].default_value = shader.inputs["Base Color"].default_value
        shader.inputs["Emission Strength"].default_value = 0.2
        mats.append(mat)
    buckets = [([], []) for _ in mats]

    def tuft(x, y, height, count, spread):
        verts, faces = buckets[rng.choices(range(len(mats)), (4, 4, 3, 2, 1))[0]]
        for _ in range(count):
            bx, by = x + rng.gauss(0, spread), y + rng.gauss(0, spread)
            tall = height * rng.uniform(0.55, 1.2)
            a = rng.random() * math.tau
            side = Vector((math.cos(a), math.sin(a), 0)) * rng.uniform(0.006, 0.013)
            lean = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * tall * 0.45
            base = len(verts)
            for t, w in ((0, 1.0), (0.45, 0.8), (0.78, 0.5), (1.0, 0.04)):
                p = Vector((bx, by, tall * (t - 0.18 * t * t))) + lean * t * t
                verts.extend([p - side * w, p + side * w])
            faces.extend([(base + i, base + i + 1, base + i + 3, base + i + 2) for i in (0, 2, 4)])

    def trodden(x, y):
        """Bare earth where Otto stands and along the cart track to the gate."""
        track = -3.5 * max(0.0, y - 0.5) / 8.0
        return (x / 0.65) ** 2 + ((y + 0.4) / 0.9) ** 2 < 1.0 or abs(x - track) < 0.3 + 0.07 * y

    for count, x_span, y_span, height, blades in ((1500, (-4, 4), (-2.5, 2.5), 0.2, 14),
                                                  (1500, (-7, 7), (2.5, 6.0), 0.24, 11),
                                                  (900, (-12, 11), (6.0, 8.9), 0.28, 10)):
        for _ in range(count):
            x, y = rng.uniform(*x_span), rng.uniform(*y_span)
            if not trodden(x, y):
                tuft(x, y, height, blades, 0.06)
            elif rng.random() < 0.06:
                tuft(x, y, 0.06, 6, 0.03)
    for (verts, faces), mat in zip(buckets, mats):
        grass = c.mesh_object("grass", verts, faces, mat)
        grass.visible_shadow = False


def _trees(rng, textures):
    mats = [_cutout(textures, f"tree_{i}") for i in range(3)]
    for x, y, size in ((-5.3, 7.9, 2.3), (-2.35, 8.3, 1.2), (0.55, 8.5, 1.0), (3.6, 7.6, 2.4), (-7.4, 6.5, 2.7),
                       (5.6, 8.2, 1.9), (-10.0, 8.0, 2.2), (9.0, 7.0, 2.6)):
        card = c.card("tree", size, size * 1.2, rng.choice(mats), location=(x, y, size * 0.59))
        card.visible_shadow = False


def _fence(wood):
    for x0, x1, y in ((-7.0, -2.9, 5.4), (0.9, 6.0, 5.8)):
        x = x0
        while x < x1:
            c.box("post", (0.09, 0.09, 0.62), (x, y, 0.31), wood, bevel=0.012)
            x += 0.68
        for z in (0.3, 0.52):
            c.box("rail", (x1 - x0, 0.05, 0.07), ((x0 + x1) / 2 - 0.1, y, z), wood, bevel=0.008)


def _stores(wood):
    """Barrels and sacks set down by the track, for something between Otto and the wall."""
    iron = c.material("hoop", "35302f", rough=0.5, metal=0.6)
    sacking = c.material("sacking", "c4a06a", rough=1.0, noise=0.3, noise_scale=14, bump=0.6)
    for x, y, size, lying in ((-1.32, 2.5, 1.0, False), (-1.75, 2.9, 0.85, False), (0.98, 3.3, 0.9, False),
                              (1.35, 2.6, 0.8, True)):
        barrel = c.empty("barrel", (x, y, 0.3 * size if not lying else 0.22 * size))
        barrel.scale = (size,) * 3
        barrel.rotation_euler = (0, math.pi / 2 if lying else 0, math.radians(25) if lying else 0)
        for z, low, high in ((-0.15, 0.18, 0.23), (0.15, 0.23, 0.18)):
            c.cylinder("staves", low, 0.3, (0, 0, z), wood, barrel, radius2=high)
        for z, r in ((-0.27, 0.19), (-0.1, 0.222), (0.1, 0.222), (0.27, 0.19)):
            c.cylinder("band", r + 0.008, 0.035, (0, 0, z), iron, barrel)
    for x, y, r in ((-1.0, 2.9, 0.17), (0.72, 3.0, 0.15), (1.2, 3.5, 0.19)):
        for z, wide, deep in ((r * 0.8, r, r * 1.5), (r * 1.75, r * 0.45, r * 0.5)):
            c.cylinder("sack", wide, deep, (x, y, z), sacking, radius2=wide * 0.55, segments=14)


def _flag(textures):
    """A banner on a pole, left of the road; returns a function that waves it."""
    pole = c.material("flag_pole", "6a4630", rough=0.7)
    x, y = -2.35, 5.0
    c.cylinder("pole", 0.035, 2.7, (x, y, 1.35), pole)
    c.cylinder("pole_tip", 0.05, 0.12, (x, y, 2.75), c.material("flag_tip", "e0b040", rough=0.3, metal=0.5))
    cols, rows, width, height = 12, 4, 0.85, 0.54
    verts = [(x + width * i / cols, y, 2.62 - height * j / rows) for j in range(rows + 1) for i in range(cols + 1)]
    faces, uvs = [], []
    for j in range(rows):
        for i in range(cols):
            a = j * (cols + 1) + i
            faces.append((a, a + cols + 1, a + cols + 2, a + 1))
            for ci, ri in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)):
                uvs.append((ci / cols, 1 - ri / rows))
    cloth = c.mesh_object("flag", verts, faces, _textured(textures, "flag", glow=0.25), uvs=uvs)

    def wave(t):
        for vertex, (vx, vy, vz) in zip(cloth.data.vertices, verts):
            along = (vx - x) / width
            vertex.co.y = vy + 0.09 * along * math.sin(t * 7.5 - along * 6.5)
            vertex.co.z = vz - 0.07 * along * along + 0.025 * along * math.sin(t * 6.0 - along * 5.0)
        cloth.data.update()

    return wave


def _trestle(wood, x, y, top, shade):
    """A plain square stool with a low wooden ring on it, in which a 50 cm ball rests with its
    middle 0.18 above `top`. Everything that holds it is underneath."""

    def beam(size, location, rotation=(0, 0, 0)):
        obj = c.box("trestle", size, location, wood, bevel=0.012, rotation=rotation)
        c.hull(obj, 0.006)

    plank = top - 0.075
    beam((0.38, 0.38, 0.06), (x, y, plank - 0.03))
    around = [(x + 0.14 * math.cos(i * math.tau / 32), y + 0.14 * math.sin(i * math.tau / 32), top - 0.057)
              for i in range(33)]
    c.tube("trestle_ring", around, 0.025, wood)
    c.tube("trestle_ring_ink", around, 0.031, c.ink_hull_material()).visible_shadow = False
    ground = c.card("trestle_shadow", 1.0, 0.62, shade, location=(x, y, 0.014))
    ground.rotation_euler = (math.pi / 2, 0, 0)
    ground.visible_shadow = False
    for dx in (-0.13, 0.13):
        for dy in (-0.11, 0.11):
            length = plank - 0.05
            beam((0.055, 0.055, length), (x + dx * 1.2, y + dy * 1.2, length / 2),
                 (math.radians(5 if dy < 0 else -5), math.radians(6 if dx < 0 else -6), 0))


def _sky_and_sun():
    world = bpy.data.worlds.new("sky")
    bpy.context.scene.world = world
    world.use_nodes = True
    nodes, links = world.node_tree.nodes, world.node_tree.links
    coords = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1.0, 1.0, 3.2)
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 4.2
    noise.inputs["Detail"].default_value = 9.0
    noise.inputs["Roughness"].default_value = 0.6
    links.new(coords.outputs["Generated"], mapping.inputs["Vector"])
    links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    # Blue deepening upward, pale and warm at the horizon.
    split = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coords.outputs["Generated"], split.inputs[0])
    sky = nodes.new("ShaderNodeValToRGB")
    ramp = sky.color_ramp
    ramp.elements[0].position, ramp.elements[0].color = 0.0, c.rgb("f6e2c0")
    ramp.elements[1].position, ramp.elements[1].color = 0.09, c.rgb("9ccaf2")
    ramp.elements.new(0.34).color = c.rgb("3f7fd6")
    links.new(split.outputs["Z"], sky.inputs["Fac"])
    cover = nodes.new("ShaderNodeMapRange")
    cover.inputs["From Min"].default_value, cover.inputs["From Max"].default_value = 0.5, 0.66
    cover.clamp = True
    links.new(noise.outputs["Fac"], cover.inputs["Value"])
    clouded = nodes.new("ShaderNodeMix")
    clouded.data_type = "RGBA"
    links.new(cover.outputs["Result"], clouded.inputs[0])
    links.new(sky.outputs["Color"], clouded.inputs[6])
    clouded.inputs[7].default_value = c.rgb("fff4e8")
    # The camera sees the blue sky; surfaces are lit by a warmer ambient light.
    seen = nodes.new("ShaderNodeLightPath")
    pick = nodes.new("ShaderNodeMix")
    pick.data_type = "RGBA"
    pick.inputs[6].default_value = c.rgb("a79a98")
    links.new(seen.outputs["Is Camera Ray"], pick.inputs[0])
    links.new(clouded.outputs[2], pick.inputs[7])
    background = nodes["Background"]
    links.new(pick.outputs[2], background.inputs["Color"])
    background.inputs["Strength"].default_value = 0.95

    for name, color, energy, rotation in (("sun", (1.0, 0.84, 0.6), 3.6, (52, 32, 0)),
                                          ("rim", (0.62, 0.74, 1.0), 1.2, (-50, -35, 0))):
        light = bpy.data.lights.new(name, "SUN")
        light.color, light.energy, light.angle = color, energy, math.radians(2)
        light.use_shadow = name == "sun"
        obj = c.link(bpy.data.objects.new(name, light))
        obj.rotation_euler = tuple(math.radians(v) for v in rotation)

    def drift(t):
        mapping.inputs["Location"].default_value = (t * 0.025, 0.0, 0.0)

    return drift


def build(textures, place):
    rng = random.Random(1654)
    stone = _textured(textures, "stone")
    tiles = _textured(textures, "roof", rough=0.7, glow=0.08)
    wood = _textured(textures, "wood", rough=0.75)
    _quad([(-40, -10, 0), (40, -10, 0), (40, 30, 0), (-40, 30, 0)], _textured(textures, "ground"), (4.0, 4.0),
          "ground")
    _town(rng, stone, tiles, textures)
    # Nothing of the town casts shadows: they would only darken what stands behind it.
    for obj in bpy.context.scene.collection.objects:
        obj.visible_shadow = False
    c.card("hills", 60.0, 60.0 * 400 / 2048, _cutout(textures, "hills"), location=(0, 34.0, 1.9))
    _grass(rng)
    _trees(rng, textures)
    _fence(wood)
    _stores(wood)
    wave = _flag(textures)
    if "trestle" in place:
        shade = _cutout(textures, "shadow")
        shade.surface_render_method = "BLENDED"
        _trestle(wood, *place["trestle"], shade)
    drift = _sky_and_sun()

    mote = c.flat_material("mote", "fff0c4")
    motes = []
    for _ in range(46):
        at = Vector((rng.uniform(-2.2, 2.2), rng.uniform(0.6, 4.0), rng.uniform(0.25, 2.4)))
        motes.append((c.box("mote", (0.011,) * 3, at, mote, bevel=0.004), at, rng.random() * math.tau))
    puffs = []
    for puff in place.get("dust", []):
        mat = _cutout(textures, "dust")
        mat.surface_render_method = "BLENDED"
        puffs.append((c.card("puff", 1.0, 1.0, mat), puff))

    def animate(view):
        t = view["t"]
        drift(t)
        wave(t)
        for obj, home, phase in motes:
            obj.location = home + Vector((0.09 * t + 0.04 * math.sin(t * 2.2 + phase), 0,
                                          0.05 * math.sin(t * 1.7 + phase)))
        for card, puff in puffs:
            age = (t - puff["start"]) / 0.6
            card.hide_render = card.hide_viewport = not 0 <= age < 1
            size = puff.get("size", 0.5) * (0.35 + 0.65 * math.sqrt(max(0.0, age)))
            card.scale = (size, size, size * (1 - 0.5 * max(0.0, age)))
            card.location = Vector(puff["at"]) + Vector((0, 0, size * 0.25))
        return None

    return animate
