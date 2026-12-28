"""Original Brazilian phonk, made from nothing but maths: distorted 808, cowbell riff, funk drum pattern, shouts.
track(plan) -> stereo float array. plan = [(section, bars)], sections: intro build drop drop2 break end. BPM fixed so fights can be cut to the grid: BEAT seconds a beat."""
import numpy as np,sys,os
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
SR=48000; BPM=130; BEAT=60/BPM; S16=BEAT/4; BAR=BEAT*4; rng=np.random.default_rng(7)
T=lambda s: np.arange(int(s*SR))/SR
def flt(y,lo=None,hi=None,o=4): return sosfilt(butter(o,[lo,hi] if lo and hi else lo or hi,'band' if lo and hi else 'high' if lo else 'low',fs=SR,output='sos'),y,axis=-1)
hz=lambda n: 43.6535*2**(n/12) # semitones above F1
def kick(g=1.): t=T(.34); f=46+190*np.exp(-t*42)+60*np.exp(-t*9); y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*7.5); y[:200]+=rng.normal(0,.35,200)*np.linspace(1,0,200); return np.tanh(y*4.2)*g
def bass(n,d,slide=0): # 808 driven hard, then clipped again after a low-pass: that is the phonk growl
    t=T(d+.03); f=hz(n)*2**(slide*np.clip(t/d,0,1)**2/12)*(1+.5*np.exp(-t*60)); ph=2*np.pi*np.cumsum(f)/SR; y=np.sin(ph)+.35*np.sin(2*ph+.4)+.12*np.sign(np.sin(ph*1.003)); y=np.tanh(y*5.5); y=np.clip(flt(y,hi=1500)*2.2,-.85,.85)+.75*flt(np.tanh(y*9),350,3800); e=np.minimum(1,t/.004)*np.minimum(1,np.maximum(0,(d+.03-t)/.03))*(.55+.45*np.exp(-t*3)); return y*e
def snare(g=1.): t=T(.22); y=flt(rng.normal(size=len(t)),900,9000)*np.exp(-t*21)*1.3+np.sin(2*np.pi*(190+120*np.exp(-t*60))*t)*np.exp(-t*26)*.8; [y.__setitem__(slice(int(o*SR),int(o*SR)+500),y[int(o*SR):int(o*SR)+500]+flt(rng.normal(size=500),1500,8000)*.5) for o in(.008,.017)]; return np.tanh(y*2.2)*g
def tom(f,g=1.): t=T(.16); return np.tanh(np.sin(2*np.pi*(f*t+f*.35*(1-np.exp(-t*38))/38))*np.exp(-t*19)*2.4)*g
def hat(d=.045,g=1.): t=T(d*4); return flt(rng.normal(size=len(t)),7500)*np.exp(-t/d*1.6)*g
def bell(n,d=.30,g=1.): # cowbell: two clashing square waves a dirty fifth apart
    t=T(d+.1); f=hz(n+48); y=np.sign(np.sin(2*np.pi*f*t))+.9*np.sign(np.sin(2*np.pi*f*1.4983*t+.3)); y=flt(y,f*.85,min(9000,f*7),2); e=np.exp(-t*(3.2/d))*.7+np.exp(-t*45)*.6; return np.tanh(y*e*2.6)*g
RIFF=[[(0,0),(2,0),(3,3),(5,0),(6,7),(8,0),(10,8),(11,7),(13,3),(14,5)],[(0,0),(2,0),(3,3),(5,0),(6,10),(8,7),(10,5),(11,3),(13,2),(14,-2)],[(0,3),(2,3),(3,7),(5,3),(6,12),(8,3),(10,10),(11,8),(13,7),(14,5)],[(0,-2),(2,-2),(3,2),(5,-2),(6,5),(8,-2),(10,3),(11,2),(12,0),(13,-1),(14,-2),(15,-4)]]
ROOT=[0,0,3,-2]; K_=(0,8,10); S_=(3,6,12)
def shout(k,semi=-4,cut=None):
    import soundfile as sf
    p=f'/home/claude/voices/knight2/{k}.wav'
    if not os.path.exists(p): return None
    y,sr=sf.read(p); y=y if y.ndim==1 else y.mean(1); y=resample_poly(y,SR,sr); r=2**(semi/12); y=np.interp(np.arange(0,len(y),r),np.arange(len(y)),y); y=y[:int(cut*SR)] if cut else y; return np.tanh(flt(y/np.abs(y).max(),220,5200)*3.2)*.8
