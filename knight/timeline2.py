"""Episode 2: voice lengths + music beats -> tl2.json (same format as timeline.py; "mus" = when each phonk drop lands, "titles", "card")"""
import json; s=open('timeline.py').read(); i=s.index('SCENES=['); j=s.index('T=0; shots=[]'); k=s.index('# the follow screen')
exec(s[:i].replace('voices/knight1/','voices/knight2/')); BEAT=60/130
SCENES=[('hook',[('n0',.42),('n1','+.12')],.45,lambda s,e,w:[('punch',0),('floor',w('n0','nights')-.12)]),
('bill',[('gr0',.16),('rf0','+.12'),('gr1','+.95')],.22,lambda s,e,w:[('grubup',0),('charge',s('rf0')-.18),('mock',s('gr1')-.22)]),
('tam',[('tm0',.35),('rf1','+.12'),('tm1','+.15')],.45,lambda s,e,w:[('hand',0),('squint',s('rf1')-.14),('forget',s('tm1')-.16)]),
('round',[('n3',BEAT*2),('n4','+.35'),('tm2','+1.75')],.25,lambda s,e,w:[('round2',0),('bump',w('n4','five')-.10),('disgust',s('tm2')-.24)]),

('train',[('n6',.20),('n7','+.45'),('n8','+.30'),('tm3','+2.75'),('ra0','+.15'),('tm4','+.50')],.45,lambda s,e,w:[('day1',0),('day30',s('n7')-.35),('day90',s('n8')-.20),('scarf',s('tm3')-.45)]),
('road',[('n9',.25),('sa0','+.35'),('ra1','+.20'),('sa1','+.30')],.35,lambda s,e,w:[('road',0),('letter',w('n9','every')-.15),('sacl',s('sa0')-.18),('hurt',s('ra1')-.16),('iknow',s('sa1')-.16)]),
('fight',[('n10',BEAT),('ra2','+1.75'),('n11','+.30'),('ra3','+.85')],BEAT*10,lambda s,e,w:[('burn1',0),('burn2',w('n10','you')-.10),('down',s('ra2')-.60),('wake',s('n11')-.12),('myturn',s('ra3')-.30),('cuts',e('ra3')+.10)]),
('after',[('ra4',.45),('sa2','+.20')],2.0,lambda s,e,w:[('ask',0),('fear',s('sa2')-.15),('darkman',w('sa2','dark')-.12),('fear2',w('sa2','he')-.12),('thief',e('sa2')+.12)])]
exec(s[j:k]); f0={x['id']:x['f0']/FPS for x in shots}; X=lambda k_: lines[k_]['t']+lines[k_]['sec']
card=round(T*FPS); t0=T+.40; q=P['n13']; lines['n13']=dict(t=round(t0,4),sec=q['sec'],text=q['text'],words=[[a,round(t0+t,3)] for a,t in q['words']],env=[]); T=t0+q['sec']+1.0
mus=dict(beat=BEAT,hook=f0['punch']+9/30,round=f0['round2'],turn=X('n8')+.12,fight=f0['burn1'],cuts=f0['cuts'],end=card/FPS)
titles=[(f0['day1']+.10,f0['day1']+1.5,'DAY 1'),(f0['day30']+.05,f0['day30']+1.4,'DAY 30'),(f0['day90']+.05,f0['day90']+1.4,'DAY 90')]
json.dump(dict(fps=FPS,frames=round(T*FPS),card=card,eyes='myturn',say='n13',follow=['to see','Episode 3'],ask='2 / 7',mus=mus,titles=titles,shots=shots,lines=lines),open('tl2.json','w')); print('%.1f s'%T,round(T*FPS),'frames',{a:round(b,2) for a,b in mus.items()}); print(' '.join(f"{x['id']}:{(x['f1']-x['f0'])/FPS:.1f}" for x in shots))
