import json,re,collections
R=json.load(open('ocr.json')); C=collections.defaultdict(collections.Counter); order={}; seenU=collections.Counter()
for n,(f,L) in enumerate(sorted(R.items())):
    L=sorted(L,key=lambda b:b[1])
    U=[i for i,b in enumerate(L) if 88<=b[0]<=118 and re.match(r'^[\w.\-]{2,32}\s*[·.]?\s*\d+\s*[hmdw]\b',b[4].strip())]
    for i in U:
        b=L[i]; m=re.match(r'^([\w.\-]{2,32}?)\s*[·.]?\s*(\d+\s*[hmdw])\b',b[4].strip()); u=m[1].lower(); y=b[3]
        tx=[]; done=False
        for c in L[i+1:]:
            if c[1]<b[1]+12 or not 88<=c[0]<=125: 
                if c[0]>=700 or c[1]<b[1]+12 or c[0]>125: continue
            if c[1]>y+420: break
            if re.match(r'^(Reply|See trans)',c[4]): done=True; break
            tx.append(c[4])
        seenU[u]+=1
        if done: C[u][(' '.join(tx).strip(),m[2].replace(' ',''))]+=1; order.setdefault(u,n)
for u in sorted(seenU,key=lambda u:order.get(u,1e9)): print(f"{order.get(u,-1):4d} {u} x{seenU[u]} | "+' ; '.join(f"{k[0]!r}@{k[1]}x{v}" for k,v in C[u].most_common(6)))
