"""newlines.py <slug>: chosen acted takes -> v/ and lines.json of a story that has no voices yet"""
import json,os,sys; sys.path.insert(0,'/home/claude/voices'); from slide import *
s=sys.argv[1]; D=f'/home/claude/stories/{s}/'; V=f'/home/claude/voices/{s}/'; P=json.load(open(V+'picks.json')); S=json.load(open(D+'script.json')); T={f'{w}{i}':t for w,l in S.items() for i,t in enumerate(l)}
assert set(T)==set(P),set(T)^set(P); os.makedirs(D+'v',exist_ok=True)
[level(V+k+'.wav',D+f'v/{k}.wav') for k in P]; json.dump({k:dict(text=T[k],sec=q['sec'],words=words(T[k],q['words'],q['sec'])) for k,q in P.items()},open(D+'lines.json','w')); print(s,len(P),'lines',round(sum(q['sec'] for q in P.values()),1),'s of speech')
