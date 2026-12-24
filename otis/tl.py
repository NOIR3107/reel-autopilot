"""Scene timing from the picked voice lines: tl2.json (frames + cues for scene2.py) and lines2.json (when every line plays, seconds from the end of the opening)."""
import json
L={o['i']:o for o in json.load(open('rest.json'))}
S=[('pull',2.5,[],[(.1,0)]),('heavy',3.25,[1.9],[(.1,1),(1.9,2)]),('motor',1.45,[],[(.1,3)]),('strain',2.65,[],[(.05,4)]),('balance',5.,[0,2.85],[(.1,5),(2.45,6)]),('swing',3.,[],[(.1,7)]),('rails',2.4,[],[(.1,8)]),
('six',4.1,[1.35,2.3],[(.1,9),(2.,10)]),('fall',2.9,[1.1],[(.1,11)]),('spring',3.5,[.9,2.45],[(.1,12),(2.1,13)]),('snap',1.2,[.35],[(.1,14)]),('teeth',1.6,[1.16],[]),('caught',2.3,[1.1],[(.0,15)]),('safe',4.3,[],[(.15,'otis'),(2.8,16)]),('final',5.2,[],[(.3,17)])]
tl=[];ln=[];T=0
for id,d,cue,ls in S:
    f=round(d*30); tl.append(dict(id=id,frames=f,cue=cue,start=T))
    for q,(a,i) in enumerate(ls):
        s=2.45 if i=='otis' else L[i]['sec']; nx=ls[q+1][0] if q+1<len(ls) else d; assert a+s<=nx+.02 or id=='snap',(id,i,a+s,nx); ln.append(dict(at=round(T/30+a,3),i=i,sec=s))
    T+=f
json.dump(tl,open('tl2.json','w')); json.dump(ln,open('lines2.json','w')); print(T,'frames',T/30,'s + 8.73 =',T/30+8.73)
