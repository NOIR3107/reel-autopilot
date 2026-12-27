"""Stereo sound for the episode: voices (tl.json), effects placed on the shots, music -> full.wav"""
import json,glob,os,numpy as np,soundfile as sf,librosa,warnings; warnings.filterwarnings('ignore')
from scipy.signal import fftconvolve,butter,sosfilt
HERE=os.path.dirname(os.path.abspath(__file__)); RP=os.environ.get('REPO','/home/claude/noir3107/reel-autopilot'); SR=48000; _n=[('launch',52),('soar',80),('hover',84),('dive',26),('impact',90)]; _c=[sum(a for _,a in _n[:i]) for i in range(5)]; TL=dict(fps=30,frames=332,shots=[dict(id=a,f0=c,f1=c+b) for (a,b),c in zip(_n,_c)],lines={}); N=int(TL['frames']/TL['fps']*SR); Z={s['id']:s['f0']/TL['fps'] for s in TL['shots']}; X={s['id']:s['f1']/TL['fps'] for s in TL['shots']}; LN=TL['lines']; L=lambda k:LN[k]['t']; Le=lambda k:L(k)+LN[k]['sec']; clean=lambda a:''.join(c for c in a.lower() if c.isalnum()); W=lambda k,x:next(t for a,t in LN[k]['words'] if clean(a).startswith(x))
FILES=glob.glob(RP+'/bridge/sfx/*')+glob.glob(RP+'/grandma/sfx/*')+glob.glob(RP+'/stories/*/sfx/*')+glob.glob(RP+'/public/sfx/*'); C={}
def load(n):
    if n not in C: f=[x for x in FILES if os.path.basename(x).rsplit('.',1)[0]==n]; assert f,n; y,_=librosa.load(f[0],sr=SR,mono=True); y,_=librosa.effects.trim(y,top_db=45); C[n]=y/np.abs(y).max()
    return C[n]
dry=np.zeros((2,N+4*SR)); hall=np.zeros((2,N+4*SR)); air=np.zeros((2,N+4*SR)); rg=np.random.default_rng(1)
def at(t,n,g=.5,rate=1.,pan=0.,cut=None,bus='air',f=.01,out=.06):
    y=load(n) if isinstance(n,str) else n
    if rate!=1: y=np.interp(np.arange(0,len(y)-1,rate),np.arange(len(y)),y)
    y=y[:int(cut*SR)].copy() if cut else y.copy(); a=int(min(f*SR,len(y)//2)); b=int(min(out*SR,len(y)//2)); y[:a]*=np.linspace(0,1,a); y[len(y)-b:]*=np.linspace(1,0,b); i=max(0,int(t*SR)); y=y[:N+3*SR-i]; B={'air':air,'hall':hall,'dry':dry}[bus]; B[0,i:i+len(y)]+=y*g*np.sqrt((1-pan)/2)*1.4; B[1,i:i+len(y)]+=y*g*np.sqrt((1+pan)/2)*1.4
def bed(n,a,b,g,rate=1.,f=.25): y=load(n); y=np.tile(y,int(np.ceil((b-a+1)*rate*SR/len(y)))+1); at(a,y,g,rate,cut=b-a,bus='dry',f=f,out=f)
def sub(t,g=.7,f0=78,f1=34,d=.7): x=np.arange(int(d*SR))/SR; at(t,np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-x*9))/SR)*np.exp(-x*5.5),g,bus='dry')
def swing(t,g=.35,p=0.,r=1.): at(t-.12,'swish',g,r,p)
def wood(t,g=.6,p=0.): at(t,'impactWood_medium_00%d'%rg.integers(0,5),g,.9,p); at(t,'impactSoft_medium_00%d'%rg.integers(0,5),g*.7,.9,p)
def step(t,g=.14,p=0.,n='footstep_concrete_00%d'): at(t,n%rg.integers(0,5),g,1.,p)
def cloth(t,g=.2): at(t,'cloth%d'%rg.integers(1,5),g)
T1,T2,T3,T4=Z['soar'],Z['hover'],Z['dive'],Z['impact']; END=X['impact']; UP_=1.02; CO=T2+.42; FC=T2+1.85; HI=T4+.46
def thunder(t,g=1.,r=1.,cut=3.): at(t-.02,'thunder-1',g,r,cut=cut,out=1.)
bed('wind-1',0,T1,.28,.9); bed('wind-1',T1,T2,.62,1.25,.15); bed('wind-3',T1,T2,.45,1.3,.15); bed('wind-1',T2,T3,.40,.95); bed('wind-1',T3,T4,.85,1.6,.08); bed('wind-1',T4,END,.32,.9)
rz=np.random.default_rng(4)
def crackle(a,b,g):
    t_=a
    while t_<b: n_=int(rz.uniform(.012,.05)*SR); y=rz.normal(size=n_)*np.exp(-np.arange(n_)/n_*5); y=np.diff(y,prepend=0); at(t_,y/np.abs(y).max(),g*rz.uniform(.4,1.),bus='air',pan=rz.uniform(-.7,.7),f=.0005,out=.004); t_+=rz.exponential(.035)
