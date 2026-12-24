"""python3 /home/claude/stories/kit/pick.py <slug>: the clearest take of every line -> v/<key>.wav + lines.json. Speed is never changed."""
import sys,os,json,difflib,glob
SL=sys.argv[1]; D0=f'/home/claude/stories/{SL}/'; os.chdir('/home/claude/ng'); sys.path.insert(0,'/home/claude/ng'); sys.argv=['x']
from cut import *
SC=json.load(open(D0+'script.json')); os.makedirs(D0+'v',exist_ok=True); O={}; bad=[]
def med(y): f,v,_=librosa.pyin(librosa.resample(y,orig_sr=24000,target_sr=16000),fmin=60,fmax=500,sr=16000); f=f[v]; return float(np.median(f)) if len(f) else 100.
V='/home/claude/reel-autopilot/voice/'; R0=med(librosa.load(V+'lift-us/line_08.wav',sr=24000)[0])
for who,T in SC.items():
    P=f'{V}{SL}-{who}/'; m=len(glob.glob(P+'line_*.wav')); n=len(T); C=[]
    if not m: print('NO VOICE YET',who); continue
    for j in range(m):
        t=T[j%n]; y,_=librosa.load(f'{P}line_{j:02d}.wav',sr=24000); y=tighten(y,24000,.22); h,W=hear(librosa.resample(y,orig_sr=24000,target_sr=16000)); C.append(dict(i=j%n,j=j,ok=difflib.SequenceMatcher(None,''.join(norm(t)),''.join(norm(h))).ratio(),mos=mos(y,24000)[1],hz=med(y),sec=len(y)/24000,rate=len(t.split())/(len(y)/24000),heard=h,W=W,y=y))
    rate=np.median([c['rate'] for c in C])
    for i in range(n):
        c=max([c for c in C if c['i']==i],key=lambda c:c['ok']*40+c['mos']*6-(abs(np.log2(c['hz']/R0))*8 if who=='narrator' else 0)-abs(np.log2(c['rate']/rate))*3-10*(len(c['W'])!=len(T[i].split()))); k=f'{who}{i}'; sf.write(f'{D0}v/{k}.wav',c['y'],24000); fine=c['ok']>.85 and len(c['W'])==len(T[i].split())
        W=c['W'] if len(c['W'])==len(T[i].split()) else [[w,q*c['sec']/len(T[i].split())] for q,w in enumerate(T[i].split())]; O[k]=dict(text=T[i],sec=round(c['sec'],2),words=W); print('ok ' if fine else 'BAD',k,c['j'],f"match {c['ok']:.2f} clarity {c['mos']:.2f} hz {c['hz']:.0f} {c['sec']:.2f}s |",c['heard'],flush=True)
json.dump(O,open(D0+'lines.json','w'),indent=0)
