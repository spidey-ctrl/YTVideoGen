cd "c:/Users/Pavan/Documents/anti meth/YTVideoGen"
for s in s06 s07 s22 s23 s24 s25 s31 s32 s33 s34; do for a in 0.15 0.5 0.9; do
 /usr/bin/time -f "$s $a %e s" .venv/Scripts/python -m studio.still out/builder_people/story_01 $s --at $a --out out/builder_people/run --scale 1.0 2>&1 | tail -2
done; done
