"""Small Blender helpers shared by the Asset Library builders."""

import bmesh
import bpy
from mathutils import Matrix, Vector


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
