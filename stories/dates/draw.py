"""The draw: who goes out where (python3 draw.py -> plan.json). Run once, Dec 29 2026; the seed is the date and was never changed. Planned jokes: Feb 14 (coffee), Jan 1 (scissors), Feb 29 (shredder)."""
import random,json
MON=[('JAN',31),('FEB',29),('MAR',31),('APR',30),('MAY',31),('JUN',30),('JUL',31),('AUG',31),('SEP',30),('OCT',31),('NOV',30),('DEC',31)]; ID=[(m,d) for m,n in MON for d in range(1,n+1)]; D=lambda m,d: ID.index((m,d))
R=random.Random(20261229); jokes=dict(coffee=D('FEB',14),scissors=D('JAN',1),leap=D('FEB',29)); fan=R.choice([m for m,_ in MON if m not in('JAN','FEB')]); month=[i for i,(m,_) in enumerate(ID) if m==fan]
pool=[i for i in range(366) if i not in jokes.values() and i not in month]; R.shuffle(pool)
last3=pool[:3]; twelve=pool[:12]; rest=pool[12:]; P=dict(winner=last3[0],trips=last3[1],stapler=last3[2],twelve=twelve,month=fan,fan=month); n=0
for k,c in(('punch',71),('coffee',85),('scissors',74)): P[k]=([jokes[k]] if k in jokes else [])+rest[n:n+c-(k in jokes)]; n+=c-(k in jokes)
P['leap']=[jokes['leap']]+rest[n:]
out=P['punch']+P['coffee']+P['scissors']+P['fan']+P['leap']+twelve; assert sorted(out)==list(range(366)) # everyone goes out once
left=366; P['left']={}
for k in('punch','coffee','scissors','fan','leap'): left-=len(P[k]); P['left'][k]=left
assert left==12; P['names']=[f'{m} {d}' for m,d in ID]; json.dump(P,open('plan.json','w')); print({k:P['names'][P[k]] for k in('winner','trips','stapler')},fan,P['left'],[P['names'][i] for i in twelve])
