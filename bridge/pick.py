"""Best take of every bridge line -> v/<who>NN.wav + lines.json (seconds, words). Speed is never changed."""
import sys,os,json,difflib
os.chdir('/home/claude/ng'); sys.path.insert(0,'/home/claude/ng')
from cut import *
OUT='/home/claude/bridge/v'; os.makedirs(OUT,exist_ok=True); O={}
def med(y): f,v,_=librosa.pyin(librosa.resample(y,orig_sr=24000,target_sr=16000),fmin=60,fmax=400,sr=16000); f=f[v]; return float(np.median(f)) if len(f) else 100.
V='/home/claude/reel-autopilot/voice/'; ref,_=librosa.load(V+'lift-us/line_08.wav',sr=24000); R0=med(ref)
for who,n in(('narrator',13),('bruno',2),('mayor',1)):
    T=json.load(open(f'{V}bridge-{who}.json')); C=[]
    for j,t in enumerate(T):
        y,_=librosa.load(f'{V}bridge-{who}/line_{j:02d}.wav',sr=24000); y=tighten(y,24000,.22); h,W=hear(librosa.resample(y,orig_sr=24000,target_sr=16000)); C.append(dict(i=j%n,j=j,ok=difflib.SequenceMatcher(None,''.join(norm(t)),''.join(norm(h))).ratio(),mos=mos(y,24000)[1],hz=med(y),sec=len(y)/24000,rate=len(t.split())/(len(y)/24000),heard=h,W=W,y=y))
    rate=np.median([c['rate'] for c in C])
    for i in range(n):
        c=max([c for c in C if c['i']==i],key=lambda c:c['ok']*40+c['mos']*6-(abs(np.log2(c['hz']/R0))*8 if who=='narrator' else 9*(c['hz']<100))-abs(np.log2(c['rate']/rate))*3); sf.write(f'{OUT}/{who}{i:02d}.wav',c['y'],24000); O[f'{who}{i}']=dict(text=T[i],sec=round(c['sec'],2),words=c['W']); print(who,i,c['j'],f"ok {c['ok']:.2f} mos {c['mos']:.2f} hz {c['hz']:.0f} (ref {R0:.0f}) {c['sec']:.2f}s {c['rate']:.1f} w/s |",c['heard'],flush=True)
json.dump(O,open('/home/claude/bridge/lines.json','w'),indent=0); print('total',sum(o['sec'] for o in O.values()))
