import sys,json,subprocess,cv2,numpy as np
TL=json.load(open('tl.json')); ids=sys.argv[2].split(',') if len(sys.argv)>2 else [s['id'] for s in TL['shots']]; n=int(sys.argv[3]) if len(sys.argv)>3 else 3; O=sys.argv[1]; W=sys.argv[4] if len(sys.argv)>4 else '270'
F=[]
for s in TL['shots']:
    if s['id'] in ids: F+=[(s['id'],int(s['f0']+(s['f1']-1-s['f0'])*(k+.5)/n)) for k in range(n)]
r=subprocess.run(['python3','-W','ignore','scene.py',W,'6',O,','.join(str(f) for _,f in F)+','],capture_output=True,text=True) if False else subprocess.run(['python3','-W','ignore','scene.py',W,'6',O,','.join(str(f) for _,f in F) if len(F)>1 else str(F[0][1])],capture_output=True,text=True)
print('\n'.join(l for l in (r.stdout+r.stderr).splitlines() if 'Error' in l or 'line ' in l)[-1500:]); im=[]
for a,f in F:
    q=cv2.imread(f'{O}/{f:04d}.jpg'); q=q if q is not None else np.zeros((480,270,3),np.uint8); q=cv2.resize(q,(270,480),interpolation=3); cv2.putText(q,f'{a} {f}',(5,16),0,.45,(255,255,255),1,cv2.LINE_AA); im.append(q)
while len(im)%6: im.append(im[0]*0)
cv2.imwrite(O+'.jpg',np.vstack([np.hstack(im[i:i+6]) for i in range(0,len(im),6)]))
