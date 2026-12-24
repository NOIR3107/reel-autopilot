"""Preview: the finished opening, then one still per scene with the real voice, captions and quiet music -> send/Elevator-Preview.mp4"""
import sys,os,json,subprocess,numpy as np,cv2,soundfile as sf,librosa
H='/home/claude/otis/'; os.chdir('/home/claude/ng'); sys.path.insert(0,'/home/claude/ng'); import cut
from PIL import Image,ImageDraw
sys.argv=['x','f',H+'us.wav','o']; exec(open(H+'post.py').read().split("def frame(i)")[0].replace("wav+'.json'","wav+'.json'"))
H="/home/claude/otis/"; SR=48000; TL=json.load(open(H+'tl2.json')); LN=json.load(open(H+'lines2.json')); RS={o['i']:o for o in json.load(open(H+'rest.json'))}; NF=sum(s['frames'] for s in TL); n=int(NF/30*SR); vo=np.zeros(n); CAP=[]
CARDS={0:['Pull one side,','and the other goes up.'],1:['Now make it','a hundred times heavier.'],2:['Nobody can pull that.'],3:['So you add a motor.'],4:['It works, but it lifts','all the weight, every time.'],5:['So you hang','a heavy weight','on the other side.'],6:['Now they balance,','and the motor','barely works.'],7:['But on a long rope,','the room swings.'],8:['So you add steel rails.'],9:['But what if','the rope snaps?'],10:['Use six.','Even one can','hold the room.'],11:['But what if','all six snap?'],12:['So you put a bent','steel spring on top.'],13:['The rope keeps it bent.'],14:['No rope?','It snaps flat,','straight into the teeth.'],15:['And the room stops.'],16:["That's why he smiled."],17:['Congratulations.','You just invented','the safe elevator.'],'otis':['All safe, gentlemen!','All safe!']}
CARDS[0][1]='and the other side goes up.'
for l in LN:
    i=l['i']
    if i=='otis': y,_=librosa.load(cut.D+'lift-allsafe/line_01.wav',sr=24000); y=cut.tighten(y,24000,.25); W=cut.hear(librosa.resample(y,orig_sr=24000,target_sr=16000))[1]
    else: y,_=sf.read(H+f'v/{i:02d}.wav'); W=RS[i]['words']
    y=cut.polish(y.astype(np.float32)); a=int(l['at']*SR); y=y[:n-a]; vo[a:a+len(y)]+=y*(1.1 if i=='otis' else 1); e=l['at']+len(y)/SR; st=[]; k=0
    for c in CARDS[i]: st.append(l['at']+(W[k][1] if k else 0)); k+=len(c.split())
    assert k==len(W),(i,k,W); CAP+=[(s,(st+[e+.2])[q+1],c) for q,(s,c) in enumerate(zip(st,CARDS[i]))]
json.dump(CAP,open(H+'caps2.json','w')); off=8.73; mu,_=librosa.load(cut.D+'ng-music/theme-sneaky.mp3',sr=SR,mono=True); mu=np.tile(mu,3)[int(off*SR):int(off*SR)+n]; mu=mu/np.sqrt((mu**2).mean())*.055
en=np.convolve(np.abs(vo),np.ones(4800)/4800,'same')>.012; m=vo*1.7+mu*(1-.4*np.convolve(en.astype(float),np.ones(5760)/5760,'same')); sf.write('/tmp/rest.wav',m/np.abs(m).max()*.96,SR)
P=dict(pull=[(0,'still/0001')],heavy=[(0,'still/0002')],motor=[(0,'still3/0000')],balance=[(0,'still2/0001')],swing=[(0,'still/0005')],rails=[(0,'still3/0001')],six=[(0,'still3/0002'),(1.7,'still3/0003'),(2.3,'still3/0004')],fall=[(0,'still/0008')],spring=[(0,'still/0009')],snap=[(0,'still/0009'),(1.25,'still2/0002'),(3.35,'still/0010')],safe=[(0,'still/0011')],final=[(0,'still/0012')])
im={}
def pic(f):
    if f not in im: im[f]=cv2.cvtColor(cv2.resize(cv2.imread(H+f+'.jpg'),(W0,H0),interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2RGB)
    return im[f]
W0,H0=1080,1920; W=1080
o='/tmp/rest.mp4'; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i','/tmp/rest.wav','-shortest','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-crf','19','-c:a','aac','-b:a','192k',o],stdin=subprocess.PIPE); last=None
for s in TL:
    for f in range(s['frames']):
        t=f/30; T=(s['start']+f)/30; g=[q for a,q in P[s['id']] if a<=t][-1]; c=next((c for a,b,c in CAP if a<=T<b),None)
        if last is None or last[0]!=(g,c):
            q=Image.fromarray(pic(g)); ov=Image.new('RGBA',(W0,H0),(0,0,0,0)); d=ImageDraw.Draw(ov)
            if c: box(d,W0/2,H0*.765,[c],F('Bold',62 if F('Bold',62).getlength(c)<900 else 56))
            q.paste(ov,(0,0),ov); last=((g,c),np.asarray(q).tobytes())
        p.stdin.write(last[1])
p.stdin.close(); p.wait()
subprocess.run(['ffmpeg','-v','error','-y','-i',H+'send/Elevator-Hook-American-voice.mp4','-i',o,'-filter_complex','[0:v]setsar=1[a];[1:v]setsar=1[b];[a][0:a][b][1:a]concat=n=2:v=1:a=1[v][s]','-map','[v]','-map','[s]','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',H+'send/Elevator-Preview.mp4'],check=True)
