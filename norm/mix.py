"""mix.py <out.wav>: voice + music + effects from timeline.json. The voice is never stretched."""
import json,os,sys,numpy as np,soundfile as sf,librosa
OUT=os.path.abspath(sys.argv[1]); HERE=os.getcwd(); G='/home/claude/ng'; R='/home/claude/reel-autopilot'; TL=json.load(open('timeline.json')); sys.path[:0]=[G]
os.chdir(G); ns={}; s=open('mix.py').read(); exec(s[:s.index('# cues:')],ns); import cut
SR=ns['SR']; X,whoosh,pop,thud,ding,boing,cheer,spark,tick,munch,scratch,pen,zipup,zipdn,bellring,sting=(ns[k] for k in('X','whoosh','pop','thud','ding','boing','cheer','spark','tick','munch','scratch','pen','zipup','zipdn','bellring','sting'))
def M(k,g,d=None,rate=1.):
    y,_=librosa.load(f'{R}/voice/letters-sfx/{k}.mp3',sr=int(SR/rate)); y=y/np.abs(y).max()*g; y=y[:int(d*SR)] if d else y; n=min(len(y),int(.05*SR)); y[-n:]*=np.linspace(1,0,n); return y
L=TL['lines']; dur=TL['dur']; n=int(dur*SR); fx=np.zeros(n); v=np.zeros(n); tt=np.arange(n)/SR
S=lambda i:L[i]['t']
def wd(i,w,k=0): return [t for a,t in L[i]['words'] if ''.join(c for c in a.lower() if c.isalnum())==w][k]
def at(t,y,g=1.):
    a=int(t*SR); y=y[-a:] if a<0 else y; a=max(0,a); fx[a:a+len(y)]+=y[:max(0,n-a)]*g
def many(r): [at(*x) for x in r]
for l in L:
    if not l['wav']: continue
    y,_=sf.read(l['wav']); y=cut.polish(y.astype(np.float32)); y=y/np.sqrt((y[np.abs(y)>.01]**2).mean())*.13; a=int(l['t']*SR); v[a:a+len(y)]+=y[:n-a]
