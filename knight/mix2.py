"""Stereo sound for episode 2: voices (tl2.json), effects placed on the shots, music -> full.wav"""
import json,glob,os,numpy as np,soundfile as sf,librosa,warnings; warnings.filterwarnings('ignore')
from scipy.signal import fftconvolve,butter,sosfilt
HERE=os.path.dirname(os.path.abspath(__file__)); RP=os.environ.get('REPO','/home/claude/noir3107/reel-autopilot'); SR=48000; TL=json.load(open(HERE+'/tl2.json')); N=int(TL['frames']/TL['fps']*SR); Z={s['id']:s['f0']/TL['fps'] for s in TL['shots']}; X={s['id']:s['f1']/TL['fps'] for s in TL['shots']}; LN=TL['lines']; L=lambda k:LN[k]['t']; Le=lambda k:L(k)+LN[k]['sec']; clean=lambda a:''.join(c for c in a.lower() if c.isalnum()); W=lambda k,x:next(t for a,t in LN[k]['words'] if clean(a).startswith(x))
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
M=TL['mus']; BT=M['beat']; BAR=4*BT; bt=lambda m,n=0:M[m]+n*BT; snap=lambda m,t:bt(m,np.ceil((t-bt(m))/BT-.05))
def body(t,g=.8,p=0.,r=.9): at(t,'impactSoft_heavy_00%d'%rg.integers(0,5),g,r,p)
def whoomp(t,g=.6,p=0.,r=1.): at(t,'poof',g,.75*r,p); at(t,'whoosh-cinematic',g*.55,1.7*r,p,cut=.8,out=.4)
def fire(a,b,g=.2): bed('bu_cooking-2',a,b,g*.9,.8); bed('wind-2',a,b,g*.5,.6)
def smash(t,g=.8,p=0.): at(t,'crate',g*.8,.95,p); at(t,'crash',g*.4,1.1,p); [wood(t+.05*i,g*.5,p) for i in range(3)]; at(t+.03,'impactGlass_light_001',g*.5,1.,p); at(t+.2,'roll',g*.25,1.,p,cut=.9)
# tavern
H=Z['punch']+.30; bed('crowd-1',0,L('gr0')-.1,.20); at(H-.17,'swish',.8,.9); at(H,'bonk',.8,.8); body(H,1.); at(H,'impact-bass-1',.85); sub(H,1.); at(H+.15,'oga_whoosh-2',.5,.9,-.3); smash(H+.80,.95,-.5); body(H+.84,.8,-.5); at(H+.5,'yelp',.25,.9,-.3)
[(at(f,'pot',.55+.4*(i==2),(1.35,1.2,.7)[i]),at(f,'bonk',.35+.45*(i==2),(1.4,1.25,.8)[i]),at(f+.55,'impactGlass_light_001' if i<2 else 'impactWood_medium_002',.3)) for i,f in enumerate((Z['floor']+.78,W('n1','i')-.16,Le('n1')+.02))]; body(Le('n1')+.02,.6); at(Z['floor']+.1,'creak1',.22,1.2)
z=Z['grubup']; body(z+.06,.55); wood(L('gr0')+.05,.7); body(W('gr0','drinks')+.35,.5); bed('crowd-1',z,X['mock'],.10)
H=Le('rf0')+.22; at(H-.12,'swish',.75,.85); at(H+.15,'oga_whoosh-1',.45,1.1); at(H+.84,'fall',.7); body(H+.86,.95); wood(H+.88,.7); sub(H+.86,.4); at(L('rf0')-.1,'cloth2',.3)
at(Le('gr1')-.1,'laugh-1',.60,.85,.2,cut=1.1,out=.4); at(Le('gr1')-.1,'bu_laugh-1',.35,.9,-.4,cut=1.1,out=.4)
z=Z['hand']; cloth(z+.1,.35); cloth(z+.5,.25); a=W('tm1','forgets'); at(a+.35,'wind-3',.22,.7,cut=1.6,f=.5,out=.8); sub(a+.40,.30,60,38,1.)
bed('crowd-1',Z['round2'],X['bump'],.22)
for i in range(1,24):
    h=bt('round',i)
    if h<X['round2']: p=(-1)**i*.12; swing(h,.3,p,1.1); body(h,.85,p,.8); at(h,'slap',.35,.8,p); at(h+.03,'spring',.10,.8,p)
