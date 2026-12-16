"""Shared 2.5D rig for all 1910s characters (story_04: Garrett Morgan & Rescue).

Builds ink-outlined articulated 2.5D puppets aligned cleanly to safety_hood (`follow`),
with zero collar/arm intersections, grounded boots/shoes, crouch/kneel/walk/carried motion,
rear-view head/body turn support (`turn` / `facing="back"`), expression cue aliasing,
and optional handheld period props (`watch`, `lantern`, `pickaxe`, `crate`).

Place settings (keys can be values or [[seconds, value], ...]):
    at          [x, y, z] or empty name (default [0, 0, 0])
    outfit      torso texture variant (defaults per character)
    facing      "front", "left", "right", or "back" (default "front")
    turn        degrees offset from camera-facing (e.g. 180 for pure rear view in s24/s25)
    cues        [[seconds, expression], ...] (aliases map cleanly to the 8 drawn moods)
    hands       {"left": keys, "right": keys} with {"to": "@preset"|empty|[x,y,z], "pose": ..., "elbow": [x,z]}
    lean, bob, tilt, crouch, kneel, walk, breathe  animation curves/values
    slump       0..1 sideways drape pose for unconscious/carried survivors (s20, s21, s32)
    item_left, item_right   "watch" | "lantern" | "pickaxe" | "crate" | None
    scale       uniform height/size factor (default 1.0)
    hidden      true hides head & body (or omits face_box)

Publishes empties (updated every frame):
    <name>            (world root at character origin/yaw — read by safety_hood follow)
    <name>.head       <name>.hips       <name>.foot
    <name>.left_hand  <name>.right_hand <name>.neck
"""

import math

import bpy
from mathutils import Euler, Matrix, Vector

import common as c
import workshop_parts as w

INK_EDGE = 0.0055
FRONT = 0.075
HEAD_PIXEL = 0.00049
TORSO_PIXEL = 0.00105
FEET_BASE = 0.042
HAND_PIXEL = 0.00046

# Exact crop around eyes + mouth inside 640x720 card (centered at CX=320, CY=392):
# pixels relative to card center (320, 360): eyes at y=366 (-6), mouth at y=496 (-136), +/-100 horizontal.
DEFAULT_FACE_BOX = ((-105, 105), (-165, 20))

FACING_SHIFT = {"front": 0, "right": 56, "left": -56, "back": 0}

EXPRESSION_ALIASES = {
    "neutral": "neutral",
    "calm": "neutral",
    "steady": "neutral",
    "proud": "proud",
    "happy": "proud",
    "beaming": "proud",
    "warm": "proud",
    "relieved": "proud",
    "smiling": "proud",
    "determined": "determined",
    "focused": "determined",
    "firm": "determined",
    "serious": "determined",
    "brave": "determined",
    "alert": "alert",
    "startled": "alert",
    "urgent": "alert",
    "alarmed": "alert",
    "wide_eyed": "alert",
    "astonished": "alert",
    "skeptical": "skeptical",
    "doubtful": "skeptical",
    "scoff": "skeptical",
    "smirking": "skeptical",
    "guarded": "skeptical",
    "somber": "somber",
    "grim": "somber",
    "tired": "somber",
    "dazed": "somber",
    "coughing": "somber",
    "humbled": "somber",
    "sad": "somber",
    "anxious": "anxious",
    "worried": "anxious",
    "awed": "anxious",
    "eager": "proud",
    "blink": "blink",
}

PRESETS = {
    "@rest": (0.28, 0.72),
    "@hips": (0.23, 0.78),
    "@waist": (0.19, 0.80),
    "@pocket": (0.17, 0.74),
    "@chest": (0.18, 1.06),
    "@chin": (0.12, 1.32),
    "@brow": (0.16, 1.48),
    "@up": (0.24, 1.66),
    "@forward": (0.34, 1.02),
    "@carry": (0.22, 1.24),
    "@door": (0.28, 1.26),
}

PRESET_POSE = {
    "@rest": "open",
    "@hips": "fist",
    "@waist": "grip",
    "@pocket": "fist",
    "@chest": "grip",
    "@chin": "cup",
    "@brow": "point",
    "@up": "open",
    "@forward": "point",
    "@carry": "grip",
    "@door": "fist",
}

HAND_ANCHOR = {
    "grip": (50, 160),
    "cup": (50, 160),
    "point": (268, 132),
    "open": (160, 160),
    "fist": (50, 160),
}


