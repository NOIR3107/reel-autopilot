"""Grade, caption, encode: join.py <frames dir> <out.mp4>   (any frame size; always 1080x1920 out)"""
import sys,json,subprocess,cv2,numpy as np; from concurrent.futures import ThreadPoolExecutor
B='/home/claude/bridge/'; D,out=sys.argv[1:3]; W,H=1080,1920; sys.argv=['x',D,'/home/claude/otis/us.wav',out]; exec(open('/home/claude/otis/post.py').read().split("if __name__")[0]); CAP=json.load(open(B+'caps.json')); TL=json.load(open(B+'tl.json')); N_=sum(s['frames'] for s in TL); W,H=1080,1920
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VG=1-.2*(((xx/W-.5)*1.3)**2+((yy/H-.5)*1.3)**2)[...,None]; rg=np.random.default_rng(1); GR=[rg.normal(0,2.2,(H,W,1)).astype(np.float32) for _ in range(4)]; storm=[(s['start'],s['start']+s['frames']) for s in TL if s['id'] in('hook','jam','his','hers')]
def one(i):
    c=cv2.imread(f'{D}/{i:04d}.jpg'); assert c is not None,i
    if c.shape[1]!=W: c=cv2.resize(c,(W,H),interpolation=cv2.INTER_LANCZOS4)
    q=cv2.resize(c,(W//4,H//4),interpolation=cv2.INTER_AREA); g=cv2.resize(cv2.GaussianBlur(cv2.subtract(q,(205,205,205,0)),(0,0),9),(W,H)).astype(np.float32); s=cv2.GaussianBlur(c,(0,0),1.4); o=cv2.addWeighted(c,1.35,s,-.35,0).astype(np.float32)/255; o=o*.86+.14*o*o*(3-2*o); o=(o*255+g*.35)*VG
    im=Image.fromarray(cv2.cvtColor(np.clip(o+GR[i%4],0,255).astype(np.uint8),cv2.COLOR_BGR2RGB)); T=i/30; ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    for a,b,t in CAP:
        if a-.03<=T<b: box(d,W/2,H*(.2 if any(x['id']=='nolegs' and x['start']<=i<x['start']+x['frames'] for x in TL) else .775),[t],F('Bold',62 if F('Bold',62).getlength(t)<900 else 54))
    im.paste(ov,(0,0),ov); return np.asarray(im).tobytes()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i',B+'full.wav','-map','0:v','-map','1:a','-t',str(N_/30),'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','libx264','-preset','medium','-crf','17','-maxrate','14M','-bufsize','28M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',out],stdin=subprocess.PIPE)
with ThreadPoolExecutor(2) as ex:
    for i in range(0,N_,60):
        for b in ex.map(one,range(i,min(i+60,N_))): p.stdin.write(b)
p.stdin.close(); sys.exit(p.wait())