J=snap('round',L('n4')+.25); swing(J,.3); body(J,.8); at(J+.04,'spring',.35,.8); at(J+.3,'swish',.2,1.1); H=snap('round',Le('n4')+.10); at(H-.30,'creak1',.15,.7); at(H-.12,'oga_whoosh-1',.28); at(H,'impact-bass-2',1.); at(H,'bonk',.7,.7); body(H,1.); sub(H,1.1,95,28,1.); at(H+.04,'spring',.45,.7); at(H+.18,'oga_whoosh-2',.6,.9,.4); smash(H+.66,1.,.5); at(H+.75,'crowd-1',.6,1.05,cut=2.2,out=1.); at(Z['disgust']+.05,'pop',.15)
# training
z=Z['day1']; bed('oga_forest-2',z,Z['road'],.12); bed('bird-2',z,Z['day30'],.10); at(z-.05,'whoosh-short',.25); [step(z+.18+.41*i,.20) for i in range(3)]; H=W('n6','lost')-.15; swing(H,.5); wood(H,.8); at(H+.05,'ratchet',.20,1.6,cut=.5); at(H+.42,'bonk',.95,.9); body(H+.42,.8); at(H+.87,'fall',.6); body(H+.87,.7)
z=Z['day30']; at(z-.05,'whoosh-short',.22); at(z+.62,'bonk',.8,.55); body(z+.62,.8,0,.6); at(z+.70,'whoosh-cinematic',.4,.55,cut=2.,out=.8); at(z+.2,'ratchet',.15,.8,cut=.8)
z=Z['day90']; at(z-.05,'whoosh-short',.22); T0=bt('turn')
for i,h in enumerate((T0,T0+2*BT)): swing(h,.6); wood(h,1.); body(h,.6); sub(h,.4)
h=T0+4*BT; swing(h,.8); at(h,'wood_chop-3',1.); at(h,'impact-bass-1',.8); smash(h,1.,.2); sub(h,1.); at(h+.95,'pot',.6,1.,.6); at(h+1.15,'pot',.25,1.3,.6)
z=Z['scarf']; cloth(z+.3,.30); cloth(z+.8,.25); cloth(z+1.3,.2); at(L('tm4')-.30,'chime',.10,.6)
# the road
fire(Z['road'],Z['cuts']+BT*6,.30); fire(Z['cuts']+BT*6,X['fear2'],.14); z=Z['road']; whoomp(z+.1,.3); [at(z+.2+.5*i,'paper',.2,1.+.1*i,(-1)**i*.4,cut=.4) for i in range(5)]; z=Z['letter']; at(z+.02,'page',.3); whoomp(z+.75,.4,0,.8); whoomp(Z['sacl']+.1,.22); sub(L('ra1')-.05,.35,60,38,.9); sub(L('sa1')-.20,.4,55,32,1.2)
# the fight
for i in range(1,9):
    h=bt('fight',i); p=(-1)**i*.3
    if h<X['burn1']: whoomp(h-.30,.5,.4,1.15); at(h,'poof',.75,.7,p); body(h,.6,p,.7); at(h-.05,'swish',.35,1.1,p); sub(h,.45,70,36,.4)
