"""Golden statues from the drawings: spr/<name>_a.png -> spr/<name>_g.png (run after sprites.mjs)."""
import cv2,numpy as np
for n in('p5','p4','p3','p2'):
    a=cv2.imread(f'spr/{n}_a.png',-1); g=cv2.cvtColor(a[...,:3],cv2.COLOR_BGR2GRAY).astype(np.float32); e=cv2.createCLAHE(2.,(6,6)).apply(np.uint8(g)).astype(np.float32)*.5+g*.5; k=np.array([[0,18,16,40],[60,20,60,110],[120,30,120,190],[190,70,185,240],[255,190,240,255]],float); a[...,:3]=np.stack([np.interp(e,k[:,0],k[:,1+c]) for c in range(3)],-1).astype(np.uint8); cv2.imwrite(f'spr/{n}_g.png',a)
