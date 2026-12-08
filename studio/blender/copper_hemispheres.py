"""Asset: the Hero Object, two copper hemispheres about 50 cm across, split down the middle.

Place settings (times are seconds from the start of the Shot; "keys" means one value or
[[seconds, value], ...]):

    centre   keys: where the closed ball's middle is, [x, y, z]
    gap      keys: how far each half stands from the middle; 0 is joined, 0.01 cracked open
    show     keys: degrees each half turns its hollow toward the camera
    roll     keys: degrees the whole ball is turned like a wheel, seen from the front
    yaw      keys: degrees the whole ball is turned round its upright axis
    tap      keys: 0 shut, 1 open
    seal     true shows the waxed leather ring between the rims (on the left half while apart)
    section  true cuts away the front, showing the hollow inside
    ropes    metres of rope running out from each pull ring (0 for none)
    knock    second at which the halves strike: they jolt and strokes flash round the seam

It publishes empties other assets can hold on to: <name>.hold_left, <name>.hold_right (outer
front of each half), <name>.ring_left, <name>.ring_right.
"""

import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import common as c

RADIUS, WALL = 0.25, 0.022
TAP_DIRECTION = Vector((0.62, -0.18, 0.76)).normalized()


def _painted(textures, name, dents=0.0):
    """Flat material that looks its colour up from a drawn lit ball, so copper reads the same
    under any light. dents adds hammer marks fixed to the metal, so that turning it can be seen."""
    mat = bpy.data.materials.new(f"copper_{name}")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    geometry = nodes.new("ShaderNodeNewGeometry")
    # The surface direction as the camera sees it; animate() keeps the two axes up to date.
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
    picture.image = bpy.data.images.load(str(textures / f"copper_hemispheres_{name}.png"))
    picture.extension = "EXTEND"
    links.new(mapping.outputs[0], picture.inputs["Vector"])
    colour = picture.outputs["Color"]
    if dents:
        coords = nodes.new("ShaderNodeTexCoord")
        for kind, scale, low, high in (("ShaderNodeTexVoronoi", 26.0, 1 - dents, 1 + dents),
                                       ("ShaderNodeTexNoise", 7.0, 1 - dents * 2.2, 1 + dents * 1.6)):
            pattern = nodes.new(kind)
            pattern.inputs["Scale"].default_value = scale
            links.new(coords.outputs["Object"], pattern.inputs["Vector"])
            span = nodes.new("ShaderNodeMapRange")
            if kind == "ShaderNodeTexNoise":
                span.inputs["From Min"].default_value, span.inputs["From Max"].default_value = 0.35, 0.65
                source = pattern.outputs["Fac"]
            else:
                source = pattern.outputs["Color"]
            span.inputs["To Min"].default_value, span.inputs["To Max"].default_value = low, high
            links.new(source, span.inputs["Value"])
            times = nodes.new("ShaderNodeVectorMath")
            times.operation = "SCALE"
            links.new(colour, times.inputs[0])
            links.new(span.outputs["Result"], times.inputs["Scale"])
            colour = times.outputs[0]
    emission = nodes.new("ShaderNodeEmission")
    links.new(colour, emission.inputs["Color"])
    links.new(emission.outputs[0], nodes["Material Output"].inputs["Surface"])
    return mat


def _turned(name, profile, materials, parent, start=0.0, sweep=math.tau, segments=96, outline=0.0065):
    """A solid made by turning a profile of (x, radius, material) round the x axis."""
    closed = abs(sweep - math.tau) < 1e-6
    steps = segments if closed else segments // 2
    verts, faces, picks = [], [], []
    rings = steps if closed else steps + 1
    for j in range(rings):
        a = start + sweep * j / steps
        for x, r, _ in profile:
            verts.append((x, r * math.cos(a), r * math.sin(a)))
    n = len(profile)
    for j in range(steps):
        k = (j + 1) % rings
        for i in range(n - 1):
            faces.append((j * n + i, j * n + i + 1, k * n + i + 1, k * n + i))
            picks.append(profile[i][2])
    if not closed:
        for j in (0, steps):
            faces.append(tuple(j * n + i for i in range(n)))
            picks.append(len(materials) - 1)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    for mat in materials:
        mesh.materials.append(mat)
    for polygon, pick in zip(mesh.polygons, picks):
        polygon.material_index = pick
        polygon.use_smooth = True
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.set_sharp_from_angle(angle=math.radians(38))
    obj = c.link(bpy.data.objects.new(name, mesh), parent)
    if outline:
        c.hull(obj, outline)
    return obj


