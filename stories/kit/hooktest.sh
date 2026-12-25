#!/bin/bash
# hooktest.sh <slug> <new draft folder>: draft the first 5.2 s at 10 pictures a second with sound, then score it
cd /home/claude/stories/$1; STEP=3 flock /tmp/render.lock timeout 560 /home/claude/bl/bin/python shots.py 216 4 $2 0-159 2>&1 | grep -E "Error" | grep -v CUEW
ffmpeg -v error -y -framerate 10 -pattern_type glob -i "$2/*.jpg" -i full.wav -t 5.3 -r 30 -c:v libx264 -crf 14 -pix_fmt yuv420p -c:a aac $2.mp4
python3 /home/claude/reel-autopilot/tools/hook.py $2.mp4 --judge "$(python3 -c "import json;print(json.dumps(json.load(open('queue.json'))['hook_test']))")"
