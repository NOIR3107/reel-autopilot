"""python3 review.py <slug> <out.jpg> [shot ...]: three newest draft frames of every shot on one sheet."""
import cv2,glob,os,json,sys,numpy as np
os.chdir('/home/claude/stories/'+sys.argv[1]); D={}
for d in sorted([d for d in glob.glob('d[0-9]*') if os.path.isdir(d)],key=os.path.getmtime):
    for f in glob.glob(d+'/*.jpg')+glob.glob(d+'/*.png'): D[os.path.basename(f)[:4]]=f
a=0;S=[]
for s in json.load(open('tl.json')):
    n=s['frames'];K=sorted(k for k in D if k.isdigit() and a<=int(k)<a+n); a+=n
    if sys.argv[3:] and s['id'] not in sys.argv[3:]: continue
    for k in([K[int(q*(len(K)-1))] for q in(0,.5,1)] if K else []):
        im=cv2.resize(cv2.imread(D[k]),(200,356)); cv2.putText(im,f"{s['id']} {k} {D[k][:2]}",(4,16),0,.42,(0,0,255),1); S.append(im)
S+=[np.zeros_like(S[0])]*(-len(S)%12); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(S[j:j+12]) for j in range(0,len(S),12)]))
