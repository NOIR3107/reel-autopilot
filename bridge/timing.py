"""lines.json (picked takes) -> tl.json (shots, frames, cues), place.json (when each line plays), caps.json (caption cards)."""
import json
B='/home/claude/bridge/'; L=json.load(open(B+'lines.json'))
if not L['bruno1']['words']: L['bruno1']=dict(text='Oh no! No, no, no! Not my bridge!',sec=2.15,words=[[w,i*.28] for i,w in enumerate('Oh no! No, no, no! Not my bridge!'.split())])  # until a clean take is recorded
s=lambda k:L[k]['sec']; w=lambda k,i:L[k]['words'][i][1]; S=[]
def shot(id,d,lines,cue=()): S.append((id,d,lines,[round(c,3) for c in cue]))
shot('hook',max(3.5,.12+s('narrator0')+.35),[(.12,'narrator0')])
shot('gold',max(2.8,.1+s('mayor0')+.45),[(.1,'mayor0')])
d=max(3.05,.05+s('narrator1')+.7); shot('jam',d,[(.05,'narrator1')],[d-.78])
a=max(.1+s('narrator2')+.2,2.05); fa=a+s('narrator3')*.6; shot('nolegs',max(fa+1.45,a+s('narrator3')+.3),[(.1,'narrator2'),(a,'narrator3')],[fa])
k=max(2.45,.1+s('narrator4')-.35); shot('wood',k+.8,[(.1,'narrator4')],[k])
shot('itself',max(2.,.15+s('narrator5')+.4),[(.15,'narrator5')])
k=max(2.3,.1+s('narrator6')-.35); shot('heavy',k+1.4,[(.1,'narrator6')],[k])
shot('more',max(2.3,.1+s('narrator7')+.3),[(.1,'narrator7')]); shot('holes',max(1.95,.05+s('narrator8')+.5),[(.05,'narrator8')],[.35,.65,.95])
e=.1+s('bruno0'); shot('cheese',e+.75,[(.1,'bruno0')],[e])
W=[x[0].lower().strip('.,') for x in L['narrator10']['words']]; b=[i for i,x in enumerate(W) if x.startswith('stop')][1]; ht=max(1.35,.1+s('narrator9')+.05); a=ht+.3; bo=max(ht+1.9,a+w('narrator10',b)); a=bo-w('narrator10',b); shot('his',max(bo+1.25,a+s('narrator10')+.15),[(.1,'narrator9'),(a,'narrator10')],[ht,bo])
go=max(1.,.1+s('narrator11')-.15); shot('hers',go+.35+s('bruno1')+.35,[(.1,'narrator11'),(go+.35,'bruno1')],[go]); shot('end',.35+s('narrator12')+.9,[(.35,'narrator12')])
T=0; tl=[]; pl=[]; cp=[]
for id,d,ls,cue in S:
    f=round(d*30); tl.append(dict(id=id,frames=f,cue=cue,start=T))
    for q,(a,k) in enumerate(ls):
        assert q+1==len(ls) or a+s(k)<ls[q+1][0]+.03,(id,k); t0=T/30+a; pl.append(dict(at=round(t0,3),line=k)); W=L[k]['words']; TX=L[k]['text'].split(); assert len(TX)==len(W),(k,TX,W); cur=[]; G=[]
        for i,x in enumerate(TX):
            if cur and (len(' '.join(TX[j] for j in cur+[i]))>21 or len(cur)==4 or TX[cur[-1]][-1] in '.,!?'): G.append(cur); cur=[]
            cur.append(i)
        G.append(cur); st=[t0+W[g[0]][1] for g in G]+[t0+s(k)+.22]; cp+=[[round(st[j],3),round(st[j+1],3),' '.join(TX[i] for i in g)] for j,g in enumerate(G)]
    T+=f
for a,b in zip(cp,cp[1:]): a[1]=min(a[1],b[0])
json.dump(tl,open(B+'tl.json','w')); json.dump(pl,open(B+'place.json','w')); json.dump(cp,open(B+'caps.json','w')); print(T,'frames',round(T/30,2),'s',[(x['id'],round(x['frames']/30,2),x['cue']) for x in tl]); print(cp)
