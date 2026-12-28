"""The game display over the pictures, then encode: hud.py <frames dir> <out.mp4> (same grade as ../kit/join.py). hud.py <frames dir> x.jpg <frame> ... draws test stills side by side."""
import sys; from plan import P as PL,LV,dist
A=sys.argv[:]; TEST=A[2].endswith('.jpg'); sys.argv=A[:3]; K=open('../kit/join.py').read(); exec(K[:K.index('def one(i):')])
FN='/home/claude/stories/dodge/font.ttf'; ft=lambda s:ImageFont.truetype(FN,max(4,int(s))); INK=(22,14,26); hx=lambda c:tuple(int(c[i:i+2],16) for i in(1,3,5)); YG=dist(26.95)
back=lambda k:1+2.7*(k-1)**3+1.7*(k-1)**2 # pops in with a little overshoot
def word(d,xy,t,s,c,o=None,a='mm'): f=ft(s); w=int(o or max(5,s*.11)); d.text((xy[0],xy[1]+w*.7),t,font=f,fill=INK,stroke_width=w,stroke_fill=INK,anchor=a); d.text(xy,t,font=f,fill=c,stroke_width=w,stroke_fill=INK,anchor=a)
def arrow(d,x,y,m,s,c): # R right, L left, D down
    q=[(-1,-.36),(.05,-.36),(.05,-.92),(1.05,0),(.05,.92),(.05,.36),(-1,.36)]; q=[(-a,b) for a,b in q] if m=='L' else [(b,a) for a,b in q] if m=='D' else q; pts=[(x+a*s,y+b*s) for a,b in q]; d.line(pts+pts[:2],fill=INK,width=int(s*.36),joint='curve'); [d.ellipse([a-s*.18,b-s*.18,a+s*.18,b+s*.18],fill=INK) for a,b in pts]; d.polygon(pts,fill=c)
def hud(d,t):
    lv=[l for l in LV if l[0]<=t][-1]; u=min(1,(t-lv[0])/.22) if lv[0]>0 else 1; k=max(.05,back(u))
    if lv[2]:
        c=hx(lv[3]); y0=292 if lv[2]!='YOU MADE IT!' else 1440; s=112 if len(lv[2])<11 else 100
        if lv[1]: word(d,(540,y0-96),lv[1],60*k,(255,255,255))
        word(d,(540,y0),lv[2],s*k*(1+.02*math.sin(t*4*math.pi)),c)
        if t<1.1: word(d,(540,y0+92),'OR HE EATS YOU',52,(255,255,255))
    if 26.95<=t<28.2 and t>27.2: word(d,(540,330),'NO, YOU DIDN\'T.',92*back(min(1,(t-27.2)/.2)),(255,74,58))
    if t>=29.1: word(d,(540,1420),'OUT OF 22',74*back(min(1,(t-29.1)/.2)),(255,255,255)); word(d,(540,1510),'COMMENT YOUR SCORE',50*back(min(1,(t-29.1)/.2)),(255,194,51))
    n=sum(t>=p[0] for p in PL); nx=next((p for p in PL if p[0]+.12>t),None)
    if 1.15<t<25.3 and not 13.6<t<14.7:
        word(d,(540,1356),f'DODGE {min(22,n+1)} OF 22',46,(255,255,255)); L,R_=170,910; y=1466; q=min(1,dist(t)/YG); x=L+110+(R_-L-150)*q; d.rounded_rectangle([L-6,y-14,R_+6,y+14],14,fill=INK); d.rounded_rectangle([L,y-8,R_,y+8],8,fill=(92,80,96)); d.rounded_rectangle([L,y-8,x,y+8],8,fill=hx(lv[3])) # the race: you, him, the gate
        d.ellipse([x-26,y-26,x+26,y+26],fill=INK); d.ellipse([x-18,y-18,x+18,y+18],fill=(255,255,255)); f=ft(26); word(d,(x,y-44),'YOU',26,(255,255,255)); g=x-(92+14*math.sin(t*3))*(1 if t<20.9 else .72); r=30; [d.polygon([(g+s_*12,y-r+8),(g+s_*36,y-r-26),(g+s_*28,y-r+18)],fill=INK) for s_ in(-1,1)]; d.ellipse([g-r-5,y-r-5,g+r+5,y+r+5],fill=INK); d.ellipse([g-r,y-r,g+r,y+r],fill=(196,44,24)); [d.polygon([(g+s_*4,y-1),(g+s_*21,y-13),(g+s_*20,y+3)],fill=(255,214,120)) for s_ in(-1,1)]; d.polygon([(g-17,y+9),(g+17,y+9),(g,y+23)],fill=INK); [d.rectangle([R_-4+12*a,y-46+12*b,R_+8+12*a,y-34+12*b],fill=(255,255,255) if (a+b)%2 else INK) for a in range(3) for b in range(3)]; d.line([(R_-5,y-47),(R_-5,y+12)],fill=INK,width=6)
        if nx and (nx[3] or (nx[4] and t>nx[0]-.62)) and t>nx[0]-(1.12 if nx[0]<7.5 else .8): # the call, with its arrow
            T,m=nx[:2]; a0=T-(1.12 if T<7.5 else .8 if nx[3] else .62); u=back(min(1,(t-a0)/.14)); c=hx(lv[3]); j=14*math.sin((t-a0)*18); X,Y=dict(R=(800+j,1010),L=(280+j,1010),D=(540,1000+j))[m]; arrow(d,X,Y,m,98*u,c); word(d,(X if m!='D' else 540,Y+(150 if m!='D' else 168)),{'R':'RIGHT!','L':'LEFT!','D':'DUCK!'}[m],78*u,(255,255,255))
def one(i):
    c=cv2.imread(f'{D}/{i:04d}.jpg'); assert c is not None,i
    if c.shape[1]!=W: c=cv2.resize(c,(W,H),interpolation=cv2.INTER_LANCZOS4)
    q=cv2.resize(c,(W//4,H//4),interpolation=cv2.INTER_AREA); g=cv2.resize(cv2.GaussianBlur(cv2.subtract(q,(205,205,205,0)),(0,0),9),(W,H)).astype(np.float32); s=cv2.GaussianBlur(c,(0,0),1.4); o=cv2.addWeighted(c,1.35,s,-.35,0).astype(np.float32)/255; o=o*.86+.14*o*o*(3-2*o); o=(o*255+g*.35)*VG; t=i/30
    if 28.2<=t<28.3: o=o*0 # the bite
    im=Image.fromarray(cv2.cvtColor(np.clip(o+GR[i%4],0,255).astype(np.uint8),cv2.COLOR_BGR2RGB)); hud(ImageDraw.Draw(im),t); return np.asarray(im).tobytes()
import math
if TEST: cv2.imwrite(A[2],np.hstack([cv2.resize(cv2.cvtColor(np.frombuffer(one(int(k)),np.uint8).reshape(H,W,3),cv2.COLOR_RGB2BGR),(360,640),interpolation=cv2.INTER_AREA) for k in A[3:]])); sys.exit()
exec(K[K.index('p=subprocess.Popen'):])
