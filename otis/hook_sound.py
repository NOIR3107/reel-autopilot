import sys, os, json, numpy as np, soundfile as sf, librosa
G='/home/claude/ng'; os.chdir(G); sys.path.insert(0,G); import cut
ns={}; src=open('mix.py').read(); exec(src[:src.index('# cues:')],ns); SR=ns['SR']
X,whoosh,pop,thud,cheer,gasp,clink,wood,wind,spark=(ns[k] for k in('X','whoosh','pop','thud','cheer','gasp','clink','wood','wind','spark'))
V='/home/claude/reel-autopilot/voice/'; name=sys.argv[1]; pick=json.loads(sys.argv[2]); out=sys.argv[3]; dur=8.72; n=int(dur*SR)
CUT,CATCH,ZOOM,NEXT=.82,4.22,5.15,6.95
def take(f,i,end=None):
    y,_=librosa.load(f'{V}{f}/line_{i:02d}.wav',sr=24000); y,_=librosa.effects.trim(y,top_db=35); y=y if end is None else y[:int(end*24000)]; y=y.copy(); k=int(.03*24000); y[-k:]*=np.linspace(1,0,k); _,w=cut.hear(librosa.resample(y,orig_sr=24000,target_sr=16000)); y=cut.polish(y) if end is None else librosa.resample(y,orig_sr=24000,target_sr=SR); return y/np.sqrt((y[np.abs(y)>.01]**2).mean())*.13,w
vo=np.zeros(n); caps=[]
o,w=take('lift-otis',3,.93); a=int(.02*SR); vo[a:a+len(o)]+=o*1.1; print('otis',round(len(o)/SR,2),w)
for at,i,cards in((1.5,pick[0],['In 1854, this man','had his own rope cut.']),(4.3,pick[1],['And he lived.']),(5.3,pick[2],["You're about to",'invent how he did it.']),(7.12,pick[3],['This is a bucket','on a rope.'])):
    y,w=take(name,i); a=int(at*SR); vo[a:a+len(y)]+=y[:n-a]; end=at+len(y)/SR; said=[q[0] for q in w]; print(at,round(end,2),' '.join(said)); caps.append([at,end,cards,w])
mu,_=librosa.load(V+'ng-music/theme-sneaky.mp3',sr=SR,mono=True,duration=dur+1); mu=mu[:n]/np.sqrt((mu**2).mean())*.055; tt=np.arange(n)/SR; mu*=np.interp(tt,[0,CUT,CUT+.05,CATCH,CATCH+.4,dur],[.7,.7,.12,.12,1,1])
fx=np.zeros(n)
def at(s,y,g=1.): a=int(s*SR); fx[a:a+len(y)]+=y[:max(0,n-a)]*g
cr=X('crowd',.3,dur,1.,0,loop=1); at(0,cr*np.interp(np.arange(len(cr))/SR,[0,CUT,CUT+.1,2,CATCH,CATCH+.5,5,NEXT-.1,NEXT],[.7,.7,1,.25,.2,1,.6,.4,0]))
for s,y in((CUT-.3,whoosh(.32,.7)),(CUT,X('hammer',1.)),(CUT,wood(1.2)),(CUT+.01,X('snap',1.)),(CUT+.02,X('whip',.7)),(CUT,thud(1.1)),(CUT+.05,gasp(8,.9)),(CUT+.12,X('sub',.7)),(CUT+.3,X('creak',.35,1.6)),(1.5,wind(2.8,.12)),(2.2,ns['heart'](.55)),(3.1,ns['heart'](.6)),(3.85,ns['heart'](.65)),(CATCH+.02,X('ratchet',.6,.25)),(CATCH+.1,X('clang',1.)),(CATCH+.1,thud(1.7)),(CATCH+.1,X('doorheavy',.6)),(CATCH+.4,cheer(1.6,.45)),(ZOOM,whoosh(.6,.5)),(ZOOM+.7,pop(.6)),(ZOOM+.72,X('harp',.2)),(NEXT-.12,whoosh(.4,.9)),(NEXT+.1,X('creak',.3,1.2)),(NEXT+.15,wood(.4))): at(s,y)
en=np.convolve(np.abs(vo),np.ones(4800)/4800,'same'); k=int(.12*SR); talk=np.convolve((en>.012).astype(float),np.ones(k)/k,'same'); fx=np.tanh(fx/.55)*.55*(1-.45*talk*(np.minimum(np.abs(tt-CUT-.15),np.abs(tt-CATCH-.2))>.22)); mu*=1-.4*talk
m=vo*1.7+fx*.7+mu; v=vo*1.7; g=en>.012; print('voice over the rest',round(20*np.log10(np.sqrt((v[g]**2).mean())/np.sqrt(((fx*.7+mu)[g]**2).mean())),1),'dB'); sf.write(out,m/np.abs(m).max()*.96,SR); json.dump(caps,open(out+'.json','w'))
