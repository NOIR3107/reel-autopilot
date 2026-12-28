"""Yellow paint comes out of the renderer pale: lift it back before joining (python3 grade.py f g)."""
import cv2,sys,os,numpy as np; A,B=sys.argv[1:3]; os.makedirs(B,exist_ok=True); X=np.arange(256); cv=lambda x,y: np.interp(X,x,y).astype(np.float32)
KH,KS,KV=cv([14,18,30,36],[0,1,1,0]),cv([70,115],[0,1]),cv([110,160],[0,1])
for f in sorted(os.listdir(A)):
    H,S,V=cv2.split(cv2.cvtColor(cv2.imread(f'{A}/{f}'),cv2.COLOR_BGR2HSV)); k=cv2.GaussianBlur(KH[H]*KS[S]*KV[V],(0,0),1.2)
    cv2.imwrite(f'{B}/{f}',cv2.cvtColor(cv2.merge([(H+3*k).astype(np.uint8),np.clip(S*(1+.75*k),0,255).astype(np.uint8),V]),cv2.COLOR_HSV2BGR),[1,95])
