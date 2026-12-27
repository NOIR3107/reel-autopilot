"""Timing from the recorded voice: tl.json (shots), place.json (where each line starts), caps.json, v/ (the lines)."""
import json,os,re,shutil
P=json.load(open('/home/claude/voices/quit5/picks.json')); os.makedirs('v',exist_ok=True); w=lambda i,k: P[str(i)]['words'][k][1]; s=lambda i:P[str(i)]['sec']
# id, [(line, start)], tail after the last line, cues from the start of the shot
SH=[('wall',[(0,.15),(1,2.45)],.22,lambda a:[a[1]]),('five',[(2,.12)],.3,lambda a:[a[2]+w(2,1),a[2]+w(2,9)]),('crown',[(3,.08)],.32,lambda a:[a[3]+w(3,1)]),
('island',[(4,.1),(5,1.92)],.4,lambda a:[a[4]+w(4,5),a[5]+w(5,3)]),('boat',[(6,.12)],.35,lambda a:[a[6]+w(6,8)]),('road',[(7,.12)],.35,lambda a:[a[7]+w(7,4)]),('alone',[(8,.15)],.4,lambda a:[a[8]+w(8,3)]),
('coat',[(9,.1),(10,1.62)],.3,lambda a:[a[9]+w(9,1),a[10],a[10]+w(10,5)]),('quiet',[(11,.35)],.15,lambda a:[a[11]+w(11,2),a[11]+w(11,4)]),('vive',[(12,.04)],.22,lambda a:[a[12]+w(12,3)]),('join',[(13,.1)],.45,lambda a:[a[13]+w(13,2)]),
('king',[(14,.1)],None,lambda a:[a[14]+w(14,4),a[14]+w(14,5)]),('paris',[],None,lambda a:[]),('name',[(15,.25)],.4,lambda a:[a[15]+w(15,2)]),('one',[(16,.1)],.4,lambda a:[a[16]+w(16,5),a[16]+w(16,7)])]
T=[];PL=[];C=[];f0=0; cut=.1+w(14,8)-.08
for id,L,tail,cue in SH:
    a=dict(L); n=cut if id=='king' else .1+s(14)-cut+.35 if id=='paris' else max(a[i]+s(i) for i in a)+tail; n=round(n*30); q=cue(a) if id!='paris' else [w(14,10)+.1-cut]
    T.append(dict(id=id,frames=n,cue=[round(x,3) for x in q],start=f0))
    for i,t in L:
        at=f0/30+t; PL.append(dict(line=str(i),at=round(at,3))); shutil.copy(f'/home/claude/voices/quit5/{i}.wav',f'v/{i}.wav'); W=P[str(i)]['words']; txt=P[str(i)]['text'].split(); assert len(txt)==len(W),(i,txt,W); g=[]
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
