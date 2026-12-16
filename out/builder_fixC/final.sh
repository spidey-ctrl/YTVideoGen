cd "c:/Users/Pavan/Documents/anti meth/YTVideoGen"
python out/builder_fixC/mk.py
for s in s03 s09 s20; do
 for pair in a:0.2 m:0.5 b:0.8; do
  n=${pair%%:*}; at=${pair##*:}
  for try in 1 2 3; do
   rm -f out/builder_fixC/run/stills/${s}_0*.png
   .venv/Scripts/python -m studio.still out/builder_fixC/story_01 $s --at $at --out out/builder_fixC/run --scale 1.0 >/dev/null 2>&1
   f=$(ls out/builder_fixC/run/stills/${s}_0*.png 2>/dev/null | head -1)
   if [ -n "$f" ]; then cp "$f" out/story_01/stills_review/recheck2/${s}_${n}.png; echo done $s $n; break; fi
  done
 done
done
echo ALLDONE
