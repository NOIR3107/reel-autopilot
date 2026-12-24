"""python3 ../kit/timing.py   (in stories/<slug>): plan.py + lines.json (or guessed lengths before the voices exist) -> tl.json, place.json, caps.json"""
import json,os,re
L=json.load(open('lines.json')) if os.path.exists('lines.json') else {}; SC=json.load(open('script.json')); S=[]
for who,T in SC.items(): # script.json: {"narrator": ["line", ...], "baker": [...]}; keys are narrator0, narrator1, baker0 ...
    for i,t in enumerate(T):
        k=f'{who}{i}'; n=len(t.split())
        if k not in L or L[k]['text']!=t: L[k]=dict(text=t,sec=round(n/3.7+.15,2),words=[[w,q/3.7] for q,w in enumerate(t.split())],guess=1)
s=lambda k:L[k]['sec']; w=lambda k,i:L[k]['words'][i][1]  # seconds of a line; when its i-th word starts
def shot(id,d,lines,cue=()): S.append((id,d,lines,[round(c,3) for c in cue])) # d seconds long; lines [(start inside the shot, key)]; cue: moments the animation must hit
exec(open('plan.py').read()); T=0; tl=[]; pl=[]; cp=[]; used=[]
for id,d,ls,cue in S:
    f=round(d*30); tl.append(dict(id=id,frames=f,cue=cue,start=T))
    for q,(a,k) in enumerate(ls):
        assert a+s(k)<=(ls[q+1][0] if q+1<len(ls) else d)+.03,f'{id}: line {k} does not fit'; used.append(k); t0=T/30+a; pl.append(dict(at=round(t0,3),line=k)); W=L[k]['words']; TX=L[k]['text'].split(); assert len(TX)==len(W),(k,TX,W); cur=[]; G=[]
        for i,x in enumerate(TX):
            if cur and (len(' '.join(TX[j] for j in cur+[i]))>21 or len(cur)==4 or TX[cur[-1]][-1] in '.,!?'): G.append(cur); cur=[]
            cur.append(i)
        G.append(cur); st=[t0+W[g[0]][1] for g in G]+[t0+s(k)+.22]; cp+=[[round(st[j],3),round(st[j+1],3),' '.join(TX[i] for i in g)] for j,g in enumerate(G)]
    T+=f
assert sorted(used)==sorted(f'{a}{i}' for a,b in SC.items() for i in range(len(b))),'every line must be used exactly once: '+str(set(L)^set(used))
for a,b in zip(cp,cp[1:]): a[1]=min(a[1],b[0])
[json.dump(o,open(n,'w')) for o,n in((tl,'tl.json'),(pl,'place.json'),(cp,'caps.json'))]; print(T,'frames',round(T/30,1),'s','(some lengths are guesses)' if any(v.get('guess') for v in L.values()) else '',[(x['id'],round(x['frames']/30,2),x['cue']) for x in tl])
