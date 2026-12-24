"""Voice, music and effects for the rest of the elevator reel -> rest.wav + caps2.json; joined to the opening's us.wav -> full.wav"""
import sys,os,json,numpy as np,soundfile as sf,librosa
H='/home/claude/otis/'; G='/home/claude/ng'; os.chdir(G); sys.path.insert(0,G); import cut
ns={}; src=open('mix.py').read(); exec(src[:src.index('# cues:')],ns); SR=ns['SR']
X,whoosh,pop,thud,cheer,gasp,clink,wood,wind,ding=(ns[k] for k in('X','whoosh','pop','thud','cheer','gasp','clink','wood','wind','ding'))
TL=json.load(open(H+'tl2.json')); LN=json.load(open(H+'lines2.json')); RS={o['i']:o for o in json.load(open(H+'rest.json'))}; Z={s['id']:s['start']/30 for s in TL}; E={s['id']:(s['start']+s['frames'])/30 for s in TL}; Q={s['id']:s['cue'] for s in TL}
dur=sum(s['frames'] for s in TL)/30; n=int(round(dur*SR)); vo=np.zeros(n); CAP=[]
CARDS=eval(open(H+'preview.py').read().split('CARDS=')[1].split('\n')[0]); CARDS[0][1]='and the other side goes up.'
for l in LN:
    i=l['i']
    if i=='otis': y,_=librosa.load(cut.D+'lift-allsafe/line_01.wav',sr=24000); y=cut.tighten(y,24000,.25); W=cut.hear(librosa.resample(y,orig_sr=24000,target_sr=16000))[1]
    else: y,_=sf.read(H+f'v/{i:02d}.wav'); W=RS[i]['words']
    y=cut.polish(y.astype(np.float32)); a=int(l['at']*SR); y=y[:n-a]; vo[a:a+len(y)]+=y*(1.1 if i=='otis' else 1); e=l['at']+len(y)/SR; st=[]; k=0
    for c in CARDS[i]: st.append(l['at']+(W[k][1] if k else 0)); k+=len(c.split())
    assert k==len(W),(i,k,W); CAP+=[[s,(st+[e+.2])[q+1],c] for q,(s,c) in enumerate(zip(st,CARDS[i]))]
for a,b in zip(CAP,CAP[1:]): a[1]=min(a[1],b[0])
json.dump(CAP,open(H+'caps2.json','w')); fx=np.zeros(n); tt=np.arange(n)/SR
def at(s,*Y):
    for y in Y: a=int(s*SR); q=y[:max(0,n-a)]; fx[a:a+len(q)]+=q
