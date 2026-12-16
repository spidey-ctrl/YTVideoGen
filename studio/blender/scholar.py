"""Asset: the scholar, an older man in a long black gown, white ruff, skull cap and round spectacles,
who carries a thick book. A drawn puppet with posable arms and hands, built like otto but taller and
thinner, with no legs showing under the gown. This file also holds the puppet rig that child.py uses.

Place settings (all optional but name and expressions; times are seconds from the start of the
Shot; "keys" means one value or [[seconds, value], ...]):

    at          keys: where he stands, [x, y, z]; give two keys to walk in
    march       keys: 0 stands, 1 marches: a bounce, a sway and shoes that step
    cues        [[seconds, expression]] replaces the expression from then on; blinks and the
                talking mouth are kept
    facing      keys: front, right or left (the way the face looks on screen)
    lean, bob, tilt   keys: body lean to screen right, body lift, head tilt
    hands       {"left": keys, "right": keys}, screen left and right. Each value is a hand:
                {"to": point | object name | "@preset" | "@book" (or "body": [out, up] from where he stands,
                 which follows him when he walks), "pose": grip|cup|point|open|fist,
                 "angle": degrees on screen (0 right, 90 up), "elbow": [out, up] on screen}
                Arms and hands are drawn in front of whatever he holds, so a sleeve is never cut.
                Presets: @rest, @hip, @point, @chop_up, @chop_down, @wide, @folded, @shrug, @scratch (the
                side of the head), @glasses (beside the spectacles). "@book" is the middle of the book.
    book        leave out for no book. {"hand": "left"|"right" the hand that holds it,
                "at": [right, toward camera, up] where it sits from that hand (default [0.0, 0.03, 0.17]),
                "open": keys 0 shut to 1 open, "turn": keys degrees it is turned about its upright axis,
                "tilt": keys degrees its top leans away from the camera (the cover looks upward),
                "drop": second at which he lets go; it falls, bounces and lies on the ground}

Opt-in, for any puppet on this rig (a Shot without them is unchanged):
    wrists      true: the hand goes on from the arm (a given "angle" is held within 26 degrees of the arm's line) and
                the rig's own cuff band is left off, so the hand's drawn cuff is the only one and faces the arm
    no_arms     true: no arms or hands (they are below the crop); hide_arms: ["left"] or ["right"]
    no_legs     true: no legs or shoes (below the crop)
    sleeve_wide multiplies the sleeve's width

Expressions: neutral, scoff, indignant, astonished, baffled, peering (spectacles pushed up).
"""

import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import common as c

INK_EDGE = 0.011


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


# Where each hand drawing touches things, in its 320 px square; the wrist is at x 50.
ANCHORS = {"cup": (160, 165), "grip": (180, 165), "point": (282, 132), "open": (170, 160), "fist": (170, 160)}
PRESET_POSE = {"@rest": "fist", "@hip": "fist", "@point": "point", "@chop_up": "open", "@chop_down": "open",
               "@wide": "open", "@folded": "fist", "@shrug": "open", "@scratch": "open", "@glasses": "point"}
FACINGS = {"front": 0, "right": 58, "left": -58}

SCHOLAR = {
    "prefix": "scholar", "pixel": 0.00097, "head_drop": 50,
    "hips": 0.62, "shoulder_up": 0.47, "shoulder_out": 0.18, "neck_rise": 0.52, "head_rise": 0.30,
    "torso_px": (540, 1040), "torso_m": 0.00126, "torso_up": 0.10,
    "sleeve": 0.037, "sleeve_taper": 0.2, "sleeve_color": "26222f", "hand": 0.18, "front": 0.6,
    "legs": None, "shoe": (0.17, 0.11), "shoe_x": 0.11, "shoe_z": 0.045, "shadow": (1.0, 0.56),
    # (x, z) from where he stands, for the screen-right hand; the left one is mirrored.
    "presets": {"@rest": (0.34, 0.66), "@hip": (0.25, 0.78), "@point": (0.7, 1.2), "@chop_up": (0.34, 1.86),
                "@chop_down": (0.5, 0.86), "@wide": (0.8, 1.4), "@folded": (-0.1, 1.04), "@shrug": (0.55, 1.15),
                "@scratch": (0.34, 1.7), "@glasses": (0.3, 1.45)},
    "face_box": ((-150, 150), (-240, 170)),
}


