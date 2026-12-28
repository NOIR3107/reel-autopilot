"""Captions from the spoken words, all in the empty band at the top (python3 caps.py)."""
import json
F=json.load(open('/home/claude/voices/colour1/picks.json')); P={x['line']:x['at'] for x in json.load(open('place.json'))}
C={0:[(0,'PICK A COLOR'),(3,'RIGHT NOW!')],1:[(0,'One of them gets'),(4,'DESTROYED TODAY'),(6,'FOREVER.')],2:[(0,'This is the ERASER'),(4,'He hunts'),(6,'whoever is LAST')],3:[(0,'RED takes the lead!')],4:[(0,'BLUE floods the track!')],5:[(0,'GREEN fights back'),(3,'with VINES!')],6:[(0,'And PURPLE...'),(2,'TELEPORTS?!')],7:[(0,'YELLOW drops bananas!'),(3,'ORANGE spins out!')],8:[(0,'PINK is LAST!')],9:[(0,'One bubble...'),(2,"and she's GONE!")],10:[(0,'And BROWN...'),(2,'never saw it coming.')],15:[(0,'"You... are last."')],11:[(0,'BROWN IS GONE.'),(3,'For good.')],12:[(0,'SEVEN colors left'),(3,'Next, he hunts the one'),(8,'with the FEWEST VOTES')],16:[(0,'"Who\'s next?"')],13:[(0,'Save yours.'),(2,'FOLLOW'),(3,'then COMMENT YOUR COLOR')],14:[(0,"If you don't follow,"),(4,"your vote DOESN'T COUNT")]}
out=[]
for i,L in C.items():
    W=[w[1] for w in F[str(i)]['words']]; end=P[i]+F[str(i)]['sec']+.12
    for j,(k,t) in enumerate(L): out.append([round(P[i]+(W[k] if k<len(W) else 0),2) if (i,j)!=(0,0) else 0.,round(P[i]+W[L[j+1][0]],2) if j+1<len(L) else round(end,2),t,.135])
out.sort()
for a,b in zip(out,out[1:]): a[1]=min(a[1],b[0])
out[-1][1]+=1; json.dump(out,open('caps.json','w'),ensure_ascii=False); print(len(out))
