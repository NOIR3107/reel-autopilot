"""Stereo sound for the episode: voices (tl.json), effects placed on the shots, music -> full.wav"""
import json,glob,os,numpy as np,soundfile as sf,librosa,warnings; warnings.filterwarnings('ignore')
from scipy.signal import fftconvolve,butter,sosfilt
HERE=os.path.dirname(os.path.abspath(__file__)); RP=os.environ.get('REPO','/home/claude/noir3107/reel-autopilot'); SR=48000; TL=json.load(open(HERE+'/tl.json')); N=int(TL['frames']/TL['fps']*SR); Z={s['id']:s['f0']/TL['fps'] for s in TL['shots']}; X={s['id']:s['f1']/TL['fps'] for s in TL['shots']}; LN=TL['lines']; L=lambda k:LN[k]['t']; Le=lambda k:L(k)+LN[k]['sec']; clean=lambda a:''.join(c for c in a.lower() if c.isalnum()); W=lambda k,x:next(t for a,t in LN[k]['words'] if clean(a).startswith(x))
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
z=Z['clash']; H=z+.92; bed('crowd-1',0,X['box'],.34); bed('crowd',0,X['look1'],.20,1.); [step(z+.10+.21*i,.30,(-1)**i*.5) for i in range(4)]; [at(z+.05+.21*i,'impactPlate_light_00%d'%(i%5),.20,.8,(-1)**i*.5) for i in range(5)]
at(H-.16,'swish',.6); at(H,'clang',.95,1.); at(H,'bh_clang-1',.5,.8); at(H,'impact-bass-1',.55); sub(H,.9); at(H+.02,'crash',.35,1.1); at(z+1.72,'impactSoft_heavy_000',.9,.8,.5); at(z+1.72,'crate',.45,.8,.5); [at(z+1.72+.07*i,'impactPlate_light_00%d'%(i%5),.35,.7+.1*i,.5) for i in range(5)]; at(z+2.27,'bh_clang-2',.40,1.3,-.5); at(z+1.95,'crowd-1',.75,1.05,cut=3.2,out=1.5); at(Z['box']+.1,'harp',.30)
z=Z['meet0']; bed('oga_forest-2',z,X['ribbon'],.16); bed('bird-2',z,X['ribbon'],.13); at(z-.02,'whoosh-cinematic',.30,1.2,cut=1.); hs=[.62,1.55,W('n2','losing')-z+.12]; [(swing(z+h),wood(z+h,.55+.1*i,.2)) for i,h in enumerate(hs)]; b=W('n2','bag')-.05; at(b-.35,'bu_creak1' if False else 'creak1',.35,1.4); at(b-.12,'oga_whoosh-1',.4); at(b,'bonk',.75); at(b,'impactSoft_heavy_002',.6); at(b+.15,'spring',.28)
z=Z['peek']; at(z+.02,'oga_leaves-1',.45,1.2,cut=.5); at(z+.05,'pop',.25)
z=Z['battle']; cloth(z+.05,.35); k=Le('kw1')+.42; swing(k,.5); wood(k,.9,.1); sub(k,.35); at(k+.02,'oga_whoosh-2',.5); at(k+.30,'bonk',.95,.9); at(k+.30,'impactSoft_heavy_001',.8); at(k+.32,'yelp',.30,1.25) if 'yelp' else 0; at(k+.72,'fall',.6); at(k+.72,'impactSoft_heavy_004',.7,.9,-.3); at(k+.9,'creak2',.25,1.3)
giggle=load('laugh-2'); at(Z['laugh']+.02,giggle,.42,1.45,.1,cut=1.5,out=.3); at(Z['stare'],'harp',.42); at(Z['stare']+.5,'sparkle',.2)
z=Z['vow']; at(z+.05,'spring',.22,1.3); cloth(z+.1,.3); step(z+.36,.3); at(W('kr2','marry')-.25,'swish',.25); at(L('kw2')-.1,'pop',.12); swing(L('kr3')+.45,.3)
z=Z['ribbon']; cloth(z+.4,.45); cloth(z+.8,.35); g=L('kw3')+.95; at(g-.05,'sparkle',.40); at(g,'chime',.32,.8); at(g,'harp',.25,1.2)
for s,hh in (('grow1',[.42,1.12,1.82,2.5]),('grow2',[.38,1.02]),('grow3',[.55,1.45,2.3])):
    for i,h in enumerate(hh):
        if Z[s]+h<X[s]+.1: swing(Z[s]+h,.4); wood(Z[s]+h,.62,.15)
