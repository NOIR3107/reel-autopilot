import numpy as np, math
from scipy.signal import butter,sosfiltfilt
from scipy.io import wavfile
FPS,D=60,11.0;N=int(FPS*D)
mv=[(.20,1.00,0,1),(1.95,2.65,1,0),(5.55,6.35,0,1),(9.45,10.20,1,0)]
taps=[3.25,8.10]                                              # weather on, weather off
sm=lambda x:(lambda c:c*c*(3-2*c))(min(1,max(0,x)))
def press(t): return max(sm((t-T+.14)/.12)*sm((T+.16-t)/.14) for T in taps)
def wet(t): return sm((t-taps[0]-.05)/1.1)*sm((taps[1]+1.0-t)/1.0)
def cl(t):
    if t<taps[0]: return 0
    if t<taps[1]: u=t-taps[0]; return 1-math.exp(-6.5*u)*math.cos(9*u)
    return 1-sm((t-taps[1])/.42)
def ease(x): return x*x*x*(x*(6*x-15)+10)
def pos(t):
    v=0
    for a,b,p,q in mv:
        if t<a: break
        if t<b: v=p+(q-p)*ease((t-a)/(b-a))
        else: u=t-b; v=q+(1 if q==0 else -1)*.022*math.sin(13*u)*math.exp(-7*u)
    return v
ns=[pos(i/FPS) for i in range(N)]
with open('params.txt','w') as f:
    for i,n in enumerate(ns):
        t=i/FPS; w=[(t-(b-.05))%D for a,b,p,q in mv]+[(t-T)%D for T in taps]          # wrapped, so the last ripple carries over the loop
        f.write(f"{t:.4f} {n:.5f} {press(t):.4f} "+' '.join(f"{x:.4f}" for x in w)+f" {wet(t):.4f} {cl(t):.4f} {pos(max(0,t-.07)):.5f}\n")
SR=48000;L=int(SR*D);tt=np.arange(L)/SR;n=np.interp(tt,np.arange(N+1)/FPS,ns+[ns[0]]);rng=np.random.default_rng(2);out=np.zeros((L,2))
def add(s,t0,g,pan=0):
    i=(np.arange(len(s))+int(t0*SR))%L; np.add.at(out[:,0],i,s*g*math.cos((pan+1)*math.pi/4)); np.add.at(out[:,1],i,s*g*math.sin((pan+1)*math.pi/4))
def bell(fr,d=2.4,k=2.2): x=np.arange(int(d*SR))/SR; return np.exp(-x*k)*np.minimum(1,x/.006)*np.minimum(1,(d-x)/.1)*(np.sin(2*np.pi*fr*x)+.22*np.sin(2*np.pi*fr*2.76*x)*np.exp(-x*9)+.12*np.sin(2*np.pi*fr*2*x))
def bp(lo,hi,z): return sosfiltfilt(butter(2,[lo,hi],'bp',fs=SR,output='sos'),np.tile(z,3))[L:2*L]
sp=np.abs(np.gradient(n)*SR);sp=np.convolve(np.r_[sp[-1500:],sp,sp[:1500]],np.ones(2401)/2401,'same')[1500:-1500]
wn=rng.normal(size=L);air=bp(260,1100,wn)*np.clip(sp/2.2,0,1)+bp(2200,5200,wn)*.25*np.clip(sp/2.6,0,1)**2;pan=n-.5
out[:,0]+=air*.26*np.cos((pan+1)*np.pi/4);out[:,1]+=air*.26*np.sin((pan+1)*np.pi/4)
for a,b,p,q in mv:
    x=np.arange(int(.32*SR))/SR;add(np.exp(-x*20)*np.sin(2*np.pi*(72*x+2.1*(1-np.exp(-x*42)))),b-.05,.75,.4*(2*q-1))
    x=np.arange(int(.05*SR))/SR;add(np.exp(-x*160)*np.sin(2*np.pi*1500*x),b-.05,.22,.4*(2*q-1))
    for i,f in enumerate([440,554.37,659.26] if q==0 else [329.63,415.3,493.88]): add(bell(f),b-.05+i*.075,.13,(i-1)*.4)
P=lambda fs:sum(np.sin(2*np.pi*round(f*D)/D*tt+i)*(1+.35*np.sin(2*np.pi*(i%3+1)/D*tt)) for i,f in enumerate(fs))/len(fs)
for T,fs in zip(taps,([587.33,739.99],[739.99,880])):
    x=np.arange(int(.07*SR))/SR;add(np.exp(-x*110)*np.sin(2*np.pi*620*x),T,.35,.4*(1 if T>5 else -1))
    for i,f in enumerate(fs): add(bell(f,1.6,3.4),T+.03+i*.09,.09,i*.5-.25)
W=np.array([wet(x) for x in np.arange(N+1)/FPS]);W=np.interp(tt,np.arange(N+1)/FPS,W)
for c in (0,1): zz=rng.normal(size=L);out[:,c]+=(bp(900,3800,zz)*.050+bp(4200,9000,zz)*.022)*W   # rain bed
for _ in range(420):                                          # single drops
    T=rng.uniform(0,D-.1)
    if rng.random()<wet(T): f=rng.uniform(900,2600);x=np.arange(int(.05*SR))/SR;add(np.exp(-x*95)*np.sin(2*np.pi*(f*x+f*4*x*x)),T,rng.uniform(.012,.05),rng.uniform(-.9,.9))
out+=(P([110,164.8,220,277.2,329.6])*(1-n)+P([92.5,138.6,164.8,220,277.2])*n)[:,None]*.17
rev=sum(np.roll(out,int(d*SR),0)[:,::s]*g for d,g,s in((.037,.32,1),(.071,.28,-1),(.113,.24,1),(.173,.19,-1),(.257,.14,1),(.371,.10,-1),(.523,.06,1)))
out=np.tanh((out+rev*.7)*1.3);out*=.82/np.abs(out).max();wavfile.write('audio.wav',SR,(out*32767).astype(np.int16))
assert abs(pos(D))<2e-3 and wet(0)==wet(D)==cl(0)==cl(D)==0