def _strip(name, width, hex_col, parent):
    mat = c.flat_material(name, hex_col)
    mesh = bpy.data.meshes.new(name)
    mesh.materials.append(mat)
    obj = c.link(bpy.data.objects.new(name, mesh), parent)
    obj.visible_shadow = False
    return obj, width


def _flat_part(name, w_m, h_m, mat, parent=None, loc=(0, 0, 0)):
    obj = c.card(name, w_m, h_m, mat, parent, loc)
    obj.visible_shadow = False
    return obj


def _make_prop(name, kind, textures, parent):
    """Build optional lightweight handheld 1910s prop with optional animated detail."""
    if not kind:
        return None
    if kind == "watch":
        mat = w.flat(f"{name}_watch_mat", textures / "person_1910s_watch.png", blended=True)
        card = _flat_part(f"{name}_watch", 0.095, 0.095, mat, parent)
        hand_mat = c.flat_material(f"{name}_watch_hand_mat", "181414")
        hand = c.card(f"{name}_watch_hand", 0.006, 0.030, hand_mat, card, (0, -0.003, 0.010))
        hand.visible_shadow = False
        return ("watch", card, hand, None)
    if kind == "lantern":
        mat = w.flat(f"{name}_lantern_mat", textures / "person_1910s_lantern.png", blended=True)
        card = _flat_part(f"{name}_lantern", 0.19, 0.24, mat, parent)
        pt = bpy.data.lights.new(f"{name}_lantern_pt", "POINT")
        pt.color, pt.energy, pt.shadow_soft_size = (1.0, 0.74, 0.36), 34.0, 0.14
        pt.use_shadow = False
        c.link(bpy.data.objects.new(f"{name}_lantern_pt", pt), card).location = (0, -0.05, 0.0)
        return ("lantern", card, None, pt)
    if kind == "pickaxe":
        mat = w.flat(f"{name}_pick_mat", textures / "person_1910s_pickaxe.png", blended=True)
        card = _flat_part(f"{name}_pickaxe", 0.62, 0.42, mat, parent)
        return ("pickaxe", card, None, None)
    if kind == "crate":
        mat = w.flat(f"{name}_crate_mat", textures / "person_1910s_crate.png", blended=True)
        card = _flat_part(f"{name}_crate", 0.36, 0.36, mat, parent)
        return ("crate", card, None, None)
    return None


