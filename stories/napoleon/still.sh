cd /home/claude/stories/napoleon
for x in "wall 27" "wall 102" "coat 182"; do set -- $x; SHOT=$1 flock /tmp/render.lock /home/claude/bl/bin/python shots.py 1080 20 k1 $2-$(($2+1)) 2>&1 | grep -E "Error|FRAME"; done; echo STILLSDONE
