"""Glassy water, computed for every pixel of the frame (opt-in; no Shot changes unless it asks for it).

A Sheet is a mesh in the world whose picture is painted in window coordinates: whatever the mesh's shape, pixel (u, v)
of the picture is pixel (u, v) of the frame. The mesh only gives the picture its depth, so a leaf or a ship nearer the
camera lies over it. The callers work out each pixel's ray from the camera, what the water mirrors along it and where
the calm area ends, so reflections and edges are drawn at the frame's full resolution, with no grid and no haze.
"""

import math

import bpy
import numpy as np

import common as c


class Sheet:
    def __init__(self, name, verts):
        scene = bpy.context.scene
        share = scene.render.resolution_percentage / 100
        self.w, self.h = round(scene.render.resolution_x * share), round(scene.render.resolution_y * share)
        self.image = bpy.data.images.new(f"{name}_picture", self.w, self.h, alpha=True)
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        where = nodes.new("ShaderNodeTexCoord")
        tex = nodes.new("ShaderNodeTexImage")
        tex.image, tex.extension, tex.interpolation = self.image, "EXTEND", "Linear"
        links.new(where.outputs["Window"], tex.inputs["Vector"])
        emission = nodes.new("ShaderNodeEmission")
        clear = nodes.new("ShaderNodeBsdfTransparent")
        mix = nodes.new("ShaderNodeMixShader")
        links.new(tex.outputs["Color"], emission.inputs["Color"])
        links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
        links.new(clear.outputs[0], mix.inputs[1])
        links.new(emission.outputs[0], mix.inputs[2])
        links.new(mix.outputs[0], nodes["Material Output"].inputs["Surface"])
        mat.surface_render_method = "BLENDED"
        self.obj = c.mesh_object(name, verts, [(0, 1, 2, 3)], mat)
        self.obj.visible_shadow = False

    def place(self, corners):
        for vertex, co in zip(self.obj.data.vertices, corners):
            vertex.co = co
        self.obj.data.update()

    def paint(self, rgb, alpha):
        """rgb (h, w, 3) in 0..255 and alpha (h, w) in 0..1, the top row first."""
        out = np.empty((self.h, self.w, 4), dtype=np.float32)
        out[..., :3] = np.clip(rgb[::-1] / 255.0, 0, 1)
        out[..., 3] = np.clip(alpha[::-1], 0, 1)
        self.image.pixels.foreach_set(out.ravel())
        self.image.update()


class View:
    """Every pixel's ray from the camera. u, v are pixels of a 540 x 960 frame, so that sizes hold at any scale."""

    def __init__(self, sheet):
        bpy.context.view_layer.update()  # the camera was just aimed; read its new pose
        camera = bpy.context.scene.camera
        world = np.array(camera.matrix_world)
        self.eye = world[:3, 3]
        self.rot = world[:3, :3]
        self.k = sheet.h / 960.0
        self.f = 960.0 * camera.data.lens / 36.0
        self.u, self.v = np.meshgrid((np.arange(sheet.w) + 0.5) / self.k, (np.arange(sheet.h) + 0.5) / self.k)
        local = np.stack([(self.u - 270.0) / self.f, (480.0 - self.v) / self.f, -np.ones_like(self.u)], axis=-1)
        self.dir = local @ self.rot.T

    def on_level(self, z):
        """Where each ray meets the level plane z: (x, y, hit)."""
        dz = np.minimum(self.dir[..., 2], -1e-4)
        s = (z - self.eye[2]) / dz
        return self.eye[0] + s * self.dir[..., 0], self.eye[1] + s * self.dir[..., 1], self.dir[..., 2] < -1e-4

    def angles(self):
        """Each ray's bearing and height in degrees; a level mirror shows the sky at (bearing, -height)."""
        d = self.dir
        flat = np.hypot(d[..., 0], d[..., 1])
        return np.degrees(np.arctan2(d[..., 0], d[..., 1])), np.degrees(np.arctan2(d[..., 2], flat))

    def project(self, point):
        local = self.rot.T @ (np.asarray(point, dtype=float) - self.eye)
        return 270.0 + self.f * local[0] / -local[2], 480.0 - self.f * local[1] / -local[2]

    def pixels_from(self, field):
        """A signed distance in any unit, turned into pixels of the 540 x 960 frame by its own slope on screen."""
        gy, gx = np.gradient(field)
        return field / np.maximum(np.hypot(gx, gy) * self.k, 1e-9)

    def cover(self, pixels):
        """1 inside (negative), 0 outside, with a one-pixel clean edge."""
        return np.clip(0.5 - pixels * self.k, 0, 1)


