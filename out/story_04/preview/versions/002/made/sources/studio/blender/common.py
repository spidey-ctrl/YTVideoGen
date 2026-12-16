"""Small Blender helpers shared by the Asset Library builders."""

import math

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector


def rgb(hex_color):
    """sRGB hex to the linear colour Blender expects."""
    values = [int(hex_color[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in values) + (1.0,)


def material(name, color, rough=0.8, metal=0.0, noise=0.0, noise_scale=6.0, bump=0.0):
    """Principled material; noise darkens patches and bump roughens the surface."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = rgb(color)
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = metal
    if noise or bump:
        coords = nodes.new("ShaderNodeNewGeometry")
        tex = nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = noise_scale
        tex.inputs["Detail"].default_value = 8.0
        links.new(coords.outputs["Position"], tex.inputs["Vector"])
        if noise:
            ramp = nodes.new("ShaderNodeValToRGB")
            base = rgb(color)
            ramp.color_ramp.elements[0].position = 0.35
            ramp.color_ramp.elements[0].color = tuple(c * (1 - noise) for c in base[:3]) + (1,)
            ramp.color_ramp.elements[1].position = 0.7
            ramp.color_ramp.elements[1].color = tuple(min(1, c * (1 + noise * 0.4)) for c in base[:3]) + (1,)
            links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
            links.new(ramp.outputs["Color"], shader.inputs["Base Color"])
        if bump:
            node = nodes.new("ShaderNodeBump")
            node.inputs["Strength"].default_value = bump
            node.inputs["Distance"].default_value = 0.05
            links.new(tex.outputs["Fac"], node.inputs["Height"])
            links.new(node.outputs["Normal"], shader.inputs["Normal"])
    return mat


def image_material(name, path, flat=False, strength=1.0):
    """Textured material. flat=True ignores scene lights, for drawn character parts."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(path))
    tex.extension = "CLIP" if flat else "REPEAT"
    out = nodes["Material Output"]
    if flat:
        emission = nodes.new("ShaderNodeEmission")
        emission.inputs["Strength"].default_value = strength
        clear = nodes.new("ShaderNodeBsdfTransparent")
        mix = nodes.new("ShaderNodeMixShader")
        links.new(tex.outputs["Color"], emission.inputs["Color"])
        links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
        links.new(clear.outputs[0], mix.inputs[1])
        links.new(emission.outputs[0], mix.inputs[2])
        links.new(mix.outputs[0], out.inputs["Surface"])
        mat.surface_render_method = "DITHERED"
    else:
        shader = nodes["Principled BSDF"]
        shader.inputs["Roughness"].default_value = 0.7
        links.new(tex.outputs["Color"], shader.inputs["Base Color"])
    return mat


def flat_material(name, color):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    emission = nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = rgb(color)
    links.new(emission.outputs[0], nodes["Material Output"].inputs["Surface"])
    return mat


def ease(x):
    return x * x * (3 - 2 * x)


def spline(keys, p):
    """Camera path: eased between two points, a smooth curve (Catmull-Rom) through more."""
    points = [Vector(k) for k in keys]
    if len(points) == 2:
        return points[0].lerp(points[1], ease(p))
    at = min(p, 0.9999) * (len(points) - 1)
    i, u = int(at), at - int(at)
    p0, p1 = points[max(i - 1, 0)], points[i]
    p2, p3 = points[i + 1], points[min(i + 2, len(points) - 1)]
    return 0.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u
                  + (3 * p1 - p0 - 3 * p2 + p3) * u * u * u)


def new_scene(resolution, scale):
    """An empty EEVEE scene with its camera; returns (scene, camera)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 24
    scene.eevee.use_shadows = True
    scene.render.resolution_x, scene.render.resolution_y = resolution
    scene.render.resolution_percentage = round(scale * 100)
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.compression = 15
    scene.view_settings.view_transform = "Standard"
    camera = link(bpy.data.objects.new("camera", bpy.data.cameras.new("camera")))
    scene.camera = camera
    camera.data.sensor_fit = "VERTICAL"
    camera.data.sensor_height = 36.0
    camera.data.dof.use_dof = True
    return scene, camera


def aim(camera, shot, p):
    """Place the camera p (0..1) of the way along the Shot's path; returns its position."""
    position = spline(shot["cam"], p)
    target = spline(shot["look"], p)
    camera.location = position
    camera.rotation_euler = (target - position).to_track_quat("-Z", "Y").to_euler()
    camera.data.lens = shot["focal_mm"]
    camera.data.dof.focus_distance = (target - position).length
    camera.data.dof.aperture_fstop = shot["f_stop"]
    return position


def link(obj, parent=None):
    bpy.context.scene.collection.objects.link(obj)
    if parent:
        obj.parent = parent
    return obj


def empty(name, location=(0, 0, 0), parent=None):
    obj = bpy.data.objects.new(name, None)
    obj.location = location
    return link(obj, parent)


def mesh_object(name, verts, faces, mat, parent=None, uvs=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    if uvs:
        layer = mesh.uv_layers.new()
        for loop, uv in zip(layer.data, uvs):
            loop.uv = uv
    mesh.update()
    return link(bpy.data.objects.new(name, mesh), parent)


def box(name, size, location, mat, parent=None, bevel=0.01, rotation=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, calc_uvs=True)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect="EDGES",
                        profile=0.5, clamp_overlap=True)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    return link(obj, parent)


def cylinder(name, radius, depth, location, mat, parent=None, rotation=(0, 0, 0),
             segments=24, radius2=None):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=radius,
                          radius2=radius if radius2 is None else radius2, depth=depth,
                          matrix=Matrix.Identity(4))
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    return link(obj, parent)