z=Z['burn2']; H=snap('fight',z+.35); K=H+2*BT; whoomp(H-.3,.5,.4); wood(H,.8); whoomp(H+.05,.6); whoomp(K-.35,.9,.2,.7); at(K,'impact-bass-2',1.); at(K,'crash',.35,.7); body(K,1.); sub(K,1.1,95,28,1.2); body(K+.6,.8,-.3); at(K+.62,'fall',.25)
z=Z['down']; [(sub(z+.1+.95*i,.20,60,38,.35),sub(z+.34+.95*i,.13,55,36,.3)) for i in range(2)]
z=Z['wake']; at(z+.05,'sparkle',.2,.7); at(z+.5,'whoosh-cinematic',.4,.6,cut=.9,f=.6,out=.1); IG=z+1.40; at(IG,'impact-bass-1',.75); whoomp(IG-.10,.7,0,.6); sub(IG,.8,90,30,.45); at(IG,'thunder-1',.25,1.2,cut=.7,out=.4)
g=Le('ra3')-.05; at(Z['myturn']+.02,'wind-1',.12,1.4,cut=1.,f=.2,out=.3)
z=Z['cuts']
for h,k in((z+BT,.8),(z+3*BT,.95)): swing(h,.8,0,.8); whoomp(h-.05,.8); at(h,'clang',.45,.7); at(h+.02,'poof',.8,.6,.3); sub(h,.7); at(h,'whip',.3,.8)
h=z+6*BT; at(h-.75,'oga_whoosh-2',.7,.7); swing(h,1.,0,.7); at(h,'impact-bass-2',1.2); at(h,'thunder-1',.9,1.,cut=3.5,out=2.); at(h,'crash',.5,.7); whoomp(h,1.,0,.5); sub(h,1.3,100,26,1.8); smash(h+.62,.8,.5); body(h+.75,.8,.5); at(h+.1,'zap' if False else 'sting',.0) if False else 0
z=Z['ask']; fire(z,X['fear2'],.10); at(z+.1,'cloth2',.25); step(z+.3,.3); a=W('sa2','awake'); [(sub(Z['fear']+3.2+.95*i,.38,60,38,.35),sub(Z['fear']+3.44+.95*i,.25,55,36,.3)) for i in range(4)]; at(Le('sa2')+.05,'braam',.40,.7,cut=2.6,out=1.6)
z=Z['darkman']; at(z,'whoosh-cinematic',.3,.7,cut=1.2,out=.6); at(z+.1,'wind-3',.35,.7,cut=2.8,f=.3,out=.5); [at(z+.6+.22*i,'scratch',.10,1.3+.1*(i%3),cut=.2) for i in range(9)]; z=Z['thief']; at(z+.05,'paper',.25,.9,cut=.5); cloth(z+.75,.35); at(z+1.32,'wind-3',.35,.7,cut=1.4,f=.3,out=.5); sub(z+1.32,.6,60,32,1.2)
bk=M['end']; at(bk,'impact-bass-2',.8); sub(bk,.9,90,28,1.4); at(bk,'crash',.25,.6)
def room(d,s=.18,dark=3000,seed=0):
    r=np.random.default_rng(seed); n=int(d*SR); x=np.arange(n)/SR; o=[]
    for c in(0,1): y=r.normal(size=n)*np.exp(-x*6.9/d); y=sosfilt(butter(2,dark,'low',fs=SR,output='sos'),y); y[:int(.012*SR)]=0; o.append(y/np.sqrt((y**2).sum())*s)
    return o
wet=lambda B,R: np.array([B[c]+fftconvolve(B[c],R[c])[:B.shape[1]] for c in(0,1)])
fx=dry+wet(air,room(.7,.16))+wet(hall,room(2.2,.55)); fx=np.tanh(fx*.9)/.9
V=os.environ.get('VO','/home/claude/voices/knight2/'); vo=np.zeros((2,N+4*SR)); act=np.zeros(N+4*SR); RMS=.105
for k,l in LN.items():
    y,_=librosa.load(V+k+'.wav',sr=SR); q=sosfilt(butter(2,75,'high',fs=SR,output='sos'),y); e=np.abs(q)>.03*np.abs(q).max(); q=q/np.sqrt((q[e]**2).mean())*RMS*(1.12 if k in('ra2','n11','n4','n10') else 1.); q=np.tanh(q*2.1)/2.1*1.06; i=int(l['t']*SR); R=room(1.9,.42) if k in('ra2',) else room(.45,.10,4500,2) if k[0]!='n' else None; pan={'gr':.12,'rf':-.12,'tm':.10,'sa':.14,'ra':-.10}.get(k[:2],0)
    for c in(0,1): s=q*np.sqrt(1+(pan if c else -pan)); s=np.concatenate([s,np.zeros(int(1.5*SR))]); s=s+fftconvolve(s,R[c])[:len(s)] if R else s; vo[c,i:i+len(s)]+=s[:vo.shape[1]-i]
    act[i:i+len(q)]=1