bed('wind-1',Z['grow2'],X['grow2'],.35); bed('oga_forest-2',Z['grow1'],X['grow6'],.12); [at(Z[s]-.10,'whoosh-short',.22) for s in('grow2','grow3','grow4','grow5','grow6')]
h=next((t for a,t in LN['n6']['words'] if a.lower().startswith('didn')),W('n6','make')-.2)-.02; at(h-.2,'whoosh-cinematic',.4,1.6,cut=.6); at(h,'swish',.8,.85); at(h+.02,'wood_chop-3',.9); at(h+.02,'bu_twig_snap-1',.7); sub(h,.5); at(h+.62,'pot',.7,1.,.4); at(h+.62,'impactSoft_heavy_003',.8,.8,.4); at(h+.85,'pot',.25,1.3,.5)
z=Z['knight1']; bed('fire' if False else 'wind-2',z,X['ring'],.05); a=L('king0'); at(a+.30,'bh_clang-2',.30,1.5,bus='hall'); at(a+.75,'bh_clang-1',.24,1.6,bus='hall'); at(a+1.95,'crowd-1',.42,1.,cut=2.4,bus='hall',out=1.2); at(a+2.0,'clap',.5,bus='hall'); at(Z['ring']+.95,'bu_ding-1',.32,1.3); at(Z['ring']+.05,'whoosh-cinematic',.22,.8,cut=1.4)
z=Z['night1']; crick=lambda d: (lambda x: np.sin(2*np.pi*4300*x)*(np.sin(2*np.pi*31*x)>.2)*(np.sin(2*np.pi*1.25*x)>.1)*.5)(np.arange(int(d*SR))/SR); at(z,crick(X['beg']-z),.045,bus='dry',f=.6,out=.8,pan=-.4); at(z+.2,crick(X['beg']-z-.2),.03,1.13,bus='dry',f=.6,out=.8,pan=.5); [at(z+.2+.41*i,'oga_leaves-1',.20,1.1,-.4+.05*i,cut=.22) for i in range(7)]; bed('wind-3',z,X['beg'],.07)
z=Z['racl']; at(z+.42,'cloth2',.25); at(z+.80,'oga_leaves-3',.35,1.2,cut=.5); [at(Z['beg']+(x),'cloth3',.22) for x in(L('wa2')-Z['beg']+.55,L('ra2')-Z['beg']+1.9)]
z=Z['gate1']; bed('rain-1',z,X['leave'],.50,1.,.5); bed('rain-3',z,X['leave'],.28,1.,.5); at(z+.15,'bu_bell-1',.30,.55,.3); at(z+1.75,'bu_bell-1',.26,.55,.3); at(z+3.35,'bu_bell-1',.22,.55,.3); at(Z['medal']+.3,'thunder-1',.30,.9,cut=5.,out=2.); at(Z['medal']+.92,'chains',.30,1.4,cut=.4); at(Z['medal']+.95,'bu_ding-1',.22,1.); [step(Z['leave']+.28+.56*i,.42-.03*i) for i in range(8)]; [at(Z['leave']+.28+.56*i,'splash-2',.12,1.6,cut=.25) for i in range(8)]
z=Z['tavern1']; bed('crowd-1',z,L('t20')-.3,.22,.92); bed('oga_dishes-1',z,L('t20')-.3,.10); nn=[t for a,t in LN['rf0']['words'] if a.lower().startswith('ninety')][-1]+.05; at(nn,'impactWood_medium_002',1.,.7); at(nn,'impactSoft_heavy_000',.8,.8); sub(nn,.5); at(nn+.03,'splash-3',.35,1.4,cut=.6); at(nn+.05,'impactGlass_light_001',.3); at(L('t10')+.1,'laugh-1',.60,1.,-.4,cut=3.,out=.8); at(L('t10')+.9,'bu_laugh-1',.42,.95,.5,cut=3.,out=.8); bed('bh_hiss-1' if False else 'cooking' if False else 'bu_cooking-2',z,X['drop'],.05)
m=W('t20','murder'); at(m+.38,'braam',.42,.8,cut=3.,out=1.5); sub(m+.36,.6); z=Z['drop']; at(z+1.17,'bh_clang-1' if False else 'crate',.45,1.3); at(z+1.17,'impactWood_medium_004',.9,.8); at(z+1.19,'splash-4',.45,1.2,cut=.9); at(z+1.5,'roll',.18,1.,cut=1.2)
for i in range(7): t=z+1.5+.92*i; (sub(t,.40,60,38,.35),sub(t+.24,.26,55,36,.3)) if t<X['end']-1.6 else 0
z=Z['under1']; at(z+.45,'sparkle',.35,.6); at(z+.5,'chime',.3,.5); x=np.arange(int(3.2*SR))/SR; at(z+.55,sum(np.sin(2*np.pi*f*x+np.sin(2*np.pi*.7*x+i)) for i,f in enumerate((110,164.8,220,277.2)))*np.minimum(1,x/1.5)*.25,.12,bus='dry',out=.4); z=Z['end']; at(z+.02,'swish',.4,.7); at(z+.70,'whoosh-cinematic',.4,.9,cut=1.6); at(Z['note'],'wind-3',.25,.8,cut=X['note']-Z['note'],f=1.,out=.5); sub(W('t21','you')-.1,.5); at(Z['list']+.02,'whoosh-cinematic',.4,.7,cut=1.6); at(Z['list']+.1,'oga_leaves-3',.3,.8,cut=.8); at(W('n11','hundred')+.25,'braam',.42,.7,cut=3.,out=1.5); bk=Le('n11')+1.0; at(bk,'impact-bass-2',.9); sub(bk,1.,90,28,1.6); at(bk,'crash',.25,.6)
if 'n12' in LN: bed('wind-3',bk,N/SR,.30,.8); at(W('n12','or')-.22,'impact-bass-1',.30); [(sub(bk+.9+1.0*i,.42,60,38,.35),sub(bk+1.14+1.0*i,.28,55,36,.3)) for i in range(3)]; at(L('n12')+1.5,'sparkle',.18,.6)
def room(d,s=.18,dark=3000,seed=0):
    r=np.random.default_rng(seed); n=int(d*SR); x=np.arange(n)/SR; o=[]
    for c in(0,1): y=r.normal(size=n)*np.exp(-x*6.9/d); y=sosfilt(butter(2,dark,'low',fs=SR,output='sos'),y); y[:int(.012*SR)]=0; o.append(y/np.sqrt((y**2).sum())*s)
    return o
