"""Grade, caption and join: join.py <opening frames> <rest frames> <out.mp4> [width]   (rest frames may be small drafts)"""
import sys,json,subprocess,cv2,numpy as np; R='/home/claude/otis/'; A,B,out=sys.argv[1:4]; sys.argv=['x',A,R+'us.wav',out]; exec(open(R+'post.py').read().split("if __name__")[0]); CAP=json.load(open(R+'caps2.json')); NR=sum(s['frames'] for s in json.load(open(R+'tl2.json')))
H0=H
_rd=cv2.imread
cv2.imread=lambda f,*a: (lambda c: c if c.shape[1]==W else cv2.resize(c,(W,H0),interpolation=cv2.INTER_CUBIC))(_rd(f,*a))
def rest(i):
    T=i/30; c=cv2.imread(f'{B}/{i:04d}.jpg'); 
    q=cv2.resize(c,(W//4,H0//4),interpolation=cv2.INTER_AREA); g=cv2.resize(cv2.GaussianBlur(cv2.subtract(q,(215,215,215,0)),(0,0),8),(W,H0)).astype(np.float32); o=(c.astype(np.float32)+g*.45)*VG
    im=Image.fromarray(cv2.cvtColor(np.clip(o+GR[(i+262)%4],0,255).astype(np.uint8),cv2.COLOR_BGR2RGB)); ov=Image.new('RGBA',(W,H0),(0,0,0,0)); D=ImageDraw.Draw(ov)
    for a,b,t in CAP:
        if a<=T<b: box(D,W/2,H0*.765,[t],F('Bold',62 if F('Bold',62).getlength(t)<900 else 56))
    im.paste(ov,(0,0),ov); return np.asarray(im).tobytes()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H0}','-r','30','-i','-','-i','/home/claude/otis/full.wav','-map','0:v','-map','1:a','-t',str((262+NR)/30),'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','libx264','-preset','medium','-crf','16','-maxrate','13M','-bufsize','26M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',out],stdin=subprocess.PIPE)
with ThreadPoolExecutor(2) as ex:
    for i in range(0,262+NR,60):
        for b in ex.map(lambda k: frame(k) if k<262 else rest(k-262),range(i,min(i+60,262+NR))): p.stdin.write(b)
p.stdin.close(); sys.exit(p.wait())
