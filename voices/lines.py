"""lines.py <slug> ...: script.json + voices.json of story reels -> voice/<slug>.json for acted.yml (narrator Aiden, characters designed)"""
import json,sys,os
B=" Expressive comedy storyteller, big contrast in pitch and energy, never flat, crisp words."
for s in sys.argv[1:]:
    D=f'/home/claude/stories/{s}/'; S=json.load(open(D+'script.json')); V=json.load(open(D+'voices.json')); O=[]
    for w,T in S.items():
        for i,t in enumerate(T):
            say=V['say'][f'{w}{i}']; O.append(dict(key=f'{s}__{w}{i}',room=round(len(t.split())/2.6+1,2),text=t,say=say+(B if w=='narrator' else ''),takes=5,**({'voice':'Aiden'} if w=='narrator' else {'design':V['design'][w]})))
    json.dump(O,open(f'/home/claude/reel-autopilot/voice/{s}.json','w'),indent=1,ensure_ascii=False); print(s,len(O),'lines',sum(len(o['text'].split()) for o in O),'words'); [print('  ',o['key'].split('__')[1],'|',o['text'],'|',o['say'][:70]) for o in O]
