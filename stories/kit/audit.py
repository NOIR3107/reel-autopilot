"""audit.py <voice folder> <lines.json>: for each take: words right, clarity, seconds, pitch movement (semitones), loudness swing (dB)."""
import sys,json,os,difflib
F,LJ=sys.argv[1:3]; sys.argv=['x']; sys.path.insert(0,'/home/claude/ng'); os.chdir('/home/claude/ng')
from cut import *
def life(y,sr):
    f,v,_=librosa.pyin(y,fmin=60,fmax=600,sr=sr,frame_length=2048); f=f[v]; r=librosa.amplitude_to_db(librosa.feature.rms(y=y)[0]+1e-6); r=r[r>r.max()-35]
    return (float(np.nanpercentile(12*np.log2(f/np.nanmedian(f)),95)-np.nanpercentile(12*np.log2(f/np.nanmedian(f)),5)) if len(f)>5 else 0),float(r.std())
def test(path,text):
    y,_=librosa.load(path,sr=24000); y=tighten(y,24000,.3); h,W=hear(librosa.resample(y,orig_sr=24000,target_sr=16000)); ok=difflib.SequenceMatcher(None,''.join(norm(text)),''.join(norm(h))).ratio()
    return ok,float(mos(y,24000)[1]),len(y)/24000,*life(y,24000),h,W,y
if __name__=='__main__':
    R=[]
    for l in json.load(open(LJ)):
        for k in range(l.get('takes',3)):
            p=f"{F}/{l['key']}_{k}.wav"
            if not os.path.exists(p): continue
            ok,m,s,p1,d,h,W,y=test(p,l['text']); print(f"{l['key']}_{k} ok {ok:.2f} clear {m:.2f} {s:.2f}s pitch {p1:.1f} swing {d:.1f} | {h}",flush=True); R.append(dict(key=l['key'],take=k,ok=ok,clear=m,sec=s,pitch=p1,swing=d,heard=h))
    json.dump(R,open(F+'/audit.json','w'),indent=0)
