# usage: r.sh shot at...
cd "c:/Users/Pavan/Documents/anti meth/YTVideoGen"
python out/builder_fixC/mk.py
s=$1; shift
for a in "$@"; do .venv/Scripts/python -m studio.still out/builder_fixC/story_01 $s --at $a --out out/builder_fixC/run --scale ${SC:-0.5} | tail -2; done