def _ring(name, radius, thickness, mat, parent, location, plane="yz", ink=0.006):
    def point(i):
        a = i * math.tau / 24
        u, v = radius * math.cos(a), radius * math.sin(a)
        return (0, u, v) if plane == "yz" else (u, 0, v)

    for label, extra, material in (("", 0.0, mat), ("_ink", ink, c.ink_hull_material())):
        obj = c.tube(name + label, [point(i) for i in range(25)], thickness + extra, material, parent)
        obj.location = location
        obj.visible_shadow = not extra


def build(textures, place):
    name = place["name"]
    outer = _painted(textures, "outer", dents=0.055)
    inner = _painted(textures, "inner", dents=0.05)
    rim = _painted(textures, "rim")
    brass = _painted(textures, "brass")
    leather = c.flat_material("seal_leather", "5a3620")
    hemp = c.flat_material("rope_hemp", "b98f52")
    section = place.get("section", False)
    # Cut away the quarter turns that face the camera (-y).
    start, sweep = (-math.pi / 2, math.pi) if section else (0.0, math.tau)

    ball = c.empty(f"{name}_ball")
    halves, rings, taps = [], [], []
    for side, label in ((-1, "left"), (1, "right")):
        half = c.empty(f"{name}_{label}", parent=ball)
        halves.append(half)
        # (x outward from the rim, radius, material of the band that starts here)
        profile = [(RADIUS * math.sin(a), RADIUS * math.cos(a), 0)
                   for a in (math.radians(d) for d in (*range(90, 8, -4), 6.5))]
        profile[-1] = (profile[-1][0], profile[-1][1], 1)
        profile += [(0.031, RADIUS + 0.017, 1), (0.0025, RADIUS + 0.017, 1), (0.0025, RADIUS - WALL, 2)]
        profile += [((RADIUS - WALL) * math.sin(a), (RADIUS - WALL) * math.cos(a), 2)
                    for a in (math.radians(d) for d in range(6, 91, 6))]
        _turned(f"{name}_dome_{label}", [(x * side, r, m) for x, r, m in profile], [outer, rim, inner, rim],
                half, start=start, sweep=sweep)
        # A raised band near the rim, then the lug and pull ring at the far end. No screws, no rivets.
        if not section:
            _ring(f"{name}_band_{label}", math.sqrt(RADIUS ** 2 - 0.085 ** 2) + 0.002, 0.007, brass, half,
                  (0.085 * side, 0, 0), ink=0.004)
        lug = [(RADIUS - 0.012, 0.0, 0), (RADIUS - 0.012, 0.052, 0), (RADIUS + 0.012, 0.045, 0),
               (RADIUS + 0.026, 0.022, 0), (RADIUS + 0.036, 0.0, 0)]
        _turned(f"{name}_lug_{label}", [(x * side, r, m) for x, r, m in lug], [brass], half, segments=32,
                outline=0.005)
        _ring(f"{name}_pull_{label}", 0.044, 0.011, brass, half, ((RADIUS + 0.062) * side, 0, -0.012), plane="xz")
        rings.append(c.empty(f"{name}.ring_{label}"))
        if side == 1:
            tap = c.empty(f"{name}_tap", TAP_DIRECTION * (RADIUS - 0.004), half)
            tap.rotation_euler = TAP_DIRECTION.to_track_quat("X", "Z").to_euler()
            stem = [(0.0, 0.0, 0), (0.0, 0.03, 0), (0.012, 0.019, 0), (0.07, 0.019, 0), (0.07, 0.026, 0),
                    (0.088, 0.026, 0), (0.088, 0.0, 0)]
            _turned(f"{name}_stem", stem, [brass], tap, segments=24, outline=0.0045)
            handle = c.empty(f"{name}_handle", (0.05, 0, 0), tap)
            taps.append(handle)
            key = c.cylinder(f"{name}_key", 0.009, 0.092, (0, 0, 0), brass, handle, rotation=(math.pi / 2, 0, 0))
            c.hull(key, 0.004)
        if place.get("ropes"):
            reach = place["ropes"]
            for label_, radius, material in (("rope", 0.014, hemp), ("rope_ink", 0.02, c.ink_hull_material())):
                c.tube(f"{name}_{label_}_{label}", [(side * (RADIUS + 0.09 + reach * k / 4), 0,
                                                     -0.012 + 0.02 * k) for k in range(5)], radius, material, half)

    seal = None
    if place.get("seal", True):
        seal = c.empty(f"{name}_seal", parent=ball)
        path = [(0, (RADIUS + 0.016) * math.cos(a), (RADIUS + 0.016) * math.sin(a))
                for a in (start + sweep * i / 48 for i in range(49))]
        c.tube(f"{name}_leather", path, 0.0065, leather, seal)

    holds = [c.empty(f"{name}.hold_{label}") for label in ("left", "right")]
    burst = None
    if "knock" in place:
        mat = c.image_material("knock", textures / "copper_hemispheres_knock.png", flat=True)
        burst = c.card(f"{name}_burst", 1.0, 1.0, mat)
        burst.visible_shadow = False

    def animate(view):
        t = view["t"]
        centre = Vector(c.track(place["centre"], t))
        gap = c.track(place.get("gap", 0.0), t)
        show = math.radians(c.track(place.get("show", 0.0), t))
        struck = t - place["knock"] if "knock" in place else -1.0
        if 0 <= struck < 0.28:
            fade = 1 - struck / 0.28
            gap += 0.012 * fade * abs(math.sin(struck * 34))
            centre.z += 0.014 * fade * math.sin(struck * 60)
        ball.location = centre
        ball.rotation_euler = (0, math.radians(c.track(place.get("roll", 0.0), t)),
                               math.radians(c.track(place.get("yaw", 0.0), t)))
        for half, hold, ring, side in zip(halves, holds, rings, (-1, 1)):
            half.location = (gap * side, 0, 0)
            half.rotation_euler = (0, 0, show * side)
            local = Matrix.Translation(half.location) @ half.rotation_euler.to_matrix().to_4x4()
            placed = Matrix.Translation(centre) @ ball.rotation_euler.to_matrix().to_4x4() @ local
            hold.location = placed @ Vector((side * 0.205, -0.2, -0.065))
            ring.location = placed @ Vector((side * (RADIUS + 0.062), 0, -0.056))
        axes = bpy.context.scene.camera.rotation_euler.to_matrix()
        for mat in (outer, inner, rim, brass):
            mat.node_tree.nodes["camera_right"].inputs[1].default_value = axes.col[0]
            mat.node_tree.nodes["camera_up"].inputs[1].default_value = axes.col[1]
        for handle in taps:
            handle.rotation_euler = (math.radians(90) * c.track(place.get("tap", 0.0), t), 0, 0)
        if seal:
            seal.location = (-gap, 0, 0)
            seal.rotation_euler = (0, 0, -show)
        if burst:
            on = 0 <= struck < 0.2
            burst.hide_render = burst.hide_viewport = not on
            toward = view["camera"] - centre
            burst.location = centre + toward.normalized() * 0.32
            burst.rotation_euler = (-toward).to_track_quat("Y", "Z").to_euler()
            burst.scale = (0.62 + struck * 1.2 if on else 1.0,) * 3
        return None

    return animate