def rig(textures, place, spec, extras=None):
    """The puppet: torso card, head card, arms as tubes with a hand drawing at the end, legs if it has
    any. extras(ctx) may return (before, after) functions run every frame, for book, cap or hair."""
    name, prefix = place["name"], spec["prefix"]
    pixel = spec["pixel"]
    grow = float(place.get("scale", 1.0))  # a smaller man for a far figure: everything about him scales with this
    head_size = (800 * pixel, 900 * pixel)
    materials = {}

    def drawn(file):
        if file not in materials:
            materials[file] = c.image_material(file, textures / f"{file}.png", flat=True)
        return materials[file]

    ink = c.flat_material(f"{name}_ink", "171114")
    cloth = c.flat_material(f"{name}_sleeve", spec["sleeve_color"])
    cuff_cloth = c.flat_material(f"{name}_cuff", spec.get("cuff_color", "ece4d0"))
    root = c.empty(name, Vector(c.track(place.get("at", (0, 0, 0)), 0.0)))
    torso_w, torso_h = (v * spec["torso_m"] for v in spec["torso_px"])
    torso = c.card(f"{name}_torso", torso_w, torso_h, drawn(f"{prefix}_{spec['torso_file']}"), root)
    head = c.card(f"{name}_head", *head_size, drawn(f"{prefix}_head_front_neutral_closed"), root)

    def limb(label, mat):
        obj = c.mesh_object(f"{name}_{label}", [], [], mat)
        obj.visible_shadow = False
        return obj

    arms = []
    for side in ("left", "right"):
        arms.append({
            "sleeve": limb(f"sleeve_{side}", cloth),
            "sleeve_ink": limb(f"sleeve_ink_{side}", ink),
            "cuff": limb(f"cuff_{side}", cuff_cloth),
            "cuff_ink": limb(f"cuff_ink_{side}", ink),
            "hand": c.mesh_object(f"{name}_hand_{side}", [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)],
                                  [(0, 1, 2, 3)], drawn(f"{prefix}_hand_fist"), uvs=[(0, 0), (1, 0), (1, 1), (0, 1)]),
        })
        arms[-1]["hand"].visible_shadow = False
    legs = shoes = None
    if spec["legs"]:
        legs = [(limb(f"leg{i}", c.flat_material(f"{name}_leg{i}", spec["legs"]["color"])), limb(f"leg_ink{i}", ink))
                for i in range(2)]
    shoes = [c.card(f"{name}_shoe{i}", *spec["shoe"], drawn(f"{prefix}_shoe"), root) for i in range(2)]
    shadow_mat = drawn(f"{prefix}_shadow")
    shadow_mat.surface_render_method = "BLENDED"
    shadow = c.card(f"{name}_shadow", *spec["shadow"], shadow_mat, root, (0, 0, 0.012))
    shadow.rotation_euler = (math.pi / 2, 0, 0)
    for obj in (torso, head, shadow, *shoes):
        obj.visible_shadow = False

    def shape_hand(obj, pose, flip):
        """The card's origin is where the hand touches; it reaches along +x from the wrist."""
        ax, ay = ANCHORS[pose]
        unit = spec["hand"] / 320 * grow
        for vertex, (u, v) in zip(obj.data.vertices, ((0, 320), (320, 320), (320, 0), (0, 0))):
            vertex.co = ((u - ax) * unit, 0, (ay - v) * unit * flip)
        obj.data.materials[0] = drawn(f"{prefix}_hand_{pose}")
        obj.data.update()
        return (ax - 55) * unit

    if place.get("body") is False:  # arms and hands only: a fist at the edge of the picture, no one behind it
        for obj in (torso, head, shadow, *shoes, *[o for pair in (legs or []) for o in pair]):
            obj.hide_render = True
    ctx = {"name": name, "root": root, "head": head, "torso": torso, "drawn": drawn, "spec": spec, "ink": ink,
           "place": place, "pixel": pixel}
    before = after = None
    if extras:
        before, after = extras(ctx)

    def animate(view):
        t, camera = view["t"], view["camera"]
        position = Vector(c.track(place.get("at", (0, 0, 0)), t))
        root.location = position
        toward = camera - position
        yaw = math.atan2(toward.x, -toward.y)
        turn = Matrix.Rotation(yaw, 3, "Z")
        root.rotation_euler = (0, 0, yaw)
        root.scale = (grow, grow, grow)

        expression, mouth = (view["face"] or "neutral_closed").rsplit("_", 1)
        cue = None
        for start, wanted in place.get("cues", []):
            if t >= start - 1e-6:
                cue = wanted
        if expression == "blink" and place.get("no_blink"):  # opt-in: a still must not catch him with his eyes shut
            expression = "neutral"
        if cue and expression != "blink":
            expression = cue
        facing = c.track(place.get("facing", "front"), t)

        march = c.track(place.get("march", 0.0), t)
        step = t * math.tau * 1.9
        breath = math.sin(t * 5.2)
        lean = c.track(place.get("lean", 0.0), t) + march * 0.035 * math.sin(step)
        bob = c.track(place.get("bob", 0.0), t) + 0.008 * breath + march * 0.03 * abs(math.sin(step))
        tilt = c.track(place.get("tilt", 0.0), t) + 0.018 * math.sin(t * 3.1 + 1.0) + march * 0.03 * math.sin(step + 1)
        hips = Vector((0, 0, spec["hips"] + bob * 0.5))
        up = Vector((math.sin(lean), 0, math.cos(lean)))
        torso.location = hips + up * spec["torso_up"]
        torso.rotation_euler = (0, lean, 0)
        neck = hips + up * spec["neck_rise"]
        centre = neck + Vector((math.sin(lean + tilt) * 0.1, -0.04, spec["head_rise"] + bob * 0.5))
        head.rotation_euler = (0, tilt, 0)
        head.location = centre + Vector((math.sin(tilt), 0, math.cos(tilt))) * spec["head_drop"] * pixel
        head.data.materials[0] = drawn(f"{prefix}_head_{facing}_{expression}_{mouth}")

        def world(local):
            return position + turn @ (local * grow)

        view_axes = bpy.context.scene.camera.rotation_euler.to_matrix()
        right, above, ahead = view_axes.col[0].copy(), view_axes.col[1].copy(), -view_axes.col[2]
        own = (world(Vector((0, 0, 1.0))) - camera).dot(ahead)
        layer = max(own - spec["front"], own * 0.45)

        def depth_of(point):
            return (point - camera).dot(ahead)

        def at_depth(point, depth):
            return camera + (point - camera) * (depth / depth_of(point))

        def bezier(p0, p1, p2, p3, count=48):
            return [p0 * (1 - u) ** 3 + p1 * 3 * u * (1 - u) ** 2 + p2 * 3 * u * u * (1 - u) + p3 * u ** 3
                    for u in (i / count for i in range(count + 1))]

        def paint(fill, edge, path, width, taper, depth, close=False, widths=None):
            """The limb and, just behind it, its wider ink line."""
            size = depth / own
            radii = [width * size * (1 - taper * i / (len(path) - 1)) for i in range(len(path))]
            if widths:  # opt-in: the limb's own width along its length, [(share of the way, radius), ...]
                radii = [size * float(np.interp(i / (len(path) - 1), *zip(*widths))) for i in range(len(path))]
            _ribbon(fill, path, radii, right, above)
            behind = [at_depth(p, depth + 0.004) for p in path]
            last = len(path) - 1
            # An arm's ink line closes up over its last stretch, so that no square end shows beside the hand.
            rim = [INK_EDGE * grow * size * (min(1.0, (last - i) / (last * 0.3)) if close else 1.0) for i in range(len(path))]
            if close and spec.get("soft_shoulder"):  # opt-in: no ink across the shoulder, so the sleeve grows out of the coat
                rim = [k * min(1.0, i / (last * 0.35)) - (0.004 if i < last * 0.1 else 0.0) for i, k in enumerate(rim)]
            _ribbon(edge, behind, [r + k for r, k in zip(radii, rim)], right, above)

        points = {}

        def resolve(spec_, mirror):
            to = spec_.get("to", "@rest")
            if "body" in spec_:
                x, z = spec_["body"]
                return position + turn @ (Vector((x * mirror, -0.12, z + bob)) * grow)
            if isinstance(to, str) and to in points:
                return points[to]
            if isinstance(to, str) and to.startswith("@"):
                x, z = spec["presets"][to]
                return position + turn @ (Vector((x * mirror, -0.12, z + bob)) * grow)
            if isinstance(to, str):
                return bpy.data.objects[to].location.copy()
            return Vector(to)

        def hand_at(keys, mirror, when=None):
            """The hand's target now (or at `when`), eased between keys; pose and angle switch midway."""
            moment = t if when is None else when
            if isinstance(keys, dict):
                keys = [[0.0, keys]]
            before_k = after_k = keys[0]
            for key in keys:
                after_k = key
                if key[0] > moment:
                    break
                before_k = key
            (t0, a), (t1, b) = before_k, after_k
            u = c.ease(min(1.0, max(0.0, (moment - t0) / (t1 - t0)))) if t1 > t0 else 0.0
            return resolve(a, mirror).lerp(resolve(b, mirror), u), b if u > 0.5 else a

        hands = place.get("hands", {})
        state = {"t": t, "camera": camera, "position": position, "turn": turn, "right": right, "above": above,
                 "ahead": ahead, "points": points, "head": head, "hips": hips, "world": world, "bob": bob,
                 "expression": expression, "facing": facing, "own": own,
                 "hand_target": lambda side, when=None: hand_at(hands.get(side, {"to": "@rest"}),
                                                                -1 if side == "left" else 1, when)[0]}
        if before:
            before(state)

        targets = {}
        for arm, side in zip(arms, ("left", "right")):
            mirror = -1 if side == "left" else 1
            target, spec_ = hand_at(hands.get(side, {"to": "@rest"}), mirror)
            targets[side] = target
            pose = spec_.get("pose") or PRESET_POSE.get(spec_.get("to"), "grip")
            shoulder = at_depth(world(hips + up * spec["shoulder_up"] + Vector((spec["shoulder_out"] * mirror, 0, 0))),
                                layer + 0.012)
            touch = at_depth(target, layer)
            size = layer / depth_of(target)  # the hand keeps the size it would have at what it holds
            scale = layer / own
            out, rise = spec_.get("elbow", (0.14, -0.1))[:2]
            reach = touch - shoulder
            angle = spec_.get("angle")
            angle = math.atan2(reach.dot(above), reach.dot(right)) if angle is None else math.radians(angle)
            if place.get("wrists") and reach.length > 1e-6:  # the hand goes on from the arm: sleeve, cuff, fingers
                line = math.atan2(reach.dot(above), reach.dot(right))
                off = (angle - line + math.pi) % math.tau - math.pi
                angle = line + max(-0.45, min(0.45, off))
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
            elbow = shoulder.lerp(end, 0.5) + (right * out * mirror + above * rise) * scale * grow
            elbow = at_depth(elbow, layer + 0.012)
            path = bezier(shoulder, elbow, at_depth(end - along * 0.13 * scale * grow, layer + 0.012), end)
            wider = float(place.get("sleeve_wide", 1.0))
            widths = None
            if spec.get("shaped") and "elbow_at" in spec_:
                # opt-in: a shaped arm, thick at the shoulder, down to the elbow and forward to the wrist
                ex, ez = spec_["elbow_at"]
                elbow = at_depth(shoulder + (right * ex + above * ez) * scale * grow, layer + 0.012)
                turn_at = (elbow - (shoulder + end) * 0.125) / 0.75
                path = bezier(shoulder, turn_at, turn_at, end)
                widths = [(u, r * grow) for u, r in spec.get("shaped_widths",
                                                             ((0.0, 0.082), (0.18, 0.078), (0.55, 0.062), (1.0, 0.043)))]
            paint(arm["sleeve"], arm["sleeve_ink"], path, spec["sleeve"] * 1.18 * grow * wider, spec["sleeve_taper"], layer + 0.012,
                  close=True, widths=widths)
            if place.get("cuffs") and not place.get("wrists"):
                # A cuff at the wrist: a lighter band, a little wider than the sleeve, so the sleeve ends in the hand.
                last = len(path) - 1
                first_cuff = int(last * 0.80)
                cuff_path = [at_depth(p, layer + 0.008) for p in path[first_cuff:]]
                size_c = (layer + 0.008) / own
                cuff_r = [spec["sleeve"] * 1.18 * grow * wider * (layer + 0.012) / own * (1 - spec["sleeve_taper"] * (first_cuff + i) / last) * 1.28
                          for i in range(len(cuff_path))]
                _ribbon(arm["cuff"], cuff_path, cuff_r, right, above)
                _ribbon(arm["cuff_ink"], [at_depth(p, layer + 0.0095) for p in path[first_cuff:]],
                        [r + INK_EDGE * grow * size_c for r in cuff_r], right, above)

        lift = [max(0.0, math.sin(step + k * math.pi)) * march * 0.05 for k in (0, 1)]
        if spec["legs"]:
            leg = spec["legs"]
            for i, mirror in enumerate((-1, 1)):
                top = hips + Vector((leg["top_x"] * mirror, 0.045, 0.02))
                foot = Vector((leg["foot_x"] * mirror, 0.045, leg["foot_z"] + lift[i]))
                knee = top.lerp(foot, 0.5) + Vector((0.02 * mirror, 0, 0))
                depth = depth_of(world(knee))
                path = [at_depth(p, depth) for p in bezier(world(top), world(knee), world(knee), world(foot), 24)]
                paint(*legs[i], path, leg["width"] * grow, 0.2, depth)
                shoes[i].location = foot + Vector((0.02 * mirror, -0.05, leg["shoe_drop"]))
                shoes[i].scale = (mirror, 1, 1)
        else:
            for i, mirror in enumerate((-1, 1)):
                shoes[i].location = (spec["shoe_x"] * mirror + 0.02 * mirror, 0.02, spec["shoe_z"] + lift[i])
                shoes[i].scale = (mirror, 1, 1)

        if after:
            after({**state, "targets": targets})

        gone = ["left", "right"] if place.get("no_arms") else place.get("hide_arms", [])
        for side in gone:
            for part in ("sleeve", "sleeve_ink", "cuff", "cuff_ink", "hand"):
                bpy.data.objects[f"{name}_{part}_{side}"].hide_render = True
        if place.get("no_legs"):
            for obj in (*shoes, *[o for pair in (legs or []) for o in pair]):
                obj.hide_render = True

        if place.get("no_face"):  # opt-in: his face is out of the picture, so it is not a face to keep captions off
            return None
        (x0, x1), (z0, z1) = spec["face_box"]
        look = Matrix.Rotation(tilt, 3, "Y")
        shift = FACINGS[facing]
        return [world(centre + look @ Vector(((x + shift) * pixel, 0, z * pixel))) for x in (x0, x1) for z in (z0, z1)]

    return animate


