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
    parser.add_argument("--resume", action="store_true")
    return parser.parse_args(sys.argv[sys.argv.index("--") + 1:])


def expression_at(shot, frame):
    if "expression_keyframes" in shot:
        passed = [k["expr"] for k in shot["expression_keyframes"] if k["frame"] <= frame]
        return passed[-1] if passed else shot["expression_keyframes"][0]["expr"]
    start, end = shot.get("blink_frames", [0, -1])
    if start <= frame <= end:
        return "blink"
    beat = (frame - shot["frame_start"]) % 40
    other = {"focused_squint": "effort_grit", "effort_grit": "focused_squint"}
    return other.get(shot["expression"], shot["expression"]) if 26 <= beat < 36 else shot["expression"]


def drilling_at(shot, frame, work_frac=None):
    """(hole number, depth, pull) sliding smoothly between holes without discrete jumps."""
    plan = shot["holes"]
    index = max(i for i, key in enumerate(plan) if key["from"] <= frame)
    key = plan[index]
    since = frame - key["from"]
    if index and since < 7:
        before = plan[index - 1]["spot"]
        u = (since + 1) / 8
        return before + (key["spot"] - before) * ease(u), 0.0, math.sin(math.pi * u)
    until = plan[index + 1]["from"] if index + 1 < len(plan) else shot["frame_end"]
    start = key.get("depth", 0.0)
    span = max(1, until - key["from"] - 4)
    prog = work_frac if work_frac is not None else min(1.0, since / span)
    return key["spot"], start + (1.0 - start) * min(1.0, max(0.0, prog)), 0.0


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
        # Precompute active cranking progress per frame so brow wipes & breakthroughs freeze bit depth.
        wipe = shot.get("wipe_frames")
        stop = shot.get("breakthrough_frame")
        total_work = max(1, sum(
            1 for f in range(shot["frame_start"], shot["frame_end"] + 1)
            if shot["drill_cranking"]
            and not (stop and f >= stop)
            and not (wipe and wipe[0] <= f <= wipe[1])
        ))
        done_work = 0
        for frame in range(shot["frame_start"], shot["frame_end"] + 1):
            t = (frame - 1) / fps
            wiping = ramp(frame, wipe[0], 6) - ramp(frame, wipe[1] - 6, 6) if wipe else 0.0
            working = shot["drill_cranking"] and not (stop and frame >= stop) and wiping == 0.0
            if working:
                angle += math.tau * CRANK_TURNS_PER_SECOND / fps
                done_work += 1
            if wanted is not None and frame not in wanted:
                continue
            frame_path = args.frames / f"frame_{frame:04d}.png"
            if args.resume and wanted is None and frame_path.exists() and frame_path.stat().st_size > 0:
                continue

            p = (frame - shot["frame_start"]) / (shot["frame_end"] - shot["frame_start"])
            position = aim(camera, shot, p)

            # Freeze bit penetration during brow wipe or after breakthrough.
            work_frac = done_work / total_work if (wipe or stop) else None
            spot, depth, pull = drilling_at(shot, frame, work_frac)
            burst = (frame - stop) / fps if stop and frame >= stop else None
            grip, knob = drill_animate(t, angle, working, spot, depth, burst, position, pull=pull)
            expression = expression_at(shot, frame)
            show = {"visible": not shot.get("hide_character", False),
                    "hands_only": shot.get("hands_only", False)}
            if burst is None:
                effort = math.sin(angle)
                # Wiping the brow raises the near/left (knob) arm cleanly out-left to temple.
                man_animate(position, "side", expression, (knob, grip),
                            lean=0.2 + 0.06 * effort - 0.16 * wiping,
                            bob=0.025 * math.cos(angle),
                            tilt=0.06 * effort - 0.12 * wiping,
                            gesture=[(-0.07, 1.24 + 0.015 * math.sin(frame * 1.1)), (0.0, 0.9)],
                            weights=(wiping, 0.0), **show)
            else:
                # Breakthrough: recoil in surprise keeping clean side grip first, then open front to cheer.
                letting_go = ramp(frame, stop + 3, 7)
                proud = ramp(frame, shot["cheer_frame"], 8)
                jolt = math.sin(min(1.0, (burst + 0.08) / 0.45) * math.pi)
                beat = max(0, frame - shot["cheer_frame"] - 3) / fps * math.pi * 2.4
                swing = math.sin(beat) * proud
                raised = ((-0.33, 1.07), (0.33, 1.07))
                cheering = ((-0.34, 1.10 + 0.16 * swing), (0.34, 1.10 - 0.16 * swing))
                gesture = [(a + (x - a) * proud, b + (y - b) * proud)
                           for (a, b), (x, y) in zip(raised, cheering)]
                face_dir = "front" if letting_go >= 0.45 else "side"
                man_animate(position, face_dir, expression, (knob, grip),
                            lean=0.18 * (1 - letting_go) - 0.14 * jolt + 0.08 * swing,
                            bob=0.10 * jolt,
                            tilt=-0.11 * swing + 0.03 * math.sin(burst * 7.0),
                            gesture=gesture, weights=(letting_go, letting_go),
                            lift=0.11 * abs(swing), **show)
            set_animate(t)

            scene.render.filepath = str(frame_path)
            bpy.ops.render.render(write_still=True)


main()
