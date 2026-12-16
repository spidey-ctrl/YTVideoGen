"""Runs inside Blender: render the missing frames of one Shot from its job file.

The job holds everything that changes the picture, with times counted from the start of the
Shot. Frames already on disk are kept, so an interrupted render carries on where it stopped.
"""

import argparse
import importlib
import json
import math
import os
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))

import common as c  # noqa: E402
import craftsman  # noqa: E402
import drill_board  # noqa: E402
import fort_courtyard  # noqa: E402

CRANK_TURNS_PER_SECOND = 1.7
# Eyes and mouth within the 640 px head drawing: (left, top, right, bottom), for a face looking ahead.
FACE_PIXELS = (190, 240, 460, 520)
TURN_PIXELS = {"front": 6, "side": 62}


def face_box(scene, camera, facing):
    """Where the eyes and mouth land on screen, as fractions measured from the top left."""
    head = bpy.data.objects["head"]
    left, top, right, bottom = FACE_PIXELS
    turn = TURN_PIXELS[facing]
    width = head.data.vertices[1].co.x * 2
    points = [world_to_camera_view(scene, camera, head.matrix_world @ Vector(
                  (((x + turn) / 640 - 0.5) * width, 0, (0.5 - y / 640) * width)))
              for x in (left, right) for y in (top, bottom)]
    return [round(v, 4) for v in (min(p.x for p in points), 1 - max(p.y for p in points),
                                  max(p.x for p in points), 1 - min(p.y for p in points))]


def screen_box(scene, camera, points):
    """The rectangle those world points cover on screen, as fractions from the top left."""
    seen = [world_to_camera_view(scene, camera, point) for point in points]
    return [round(v, 4) for v in (min(p.x for p in seen), 1 - max(p.y for p in seen),
                                  max(p.x for p in seen), 1 - min(p.y for p in seen))]


def render_frame(scene, folder, index):
    target = folder / f"frame_{index + 1:04d}.png"
    if not target.exists():
        # Written under another name first, so a half-written frame is never mistaken for one.
        scene.render.filepath = str(folder / "partial.png")
        bpy.ops.render.render(write_still=True)
        os.replace(scene.render.filepath, target)


def write_faces(folder, faces):
    record = json.dumps(faces)
    path = folder / "faces.json"
    if not path.exists() or path.read_text(encoding="utf-8") != record:
        part = folder / "faces.part"
        part.write_text(record, encoding="utf-8")
        os.replace(part, path)


def staged(job, textures, folder):
    """A Shot that places assets by name.

    Each asset is a module here with build(textures, place), returning animate(view). view holds
    the seconds and the share of the Shot gone by, the camera's position and, for a character, the
    face to wear. animate returns the corners of the eyes and mouth in the world, or None.
    """
    shot, fps = job["shot"], job["fps"]
    scene, camera = c.new_scene(job["resolution"], job["scale"])
    placed = [(entry, importlib.import_module(entry["asset"]).build(textures, entry)) for entry in shot["place"]]
    count = len(job["frames"])
    faces = {}
    for index, frame in enumerate(job["frames"]):
        p = index / max(1, count - 1)
        position = c.aim(camera, shot, p)
        shown = []
        for entry, animate in placed:
            corners = animate({"t": index / fps, "p": p, "camera": position,
                               "face": frame["faces"].get(entry.get("name"))})
            if corners:
                shown.append(corners)
        if "only" in job and index not in job["only"]:
            continue
        bpy.context.view_layer.update()
        boxes = [screen_box(scene, camera, corners) for corners in shown]
        if boxes:
            faces[str(index)] = boxes
        render_frame(scene, folder, index)
    write_faces(folder, faces)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--job", type=Path, required=True)
    parser.add_argument("--textures", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    job = json.loads(args.job.read_text(encoding="utf-8"))
    shot, stage, fps, folder = job["shot"], job["stage"], job["fps"], args.job.parent
    if "place" in shot:
        staged(job, args.textures, folder)
        return

    scene, camera = c.new_scene(job["resolution"], job["scale"])
    # Only the Shot's own assets are built, so it depends on nothing else.
    assets = job["assets"]
    set_animate = fort_courtyard.build(args.textures) if "fort_courtyard" in assets else None
    drill_animate = drill_board.build(args.textures, stage["drill_hole_target_world"],
                                      stage["drill_axis_world"]) if "drill_board" in assets else None
    man_animate = craftsman.build(args.textures, stage["craftsman_pos"]) if "craftsman" in assets else None
    visible = man_animate is not None and not shot.get("hide_character", False)
    hands_only = shot.get("hands_only", False)

    faces = {}
    count = len(job["frames"])
    for index, frame in enumerate(job["frames"]):
        t = index / fps
        position = c.aim(camera, shot, index / max(1, count - 1))
        working = shot["cranking"]
        angle = math.tau * CRANK_TURNS_PER_SECOND * t if working else 0.0
        depth = 0.2 + 0.8 * index / count if working else 0.2
        if drill_animate:
            grip, knob = drill_animate(t, angle, working, shot["spot"], depth, None, position)
        else:
            grip = knob = Vector(stage["drill_hole_target_world"])
        if man_animate:
            effort = math.sin(angle)
            man_animate(position, shot["facing"], frame["face"], (knob, grip), lean=0.2 + 0.07 * effort,
                        bob=0.028 * math.cos(angle), tilt=0.07 * effort,
                        visible=visible, hands_only=hands_only)
        if set_animate:
            set_animate(t)
        if visible and not hands_only:
            bpy.context.view_layer.update()
            faces[str(index)] = [face_box(scene, camera, shot["facing"])]
        if "only" not in job or index in job["only"]:
            render_frame(scene, folder, index)

    write_faces(folder, faces)


main()
