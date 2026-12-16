R = "C:/Users/Pavan/Documents/anti meth/YTVideoGen"
import subprocess, time, sys
for s in "s06 s07 s22 s23 s24 s25 s31 s32 s33 s34".split():
    for a in (0.15, 0.5, 0.9):
        t = time.time()
        r = subprocess.run([R + "/.venv/Scripts/python", "-m", "studio.still", "out/builder_people/story_01", s, "--at", str(a),
                            "--out", "out/builder_people/run", "--scale", "1.0"], capture_output=True, text=True, cwd=R)
        print(s, a, round(time.time() - t, 1), r.stdout.strip().splitlines()[-1:] or r.stderr[-200:], flush=True)
