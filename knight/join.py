"""python join.py <frames folder> <out.mp4> [width] : captions + sound over the clean frames"""
import cv2,sys,os,subprocess,numpy as np; from PIL import Image,ImageDraw,ImageFont; from caps import caps,TL
I,O=sys.argv[1:3]; W=int(sys.argv[3]) if len(sys.argv)>3 else 1080; H=W*16//9; k=W/1080; FT={}; C,T=caps(); END=int(os.environ.get('END',TL['frames'])); STEP=int(os.environ.get('STEP',1))
F=lambda s: FT.setdefault(s,ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)),'nunito.ttf'),s))
def words(im,parts,y,size,pop):
    s=max(8,int(size*k*pop)); f=F(s); d=ImageDraw.Draw(im); sp=d.textlength(' ',f); w=sum(d.textlength(a,f) for a,_ in parts)+sp*(len(parts)-1)
    while w>W*.90: s=int(s*.93); f=F(s); sp=d.textlength(' ',f); w=sum(d.textlength(a,f) for a,_ in parts)+sp*(len(parts)-1)
    for sw,sh in((int(s*.17),int(5*k)),(int(s*.17),0),(0,0)):
        x=(W-w)/2
        for a,c in parts: d.text((x,y*H-s*.62+sh),a,font=f,fill=c if not sw else '#15101f',stroke_width=sw,stroke_fill='#15101f'); x+=d.textlength(a,f)+sp
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(TL['fps']/STEP),'-i','-','-i','full.wav','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p','-r',str(TL['fps']),'-c:a','aac','-b:a','256k','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-t',str(END/TL['fps']),'-movflags','+faststart',O],stdin=subprocess.PIPE)
for f in range(0,END,STEP):
    q=cv2.imread(f'{I}/{f:04d}.jpg'); assert q is not None,f; q=cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC) if q.shape[1]!=W else q; im=Image.fromarray(cv2.cvtColor(q,cv2.COLOR_BGR2RGB)); t=f/TL['fps']
    for a,b,pt,_ in C:
        if a-.03<=t<b: u=t-a+.03; words(im,pt,.765,86,.82+.18*min(1,u/.10) if u<.10 else 1.); break
    for a,b,s in T:
        if a<=t<b: words(im,[(s,'#ffd866' if 'CONT' not in s else '#ffffff')],.20 if 'CONT' not in s else .47,96 if 'CONT' not in s else 88,.9+.1*min(1,(t-a)/.15))
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); print(O,round(os.path.getsize(O)/1e6,1),'MB')
