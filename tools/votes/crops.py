import json,re,cv2,numpy as np,difflib,collections
R=json.load(open('ocr.json')); B={}
for f,L in sorted(R.items()):
    for b in L:
        t=b[4].strip(); m=re.match(r'^([\w.\-]{2,32}?)\s*[·.]?\s*(\d+\s*[hmdw])\b',t)
        if m and 88<=b[0]<=118 and 70<b[1]<560: B.setdefault(m[1].lower(),[]).append((abs(b[1]-250),f,b[1],m[2]))
K=[]
for u in B:
    s=re.sub(r'[^a-z]','',u)
    for k in K:
        if s and (s==re.sub(r'[^a-z]','',k[0]) or (len(s)>5 and difflib.SequenceMatcher(None,s,re.sub(r'[^a-z]','',k[0])).ratio()>.88)): k[1]+=B[u]; k[2]+=len(B[u]); break
    else: K.append([u,list(B[u]),len(B[u])])
print(len(K)); S=[]
for i,(u,l,n) in enumerate(K):
    _,f,y,_=min(l); im=cv2.imread(f)[max(0,y-6):y+98,90:640]; im=cv2.copyMakeBorder(im,0,104-im.shape[0],0,0,cv2.BORDER_CONSTANT); cv2.putText(im,str(i),(490,22),0,.7,(0,220,255),2); S.append(im)
S+=[np.zeros_like(S[0])]*(-len(S)%4); H=[np.hstack(S[j:j+4]) for j in range(0,len(S),4)]; n=(len(H)+1)//2
cv2.imwrite('c1.png',np.vstack(H[:n])); cv2.imwrite('c2.png',np.vstack(H[n:])); json.dump([(k[0],k[2]) for k in K],open('users.json','w')); print([(i,k[0],k[2]) for i,k in enumerate(K) if k[2]>40])
