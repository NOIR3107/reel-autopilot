"""revoice.py <slug>: put the acted takes into a finished reel without changing its pictures: v/, lines.json, place.json, caps.json"""
import sys,json,os,re,shutil; sys.path.insert(0,'/home/claude/voices'); from slide import *
s=sys.argv[1]; D='/home/claude/bridge/' if s=='bridge' else f'/home/claude/stories/{s}/'; V=f'/home/claude/voices/{s}/'; P=json.load(open(V+'picks.json')); old=D+'before-acted/'
if not os.path.exists(old): os.makedirs(old); [shutil.copy(D+f,old) for f in('lines.json','place.json','caps.json','tl.json')]; shutil.copytree(D+'v',old+'v')
PL=sorted(json.load(open(old+'place.json')),key=lambda x:x['at']); L=json.load(open(old+'lines.json')); dur=sum(x['frames'] for x in json.load(open(D+'tl.json')))/30
at=slide([p['at'] for p in PL],[P[p['line']]['sec'] for p in PL],dur); cp=[]
for p,a in zip(PL,at):
    k=p['line']; q=P[k]; e=a+q['sec']; f=k if s!='bridge' else re.sub(r'(\d+)$',lambda m:m[1].zfill(2),k); level(V+k+'.wav',D+f'v/{f}.wav'); tx=L[k]['text']; W=words(tx,q['words'],q['sec']); L[k]=dict(text=tx,sec=q['sec'],words=W); TX=tx.split(); cur=[]; G=[]
    if abs(a-p['at'])>.12: print(f"{k} moves {a-p['at']:+.2f}")
    for i,x in enumerate(TX):
        if cur and (len(' '.join(TX[j] for j in cur+[i]))>21 or len(cur)==4 or TX[cur[-1]][-1] in '.,!?'): G.append(cur); cur=[]
        cur.append(i)
    G.append(cur); st=[a+W[g[0]][1] for g in G]+[e+.22]; cp+=[[round(st[j],3),round(st[j+1],3),' '.join(TX[i] for i in g)] for j,g in enumerate(G)]
for a,b in zip(cp,cp[1:]): a[1]=min(a[1],b[0])
[json.dump(o,open(D+n,'w')) for o,n in((L,'lines.json'),([dict(at=a,line=p['line']) for p,a in zip(PL,at)],'place.json'),(cp,'caps.json'))]
ends=[(a+P[p['line']]['sec']) for p,a in zip(PL,at)]; print(s,'overlaps',[p['line'] for p,e,b in zip(PL,ends,at[1:]) if e>b+.001],'last ends %.2f of %.2f'%(ends[-1],dur))
