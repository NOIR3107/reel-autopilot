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
CARD=TL['card']; EYES=next(s for s in TL['shots'] if s['id']==TL.get('eyes','end')); SAY=TL.get('say','n12'); WAV=os.environ.get('WAV','full.wav')
def card(f):
    """follow screen: Rook's glowing eyes, slowly closer"""
    t=(f-CARD)/TL['fps']; q=cv2.imread(f"{I}/{EYES['f1']-4+0*f:04d}.jpg") if STEP==1 else cv2.imread(f"{I}/{(EYES['f1']-4)//STEP*STEP:04d}.jpg"); q=cv2.resize(q,(W,H)); z=1.02+.05*t; q=cv2.warpAffine(q,np.float32([[z,0,W/2*(1-z)],[0,z,H*.40*(1-z)]]),(W,H),flags=cv2.INTER_CUBIC); g=np.linspace(0,1,H)[:,None,None]; a=(.92-.72*np.clip((g-.42)/.22,0,1))*min(1,t/.35)*(.94+.06*np.sin(t*9)); im=Image.fromarray(cv2.cvtColor((q*a).astype(np.uint8),cv2.COLOR_BGR2RGB)); b=TL['lines'].get(SAY); t0=b['t']-CARD/TL['fps'] if b else .4
    if t>t0-.05: u=min(1,(t-t0+.05)/.14); words(im,[('FOLLOW','#ffd866')],.655,190,(.7+.3*u)*(1+.018*np.sin(t*5)))
    if t>t0+.55: words(im,[(a,WH) for a in TL.get('follow',['to see','Episode 2'])],.752,92,1.)
    if t>t0+1.1: words(im,[(TL.get('ask','Who did I miss?'),'#c9a6ff')],.815,60,1.)
    return im
WH='#ffffff'
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(TL['fps']/STEP),'-i','-','-i',WAV,'-c:v','libx264',*os.environ.get('ENC','-crf 15 -preset medium').split(),'-pix_fmt','yuv420p','-r',str(TL['fps']),'-c:a','aac','-b:a','256k','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-t',str(END/TL['fps']),'-movflags','+faststart',O],stdin=subprocess.PIPE)
for f in range(0,END,STEP):
    if f>=CARD: p.stdin.write(card(f).tobytes()); continue
    q=cv2.imread(f'{I}/{f:04d}.jpg'); assert q is not None,f; q=cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC) if q.shape[1]!=W else q; im=Image.fromarray(cv2.cvtColor(q,cv2.COLOR_BGR2RGB)); t=f/TL['fps']
    for a,b,pt,_ in C:
        if a-.03<=t<b: u=t-a+.03; words(im,pt,.765,86,.82+.18*min(1,u/.10) if u<.10 else 1.); break
    for a,b,s in T:
        if a<=t<b: words(im,[(s,'#ffd866' if 'CONT' not in s else '#ffffff')],.20 if 'CONT' not in s else .47,96 if 'CONT' not in s else 88,.9+.1*min(1,(t-a)/.15))
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); print(O,round(os.path.getsize(O)/1e6,1),'MB')
