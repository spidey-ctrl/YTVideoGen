"""Asset: Otto, mayor of Magdeburg, a drawn puppet with posable arms and hands that hold things.

Place settings (all optional but name and expressions; times are seconds from the start of the
Shot; "keys" means one value or [[seconds, value], ...]):

    at          where he stands, [x, y, z]
    cues        [[seconds, expression]] replaces the expression from then on; blinks and the
                talking mouth are kept
    facing      keys: front, right or left (the way the face looks on screen)
    lean, bob, tilt   keys: body lean to screen right, body lift, head tilt
    hands       {"left": keys, "right": keys}, screen left and right. Each value is a hand:
                {"to": point | object name | "@preset", "pose": grip|cup|point|open|fist,
                 "angle": degrees on screen (0 right, 90 up), "elbow": [out, up] on screen}
                Arms and hands are drawn in front of whatever he holds, so a sleeve is never cut.
                Presets: @rest, @hip, @point, @chop_up, @chop_down, @wide, @folded, @shrug

Expressions: neutral, eager, delight, proud_grin, calm_smile, raised_eyebrow, frown, determined,
effort, surprised.
"""

import math

import bpy
from mathutils import Matrix, Vector

import common as c

HIPS, NECK_RISE, HEAD_RISE = 0.66, 0.52, 0.30
PIXEL = 0.265 / 245  # metres per pixel of the head drawing
HEAD_SIZE = (800 * PIXEL, 900 * PIXEL)
HAND_SIZE = 0.19
SLEEVE, LEG, INK_EDGE = 0.034, 0.031, 0.011  # half widths of the limbs and of their ink line
FRONT = 0.72  # arms and hands are drawn this far in front of him, past anything he holds
# Where each hand drawing touches things, in its 320 px square; the wrist is at x 50.
ANCHORS = {"cup": (160, 165), "grip": (180, 165), "point": (282, 132), "open": (170, 160), "fist": (170, 160)}
# (x, z) from where he stands, for the screen-right hand; the left one is mirrored.
PRESETS = {"@rest": (0.34, 0.66), "@hip": (0.24, 0.74), "@point": (0.7, 1.12), "@chop_up": (0.4, 1.78),
           "@chop_down": (0.52, 0.82), "@wide": (0.78, 1.36), "@folded": (-0.1, 0.98), "@shrug": (0.55, 1.08)}
PRESET_POSE = {"@rest": "fist", "@hip": "fist", "@point": "point", "@chop_up": "open", "@chop_down": "open",
               "@wide": "open", "@folded": "fist", "@shrug": "open"}
FACINGS = {"front": 0, "right": 58, "left": -58}


def _ribbon(obj, path, radii, normal_x, normal_z):
    """A flat limb in the plane of the two screen axes: a round brush drawn along the path."""
    verts, faces = [], []

    def at(p, a, b):
        return p + normal_x * a + normal_z * b

    for p, r in zip(path, radii):
        base = len(verts)
        verts += [at(p, r * math.cos(k * math.tau / 20), r * math.sin(k * math.tau / 20)) for k in range(20)]
        faces.append(tuple(range(base, base + 20)))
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


