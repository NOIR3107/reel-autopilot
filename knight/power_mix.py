"""Stereo sound for the episode: voices (tl.json), effects placed on the shots, music -> full.wav"""
import json,glob,os,numpy as np,soundfile as sf,librosa,warnings; warnings.filterwarnings('ignore')
from scipy.signal import fftconvolve,butter,sosfilt
HERE=os.path.dirname(os.path.abspath(__file__)); RP=os.environ.get('REPO','/home/claude/noir3107/reel-autopilot'); SR=48000; TL=dict(fps=30,frames=168,shots=[],lines={}); N=int(TL['frames']/TL['fps']*SR); Z={s['id']:s['f0']/TL['fps'] for s in TL['shots']}; X={s['id']:s['f1']/TL['fps'] for s in TL['shots']}; LN=TL['lines']; L=lambda k:LN[k]['t']; Le=lambda k:L(k)+LN[k]['sec']; clean=lambda a:''.join(c for c in a.lower() if c.isalnum()); W=lambda k,x:next(t for a,t in LN[k]['words'] if clean(a).startswith(x))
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
BO,JU,HI=1.45,2.75,3.30
bed('wind-1',0,5.6,.30,.9); bed('wind-3',0,5.6,.22); at(.25,'thunder-1',.30,.8,cut=2.,out=1.); at(.75,'swish',.35,.8); at(.6,'whoosh-cinematic',.4,.8,cut=1.)
at(BO-.02,'thunder-1',1.0,1.15,cut=3.,out=1.2); at(BO,'impact-bass-1',.9); at(BO,'crash',.45,.8); sub(BO,1.,95,30,1.2)
rz=np.random.default_rng(4)
for a,b,g in((BO+.1,JU,.20),(JU,HI,.26),(HI+.1,5.3,.24)): # crackle: short bursts of filtered noise
    t_=a
    while t_<b: n_=int(rz.uniform(.012,.05)*SR); y=rz.normal(size=n_)*np.exp(-np.arange(n_)/n_*5); y=np.diff(y,prepend=0); at(t_,y/np.abs(y).max(),g*rz.uniform(.4,1.),bus='air',pan=rz.uniform(-.6,.6),f=.0005,out=.004); t_+=rz.exponential(.045)
x=np.arange(int(3.9*SR))/SR; at(BO+.1,sum(np.sign(np.sin(2*np.pi*f*x))*.2 for f in(60,120.6,181))*(.6+.4*np.sin(2*np.pi*13*x)),.05,bus='dry',f=.2,out=.6)
at(JU-.05,'oga_whoosh-1',.8); at(JU+.05,'swish',.7,.7); at(JU+.12,'thunder-1',.5,1.4,cut=.6,out=.3)
at(HI-.02,'thunder-1',1.1,.95,cut=2.3,out=1.); at(HI,'impact-bass-2',1.); at(HI,'impact-bass-1',.9,.8); at(HI+.01,'crash',.6,.7); at(HI+.02,'impactSoft_heavy_000',.9,.6); sub(HI,1.3,100,26,1.8); at(HI+.12,'braam',.5,.8,cut=2.2,out=1.); [at(HI+.55+.17*i,'impactPlate_light_00%d'%i,.35,.7,(-1)**i*.6) for i in range(4)]; [at(HI+.7+.13*i,'impactSoft_medium_00%d'%(i%5),.25,1.2,(-1)**i*.5) for i in range(6)]
def room(d,s=.18,dark=3000,seed=0):
    r=np.random.default_rng(seed); n=int(d*SR); x=np.arange(n)/SR; o=[]
    for c in(0,1): y=r.normal(size=n)*np.exp(-x*6.9/d); y=sosfilt(butter(2,dark,'low',fs=SR,output='sos'),y); y[:int(.012*SR)]=0; o.append(y/np.sqrt((y**2).sum())*s)
    return o
wet=lambda B,R: np.array([B[c]+fftconvolve(B[c],R[c])[:B.shape[1]] for c in(0,1)])
fx=dry+wet(air,room(.7,.16))+wet(hall,room(2.2,.55)); fx=np.tanh(fx*.9)/.9
mix=fx[:,:N]*.8; mix/=max(1,np.abs(mix).max()/.95); mix[:,-int(.4*SR):]*=np.linspace(1,0,int(.4*SR)); sf.write(HERE+'/power.wav',mix.T,SR); print('ok',N/SR,np.abs(mix).max())
