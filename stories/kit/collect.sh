#!/bin/bash
# collect.sh <slug>: fetch the rendered pieces into stories/<slug>/f and count them
cd /home/claude/reel-autopilot; D=/home/claude/stories/$1; mkdir -p $D/f $D/send
for p in $(seq 0 19); do git fetch -q --depth 1 origin blender-stories-$1-shots-0-$p 2>/dev/null && git archive FETCH_HEAD | tar x -C $D/f || echo "missing piece $p"; done
echo "$1 $(ls $D/f/*.jpg | wc -l) of $(python3 -c "import json;print(sum(s['frames'] for s in json.load(open('$D/tl.json'))))")"
