#!/bin/bash
# go.sh <slug> [width]: ship the reel and start its cloud render
set -e; S=$1; W=${2:-1080}; bash /home/claude/stories/kit/ship.sh $S 2>&1 | grep -E "unknown|M$" || true
cd /home/claude/reel-autopilot; git pull -q --rebase --autostash; git add stories; git -c user.name="NOIR3107" -c user.email="NOIR3107@users.noreply.github.com" commit -qm "$S reel: scenes, sound, timing"; git push -q
F=$(python3 -c "import json;print(sum(s['frames'] for s in json.load(open('stories/$S/tl.json'))))")
gh api -X POST repos/NOIR3107/reel-autopilot/actions/workflows/blender.yml/dispatches -f ref=main -f "inputs[dir]=stories/$S" -f "inputs[script]=shots.py" -f "inputs[start]=0" -f "inputs[frames]=$F" -f "inputs[samples]=16" -f "inputs[width]=$W"; echo "$S $F frames sent"; git status -sb | head -1
