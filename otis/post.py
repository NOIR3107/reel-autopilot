import sys, json, subprocess, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
src,wav,out=sys.argv[1:4]; W,H=1080,1920; caps=json.load(open(wav+'.json')); CUT,CATCH,ZOOM,NEXT=.82,4.22,5.15,6.95
F=lambda w,s: ImageFont.truetype(f'/usr/share/fonts/truetype/google-fonts/Poppins-{w}.ttf',int(s)); GR=[np.random.default_rng(i).integers(-3,4,(H,W,1),dtype=np.int16) for i in range(4)]
x=np.linspace(-1,1,W)[None]; y=np.linspace(-1,1,H)[:,None]; VG=(1-.2*np.clip(x**2*.8+y**2*.9-.45,0,None))[...,None].astype(np.float32)
def box(d,cx,cy,T,f,k=1.):
    tw=max(f.getlength(t) for t in T); lh=f.size*1.32; bh=lh*len(T)+34; d.rounded_rectangle([cx-tw/2-34,cy-bh/2,cx+tw/2+34,cy+bh/2],22,fill=(16,20,26,205))
    for i,t in enumerate(T): d.text((cx,cy+(i-(len(T)-1)/2)*lh),t,font=f,fill='white',anchor='mm')
def frame(i):
    t=i/30; c=cv2.imread(f'{src}/{i:04d}.jpg'); P=json.load(open(f'{src}/{i:04d}.json'))
    q=cv2.resize(c,(W//4,H//4),interpolation=cv2.INTER_AREA); g=cv2.resize(cv2.GaussianBlur(cv2.subtract(q,(215,215,215,0)),(0,0),8),(W,H)).astype(np.float32); o=(c.astype(np.float32)+g*.45)*VG
    if CUT<=t<CUT+.07: o=o*.45+255*.55
    im=Image.fromarray(cv2.cvtColor(np.clip(o+GR[i%4],0,255).astype(np.uint8),cv2.COLOR_BGR2RGB)); ov=Image.new('RGBA',(W,H),(0,0,0,0)); D=ImageDraw.Draw(ov)
    if t<1.42:
        k=1+.16*max(0,1-abs(t-.55)/.12); D.text((W/2,H*.71),'CUT THE\nROPE!',font=F('Bold',150*k),fill='#ffd23f',anchor='mm',align='center',spacing=0,stroke_width=16,stroke_fill='#14181f')
    if 1.55<t<CATCH-.05: box(D,W/2,H*.075+20,['NEW YORK, 1854'],F('Bold',44))
    for a,b,cards,w in caps:
        n=[len(z.split()) for z in cards]; st=[a+(0 if j==0 else ([q[1] for q in w]+[9]*9)[sum(n[:j]) + (2 if '1854' in cards[0] else 0)]) for j in range(len(cards))]
        for j,z in enumerate(cards):
            e=st[j+1] if j+1<len(cards) else b+.18
            if st[j]<=t<e: box(D,W/2,H*.765,[z],F('Bold',62))
    if ZOOM+.66<t<NEXT:
        u=min(1,(t-ZOOM-.66)/.16); k=(1.25-.25*u if u>.6 else 1.25*u/.6)*(1+.05*np.sin(t*9)); X,Y=P['q'][0]*W,P['q'][1]*H; R=170*k; D.ellipse([X-R,Y-R,X+R,Y+R],fill='#ffd23f',outline='#14181f',width=14); D.text((X,Y+6*k),'?',font=F('Bold',max(8,230*k)),fill='#14181f',anchor='mm')
    im.paste(ov,(0,0),ov); return np.asarray(im).tobytes()
if __name__=='__main__':
    N=262; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i',wav,'-map','0:v','-map','1:a','-t',str(N/30),'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','libx264','-preset','slow','-crf','16','-maxrate','16M','-bufsize','32M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',out],stdin=subprocess.PIPE)
    with ThreadPoolExecutor(2) as ex:
        for b in ex.map(frame,range(N)): p.stdin.write(b)
    p.stdin.close(); p.wait()
