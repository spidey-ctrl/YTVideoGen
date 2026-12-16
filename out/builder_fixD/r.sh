cd "c:/Users/Pavan/Documents/anti meth/YTVideoGen"
python out/builder_fixD/fix.py || exit 1
s=$1; shift
for a in "$@"; do rm -f out/builder_fixD/run/stills/${s}_*; .venv/Scripts/python -m studio.still out/builder_fixD/story_01 $s --at $a --out out/builder_fixD/run --scale ${SC:-0.5} | tail -1; f=$(ls out/builder_fixD/run/stills/${s}_*.png|head -1); cp "$f" out/builder_fixD/${s}_$a.png; done
