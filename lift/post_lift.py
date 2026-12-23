import cv2, json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B='/usr/share/fonts/truetype/google-fonts/Poppins-'
F=lambda w,s: ImageFont.truetype(f'{B}{w}.ttf',int(s))
L={1:"This is a bucket on a rope. Pull one side, and the other side goes up.",2:"Now make it a hundred times heavier. A whole room, full of people. Nobody can pull that.",3:"So you put a motor on the roof. It works, but it has to lift everything, every single time.",4:"So you hang a heavy weight on the other end. Now the two sides almost balance, and the motor only lifts the difference.",5:"But on a long rope, the room swings, and smashes into the walls.",6:"So you add two steel rails, and wheels that hold on to them. Now it can only go up and down.",7:"But what if the rope snaps? You use six. Any one of them could hold the room alone.",8:"But what if they all snap? The room falls. So you need something that can catch it.",9:"You put steel jaws around each rail. But at that speed, nobody is fast enough to close them.",10:"So let the fall do it. A small wheel spins with the room. If it spins too fast, its weights fly outward.",11:"That pulls the jaws shut. The wedges bite into the rail, and the harder it pulls, the tighter they grip.",12:"The room stops. Everyone's fine. Congratulations. You've just invented the elevator."}
CAP={1:"This is a bucket on a rope",2:"Now make it\na hundred times heavier",3:"So you put a motor\non the roof",4:"So you hang a heavy weight\non the other end",5:"the room swings",6:"So you add two steel rails",7:"But what if the rope snaps?",8:"But what if they all snap?",9:"You put steel jaws\naround each rail",10:"its weights fly outward",11:"The wedges bite into the rail",12:"You've just invented\nthe elevator"}
COL={'y':'#ffc73a','w':'#ffffff','r':'#ff5a4a','g':'#46d07f'}
def one(n):
    c=cv2.imread(f'lift/c{n}.png'); d=cv2.imread(f'lift/d{n}.png',0).astype(np.float32)/255; h,w=d.shape; k={1:20,2:6,4:6,8:9,12:5,5:9,3:10}.get(n,17)*w/1080
    r=np.clip(np.abs(d-.5)*k*2-k*.12,0,None); r=cv2.GaussianBlur(r,(0,0),3*w/1080); lv=[x*w/1080 for x in (0,2,5,10,18)]; Bs=[c.astype(np.float32)]+[cv2.GaussianBlur(c,(0,0),max(.3,x*.6)).astype(np.float32) for x in lv[1:]]; o=Bs[0].copy()
    for i in range(4): a=np.clip((r-lv[i])/(lv[i+1]-lv[i]),0,1)[...,None]; o=o*(1-a)+Bs[i+1]*a
    s=cv2.resize(o,(w//4,h//4),interpolation=cv2.INTER_AREA); g=cv2.GaussianBlur(np.clip(s-215,0,None),(0,0),9*w/1080)+cv2.GaussianBlur(np.clip(s-225,0,None),(0,0),24*w/1080); o+=cv2.resize(g,(w,h))*.35
    x=np.linspace(-1,1,w)[None]; y=np.linspace(-1,1,h)[:,None]; o*=(1-.17*np.clip((x**2*.8+y**2*.9)-.45,0,None))[...,None]; o+=np.random.default_rng(n).normal(0,1.8,(h,w,1)); im=Image.fromarray(cv2.cvtColor(np.clip(o,0,255).astype(np.uint8),cv2.COLOR_BGR2RGB)); u=w/1080
    for a in json.load(open(f'lift/t{n}.txt')):
        D=ImageDraw.Draw(im); X,Y=a['x']*w,a['y']*h; tx,ty=X+a['d'][0]*w,Y+a['d'][1]*h*.6; f=F('Bold',(118 if a.get('title') else 92 if a.get('big') else 46)*u); tw=f.getlength(a['t']); m=36*u
        if a.get('big'): # draw a real arrow, the font has none
            up=a['t']=='↑'; s1=-1 if up else 1; ln=95*u; 
            for wd,cl in ((26*u,'#12323a'),(15*u,COL[a['c']])): D.line([(X,Y-s1*ln),(X,Y+s1*ln*.7)],fill=cl,width=int(wd)); q=(38*u if wd>20*u else 30*u); D.polygon([(X-q,Y+s1*ln*.55),(X+q,Y+s1*ln*.55),(X,Y+s1*(ln*.55+q*1.5))],fill=cl)
            continue
        tx=min(max(tx,m+tw/2),w-m-tw/2)
        if not a.get('nl'):
            for wd,cl in ((9*u,'#10242a'),(4*u,'#ffffff')): D.line([(X,Y),(tx,ty+(30*u if ty<Y else -30*u))],fill=cl,width=int(wd))
            D.ellipse([X-10*u,Y-10*u,X+10*u,Y+10*u],fill=COL[a['c']],outline='#10242a',width=int(4*u))
        D.text((tx,ty),a['t'],font=f,fill=COL[a['c']],anchor='mm',stroke_width=int(8*u),stroke_fill='#10242a')
    f=F('Medium',45*u); T=CAP[n].split('\n'); tw=max(f.getlength(t) for t in T); lh=60*u; bh=lh*len(T)+34*u; cy=h*.765; ov=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(ov).rounded_rectangle([w/2-tw/2-32*u,cy-bh/2,w/2+tw/2+32*u,cy+bh/2],20*u,fill=(16,20,24,190)); im=Image.alpha_composite(im.convert('RGBA'),ov).convert('RGB'); D=ImageDraw.Draw(im)
    for i,t in enumerate(T): D.text((w/2,cy+(i-(len(T)-1)/2)*lh),t,font=f,fill='white',anchor='mm')
    return im
if __name__=='__main__':
    T=[0]
    for n in range(1,13): T.append(T[-1]+len(L[n].split())/2.9+.3)
    print('words',sum(len(x.split()) for x in L.values()),'seconds',round(T[-1])); S=Image.new('RGB',(4*560+200,3*1240+250),'#f3efe6'); D=ImageDraw.Draw(S); D.text((40,40),'YOU JUST INVENTED THE ELEVATOR',font=F('Bold',92),fill='#10343a'); D.text((44,160),f'12 frames  ·  about {round(T[-1])} seconds  ·  every shot built in code',font=F('Medium',36),fill='#55727a'); f=F('Medium',25)
    for n in range(1,13):
        im=one(n); im.save(f'lift/Elevator-Frame-{n:02d}.jpg',quality=93); x=40+((n-1)%4)*600; y=250+((n-1)//4)*1240; S.paste(im.resize((560,996),Image.LANCZOS),(x,y)); t=int(T[n-1]); D.text((x,y+1008),f'{n}   {t//60}:{t%60:02d}',font=F('Bold',28),fill='#0f8f88'); ln='';yy=y+1048
        for wd in L[n].split():
            if f.getlength(ln+' '+wd)>555: D.text((x,yy),ln,font=f,fill='#1d2a2e'); yy+=33; ln=wd
            else: ln=(ln+' '+wd).strip()
        D.text((x,yy),ln,font=f,fill='#1d2a2e')
    S.save('lift/Elevator-Storyboard.jpg',quality=92)