def over(rgb, colour, a):
    a = np.asarray(a)[..., None]
    return rgb * (1 - a) + np.asarray(colour, dtype=float) * a


def add(rgb, alpha, colour, a):
    """Lay a mark over a picture that may be see-through there."""
    out = alpha + a * (1 - alpha)
    keep = (alpha * (1 - a))[..., None]
    mixed = (rgb * keep + np.asarray(colour, dtype=float) * a[..., None]) / np.maximum(out, 1e-6)[..., None]
    return mixed, out


def texture(path):
    image = bpy.data.images.load(str(path), check_existing=True)
    w, h = image.size
    pixels = np.empty(w * h * 4, dtype=np.float32)
    image.pixels.foreach_get(pixels)
    return pixels.reshape(h, w, 4)  # the bottom row first


def sample(pixels, u, v):
    """Smooth sampling at u, v (0..1, v up); see-through outside the picture. Returns rgb 0..255 and alpha."""
    h, w = pixels.shape[:2]
    x, y = np.clip(u * w - 0.5, 0, w - 1.001), np.clip(v * h - 0.5, 0, h - 1.001)
    x0, y0 = x.astype(int), y.astype(int)
    fx, fy = (x - x0)[..., None], (y - y0)[..., None]
    out = 0
    for dy, wy in ((0, 1 - fy), (1, fy)):
        for dx, wx in ((0, 1 - fx), (1, fx)):
            texel = pixels[y0 + dy, x0 + dx]
            out = out + np.concatenate([texel[..., :3] * texel[..., 3:], texel[..., 3:]], axis=-1) * wx * wy
    alpha = out[..., 3] * ((u >= 0) & (u <= 1) & (v >= 0) & (v <= 1))
    return out[..., :3] / np.maximum(out[..., 3:], 1e-6) * 255.0, alpha


def puffs(view, az, el, clouds):
    """Flat-drawn clouds in the sky's angles: each (bearing, height, half width, half depth) is a few round puffs on a
    flat base. Returns the clouds' cover and the cover of their darker undersides."""
    body = np.full_like(az, 99.0)
    base = np.full_like(az, 99.0)
    for x, y, wide, deep in clouds:
        one = np.full_like(az, 99.0)
        for ox, oy, size in ((-0.62, 0.0, 0.52), (-0.1, 0.34, 0.66), (0.45, 0.14, 0.56), (0.78, -0.08, 0.34), (0.05, -0.1, 0.72)):
            d = (np.hypot((az - x - ox * wide) / (wide * size), (el - y - oy * deep) / (deep * size)) - 1) * deep * size
            one = np.minimum(one, d)
        one = np.maximum(one, (y - 0.42 * deep) - el)  # the flat base
        body = np.minimum(body, one)
        base = np.minimum(base, np.maximum(one, el - (y - 0.1 * deep)))
    return view.cover(view.pixels_from(body)), view.cover(view.pixels_from(base))


