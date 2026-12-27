#!/bin/bash
# collect.sh <slug> [start]: fetch the rendered pieces of the run that began at frame <start> into stories/<slug>/f and count them
# (in a repo of its own: fetching with --depth inside the main clone cuts its history off)
D=/home/claude/stories/$1; mkdir -p $D/f $D/send /home/claude/frames; cd /home/claude/frames; [ -d .git ] || { git init -q; git remote add origin "$(git -C /home/claude/reel-autopilot remote get-url origin)"; }
for p in $(seq 0 19); do git fetch -q --depth 1 origin blender-stories-$1-shots-${2:-0}-$p 2>/dev/null && git archive FETCH_HEAD | tar x -C $D/f || echo "missing piece $p"; done
echo "$1 $(ls $D/f/*.jpg | wc -l) of $(python3 -c "import json;print(sum(s['frames'] for s in json.load(open('$D/tl.json'))))")"
