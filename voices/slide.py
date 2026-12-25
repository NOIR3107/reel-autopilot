"""slide(t,s,dur): start times near the wished ones t for lines of length s, without overlaps. words(): caption word times when the listener counted differently."""
def slide(t,s,dur,gap=.06,late=.35):
    n=len(t); L=[0]*n; nxt=dur-.03+gap
    for i in range(n-1,-1,-1): L[i]=min(t[i]+late,nxt-gap-s[i]); nxt=L[i]
    o=[]; end=0
    for i in range(n): a=max(end+(gap if i else 0),min(t[i],L[i])); o.append(round(a,3)); end=a+s[i]
    return o
def words(text,W,sec):
    T=text.split()
    if len(T)==len(W): return [[a,b[1]] for a,b in zip(T,W)]
    F=[]; # share the heard words' times out by letters
    for i,(w,a) in enumerate(W): e=W[i+1][1] if i+1<len(W) else sec; m=17 if w.strip('.,').isdigit() else max(1,len(w)); F+=[a+(e-a)*k/m for k in range(m)]
    tot=sum(map(len,T)); q=0; o=[]
    for w in T: o.append([w,round(F[min(len(F)-1,int(q/tot*len(F)))],3)]); q+=len(w)
    return o

def level(a,b): # same loudness for every line, so whispers stay audible
    import soundfile as sf,numpy as np
    y,sr=sf.read(a); r=np.sqrt((y[np.abs(y)>.02*np.abs(y).max()]**2).mean()); y=y*.11/r; m=np.abs(y).max(); sf.write(b,y*min(1,.97/m),sr)
