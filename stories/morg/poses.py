import json
O=[1500,1500]; pal=lambda n,w,**p:[n,'pal',dict(who=w,**p),*O]; J=[]; A=J.append
A(['a_back','ashback',dict(L=[-176,-250],R=[214,-330],tilt=-.03,F=[[-78,-14],[82,-14]]),*O]); A(['a_back2','ashback',dict(L=[-190,-300],R=[214,-330],tilt=.05,F=[[-78,-14],[82,-14]]),*O])
A(pal('a_grit','ash',L=[-190,-290],R=[210,-330],m='grit')); A(pal('a_raise','ashr',L=[-240,-420],R=[290,-800],m='grit',F=[[-90,-14],[94,-14]],go=0)); A(pal('a_kneel','ash',L=[-150,-250],R=[180,-260],m='sad',sweat=1))
for i in range(3): A(pal(f'a_talk{i}',f'asht{i}',L=[-150,-250],R=[180,-260],m='sad',sweat=1))
for i in range(9): A(pal(f'f{i}_a','folk',i=i,m=('shock','shout')[i%2],go=1,L=[-190,-800],R=[200,-740],F=[[-70,-14],[74,-110]],sweat=i%2,lean=-.05)); A(pal(f'f{i}_b','folk',i=i,m=('shock','shout')[i%2],go=1,L=[-210,-730],R=[180,-810],F=[[-74,-110],[70,-14]],sweat=i%2,lean=.05))
for i in range(3): A(pal(f'l{i}_shock',f'lit{i}',L=[-190,-560],R=[190,-560],m='shock',go=1,sweat=1))
for i in range(3): A(pal(f'l{i}_raise',f'lit{i}',L=[-190,-320],R=[170,-840],m='shout')); A(pal(f'l{i}_grit',f'lit{i}',L=[-150,-320],R=[180,-420],m='grit'))
json.dump(J,open('poses.json','w'))
