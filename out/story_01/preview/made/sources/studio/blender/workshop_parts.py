"""Helpers shared by the workshop assets (otto_workshop, water_barrel, vacuum_pump): lit painted
materials, solids turned about an upright axis (whole or cut away), inked tubes and boxes.

It is listed in the Asset Library as the asset these three use, so that a change here remakes
the Shots that show them.
"""

import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import common as c


def lit(name, colour, rough=0.7, glow=0.22):
    """Painted material that takes the scene's light, with a little glow so shaded sides stay warm."""
    mat = c.material(name, colour, rough=rough)
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Specular IOR Level"].default_value = 0.2
    shader.inputs["Emission Color"].default_value = shader.inputs["Base Color"].default_value
    shader.inputs["Emission Strength"].default_value = glow
    return mat


def picture(name, path, rough=0.8, glow=0.12):
    """A lit material wearing a drawing."""
    mat = c.image_material(name, path)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Specular IOR Level"].default_value = 0.15
    tex = next(n for n in nodes if n.type == "TEX_IMAGE")
    links.new(tex.outputs["Color"], shader.inputs["Emission Color"])
    shader.inputs["Emission Strength"].default_value = glow
    return mat


def flat(name, path, blended=False):
    """A drawing shown as drawn, with its transparency, ignoring the lights."""
    mat = c.image_material(name, path, flat=True)
    if blended:
        mat.surface_render_method = "BLENDED"
    return mat


def lathe(name, profile, mats, parent=None, start=0.0, sweep=math.tau, segments=48, outline=0.005,
          cut_mat=0, height=1.0):
    """A solid turned about the upright axis. profile is [(radius, z, material index)]: the band
    from each point to the next wears the material of the first. A part-turn (sweep short of a full
    circle) is closed with flat faces wearing cut_mat, so it reads as cut open: the profile must then
    be a closed loop. Angles run from +x toward +y, so start=0, sweep=pi keeps the half behind."""
    closed = abs(sweep - math.tau) < 1e-6
    steps = segments if closed else max(2, int(segments * sweep / math.tau))
    rings = steps if closed else steps + 1
    verts, faces, picks, uvs = [], [], [], []
    n = len(profile)
    for j in range(rings):
        a = start + sweep * j / steps
        for r, z, _ in profile:
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(steps):
        k = (j + 1) % rings
        for i in range(n - 1):
            faces.append((j * n + i, j * n + i + 1, k * n + i + 1, k * n + i))
            picks.append(profile[i][2])
            uvs.append(((j / steps, profile[i][1] / height), (j / steps, profile[i + 1][1] / height),
                        ((j + 1) / steps, profile[i + 1][1] / height), ((j + 1) / steps, profile[i][1] / height)))
    if not closed:
        for j in (0, steps):
            faces.append(tuple(j * n + i for i in range(n)))
            picks.append(cut_mat)
            uvs.append(tuple((0.5, 0.5) for _ in range(n)))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    for mat in mats:
        mesh.materials.append(mat)
    layer = mesh.uv_layers.new()
    for polygon, pick, uv in zip(mesh.polygons, picks, uvs):
        polygon.material_index = pick
        polygon.use_smooth = True
        for loop, coord in zip(polygon.loop_indices, uv):
            layer.data[loop].uv = coord
    mesh.update()
    obj = c.link(bpy.data.objects.new(name, mesh), parent)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.set_sharp_from_angle(angle=math.radians(40))
    if outline:
        c.hull(obj, outline)
    return obj


def inked_box(name, size, location, mat, parent=None, bevel=0.008, ink=0.006, rotation=(0, 0, 0)):
    """A bevelled box with its ink outline."""
    obj = c.box(name, size, location, mat, parent, bevel=bevel, rotation=rotation)
    c.hull(obj, ink)
    return obj


def inked_tube(name, points, radius, mat, parent=None, ink=0.005):
    """A round tube with an ink outline round it."""
    obj = c.tube(name, points, radius, mat, parent)
    line = c.tube(name + "_ink", points, radius + ink, c.ink_hull_material(), parent)
    line.visible_shadow = False
    return obj, line


def set_inked_tube(pair, points):
    for obj in pair:
        c.set_tube(obj, points)


def no_shadows(prefix):
    for obj in bpy.context.scene.collection.objects:
        if obj.name.startswith(prefix):
            obj.visible_shadow = False

