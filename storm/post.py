import cv2, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
P='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
CAP={1:'He poured',2:'leans out laughing.',3:'First boat in',4:'full throttle,',5:'that break.',6:'tiny ripples',7:'one teaspoon',8:'half an acre',9:'a buttered slide.',10:'stop breaking.',11:'a rope.',12:'"You missed a spot."'}
LINES={1:'He poured a whole jug of frying oil into the sea, right in the middle of a storm.',2:'The captain next door, in a brand new speedboat, leans out laughing. "Are you cooking the fish already?"',3:'One harbour, one bet. First boat in wins. The last one washes both.',4:'So the speedboat goes full throttle, straight over the top of the waves.',5:"But big waves alone rarely flip a boat. It's the ones that break.",6:"See, wind can't grip smooth water. It grabs the tiny ripples and pushes, until the top falls over.",7:'Now add oil. Benjamin Franklin once tried one teaspoon on a pond.',8:'It spread over half an acre, thinner than a soap bubble, and the water went smooth as glass.',9:"For the wind, it's like climbing a buttered slide. It just keeps slipping off.",10:'The big waves still roll under him. They just stop breaking. Next to him, they don\'t.',11:"The speedboat's engine drowns. So the old man brings his own patch of calm, and throws him a rope.",12:'Back in the harbour, the loser washes both boats. The old man eats his fries and leans in. "You missed a spot."'}
K={3:9,8:6,10:9,11:9,4:14,5:16,6:9}
def one(n):
    c=cv2.imread(f'out/c{n}.png'); d=cv2.imread(f'out/d{n}.png',0).astype(np.float32)/255; h,w=d.shape; k=K.get(n,22)*w/1080
    r=np.abs(d-.5)*k*2; r=np.clip(r-k*.12,0,None); r=cv2.GaussianBlur(r,(0,0),3*w/1080); lv=[0,2,5,10,18]; lv=[x*w/1080 for x in lv]; B=[c.astype(np.float32)]+[cv2.GaussianBlur(c,(0,0),max(.3,x*.6)).astype(np.float32) for x in lv[1:]]
    o=B[0].copy()
    for i in range(len(lv)-1): a=np.clip((r-lv[i])/(lv[i+1]-lv[i]),0,1)[...,None]; o=o*(1-a)+B[i+1]*a
    s=cv2.resize(o,(w//4,h//4),interpolation=cv2.INTER_AREA); g=cv2.GaussianBlur(np.clip(s-190,0,None),(0,0),9*w/1080)+cv2.GaussianBlur(np.clip(s-205,0,None),(0,0),26*w/1080); o+=cv2.resize(g,(w,h))*.42
    x=np.linspace(-1,1,w)[None]; y=np.linspace(-1,1,h)[:,None]; o*=(1-.24*np.clip((x**2*.8+y**2*.9)-.35,0,None))[...,None]
    o=255*np.clip(o/255,0,1)**1.03; m=o.mean(2,keepdims=True); o=m+(o-m)*1.1; o+=np.random.default_rng(n).normal(0,2.2,(h,w,1)); im=Image.fromarray(cv2.cvtColor(np.clip(o,0,255).astype(np.uint8),cv2.COLOR_BGR2RGB)); clean=im.copy()
    fs=int(84*w/1080); f=ImageFont.truetype(P,fs); t=CAP[n]
    while f.getlength(t)>w*.84: fs-=2; f=ImageFont.truetype(P,fs)
    sh=Image.new('L',im.size,0); D=ImageDraw.Draw(sh); D.text((w/2,h*.772),t,font=f,fill=255,anchor='mm',stroke_width=int(5*w/1080)); a=np.clip(cv2.GaussianBlur(np.array(sh),(0,0),7*w/1080).astype(np.float32)*1.1,0,200)/255; im=Image.fromarray((np.array(im)*(1-a[...,None]*.8)).astype(np.uint8)); ImageDraw.Draw(im).text((w/2,h*.772),t,font=f,fill='white',anchor='mm'); return im
if __name__=='__main__':
    T=[0]; 
    for n in range(1,13): T.append(T[-1]+len(LINES[n].split())/3.5+.25)
    print('words',sum(len(l.split()) for l in LINES.values()),'length',round(T[-1],1)); S=Image.new('RGB',(4*560+5*40,3*1230+250),'#0d1b26'); D=ImageDraw.Draw(S); D.text((40,45),'STORM OIL',font=ImageFont.truetype(P,96),fill='#ffc21f'); D.text((44,160),'12 frames  ·  about 1 minute  ·  every shot built in code',font=ImageFont.truetype(P.replace('Bold','Medium'),36),fill='#a9c0cc'); f=ImageFont.truetype(P.replace('Bold','Medium'),25); fb=ImageFont.truetype(P,28)
    for n in range(1,13):
        im=one(n); im.save(f'out/Storm-Oil-Frame-{n:02d}.jpg',quality=93); x=40+((n-1)%4)*600; y=250+((n-1)//4)*1230; S.paste(im.resize((560,996),Image.LANCZOS),(x,y)); t=int(T[n-1]); D.text((x,y+1008),f'{n}   0:{t:02d}',font=fb,fill='#ffc21f'); ln='';yy=y+1048
        for wd in LINES[n].split():
            if f.getlength(ln+' '+wd)>555: D.text((x,yy),ln,font=f,fill='#eef4f7'); yy+=33; ln=wd
            else: ln=(ln+' '+wd).strip()
        D.text((x,yy),ln,font=f,fill='#eef4f7')
    S.save('out/Storm-Oil-Storyboard.jpg',quality=92)
