import cv2,numpy as np,json
def rd(n):
    a=cv2.imread(f'/home/claude/bridge/spr/{n}.png',-1).astype(float); k=a[...,3:]/255; return cv2.resize((a[...,:3]*k+225*(1-k)).astype(np.uint8),(300,300),interpolation=cv2.INTER_AREA)
N=[x[0] for x in json.load(open('/home/claude/bridge/all.json')) if x[1]=='pal']; cv2.imwrite('/home/claude/bridge/b.jpg',np.vstack([np.hstack([rd(n) for n in N[i:i+8]]) for i in(0,8)]))