def build(textures, place):
    name = place["name"]
    position = Vector(place.get("at", (0, 0, 0)))
    materials = {}

    def drawn(file):
        if file not in materials:
            materials[file] = c.image_material(file, textures / f"{file}.png", flat=True)
        return materials[file]

    ink = c.flat_material(f"{name}_ink", "171114")
    coat = c.flat_material(f"{name}_coat", "3b2f5c")
    root = c.empty(name, position)
    torso = c.card(f"{name}_torso", 520 * 0.00104, 740 * 0.00104, drawn("otto_torso"), root)
    collar = c.card(f"{name}_collar", 520 * 0.00104, 740 * 0.00104, drawn("otto_collar"))
    collar.visible_shadow = False
    head = c.card(f"{name}_head", *HEAD_SIZE, drawn("otto_head_front_neutral_closed"), root)

    def limb(label, mat):
        obj = c.mesh_object(f"{name}_{label}", [], [], mat)
        obj.visible_shadow = False
        return obj

    arms = []
    for side in ("left", "right"):
        arms.append({
            "sleeve": limb(f"sleeve_{side}", coat),
            "sleeve_ink": limb(f"sleeve_ink_{side}", ink),
            "hand": c.mesh_object(f"{name}_hand_{side}", [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)],
                                  [(0, 1, 2, 3)], drawn("otto_hand_fist"), uvs=[(0, 0), (1, 0), (1, 1), (0, 1)]),
        })
        arms[-1]["hand"].visible_shadow = False
    legs = [(limb(f"leg{i}", coat), limb(f"leg_ink{i}", ink)) for i in range(2)]
    boots = [c.card(f"{name}_boot{i}", 0.2, 0.134, drawn("otto_boot"), root) for i in range(2)]
    shadow_mat = drawn("otto_shadow")
    shadow_mat.surface_render_method = "BLENDED"
    shadow = c.card(f"{name}_shadow", 0.85, 0.5, shadow_mat, root, (0, 0, 0.012))
    shadow.rotation_euler = (math.pi / 2, 0, 0)
    soles = [c.card(f"{name}_sole{i}", 0.34, 0.22, shadow_mat, root, (0, 0, 0.016)) for i in range(2)]
    for obj in soles:
        obj.rotation_euler = (math.pi / 2, 0, 0)
    for obj in (torso, head, shadow, *boots, *soles):
        obj.visible_shadow = False

    def shape_hand(obj, pose, flip):
        """The card's origin is where the hand touches; it reaches along +x from the wrist."""
        ax, ay = ANCHORS[pose]
        unit = HAND_SIZE / 320
        for vertex, (u, v) in zip(obj.data.vertices, ((0, 320), (320, 320), (320, 0), (0, 0))):
            vertex.co = ((u - ax) * unit, 0, (ay - v) * unit * flip)
        obj.data.materials[0] = drawn(f"otto_hand_{pose}")
        obj.data.update()
        return (ax - 55) * unit

    def resolve(spec, mirror, turn, lift):
        to = spec.get("to", "@rest")
        if isinstance(to, str) and to.startswith("@"):
            x, z = PRESETS[to]
            return position + turn @ Vector((x * mirror, -0.12, z + lift))
        if isinstance(to, str):
            return bpy.data.objects[to].location.copy()
        return Vector(to)

    def hand_at(keys, t, mirror, turn, lift):
        """The hand's target now, eased between keys; pose and angle switch midway."""
        if isinstance(keys, dict):
            keys = [[0.0, keys]]
        before = after = keys[0]
        for key in keys:
            after = key
            if key[0] > t:
                break
            before = key
        (t0, a), (t1, b) = before, after
        u = c.ease(min(1.0, max(0.0, (t - t0) / (t1 - t0)))) if t1 > t0 else 0.0
        target = resolve(a, mirror, turn, lift).lerp(resolve(b, mirror, turn, lift), u)
        return target, b if u > 0.5 else a

    def animate(view):
        t, camera = view["t"], view["camera"]
        toward = camera - position
        yaw = math.atan2(toward.x, -toward.y)
        turn = Matrix.Rotation(yaw, 3, "Z")
        root.rotation_euler = (0, 0, yaw)

        expression, mouth = (view["face"] or "neutral_closed").rsplit("_", 1)
        cue = None
        for start, wanted in place.get("cues", []):
            if t >= start - 1e-6:
                cue = wanted
        if cue and expression != "blink":
            expression = cue
        facing = c.track(place.get("facing", "front"), t)

        breath = math.sin(t * 5.2)
        lean = c.track(place.get("lean", 0.0), t)
        bob = c.track(place.get("bob", 0.0), t) + 0.008 * breath
        tilt = c.track(place.get("tilt", 0.0), t) + 0.018 * math.sin(t * 3.1 + 1.0)
        hips = Vector((0, 0, HIPS + bob * 0.5))
        up = Vector((math.sin(lean), 0, math.cos(lean)))
        torso.location = hips + up * 0.172
        torso.rotation_euler = (0, lean, 0)
        neck = hips + up * NECK_RISE
        centre = neck + Vector((math.sin(lean + tilt) * 0.1, -0.04, HEAD_RISE + bob * 0.5))
        head.rotation_euler = (0, tilt, 0)
        # The drawing's face centre sits 50 px below the middle of the card.
        head.location = centre + Vector((math.sin(tilt), 0, math.cos(tilt))) * 50 * PIXEL
        head.data.materials[0] = drawn(f"otto_head_{facing}_{expression}_{mouth}")

        def world(local):
            return position + turn @ local

        # The screen's axes, and two helpers that move a point to another depth without moving it
        # on screen.
        view_axes = bpy.context.scene.camera.rotation_euler.to_matrix()
        right, above, ahead = view_axes.col[0].copy(), view_axes.col[1].copy(), -view_axes.col[2]
        own = (world(Vector((0, 0, 1.0))) - camera).dot(ahead)
        layer = own - FRONT

        def depth_of(point):
            return (point - camera).dot(ahead)

        def at_depth(point, depth):
            return camera + (point - camera) * (depth / depth_of(point))

        def bezier(p0, p1, p2, p3, count=48):
            return [p0 * (1 - u) ** 3 + p1 * 3 * u * (1 - u) ** 2 + p2 * 3 * u * u * (1 - u) + p3 * u ** 3
                    for u in (i / count for i in range(count + 1))]

        def paint(fill, edge, path, width, taper, depth):
            """The limb and, just behind it, its wider ink line."""
            size = depth / own
            radii = [width * size * (1 - taper * i / (len(path) - 1)) for i in range(len(path))]
            _ribbon(fill, path, radii, right, above)
            behind = [at_depth(p, depth + 0.004) for p in path]
            _ribbon(edge, behind, [r + INK_EDGE * size for r in radii], right, above)

        # The collar's ends again, in front of the sleeves and exactly over the torso's own.
        # A pointing arm is drawn over the collar, so its forearm and cuff never vanish under it.
        hands = place.get("hands", {})
        pointing = any((hand_at(hands.get(side, {"to": "@rest"}), t, 1, turn, bob)[1].get("pose")
                        or PRESET_POSE.get(hand_at(hands.get(side, {"to": "@rest"}), t, 1, turn, bob)[1].get("to")))
                       == "point" for side in ("left", "right"))
        collar_depth = layer + 0.3 if pointing else layer - 0.01
        middle = world(torso.location)
        near = at_depth(middle, collar_depth)
        collar.matrix_world = (Matrix.Translation(near) @ turn.to_4x4()
                               @ Matrix.Rotation(lean, 4, "Y") @ Matrix.Scale(collar_depth / depth_of(middle), 4))

        for arm, side in zip(arms, ("left", "right")):
            mirror = -1 if side == "left" else 1
            target, spec = hand_at(hands.get(side, {"to": "@rest"}), t, mirror, turn, bob)
            pose = spec.get("pose") or PRESET_POSE.get(spec.get("to"), "grip")
            shoulder = at_depth(world(hips + up * 0.42 + Vector((0.14 * mirror, 0, 0))), layer + 0.012)
            touch = at_depth(target, layer)
            size = layer / depth_of(target)  # the hand keeps the size it would have at what it holds
            scale = layer / own
            out, rise = spec.get("elbow", (0.14, -0.1))[:2]
            reach = touch - shoulder
            angle = spec.get("angle")
            angle = math.atan2(reach.dot(above), reach.dot(right)) if angle is None else math.radians(angle)
            along = right * math.cos(angle) + above * math.sin(angle)
            across = -right * math.sin(angle) + above * math.cos(angle)
            # The thumb is the drawing's upper side: keep it uppermost, or toward the body when upright.
            flip = 1 if across.z - 0.35 * mirror * across.dot(right) >= 0 else -1
            wrist_back = shape_hand(arm["hand"], pose, flip)
            wrist = touch - along * wrist_back * size
            arm["hand"].matrix_world = (Matrix.Translation(touch)
                                        @ Matrix((along, ahead, across)).transposed().to_4x4()
                                        @ Matrix.Scale(size, 4))

            end = at_depth(wrist, layer + 0.012)
            elbow = shoulder.lerp(end, 0.5) + (right * out * mirror + above * rise) * scale
            elbow = at_depth(elbow, layer + 0.012)
            path = bezier(shoulder, elbow, at_depth(end - along * 0.13 * scale, layer + 0.012), end)
            paint(arm["sleeve"], arm["sleeve_ink"], path, SLEEVE * 1.18, 0.24, layer + 0.012)

        for i, mirror in enumerate((-1, 1)):
            top = hips + Vector((0.085 * mirror, 0.045, 0.02))
            foot = Vector((0.13 * mirror, 0.045, 0.1))
            knee = top.lerp(foot, 0.5) + Vector((0.025 * mirror, 0, 0))
            depth = depth_of(world(knee))
            path = [at_depth(p, depth) for p in bezier(world(top), world(knee), world(knee), world(foot), 24)]
            paint(*legs[i], path, LEG * 1.12, 0.2, depth)
            boots[i].location = foot + Vector((0.025 * mirror, -0.05, -0.038))
            boots[i].scale = (mirror, 1, 1)
            soles[i].location = (foot.x + 0.04 * mirror, -0.03, 0.016)

        # Corners of the eyes and mouth, for the captions to keep clear of.
        shift = FACINGS[facing]
        look = Matrix.Rotation(tilt, 3, "Y")
        return [world(centre + look @ Vector(((x + shift) * PIXEL, 0, z * PIXEL)))
                for x in (-135, 135) for z in (-170, 150)]

    return animate
