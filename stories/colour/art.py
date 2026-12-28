"""Drawn pictures: the track on paper, the eraser's face and sleeve, race numbers (python3 art.py -> art/)."""
import os,math,random; from PIL import Image,ImageDraw,ImageFont,ImageFilter; import numpy as np,cv2
os.makedirs('art',exist_ok=True); R=random.Random(4); F=lambda s:ImageFont.truetype('font.ttf',s); INK=(28,22,30)
# paper with a track drawn in felt pen: 16 units wide, 48 long, 128 dots a unit, repeats along the road
S=128; W,H=16*S,48*S; rg=np.random.default_rng(2); a=np.full((H,W,3),250.,np.float32); a+=rg.normal(0,2.2,(H,W,1)); im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
for i in range(0,H,S): d.line([(0,i),(W,i)],fill=(188,214,238),width=4)
for i in range(0,W,S): d.line([(i,0),(i,H)],fill=(188,214,238),width=4)
x0,x1=4.4*S,11.6*S; lay=Image.new('L',(W,H),0); l=ImageDraw.Draw(lay); l.rectangle([x0,0,x1,H],fill=235)
for y in range(-900,H,17): q=R.uniform(-9,9); l.line([(x0-6+q,y+R.uniform(-5,5)),(x1+6+q,y+260+R.uniform(-5,5))],fill=R.choice((222,255,205,240)),width=13) # pen strokes show
im.paste(Image.new('RGB',(W,H),(58,60,72)),(0,0),lay); d=ImageDraw.Draw(im)
for i,y in enumerate(range(0,H,S)): # kerbs in crayon
    for x in(x0,x1): d.rectangle([x-24,y,x+24,y+S],fill=(226,44,52) if i%2 else (252,250,246))
for x in(x0-26,x0+26,x1-26,x1+26): d.line([(x+4*math.sin(y/61.),y) for y in range(0,H+20,20)],fill=INK,width=9)
for y in range(0,H,3*S//2):
    for k in(-1,1): d.rounded_rectangle([W/2+k*1.2*S-11,y,W/2+k*1.2*S+11,y+.8*S],8,fill=(250,248,240))
im.save('art/track.jpg',quality=93)
# the face: drawn on the rubber with a black pen, never cute
W,H=1400,1000; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
def blob(p,w,c): d.line(p,fill=c,width=w,joint='curve'); [d.ellipse([x-w/2,y-w/2,x+w/2,y+w/2],fill=c) for x,y in p]
for s in(-1,1):
    X=lambda x:W/2+s*x; q=[(X(95),365),(X(520),190),(X(560),330),(X(430),455),(X(190),450)]; d.polygon(q,fill=(255,250,232)); blob(q+q[:1],30,INK); blob([(X(45),330),(X(590),95)],64,INK); blob([(X(60),180),(X(110),260)],18,INK)
im.save('art/eyes.png'); im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
m=[(150,640),(330,585),(700,560),(1070,585),(1250,640),(1140,850),(920,925),(700,940),(480,925),(260,850)]; d.polygon(m,fill=(60,10,22)); up=[(190+i*102,628-62*math.sin((i+.5)/10*math.pi)+10) for i in range(11)]; 
for i in range(10): (a0,b0),(a1,b1)=up[i],up[i+1]; t=[(a0,b0),(a1,b1),((a0+a1)/2,(b0+b1)/2+118-26*(i%2))]; d.polygon(t,fill=(255,250,232)); blob(t+t[:1],12,INK)
for i in range(8): a0=290+i*103; b=895+34*math.sin((i+.5)/8*math.pi); t=[(a0,b-4),(a0+103,b-4),(a0+51,b-96+20*(i%2))]; d.polygon(t,fill=(255,250,232)); blob(t+t[:1],12,INK)
blob(m+m[:1],32,INK); im.save('art/mouth.png'); im=Image.new('RGBA',(200,200),(0,0,0,0)); d=ImageDraw.Draw(im); d.ellipse([4,4,196,196],fill=(214,24,30)); d.ellipse([64,36,136,164],fill=INK); im.save('art/pupil.png')
# cardboard sleeve
W,H=1600,900; im=Image.new('RGB',(W,H),(22,34,92)); d=ImageDraw.Draw(im); d.rectangle([0,0,W,120],fill=(250,248,240)); d.rectangle([0,120,W,190],fill=(20,20,26)); d.rectangle([0,H-150,W,H],fill=(250,248,240)); d.rectangle([0,H-215,W,H-150],fill=(20,20,26)); f=F(300); d.text((W/2,H/2+4),'ERASER',font=f,fill=(250,248,240),anchor='mm'); n=rg.normal(0,5,(H,W,1)); Image.fromarray(np.clip(np.asarray(im)+n,0,255).astype(np.uint8)).save('art/sleeve.jpg',quality=93)
# what the eraser leaves behind: bare paper with a ghost of the track and rubbed streaks
W,H=1024,4096; rg=np.random.default_rng(8); al=np.full((H,W),238.,np.float32); st=cv2.GaussianBlur(rg.normal(0,1,(H//8,W)).astype(np.float32),(0,0),1.2); st=cv2.resize(st,(W,H)); st=cv2.GaussianBlur(st,(0,0),sigmaX=1.6,sigmaY=30); al-=np.clip(st/st.std()*26,0,95); xs=np.arange(W); e=np.minimum(xs,W-1-xs)[None]+cv2.GaussianBlur(rg.normal(0,1,(H,1)).astype(np.float32),(0,0),14)*160; al*=np.clip((e-14)/26,0,1); im=np.dstack([np.full((H,W),240),np.full((H,W),236),np.full((H,W),238),al]).astype(np.uint8); Image.fromarray(im,'RGBA').save('art/blank.png')
# the sticky note with the rule
im=Image.new('RGB',(1000,560),(255,226,84)); d=ImageDraw.Draw(im); n=rg.normal(0,3,(560,1000,1)); d.rectangle([0,0,1000,44],fill=(247,214,66))
for t,y,s,c in(('1. FOLLOW',150,150,INK),('2. COMMENT',302,132,INK),('YOUR COLOR',446,124,(206,18,30))): d.text((500,y),t,font=F(s),fill=c,anchor='mm')
im=Image.fromarray(np.clip(np.asarray(im)+n,0,255).astype(np.uint8)); im.save('art/note.jpg',quality=94)
