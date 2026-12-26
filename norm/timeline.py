"""picks folder -> timeline.js (when every line, word and caption happens). No picks yet: guesses, for drafts."""
import json,sys,os,re,difflib
sys.path.insert(0,'/home/claude/voices'); from slide import words
J=json.load(open('/home/claude/reel-autopilot/voice/norm1.json')); src=sys.argv[1] if len(sys.argv)>1 else None
by={l['key']:l for l in J}; ORDER=[('norm1__%d'%i) for i in range(10)]+['norm1n__0']+['norm1__%d'%i for i in range(10,16)]
# '|' new caption card, '/' new line on the card
CAP=["This man just got / knocked out... | by a / pickle jar!","And in ten days, | he fights | the world / champion.","This is Norm. | Thirty-four. | He tests / mattresses.","He naps / for work.",
"And this is Titan! | He punched / a wave once.","The wave / said sorry.","Titan: / sixty-two / knockouts. | Norm: one!","It was the jar. | And the / jar won.","How did / this happen? | Norm signed up / for free pizza.","He didn't read / the small print.",
"So... where's / the pizza?","His survival / chance? | Zero percent!","The meter / sent flowers.","But Norm has / one thing | Titan doesn't. | You!","You're / his coach!","So, what do we / train first? | Punch... / or run?","Comment / one word. | Only followers' / votes count!"]
GAP=[.10,.12,.06,.22,.06,.24,.08,.24,.10,.14,.22,.10,.30,.10,.14,.12,.45]
picks={}
if src:
    for d in ('norm1','norm1n'):
        for k,v in json.load(open(f'{src}/{d}/picks.json')).items(): picks[f'{d}__{k}']={**v,'wav':f'{src}/{d}/{k}.wav'}
def align(text,H,sec):  # heard words -> script words, letter by letter ('per cent' = 'percent')
    z=lambda s: re.sub(r'[^a-z0-9]','',s.lower()); F=[]
    for i,(w,a) in enumerate(H): e=H[i+1][1] if i+1<len(H) else sec; m=max(1,len(z(w))); F+=[(c,a+(e-a)*k/m) for k,c in enumerate(z(w))]
    a=''.join(c for c,_ in F); b=''.join(map(z,text.split())); mp={}
    for x,y,n in difflib.SequenceMatcher(None,b,a,autojunk=False).get_matching_blocks():
        for q in range(n): mp[x+q]=F[y+q][1]
    o=[]; k=0
    for w in text.split(): o.append([w,round(next(mp[j] for j in range(k,len(b)) if j in mp),3)]); k+=len(z(w))
    return o
t=.04; L=[]; C=[]
for key,cap,g in zip(ORDER,CAP,GAP):
    text=by[key]['text']; p=picks.get(key)
    if p: W=align(text,p['words'],p['sec']); sec=p['sec']
    else:
        T=text.split(); sec=.3*len(T)+.3; W=[[w,.05+.3*i] for i,w in enumerate(T)]
    assert cap.replace('|',' ').replace('/',' ').split()==text.split(),(cap,text)
    W=[[w,round(t+a,3)] for w,a in W]; L.append(dict(t=round(t,3),sec=sec,words=W,wav=p and p['wav'],key=key)); it=iter(W); cards=[]
    for card in cap.split('|'):
        rows=[len(r.split()) for r in card.split('/')]; w=[next(it) for _ in range(sum(rows))]; cards.append(dict(t=round(w[0][1]-.05,3),w=[dict(w=a,t=b) for a,b in w],br=rows))
    for a,b in zip(cards,cards[1:]): a['e']=b['t']
    cards[-1]['e']=round(t+sec+min(g-.08,.25),3); C+=cards; t+=sec+g
C[0]['t']=0
for a,b in zip(C,C[1:]): a['e']=min(a['e'],b['t'])
dur=round(t*30)/30; C[-1]['e']=dur
open('timeline.js','w').write('const TL='+json.dumps(dict(lines=L,caps=C,dur=dur))+';'); json.dump(dict(lines=L,caps=C,dur=dur),open('timeline.json','w')); print('dur',dur,[l['t'] for l in L])