def card(name, width, height, mat, parent=None, location=(0, 0, 0)):
    """Upright plane facing -Y, centred on location."""
    w, h = width / 2, height / 2
    obj = mesh_object(name, [(-w, 0, -h), (w, 0, -h), (w, 0, h), (-w, 0, h)], [(0, 1, 2, 3)],
                      mat, parent, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    obj.location = location
    return obj


def tube(name, points, radius, mat, parent=None):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.use_fill_caps = True
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    curve.materials.append(mat)
    obj = link(bpy.data.objects.new(name, curve), parent)
    set_tube(obj, points)
    return obj


def set_tube(obj, points):
    for bp, co in zip(obj.data.splines[0].bezier_points, points):
        bp.co = co
        bp.handle_left_type = bp.handle_right_type = "AUTO"


def track(value, t):
    """A Shot setting that may change over time.

    Either one value (number, point or name), or keys [[seconds, value], ...]: numbers and points
    are eased between keys, anything else switches at its key.
    """
    if not (isinstance(value, list) and value and isinstance(value[0], list)):
        return value
    if t <= value[0][0]:
        return value[0][1]
    for (t0, a), (t1, b) in zip(value, value[1:]):
        if t < t1:
            u = ease((t - t0) / (t1 - t0))
            if isinstance(a, (int, float)):
                return a + (b - a) * u
            if isinstance(a, list):
                return [x + (y - x) * u for x, y in zip(a, b)]
            return a
    return value[-1][1]


def ink_hull_material():
    """Shows only the far side of a slightly larger copy of a shape, which draws its ink outline."""
    mat = bpy.data.materials.get("ink_hull")
    if mat:
        return mat
    mat = flat_material("ink_hull", "140f12")
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    side = nodes.new("ShaderNodeNewGeometry")
    clear = nodes.new("ShaderNodeBsdfTransparent")
    mix = nodes.new("ShaderNodeMixShader")
    emission = next(n for n in nodes if n.type == "EMISSION")
    links.new(side.outputs["Backfacing"], mix.inputs["Fac"])
    links.new(clear.outputs[0], mix.inputs[1])
    links.new(emission.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], nodes["Material Output"].inputs["Surface"])
    mat.surface_render_method = "DITHERED"
    return mat


def ribbon(obj, path, radii, normal_x, normal_z):
    """Flatten a 2D ink stroke in screen plane (normal_x, normal_z) along 3D curve points."""
    verts, faces = [], []

    def at(p, a, b):
        return p + normal_x * a + normal_z * b

    for p, r in zip(path, radii):
        base = len(verts)
        verts += [at(p, r * math.cos(k * math.tau / 16), r * math.sin(k * math.tau / 16)) for k in range(16)]
        faces.append(tuple(range(base, base + 16)))
    for (p, r), (q, s) in zip(zip(path, radii), zip(path[1:], radii[1:])):
        step = q - p
        dx, dz = step.dot(normal_x), step.dot(normal_z)
        length = math.hypot(dx, dz)
        if length > 1e-6:
            side = (normal_x * -dz + normal_z * dx) / length
            base = len(verts)
            verts += [p - side * r, q - side * s, q + side * s, p + side * r]
            faces.append(tuple(range(base, base + 4)))
    mats = list(obj.data.materials)
    obj.data.clear_geometry()
    obj.data.from_pydata(verts, [], faces)
    if not obj.data.materials:
        for mat in mats:
            obj.data.materials.append(mat)
    obj.data.update()


def merged_boxes(name, items, mat, parent=None, bevel=0.0):
    """Combine many static boxes [(size, location, rotation), ...] into one mesh per material."""
    bm = bmesh.new()
    for size, location, rotation in items:
        sub = bmesh.new()
        bmesh.ops.create_cube(sub, size=1.0, calc_uvs=False)
        bmesh.ops.scale(sub, vec=Vector(size), verts=sub.verts)
        if bevel:
            bmesh.ops.bevel(sub, geom=sub.edges[:], offset=bevel, segments=2, affect="EDGES",
                            profile=0.5, clamp_overlap=True)
        xf = Matrix.Translation(Vector(location)) @ Euler(rotation).to_matrix().to_4x4()
        bmesh.ops.transform(sub, matrix=xf, verts=sub.verts)
        vert_map = {v: bm.verts.new(v.co) for v in sub.verts}
        for face in sub.faces:
            bm.faces.new([vert_map[v] for v in face.verts])
        sub.free()
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    return link(bpy.data.objects.new(name, mesh), parent)


def hull(obj, width):
    """Ink outline for a closed mesh: a child copy pushed out along its normals."""
    mesh = obj.data.copy()
    normals = [v.normal.copy() for v in obj.data.vertices]
    for vertex, normal in zip(mesh.vertices, normals):
        vertex.co += normal * width
    mesh.materials.clear()
    mesh.materials.append(ink_hull_material())
    outline = link(bpy.data.objects.new(obj.name + "_ink", mesh), obj)
    outline.visible_shadow = False
    return outline
