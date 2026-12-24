#!/bin/bash
# draft.sh <width> <samples> <outdir> <step> <shot> ...   (inside stories/<slug>): every <step>-th frame of the shots. One render at a time on this machine, so it may wait for its turn.
W=$1 S=$2 O=$3 K=$4; shift 4; N=$(python3 -c "import json;print(sum(s['frames'] for s in json.load(open('tl.json'))))")
for s in "$@"; do SHOT=$s STEP=$K flock /tmp/render.lock timeout 400 /home/claude/bl/bin/python shots.py $W $S $O 0-$N 2>&1 | grep -E "Error|error:|File \"/home.*shots.py|FRAME" | grep -v CUEW | tail -14; done