HIT=.42; DN=1.25; by=wd(0,'by')-.1
drop=wd(1,'world')-.06; days=wd(1,'ten')-.05
fall=wd(2,'tests')-.02; nap=S(3)-.06
p0=wd(4,'punched')+.06; sorry=wd(5,'sorry')
one=wd(6,'one')-.02; won=wd(7,'won')-.05; jr=S(7)-.02
sg=wd(8,'signed'); sp=S(9)-.1; piz=S(10)-.08
z0=wd(11,'zero')-.03; fl=S(12)-.02; you=wd(13,'you')-.03; co=S(14)-.02
pu,ru=wd(15,'punch')-.04,wd(15,'run')-.04; cm=S(16)-.02; fo=wd(16,'followers')-.04
many([(0,X('creak',.5,.4)),(0,X('squeak',.3,.38)),(HIT-.03,X('cork',.9)),(HIT,X('bonk',1.3)),(HIT,thud(1.8)),(HIT,X('sub',.8)),(HIT+.05,whoosh(.7,.9)),(HIT+.1,X('fall',.35,.6)),
 (DN,thud(2.)),(DN,M('ground_slam-1',.9)),(DN+.02,X('crumple',.5)),(DN+.12,bellring(.9,.55)),(DN+.14,X('bell',.5)),(DN+.4,X('pot',.35)),
 (by-.06,whoosh(.25,.8)),(by+.14,thud(1.)),(by,X('harp',.3,.7)),(by+.5,X('wink',.5)),(wd(0,'pickle')+.05,X('stamp' if 'stamp' in os.listdir('sfx') else 'slap',.5)),(by+.22,X('popper',.6)),(by+.2,cheer(1.4,.45)),
 (S(1)-.14,whoosh(.32,.8)),(days,X('clang',.4,.5)),(days,thud(.9)),(days+.62,whoosh(.3,.5)),(days+.92,pop(.5)),(drop-.55,X('fall',.4,.55)),(drop,thud(2.6)),(drop,M('ground_slam-1',1.4)),(drop,X('sub',1.2)),(drop,X('braam',.5,1.)),(drop+.08,boing(.4)),(drop+.35,pop(.4)),(drop+.4,M('roar-4',.35,.9,.8)),
 (S(2)-.14,whoosh(.32,.8)),(wd(2,'norm')-.02,X('slap',.35)),(wd(2,'thirtyfour')-.02,X('slap',.35)),(fall,whoosh(.32,.7)),(fall+.34,X('spring',.6)),(fall+.34,boing(.4)),(fall+.34,thud(.7)),(nap,X('page',.3)),(nap+.15,X('yelp',0.)),
 (S(4)-.14,whoosh(.32,.8)),(wd(4,'titan')-.02,X('cymbal',.4,1.)),(wd(4,'titan')-.02,thud(1.2)),(p0-.5,whoosh(.4,.5)),(p0-.1,X('swish',.7)),(p0,X('slap',1.2)),(p0,thud(2.2)),(p0,M('squish-1',.7)),(p0+.03,X('sub',1.)),(p0+.05,X('tss',.35,.8)),(sorry-.04,pop(.6)),(sorry-.3,X('fail',.25,.9)),
 (S(6)-.14,whoosh(.32,.8)),*[(wd(6,'sixtytwo')-.1+i*.05,tick(.4)) for i in range(int((wd(6,'knockouts')-wd(6,'sixtytwo')+.1)/.05))],(wd(6,'knockouts'),X('clang',.4,.6)),(wd(6,'norm')-.25,whoosh(.28,.7)),(wd(6,'norm'),thud(.7)),(one,X('popper',.8)),(one,cheer(1.1,.5)),(one,ding(1318,.4)),(one+.08,ding(1760,.35)),
 (jr-.02,X('scratch',.6,.6)),(won,X('slap',.8)),(won,thud(1.2)),(won+.05,X('fail',.3,1.2)),
 (S(8)-.14,whoosh(.32,.8)),(S(8),X('paper',.4)),(sg,pen(.5,.6)),(sp,whoosh(.4,.7)),(sp+.45,X('pot',.4)),(sp+.62,X('sting',.5,1.2)),(sp+1.1,thud(.8)),(piz,X('crate',.4)),(piz+.1,X('creak',.3,.3)),(piz+.3,X('bird',.0)),
 (S(11)-.14,whoosh(.32,.8)),*[(S(11)+.1+i*.075,tick(.45)) for i in range(int(max(0,z0-.35-S(11))/.075))],(z0-.26,zipdn(.5)),(z0,X('buzzer',.6,.8)),(z0,thud(2.2)),(z0,X('sub',1.)),(fl+.05,whoosh(.4,.4)),(fl+.3,X('bell',.45)),(fl+.3,thud(.5)),
 (S(13)-.14,whoosh(.32,.7)),(you-.1,whoosh(.14,.6)),(you+.22,X('cymbal',.3,1.2)),(you,thud(1.6)),(you,ding(1318,.4)),(co,whoosh(.2,.6)),(co+.12,thud(1.)),(co+.15,cheer(1.3,.4)),(co+.14,bellring(.5,.4)),
 (S(15)-.14,whoosh(.32,.8)),(S(15)+.12,pop(.5)),(S(15)+.24,pop(.6)),(pu,X('bonk',.8)),(pu,whoosh(.2,.6)),(ru,X('skid1',.3,.4)),(ru,pop(.7)),*[(ru+.05+i*.12,tick(.5)) for i in range(5)],(cm,pop(.9)),(cm+.02,ding(1318,.3)),(cm+.1,ding(1760,.3)),(fo,X('slap',.6)),(fo,thud(.8)),(dur-.3,X('creak',.35,.3))])
mu,_=librosa.load(f'{R}/voice/birthday-music/funk.mp3',sr=SR,mono=False,duration=dur+1); mu=mu[:,:n]/np.sqrt((mu**2).mean())*.1
lv=[(0,.5),(HIT-.02,.5),(HIT,.15),(DN,.15),(by-.05,.2),(by,1.),(drop-.5,.9),(drop-.45,.35),(drop,.35),(drop+.5,.8),(nap-.05,.9),(nap,.3),(S(4)-.2,.3),(S(4),1.),(p0-.4,.8),(p0,.3),(S(6)-.1,.3),(S(6),1.),(jr-.03,1.),(jr,.15),(won,.2),(S(8)-.1,.3),(S(8),.9),(sp,.9),(sp+.5,.3),(piz-.05,.3),(piz,0.),(S(11)-.1,0.),(S(11),.9),(z0-.02,.7),(z0,.12),(S(13)-.1,.1),(S(13),.45),(you-.05,.5),(you,1.1),(dur-.05,1.1),(dur,.5)]
lv=sorted(lv); mu=mu*np.interp(tt,*zip(*lv))
en=np.convolve(np.abs(v),np.ones(4800)/4800,'same'); k=int(.16*SR); talk=np.convolve((en>.012).astype(float),np.ones(k)/k,'same'); loud=[HIT,DN,drop,p0,one,z0]
free=np.min([np.abs(tt-q-.15) for q in loud],0)<.28
mu=mu*(.95-.55*talk); fx=np.tanh(fx/.5)*.5*(1-.55*talk*~free); V=v*1.75; m=mu+fx*.6+V
db=lambda a:20*np.log10(np.sqrt((V[en>.012]**2).mean())/np.sqrt((a[...,en>.012]**2).mean())) if v.any() else 0
print(f'{dur:.1f}s, voice over music {db(mu):.1f} dB, over music+effects {db(mu+fx*.6):.1f} dB'); sf.write(OUT,(m/np.abs(m).max()*.97).T,SR)
