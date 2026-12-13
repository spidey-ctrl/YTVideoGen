"""Asset: the craftsman, a drawn puppet whose cards turn to the camera and whose limbs are 2D ink strokes."""

import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import common as c

EXPRESSIONS = ["focused_squint", "effort_grit", "blink", "surprised_wide", "proud_grin"]


def _bezier(p0, elbow, p1, count=14):
    ctrl = elbow * 2 - (p0 + p1) * 0.5
    return [p0 * (1 - u) ** 2 + ctrl * 2 * u * (1 - u) + p1 * u * u
            for u in (i / count for i in range(count + 1))]


def build(textures, position):
    position = Vector(position)
    ink = c.flat_material("ink", "161214")
    palm = c.flat_material("hand_pad", "edc89e")
    heads = {(facing, e): c.image_material(f"head_{facing}_{e}", textures / f"head_{facing}_{e}.png",
                                          flat=True)
             for facing in ("side", "front")
             for e in (name + mouth for name in EXPRESSIONS for mouth in ("", "_closed", "_open"))}
    root = c.empty("craftsman", position)
    torso = c.card("torso", 0.42, 0.56, c.image_material("torso", textures / "torso.png", flat=True), root)
    head = c.card("head", 0.58, 0.58, heads[("side", "focused_squint")], root)

    def limb(name):
        obj = c.mesh_object(name, [], [], ink)
        obj.visible_shadow = False
        return obj

    arm_near, arm_far = limb("arm_near"), limb("arm_far")
    leg_back, leg_front = limb("leg_back"), limb("leg_front")
    shoe_back, shoe_front = limb("shoe_back"), limb("shoe_front")

    def hand(name):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=12, radius=0.028)
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(ink)
        obj = c.link(bpy.data.objects.new(name, mesh))

        pbm = bmesh.new()
        bmesh.ops.create_uvsphere(pbm, u_segments=16, v_segments=10, radius=0.017)
        bmesh.ops.scale(pbm, vec=Vector((1.0, 0.45, 1.0)), verts=pbm.verts)
        pmesh = bpy.data.meshes.new(name + "_pad")
        pbm.to_mesh(pmesh)
        pbm.free()
        pmesh.materials.append(palm)
        pad = c.link(bpy.data.objects.new(name + "_pad", pmesh), obj)
        pad.location = (0.0, -0.024, 0.0)
        obj.visible_shadow = pad.visible_shadow = False
        return obj

    hand_near, hand_far = hand("hand_near"), hand("hand_far")
    shadow_mat = c.image_material("contact_shadow", textures / "shadow.png", flat=True)
    shadow_mat.surface_render_method = "BLENDED"
    shadow = c.card("contact_shadow", 0.72, 0.38, shadow_mat, root, (0.0, 0.0, 0.03))
    shadow.rotation_euler = (math.pi / 2, 0, 0)
    torso.visible_shadow = head.visible_shadow = shadow.visible_shadow = False

    arms = [arm_near, arm_far, hand_near, hand_far, *hand_near.children, *hand_far.children]
    body = [torso, head, leg_back, leg_front, shoe_back, shoe_front, shadow]

    def animate(camera, facing, expression, hands, lean, bob, tilt, gesture=None, weights=(0.0, 0.0),
                lift=0.0, hands_only=False, visible=True):
        """Pose the sleeveless craftsman in camera-facing 2.5D space.

        hands holds (knob, grip) world positions:
          index 0 (near/left arm)  -> knob (stationary rear brace pommel / forehead wipe)
          index 1 (far/right arm)  -> grip (orbiting crank handle / right cheer fist)
        """
        toward = camera - position
        yaw = math.atan2(toward.x, -toward.y)
        turn = Matrix.Rotation(yaw, 3, "Z")
        root.rotation_euler = (0, 0, yaw)

        cam_axes = bpy.context.scene.camera.rotation_euler.to_matrix()
        right = cam_axes.col[0].normalized()
        above = cam_axes.col[1].normalized()

        hips = Vector((0, 0, 0.52 + bob * 0.5 + lift))
        up = Vector((math.sin(lean), 0, math.cos(lean)))
        torso.location = hips + up * 0.23
        torso.rotation_euler = (0, lean, 0)
        neck = hips + up * 0.47
        head.location = neck + Vector((0.04 + lean * 0.12, -0.03, 0.21 + bob * 0.5))
        head.rotation_euler = (0, tilt, 0)
        head.data.materials[0] = heads[(facing, expression)]
        shadow.scale = (max(0.55, 1.0 - 1.6 * lift),) * 3
        for part in arms:
            part.hide_render = part.hide_viewport = not visible
        for part in body:
            part.hide_render = part.hide_viewport = not visible or hands_only

        def world(local):
            return position + turn @ local

        def depth(local_y):
            return turn @ Vector((0, local_y, 0))

        low = max(0.0, min(1.0, (Vector(hands[0]).z - Vector(hands[1]).z) / 0.14))
        # Shoulders adapt smoothly between 3/4 side view, brow wipe, and front cheer without ever crossing.
        if facing == "front":
            arm_specs = (
                (arm_near, hand_near, -0.145, -0.035, -0.15, 0.34, 0.04 if low > 0.3 else -0.04),
                (arm_far, hand_far, 0.145, -0.035, 0.15, 0.34, -0.05),
            )
        else:
            wipe_shift = weights[0] * -0.05 if gesture else 0.0
            near_sag = -0.026 * (1.0 - low) + 0.062 * low
            far_sag = -0.038 * (1.0 - low) - 0.068 * low
            arm_specs = (
                (arm_near, hand_near, -0.042 + wipe_shift, -0.048, -0.095, 0.288 + 0.048 * low, near_sag),
                (arm_far, hand_far, 0.135, 0.052, 0.18, 0.305 - 0.055 * low, far_sag),
            )

        for index, (arm, obj, sx, sy, apart, rise, sag) in enumerate(arm_specs):
            weight = weights[index]
            shoulder = world(hips + up * rise + Vector((sx, sy, 0)))
            target = Vector(hands[index])
            elbow_y = -0.045 if index == 0 else 0.035
            elbow = shoulder.lerp(target, 0.48) + depth(elbow_y) + Vector((0, 0, sag))

            if gesture and weight:
                gx, gz = gesture[index]
                posed = world(Vector((gx, -0.075, gz + lift)))
                bent = shoulder.lerp(posed, 0.45) + turn @ Vector((apart, -0.065, -0.03))
                target = target.lerp(posed, weight)
                elbow = elbow.lerp(bent, weight)

            path = _bezier(shoulder, elbow, target, count=12)
            radius = 0.0175 if index == 0 else 0.0165
            c.ribbon(arm, path, [radius] * len(path), right, above)
            # Nudge hand slightly forward on handle so fist grips clearly without clipping or floating behind.
            obj.location = target + depth(-0.008 if index == 0 else -0.008)
            obj.rotation_euler = (0.0, 0.0, yaw)

        leg_specs = (
            (leg_back, shoe_back, 0.08, 0.15, 0.055),
            (leg_front, shoe_front, -0.08, -0.15, 0.045),
        ) if facing == "side" else (
            (leg_back, shoe_back, 0.085, 0.115, 0.04),
            (leg_front, shoe_front, -0.085, -0.115, -0.04),
        )
        for leg, shoe, side, foot_x, toe_dx in leg_specs:
            top = hips + Vector((side, 0.01, 0.03))
            foot = Vector((foot_x, 0.0, 0.02 + lift))
            knee = top.lerp(foot, 0.52) + Vector((0.065 if facing == "side" else side * 0.15, -0.01,
                                                   0.01 + bob * 0.25 + lift * 0.25))
            lpath = _bezier(world(top), world(knee), world(foot), count=10)
            c.ribbon(leg, lpath, [0.0205] * len(lpath), right, above)
            heel = world(foot + Vector((-toe_dx * 0.2, 0.0, 0.0)))
            toe = world(foot + Vector((toe_dx, 0.0, 0.0)))
            c.ribbon(shoe, [heel, toe], [0.018, 0.016], right, above)

        bpy.context.view_layer.update()

    return animate
