"""Every face: <who>_<mood>_<0 closed|1 open|2 wide>.png  (flat drawings laid on the heads)"""
import cairocffi as c, os, math
S=640; K=S/1024; os.makedirs('f',exist_ok=True); INK=(.10,.06,.06,1); M=(.36,.13,.12,1)
def cur(x,p): x.new_path(); x.move_to(*p[0]); [x.curve_to(*p[i],*p[i+1],*p[i+2]) for i in range(1,len(p),3)]
def line(x,p,w,col): x.set_line_cap(1);x.set_line_join(1);x.set_line_width(w);cur(x,p);x.set_source_rgba(*col);x.stroke()
def soft(x,cx,cy,r,col,a,sy=1):
    x.save();x.translate(cx,cy);x.scale(1,sy);g=c.RadialGradient(0,0,0,0,0,r);g.add_color_stop_rgba(0,*col,a);g.add_color_stop_rgba(1,*col,0);x.set_source(g);x.arc(0,0,r,0,7);x.fill();x.restore()
def ell(x,cx,cy,rx,ry,col): x.save();x.translate(cx,cy);x.scale(rx,ry);x.arc(0,0,1,0,7);x.restore();x.set_source_rgba(*col);x.fill()
def eye(x,cx,cy,sg,W,H,iris,girl,kind,look,lidw):
    if kind in('blink','happy'):
        k=-1 if kind=='happy' else 1; line(x,[(cx-W,cy+18),(cx-W*.4,cy+18+k*48),(cx+W*.4,cy+18+k*48),(cx+W,cy+18)],16,INK)
        if girl: line(x,[(cx+sg*W,cy+18),(cx+sg*(W+14),cy+12),(cx+sg*(W+24),cy+2),(cx+sg*(W+32),cy-12)],11,INK)
        return
    f=lambda a,b:(cx+sg*a*W,cy+b*H); P=[f(-1,.25),f(-.75,-.75),f(-.2,-1.12),f(.35,-1.02),f(.75,-.95),f(1.0,-.45),f(1.05,-.1),f(.95,.55),f(.5,.95),f(0,.95),f(-.5,.95),f(-.85,.7),f(-1,.25)]
    soft(x,cx,cy-8,W*1.5,(.45,.2,.15),.2); cur(x,P);x.close_path();x.set_source_rgba(.97,.95,.93,1);x.fill_preserve();x.save();x.clip()
    ix,iy=cx+look[0]*W*.4,cy+look[1]*H*.3+2; rx,ry=W*.58,max(H*.88,58); ell(x,ix,iy,rx,ry,tuple(v*.22 for v in iris)+(1,))
    g=c.LinearGradient(0,iy-ry,0,iy+ry);g.add_color_stop_rgba(0,*[v*.28 for v in iris],1);g.add_color_stop_rgba(.55,*iris,1);g.add_color_stop_rgba(1,*[min(1,v*1.6) for v in iris],1);x.save();x.translate(ix,iy);x.scale(rx*.86,ry*.88);x.arc(0,0,1,0,7);x.restore();x.set_source(g);x.fill()
    ell(x,ix,iy-4,rx*.36,ry*.42,(.03,.02,.04,1)); ell(x,ix-rx*.34,iy-ry*.38,rx*.25,ry*.21,(1,1,1,1)); ell(x,ix+rx*.34,iy+ry*.4,rx*.12,ry*.11,(1,1,1,.85))
    if kind=='glow': soft(x,ix,iy,rx*1.3,(.8,.5,1),.85); ell(x,ix,iy,rx*.3,ry*.34,(1,.95,1,1))
    g=c.LinearGradient(0,cy-H*1.1,0,cy-H*.2);g.add_color_stop_rgba(0,.2,.1,.14,.6);g.add_color_stop_rgba(1,.2,.1,.14,0);x.rectangle(cx-W*1.2,cy-H*1.2,W*2.4,H*1.1);x.set_source(g);x.fill();x.restore()
    line(x,P[:7],lidw,INK); line(x,[f(-.35,.98),f(0,1.08),f(.4,1.02),f(.8,.7)],5,(.35,.18,.16,.8)); line(x,[f(-.6,-1.12),f(-.2,-1.45),f(.45,-1.4),f(.85,-1.0)],4,(.5,.28,.2,.55))
    if girl:
        for a,b in((.98,-.35),(.86,-.68)): line(x,[f(a,b),f(a+.14,b-.04),f(a+.26,b-.14),f(a+.4,b-.34)],10,INK)
