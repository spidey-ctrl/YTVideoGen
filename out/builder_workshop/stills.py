"""Several stills of several Shots, one Blender run per Shot. usage: stills.py <scale> <out> shot=at,at,at ..."""
import json, shutil, sys, tempfile, time
from pathlib import Path
import soundfile
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from studio.render import run_blender_script
from studio.short import SHOT_SCRIPT, Failed, Run, read_json

scale, dest = float(sys.argv[1]), Path(sys.argv[2])
short = Path(__file__).resolve().parent / "story_01"
out = Path(__file__).resolve().parent / "run"
run = Run(short, out, scale)
sound = soundfile.info(out / "voiceover.wav")
run.seconds = sound.frames / sound.samplerate
planned = {shot["id"]: (shot, frames) for shot, _, frames in run.shot_frames(read_json(out / "words.json"))}
dest.mkdir(parents=True, exist_ok=True)
for arg in sys.argv[3:]:
    shot_id, ats = arg.split("=")
    shot, frames = planned[shot_id]
    indices = sorted({round(min(1.0, max(0.0, float(a))) * (len(frames) - 1)) for a in ats.split(',')})
    job = {**run.job(shot, frames), "only": indices}
    began = time.time()
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        (folder / "job.json").write_text(json.dumps(job), encoding="utf-8")
        _, code = run_blender_script(SHOT_SCRIPT, ["--job", str(folder / "job.json"), "--textures", str(run.textures())],
                                     log_path=dest / "render.log")
        if (folder / 'faces.json').is_file():
            shutil.copy(folder / 'faces.json', dest / f'{shot_id}_faces.json')
        for index in indices:
            frame = folder / f"frame_{index + 1:04d}.png"
            if code == 0 and frame.is_file():
                shutil.copy(frame, dest / f"{shot_id}_{index + 1:04d}.png")
                print("ok", shot_id, index + 1, f"{time.time() - began:.0f}s total", flush=True)
            else:
                print("FAIL", shot_id, index + 1, "see", dest / "render.log", flush=True)
