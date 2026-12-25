import cv2,glob,json,sys,time,numpy as np
from rapidocr_onnxruntime import RapidOCR
o=RapidOCR(); F=sorted(glob.glob('fr/*.jpg')); p=None; R=json.load(open('ocr.json')) if len(sys.argv)>1 else {}; t0=time.time()
for f in F:
    im=cv2.imread(f); g=cv2.resize(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),(195,182))
    if p is not None and np.abs(g.astype(int)-p).mean()<.8: continue
    if f in R: p=g.astype(int); continue
    p=g.astype(int); r,_=o(im); R[f]=[[int(b[0][0]),int(b[0][1]),int(b[2][0]),int(b[2][1]),t,round(float(c),2)] for b,t,c in (r or [])]
    if time.time()-t0>540: print('stopped at',f); break
json.dump(R,open('ocr.json','w')); print(len(R),'read of',len(F))
