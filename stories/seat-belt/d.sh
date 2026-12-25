#!/bin/bash
# d.sh <outdir> <step> <shots...>: drafts, showing errors
O=$1 K=$2; shift 2; for s in "$@"; do SHOT=$s STEP=$K flock /tmp/render.lock timeout 400 /home/claude/bl/bin/python shots.py 216 4 $O 0-3000 2>&1 | grep -E "Error|no texture|line [0-9]+|FRAME" | tail -3; done; python3 ../kit/look.py $O l.jpg 7 "$@"