def mouth(x,kind,n,girl,col=(.3,.07,.09,1)):
    x.save();x.translate(512,768);x.scale(1.45,1.45);x.translate(-512,-768)
    if n:
        w,h=((44,28),(60,50))[n-1]; y=752
        if kind in('sad','cry','fear'): w*=.8; h*=.85; cur(x,[(512-w,y+h*.8),(512-w*.6,y-4),(512+w*.6,y-4),(512+w,y+h*.8),(512+w*.5,y+h*1.15),(512-w*.5,y+h*1.15),(512-w,y+h*.8)])
        elif kind=='o': cur(x,[(512-w*.55,y+h*.6),(512-w*.55,y-6),(512+w*.55,y-6),(512+w*.55,y+h*.6),(512+w*.55,y+h*1.3),(512-w*.55,y+h*1.3),(512-w*.55,y+h*.6)])
        else: cur(x,[(512-w,y),(512-w*.4,y+8),(512+w*.4,y+8),(512+w,y),(512+w*.8,y+h*1.4),(512-w*.8,y+h*1.4),(512-w,y)])
        x.close_path();x.set_source_rgba(*col);x.fill_preserve();x.save();x.clip();ell(x,512,y+h*1.1,w*.6,h*.42,(.8,.38,.38,1));x.rectangle(512-w,y-6,2*w,h*.28+6);x.set_source_rgba(.98,.96,.94,1);x.fill();x.restore()
    elif kind=='grit': x.rectangle(462,748,100,32);x.set_source_rgba(.97,.95,.92,1);x.fill_preserve();x.set_line_width(8);x.set_source_rgba(*M);x.stroke();line(x,[(462,764),(490,764),(530,764),(562,764)],5,M)
    elif kind=='o': ell(x,512,772,20,26,col)
    else: line(x,{'smile':[(462,758),(488,786),(536,786),(562,758)],'smirk':[(466,770),(500,786),(545,780),(568,752)],'sad':[(472,780),(494,760),(530,760),(552,780)],'cry':[(470,782),(490,758),(534,762),(554,784)],'fear':[(474,776),(496,764),(528,772),(552,764)]}.get(kind,[(474,770),(498,776),(528,776),(552,768)]),9,M)
    x.restore()
WHO={ # girl, iris, brow colour, eye size, eye y, brow width, extras
 'rk':(0,(.18,.46,.34),(.36,.15,.07),(104,98),575,14,'freck'),'rt':(0,(.18,.46,.34),(.32,.13,.06),(96,84),565,15,''),'ra':(0,(.18,.46,.34),(.30,.12,.06),(90,72),552,17,'scar'),'rf':(0,(.18,.42,.32),(.28,.11,.05),(88,66),548,19,'scar stub bags'),
 'wk':(1,(.42,.30,.72),(.58,.40,.2),(112,108),575,9,''),'wt':(1,(.42,.30,.70),(.55,.38,.2),(106,96),568,9,''),'wa':(1,(.42,.30,.70),(.50,.34,.18),(102,88),558,9,'lips'),
 'king':(0,(.30,.40,.52),(.86,.84,.8),(80,54),540,30,'bags wrink'),'t1':(0,(.35,.24,.14),(.2,.12,.08),(80,64),548,24,'stub'),'t2':(0,(.42,.40,.25),(.35,.3,.25),(88,76),552,12,'bags'),'gr':(0,(.40,.26,.12),(.12,.09,.08),(74,52),536,30,'stub bags wrink'),'tm':(0,(.50,.60,.58),(.52,.47,.40),(94,82),558,12,'freck'),'sa':(1,(.86,.46,.12),(.10,.07,.07),(98,72),552,12,'lips'),
 'fo':(0,(.35,.25,.16),(.25,.16,.1),(84,76),556,15,''),'fg':(1,(.30,.42,.5),(.35,.2,.12),(94,86),560,9,'')}
