"""Real voice lengths -> tl.json: scenes, cuts, line starts, word times, mouth openness (24 a second). Run again if a take changes."""
import json,numpy as np,librosa; from scipy.signal import medfilt
V='/home/claude/voices/knight1/'; P=json.load(open(V+'picks.json')); FPS=30
SCENES=[ # scene, [(line, start or +gap after the previous line)], tail, cuts: shot -> when (s start, e end, w word)
('arena',[('n0',.12),('n1','+.30')],.75,lambda s,e,w:[('clash',0),('look1',s('n1')-.12),('box',w('n1','girl')-.5)]),
('meet',[('n2',.45),('kw0','+.62'),('kr0','+.15'),('kw1','+.35'),('kr1','+1.35')],.35,lambda s,e,w:[('meet0',0),('peek',s('kw0')-.28),('battle',s('kr0')-.12)]),
('fall',[('n3',.62)],.95,lambda s,e,w:[('laugh',0),('stare',w('n3','done')-.72)]),
('vow',[('kr2',.35),('kw2','+.30'),('kr3','+.40')],.40,lambda s,e,w:[('vow',0)]),
('rib',[('kw3',.75)],1.15,lambda s,e,w:[('ribbon',0)]),
('grow',[('n4',.15),('n5','+.30'),('n6','+.45')],1.35,lambda s,e,w:[('grow1',0),('grow2',w('n4','winter')-.62),('grow3',s('n5')-.10),('grow4',s('n6')-.18),('grow5',w('n6','i')-.12),('grow6',w('n6','the')-.12)]),
('hall',[('king0',.55),('ra0','+.55')],.70,lambda s,e,w:[('knight1',0),('oath',s('ra0')-.28),('ring',w('ra0','until')-.12)]),
('night',[('n7',.45),('wa0','+.55'),('wa1','+.40'),('ra1','+1.15'),('wa2','+.70'),('ra2','+.80')],1.0,lambda s,e,w:[('night1',0),('wacl',s('wa0')-.32),('racl',e('wa1')+.22),('beg',s('wa2')-.35)]),
('gate',[('n8',.70),('n9','+.60')],1.1,lambda s,e,w:[('gate1',0),('medal',s('n9')-.25),('leave',w('n9','walked')-.35)]),
('tav',[('rf0',.55),('t10','+.12'),('t20','+.60'),('rf1','+1.15'),('t21','+.75')],.55,lambda s,e,w:[('tavern1',0),('gossip',s('t20')-.32),('drop',e('t20')+.18),('note',s('t21')-.32)]),
('end',[('n10',.75),('n11','+1.45')],2.5,lambda s,e,w:[('under1',0),('end',w('n10','and')-.12),('list',s('n11')-.42)])]
T=0; shots=[]; lines={}
for sc,L,tail,cuts in SCENES:
    at={}; c=0
    for k,g in L: at[k]=(c+float(g[1:])) if isinstance(g,str) else g; c=at[k]+P[k]['sec']
    n=lambda x: ''.join(ch for ch in x.lower() if ch.isalnum()); s=lambda k: at[k]; e=lambda k: at[k]+P[k]['sec']; w=lambda k,x: at[k]+next(t for a,t in P[k]['words'] if n(a)==x)
    C=cuts(s,e,w); dur=round((c+tail)*FPS)/FPS; C=[(a,round(b*FPS)/FPS) for a,b in C]+[(None,dur)]
    for (a,b),(_,d) in zip(C,C[1:]): assert d-b>.4,(a,b,d); shots.append(dict(id=a,scene=sc,f0=round((T+b)*FPS),f1=round((T+d)*FPS)))
    for k in at:
        y,sr=librosa.load(V+k+'.wav',sr=24000); r=librosa.feature.rms(y=y,frame_length=1200,hop_length=1000)[0]; r=r/np.percentile(r,96); lines[k]=dict(t=round(T+at[k],4),sec=P[k]['sec'],text=P[k]['text'],words=[[a,round(T+at[k]+t,3)] for a,t in P[k]['words']],env=[int(0 if v<.22 else 1 if v<.62 else 2) for v in medfilt(r,3)])
    T+=dur
# the follow screen (join.py card()) takes over 1 s after the last story line; Rook says n12 over it
card=round((lines['n11']['t']+lines['n11']['sec']+1.0)*FPS); assert card<round(T*FPS)
if 'n12' in P: lines['n12']=dict(t=round(card/FPS+.45,4),sec=P['n12']['sec'],text=P['n12']['text'],words=[[a,round(card/FPS+.45+t,3)] for a,t in P['n12']['words']],env=[]); T=card/FPS+.45+P['n12']['sec']+1.1
json.dump(dict(fps=FPS,frames=round(T*FPS),card=card,shots=shots,lines=lines),open('tl.json','w')); print('%.1f s'%T,round(T*FPS),'frames'); print(' '.join(f"{s['id']}:{(s['f1']-s['f0'])/FPS:.1f}" for s in shots))
