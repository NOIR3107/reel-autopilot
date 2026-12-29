"""Scene lengths and cues follow the voice (python3 tl.py): reads /home/claude/voices/dates1, writes tl.json, place.json, caps.json, v/."""
import json,os,shutil; import numpy as np
D='/home/claude/voices/dates1/'; OK=os.path.exists(D+'picks.json'); RAW=json.load(open(D+'picks.json')) if OK else {}; F={int(k.split('__')[-1]):v for k,v in RAW.items()}
G=[3.4,1.4,2.8,3.2,3.8,3.2,2.4,2.8,1.1,2.2,4.3,2.2,2.,3.5,2.2,4.5,1.6,1.7]
s=lambda i:F[i]['sec'] if OK else G[i]
def w(i,k): return F[i]['words'][k][1] if OK else G[i]*min(k/7,.95)
T=[];PL=[]
def shot(id,sec,lines=(),cue=()): PL.extend((i,sum(x['frames'] for x in T)/30+a) for i,a in lines); T.append(dict(id=id,frames=int(round(sec*30)),cue=[round(float(c),3) for c in cue]))
a=.35+s(0)+.1; shot('hook',a+s(16)+.15,[(0,.35),(16,a)],[a+.05])
a=.12+s(1)+.75; shot('wall',a+w(2,3)+1.0,[(1,.12),(2,a)],[a+w(2,0),a+w(2,1),a+w(2,2),a+w(2,3)+.12])
shot('punch',.1+s(3)+1.0,[(3,.1)],[.1+w(3,2)+.25])
a=.1+w(4,2); shot('coffee',max(.1+s(4)+.6,.1+w(4,5)+1.7),[(4,.1)],[.1+w(4,1)+.1,a+.55,.1+w(4,5)])
shot('scissors',max(.1+s(5)+.7,.1+w(5,5)+1.4),[(5,.1)],[.1+w(5,1)+.35,.1+w(5,5)+.3])
shot('fan',.1+s(6)+.75,[(6,.1)],[.1+w(6,2)+.1])
a=.15+s(7)+.75; b=a+s(8)+.35; shot('leap',b+s(17)+.2,[(7,.15),(8,a),(17,b)],[.15+s(7)-.05,b])
shot('twelve',.1+s(9)+.75,[(9,.1)],[.1+s(9)+.05])
shot('three',.1+s(10)+.2,[(10,.1)],[.1+w(10,2),.1+w(10,4),.1+w(10,6)])
shot('stapler',.1+s(11)+.35,[(11,.1)],[.1+w(11,1)+.12])
shot('trips',max(.1+s(12)+.4,3.05),[(12,.1)],[.1+w(12,2)+.12,.1+w(12,2)+1.05])
shot('wins',.1+s(13)+.35,[(13,.1)],[.1+w(13,2)+.22])
a=.1+s(14)+.15; shot('vote',a+s(15)+.7,[(14,.1),(15,a)],[a+.3])
f=0
for x in T: x['start']=f; f+=x['frames']
if OK:
    import soundfile as sf; os.makedirs('v',exist_ok=True); [shutil.copy(D+f'{k}.wav',f'v/{k}.wav') for k in F]
    def env(k,at,x):
        y,sr=sf.read(D+f'{k}.wav'); y=y if y.ndim==1 else y.mean(1); a0=x['start']/30-at; e=np.array([np.sqrt((y[max(0,int((a0+q/30-.02)*sr)):max(1,int((a0+q/30+.045)*sr))]**2).mean()) if 0<=a0+q/30<len(y)/sr else 0. for q in range(x['frames'])]); return [round(float(z),2) for z in np.clip(e/np.percentile(e[e>0],88),0,1)]
    P=dict(PL); [x.update(env=env(k,P[k],x)) for x in T for k in(16,17) if x['id']=={16:'hook',17:'leap'}[k]]
    json.dump([dict(line=k,at=round(t,3)) for k,t in PL],open('place.json','w'))
json.dump(T,open('tl.json','w')); print([(x['id'],x['frames'],x['cue']) for x in T]); print(f,f/30)
