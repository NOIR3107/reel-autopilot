"""Picks one take per line: right words, clear, lively, and sounding like the same person as the speaker's other lines. python pick2.py <episode no>"""
import sys,json,os; EPN=sys.argv[1]; FIX=dict((a.split('=')[0],int(a.split('=')[1])) for a in sys.argv[2:] if '=' in a); ONLY_=[a.split('=')[0] for a in sys.argv[2:]]; src=open('/home/claude/reel-autopilot/voices/choose.py').read(); sys.argv=['x',f'knight{EPN}']; exec(src[:src.index("for l in json.load")])
import numpy as np
V=f'/home/claude/reel-autopilot/voice/knight{EPN}/'; LS=json.load(open(f'/home/claude/reel-autopilot/voice/knight{EPN}.json')); ONLY=ONLY_ or None; OUT=f'/home/claude/voices/knight{EPN}/'; REFS={'rf':['rf1'],'n':['n10','n11'],'ra':['ra0','ra1']}
def sig(y):
    f,v,_=librosa.pyin(y,fmin=60,fmax=420,sr=24000,frame_length=2048); m=librosa.feature.mfcc(y=y,sr=24000,n_mfcc=20)[1:,:]; e=librosa.feature.rms(y=y)[0]; n=min(m.shape[1],len(e)); k=e[:n]>.2*e.max(); return np.log2(np.nanmedian(f)/100)*60 if np.isfinite(np.nanmedian(f)) else 0,m[:,:n][:,k].mean(1)
C={}
for l in LS:
    k=l['key'].split('__')[1]; T=[]
    if ONLY and k not in ONLY: continue
    for q in range(l['takes']):
        p=f"{V}{l['key']}_{q}.wav"
        if not os.path.exists(p): continue
        y,_=librosa.load(p,sr=24000)
        if k[:2]=='px': T.append((0,y,[],'',1.,float(np.abs(y).max()),0,(0,np.zeros(19)))); continue
        y=tighten(y,24000,.30); h,W=hear(librosa.resample(y,orig_sr=24000,target_sr=16000)); ok=difflib.SequenceMatcher(None,''.join(norm(l['text'])),''.join(norm(h))).ratio(); T.append((q,y,W,h,ok,float(mos(y,24000)[1]),life(y,24000)[0],sig(y)))
    C[k]=T
who=lambda k:k.rstrip('0123456789'); P={}
for w in dict.fromkeys(who(k) for k in C):
    ks=[k for k in C if who(k)==w]; R=[]
    for r in REFS.get(w,[]):
        p=f'/home/claude/voices/knight1/{r}.wav'; os.path.exists(p) and R.append(sig(librosa.load(p,sr=24000)[0]))
    if not R: R=[t[7] for k in ks for t in C[k] if t[4]>.9]
    c=(np.median([r[0] for r in R]),np.median([r[1] for r in R],axis=0)) if R else (0,np.zeros(19))
    for k in ks:
        NW=len(next(l['text'] for l in LS if l['key'].endswith('__'+k)).split()); [ONLY and print('  ',k,t[0],'%.2fs ok %.2f clear %.2f life %.1f pitch %.0f timbre %.0f'%(len(t[1])/24000,t[4],t[5],t[6],t[7][0],np.linalg.norm(t[7][1]-c[1]))) for t in C[k]]; b=max(C[k],key=lambda t:-4*max(0,len(t[1])/24000-.36*NW-.35)--70*(1-t[4])+t[5]*6+min(t[6],18)*.35-np.linalg.norm(t[7][1]-c[1])*.12-abs(t[7][0]-c[0])*.10); b=next((t for t in C[k] if t[0]==FIX.get(k,-1)),b); q,y,W,h,ok,cl,lf,sg=b; sf.write(OUT+k+'.wav',y,24000); tx=next(l['text'] for l in LS if l['key'].endswith('__'+k)); P[k]=dict(text=tx,sec=round(len(y)/24000,3),words=W,flag=''); print(k,'take',q,'%.2fs ok %.2f clear %.2f life %.1f timbre %.0f'%(len(y)/24000,ok,cl,lf,np.linalg.norm(sg[1]-c[1])),h,flush=True)
Q=json.load(open(OUT+'picks.json')) if ONLY and os.path.exists(OUT+'picks.json') else {}; Q.update(P); json.dump(Q,open(OUT+'picks.json','w'),indent=0)
