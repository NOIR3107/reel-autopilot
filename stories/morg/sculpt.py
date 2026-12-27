"""Sculpts the giant out of soft shapes (distance fields) and saves the parts as meshes: head, jaw, body, hand pieces. Head width is about 2 units, he faces -y."""
import numpy as np
from skimage.measure import marching_cubes
from scipy.ndimage import zoom,gaussian_filter
rng=np.random.default_rng(6)
def box3(lo,hi,n): h=(max(b-a for a,b in zip(lo,hi)))/n; ax=[np.arange(a,b+h,h,dtype=np.float32) for a,b in zip(lo,hi)]; return np.meshgrid(*ax,indexing='ij'),h
smin=lambda a,b,k:(lambda h:b*(1-h)+a*h-k*h*(1-h))(np.clip(.5+.5*(b-a)/k,0,1))
smax=lambda a,b,k:-smin(-a,-b,k)
def ell(P,c,r,rot=0.): x,y,z=[p-q for p,q in zip(P,c)]; c_,s_=np.cos(rot),np.sin(rot); x,z=x*c_+z*s_,-x*s_+z*c_; k=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); return (k-1)*min(r)
def cap(P,a,b,r0,r1=None): r1=r0 if r1 is None else r1; a,b=np.array(a,float),np.array(b,float); d=b-a; t=np.clip(sum((p-q)*w for p,q,w in zip(P,a,d))/(d@d),0,1); return np.sqrt(sum((p-(q+w*t))**2 for p,q,w in zip(P,a,d)))-(r0+(r1-r0)*t)
def rock(shape,h,amp,size,seed): # lumpy stone: noise at three sizes
    g=np.random.default_rng(seed); out=0
    for k in(1,.45,.2): n=[max(4,int(s*h/(size*k))+3) for s in shape]; v=zoom(g.random(n).astype(np.float32),[ (s+2)/m for s,m in zip(shape,n)],order=3)[:shape[0],:shape[1],:shape[2]]; out=out+(1-2*np.abs(v-.5))*k**.8
    return (out-out.mean())*amp
def save(name,f,lo,h,amp=.05,size=.32,seed=1): f=f+rock(f.shape,h,amp,size,seed); v,t,_,_=marching_cubes(f,0,spacing=(h,)*3); np.savez_compressed(f'{name}.npz',v=(v+np.array(lo)).astype(np.float32),t=t[:,::-1].astype(np.int32)); print(name,len(v),len(t))
two=lambda P,f:np.minimum(f(P),f((-P[0],P[1],P[2])))
# ---- head
lo,hi=(-1.35,-1.45,-.85),(1.35,1.35,1.55); P,h=box3(lo,hi,230)
f=ell(P,(0,.12,.42),(.86,.98,.86)); f=smin(f,two(P,lambda p:cap(p,(.84,-.56,.52),(.08,-1.1,.12),.21,.19)),.12); f=smin(f,two(P,lambda p:cap(p,(.86,-.3,.1),(.52,-.86,-.14),.2,.2)),.14); f=smin(f,ell(P,(0,-.6,-.3),(.6,.52,.3)),.16)
f=smax(f,-two(P,lambda p:ell(p,(.42,-1.0,-.0),(.27,.4,.105),-.5)),.05); f=smin(f,cap(P,(0,-.96,.14),(0,-1.12,-.1),.075,.11),.07); f=smax(f,-two(P,lambda p:ell(p,(.1,-1.17,-.19),(.052,.16,.1),.5)),.03)
f=smin(f,two(P,lambda p:cap(p,(.3,-.72,.9),(.22,-.95,.42),.07,.05)),.1); f=smin(f,two(P,lambda p:cap(p,(.62,-.02,1.0),(.8,-.1,1.24),.3,.25)),.12) # forehead ridges, horn roots
f=smax(f,-ell(P,(0,-.62,-.72),(.46,.5,.26)),.06)
save('head',f,lo,h,.05,.3,2)
# ---- jaw, hinged at (0,.2,-.25)
lo,hi=(-1.1,-1.35,-1.5),(1.1,.55,-.1); P,h=box3(lo,hi,190)
f=ell(P,(0,-.42,-.78),(.74,.82,.44)); f=smax(f,-ell(P,(0,-.42,-.5),(.55,.68,.4)),.06); f=smin(f,two(P,lambda p:cap(p,(.7,.1,-.3),(.6,-.4,-.78),.2,.19)),.12); f=smin(f,cap(P,(0,-1.02,-1.0),(0,-1.24,-1.3),.2,.04),.12); f=smin(f,two(P,lambda p:cap(p,(.36,-.88,-1.02),(.44,-1.04,-1.3),.14,.03)),.1); f=smax(f,P[2]+.42+.12*P[1],.05)
save('jaw',f,lo,h,.045,.26,3)
# ---- neck, chest and shoulders
lo,hi=(-3.4,-1.1,-4.6),(3.4,2.4,.1); P,h=box3(lo,hi,230)
f=cap(P,(0,.35,-.1),(0,.8,-1.7),.78,1.05); f=smin(f,two(P,lambda p:ell(p,(1.95,.75,-1.95),(1.15,1.05,.95))),.4); f=smin(f,two(P,lambda p:ell(p,(.85,.1,-2.7),(1.05,.85,.85))),.25); f=smin(f,ell(P,(0,.8,-3.4),(1.9,1.1,1.6)),.3); f=smin(f,two(P,lambda p:cap(p,(.5,-.2,-.6),(1.5,.3,-1.4),.2,.25)),.2); f=smin(f,two(P,lambda p:cap(p,(2.6,.7,-2.1),(3.0,.3,-4.4),.8,.7)),.3)
for q in(1.5,2.0,2.5): f=smin(f,two(P,lambda p,q=q:cap(p,(q,.85,-1.3),(q+.18,.95,-.42-.3*(q!=2.)),.28,.02)),.1)
save('body',f,lo,h,.09,.5,4)
# ---- a hand: palm at the origin, fingers along -z; each finger piece is its own mesh around its joint
lo,hi=(-.75,-.4,-.7),(.75,.4,.95); P,h=box3(lo,hi,130); f=ell(P,(0,0,0),(.56,.26,.56)); f=smin(f,cap(P,(0,.02,.2),(0,.05,.9),.34,.36),.2)
for x in(-.42,-.14,.14,.42): f=smin(f,cap(P,(x,-.04,-.1),(x*1.06,-.04,-.5),.13,.14),.08)
save('palm',f,lo,h,.03,.2,5)
for k,(L,a,b) in enumerate([(.5,.145,.125),(.42,.13,.105),(.34,.11,.02)]): lo,hi=(-.24,-.24,-L-.2),(.24,.24,.22); P,h=box3(lo,hi,70); f=cap(P,(0,0,0),(0,0,-L),a,b); f=smin(f,ell(P,(0,-.02,0),(a*1.22,)*3),.05); save(f'fin{k}',f,lo,h,.018,.12,6+k)
