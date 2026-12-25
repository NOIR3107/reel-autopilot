#!/bin/bash
# verify.sh <mp4> <hook_test json> <name>: score, freezes, words
ffprobe -v error -show_entries stream=codec_name,nb_frames,duration -of csv=p=0 $1 | tr '\n' ' '; ls -la $1 | awk '{print $5/1048576" MB"}'; ffmpeg -hide_banner -i $1 -vf "scale=180:-1,freezedetect=n=0.0005:d=0.2" -an -f null - 2>&1 | grep -oE "freeze_(start|duration): [0-9.]+"; python3 /home/claude/reel-autopilot/tools/hook.py $1 --judge "$2" | head -3; ffmpeg -v error -y -i $1 -ac 1 -ar 16000 /tmp/$3.wav; cd /home/claude/ng; python3 - $3 <<'P' 2>&1 | grep -vi warn
import sys; n=sys.argv[1]; sys.argv=['x']; sys.path.insert(0,'/home/claude/ng')
from cut import *
y,_=librosa.load(f'/tmp/{n}.wav',sr=16000)
for a in range(0,int(len(y)/16000),13): print('  ',hear(y[a*16000:(a+13)*16000])[0])
P
