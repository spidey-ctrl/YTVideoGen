"""Runs inside Blender: build the assets, then stage and render each Shot of the look test."""

import argparse
import json
import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))

import craftsman  # noqa: E402
import drill_board  # noqa: E402
import fort_courtyard  # noqa: E402
from common import aim, ease, new_scene  # noqa: E402

CRANK_TURNS_PER_SECOND = 1.7


def options():
    parser = argparse.ArgumentParser()
    parser.add_argument("--shots", type=Path, required=True)
    parser.add_argument("--textures", type=Path, required=True)
    parser.add_argument("--frames", type=Path, required=True)
    parser.add_argument("--scale", type=float, default=1.0)
    parser.add_argument("--stills")
    return parser.parse_args(sys.argv[sys.argv.index("--") + 1:])


def expression_at(shot, frame):
    if "expression_keyframes" in shot:
        passed = [k["expr"] for k in shot["expression_keyframes"] if k["frame"] <= frame]
        return passed[-1] if passed else shot["expression_keyframes"][0]["expr"]
    start, end = shot.get("blink_frames", [0, -1])
    if start <= frame <= end:
        return "blink"
    # A held face still changes at least every 1.5 s.
    beat = (frame - shot["frame_start"]) % 40
    other = {"focused_squint": "effort_grit", "effort_grit": "focused_squint"}
    return other.get(shot["expression"], shot["expression"]) if 26 <= beat < 36 else shot["expression"]


def drilling_at(shot, frame):
    """(hole number, depth) from the Shot's drilling plan, sliding between holes."""
    plan = shot["holes"]
    index = max(i for i, key in enumerate(plan) if key["from"] <= frame)
    key = plan[index]
    since = frame - key["from"]
    if index and since < 6:
        before = plan[index - 1]["spot"]
        return before + (key["spot"] - before) * ease((since + 1) / 7), 0.0
    until = plan[index + 1]["from"] if index + 1 < len(plan) else shot["frame_end"]
    start = key.get("depth", 0.0)
    return key["spot"], start + (1 - start) * min(1.0, since / max(1, until - key["from"] - 4))


def ramp(frame, start, length):
    return ease(min(1.0, max(0.0, (frame - start) / length)))


def main():
    args = options()
    plan = json.loads(args.shots.read_text(encoding="utf-8"))
    contract = plan["coordinate_contract"]
    fps = plan["fps"]

    scene, camera = new_scene(plan["resolution"], args.scale)

    set_animate = fort_courtyard.build(args.textures)
    drill_animate = drill_board.build(args.textures, contract["drill_hole_target_world"],
                                      contract["drill_axis_world"])
    man_animate = craftsman.build(args.textures, contract["craftsman_pos"])

    wanted = {int(f) for f in args.stills.split(",")} if args.stills else None
    angle = 0.0
    for shot in plan["shots"]:
        for frame in range(shot["frame_start"], shot["frame_end"] + 1):
            t = (frame - 1) / fps
            stop = shot.get("breakthrough_frame")
            wipe = shot.get("wipe_frames")
            wiping = ramp(frame, wipe[0], 6) - ramp(frame, wipe[1] - 6, 6) if wipe else 0.0
            working = shot["drill_cranking"] and not (stop and frame >= stop) and wiping == 0.0
            if working:
                angle += math.tau * CRANK_TURNS_PER_SECOND / fps
            if wanted is not None and frame not in wanted:
                continue

            p = (frame - shot["frame_start"]) / (shot["frame_end"] - shot["frame_start"])
            position = aim(camera, shot, p)

            spot, depth = drilling_at(shot, frame)
            burst = (frame - stop) / fps if stop and frame >= stop else None
            grip, knob = drill_animate(t, angle, working, spot, depth, burst, position)
            expression = expression_at(shot, frame)
            show = {"visible": not shot.get("hide_character", False),
                    "hands_only": shot.get("hands_only", False)}
            if burst is None:
                effort = math.sin(angle)
                # Wiping the brow takes the front hand off the crank.
                man_animate(position, "side", expression, (knob, grip),
                            lean=0.2 + 0.07 * effort - 0.18 * wiping, bob=0.028 * math.cos(angle),
                            tilt=0.07 * effort - 0.16 * wiping,
                            gesture=[(0.0, 0.9), (-0.02, 1.27 + 0.02 * math.sin(frame * 1.1))],
                            weights=(0.0, wiping), **show)
            else:
                # The bit breaks through: a recoil with hands up, then jumps with alternating fists.
                letting_go = ramp(frame, stop, 7)
                proud = ramp(frame, shot["cheer_frame"], 8)
                jolt = math.sin(min(1.0, burst / 0.45) * math.pi)
                beat = max(0, frame - shot["cheer_frame"] - 3) / fps * math.pi * 2.4
                swing = math.sin(beat) * proud
                raised = ((0.36, 1.08), (-0.36, 1.08))
                cheering = ((0.3, 1.16 + 0.2 * swing), (-0.3, 1.16 - 0.2 * swing))
                gesture = [(a + (x - a) * proud, b + (y - b) * proud)
                           for (a, b), (x, y) in zip(raised, cheering)]
                man_animate(position, "front", expression, (knob, grip),
                            lean=0.2 * (1 - letting_go) - 0.18 * jolt + 0.1 * swing,
                            bob=0.12 * jolt, tilt=-0.14 * swing + 0.03 * math.sin(burst * 7.0),
                            gesture=gesture, weights=(letting_go, letting_go),
                            lift=0.13 * abs(swing), **show)
            set_animate(t)

            scene.render.filepath = str(args.frames / f"frame_{frame:04d}.png")
            bpy.ops.render.render(write_still=True)


main()
