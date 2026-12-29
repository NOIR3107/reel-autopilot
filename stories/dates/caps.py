"""Captions from the spoken words (python3 caps.py). They sit under the LEFT counter."""
import json
F=json.load(open('/home/claude/voices/dates1/picks.json')); F={k.split('__')[-1]:v for k,v in F.items()}; P={x['line']:x['at'] for x in json.load(open('place.json'))}
C={0:[(0,'366 BIRTHDAYS'),(5,'ONLY ONE SURVIVES')],16:[(0,'"Happy... birthday."')],1:[(0,'FIND YOURS'),(2,'NOW!')],3:[(0,'HOLE PUNCH!'),(3,'It stamps the numbers'),(7,'RIGHT OUT OF THEM')],4:[(0,'COFFEE FLOOD!'),(2,'Goodbye, FEB 14'),(5,'Heartbreaking.')],5:[(0,'GIANT SCISSORS!'),(2,"New Year's Day..."),(5,'CUT SHORT')],6:[(0,'THE FAN!'),(2,'There goes ALL OF JUNE')],7:[(0,'FEBRUARY 29'),(3,'waited FOUR YEARS'),(6,'for this...')],8:[(0,"And it's gone.")],17:[(0,'"See you in four years."')],9:[(0,'TWELVE LEFT!'),(2,'Is yours still in?')],10:[(0,'THREE LEFT!'),(2,'OCTOBER 19'),(4,'MAY 15'),(6,'APRIL 9')],11:[(0,'STAPLER!'),(1,'APRIL 9 is out!')],12:[(0,'MAY 15 trips!'),(3,'Oh no!')],13:[(0,'OCTOBER 19 WINS!'),(3,'The last day standing')],14:[(0,'So... how far did'),(4,'YOUR birthday get?')],15:[(0,'FOLLOW'),(1,'then COMMENT YOUR DATE'),(5,"Most followers' votes"),(8,'= a HEAD START next time')]}
out=[]
for i,L in C.items():
    W=[w[1] for w in F[str(i)]['words']]; end=P[i]+F[str(i)]['sec']+.12
    for j,(k,t) in enumerate(L): out.append([round(P[i]+W[k],2) if (i,j)!=(0,0) else 0.,round(P[i]+W[L[j+1][0]],2) if j+1<len(L) else round(end,2),t,.17])
out.sort()
for a,b in zip(out,out[1:]): a[1]=min(a[1],b[0])
out[-1][1]+=1; json.dump(out,open('caps.json','w'),ensure_ascii=False); print(len(out))
