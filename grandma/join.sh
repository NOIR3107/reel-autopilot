# join.sh <ep>: fetch both rendered pieces, join, add sound -> out/Normal-Grandma-Ep<N>.mp4
cd /home/claude/ng; e=$1; mkdir -p pc out; for p in 0 1; do git -C /root/reel-autopilot fetch -q --depth 1 origin grandma-render-$e-$p && git -C /root/reel-autopilot show FETCH_HEAD:ep$e-$p.mp4 > pc/ep$e-$p.mp4 || exit 1; done
printf "file 'ep$e-0.mp4'\nfile 'ep$e-1.mp4'\n" > pc/l$e.txt; ffmpeg -v error -y -f concat -safe 0 -i pc/l$e.txt -i mix$e.m4a -map 0:v -map 1:a -c copy -movflags +faststart out/ep$e.mp4
python3 - <<PY
import json,subprocess
t=json.load(open('tl$e.json')); n=sum(s['frames'] for s in t['shots']); o=subprocess.run(['ffprobe','-v','error','-count_packets','-show_entries','stream=codec_type,nb_read_packets,duration,width,height','-of','json','out/ep$e.mp4'],capture_output=True,text=True).stdout
import json as j; print($e,'want',n,'frames', [(s['codec_type'],s.get('width'),s.get('height'),s['nb_read_packets'],s['duration']) for s in j.loads(o)['streams']])
PY
ls -la out/ep$e.mp4 | awk '{print $5/1e6 " MB"}'