wet=lambda B,R: np.array([B[c]+fftconvolve(B[c],R[c])[:B.shape[1]] for c in(0,1)])
fx=dry+wet(air,room(.7,.16))+wet(hall,room(2.2,.55)); fx=np.tanh(fx*.9)/.9
V=os.environ.get('VO','/home/claude/voices/knight1/'); vo=np.zeros((2,N+4*SR)); act=np.zeros(N+4*SR); RMS=.105
for k,l in LN.items():
    y,_=librosa.load(V+k+'.wav',sr=SR); q=sosfilt(butter(2,75,'high',fs=SR,output='sos'),y); e=np.abs(q)>.03*np.abs(q).max(); q=q/np.sqrt((q[e]**2).mean())*RMS*(1.12 if k in('kw3','wa1','wa0','ra1','rf1') else 1.); q=np.tanh(q*2.1)/2.1*1.06; i=int(l['t']*SR); R=room(1.9,.42) if k in('king0','ra0') else room(.45,.10,4500,2) if k[0]!='n' else None; pan={'kw':.16,'kr':-.16,'wa':.12}.get(k[:2],0)
    for c in(0,1): s=q*np.sqrt(1+(pan if c else -pan)); s=np.concatenate([s,np.zeros(int(1.5*SR))]); s=s+fftconvolve(s,R[c])[:len(s)] if R else s; vo[c,i:i+len(s)]+=s[:vo.shape[1]-i]
    act[i:i+len(q)]=1
kk=int(.12*SR); duck=np.convolve(act,np.hanning(2*kk)/np.hanning(2*kk).sum(),'same')
mu=np.zeros((2,N+4*SR))
def song(n,a,b,g,off=0.,fi=.05,fo=.6):
    y,_=librosa.load(f'{HERE}/music/{n}.mp3',sr=SR,mono=False); y=np.atleast_2d(y); y=np.vstack([y,y]) if len(y)==1 else y; r=np.sqrt(np.convolve((y**2).mean(0),np.ones(2400)/2400,'same')); st=int(np.argmax(r>.06*r.max())); y=y[:,st+int(off*SR):]; m=int((b-a)*SR); y=y[:,:m]; y=y/np.sqrt((y**2).mean())*.075*g; e=np.ones(y.shape[1]); i1,i2=int(fi*SR),int(fo*SR); e[:i1]=np.linspace(0,1,i1); e[-i2:]*=np.linspace(1,0,i2); i=int(a*SR); mu[:,i:i+y.shape[1]]+=y*e
song('hook-arena',0,Z['meet0']+.15,1.15,fo=.5); song('kids-meadow',Z['meet0'],Z['grow1']+.2,.62,fo=.7); song('growing-up',Z['grow1']-.05,Z['night1']+.5,.95,fi=.3,fo=1.2); song('heartbreak',Z['night1'],X['leave']+.2,.80,fi=.6,fo=1.6); song('tavern',Z['tavern1'],W('t20','princess'),.75,fi=.03,fo=1.8); song('vow',Z['drop']+.1,bk+.02,1.0,fi=1.2,fo=.03)
mix=vo+fx*.56*(1-.55*duck)+mu*(1-.62*duck); mix=mix[:,:N]; pk=np.abs(mix).max(0); w=int(.004*SR); env=np.maximum.reduceat(pk,np.arange(0,N,w)).repeat(w)[:N]; env=np.maximum(np.convolve(env,np.hanning(6*w)/np.hanning(6*w).sum(),'same'),pk*.9); mix*=np.minimum(1,.80/np.maximum(env,1e-6)); mix[:,-int(.25*SR):]*=np.linspace(1,0,int(.25*SR)); sf.write(HERE+'/full.wav',mix.T,SR)
on=act[:N]>0; r_=lambda x:np.sqrt((x**2).mean()); print('length %.2f'%(N/SR),'voice over the rest %.1f dB'%(20*np.log10(r_(vo[:,:N][:,on])/r_((mix-vo[:,:N])[:,on]))))
