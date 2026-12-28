"""Voice and timing of the run: tl.json (pieces with the mouth movement), place.json, v/ (python3 tl.py)."""
import json,shutil,sys; import numpy as np,soundfile as sf; sys.path.insert(0,'.'); from plan import P
D='/home/claude/voices/dodge1/'; F=json.load(open(D+'picks.json')); pl=[(0,.12),(4,7.4),(5,13.72),(6,20.72),(7,25.5),(8,27.12),(9,28.42)]
key={'R':1,'L':2,'D':3}; at=lambda k:F[str(k)]['words'][0][1]
for T,m,k,call,sw in P:
    if call: pl.append((key[m],T-(1.0 if T<7.5 else .72)-at(key[m])))
    elif sw: pl.append((key[m],T-.62-at(key[m])))
[shutil.copy(D+f'{k}.wav',f'v/{k}.wav') for k in range(10)]; json.dump([dict(line=k,at=round(t,3)) for k,t in sorted(pl,key=lambda q:q[1])],open('place.json','w'))
def env(k,at_,a,n): y,sr=sf.read(D+f'{k}.wav'); y=y if y.ndim==1 else y.mean(1); e=np.array([np.sqrt((y[max(0,int((a+f/30-at_-.02)*sr)):max(1,int((a+f/30-at_+.045)*sr))]**2).mean()) if 0<=a+f/30-at_<len(y)/sr else 0. for f in range(n)]); return [round(float(v),2) for v in np.clip(e/np.percentile(e[e>0],88),0,1)]
C=[0,7.7,14.7,20.9,25.3,28.3,30.9]; T=[]; f=0
for i,(a,b) in enumerate(zip(C,C[1:])): n=round((b-a)*30); T.append(dict(id='abcdef'[i],frames=n,cue=[],start=f,**({'env':env(8,27.12,a,n)} if i==4 else {'env':env(9,28.42,a,n)} if i==5 else {}))); f+=n
json.dump(T,open('tl.json','w')); print(f,f/30)
