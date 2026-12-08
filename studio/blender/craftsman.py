"""Asset: the craftsman, a drawn puppet whose cards turn to the camera and whose limbs are tubes."""

import math

import bpy
from mathutils import Matrix, Vector

import common as c

EXPRESSIONS = ["focused_squint", "effort_grit", "blink", "surprised_wide", "proud_grin"]


def build(textures, position):
    position = Vector(position)
    ink = c.flat_material("ink", "161214")
    glove = c.flat_material("glove", "fdf6ee")
    heads = {(facing, e): c.image_material(f"head_{facing}_{e}", textures / f"head_{facing}_{e}.png",
                                          flat=True)
             for facing in ("side", "front")
             for e in (name + mouth for name in EXPRESSIONS for mouth in ("", "_closed", "_open"))}
    root = c.empty("craftsman", position)
    torso = c.card("torso", 0.42, 0.56, c.image_material("torso", textures / "torso.png", flat=True), root)
    head = c.card("head", 0.58, 0.58, heads[("side", "focused_squint")], root)

    def limb(name, radius):
        return c.tube(name, [(0, 0, 0)] * (7 if name.startswith("arm") else 3), radius, ink)

    back_arm, front_arm = limb("arm_back", 0.016), limb("arm_front", 0.019)
    back_leg, front_leg = limb("leg_back", 0.021), limb("leg_front", 0.021)

    def hand(name):
        obj = c.cylinder(name, 0.045, 0.05, (0, 0, 0), ink, segments=24)
        c.cylinder(name + "_fill", 0.032, 0.054, (0, 0, 0), glove, obj, segments=24)
        return obj

    back_hand, front_hand = hand("hand_back"), hand("hand_front")
    cloth = c.flat_material("sleeve_cloth", "1c7c7a")
    sleeves = [(c.tube(f"sleeve_ink{i}", [(0, 0, 0)] * 3, 0.036, ink),
                c.tube(f"sleeve{i}", [(0, 0, 0)] * 3, 0.027, cloth)) for i in range(2)]
    shadow_mat = c.image_material("contact_shadow", textures / "shadow.png", flat=True)
    shadow_mat.surface_render_method = "BLENDED"
    shadow = c.card("contact_shadow", 0.75, 0.42, shadow_mat, root, (0.0, 0.0, 0.085))
    shadow.rotation_euler = (math.pi / 2, 0, 0)
    arms = [back_arm, front_arm, back_hand, front_hand, *back_hand.children, *front_hand.children]
    body = [torso, head, back_leg, front_leg, shadow, *(part for pair in sleeves for part in pair)]

    def animate(camera, facing, expression, hands, lean, bob, tilt, gesture=None, weights=(0.0, 0.0),
                lift=0.0, hands_only=False, visible=True):
        """lean tips the body toward screen right, in radians; bob lifts the body; lift is a jump.

        gesture holds (x, z) targets for the two hands in the puppet's own plane; weights blend each
        arm from its world target in hands (0) to the gesture (1). hands_only shows just the arms.
        """
        toward = camera - position
        yaw = math.atan2(toward.x, -toward.y)
        turn = Matrix.Rotation(yaw, 3, "Z")
        root.rotation_euler = (0, 0, yaw)

        hips = Vector((0, 0, 0.52 + bob * 0.5 + lift))
        up = Vector((math.sin(lean), 0, math.cos(lean)))
        torso.location = hips + up * 0.23
        torso.rotation_euler = (0, lean, 0)
        neck = hips + up * 0.47
        head.location = neck + Vector((0.04 + lean * 0.12, -0.03, 0.21 + bob * 0.5))
        head.rotation_euler = (0, tilt, 0)
        head.data.materials[0] = heads[(facing, expression)]
        shadow.scale = (1.0 - 1.6 * lift,) * 3
        for part in arms:
            part.hide_render = part.hide_viewport = not visible
        for part in body:
            part.hide_render = part.hide_viewport = not visible or hands_only

        def world(local):
            return position + turn @ local

        def depth(local_y):
            return turn @ Vector((0, local_y, 0))

        for index, (arm, obj, side, y, apart) in enumerate(((back_arm, back_hand, 0.1, 0.05, 0.14),
                                                            (front_arm, front_hand, -0.1, -0.045, -0.14))):
            weight = weights[index]
            shoulder = world(hips + up * 0.36 + Vector((side + (apart - side) * weight, y, 0)))
            target = hands[index] + depth(-0.03)
            elbow = shoulder.lerp(target, 0.45) + depth(-0.06) + Vector((0, 0, -0.14))
            if gesture and weight:
                gx, gz = gesture[index]
                posed = world(Vector((gx, -0.09, gz + lift)))
                bent = shoulder.lerp(posed, 0.5) + turn @ Vector((apart * 0.9, -0.03, -0.07))
                target, elbow = target.lerp(posed, weight), elbow.lerp(bent, weight)
            control = elbow * 2 - (shoulder + target) * 0.5
            curve = [shoulder * (1 - u) ** 2 + control * 2 * u * (1 - u) + target * u * u
                     for u in (i / 6 for i in range(7))]
            c.set_tube(arm, curve)
            outline, fill = sleeves[index]
            c.set_tube(outline, [point + depth(0.01) for point in curve[:3]])
            c.set_tube(fill, [point + depth(-0.012) for point in curve[:3]])
            obj.location = target
            obj.rotation_euler = (math.pi / 2, 0, yaw)

        for leg, side, foot_x in ((back_leg, 0.08, 0.17), (front_leg, -0.08, -0.17)):
            top = hips + Vector((side, 0.01, 0.03))
            foot = Vector((foot_x, 0.0, 0.02 + lift))
            knee = top.lerp(foot, 0.5) + Vector((0.07, 0, 0.01 + bob * 0.2))
            c.set_tube(leg, [world(top), world(knee), world(foot)])
        bpy.context.view_layer.update()

    return animate
