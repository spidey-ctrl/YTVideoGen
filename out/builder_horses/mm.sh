#!/bin/bash
# usage: mm.sh outname scale "s03:0.1 s03:0.5"   -> montage out/builder_horses/<outname>.png
cd "c:/Users/Pavan/Documents/anti meth/YTVideoGen"
.venv/Scripts/python out/builder_horses/gen.py
files=()
for item in $3; do
  s=${item%%:*}; at=${item##*:}
  f=$(.venv/Scripts/python out/builder_horses/still.py out/builder_horses/story_01 $s --at $at --out out/builder_horses/run --scale $2 2>&1 | tail -1)
  echo "$f"; files+=("$f")
done
.venv/Scripts/python out/builder_horses/montage.py out/builder_horses/$1.png "${files[@]}"
