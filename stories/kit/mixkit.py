"""Sound stage for a story reel. stories/<slug>/mix.py: exec(open('../kit/mixkit.py').read()), place effects at Z[shot]+seconds, then finish(). -> full.wav (stereo)"""
import json,re,os,sys
KIT='/home/claude/bridge/'
B=os.getcwd()+'/'; SRC=open('/home/claude/otis/mix_all.py').read(); H='/home/claude/otis/'; G='/home/claude/ng'; X2='/home/claude/sfx2/'
import glob,numpy as np,soundfile as sf,librosa,warnings; warnings.filterwarnings('ignore'); from scipy.signal import butter,sosfiltfilt,sosfilt,fftconvolve
os.chdir(G); sys.path.insert(0,G); import cut
SR=48000; TL=json.load(open(B+'tl.json')); Z={s['id']:s['start']/30 for s in TL}; E={s['id']:(s['start']+s['frames'])/30 for s in TL}; Q={s['id']:s['cue'] for s in TL}; DUR=sum(s['frames'] for s in TL)/30; n=int(round(DUR*SR)); tt=np.arange(n)/SR; rg=np.random.default_rng(3); P=2*np.pi
lp=lambda x,f,o=2: sosfiltfilt(butter(o,f,'lowpass',fs=SR,output='sos'),x,axis=-1); hp=lambda x,f,o=2: sosfiltfilt(butter(o,f,'highpass',fs=SR,output='sos'),x,axis=-1); T_=lambda s: np.arange(int(s*SR))/SR
exec(SRC[SRC.index('def room('):SRC.index('ROOM=dict')]); ROOM=dict(valley=room(1.5,2800,7,.06,3,.16),near=room(.5,3800,5,.03,4,.12)); BUS={k:np.zeros((2,n+SR)) for k in ROOM}; DRY=np.zeros((2,n+SR)); NEAR=set()  # shots with a dry, close echo: NEAR|={'shop'}
where=lambda t:'near' if any(Z[k]<=t<E[k] for k in NEAR) else 'valley'
exec(SRC[SRC.index('def at('):SRC.index('def motor(')].split('SCF,SCM')[0]); FILES+=glob.glob(KIT+'sfx/*.mp3')+glob.glob(B+'sfx/*.*'); SCF,SCM=[X2+f'rob/sounds/lavender-cc0-sounds/warfork-cc0/sounds/players/{q}/falldeath.ogg' for q in('female','male')]
bed=lambda k,t0,t1,g,rate=1.,a=0.,f=.12: at(t0,R(k,g,t1-t0+f,rate,a,f,f,1,1),dry=1,wet=.1)
S=lambda k:KIT+'sfx/'+k; ROCK=['bfh1_rock_falling_01','bfh1_rock_falling_02','bfh1_rock_falling_04','bfh1_rock_falling_06']
def river(a,b,g,fast=1): bed(S('water_flow-1'),a,b,g*.7,.8 if fast else 1.); (bed(S('ocean_wave-1'),a,b,g*.8,.9),bed('tornado',a,b,g*.22,.7,6.)) if fast else 0
def crash(t,g=1.,s=1.2,pan=0.): at(t,sub(.95*g),wet=.2); at(t,R('ship_ram_ship',.4*g,1.6,.8),R('stone_door',.3*g,None,.6),pan=pan); [at(t+k*s/9+rg.uniform(0,.05),R(ROCK[k%4],(.5-.03*k)*g,None,.7+.06*(k%5)),pan=float(rg.uniform(-.8,.8))) for k in range(9)]
def stone(t,g=.3,pan=0.,r=1.): at(t,R('impactSoft_heavy_00%d'%int(rg.integers(0,5)) if any('impactSoft_heavy_000' in f for f in FILES) else 'bfh1_rock_falling_06',g*.6,None,.7*r),R('stone_door',g*.35,.16,1.5*r),pan=pan)
def splash(t,g=.5,pan=0.,k=None,r=1.): at(t,R(S(f'splash-{k or 1+int(rg.integers(0,5))}'),g,None,r),pan=pan)
vo=np.zeros(n)+1e-9; L={}
for l in [q for q in json.load(open(B+'place.json')) if os.path.exists(B+f"v/{q['line']}.wav")]: y,_=sf.read(B+f"v/{l['line']}.wav"); y=cut.polish(y.astype(np.float32)); a=int(l['at']*SR); y=y[:n-a]; vo[a:a+len(y)]+=y
def finish(hits=(),music=(),track='theme-sneaky'): # hits: seconds of the big bangs (they cut through the voice); music: [(second, level)...]; track: theme-sneaky, theme-funk, chase, heart
    global DRY
    MU=track; mu,_=librosa.load(cut.D+f'ng-music/{MU}.mp3',sr=SR,mono=False); mu=np.atleast_2d(mu); mu=np.vstack([mu,mu]) if len(mu)==1 else mu; mu=np.tile(mu,3)[:,:n]; mu=mu/np.sqrt((mu[:,:9*SR]**2).mean())*.055
    mu*=np.interp(tt,*zip(*music)) if music else 1.
    en=np.convolve(np.abs(vo),np.ones(4800)/4800,'same')>.012; k=int(.10*SR); talk=np.convolve(en.astype(float),np.ones(k)/k,'same'); near=np.max([np.where(tt>=h-.01,np.exp(-(tt-h)*5.5),0) for h in hits] or [np.zeros(n)],0)
    fx=DRY.copy()
    for k_,b in BUS.items(): fx+=np.array([fftconvolve(b[c],ROOM[k_][c])[:n+SR] for c in(0,1)])
    fx=hp(fx[:,:n],30); fx=np.tanh(fx/.8)*.8; fx*=1-talk*(.66-.25*near); mu*=1-.42*talk; FXG=float(os.environ.get('FXG','.85')); out=vo*1.7*np.ones((2,1))+fx*FXG+mu; g=en; rms=lambda x: np.sqrt((x**2).mean()); print('voice over everything else %.1f dB'%(20*np.log10(rms(vo[g]*1.7)/rms((fx*FXG+mu)[:,g].mean(0))))); v_=rms(vo[g]*1.7); out*=.14/v_
    pk=np.abs(out).max(0); w=int(.004*SR); env=np.convolve(np.maximum.reduceat(pk,np.arange(0,n,w)).repeat(w)[:n],np.hanning(4*w)/np.hanning(4*w).sum(),'same'); env=np.maximum(env,pk*.92); gain=np.minimum(1,.93/np.maximum(env,1e-6)); out=np.clip(out*gain,-.97,.97); sf.write(B+'full.wav',out.T,SR); sf.write(B+'fx.wav',(fx*FXG*.14/v_).T,SR); print('length',round(n/SR,2),'limited',round(float((gain<.99).mean()*100),1),'%')
