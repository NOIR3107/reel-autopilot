import cv2,numpy as np
for a,b in(('flood','Bridge-Key-Scene-Flood'),('calm','Bridge-Key-Scene-Start')):
    im=cv2.imread(f'k/{a}.png').astype(np.float32)/255; h,w=im.shape[:2]; gl=cv2.resize(cv2.GaussianBlur(cv2.resize(np.clip(im-.8,0,1),(w//4,h//4)),(0,0),9),(w,h)); im=np.clip(im+gl*.35,0,1); im=im*.88+.12*im*im*(3-2*im); im=cv2.addWeighted(im,1.25,cv2.GaussianBlur(im,(0,0),1.2),-.25,0)
    y,x=np.mgrid[0:h,0:w]; v=1-.2*(((x/w-.5)*1.3)**2+((y/h-.5)*1.3)**2)[...,None]; im=im*v+np.random.default_rng(1).normal(0,.009,(h,w,1)); cv2.imwrite(f'send/{b}.jpg',np.clip(im*255,0,255).astype(np.uint8),[1,94])
N='bruno_proud mayor_gold nell_calm bruno_shout nell_cut nell_shock bruno_soaked nell_gold mayor_calm f0_0 f1_1 f3_3'.split(); S=[]
for n in N:
    a=cv2.imread(f'spr/{n}.png',-1).astype(np.float32); k=a[...,3:]/255; c=(a[...,:3]*k+np.array([196,214,222])*(1-k)).astype(np.uint8); S.append(cv2.resize(c[210:1470,330:1170+110],(475,630),interpolation=cv2.INTER_AREA))
cv2.imwrite('send/Bridge-Cast.jpg',np.vstack([np.hstack(S[i:i+3]) for i in range(0,12,3)]),[1,93]); cv2.imwrite('k/ab.png',np.hstack([cv2.resize(cv2.imread(f'send/{n}.jpg'),(630,1120)) for n in('Bridge-Key-Scene-Flood','Bridge-Key-Scene-Start')]+[cv2.resize(cv2.imread('send/Bridge-Cast.jpg'),(633,1120))]))