MOOD={ # eye, height, look, brow tilt, brow lift, mouth
 'grit':('n',.66,(.2,0),30,20,'grit'),'focus':('n',.70,(.2,0),24,18,'line'),'see':('w',1.2,(.9,0),-12,-14,'o'),'talk':('n',1,(.7,0),8,0,'smirk'),'talkL':('n',1,(-.8,.1),4,-6,'smile'),'proud':('n',.92,(.8,-.1),12,-2,'smirk'),'shock':('w',1.25,(0,.1),-18,-22,'o'),'hurt':('blink',1,(0,0),-22,6,'grit'),'shy':('n',1,(.9,-.5),-20,-4,'smirk'),
 'love':('w',1.18,(.6,-.1),-10,-14,'smile'),'smile':('n',1,(-.7,.1),-4,-4,'smile'),'smileR':('n',1,(.7,.1),-4,-4,'smile'),'tease':('n',.85,(-.8,.15),8,-2,'smirk'),'laugh':('happy',1,(0,0),-6,-8,'smile'),'soft':('n',.92,(-.6,.35),-10,-4,'smile'),'sad':('n',.88,(.5,.3),-26,-4,'sad'),'sadL':('n',.88,(-.5,.3),-26,-4,'sad'),'cry':('n',.86,(-.7,.05),-30,-8,'cry'),'cryd':('n',.7,(-.2,.8),-30,-2,'cry'),
 'stern':('n',.72,(0,.5),10,6,'line'),'grand':('n',1,(0,.4),2,-10,'smile'),'whisper':('w',1.1,(-.8,0),-20,-12,'fear'),'drunk':('n',.62,(.3,-.1),14,2,'smirk'),'sober':('w',1.12,(0,0),-6,-4,'line'),'dark':('n',.62,(0,0),32,22,'line'),'glow':('glow',.72,(0,0),34,22,'line'),'cheer':('happy',1,(0,0),-8,-12,'smile'),'awe':('w',1.1,(-.6,.3),-14,-10,'smile'),'down':('n',.55,(0,.9),-20,4,'sad'),'grin':('n',.8,(-.5,0),12,0,'smirk')}
USE={'gr':'grit laugh grin stern shock hurt','tm':'talk talkL smile smileR grin tease laugh soft dark focus line','sa':'tease grin grit laugh shock whisper sad dark hurt','rk':'grit focus see talk proud shock hurt shy love blink','rt':'grit focus smile proud','ra':'grit focus smileR talk proud sad down shy love dark glow shock hurt sober','rf':'drunk grit laugh sober dark glow shock hurt focus sad proud talk down','wk':'talkL smile tease laugh soft shock love','wt':'soft smile laugh awe','wa':'awe soft sad sadL cry cryd shock','king':'grand stern','t1':'laugh drunk grin','t2':'whisper','fo':'cheer laugh see smileR','fg':'cheer laugh see smileR'}
def face(who,mood,n):
    girl,iris,brow,(W,H),ey,bw,ex=WHO[who]; kind,h,look,bt,by,mo=MOOD.get(mood,('blink',1,(0,0),0,0,'smile')); s=c.ImageSurface(c.FORMAT_ARGB32,S,S);x=c.Context(s);x.scale(K,K)
    if 'stub' in ex: soft(x,512,820,420,(.2,.11,.08),.42,.6)
    for sg in(-1,1):
        cx=512+sg*(200 if W>100 else 205); soft(x,cx+sg*30,ey+140,105,(1,.36,.36),.24 if girl else .14)
        if 'bags' in ex: line(x,[(cx-W*.7,ey+H+18),(cx-W*.2,ey+H+36),(cx+W*.3,ey+H+34),(cx+W*.7,ey+H+14)],7,(.5,.26,.24,.55)); soft(x,cx,ey+H,W,(.5,.2,.28),.22,.6)
        eye(x,cx,ey,sg,W,H*h,iris,girl,kind if kind in('blink','happy','glow') else '',look,20 if girl else 17)
        b=ey-H-68+by; line(x,[(cx-sg*85,b+bt*.9+6),(cx-sg*30,b-14+bt*.35),(cx+sg*40,b-20-bt*.4),(cx+sg*98,b+4-bt*.8)],bw*1.5,brow+(1,))
        if mood in('cry','cryd'): soft(x,cx,ey+H*.8,60,(.8,.9,1),.5,.4); line(x,[(cx+sg*20,ey+H*.8),(cx+sg*30,ey+H+40),(cx+sg*24,ey+H+100),(cx+sg*30,ey+H+190)],15,(.82,.92,1,.85)); ell(x,cx+sg*30,ey+H+196,13,17,(.9,.96,1,.95))
        if 'freck' in ex: [ell(x,cx+sg*d,ey+130+e,7,6,(.6,.3,.18,.6)) for d,e in((-10,0),(22,18),(44,-4))]
        if 'wrink' in ex: line(x,[(cx-W*.8,b-52),(cx-W*.2,b-66),(cx+W*.3,b-64),(cx+W*.8,b-50)],5,(.5,.3,.22,.5))
    soft(x,512,ey+118,30,(.75,.25,.2) if who in('rf','t1') else (.7,.32,.22),.4 if who in('rf','t1') else .22)
    if 'scar' in ex: line(x,[(700,ey-130),(712,ey-70),(722,ey+80),(738,ey+140)],7,(.98,.80,.70,.9))
    mouth(x,mo,n,girl); s.write_to_png(f'f/{who}_{mood}_{n}.png')
if __name__=='__main__':
    n=0
    for w,ms in USE.items():
        for m in (ms+' blink').split():
            for k in range(3): face(w,m,k); n+=1
    print(n)
