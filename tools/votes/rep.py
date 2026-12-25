import json,re,cv2,numpy as np,collections
R=json.load(open('ocr.json')); D=collections.defaultdict(list)
for f,L in sorted(R.items()):
    im=None
    for b in L:
        t=b[4].strip(); m=re.match(r'^([\w.\-]{2,32}?)\s*[·.]?\s*(\d+\s*[hmdw])\b',t)
        if m and 88<=b[0]<=118 and 70<b[1]<560:
            im=cv2.imread(f) if im is None else im; k=re.sub(r'[^a-z]','',m[1].lower())[:9]; y=(b[1]+b[3])//2; c=im[y+16:y+56,96:176]
            if c.shape!=(40,80,3): continue
            g=(cv2.cvtColor(c,cv2.COLOR_BGR2GRAY)>120).astype(np.float32)
            for q in D[k]:
                s=max((np.roll(g,d,0)*q[0]).sum()/max(1,(np.maximum(np.roll(g,d,0),q[0])).sum()) for d in range(-7,8))
                if s>.5: q[2]+=1; break
            else: D[k].append([g,c,1])
S=[]
for k,v in D.items():
    if len(v)>1:
        r=[cv2.putText(np.zeros((44,190,3),np.uint8),k,(3,28),0,.6,(0,220,255),1)]
        for g,c,n in sorted(v,key=lambda q:-q[2])[:8]: c=cv2.copyMakeBorder(c,2,2,2,40,cv2.BORDER_CONSTANT); cv2.putText(c,str(n),(84,28),0,.5,(0,220,255),1); r.append(c)
        r+=[np.zeros((44,122,3),np.uint8)]*(9-len(r)); S.append(np.hstack(r))
cv2.imwrite('rep.png',np.vstack(S)); print(len(S))