def build(textures, place, cfg):
    name = place["name"]
    prefix = cfg["prefix"]
    scale = float(place.get("scale", 1.0))

    raw_at = c.track(place.get("at", [0.0, 0.0, 0.0]), 0.0)
    init_pos = Vector(raw_at) if not isinstance(raw_at, str) else Vector((0.0, 0.0, 0.0))

    # Root MUST keep exact name `place["name"]` so safety_hood `follow` finds its world yaw and origin.
    root = c.empty(name, init_pos)

    cache = {}

    def drawn(key, blended=False):
        if key not in cache:
            mat = c.image_material(f"{name}_{key}", textures / f"{key}.png", flat=True)
            if blended:
                mat.surface_render_method = "BLENDED"
            cache[key] = mat
        return cache[key]

    outfit = place.get("outfit", cfg.get("default_outfit", cfg["outfits"][0]))
    if outfit not in cfg["outfits"]:
        outfit = cfg["outfits"][0]
    long_hem = outfit in ("woman_coat", "disguise_coat", "rescue_coat", "night_coat", "disguise_tunic")
    torso_h_px = 980 if long_hem else 760
    torso_w_m = 540 * TORSO_PIXEL * scale
    torso_h_m = torso_h_px * TORSO_PIXEL * scale

    torso = _flat_part(f"{name}_torso", torso_w_m, torso_h_m, drawn(f"{prefix}_torso_{outfit}"), root)
    head_w_m = 640 * HEAD_PIXEL * scale
    head_h_m = 720 * HEAD_PIXEL * scale
    head_var = place.get("role", cfg.get("default_role"))
    role_tag = f"_{head_var}" if head_var in cfg.get("roles", ()) else ""
    head = _flat_part(f"{name}_head", head_w_m, head_h_m, drawn(f"{prefix}_head{role_tag}_front_neutral_closed"), root)

    shadow = _flat_part(f"{name}_shadow", cfg.get("shadow", 0.72) * scale, cfg.get("shadow", 0.72) * scale,
                        drawn(f"{prefix}_shadow", blended=True), root, (0, 0, 0.004))
    shadow.rotation_euler = (math.pi / 2, 0, 0)

    sleeve_hex = cfg["sleeve_hex"]
    trouser_hex = cfg.get("trouser_hex", "2a2c34")

    # Sleeves & hands (placed in world coordinates just like scholar/otto cleanly!)
    arms = []
    for side in ("left", "right"):
        hand_obj = _flat_part(f"{name}_{side}_hand", 320 * HAND_PIXEL * scale, 320 * HAND_PIXEL * scale,
                              drawn(f"{prefix}_hand_open"))
        sleeve, sleeve_w = _strip(f"{name}_{side}_sleeve", 0.028 * scale, sleeve_hex, None)
        sleeve_ink, _ = _strip(f"{name}_{side}_sleeve_ink", 0.028 * scale, "140f12", None)
        arms.append({"side": side, "hand": hand_obj, "sleeve": sleeve, "sleeve_w": sleeve_w, "sleeve_ink": sleeve_ink})

    # Legs & boots/shoes
    legs = []
    shoes = []
    for i, side in enumerate(("left", "right")):
        leg_obj, leg_w = _strip(f"{name}_{side}_leg", cfg.get("leg_width", 0.028) * scale, trouser_hex, None)
        leg_ink, _ = _strip(f"{name}_{side}_leg_ink", cfg.get("leg_width", 0.028) * scale, "140f12", None)
        legs.append((leg_obj, leg_ink, leg_w))
        shoe = _flat_part(f"{name}_{side}_shoe", 240 * 0.00088 * scale, 160 * 0.00088 * scale,
                          drawn(f"{prefix}_shoe"))
        shoes.append(shoe)

    props = {
        "left": _make_prop(f"{name}_lprop", place.get("item_left"), textures, None),
        "right": _make_prop(f"{name}_rprop", place.get("item_right"), textures, None),
    }

    marks = {label: c.empty(f"{name}.{label}") for label in ("head", "hips", "foot", "left_hand", "right_hand", "neck")}

    def _world_pt(val):
        if isinstance(val, str):
            obj = bpy.data.objects.get(val)
            if obj is not None:
                bpy.context.view_layer.update()
                return obj.matrix_world.translation.copy()
            return Vector((0, 0, 0))
        return Vector(val)

    def shape_hand(obj, pose, flip):
        ax, ay = HAND_ANCHOR.get(pose, (50, 160))
        unit = HAND_PIXEL * scale
        for v, (uu, vv) in zip(obj.data.vertices, ((0, 320), (320, 320), (320, 0), (0, 0))):
            v.co = ((uu - ax) * unit, 0.0, (ay - vv) * unit * flip)
        obj.data.materials[0] = drawn(f"{prefix}_hand_{pose}")
        obj.data.update()
        return (ax - 52) * unit

    def resolve_hand(spec, mirror, pos_world, turn_mat, hips_z, crouch_drop):
        to = spec.get("to", "@rest")
        off = Vector(spec.get("offset", (0.0, 0.0, 0.0)))
        if isinstance(to, str) and to.startswith("@"):
            px, pz = PRESETS.get(to, (0.28, 0.72))
            z_adj = pz * scale - crouch_drop * (0.65 if pz < 1.0 else 0.92)
            return pos_world + turn_mat @ Vector((px * mirror * scale, -0.10 * scale, z_adj)) + off
        return _world_pt(to) + off

    def hand_at(keys, t, mirror, pos_world, turn_mat, hips_z, crouch_drop):
        if isinstance(keys, dict):
            keys = [[0.0, keys]]
        before = after = keys[0]
        for k in keys:
            after = k
            if k[0] > t:
                break
            before = k
        (t0, a), (t1, b) = before, after
        u = c.ease(min(1.0, max(0.0, (t - t0) / (t1 - t0)))) if t1 > t0 else 0.0
        target = resolve_hand(a, mirror, pos_world, turn_mat, hips_z, crouch_drop).lerp(
            resolve_hand(b, mirror, pos_world, turn_mat, hips_z, crouch_drop), u)
        return target, (b if u > 0.5 else a)

    def animate(view):
        t, camera = view["t"], view["camera"]
        hidden = bool(place.get("hidden", False))

        raw_pos = c.track(place.get("at", [0.0, 0.0, 0.0]), t)
        pos = _world_pt(raw_pos) if isinstance(raw_pos, str) else Vector(raw_pos)

        toward = camera - pos
        yaw_cam = math.atan2(toward.x, -toward.y)
        facing = c.track(place.get("facing", "front"), t)
        default_turn = {"front": 0.0, "left": -42.0, "right": 42.0, "back": 180.0}.get(facing, 0.0)
        turn_deg = float(c.track(place.get("turn", default_turn), t))
        yaw = yaw_cam + math.radians(turn_deg)
        turn_mat = Matrix.Rotation(yaw, 3, "Z")

        slump = float(c.track(place.get("slump", 0.0), t))
        crouch = float(c.track(place.get("crouch", 0.0), t))
        kneel = float(c.track(place.get("kneel", 0.0), t))
        walk = float(c.track(place.get("walk", 0.0), t))
        step = t * 6.4

        root.location = pos
        root.rotation_euler = (0.0, math.radians(78.0) * slump, yaw)

        # Spine, crouch, lean & breathing
        breath = math.sin(t * 4.4)
        lean = float(c.track(place.get("lean", 0.0), t)) + crouch * 0.22
        bob = float(c.track(place.get("bob", 0.0), t)) + 0.006 * breath + (abs(math.sin(step)) * 0.018 * min(1.0, walk))
        tilt = float(c.track(place.get("tilt", 0.0), t)) + 0.014 * math.sin(t * 2.8 + 0.7)

        hips_h = (0.72 - 0.30 * crouch - 0.32 * kneel) * scale + bob * 0.45
        hips_local = Vector((0.0, 0.0, hips_h))
        eff_lean = lean + crouch * 0.28
        up = Vector((math.sin(eff_lean), 0.0, math.cos(eff_lean)))

        torso_rise = (0.14 if long_hem else 0.24) * scale + (0.04 * crouch * scale)
        torso.location = hips_local + up * torso_rise
        torso.rotation_euler = (0.0, eff_lean, 0.0)
        torso.scale = (1.0, 1.0, max(0.74, 1.0 - 0.20 * crouch))
        torso.hide_render = hidden

        neck_local = hips_local + up * (0.56 * scale * max(0.78, 1.0 - 0.16 * crouch))
        head_center_local = neck_local + Vector((math.sin(eff_lean + tilt) * 0.05, -0.025 * scale, 0.142 * scale + bob * 0.35))
        head.location = head_center_local
        head.rotation_euler = (0.0, tilt, 0.0)
        head.hide_render = hidden

        # Expression & mouth updates
        raw_face = view.get("face") or "neutral_closed"
        expr_raw, mouth = raw_face.rsplit("_", 1)
        cue = None
        for start_c, wanted in place.get("cues", []):
            if t >= start_c - 1e-6:
                cue = wanted
        if cue and expr_raw != "blink":
            expr_raw = cue
        expr = EXPRESSION_ALIASES.get(expr_raw, "neutral")

        back_mode = (facing == "back" or abs(((turn_deg + 180) % 360) - 180) > 105)
        if back_mode:
            head.data.materials[0] = drawn(f"{prefix}_head{role_tag}_back")
        else:
            tex_facing = facing if facing in ("front", "left", "right") else "front"
            head.data.materials[0] = drawn(f"{prefix}_head{role_tag}_{tex_facing}_{expr}_{mouth}")

        # Swap torso outfit dynamically (back-facing seam coat when turned away, front coat otherwise)
        cur_outfit = c.track(place.get("outfit", outfit), t)
        if cur_outfit in cfg["outfits"]:
            torso.data.materials[0] = drawn(f"{prefix}_torso_{cur_outfit}{'_back' if back_mode else ''}")

        def world_of(local_v):
            return pos + root.rotation_euler.to_matrix() @ local_v

        view_axes = bpy.context.scene.camera.rotation_euler.to_matrix()
        right, above, ahead = view_axes.col[0].copy(), view_axes.col[1].copy(), -view_axes.col[2]
        own = max(0.35, (world_of(Vector((0, 0, 1.0))) - camera).dot(ahead))
        layer = own - FRONT

        def depth_of(pt):
            return max(0.2, (pt - camera).dot(ahead))

        def at_depth(pt, depth):
            return camera + (pt - camera) * (depth / depth_of(pt))

        def bezier(p0, p1, p2, p3, n=32):
            return [p0 * (1 - i / n) ** 3 + p1 * 3 * (i / n) * (1 - i / n) ** 2
                    + p2 * 3 * (i / n) ** 2 * (1 - i / n) + p3 * (i / n) ** 3 for i in range(n + 1)]

        def paint(fill_obj, ink_obj, path, width, depth, taper_shoulder=False):
            sz = depth / own
            n_p = max(1, len(path) - 1)
            radii = [width * sz * (1.0 - 0.14 * i / n_p) for i in range(len(path))]
            c.ribbon(fill_obj, path, radii, right, above)
            behind = [at_depth(p, depth + 0.004) for p in path]
            if taper_shoulder:
                # Taper ink border cleanly to 0 at shoulder socket so sleeve merges seamlessly into coat edge
                ink_r = [r + INK_EDGE * sz * min(1.0, i / 4.0) for i, r in enumerate(radii)]
            else:
                ink_r = [r + INK_EDGE * sz for r in radii]
            c.ribbon(ink_obj, behind, ink_r, right, above)
            fill_obj.hide_render = hidden
            ink_obj.hide_render = hidden

        hands_cfg = place.get("hands", {})
        crouch_drop = (0.30 * crouch + 0.32 * kneel) * scale
        hips_w = world_of(hips_local)
        hand_worlds = {}

        for arm, side in zip(arms, ("left", "right")):
            mirror = -1 if side == "left" else 1
            target, spec_ = hand_at(hands_cfg.get(side, {"to": "@rest"}), t, mirror, pos, turn_mat, hips_h, crouch_drop)
            if slump > 0.05:
                target = world_of(hips_local + Vector((0.20 * mirror * scale, -0.06, 0.0))) - Vector((0.0, 0.0, 0.42 * min(1.0, slump) * scale))
            pose = spec_.get("pose") or PRESET_POSE.get(spec_.get("to"), "grip")
            shoulder_raw = world_of(hips_local + up * (0.45 * scale * max(0.78, 1.0 - 0.16 * crouch))
                                    + Vector((0.098 * mirror * scale, 0.0, 0.0)))
            shoulder = at_depth(shoulder_raw, layer + 0.012)
            touch_raw = target
            if pose in ("point", "open", "cup") and not spec_.get("exact"):
                arm_span = touch_raw - shoulder_raw
                max_reach = 0.52 * scale
                if arm_span.length > max_reach:
                    touch_raw = shoulder_raw + arm_span.normalized() * max_reach
            touch = at_depth(touch_raw, layer)
            sz = layer / depth_of(touch_raw)
            arm_scale = layer / own
            out, rise = spec_.get("elbow", (0.07, -0.12))[:2]
            elbow = at_depth(shoulder.lerp(touch, 0.5) + (right * out * mirror + above * rise) * arm_scale, layer + 0.012)
            forearm = touch - elbow
            if forearm.length < 0.02:
                forearm = touch - shoulder
            ang = spec_.get("angle")
            ang = math.atan2(forearm.dot(above), forearm.dot(right)) if ang is None else math.radians(ang)
            along = right * math.cos(ang) + above * math.sin(ang)
            across = -right * math.sin(ang) + above * math.cos(ang)
            flip = 1 if across.z - 0.35 * mirror * across.dot(right) >= 0 else -1
            wrist_back = shape_hand(arm["hand"], pose, flip)
            wrist = touch - along * wrist_back * sz
            arm["hand"].matrix_world = (Matrix.Translation(touch)
                                        @ Matrix((along, ahead, across)).transposed().to_4x4()
                                        @ Matrix.Scale(sz / scale, 4))
            arm["hand"].hide_render = hidden
            hand_worlds[side] = touch

            end = at_depth(wrist, layer + 0.012)
            end_join = end + along * (0.014 * arm_scale)
            path = bezier(shoulder, elbow, at_depth(end - along * 0.09 * arm_scale, layer + 0.012), end_join)
            paint(arm["sleeve"], arm["sleeve_ink"], path, arm["sleeve_w"], layer + 0.012, taper_shoulder=True)

            # Attach handheld prop centered cleanly inside curled palm fingers (`grip_pt`)
            p_info = props[side]
            if p_info is not None:
                p_kind, p_card, p_sub, p_pt = p_info
                p_card.hide_render = hidden
                grip_pt = touch + along * (0.050 * sz)
                p_rot = 0.0
                if p_kind == "lantern":
                    p_pos = grip_pt - above * (0.106 * scale) + ahead * 0.004
                    p_rot = math.radians(8.0 * math.sin(t * 3.2))
                    if p_pt:
                        p_pt.energy = 34.0 * (0.9 + 0.12 * math.sin(t * 10.0))
                elif p_kind == "watch":
                    p_pos = grip_pt - above * (0.054 * scale) + ahead * 0.004
                    if p_sub is not None:
                        p_sub.rotation_euler = (0, -t * 1.4, 0)
                elif p_kind == "pickaxe":
                    swing = math.sin(t * 5.2) * float(c.track(place.get("swing", 1.0), t))
                    p_rot = ang + math.radians(-85.0 + 32.0 * swing)
                    al_tmp = right * math.cos(p_rot) + above * math.sin(p_rot)
                    ac_tmp = -right * math.sin(p_rot) + above * math.cos(p_rot)
                    p_pos = grip_pt + ac_tmp * (0.045 * scale) + ahead * 0.004
                else:
                    p_pos = grip_pt + above * (0.04 * scale) + ahead * 0.004
                al_p = right * math.cos(p_rot) + above * math.sin(p_rot)
                ac_p = -right * math.sin(p_rot) + above * math.cos(p_rot)
                p_card.matrix_world = (Matrix.Translation(p_pos)
                                     @ Matrix((al_p, ahead, ac_p)).transposed().to_4x4())

        # Legs & grounded boots/shoes cleanly behind coat plane (with wide crouched bent knees!)
        lift = [max(0.0, math.sin(step + k * math.pi)) * min(1.0, walk) * 0.055 * scale for k in (0, 1)]
        stride = [math.sin(step + k * math.pi) * min(1.0, walk) * 0.11 * scale for k in (0, 1)]
        for i, mirror in enumerate((-1, 1)):
            top_l = hips_local + Vector((0.082 * mirror * scale, 0.055, 0.02))
            foot_x = (0.095 + 0.065 * crouch) * mirror * scale
            foot_z = FEET_BASE * scale + lift[i] + (0.08 * kneel if i == 1 else 0.0)
            foot_w = world_of(Vector((foot_x, 0.055 + stride[i], foot_z)))
            knee_x = (0.02 + 0.15 * crouch) * mirror * scale
            knee_w = world_of(top_l).lerp(foot_w, 0.45) + turn_mat @ Vector(
                (knee_x, -0.06 * (crouch + kneel), 0.04 * crouch * scale))
            if slump > 0.4:
                # Carried / limp body: dangle knees & boots downward instead of sticking rigidly sideways
                drop_s = min(1.1, slump)
                knee_w = knee_w - Vector((0.0, 0.0, 0.24 * drop_s * scale))
                foot_w = world_of(top_l) + Vector((0.14 * mirror * scale, 0.0, -0.58 * drop_s * scale))
            torso_here = depth_of(world_of(Vector((top_l.x, 0.0, top_l.z))))
            depth_k = depth_of(knee_w)
            if not back_mode:
                depth_k = max(own + 0.025, torso_here + 0.035, depth_k)
            leg_path = [at_depth(p, depth_k) for p in bezier(world_of(top_l), knee_w, knee_w, foot_w, 16)]
            paint(legs[i][0], legs[i][1], leg_path, legs[i][2], depth_k)
            shoes[i].location = at_depth(foot_w, min(depth_k, own) - 0.020) + Vector((0.0, 0.0, 0.014 * scale))
            shoes[i].rotation_euler = (0.0, math.radians(-82.0), yaw) if slump > 0.4 else (0.0, 0.0, yaw)
            shoes[i].scale = (mirror, 1.0, 1.0)
            shoes[i].hide_render = hidden

        shadow.hide_render = hidden or slump > 0.3

        # Publish empties in world coords for safety_hood `follow` and Smoke/Door interactions!
        head_w = world_of(head_center_local)
        # Eye-mouth midpoint is ~0.033m below head card center; add +0.045m so safety_hood (-0.045m) centers on face!
        marks["head"].location = head_w + Vector((0.0, 0.0, 0.012 * scale))
        marks["hips"].location = hips_w
        marks["foot"].location = pos
        marks["neck"].location = world_of(neck_local)
        marks["left_hand"].location = hand_worlds["left"]
        marks["right_hand"].location = hand_worlds["right"]

        if hidden or facing == "back" or slump > 0.5 or abs(((turn_deg + 180) % 360) - 180) > 100:
            return None

        (x0, x1), (z0, z1) = cfg.get("face_box", DEFAULT_FACE_BOX)
        face_turn = FACING_SHIFT.get(facing, 0)
        head_tilt_m = Matrix.Rotation(tilt, 3, "Y")
        return [
            world_of(head_center_local + head_tilt_m @ Vector(((x + face_turn) * HEAD_PIXEL * scale, 0.0, z * HEAD_PIXEL * scale)))
            for x in (x0, x1) for z in (z0, z1)
        ]

    return animate
