"""Scene lengths and cues follow the voice (python3 tl.py): reads /home/claude/voices/colour1, writes tl.json, place.json, caps.json, v/."""
import json,os,shutil; import numpy as np
D='/home/claude/voices/colour1/'; OK=os.path.exists(D+'picks.json'); RAW=json.load(open(D+'picks.json')) if OK else {}; F={int(k.split('__')[-1]):v for k,v in RAW.items()}
G=[1.8,2.8,3.2,1.2,1.5,1.7,1.9,2.5,1.1,2.,2.4,2.,3.7,2.8,2.4,1.6,1.1]
s=lambda i:F[i]['sec'] if OK else G[i]
def w(i,k): return F[i]['words'][k][1] if OK else G[i]*k/6
T=[];PL=[]
def shot(id,sec,lines=(),cue=()): PL.extend((i,sum(x['frames'] for x in T)/30+a) for i,a in lines); T.append(dict(id=id,frames=int(round(sec*30)),cue=[round(float(c),3) for c in cue]))
a1=.42+s(0)+.12; shot('hook',a1+s(1)+.25,[(0,.42),(1,a1)],[.42+w(0,4)+.36,a1+w(1,4)+.36,a1+w(1,6)+.42])
shot('meet',.1+s(2)+.22,[(2,.1)],[.1+w(2,4)])
shot('red',max(1.35,.08+s(3)+.15),[(3,.08)]); shot('blue',max(1.8,.05+s(4)+.4),[(4,.05)],[.05+w(4,1)]); shot('green',max(2.,.05+s(5)+.4),[(5,.05)],[.05+w(5,1)+.3])
c=.05+w(6,2); shot('purple',max(c+1.1,.05+s(6)+.35),[(6,.05)],[.4,c,c+.45]); b=.05+w(7,3); shot('yellow',max(b+1.2,.05+s(7)+.35),[(7,.05)],[.05+w(7,1),b+.35])
p=.1+s(8)+.12; shot('pink',p+max(s(9)+.3,w(9,2)+1.4),[(8,.1),(9,p)],[p+.05,p+w(9,2)+.12])
e=.1+s(10)+.15; c2=e+s(15)+.35; shot('brown',c2+1.75,[(10,.1),(15,e)],[e+.02,e+w(15,2),c2])
g=.45; shot('gone',g+s(11)+.35,[(11,g)],[g+w(11,3)]); n=.1+s(12)+.12; shot('next',n+s(16)+.3,[(12,.1),(16,n)],[n])
v=.08+s(13)+.12; shot('vote',v+s(14)+.7,[(13,.08),(14,v)],[.08+w(13,2)+.3,v+w(14,5)])
f=0
for x in T: x['start']=f; f+=x['frames']
if OK:
    import soundfile as sf; os.makedirs('v',exist_ok=True); [shutil.copy(D+f'{k}.wav',f'v/{k}.wav') for k in F]
    def env(k,at,x):
        y,sr=sf.read(D+f'{k}.wav'); y=y if y.ndim==1 else y.mean(1); a0=x['start']/30-at; e=np.array([np.sqrt((y[max(0,int((a0+q/30-.02)*sr)):max(1,int((a0+q/30+.045)*sr))]**2).mean()) if 0<=a0+q/30<len(y)/sr else 0. for q in range(x['frames'])]); return [round(float(z),2) for z in np.clip(e/np.percentile(e[e>0],88),0,1)]
    P=dict(PL); [x.update(env=env(k,P[k],x)) for x in T for k in(15,16) if x['id']=={15:'brown',16:'next'}[k]]
    json.dump([dict(line=k,at=round(t,3)) for k,t in PL],open('place.json','w'))
json.dump(T,open('tl.json','w')); print([(x['id'],x['frames'],x['cue']) for x in T]); print(f,f/30)
