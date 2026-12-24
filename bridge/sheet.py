import cv2,numpy as np
B='/home/claude/bridge/'
def rd(n,s):
    a=cv2.imread(f'{B}spr/{n}.png',-1).astype(float); k=a[...,3:]/255; return cv2.resize((a[...,:3]*k+np.array([176,196,205])*(1-k)).astype(np.uint8)[200:],(s,s*13//15),interpolation=cv2.INTER_AREA)
N='mayor_gold mayor_calm nell_calm nell_think nell_cut nell_gold nell_shock nell_push bruno_proud bruno_laugh bruno_shout bruno_soaked f0_0 f1_1 f2_2 f3_3'.split(); cv2.imwrite(B+'b.jpg',np.vstack([np.hstack([rd(n,480) for n in N[i:i+4]]) for i in range(0,16,4)]))
