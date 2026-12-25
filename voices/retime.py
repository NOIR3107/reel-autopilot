"""retime.py <slug>: put the acted takes into a reel that is not rendered yet, then re-time its scenes to them"""
import sys,json,os,shutil,subprocess; sys.path.insert(0,'/home/claude/voices'); from slide import *
s=sys.argv[1]; D=f'/home/claude/stories/{s}/'; V=f'/home/claude/voices/{s}/'; P=json.load(open(V+'picks.json')); L=json.load(open(D+'lines.json')); shutil.copy(D+'tl.json',D+'tl-old.json')
for k,q in P.items(): level(V+k+'.wav',D+f'v/{k}.wav'); L[k]=dict(text=L[k]['text'],sec=q['sec'],words=words(L[k]['text'],q['words'],q['sec']))
json.dump(L,open(D+'lines.json','w')); r=subprocess.run(['python3','../kit/timing.py'],cwd=D,capture_output=True,text=True); print(r.stdout[-900:],r.stderr[-600:])
o={x['id']:x for x in json.load(open(D+'tl-old.json'))}; print([(x['id'],round((x['frames']-o[x['id']]['frames'])/30,2)) for x in json.load(open(D+'tl.json')) if x['frames']!=o[x['id']]['frames']])
