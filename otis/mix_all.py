"""The whole elevator reel's sound, stereo: narrator, passengers, music, and layered effects in the echo of each place -> full.wav, us.wav.json, caps2.json"""
import sys,os,json,glob,numpy as np,soundfile as sf,librosa,warnings; warnings.filterwarnings('ignore')
from scipy.signal import butter,sosfiltfilt,sosfilt,fftconvolve
H='/home/claude/otis/'; G='/home/claude/ng'; X2='/home/claude/sfx2/'; os.chdir(G); sys.path.insert(0,G); import cut
SR=48000; OFF=262/30; TL=json.load(open(H+'tl2.json')); Z={s['id']:OFF+s['start']/30 for s in TL}; E={s['id']:OFF+(s['start']+s['frames'])/30 for s in TL}; Q={s['id']:s['cue'] for s in TL}; DUR=OFF+sum(s['frames'] for s in TL)/30; n=int(round(DUR*SR)); tt=np.arange(n)/SR; rg=np.random.default_rng(3); P=2*np.pi
lp=lambda x,f,o=2: sosfiltfilt(butter(o,f,'lowpass',fs=SR,output='sos'),x,axis=-1); hp=lambda x,f,o=2: sosfiltfilt(butter(o,f,'highpass',fs=SR,output='sos'),x,axis=-1); T_=lambda s: np.arange(int(s*SR))/SR
# ---------------------------------------------------------------- narrator
sys.path.insert(0,'/home/claude/voices'); from slide import slide,words; AV='/home/claude/voices/elevator/'; AP=json.load(open(AV+'picks.json'))   # acted voices (Aiden), chosen by voices/choose.py
def said(k): y,_=sf.read(AV+k+'.wav'); y=y.astype(np.float32); y=y*.11/np.sqrt((y[np.abs(y)>.02*np.abs(y).max()]**2).mean()); y=cut.polish(y*min(1,.97/np.abs(y).max())); return y/np.sqrt((y[np.abs(y)>.01]**2).mean())*.13
exec(open(H+'preview.py').read().split('CARDS=')[0].split('CARDS')[0]) if 0 else None
CARDS=eval(open(H+'preview.py').read().split('CARDS=')[1].split('\n')[0]); CARDS[0][1]='and the other side goes up.'; HC={'h0':['In 1854, this man','had his own rope cut.'],'h1':['And he lived.'],'h2':["You're about to",'invent how he did it.'],'h3':['This is a bucket','on a rope.']}
LN=json.load(open(H+'lines2.json')); WISH=[('h0',1.08),('h1',4.3),('h2',5.3),('h3',7.1)]+[('o1' if l['i']=='otis' else str(l['i']),OFF+l['at']) for l in LN]; ST=slide([t for _,t in WISH],[AP[k]['sec'] for k,_ in WISH],DUR); AT=dict(zip([k for k,_ in WISH],ST)); RS={}; CAP=[]; HK=[]; vo=np.zeros(n)
for k,t0 in [('o0',.02)]+list(zip([k for k,_ in WISH],ST)):
    y=said(k); a=int(t0*SR); y=y[:n-a]; vo[a:a+len(y)]+=y*(1.1 if k[0]=='o' else 1); e=t0+AP[k]['sec']
    if k=='o0': continue
    if k[0]=='h': W=AP[k]['words']; HK.append([t0,e,HC[k],W if k!='h0' or len(W)==11 else words('In eighteen fifty four this man had his own rope cut.',W,AP[k]['sec'])]); continue
    i='otis' if k=='o1' else int(k); W=words(' '.join(CARDS[i]),AP[k]['words'],AP[k]['sec']); RS[i]=dict(words=W); st=[]; j=0
    for c in CARDS[i]: st.append(t0-OFF+(W[j][1] if j else 0)); j+=len(c.split())
    CAP+=[[s,(st+[e-OFF+.2])[q+1],c] for q,(s,c) in enumerate(zip(st,CARDS[i]))]
