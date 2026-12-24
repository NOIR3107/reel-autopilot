# samp.sh <width> <samples> <outdir> <step> <shot...>: a few frames of each shot
cd /home/claude/bridge; W=$1 S=$2 O=$3 K=$4; shift 4
for s in "$@"; do ab=$(python3 -c "
import json;a=0
for x in json.load(open('tl.json')):
    if x['id']=='$s': print(f\"{a+$K//4}-{a+x['frames']}\")
    a+=x['frames']"); SHOT=$s STEP=$K timeout 260 ../bl/bin/python shots.py $W $S $O $ab 2>&1 | grep -E "Error|line [0-9]+, in s_|line [0-9]+, in tick|FRAME" | tail -9 | sed 's/^/'$s' /'; done
