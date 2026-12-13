"""Studio command for ticket 01: render the look test and compare it with the Reference Video.

    python -m studio.look_test                         full render and comparison
    python -m studio.look_test --stills 1,60 --scale 0.4   quick preview frames
"""

import argparse
import json
from pathlib import Path

from studio import art
from studio.compare import build_side_by_side_video, build_still_sheet
from studio.config import CART_REFERENCE_VIDEO, FPS, OUT_DIR, REPO_ROOT, SHORTS_DIR
from studio.render import encode_frames_to_mp4, run_blender_script

SHOTS = SHORTS_DIR / "look_test" / "shots.json"
BLENDER_SCRIPT = REPO_ROOT / "studio" / "blender" / "look_test.py"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--stills", help="comma-separated frame numbers; renders only these")
    parser.add_argument("--scale", type=float, default=1.0)
    parser.add_argument("--resume", action="store_true", help="skip frames already rendered on disk")
    parser.add_argument("--out", type=Path, help="default: out/look_test, or out/look_test/preview for stills or a reduced scale")
    args = parser.parse_args()

    # A preview must never overwrite the frames or videos of a full render.
    preview = args.stills or args.scale != 1.0
    default_out = OUT_DIR / "look_test" / ("preview" if preview else "")
    out = (args.out or default_out).resolve()
    frames, textures = out / "frames", out / "textures"
    frames.mkdir(parents=True, exist_ok=True)
    if not args.stills and not args.resume:
        for stale in frames.glob("frame_*.png"):
            stale.unlink()
    art.build_all(textures)

    blender_args = ["--shots", str(SHOTS), "--textures", str(textures),
                    "--frames", str(frames), "--scale", str(args.scale)]
    if args.stills:
        blender_args += ["--stills", args.stills]
    if args.resume:
        blender_args += ["--resume"]
    elapsed, code = run_blender_script(BLENDER_SCRIPT, blender_args, log_path=out / "render.log")
    if code != 0:
        return code

    plan = json.loads(SHOTS.read_text(encoding="utf-8"))
    if args.stills:
        requested = [frames / f"frame_{int(s):04d}.png" for s in args.stills.split(",")]
        count = sum(1 for p in requested if p.exists())
        expected = len(requested)
    else:
        count = len(list(frames.glob("frame_*.png")))
        expected = plan["shots"][-1]["frame_end"]
    if count != expected:
        print(f"FAIL: expected {expected} frames, found {count}")
        return 1
    if args.stills:
        print(f"Wrote {count} stills to {frames}")
        return 0

    video = out / "look_test.mp4"
    encode_frames_to_mp4(str(frames / "frame_%04d.png"), video)
    report = {"frame_count": count, "render_seconds": round(elapsed, 1),
              "seconds_per_frame": round(elapsed / count, 2), "fps": FPS, "scale": args.scale}
    (out / "render_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    pairs = [{"label": shot["id"], "ref_time": shot["ref_match_time"],
              "ours_time": shot.get("sheet_frame", (shot["frame_start"] + shot["frame_end"]) / 2) / FPS}
             for shot in plan["shots"]]
    build_side_by_side_video(CART_REFERENCE_VIDEO, video, out / "side_by_side.mp4")
    build_still_sheet(pairs, CART_REFERENCE_VIDEO, video, out / "still_sheet.jpg", out / "pairs")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
