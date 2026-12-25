#!/bin/bash
# hold.sh <slug> <file in send/> <NN> <US Eastern date>: copy the finished reel to clips/ and queue it for 10 AM IST the next day, on hold
set -e; cd /home/claude/reel-autopilot; git pull -q --rebase --autostash; cp /home/claude/stories/$1/send/$2 clips/story-$3-$1.mp4
python3 - "$@" <<'P'
import json,sys,os
s,f,n,d=sys.argv[1:5]; q=json.load(open(f'/home/claude/stories/{s}/queue.json')); o=f'queue/{d}-3.json'; assert not os.path.exists(o),o+' is taken'
q.update(topic=q['topic'] or f'Story {int(n)}: {s}',file=f'clips/story-{n}-{s}.mp4',date=d,hold=True,slot=23.5); json.dump(q,open(o,'w'),indent=1,ensure_ascii=False); print(q['caption'])
P
npm test 2>&1 | tail -1; mkdir -p stories/kit; cp /home/claude/stories/kit/*.* stories/kit/; git add clips/story-$3-$1.mp4 queue stories/kit; git -c user.name="NOIR3107" -c user.email="NOIR3107@users.noreply.github.com" commit -qm "$1 reel, on hold until Neel says OK"; git push -q; git status -sb | head -1