# ---- the book ----------------------------------------------------------------------------------

BOOK_W, BOOK_H, BOOK_T = 0.25, 0.34, 0.075
COVER_T = 0.012


def _slab(name, size, location, mat, parent):
    """A box whose every face shows the whole picture (c.box leaves its faces without a picture)."""
    w, d, h = (v / 2 for v in size)
    corners = [(-w, -d, -h), (w, -d, -h), (w, d, -h), (-w, d, -h), (-w, -d, h), (w, -d, h), (w, d, h), (-w, d, h)]
    quads = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)]
    verts, faces, uvs = [], [], []
    for quad in quads:
        faces.append(tuple(range(len(verts), len(verts) + 4)))
        verts += [corners[i] for i in quad]
        uvs += [(0, 0), (1, 0), (1, 1), (0, 1)]
    obj = c.mesh_object(name, verts, faces, mat, parent, uvs=uvs)
    obj.location = location
    return obj


def _book(ctx):
    """A thick book that follows one hand, opens and shuts, and can be dropped."""
    place, drawn, root = ctx["place"], ctx["drawn"], ctx["root"]
    setting = place.get("book")
    if not setting:
        return None, None
    prefix = ctx["spec"]["prefix"]
    cover_mat, pages_mat = drawn(f"{prefix}_book_cover"), drawn(f"{prefix}_book_pages")
    parts = c.empty(f"{ctx['name']}_book")
    back = _slab("back", (BOOK_W, COVER_T, BOOK_H), (0, BOOK_T / 2 - COVER_T / 2, 0), cover_mat, parts)
    block = _slab("pages", (BOOK_W - 0.014, BOOK_T - COVER_T * 2, BOOK_H - 0.014), (0.004, 0, 0), pages_mat, parts)
    hinge = c.empty("hinge", (-BOOK_W / 2, -BOOK_T / 2 + COVER_T / 2, 0), parts)
    front = _slab("front", (BOOK_W, COVER_T, BOOK_H), (BOOK_W / 2, 0, 0), cover_mat, hinge)
    for obj in (back, block, front):
        obj.visible_shadow = False
        c.hull(obj, 0.0045)

    def before(state):
        t = state["t"]
        side = setting.get("hand", "left")
        mirror = -1 if side == "left" else 1
        right, above, ahead = state["right"], state["above"], state["ahead"]
        ox, oy, oz = setting.get("at", (0.0, 0.03, 0.17))

        def held_at(when):
            return state["hand_target"](side, when) + right * ox * mirror - ahead * oy + above * oz

        held = held_at(t)
        turn_deg = c.track(setting.get("turn", 0.0), t)
        tilt_deg = c.track(setting.get("tilt", 0.0), t)
        flat = 0.0
        drop = setting.get("drop")
        if drop is not None and t >= drop:
            # He lets go: it falls from where the hand was, bounces once and lies cover up.
            fall, released = t - drop, held_at(drop)
            g, ground = 9.8, BOOK_T / 2 + 0.02
            z = released.z - 0.5 * g * fall * fall
            if z <= ground:
                rest = fall - math.sqrt(2 * max(released.z - ground, 0.0) / g)
                z = ground + (max(0.0, 0.9 * rest * (0.25 - rest)) if rest < 0.25 else 0.0)
            held = Vector((released.x + 0.12 * min(fall, 0.5), released.y - 0.1 * min(fall, 0.5), z))
            flat = c.ease(min(1.0, fall / 0.5))
            turn_deg += 38 * flat
        yaw = math.atan2(state["camera"].x - held.x, -(state["camera"].y - held.y))
        lean = Matrix.Rotation(-math.radians(tilt_deg) - flat * math.radians(84), 4, "X")
        parts.matrix_world = Matrix.Translation(held) @ Matrix.Rotation(yaw + math.radians(turn_deg), 4, "Z") @ lean
        hinge.rotation_euler = (0, 0, -math.radians(168) * c.track(setting.get("open", 0.0), t))
        face = parts.matrix_world.to_3x3() @ Vector((0, -BOOK_T / 2 - 0.02, 0))
        state["points"]["@book"] = held + face

    return before, None


def _extras(ctx):
    return _book(ctx)


def build(textures, place):
    return rig(textures, {**place}, {**SCHOLAR, "torso_file": "gown"}, _extras)
