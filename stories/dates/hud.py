"""The LEFT counter and the 3-2-1 (python3 hud.py f g [step])."""
import json,sys,os,cv2,numpy as np; from PIL import Image,ImageDraw,ImageFont
A,B=sys.argv[1:3]; os.makedirs(B,exist_ok=True); TL=json.load(open('tl.json')); PL=json.load(open('plan.json')); L=PL['left']; Z={x['id']:x['start']/30 for x in TL}; E={x['id']:(x['start']+x['frames'])/30 for x in TL}; Q={x['id']:x['cue'] for x in TL}
W=[(Z['punch']+Q['punch'][0],E['punch']-.3,366,L['punch']),(Z['coffee']+Q['coffee'][0]+.3,Z['coffee']+Q['coffee'][2]+1.,L['punch'],L['coffee']),(Z['scissors']+Q['scissors'][0],Z['scissors']+Q['scissors'][1]+.05,L['coffee'],L['scissors']),(Z['fan']+Q['fan'][0],Z['fan']+Q['fan'][0]+.9,L['scissors'],L['fan']),(Z['leap']+.2,Z['leap']+Q['leap'][0]+.85,L['fan'],12),(Z['twelve']+Q['twelve'][0],Z['twelve']+Q['twelve'][0]+.05,12,3),(Z['stapler']+Q['stapler'][0],Z['stapler']+Q['stapler'][0]+.03,3,2),(Z['trips']+Q['trips'][1]+.45,Z['trips']+Q['trips'][1]+.48,2,1)]
def left(t):
    n=366
    for a,b,x,y in W:
        if t>=a: n=round(x+(y-x)*min(1,(t-a)/(b-a)))
    return n
assert left(0)==366 and left(99)==1 and all(left(i/30)>=left((i+1)/30) for i in range(3000))
F=lambda s:ImageFont.truetype('font.ttf',max(6,int(s)))
def put(im,w,h,cx,cy,draw):
    x,y=int(cx-w/2),int(cy-h/2); x0,y0,x1,y1=max(0,x),max(0,y),min(im.shape[1],x+w),min(im.shape[0],y+h); p=Image.fromarray(cv2.cvtColor(im[y0:y1,x0:x1],cv2.COLOR_BGR2RGB)); d=ImageDraw.Draw(p); draw(d,cx-x0,cy-y0); im[y0:y1,x0:x1]=cv2.cvtColor(np.asarray(p),cv2.COLOR_RGB2BGR)
for f in sorted(os.listdir(A))[::int(sys.argv[3]) if len(sys.argv)>3 else 1]:
    im=cv2.imread(f'{A}/{f}'); s=im.shape[1]/1080; i=int(f[:4]); t=i/30
    if Z['punch']<=t<E['wins'] or t<E['hook']:
        n=left(t); hot=n!=left(t-.12); k=1.12 if hot else 1.
        def dr(d,cx,cy): w=(330 if n>99 else 290)*s*k; h=104*s*k; d.rounded_rectangle([cx-w/2,cy-h/2,cx+w/2,cy+h/2],h/2,fill=(214,24,30),outline=(255,255,255),width=max(1,int(6*s))); d.text((cx,cy-2*s),f'{n} LEFT',font=F(66*s*k),fill=(255,255,255),anchor='mm')
        put(im,int(460*s),int(150*s),540*s,212*s,dr)
    if Z['wall']<=t<E['wall']:
        for q,x in zip(Q['wall'],('3','2','1','RUN!')):
            u=t-q
            if 0<=u<(.62 if x!='RUN!' else .85): z=(1.5-.5*min(1,u/.12))*(430 if x!='RUN!' else 300)*s; put(im,int(1080*s),int(900*s),540*s,960*s,lambda d,cx,cy:d.text((cx,cy),x,font=F(z),fill=(255,255,255) if x!='RUN!' else (255,226,60),anchor='mm',stroke_width=int(22*s),stroke_fill=(24,16,24)))
    cv2.imwrite(f'{B}/{f}',im,[1,95])