kk=int(.12*SR); duck=np.convolve(act,np.hanning(2*kk)/np.hanning(2*kk).sum(),'same')
mu=np.zeros((2,N+4*SR))
def song(n,a,b,g,off=0.,fi=.05,fo=.6):
    y,_=librosa.load(next(p for p in(f'{RP2}/voice/knight2-music/{n}.mp3',f'{HERE}/music/{n}.mp3') if os.path.exists(p)),sr=SR,mono=False); y=np.atleast_2d(y); y=np.vstack([y,y]) if len(y)==1 else y; r=np.sqrt(np.convolve((y**2).mean(0),np.ones(2400)/2400,'same')); st=int(np.argmax(r>.06*r.max())); y=y[:,st+int(off*SR):]; m=int((b-a)*SR); y=y[:,:m]; y=y/np.sqrt((y**2).mean())*.075*g; e=np.ones(y.shape[1]); i1,i2=int(fi*SR),int(fo*SR); e[:i1]=np.linspace(0,1,i1); e[-i2:]*=np.linspace(1,0,i2); i=int(a*SR); mu[:,i:i+y.shape[1]]+=y*e

RP2='/home/claude/reel-autopilot'; sys_=__import__('sys'); sys_.path.insert(0,HERE); import phonk
def beatz(plan,at_,g,cut=None,fi=.004,fo=.05):
    """phonk sections placed so that the first bar starts at at_; cut = stop dead at that time"""
    y=phonk.track(plan); y=y[:,:int((cut-at_)*SR)] if cut else y; y=y/np.sqrt((y[:,:int(sum(b for _,b in plan)*BAR*SR)]**2).mean())*.105*g; n1,n2=int(fi*SR),int(fo*SR); y=y.copy(); y[:,:n1]*=np.linspace(0,1,n1); y[:,-n2:]*=np.linspace(1,0,n2); i=int(at_*SR); y=y[:,:mu.shape[1]-i]; mu[:,i:i+y.shape[1]]+=y
HAVE=lambda n: os.path.exists(f'{RP2}/voice/knight2-music/{n}.mp3')
beatz([('drop',2)],M['hook'],.95,cut=Z['floor']+.02,fo=.02)                       # hit -> phonk -> dead silence on his face
song('tavern2' if HAVE('tavern2') else 'tavern',Z['grubup']+.1,Z['forget']+.9,.55,fi=.1,fo=1.0)
beatz([('build',1)],M['round']-BAR,.62); HB=snap('round',Le('n4')+.10)
beatz([('drop',4),('end',1)] if False else [('drop',4),('drop2',2)],M['round'],1.,cut=Z['disgust']-.02,fo=.03)
beatz([('intro',1),('build',4)],M['turn']-5*BAR,.52); beatz([('drop2',2),('end',1)],M['turn'],1.05,cut=Z['scarf']+.9,fo=.8)
song('kids-meadow',Z['scarf']+.2,Z['road']+.1,.50,fi=.4,fo=.8)
song('letters' if HAVE('letters') else 'vow',Z['road'],M['fight']+.05,.80,fi=.4,fo=.4); beatz([('build',2)],M['fight']-2*BAR,.75,fi=.8)
beatz([('drop',4)],M['fight'],1.05,cut=Z['down']-.15,fo=.25); beatz([('break',2)],Z['down'],.30,cut=Z['myturn'],fi=.3,fo=.1); beatz([('build',1)],L('ra3')-.12-BAR,.45,cut=L('ra3')-.12,fo=.03)
beatz([('drop2',2),('end',1)],M['cuts'],1.15,cut=Z['ask']+.4,fo=.5)
song('letters' if HAVE('letters') else 'vow',Z['ask'],bk+.02,.70,fi=.5,fo=.03); beatz([('drop',4)],bk,.80,cut=N/SR,fo=.3)
mix=vo+fx*.56*(1-.66*duck)+mu*(1-.74*duck); mix=mix[:,:N]; pk=np.abs(mix).max(0); w=int(.004*SR); env=np.maximum.reduceat(pk,np.arange(0,N,w)).repeat(w)[:N]; env=np.maximum(np.convolve(env,np.hanning(6*w)/np.hanning(6*w).sum(),'same'),pk*.9); mix*=np.minimum(1,.80/np.maximum(env,1e-6)); mix[:,-int(.25*SR):]*=np.linspace(1,0,int(.25*SR)); sf.write(HERE+'/full2.wav',mix.T,SR)
on=act[:N]>0; r_=lambda x:np.sqrt((x**2).mean()); print('length %.2f'%(N/SR),'voice over the rest %.1f dB'%(20*np.log10(r_(vo[:,:N][:,on])/r_((mix-vo[:,:N])[:,on]))))
