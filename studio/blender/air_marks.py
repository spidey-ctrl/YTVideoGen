"""Asset: air_marks, the flat hand-drawn blue marks that make air and water visible: wisps, dots,
push arrows, drops and bubbles. One style everywhere; every mark is a drawn card that faces the
camera and is moved only by keys, so it can sit inside the cut-away ball or pump, or round the
characters.

A point is [x, y, z] or the name of an object (an empty another asset publishes, such as
"ball.hold_left" or "pump.exhaust"); a name is read each frame, so list air_marks after the assets
it follows. Times are seconds from the start of the Shot; "keys" means one value or
[[seconds, value], ...] eased between. Place settings, all lists and all optional:

    wisps    [{"box": [x0, y0, z0, x1, y1, z1], "count": 6, "start": 0, "end": 99, "size": 0.45,
               "seed": 1, "drift": 0.08}]
             pale curls drifting inside the box, fading in over 0.5 s and out over the last 0.5 s
    dots     [{"box": [...], "count": 14, "size": 0.05, "seed": 1, "start": 0, "end": 99,
               "jitter": keys (1 = shake about, 0 = still), "bump": keys (0..1, push each dot outward
               from the middle of the box, as when it knocks the wall),
               "leave": {"path": [points], "start": 3.0, "stagger": 0.3, "travel": 0.9, "keep": 3}}]
             dots resting in a box. With "leave" every dot but the `keep` nearest the far end of
             the box leaves, nearest the path first, along the path
    streams  [{"path": [points], "count": 8, "size": 0.045, "start": 0, "end": 99, "period": 1.6,
               "bounce": 0.6}]
             dots running along the path, one after another, each fading in and out. With "bounce"
             (a share of the path) each one runs that far, strikes and runs back
    arrows   [{"at": point, "angle": degrees on screen the push goes (0 right, 90 up), "size": keys
               (metres long, 0 hides it), "start": 0, "end": 99, "from": point, "arrive": [t0, t1],
               "pulse": true}]
             fat push arrows. With "from" the arrow slides from there to "at" between t0 and t1
    drops    [{"at": point, "to": point, "start": 0, "swell": 0.6, "fall": 1.0, "size": 0.05,
               "end": 99}]
             a drop that swells in place, then trickles to "to" and goes (leave "to" out to stay)
    bubbles  [{"at": point, "rise": 0.5, "start": 0, "count": 3, "stagger": 0.4, "size": 0.06,
               "life": 1.6}]
             bubbles that squeeze out at "at", wobble up by "rise" metres and pop

Marks are pale blue (air) with a deeper blue line; drops are stronger blue (water).
"""

import math
import random

import bpy
from mathutils import Matrix, Vector

import common as c

CARD_RATIO = {"wisp": 0.5, "dot": 1.0, "arrow": 0.5, "drop": 1.333, "bubble": 1.0}


def _material(textures, file):
    """Flat emission of a drawing whose opacity is one number, so each mark can fade alone."""
    mat = bpy.data.materials.new(file)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    picture = nodes.new("ShaderNodeTexImage")
    picture.image = bpy.data.images.load(str(textures / f"air_marks_{file}.png"))
    picture.extension = "CLIP"
    emission = nodes.new("ShaderNodeEmission")
    clear = nodes.new("ShaderNodeBsdfTransparent")
    mix = nodes.new("ShaderNodeMixShader")
    fade = nodes.new("ShaderNodeMath")
    fade.name, fade.operation = "fade", "MULTIPLY"
    fade.inputs[1].default_value = 1.0
    links.new(picture.outputs["Color"], emission.inputs["Color"])
    links.new(picture.outputs["Alpha"], fade.inputs[0])
    links.new(fade.outputs[0], mix.inputs["Fac"])
    links.new(clear.outputs[0], mix.inputs[1])
    links.new(emission.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], nodes["Material Output"].inputs["Surface"])
    mat.surface_render_method = "BLENDED"
    return mat, fade


class _Mark:
    def __init__(self, textures, kind, file):
        mat, self.fade = _material(textures, file)
        self.kind = kind
        self.card = c.card(f"mark_{file}", 1.0, CARD_RATIO[kind], mat)
        self.card.visible_shadow = False
        self.card.hide_render = True

    def show(self, camera_axes, position, size, opacity, roll=0.0, flip=1.0):
        card = self.card
        if opacity <= 0.01 or size <= 0:
            card.hide_render = True
            return
        card.hide_render = False
        self.fade.inputs[1].default_value = min(1.0, opacity)
        right, above, ahead = camera_axes
        a = math.radians(roll)
        along = (right * math.cos(a) + above * math.sin(a)) * flip
        across = -right * math.sin(a) + above * math.cos(a)
        card.matrix_world = (Matrix.Translation(position) @ Matrix((along, ahead, across)).transposed().to_4x4()
                             @ Matrix.Scale(size, 4))