for l in LN: l['at']=AT['o1' if l['i']=='otis' else str(l['i'])]-OFF
print('moved',[(k,round(b-t,2)) for (k,t),b in zip(WISH,ST) if abs(b-t)>.12]); json.dump(HK,open(H+'us.wav.json','w'))
for a,b in zip(CAP,CAP[1:]): a[1]=min(a[1],b[0])
json.dump(CAP,open(H+'caps2.json','w'))
# ---------------------------------------------------------------- places: an echo for each
def room(rt,bright,early,size,seed,wet):
    g=np.random.default_rng(seed); L=int(rt*1.3*SR); x=np.arange(L)/SR; o=[]
    for c in(0,1):
        y=g.standard_normal(L)*10**(-3*x/rt); y=lp(y,bright)*.6+lp(y,bright*.35)*np.exp(-x*1.5); y[:int(size*SR)]*=.15
        for k in range(early): d=int(size*(.5+g.uniform(0,2.2))*SR); y[d]+=g.uniform(.5,1)*9*np.exp(-k*.12)*g.choice([-1,1])
        o.append(y/np.sqrt((y**2).sum()))
    return np.array(o)*wet
ROOM=dict(hall=room(1.7,4200,10,.035,1,.34),barn=room(.4,3500,8,.012,2,.22),yard=room(.55,3800,5,.03,3,.17),roof=room(.35,5000,3,.05,4,.10),shaft=room(1.35,3600,14,.016,5,.42),big=room(2.6,2600,12,.03,6,.75))
BUS={k:np.zeros((2,n+SR)) for k in ROOM}; DRY=np.zeros((2,n+SR))
PL=[(0,'hall'),(6.95,'barn')]+[(Z[k],r) for k,r in dict(pull='barn',heavy='yard',motor='roof',strain='shaft',balance='shaft',swing='shaft',rails='shaft',six='roof',fall='shaft',spring='shaft',snap='shaft',teeth='big',caught='shaft',safe='hall',final='yard').items()]
where=lambda t: [r for s,r in PL if s<=t+.03][-1]
def at(t,*Y,g=1.,pan=0.,dry=1.,wet=1.,place=None):
    for y in Y:
        y=np.atleast_2d(y)*g
        if len(y)==1: th=(pan+1)*np.pi/4; y=np.vstack([y[0]*np.cos(th),y[0]*np.sin(th)])*1.2
        a=int(t*SR)
        if a<0: y=y[:,-a:]; a=0
        m=min(y.shape[1],n+SR-a)
        if m<=0: continue
        DRY[:,a:a+m]+=y[:,:m]*dry; BUS[place or where(t)][:,a:a+m]+=y[:,:m]*wet
