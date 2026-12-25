#!/bin/bash
# check.sh <slug> <file in send/>: size, freezes, hook score, words heard, sheet with captions at /tmp/<slug>.jpg
cd /home/claude/stories/$1; F=send/$2; ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 $F; ls -la $F | awk '{print $5/1048576" MB"}'
ffmpeg -hide_banner -i $F -vf "scale=180:-1,freezedetect=n=0.0005:d=0.2" -an -f null - 2>&1 | grep -oE "freeze_(start|duration): [0-9.]+"
python3 /home/claude/reel-autopilot/tools/hook.py $F --judge "$(python3 -c "import json;print(json.dumps(json.load(open('queue.json'))['hook_test']))")"
ffmpeg -v error -y -i $F -ac 1 -ar 16000 /tmp/$1.wav; python3 - $1 $F <<'P' 2>&1 | grep -vi warn | tail -6
import sys,json,cv2,numpy as np
s,f=sys.argv[1:3]; c=cv2.VideoCapture(f);TL=json.load(open('tl.json'));W=set();a=0
for x in TL:
    W|={a+int(x['frames']*q) for q in(.15,.5,.85)}; a+=x['frames']
S=[];i=0
while True:
    ok,im=c.read()
    if not ok:break
    if i in W: im=cv2.resize(im,(236,420)); cv2.putText(im,str(i),(4,16),0,.45,(0,0,255),1); S.append(im)
    i+=1
S+=[np.zeros_like(S[0])]*(-len(S)%12); cv2.imwrite(f'/tmp/{s}.jpg',np.vstack([np.hstack(S[j:j+12]) for j in range(0,len(S),12)]))
sys.argv=['x']; sys.path.insert(0,'/home/claude/ng'); import os; os.chdir('/home/claude/ng')
from cut import *
y,_=librosa.load(f'/tmp/{s}.wav',sr=16000)
for a in range(0,int(len(y)/16000),14): print(hear(y[a*16000:(a+14)*16000])[0])
P
