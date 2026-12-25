"""choose.py <slug>: best acted take per line that fits its slot -> /home/claude/voices/<slug>/{key}.wav + picks.json (text, sec, words)"""
import sys,json,os
slug=sys.argv[1]; sys.argv=['x','','']; sys.path.insert(0,'/home/claude/stories/kit')
from audit import *
J=os.environ.get('ACTED','acted'); V=f'/home/claude/reel-autopilot/voice/{J}/'; O=f'/home/claude/voices/{slug}/'; os.makedirs(O,exist_ok=True); P={}
for l in json.load(open(f'/home/claude/reel-autopilot/voice/{J}.json')):
    s,k=l['key'].split('__')
    if s!=slug or (os.environ.get('ONLY') and k not in os.environ['ONLY'].split(',')): continue
    best=None
    for q in range(l['takes']):
        f=f"{V}{l['key']}_{q}.wav"
        if not os.path.exists(f): continue
        y0,_=librosa.load(f,sr=24000)
        for gap in(.42,.26,.15): # shorten pauses only as far as the scene needs
            y=tighten(y0,24000,gap)
            if len(y)/24000<=l['room']-.03: break
        sec=len(y)/24000; h,W=hear(librosa.resample(y,orig_sr=24000,target_sr=16000)); ok=difflib.SequenceMatcher(None,''.join(norm(l['text'])),''.join(norm(h))).ratio(); m=float(mos(y,24000)[1]); p,d=life(y,24000)
        fits=sec<=l['room']; sc=m*6+min(p,18)*.3+min(d,10)*.25-60*(1-ok)-25*max(0,sec-l["room"]-.05)-9*max(0,2.95-m)-(4 if len(W)!=len(l['text'].split()) else 0)
        if best is None or sc>best[0]: best=(sc,q,sec,ok,m,p,h,W,y,fits)
    if best is None: print('MISSING',k); continue
    sc,q,sec,ok,m,p,h,W,y,fits=best; flag=' '.join(x for x,c in(('LONG',not fits),('WORDS',ok<.93),('COUNT',len(W)!=len(l['text'].split())),('UNCLEAR',m<2.85),('FLAT',p<5)) if c)
    print(f"{k:11s} take {q} ok {ok:.2f} clear {m:.2f} pitch {p:4.1f} {sec:.2f}/{l['room']:.2f} {flag} | {h}",flush=True); sf.write(O+k+'.wav',y,24000); P[k]=dict(text=l['text'],sec=round(sec,3),words=W,flag=flag)
Q=json.load(open(O+'picks.json')) if os.environ.get('ONLY') else {}
json.dump({**Q,**P},open(O+'picks.json','w'),indent=0)