def hum(s,d,g=.16,r=.8): y=X('engine',g,d,r,0,loop=1); at(s,y*np.minimum(1,np.arange(len(y))/(.08*SR)))
z=Z['pull']; [at(z+.15+k*.55,X('creak',.3,.45,1.25+.1*k),wood(.16)) for k in range(4)]
z=Z['heavy']; at(z-.08,whoosh(.3,.5)); at(z+.62,X('swish',.45),X('creak',.4,.5)); at(z+1.1,thud(1.5),X('clang',.35),X('whip',.4)); [at(z+1.45+k*.45,X('creak',.3,.4,.9+.1*(k%2))) for k in range(4)]; at(z+1.95,X('squeak',.22,.4))
z=Z['motor']; at(z-.05,whoosh(.3,.5)); at(z+.05,X('start',.45,.7),X('lock',.4)); hum(z+.1,E['strain']-z-.15,.2,1.); at(Z['strain'],whoosh(.25,.4)); [at(Z['strain']+.3+k*.8,X('creak',.4,.6,.7)) for k in range(3)]; at(z+.95,X('tss',.3,.6)); at(Z['strain']+1.7,X('tss',.35,.8))
z=Z['balance']; at(z-.05,whoosh(.35,.6)); at(z+.9,X('chains',.3,.6),X('swish',.4)); at(z+1.32,X('clang',.6),thud(1.)); hum(z+.2,E['balance']-z-.3,.07,.8); at(z+2.5,X('harp',.13))
z=Z['swing']; at(z-.05,whoosh(.35,.6)); [at(z+k,thud(1.3),X('crate',.55),X('doorheavy',.3)) for k in(1.04,2.05)]; at(z+.1,wind(2.8,.2)); at(z+1.1,gasp(8,.5)); [at(z+.35+k*.7,X('creak',.3,.5,1.1)) for k in range(4)]
z=Z['rails']; at(z,X('swish',.4)); at(z+.4,X('clang',.9),thud(1.3)); at(z+1.1,X('ratchet',.25,.5)); hum(z+.6,1.7,.07,.9)
z=Z['six']; S,U=Q['six']; at(z-.05,whoosh(.3,.5)); hum(z,S,.14,.8); at(z+S-.35,X('creak',.5,.35,1.4)); at(z+S,X('snap',1.),X('whip',.8),X('clang',.4),thud(1.)); at(z+S+.05,X('tss',.4,.5)); [at(z+U+k*.07,X('lock',.45,.2,1+.06*k),clink(.16)) for k in range(6)]; hum(z+U+.4,E['six']-z-U-.4,.12,.8)
z=Z['fall']; S=Q['fall'][0]; hum(z,S,.08,.9); at(z+S,X('snap',1.),X('whip',.9),X('snap',.6,None,1.3)); at(z+S+.05,X('fall',.5,1.75),gasp(8,.8)); at(z+S+.1,wind(E['fall']-z-S-.1,.6))
z=Z['spring']; hum(z,3.4,.06,.9); at(z+.15,X('swish',.45)); at(z+.58,X('clang',.7),thud(1.)); at(z+Q['spring'][1]-.1,X('spring',.45),X('creak',.4,.5,.8))
z=Z['snap']; C,K,S=Q['snap']; at(z+C,X('snap',1.),X('whip',.8)); at(z+C+.05,gasp(8,.7)); at(z+K-.08,X('spring',.6)); at(z+K,X('clang',1.2),thud(1.8),X('doorheavy',.7),X('sub',.6)); at(z+K+.03,X('ratchet',.5,.25),X('screech',.2,.5)); at(z+S,cheer(1.5,.45),pop(.4))
z=Z['safe']; c=X('crowd',.45,E['safe']-z+.3,1.,0,loop=1); at(z,c*np.interp(np.arange(len(c))/SR,[0,.1,1.5,E['safe']-z-.2,E['safe']-z+.3],[.4,1,.7,.5,0])); at(z-.05,whoosh(.3,.6)); at(z+2.75,X('wink',.3))
z=Z['final']; at(z-.05,whoosh(.4,.6)); hum(z+.1,4.6,.06,.8); at(z+.3,cheer(1.4,.25)); at(z+4.7,ding(1318,.35)); at(z+4.85,ding(1046,.3))
off=262/30; mu,_=librosa.load(cut.D+'ng-music/theme-sneaky.mp3',sr=SR,mono=True); o=int(off*SR); ref=mu[:int(8.72*SR)]; mu=np.tile(mu,3)[o:o+n]/np.sqrt((ref**2).mean())*.055
f=Z['fall']+Q['fall'][0]; cc=Z['snap']; mu*=np.interp(tt,[0,f-.02,f+.02,E['fall'],E['fall']+.3,cc+.33,cc+.36,cc+1.2,cc+1.8,dur-.5,dur],[1,1,.1,.1,1,1,.1,.1,1.1,1.1,.5])
hits=[Z['heavy']+1.1,Z['balance']+1.32,Z['swing']+1.04,Z['swing']+2.05,Z['rails']+.4,Z['six']+Q['six'][0],f,Z['spring']+.58,cc+C,cc+K]
en=np.convolve(np.abs(vo),np.ones(4800)/4800,'same'); k=int(.12*SR); talk=np.convolve((en>.012).astype(float),np.ones(k)/k,'same'); far=np.min([np.abs(tt-h-.12) for h in hits],0)>.2
fx=np.tanh(fx/.55)*.55*(1-talk*np.where(far,.5,.25)); mu*=1-.4*talk; m=vo*1.7+fx*.7+mu; g=en>.012; print('voice over the rest %.1f dB'%(20*np.log10(np.sqrt(((vo[g]*1.7)**2).mean())/np.sqrt(((fx*.7+mu)[g]**2).mean()))))
a,_=sf.read(H+'us.wav'); op=librosa.resample(a,orig_sr=_,target_sr=SR) if _!=SR else a; w=op[int(7.15*SR):int(8.4*SR)]; e0=np.sqrt((w[np.abs(w)>.02]**2).mean()); x=(vo*1.7+mu)[g]; e1=np.sqrt((x[np.abs(x)>.02]**2).mean()); m*=e0/e1; m=np.where(np.abs(m)>.8,np.sign(m)*(.8+.16*np.tanh((np.abs(m)-.8)/.16)),m)
N0=int(round(off*SR)); full=np.zeros(N0+n); full[:min(len(op),N0)]=op[:N0]; full[N0:]=m; q=int(.02*SR); full[N0-q:N0+q]*=1; sf.write(H+'rest.wav',m,SR); sf.write(H+'full.wav',full,SR); print('level match',round(e0/e1,2),'length',len(full)/SR)