def ragged(view, out, theta, t, width=46.0):
    """The calm water's edge, with no line round it: lobes push it in and out, and across `width` pixels the mirror
    breaks into level slivers that thin away into the ripples. `out` is the distance outside the smooth edge in
    pixels. Returns the mirror's cover (0..1) and how far toward the edge each pixel is (0 deep inside, 1 outside)."""
    out = out - (13 * np.sin(3 * theta + 0.7) + 9 * np.sin(5 * theta + 2.1 - 0.3 * t) + 6 * np.sin(9 * theta + 0.4 * t))
    u, v = view.u, view.v
    strip = 0.5 + 0.5 * np.sin(v * 0.34 + 3.4 * np.sin(u * 0.021 + v * 0.013) + 2.2 * np.sin(u * 0.052 - v * 0.031) + 1.4 * t)
    gone = np.clip((out + 0.6 * width) / width, 0, 1)
    cover = np.clip((strip * 0.94 + 0.03 - gone) * 1.8 + 0.5, 0, 1)
    cover = np.where(gone <= 0, 1.0, np.where(gone >= 1, 0.0, cover))
    return cover, np.clip((out + 80) / 100, 0, 1)


def dashes(rgb, view, spots, colour, strength=1.0):
    """Short level strokes with pointed ends, lying on the water: spots are (u, v, half length, half thickness)."""
    k = view.k
    for u0, v0, half, thick in spots:
        cols = slice(max(0, int((u0 - half - 2) * k)), max(0, int((u0 + half + 2) * k)))
        rows = slice(max(0, int((v0 - thick - 2) * k)), max(0, int((v0 + thick + 2) * k)))
        u, v = view.u[rows, cols], view.v[rows, cols]
        if not u.size:
            continue
        taper = np.clip(1 - ((u - u0) / half) ** 2, 0, 1)
        a = view.cover(np.abs(v - v0) - thick * taper) * (taper > 0) * strength
        rgb[rows, cols] = over(rgb[rows, cols], colour, a)
    return rgb


def chop(rgb, alpha, view, homes, level, field_at, t):
    """Bold ripple strokes on the open water round the glass, each a dark arc with a pale crest, smaller with distance.
    homes (n, 2) are water points; field_at(x, y) is the distance outside the calm area, in the world."""
    for i, (x, y) in enumerate(homes):
        drift = ((t * 0.45 + i * 0.618) % 1.0) - 0.5
        x = x + 0.05 * drift
        half = 0.03 + 0.045 * ((i * 0.381) % 1.0)
        if min(field_at(x - half, y), field_at(x + half, y), field_at(x, y)) < 0.02:
            continue
        u0, v0 = view.project((x, y, level))
        wide = view.project((x + half, y, level))[0] - u0
        if not (-wide < u0 < 540 + wide and -20 < v0 < 980) or wide < 2:
            continue
        k = view.k
        cols = slice(max(0, int((u0 - wide - 4) * k)), max(0, int((u0 + wide + 4) * k)))
        rows = slice(max(0, int((v0 - wide * 0.5 - 4) * k)), max(0, int((v0 + wide * 0.4 + 4) * k)))
        u, v = view.u[rows, cols], view.v[rows, cols]
        if not u.size:
            continue
        s = np.clip((u - u0) / wide, -1, 1)
        bow = 1 - s * s
        swell = 0.55 + 0.45 * math.sin(math.pi * (drift + 0.5))
        for colour, shift, thick in (((34, 74, 102), 0.09, 0.05), ((168, 204, 222), 0.0, 0.028)):
            d = np.maximum(np.abs(v - (v0 + wide * (shift - 0.2 * bow))) - wide * thick * swell * np.sqrt(bow),
                           np.abs(u - u0) - wide)
            a = view.cover(d)
            part, seen = add(rgb[rows, cols], alpha[rows, cols], colour, a)
            rgb[rows, cols], alpha[rows, cols] = part, seen
    return rgb, alpha


def glints(rgb, view, spots, t, inside):
    """Small four-pointed sparks and short bright dashes lying on the glass: spots are (u, v, size)."""
    for i, (u, v, size) in enumerate(spots):
        grow = size * (0.75 + 0.25 * math.sin(t * 5.0 + i * 2.1))
        dx, dy = np.abs(view.u - u), np.abs(view.v - v)
        if i % 2:
            d = np.maximum(dx - grow * 2.4, dy - 1.3)
        else:
            d = np.sqrt(dx / grow) + np.sqrt(dy / grow) - 1.0
            d = view.pixels_from(d)
        rgb = over(rgb, (252, 252, 240), view.cover(d) * inside * 0.95)
    return rgb
