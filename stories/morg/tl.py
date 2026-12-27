"""Timing from the recorded voice: tl.json (shots), place.json (where each line starts), caps.json, v/ (the lines)."""
import json,os,re,shutil
P=json.load(open('/home/claude/voices/morg1/picks.json')); os.makedirs('v',exist_ok=True); w=lambda i,k: P[str(i)]['words'][k][1]; s=lambda i:P[str(i)]['sec']
def fix(p): # a number written with a dash is one written word but two spoken ones
    W=p['words']; txt=p['text'].split(); k=0
    while k<len(txt) and len(W)>len(txt): W[k:k+1+txt[k].count('-')]=[W[k]]; k+=1
[fix(p) for p in P.values()]
# id, [(line, start)], tail after the last line, cues from the start of the shot
SH=[('eat',[(0,.12)],.12,lambda a:[a[0]+w(0,9)]),('yours',[(1,.12)],.5,lambda a:[a[1]+w(1,3)]),('run',[(2,.06)],.22,lambda a:[]),('stand',[(3,.12)],.45,lambda a:[a[3]+w(3,2),a[3]+w(3,5)]),
('laugh',[(4,.1),(5,1.36)],.3,lambda a:[a[5],a[5]+w(5,1)]),('rise',[(6,.12),(7,1.38)],.25,lambda a:[a[7],a[7]+w(7,4)]),('charge',[(8,.15)],.75,lambda a:[a[8]+w(8,6),a[8]+w(8,9)]),('climb',[(9,.1)],.95,lambda a:[a[9]+w(9,4),a[9]+w(9,10)]),
('smile',[(10,.25)],.55,lambda a:[a[10]+w(10,4)]),('swing',[(11,.4)],.5,lambda a:[a[11]+w(11,1),a[11]+w(11,5)]),('kneel',[(12,.3),(13,2.35)],.45,lambda a:[a[13],a[13]+w(13,4)]),('fire',[(14,.22)],.55,lambda a:[a[14]+w(14,1)+.1,a[14]+w(14,6)]),
('fall',[(15,.22)],.85,lambda a:[a[15]+w(15,1)+.1,a[15]+w(15,4)]),('follow',[(16,.15)],.7,lambda a:[a[16]+w(16,1),a[16]+w(16,5)])]
import soundfile as sf,numpy as np
def env(i,at,n): # how wide a mouth should be, picture by picture
    y,sr=sf.read(f'/home/claude/voices/morg1/{i}.wav'); y=y if y.ndim==1 else y.mean(1); k=[np.sqrt((y[max(0,int((f/30-at-.02)*sr)):max(1,int((f/30-at+.045)*sr))]**2).mean()) if 0<=f/30-at<len(y)/sr else 0. for f in range(n)]; k=np.array(k); return [round(float(v),2) for v in np.clip(k/np.percentile(k[k>0],88),0,1)]
T=[];PL=[];C=[];f0=0
for id,L,tail,cue in SH:
    a=dict(L); n=max(a[i]+s(i) for i in a)+tail; n=round(n*30); q=cue(a)
    T.append(dict(id=id,frames=n,cue=[round(x,3) for x in q],start=f0,**({'env':env(5,a[5],n)} if id=='laugh' else {'env':env(13,a[13],n)} if id=='kneel' else {})))
    for i,t in L:
        at=f0/30+t; PL.append(dict(line=str(i),at=round(at,3))); shutil.copy(f'/home/claude/voices/morg1/{i}.wav',f'v/{i}.wav'); W=P[str(i)]['words']; txt=P[str(i)]['text'].split(); assert len(txt)==len(W),(i,txt,W); g=[]
        ends=[k for k,x in enumerate(txt) if re.search(r'[.!?]$',x)]; a0=0
        for e in ends: # one sentence at a time, cut into even pieces of at most 22 letters
            q=txt[a0:e+1]; m=-(-len(' '.join(q))//22); cut_=[a0]; L_=len(' '.join(q))/m; c=0
            for k,x in enumerate(q):
                if k and len(cut_)<m and c+len(x)/2>=L_*len(cut_): cut_.append(a0+k)
                c+=len(x)+1
            cut_.append(e+1)
            for u,v in zip(cut_,cut_[1:]): C.append([round(at+W[u][1]-.03,2),round(at+(W[v][1] if v<len(W) else s(i)+.15),2),' '.join(txt[u:v])])
            a0=e+1
    f0+=n
C=[[a,min(b,C[i+1][0]) if i+1<len(C) else b,t] for i,(a,b,t) in enumerate(C)]
json.dump(T,open('tl.json','w')); json.dump(PL,open('place.json','w')); json.dump(C,open('caps.json','w')); print(f0,'frames',round(f0/30,1),'s'); [print(x) for x in T]; print([c[2] for c in C])
