"""Pick the best take of every remaining line -> rest.json (take, seconds, words) and v/NN.wav. Speed is never changed."""
import sys,os,json,difflib
os.chdir('/home/claude/ng'); sys.path.insert(0,'/home/claude/ng')
from cut import *
T=json.load(open(D+'lift-rest.json')); T=T['lines'] if isinstance(T,dict) else T; T=[t['text'] if isinstance(t,dict) else t for t in T]; N=len(T)//3; OUT='/home/claude/otis/v'; os.makedirs(OUT,exist_ok=True); C=[]
def med(y): f,v,_=librosa.pyin(librosa.resample(y,orig_sr=24000,target_sr=16000),fmin=70,fmax=320,sr=16000); f=f[v]; return float(np.median(f))
ref,_=librosa.load(D+'lift-us/line_08.wav',sr=24000); R0=med(ref)
for i in range(N):
    for k in range(3):
        y,_=librosa.load(f'{D}lift-rest/line_{i+k*N:02d}.wav',sr=24000); y=tighten(y,24000,.22); h,W=hear(librosa.resample(y,orig_sr=24000,target_sr=16000)); a,b=norm(T[i]),norm(h)
        C.append(dict(i=i,k=k,ok=difflib.SequenceMatcher(None,''.join(a),''.join(b)).ratio(),mos=mos(y,24000)[1],hz=med(y),sec=len(y)/24000,rate=len(T[i].split())/(len(y)/24000),heard=h,W=W,y=y))
rate=np.median([c['rate'] for c in C]); O=[]
for i in range(N):
    c=max([c for c in C if c['i']==i],key=lambda c:c['ok']*40+c['mos']*6-abs(np.log2(c['hz']/R0))*8-abs(np.log2(c['rate']/rate))*3); sf.write(f'{OUT}/{i:02d}.wav',c['y'],24000); O.append(dict(i=i,text=T[i],take=c['k'],sec=round(c['sec'],2),words=c['W']))
    print(i,c['k'],f"ok {c['ok']:.2f} mos {c['mos']:.2f} hz {c['hz']:.0f} (ref {R0:.0f}) {c['sec']:.2f}s {c['rate']:.1f} w/s |",c['heard'])
json.dump(O,open('/home/claude/otis/rest.json','w'),indent=0); print('total',sum(o['sec'] for o in O))