def track(plan):
    N=int((sum(b for _,b in plan)*BAR+2.5)*SR); B={k:np.zeros((2,N)) for k in('kick','bass','drum','bell','vox','fx')}
    def put(bus,t,y,g=1.,pan=0.):
        a=int(t*SR); e=min(N,a+len(y))
        if e>a>=0: B[bus][0,a:e]+=y[:e-a]*g*np.sqrt(1-pan)/1.; B[bus][1,a:e]+=y[:e-a]*g*np.sqrt(1+pan)
    bar=0; kicks=[]; V=[shout('px0',-3),shout('px1',-4),shout('px2',-4)]
    for sec,nb in plan:
        for b in range(nb):
            t0=bar*BAR; q=b%4; full=sec in('drop','drop2'); last=b==nb-1
            if sec in('drop','drop2'):
                for s in K_: put('kick',t0+s*S16,kick(1. if s!=8 else .8)); kicks.append(t0+s*S16)
                hits=[(0,3),(3,3),(6,4),(10,2),(12,4)] if sec=='drop' else [(0,2),(2,1),(3,3),(6,2),(8,2),(10,2),(12,2),(14,2)]
                for s,l in hits: put('bass',t0+s*S16,bass(ROOT[q]+(12 if sec=='drop2' and s==14 else 0),l*S16*.96,-5 if s==12 and q==3 else 0))
                for s in S_: put('drum',t0+s*S16,snare(1.),.95)
                for s,f in((1,250),(5,310),(7,210),(9,310),(13,250),(15,210)): put('drum',t0+s*S16,tom(f),.34,(-.5,.5)[s%4>1])
                for s in range(0,16,2 if sec=='drop' else 1): put('drum',t0+s*S16,hat(.03 if s%4 else .05),.22 if s%4 else .32,.25)
                for s,n in RIFF[q]: put('bell',t0+s*S16,bell(n),.9); sec=='drop2' and put('bell',t0+s*S16,bell(n+12,.2),.4,.35)
                if last: [put('drum',t0+(12+i*.5)*S16,snare(.35+.08*i)) for i in range(8)]
                if V[0] is not None and q in(1,3): put('vox',t0+8*S16,V[0][:int(BAR/2*SR)],.55,-.2)
            elif sec in('intro','break'):
                for s,n in RIFF[q]: put('bell',t0+s*S16,flt(bell(n),hi=1400 if sec=='intro' else 2600),1.)
                if sec=='break': put('bass',t0,bass(ROOT[q],BAR*.9),.5)
                for s in(0,8): put('drum',t0+s*S16,hat(.05),.3)
            elif sec=='build':
                u=(b+1)/nb
                for s,n in RIFF[q]: put('bell',t0+s*S16,flt(bell(n),hi=900+5200*(b/nb)),.95)
                st=4 if b<nb/2 else 2
                for s in range(0,16,st if not last else 1): put('drum',t0+s*S16,snare(.18+.5*(b+s/16)/nb))
                if not last: put('kick',t0,kick(.8)); kicks.append(t0); put('kick',t0+8*S16,kick(.6)); kicks.append(t0+8*S16)
                if last: t=T(BAR); y=flt(rng.normal(size=len(t)),1200,9000)*(t/BAR)**2; put('fx',t0,y,.5); f=np.cumsum(120*2**(3.2*t/BAR))/SR; put('fx',t0,np.tanh(np.sin(2*np.pi*f)*2)*(t/BAR)**1.5,.22)
                if last and V[1] is not None: put('vox',t0+6*S16,V[1][:int(BAR*.62*SR)],.8)
            elif sec=='end' and b==0: put('kick',t0,kick(1.)); kicks.append(t0); put('bass',t0,bass(0,1.3,-7)); put('bell',t0,bell(0,.9)); put('drum',t0,snare(1.)); V[2] is not None and put('vox',t0+S16*2,V[2],.7)
            if full and b==0: t=T(1.6); put('fx',t0,flt(rng.normal(size=len(t)),2500)*np.exp(-t*3.2),.42); put('fx',t0,np.sin(2*np.pi*np.cumsum(38+70*np.exp(-t*10))/SR)*np.exp(-t*2.6),.7)
            bar+=1
    duck=np.ones(N); e=T(.17); d_=1-.78*(1-e/.17)**1.3
    for k in kicks: a=int(k*SR); n_=min(N,a+len(d_))-a; duck[a:a+n_]=np.minimum(duck[a:a+n_],d_[:n_])
    ir=rng.normal(size=(2,int(1.1*SR)))*np.exp(-T(1.1)*5.5); ir=flt(ir,500,7000); ir/=np.sqrt((ir**2).sum(1,keepdims=True))
    wet=lambda x,g: x+g*np.stack([fftconvolve(x[c],ir[c])[:N] for c in(0,1)])
    m=B['kick']*.80+B['bass']*.62*duck+wet(B['drum']*.80,.12)+wet(B['bell'],.30)*.56*(.35+.65*duck)+wet(B['vox'],.25)*.75+B['fx']*.45*(.3+.7*duck)
    lo_=flt(m,hi=95); m=m-.45*lo_; m=flt(np.tanh(m*1.6),34); return m*.95/np.abs(m).max()
if __name__=='__main__':
    import soundfile as sf; y=track([('build',2),('drop',4),('drop2',4),('end',1)]); sf.write('phonk-code.wav',y.T,SR); print(y.shape[1]/SR,'s peak',np.abs(y).max(),'rms',np.sqrt((y**2).mean()))
