#!/bin/bash
# usage: many.sh "s03:0.5 s04:0.2 ..."
cd "c:/Users/Pavan/Documents/anti meth/YTVideoGen"
.venv/Scripts/python out/builder_horses/gen.py
for item in $1; do
  st=$(date +%s); s=${item%%:*}; at=${item##*:}
  .venv/Scripts/python out/builder_horses/still.py out/builder_horses/story_01 $s --at $at --out out/builder_horses/run --scale 0.5 2>&1 | tail -2; echo "$s took $(( $(date +%s) - st ))s"
done