# ---------------------------------------------------------------- recordings, all levelled the same way
FILES=[*glob.glob(X2+'rob/**/*.*',recursive=True),*glob.glob(X2+'ef/**/*.*',recursive=True),*glob.glob(G+'/sfx/*.ogg')]; BANK={}
def R(k,g=.5,d=None,rate=1.,a=0.,fi=.003,fo=.05,loop=0,st=0):
    if k not in BANK:
        f=sorted([f for f in FILES if k.lower() in f.lower()],key=len); assert f,k; y,_=librosa.load(f[0],sr=SR,mono=False); y=np.atleast_2d(y); y=y[:, :60*SR]; e=np.sqrt(np.convolve((y**2).mean(0),np.ones(1920)/1920,'same')); q=np.flatnonzero(e>.03*e.max()); y=y[:,max(0,q[0]-900):q[-1]+2400]; BANK[k]=y/max(e.max()*3.2,1e-4)
    y=BANK[k][:,int(a*SR):]; y=y if st else y.mean(0,keepdims=True)
    if rate!=1: N=int(y.shape[1]/rate); y=np.array([np.interp(np.arange(N)*rate,np.arange(y.shape[1]),c) for c in y])
    if loop:
        f=int(.08*SR); w=np.linspace(0,1,f); s=np.concatenate([y[:,-f:]*(1-w)+y[:,:f]*w,y[:,f:-f]],1); y=np.tile(s,int(d*SR/s.shape[1])+2)
    y=y[:,:int(d*SR)] if d else y; y=y.copy(); q=min(y.shape[1]//2,int(fo*SR)); y[:,-q:]*=np.linspace(1,0,q); q=min(y.shape[1]//2,max(1,int(fi*SR))); y[:,:q]*=np.linspace(0,1,q); return y*g
def sub(g=.8,f0=95,f1=38,s=.7): x=T_(s); f0=min(f0,72); y=np.sin(P*np.cumsum(f1+(f0-f1)*np.exp(-x*30))/SR)*np.exp(-x*8)*.6+lp(rg.standard_normal(len(x)),150)*np.exp(-x*13)*3.2+lp(rg.standard_normal(len(x)),420)*np.exp(-x*30)*1.2; return y*np.minimum(1,x/.002)*g*.8  # a thump you feel, not a note
def air(s,f0,f1,g=.3,q=.5,sh=1.): # wind rushing past, sliding in pitch
    N=int(s*SR); x=rg.standard_normal(N); o=np.zeros(N); h=1024; w=np.hanning(2*h)
    for i in range(0,N-2*h,h): c=f0*(f1/f0)**(i/N); o[i:i+2*h]+=sosfilt(butter(2,[c*(1-q),min(c*(1+q),20000)],'bandpass',fs=SR,output='sos'),x[i:i+2*h]*w)
    k=np.arange(N)/N; return o*np.sin(np.pi*k**sh)**1.2*g
def pluck(f,s=.5,g=.3,b=.995): # a steel strand letting go
    N=int(SR/f); q=rg.uniform(-1,1,N); o=np.zeros(int(s*SR))
    for i in range(0,len(o),N): m=min(N,len(o)-i); o[i:i+m]=q[:m]; q=b*(.5*q+.5*np.roll(q,1))
    return hp(o,300)*g
def groan(s,f,g=.2,seed=0): # metal under load: a real building squeaking in a storm
    a=[38.,2.2,22.3,38.8,6.,29.][seed%6]; y=hp(R('tornado',1.,None,.72+f/300,a,.06,.12)[0][:int(s*SR)],170); k=np.arange(len(y))/len(y); y=y*np.sin(np.pi*k)**.35; return y/max(1e-4,np.abs(y).max())*g*1.5
def tick(k,g=.4,rate=1.,**a): return R(k,g,None,rate,**a)
def slam(t,g=1.,pan=0.,rattle=1,place=None): # deep thump + heavy metal + pieces settling
    at(t,sub(.95*g),pan=pan*.2,wet=.25,place=place); at(t,R('ef/rubberduck/SFX100/slam_02',.75*g,None,.82) if any('SFX100/slam_02' in f for f in FILES) else R('slam_02',.75*g,None,.82),R('metal_slam_01',.7*g,None,.78),R('impactPlate_heavy_002',.55*g,None,.7),pan=pan,place=place); at(t+.004,R('metal-hammer-hit-1',.35*g,None,.62),pan=pan*.6,wet=1.5,place=place)
    if rattle: at(t+.07,R('bfh1_metal_falling_02',.2*g*rattle,None,.9),pan=pan+.25,place=place); at(t+.13,R('metal_sheet_06',.16*g*rattle,None,.8),pan=pan-.3,place=place)
def snap(t,g=1.,pan=.1): at(t,R('hammer_01',.8*g,None,.8),R('bfh1_metal_hit_02',.7*g,None,1.),R(G+'/sfx/snap',.8*g),pan=pan); at(t,sub(.7*g,140,45,.5),wet=.2); at(t+.005,R(G+'/sfx/whip',.6*g),R('metal_spring_02',.35*g,None,.8),pan=pan+.2,wet=1.4); at(t+.03,air(.45,3800,600,.5*g),pan=-pan)
def creak(t,g=.3,rate=1.,pan=0.,k=''): at(t,R('wood_squeak_01',g*.9,None,.55+.5*rate),pan=pan); at(t+.05,R('creak3',g*.5,None,.5+.6*rate),pan=pan)
def reel(t,s,g=.3,rate=1.,pan=0.,a=.4): at(t,R('fly-fish-reel',g,s,rate,a,.03,.08),pan=pan) # a pulley turning
def people(t,line,g=.3,who='abcd',rate=1.,spread=.7,late=.05,**k): # shouts recorded for this reel, one voice per passenger
    C=VOX[line][:max(2,len(who))]                                                # only takes that a listening check recognised as real voices
    for j,(f,r0) in enumerate(C):
        if f not in BANK: y,_=librosa.load(f if '/' in f else f'{cut.D}lift-sh-{f[0]}/line_{int(f[1:]):02d}.wav',sr=SR); y,_=librosa.effects.trim(y,top_db=32); BANK[f]=y[None]/max(1e-4,np.sqrt((y**2).mean())*4.5)
        y=BANK[f][0]; N=int(len(y)/(rate*r0)); y=np.interp(np.arange(N)*rate*r0,np.arange(len(y)),y); at(t+j*late,y,g=g,pan=(j/(max(1,len(C)-1))*2-1)*spread if len(C)>1 else 0,**k)
SCF,SCM=[X2+f'rob/sounds/lavender-cc0-sounds/warfork-cc0/sounds/players/{q}/falldeath.ogg' for q in('female','male')]; BR=X2+'ef/Owlish/Sound Effects Pack/Human/freakedbreath.opus'
VOX={0:[('b5',1.12),('a9',1.1),('b5',.84),(SCF,1.2)],1:[(SCF,1.),(SCM,1.08),(SCF,.84),(SCM,1.3)],2:[('a3',1.05),('b3',1.),('a3',1.25),('b3',.85)],3:[('a3',1.),('b3',1.),('a3',1.22),('b3',.86)],4:[('b3',1.12),('a3',.9),('d10',1.12),('a10',1.15)],5:[('b5',1.),('b5',.8),('a9',.92)],6:[(BR,1.3),(BR,1.)],8:[('c8',1.),('b8',1.),('d8',1.)],9:[('d9',1.),('a9',1.),('d9',1.18)],10:[('d10',1.),('a10',1.)],11:[(BR,1.),(BR,1.25)]}
def motor(t,s,g=.25,r0=.8,r1=.8,wob=0,pan=0.):
    y=R('sfx100v2_loop_machine_04',1.,s*1.9+.5,1.,loop=1)[0]; x=T_(s); r=np.interp(x,[0,s],[r0,r1])*(1+wob*np.sin(P*1.25*x)); ps=np.cumsum(r); y=np.interp(np.minimum(ps,len(y)-1),np.arange(len(y)),y); hum=sum(np.sin(P*np.cumsum(50*h*r)/SR)*a for h,a in((1,.5),(2,.35),(4,.12))); at(t,(lp(y,3200)+hum*.10)*np.minimum(1,x/.12)*np.minimum(1,(s-x)/.15)*g,pan=pan)
def steam(t,g=.25,k='sfx100v2_air_01',rate=1.,pan=.2): at(t,R(k,g,None,rate),pan=pan)
bed=lambda k,t0,t1,g,rate=1.,a=0.,f=.12: at(t0,R(k,g,t1-t0+f,rate,a,f,f,1,1),dry=1,wet=.2,place=where((t0+t1)/2))
# ================================================================ the opening
CUT,CATCH,ZOOM,NEXT=.82,4.22,5.15,6.95
bed('stadium-crowd-applause',0,CUT+.1,.10); bed('stadium-crowd-applause',CATCH+.25,NEXT,.30); at(0,groan(.8,74,.16,1)); at(CUT-.34,air(.36,500,3800,.55),pan=.5); at(CUT,R('wood_hammer_01',.8,None,.75),R('bfh1_wood_breaking_01',.5),pan=.2); snap(CUT,1.); slam(CUT+.05,.45,0,.6)
people(CUT+.1,1,.22,late=.03); people(CUT+.14,0,.16,'cd'); at(CUT+.12,R('players/female/falldeath',.10,None,1.),pan=-.5); at(CUT+.25,groan(1.3,61,.2,2)); at(1.2,air(2.9,260,420,.16,.6)); [at(t,sub(.26,70,42,.3),wet=.05) for t in(2.2,2.46,3.05,3.31,3.8,4.0)]; at(1.7,groan(1.2,88,.07,3)); at(2.9,groan(1.2,70,.10,4)); at(CATCH-.5,R('accelerating-cinematic-riser',.16,.6,1.6))
slam(CATCH+.1,1.15); at(CATCH+.02,R('Ratchet Harsh 1',.4,.3,.8),pan=-.4); at(CATCH+.1,R('metal_spring_01',.5,None,.7),pan=.4); at(CATCH+.16,R('spell_fire_03',.12,.6),pan=.3); people(CATCH+.42,2,.22,late=.07); people(CATCH+.6,4,.2,'dcba',late=.09); people(CATCH+.95,3,.16,late=.11)
at(ZOOM-.05,air(.75,300,2600,.45)); at(ZOOM+.7,R(G+'/sfx/wink',.22)); at(NEXT-.16,air(.42,2600,400,.55)); at(NEXT+.02,R('impactWood_heavy_001',.5,None,.8)); reel(NEXT+.12,1.6,.20,.5,-.05,1.5); [creak(NEXT+.15+k*.5,.13,.7,-.2) for k in range(3)]; at(NEXT+.5,R('metal_falling_02',.07,.25),pan=-.2)
# ================================================================ pull: four heaves
z=Z['pull']
for k,h in enumerate((.12,.67,1.22,1.77)): reel(z+h,.36,.34,.62+.05*k,-.05,.3+k*.5); at(z+h,R('bag-zipper',.10,.34,.55),pan=.35); creak(z+h+.03,.3,.62+.07*k,-.1,'creak2'); at(z+h+.29,R('metal_falling_02',.16,.3,.85+.05*k),R('impactMetal_heavy_003',.12,None,.7),pan=-.35); at(z+h+.02,R('footstep_wood_00' if 0 else 'impactWood_heavy_000',.2,None,.6),pan=.45)
# ================================================================ heavy: digs in, slips, slams, yanked
z=Z['heavy']; at(z-.12,air(.34,2200,500,.4)); bed('forest-ambience',z,E['heavy'],.03); at(z+.05,groan(.62,92,.26,5),pan=.1); creak(z+.12,.3,.5,.2); creak(z+.36,.34,.58,.2); reel(z+.62,.5,.6,1.3,.05,1.); at(z+.62,R('bag-zipper',.30,.5,1.1),pan=.35); at(z+.62,air(.55,2600,500,.55),pan=-.3); people(z+.64,0,.2,'ab',late=.06); slam(z+1.12,1.15,-.2); at(z+1.12,R('bfh1_rock_falling_04',.3),R('stone_door',.22,.7),pan=-.3); people(z+1.16,6,.22,'c'); at(z+1.1,air(.4,700,2600,.35),pan=.45); [reel(z+1.42+k*.44,.2,.16,.6,.1,.5+k*.3) for k in range(4)]; [creak(z+1.45+k*.44,.26*.93**k,.62+.1*(k%2),.35 if k%2 else .15) for k in range(4)]; [at(z+1.5+k*.23,R('light-rope-whoosh',.10,None,1.2),pan=.4) for k in range(7)]
# ================================================================ motor + strain
z=Z['motor']; bed('sfx_11b',z,E['motor'],.05); at(z-.1,air(.36,3000,300,.5)); slam(z+.24,.95,.1); at(z+.3,R('Ratchet Harsh 1',.4,.4,.55)); motor(z+.42,1.03,.34,.45,.95); steam(z+.6,.22); steam(z+1.05,.16,'sfx100v2_air_02'); [at(z+.55+k*.11,R('Ratchet Muted 2',.10,.12,.8),pan=-.2) for k in range(8)]
z=Z['strain']; motor(z,2.65,.34,.85,.62,.10,-.1); at(z-.08,air(.3,1800,500,.35))
for k,h in enumerate((.1,.95,1.8)): at(z+h,groan(.75,66+7*k,.42,10+k)); creak(z+h+.05,.3,.45,.1); at(z+h+.42,R('impactPlate_heavy_003',.3,None,.55)); steam(z+h+.3,.2,'sfx100v2_air_02',.9)
people(z+.5,5,.13,'ab',late=.3)
# ================================================================ balance: the weight hooks on, everything goes quiet and smooth
z=Z['balance']; motor(z,1.2,.3,.62,.6,.12); at(z+.62,air(.6,900,240,.5),pan=.7); at(z+.8,R('chain_03',.3),pan=.5); slam(z+1.18,.8,.35,.8); at(z+1.2,R('chain_01',.35),pan=.4); motor(z+1.25,E['balance']-z-1.3,.12,.7,.9); people(z+1.75,8,.2,'bc',late=.18); at(z+1.3,air(3.4,420,640,.07,.4)); [at(z+1.6+k*.5,R('rolling',.08,.4),pan=-.1) for k in range(6)]; at(z+3.05,R('bright-bell-chime',.10),pan=.2)
# ================================================================ swing: left, right, left
z=Z['swing']; at(z,air(.4,300,1300,.45),pan=.5)
for h,p in((.33,.75),(1.27,-.75),(2.2,.75)): q=.5 if h==1.27 else 1.; slam(z+h,.95*q,p); at(z+h,R('bfh1_wood_hit_01',.5*q,None,.75),R('bfh1_rock_falling_06',.4*q),pan=p); at(z+h+.12,R('bfh1_rock_falling_02',.22),pan=p); at(z+h+.2,air(.75,420,1200,.42),pan=-p*.4); creak(z+h+.3,.3,.52,0); at(z+h+.25,groan(.6,80,.22,int(h*10)))
people(z+.36,0,.24,late=.05); people(z+1.3,5,.2,'bd',late=.08); people(z+2.24,1,.16,'ac',late=.06)
# ================================================================ rails
z=Z['rails']; at(z,R('fast-metal-whoosh',.45,None,.6),air(.44,3400,500,.5)); slam(z+.42,1.1,-.6,.3); at(z+.45,R('impactPlate_heavy_000',.6,None,.7),pan=.65); at(z+.43,R('bell_01',.12,None,.38),wet=2.); at(z+.8,R('Ratchet Muted 3',.18,.7),pan=-.4); motor(z+.55,1.85,.10,.8,.95); [at(z+1.05+k*.28,R('Ratchet Muted 5',.13,.2),pan=-.5) for k in range(5)]; people(z+.85,8,.14,'a')
# ================================================================ six: it trembles, strands ping off, bang, then six slam in
z=Z['six']; S,U=Q['six']; bed('sfx_11b',z,E['six'],.05); motor(z,S,.22,.8,.95); at(z+S-.8,groan(.8,58,.34,20)); x=T_(.6); 0
[at(z+S-.6+.6*((k+1)/14)**.6*.98,pluck(620+90*(k%5)+40*k,.35,.26),R('Lid Snap' if any('Lid Snap' in f for f in FILES) else 'impactMetal_heavy_000',.12,None,1.4),pan=.3+.3*(-1)**k) for k in range(12)]; snap(z+S,1.15,.25); at(z+S+.02,R('spell_fire_03',.3,.8,1.2),R('crackleelectricityloop',.16,.45,1.,loop=1),pan=.3); at(z+S+.1,R('metal_falling_01',.14,.9),pan=.4)
for k in range(6): at(z+U+k*.07,R('impactPlate_heavy_001',.42+.03*k,None,.72+.07*k),R('Pipe Wrench 4',.0,.1),pan=-.5+k*.2); at(z+U+k*.07,sub(.28,110,60,.2),wet=.1)
at(z+U+.45,R('metal_spring_02',.22,None,.5)); motor(z+U+.5,E['six']-z-U-.5,.2,.8,.95)
# ================================================================ fall
z=Z['fall']; S=Q['fall'][0]; f=z+S; motor(z,S,.08,.8,.85); [snap(f+k*.035,[1.1,.5,.6][k],[0,-.4,.4][k]) for k in range(3)]; L=E['fall']-f
at(f+.12,R('players/female/falldeath',.95,None,1.),pan=-.45); at(f+.2,R('players/male/falldeath',.62,None,1.05),pan=.45); at(f+.3,R('Human/SCREAM',.55,None,1.12),pan=.1); people(f+.08,1,.26,late=.04); people(f+.9,9,.24,'bd',late=.1)
at(f+.05,air(L+.1,240,1900,.45,.6,2.2)); at(f+.05,R('tornado',.35,L,1.3,8.,.3,.05,0,1)); [at(f+.3+k*.13,R('impactMetal_heavy_00%d'%(k%5),.09+.006*k,None,.6+.03*k),pan=.7*(-1)**k) for k in range(11)]; x=T_(max(.2,L-.25)); at(f+.25,hp(np.sin(P*np.cumsum(1900+500*np.sin(P*6.1*x)+300*rg.standard_normal(len(x)).cumsum()/np.sqrt(len(x)))/SR),900)*lp(np.abs(rg.standard_normal(len(x))),30)*np.minimum(1,x/.3)*.022,pan=.6)
# ================================================================ spring
z=Z['spring']; at(z-.03,R('tornado',.05,.2,1.)); motor(z,3.4,.07,.8,.85); at(z+.12,air(.5,2600,500,.5)); slam(z+.6,.9,0,.7); people(z+.66,11,.2,'ac',late=.14); at(z+.62,R('metal_spring_02',.3,None,.6)); bnd=Q['spring'][1]; at(z+bnd-.12,groan(.7,96,.34,30)); at(z+bnd-.05,R('metal_spring_01',.4,None,.55)); creak(z+bnd,.34,.5); x=T_(.6)
# ================================================================ snap -> slow motion -> the bite
z=Z['snap']; C=Q['snap'][0]; at(z+C-.3,groan(.32,70,.3,31)); [snap(z+C+k*.03,[1.15,.5][k],[0,.4][k]) for k in range(2)]; people(z+C+.06,1,.26,late=.03); at(z+C+.1,R('players/female/falldeath',.6,.85),pan=-.4); at(z+C+.05,air(.85,300,1500,.6,.6,1.8)); at(z+C+.32,R('metal_spring_01',.6,None,.9)); at(Z['teeth']-.25,air(.32,3000,200,.55))
z=Z['teeth']; K=Q['teeth'][0]; g=R('players/female/falldeath',.16,1.1,.42,.1); at(z+.02,lp(g,1400),pan=-.3); at(z+.05,lp(R('players/male/falldeath',.16,1.05,.45,.1),1100),pan=.2); [at(z+t,sub(.62,66,36,.4),wet=.3) for t in(.10,.34,.72,.93)]
[at(z+K-.27*k,R('impactPlate_heavy_002',.34-.04*k,None,.42),pan=.6) for k in(1,2,3,4) if K-.27*k>0]; at(z,lp(R('tornado',.4,K,.5,12.,.1,.03,0,1),900)); at(z+K-1.0,R('accelerating-cinematic-riser',.22,1.02,1.75,0,.02,.01)); at(z+K-.7,groan(.7,48,.35,33))
slam(z+K,1.5,.35,1.2); at(z+K,R('explosive-impact-whoosh',.35,1.6,.9),R('Ratchet Harsh 3',.35,.22,.6),pan=.4); at(z+K,sub(1.,70,30,1.2),wet=.3); at(z+K+.01,R('ship_ram_ship',.35,1.4,1.1)); at(z+K+.02,R('spell_fire_03',.34,.9,1.25),pan=.5); at(z+K+.03,R('crackleelectricityloop',.2,.6,1.2,loop=1),pan=.4)
z=Z['caught']; slam(z+.01,.55,0,.8); people(z+.04,6,.18,late=.03); at(z+.25,groan(.9,63,.16,35)); at(z+.35,R('bfh1_metal_falling_01',.08),pan=.3); at(z+.5,R('bfh1_rock_falling_01',.06),pan=-.4); S=Q['caught'][0]; people(z+S,2,.34,late=.05); people(z+S+.28,10,.3,'bd',late=.12); people(z+S+.5,3,.28,'ca',late=.1); [at(z+S+.1+k*.21,R('solo-clap',.12,.18,1.+.05*(k%3)),pan=.5*(-1)**k) for k in range(5)]
# ================================================================ Otis, and home
z=Z['safe']; bed('stadium-crowd-applause',z,E['safe']-.05,.34,1.,0.,.15); bed('crowd-clapping',z,E['safe']-.05,.12); at(z-.1,air(.35,2200,400,.45)); people(z+.02,2,.16,late=.07); people(z+2.55,4,.18,late=.08); [at(z+.2+k*.6,air(.28,900,1900,.10),pan=.4) for k in range(5)]; at(z+3.45,R('cartoon-wink-sparkle',.3) if any('cartoon-wink' in f for f in FILES) else R(G+'/sfx/wink',.3),pan=.1)
z=Z['final']; at(z-.12,air(.4,2400,400,.45)); motor(z,4.7,.10,.75,.9); bed('forest-ambience',z,DUR-.02,.05); people(z+.1,2,.12,'ab',late=.1); at(z+4.55,R('impactPlate_heavy_003',.18,None,.7)); at(z+4.62,R('bright-bell-chime',.42),wet=1.6)
# ================================================================ music, then the mix
mu,_=librosa.load(cut.D+'ng-music/theme-sneaky.mp3',sr=SR,mono=False); mu=np.atleast_2d(mu); mu=np.vstack([mu,mu]) if len(mu)==1 else mu; mu=np.tile(mu,3)[:,:n]; mu=mu/np.sqrt((mu[:,:9*SR]**2).mean())*.055; f=Z['fall']+Q['fall'][0]; sn=Z['snap']+Q['snap'][0]; kt=Z['teeth']+Q['teeth'][0]; ch=Z['caught']+Q['caught'][0]
mu*=np.interp(tt,[0,CUT,CUT+.04,CATCH,CATCH+.5,Z['six']+Q['six'][0]-.6,Z['six']+Q['six'][0],Z['six']+Q['six'][1],f-.02,f+.02,E['fall'],E['fall']+.3,sn-.01,sn+.02,ch-.02,ch+.05,DUR-.4,DUR],[.7,.7,.10,.10,1,1,.35,1,1,.0,.0,1,1,.0,.0,1.25,1.15,.4])
en=np.convolve(np.abs(vo),np.ones(4800)/4800,'same')>.012; k=int(.10*SR); talk=np.convolve(en.astype(float),np.ones(k)/k,'same')
HIT=[CUT,CATCH+.1,Z['heavy']+1.12,Z['motor']+.24,Z['balance']+1.18,Z['swing']+.33,Z['swing']+1.27,Z['swing']+2.2,Z['rails']+.42,Z['six']+Q['six'][0],f,Z['spring']+.6,sn,kt]; near=np.min([np.where(tt>=h-.01,np.exp(-(tt-h)*5.5),0)*-1 for h in HIT],0)*-1   # 1 on a hit, fading
fx=DRY.copy()
for k_,b in BUS.items(): ir=ROOM[k_]; fx+=np.array([fftconvolve(b[c],ir[c])[:n+SR] for c in(0,1)])
fx=hp(fx[:,:n],28); fx=np.tanh(fx/.8)*.8; fx*=1-talk*(.68-.30*near); mu*=1-.42*talk
for i_ in(7,15):                                                                  # the word "room" was getting lost under the crash
    l=[q for q in LN if q['i']==i_][0]; w=[t for x,t in RS[i_]['words'] if 'room' in x][0]; c0=OFF+l['at']+w; q=np.interp(tt,[c0-.12,c0-.04,c0+.38,c0+.5],[1,.42,.42,1]); fx*=q; mu*=q
FXG=float(os.environ.get('FXG','.92')); out=vo*1.7*np.ones((2,1))+fx*FXG+mu; g=en
rms=lambda x: np.sqrt((x**2).mean()); print('voice over everything else %.1f dB'%(20*np.log10(rms(vo[g]*1.7)/rms((fx*FXG+mu)[:,g].mean(0)))))
v_=rms(vo[g]*1.7); out*=.14/v_
from numpy.lib.stride_tricks import sliding_window_view
pk=np.abs(out).max(0); w=int(.004*SR); env=np.convolve(np.maximum.reduceat(pk,np.arange(0,n,w)).repeat(w)[:n],np.hanning(4*w)/np.hanning(4*w).sum(),'same'); env=np.maximum(env,pk*.92); gain=np.minimum(1,.93/np.maximum(env,1e-6)); out*=gain; out=np.clip(out,-.97,.97)
sf.write(H+'full.wav',out.T,SR); sf.write(H+'fx.wav',(fx*FXG*.14/v_).T,SR); print('length',round(n/SR,2),'peak',round(float(np.abs(out).max()),2),'limited',round(float((gain<.99).mean()*100),1),'%')
