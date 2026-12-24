"""python3 ../kit/sheet.py out.jpg <columns> [name prefix ...]   contact sheet of spr/ on a sand background"""
import cv2,numpy as np,sys,glob,os
o,c=sys.argv[1],int(sys.argv[2]); F=[f for f in sorted(glob.glob('spr/*.png')) if (not sys.argv[3:] and 'dust' not in f) or any(os.path.basename(f).startswith(p) for p in sys.argv[3:])]; T=[]
for f in F:
    a=cv2.imread(f,-1).astype(np.float32); k=a[...,3:]/255; i=(a[...,:3]*k+np.array([190,208,216])*(1-k)).astype(np.uint8); i=cv2.resize(i,(300,300),interpolation=cv2.INTER_AREA); cv2.putText(i,os.path.basename(f)[:-4],(6,18),0,.5,(0,0,190),1); T.append(i)
T+=[np.full((300,300,3),(190,208,216),np.uint8)]*(-len(T)%c); cv2.imwrite(o,np.vstack([np.hstack(T[i:i+c]) for i in range(0,len(T),c)]))