def _point(value):
    if isinstance(value, str):
        obj = bpy.data.objects.get(value)
        return obj.matrix_world.translation.copy() if obj is not None else Vector((0, 0, 0))
    return Vector(value)


def _along(points, u):
    """The point u (0..1) of the way along a path, by length."""
    if len(points) == 1:
        return points[0].copy()
    lengths = [(b - a).length for a, b in zip(points, points[1:])]
    at = min(max(u, 0.0), 1.0) * sum(lengths)
    for a, b, length in zip(points, points[1:], lengths):
        if at <= length or b is points[-1]:
            return a.lerp(b, at / length if length else 0.0)
        at -= length
    return points[-1].copy()


def _window(t, start, end, lead=0.4, tail=0.4):
    """0 to 1 opacity of something shown from start to end, fading in and out."""
    if t < start or t > end:
        return 0.0
    return min(1.0, (t - start) / lead if lead else 1.0, (end - t) / tail if tail else 1.0)


def build(textures, place):
    marks = []

    def new(kind, file):
        mark = _Mark(textures, kind, file)
        marks.append(mark)
        return mark

    wisps = []
    for entry in place.get("wisps", []):
        rng = random.Random(entry.get("seed", 1))
        for i in range(entry.get("count", 6)):
            wisps.append((entry, new("wisp", f"wisp_{rng.randrange(3)}"), rng.random(), rng.random(),
                          [rng.random() for _ in range(4)], rng.choice((-1, 1)), i))
    dots = []
    for entry in place.get("dots", []):
        rng = random.Random(entry.get("seed", 1))
        x0, y0, z0, x1, y1, z1 = entry["box"]
        homes = [Vector((rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(z0, z1)))
                 for _ in range(entry.get("count", 12))]
        middle = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
        leave = entry.get("leave")
        order = {}
        if leave:
            first = _point(leave["path"][0])
            ranked = sorted(range(len(homes)), key=lambda k: (homes[k] - first).length)
            order = {k: rank for rank, k in enumerate(ranked)}
        for k, home in enumerate(homes):
            leaves = leave is not None and order[k] < len(homes) - leave.get("keep", 0)
            dots.append((entry, new("dot", "dot"), home, middle, [rng.random() for _ in range(4)],
                         order[k] if leaves else None))
    streams = []
    for entry in place.get("streams", []):
        streams.append((entry, [new("dot", "dot") for _ in range(entry.get("count", 8))]))
    arrows = [(entry, new("arrow", "arrow")) for entry in place.get("arrows", [])]
    drops = [(entry, new("drop", "drop")) for entry in place.get("drops", [])]
    bubbles = []
    for entry in place.get("bubbles", []):
        rng = random.Random(entry.get("seed", 1))
        bubbles.extend((entry, new("bubble", "bubble"), k, rng.random() * math.tau)
                       for k in range(entry.get("count", 3)))

    def animate(view):
        t = view["t"]
        axes = bpy.context.scene.camera.rotation_euler.to_matrix()
        camera_axes = (axes.col[0].copy(), axes.col[1].copy(), -axes.col[2])

        for entry, mark, a, b, noise, flip, i in wisps:
            start, end = entry.get("start", 0.0), entry.get("end", 1e9)
            # Each curl is born a little after the last, so they arrive as a drift and not all at once.
            born = start + a * 0.9
            life = _window(t, born, end, 0.6, 0.6)
            x0, y0, z0, x1, y1, z1 = entry["box"]
            home = Vector((x0 + (x1 - x0) * b, y0 + (y1 - y0) * noise[0], z0 + (z1 - z0) * noise[1]))
            drift = entry.get("drift", 0.08)
            move = Vector((drift * (t - born) + 0.03 * math.sin(t * 1.3 + noise[2] * 6), 0,
                           0.03 * math.sin(t * 1.7 + noise[3] * 6)))
            mark.show(camera_axes, home + move, entry.get("size", 0.45) * (0.7 + 0.5 * noise[3]),
                      life * 0.95, roll=8 * math.sin(t * 0.9 + noise[0] * 6), flip=flip)

        for entry, mark, home, middle, noise, rank in dots:
            size = entry.get("size", 0.05)
            seen = _window(t, entry.get("start", 0.0), entry.get("end", 1e9), 0.25, 0.25)
            shake = c.track(entry.get("jitter", 1.0), t) * 0.014
            bump = c.track(entry.get("bump", 0.0), t)
            here = home + Vector((shake * math.sin(t * (5 + noise[0] * 4) + noise[1] * 6), 0,
                                  shake * math.sin(t * (4 + noise[2] * 4) + noise[3] * 6)))
            outward = home - middle
            if outward.length > 1e-6:
                here += outward.normalized() * bump * 0.035 * (0.5 + 0.5 * math.sin(t * 14 + noise[0] * 6))
            leave = entry.get("leave")
            if leave and rank is not None:
                go = leave["start"] + rank * leave.get("stagger", 0.25)
                progress = (t - go) / leave.get("travel", 0.9)
                if progress >= 1.0:
                    seen = 0.0
                elif progress > 0.0:
                    path = [here] + [_point(p) for p in leave["path"]]
                    here = _along(path, c.ease(progress))
                    seen *= min(1.0, (1 - progress) / 0.15)
            mark.show(camera_axes, here, size, seen)

        for entry, group in streams:
            path = [_point(p) for p in entry["path"]]
            period = entry.get("period", 1.6)
            size = entry.get("size", 0.045)
            reach = entry.get("bounce")
            for k, mark in enumerate(group):
                if not entry.get("start", 0.0) <= t <= entry.get("end", 1e9):
                    mark.show(camera_axes, path[0], size, 0.0)
                    continue
                u = ((t - entry.get("start", 0.0)) / period + k / len(group)) % 1.0
                if reach:
                    u = reach * (1 - abs(2 * u - 1) ** 1.6)
                    fade = min(1.0, u / 0.08)
                else:
                    fade = min(1.0, u / 0.1, (1 - u) / 0.1)
                mark.show(camera_axes, _along(path, u), size, max(0.0, fade))

        for entry, mark in arrows:
            size = c.track(entry.get("size", 0.3), t)
            seen = _window(t, entry.get("start", 0.0), entry.get("end", 1e9), 0.15, 0.2)
            at = _point(entry["at"])
            if "from" in entry:
                t0, t1 = entry.get("arrive", [entry.get("start", 0.0), entry.get("start", 0.0) + 0.3])
                u = c.ease(min(1.0, max(0.0, (t - t0) / (t1 - t0))))
                at = _point(entry["from"]).lerp(at, u)
            if entry.get("pulse", True):
                size *= 1 + 0.05 * math.sin(t * 9.0)
            mark.show(camera_axes, at, size, seen, roll=entry.get("angle", 0.0))

        for entry, mark in drops:
            start = entry.get("start", 0.0)
            swell = entry.get("swell", 0.6)
            size = entry.get("size", 0.05)
            at = _point(entry["at"])
            seen = _window(t, start, entry.get("end", 1e9), 0.15, 0.2)
            grow = c.ease(min(1.0, max(0.0, (t - start) / swell)))
            here = at
            if "to" in entry:
                fall = entry.get("fall", 1.0)
                u = (t - start - swell) / fall
                if u >= 1.0:
                    seen = 0.0
                elif u > 0.0:
                    here = at.lerp(_point(entry["to"]), u * u * (3 - 2 * u) * 0.5 + u * 0.5)
                    seen *= min(1.0, (1 - u) / 0.2)
            mark.show(camera_axes, here, size * (0.25 + 0.75 * grow), seen)

        for entry, mark, k, phase in bubbles:
            born = entry.get("start", 0.0) + k * entry.get("stagger", 0.4)
            life = entry.get("life", 1.6)
            u = (t - born) / life
            if not 0.0 <= u <= 1.0:
                mark.show(camera_axes, _point(entry["at"]), 0.0, 0.0)
                continue
            rise = entry.get("rise", 0.5)
            here = _point(entry["at"]) + Vector((0.025 * math.sin(u * 9 + phase), 0, rise * (u ** 0.85)))
            size = entry.get("size", 0.06) * (0.35 + 0.65 * min(1.0, u / 0.2)) * (1 + 0.45 * max(0.0, u - 0.92) / 0.08)
            mark.show(camera_axes, here, size, min(1.0, u / 0.08, (1 - u) / 0.08))
        return None

    return animate