crackle(0,UP_,.24); crackle(T1,T2,.20); crackle(T2,FC,.34); crackle(FC,T3,.22); crackle(T3,T4+.4,.22); crackle(HI+.1,END-.4,.26)
def hum(a,b,g,f0=60): x=np.arange(int((b-a)*SR))/SR; at(a,sum(np.sign(np.sin(2*np.pi*f*x))*.2 for f in(f0,f0*2.01,f0*3.02))*(.6+.4*np.sin(2*np.pi*13*x)),g,bus='dry',f=.15,out=.4)
hum(0,UP_,.05); hum(CO,T3,.08,55); hum(HI+.8,END,.055)
thunder(.22,.9,1.15); at(.22,'impact-bass-1',.8); sub(.22,.8); at(.66,'swish',.4,.7); at(.62,'whoosh-cinematic',.5,1.2,cut=.45)
thunder(UP_,1.1,.95); at(UP_,'impact-bass-2',1.); sub(UP_,1.2,110,28,1.4); at(UP_+.01,'crash',.5,.7); at(UP_+.03,'oga_whoosh-1',1.,.8); at(UP_+.25,'whoosh-cinematic',.6,1.3,cut=.8)
at(T1,'whoosh-cinematic',.8,.8,cut=2.2,out=.6); at(T1+.35,'oga_whoosh-2',.7,.8,-.3); at(T1+1.28,'oga_whoosh-1',.8,1.1); at(T1+1.45,'swish',.5,.7); thunder(T1+.5,.35,1.3,1.6); thunder(T1+1.7,.4,1.2,1.4); at(T2-.45,'oga_whoosh-2',.7,1.,.5)
thunder(CO,1.1,1.05); at(CO,'impact-bass-1',1.); sub(CO,1.,95,30,1.2); [thunder(CO+.30*i,.42,1.2+.07*i,1.2) for i in range(1,5)]; at(FC-.3,'whoosh-cinematic',.5,1.6,cut=.4); at(FC,'braam',.55,.8,cut=1.2,out=.4); sub(FC,.8)
at(T3-.05,'oga_whoosh-1',1.,.7); at(T3,'whoosh-cinematic',.9,1.2,cut=1.3)
thunder(HI,1.3,.85,3.); at(HI,'impact-bass-2',1.2); at(HI,'impact-bass-1',1.,.75); at(HI+.01,'crash',.8,.6); at(HI+.02,'impactSoft_heavy_000',1.,.55); sub(HI,1.6,110,24,2.2); at(HI+.12,'braam',.6,.7,cut=2.3,out=1.); [thunder(HI+.10+.07*i,.30,1.4+.08*i,.9) for i in range(6)]; [at(HI+.5+.15*i,'impactPlate_light_00%d'%(i%5),.35,.7,(-1)**i*.6) for i in range(6)]; [at(HI+.7+.12*i,'impactSoft_medium_00%d'%(i%5),.25,1.2,(-1)**i*.5) for i in range(7)]; at(HI+1.0,'whoosh-cinematic',.4,.7,cut=1.6)
def room(d,s=.18,dark=3000,seed=0):
    r=np.random.default_rng(seed); n=int(d*SR); x=np.arange(n)/SR; o=[]
    for c in(0,1): y=r.normal(size=n)*np.exp(-x*6.9/d); y=sosfilt(butter(2,dark,'low',fs=SR,output='sos'),y); y[:int(.012*SR)]=0; o.append(y/np.sqrt((y**2).sum())*s)
    return o
wet=lambda B,R: np.array([B[c]+fftconvolve(B[c],R[c])[:B.shape[1]] for c in(0,1)])
fx=dry+wet(air,room(.7,.16))+wet(hall,room(2.2,.55)); fx=np.tanh(fx*.9)/.9
mix=fx[:,:N]*.8; mix/=max(1,np.abs(mix).max()/.95); mix[:,-int(.35*SR):]*=np.linspace(1,0,int(.35*SR)); sf.write(HERE+'/flight.wav',mix.T,SR); print('ok',N/SR,np.abs(mix).max())
