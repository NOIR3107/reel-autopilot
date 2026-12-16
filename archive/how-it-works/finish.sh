#!/bin/bash
# finish.sh <project dir> <out name>: mux silent.mp4 + mix.wav, then check sync, transcript, loudness and frames
set -e
D=$1; N=$2; cd "$D"
ffmpeg -v error -y -i silent.mp4 -i mix.wav -map 0:v -map 1:a -vf scale=1080:1920:flags=lanczos -c:v libx264 -crf 21 -pix_fmt yuv420p \
  -af "loudnorm=I=-14:TP=-1.5" -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$N.mp4"
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$N.mp4"); echo "duration $dur"
ffmpeg -i "$N.mp4" -af volumedetect -f null - 2>&1 | grep -o "mean_volume: .*"
rm -rf chk && mkdir -p chk/al/audio && ffmpeg -v error -y -i "$N.mp4" -vn -ac 1 -ar 16000 chk/al/audio/vo.wav && cp script.json chk/al/
PY=/root/claude-animation-skills/kit/.venv/bin/python
(cd chk/al && $PY /root/.claude/skills/stick-figure/engine/tools/align.py audio/vo.wav 2>&1 | grep -i matched || true)
python3 - "$D" <<'EOF'
import json, sys
a = json.load(open('chk/al/audio/words_new.json')); b = json.load(open('audio/words_new.json'))
d = [abs(x['s'] - y['s']) for x, y in zip(a, b)]
print(f"sync: {len(a)}/{len(b)} words, mean drift {sum(d)/len(d):.3f}s, max {max(d):.2f}s")
EOF
$PY /tmp/un/asr.py chk/al/audio/vo.wav 2>/dev/null | grep -v "^ \|resampler\|sample_rate\|^$\|offline-stream" || true
python3 - "$N.mp4" "$dur" <<'EOF'
import subprocess, sys, cv2, numpy as np
f, dur = sys.argv[1], float(sys.argv[2])
ts = [dur * (i + 0.5) / 16 for i in range(16)]
ims = []
for t in ts:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', f, '-frames:v', '1', '-vf', 'scale=180:320', 'chk/x.jpg'])
    ims.append(cv2.imread('chk/x.jpg'))
cv2.imwrite('chk/sheet.jpg', np.vstack([np.hstack(ims[:8]), np.hstack(ims[8:])]))
EOF
echo sheet: $D/chk/sheet.jpg
