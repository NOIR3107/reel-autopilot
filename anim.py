"""One continuous shot. python anim.py W H SPP frame_list(comma) or A B"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from scene import *
import scene
FPS=30;N=1134;WC=(.0,0,.66)
C=dict(fan=('#3FA9FF','#8FD0FF'),pipe=('#23D3A6','#9BF0D6'),bulb=('#FFB020','#FFD98A'),heater=('#FF4E16','#FFB08A'),night=('#5A62FF','#B9BEFF'),brand=('#4A55FF','#AEB4FF'),call=('#FF3FA4','#FFB3DA'),lead=('#A6E22E','#DDF7A0'),rev=('#18C4EE','#A5EAFA'),soft=('#8A4DFF','#CDB8FF'))
SEQ=[(0,'fan'),(2.4,'pipe'),(4.2,'bulb'),(6,'heater'),(12,'night'),(15.6,'call'),(19.2,'lead'),(22.2,'rev'),(25.2,'soft'),(28.2,'brand')]
# t, camera xyz, look-at xyz, f-stop : x only ever falls (right to left) until the final dive
K=[(-1,2.02,-4.22,.86,-.03,-.10,.70,4),(0,1.90,-4.27,.86,-.03,-.10,.70,4),(3,1.58,-4.43,.85,-.02,-.10,.70,4),(6,1.25,-4.50,.84,.02,-.10,.69,4),(7.5,1.04,-4.10,.78,.12,-.22,.60,3),(9.3,.70,-1.98,.46,.385,-.64,.318,1.25),(11.5,.52,-1.90,.45,.385,-.64,.318,1.25),
 (13.1,.36,-4.08,.64,.0,-.10,.63,5),(15.6,.12,-4.18,.65,.0,-.10,.63,5),(18.2,-.20,-4.12,.65,.0,-.10,.62,5),(20.2,-.44,-2.40,.49,.10,-.64,.325,1.9),(21.75,-.60,-2.36,.49,.10,-.64,.325,1.9),(23.3,-.86,-4.00,.64,.0,-.10,.62,5),(25.4,-1.12,-4.02,.80,.0,-.10,.61,5),(27.2,-1.34,-3.98,1.14,.0,-.10,.59,5),
 (29.4,-1.62,-4.12,.90,-.02,-.05,.66,5),(30.9,-1.76,-3.98,.82,-.02,.0,.66,5),(32.7,0,-1.12,.665,0,0,.665,5),(34.5,0,-1.06,.665,0,0,.665,5),(39,0,-1.0,.665,0,0,.665,5)]
_tt=np.arange(-1,39.001,1/120);_P=np.stack([gaussian_filter1d(PchipInterpolator([k[0] for k in K],[(k[i] if i<7 else math.log(k[7])) for k in K])(_tt),30,mode='nearest') for i in range(1,8)],1)
def cam_at(t):
    return _P[min(len(_tt)-1,max(0,int(round((t+1)*120))))]
PX=PchipInterpolator([-1,12,15.6,20,21.9,24.5,28,31,39],[.38,.38,.34,.245,.24,.20,.13,.11,.11])
cl=lambda x,a=0.,b=1.:min(b,max(a,x))
sm=lambda x:(lambda k:k*k*(3-2*k))(cl(x))
def back(x,c=1.5):x=cl(x);return 1+(c+1)*(x-1)**3+c*(x-1)**2
def outc(x):return 1-(1-cl(x))**3
def ucol(t,j):
    i=max(k for k,(a,_) in enumerate(SEQ) if t>=a-.3 or k==0);k=sm((t-SEQ[i][0]+.3)/.7);p=np.array(lin(C[SEQ[max(0,i-1)][1]][j])[:3]);q=np.array(lin(C[SEQ[i][1]][j])[:3]);return p+(q-p)*k
def night(t):return sm((t-11.7)/.7)*(1-sm((t-15.3)/.7))
def upiece(m,parent,flip):
    p=[(32,92),(68,92),(68,188),(136,188),(136,92),(172,92),(172,224),(32,224)];k=.185/192;d=.017;n=8
    q=[((x-128)*k,(128-y)*k) for x,y in p]
    if flip:q=[(-x,-z) for x,z in q]
    v=[(x,-d,z) for x,z in q]+[(x,d,z) for x,z in q];f=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    o=mesh('lg',v,f,m,parent);b=o.modifiers.new('b','BEVEL');b.width=.0022;b.segments=3;b.limit_method='ANGLE';return o
def build():
    G={};rim,soft=C['fan'];reset();MOV.clear();mats();random.seed(4)
    wall=mat('wall','#343744',0,.62,bump=.3,bscale=14);groove=mat('gr','#07080c',0,.8);trim=mat('trim','#2b2c36',.9,.3)
    # wall: large panels, opening for the window on the left
    pw,ph=.62,.62;WX0,WX1,WZ0,WZ1=-2.62,-1.0,-.02,1.86
    box((1.55,1.0,1.2),(5.1,.06,4),groove);box((-3.77,1.0,1.2),(2.3,.06,4),groove);box((-1.9,1.0,2.6),(1.8,.06,1.4),groove);box((-1.9,1.0,-.55),(1.8,.06,1.0),groove)
    for a in range(-6,7):
        for b in range(-1,5):
            x=a*pw;z=b*ph+.22
            if WX0-.2<x<WX1+.2 and WZ0-.25<z<WZ1+.2:continue
            box((x,.955,z),(pw-.012,.04,ph-.012),wall,.004)
    for x in(WX0,(WX0+WX1)/2,WX1):box((x,.93,.92),(.035,.09,1.94),trim,.004)
    for z in(WZ0,1.2,WZ1):box(((WX0+WX1)/2,.93,z),(1.62,.09,.035),trim,.004)
    # outside: sleeping street, one house lit
    hs=[mat(f'h{k}',c,0,.9,emit=c,es=.5) for k,c in enumerate(('#3a4478','#46508a','#323b6b'))];roof=mat('roof','#1c2148',0,.9,emit='#1c2148',es=.5);wl=mat('wl','#000000',emit='#FFB868',es=3);wd=mat('wd','#0b0f22',0,.2)
    sky=bpy.data.objects.new('x',None)
    v=[(-60,40,-6),(30,40,-6),(30,40,26),(-60,40,26)];o=mesh('sky',v,[(0,1,2,3)],None);m=mat('sky','#000000');nt=m.node_tree
    g=nt.nodes.new('ShaderNodeTexCoord');q=nt.nodes.new('ShaderNodeSeparateXYZ');c=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(g.outputs['Generated'],q.inputs[0]);nt.links.new(q.outputs['Z'],c.inputs[0]);nt.links.new(c.outputs[0],nt.nodes['Principled BSDF'].inputs['Emission Color'])
    c.color_ramp.elements[0].position=.2;c.color_ramp.elements[0].color=lin('#7A6FD0');c.color_ramp.elements[1].position=.62;c.color_ramp.elements[1].color=lin('#171C55');nt.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.9;o.data.materials.append(m)
    box((-10,18,-.4),(70,40,.1),mat('gnd','#141833',0,.95))
    def house(x,y,w,h,lit,k):
        box((x,y,-.35+h/2),(w,2.4,h),hs[k%3]);z=-.35+h
        mesh('rf',[(x-w/2-.2,y-1.4,z),(x+w/2+.2,y-1.4,z),(x,y-1.4,z+w*.42),(x-w/2-.2,y+1.4,z),(x+w/2+.2,y+1.4,z),(x,y+1.4,z+w*.42)],[(0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2),(0,3,4,1)],roof)
        for q in(-w*.24,w*.24):
            for zz in((h*.34,h*.72) if h>1.45 else (h*.5,)):box((x+q,y-1.22,-.35+zz),(w*.2,.05,h*.2),wl if lit else wd)
    for k in range(7):house(-19.9+k*2.9,11,2.3,1.5+.2*(k%2),k==3,k)
    for k in range(9):house(-29+k*3.4,17,2.8,2.3,False,k+1)
    # square arch behind the monitor (the 'n' of the logo), back-lit
    halo=mat('halo','#000000',emit=rim,es=19)
    box((0,.78,.86),(1.30,.03,1.84),mat('arch','#34363f',.5,.42,bump=.06,bscale=30),.004);[box((sx*.632,.845,.86),(.02,.05,1.80),halo) for sx in(-1,1)];box((0,.845,1.762),(1.28,.05,.02),halo)
    for sx in(-1,1):box((sx*.655,.775,.86),(.012,.05,1.85),M['brass'],.002)
    box((0,.775,1.785),(1.322,.05,.012),M['brass'],.002)
    # desk: black lacquer
    desk=mat('desk','#07080d',0,.16,coat=1,bump=.03,bscale=5);box((0,-1.2,-.05),(7,4.2,.1),desk,.01)
    # monitor
    sc=mat('body','#0c0d13',.7,.3);satin=mat('satin','#A7ABBA',1,.24)
    slab(1.19,.678,.014,.024,sc,loc=WC);SD=screen(1.172,.659,.006,D+'scr/d_fan.png',loc=(WC[0],-.0135,WC[2]),es=.95)
    box((0,.04,.17),(.07,.02,.34),satin,.006);box((0,.05,.008),(.36,.2,.016),satin,.006);box((0,.03,.62),(.16,.03,.16),sc,.008)
    # phone on a stand
    px,py,yaw=.38,-.64,0;P=empty((px,py,0),(0,0,R(yaw)));cyl(.085,.014,satin,P,(0,.03,0));tube(path([(0,.05,.01),(0,.075,.12),(0,.03,.2)],.03),.007,satin,P)
    H=empty((0,0,.030),(R(-7),0,0));H.parent=P;box((0,.0,.0),(.1,.045,.012),satin,.004,H)
    slab(.212,.436,.034,.017,sc,H,(0,0,.226),.005);ring_=rrect(.2125,.4365,.0342)
    tube([(x,0,z+.226) for x,z in ring_],.0032,satin,H,True);SP=screen(.199,.4185,.028,D+'scr/p_fan.png',H,(0,-.0088,.226),es=1.0)
    # dressing: blueprint tube holder, clipboards, brass level, mug
    paper=mat('paper','#E9E5DA',0,.8);can=mat('can','#1a1c26',.3,.45);cyl(.085,.24,can,None,(-.80,.42,0),e=.008)
    for k,(dx,dy,rx,ry,l) in enumerate(((.02,.01,4,7,.46),(-.03,.02,-5,-6,.54),(.0,-.03,7,-2,.40),(.035,-.02,3,12,.50))):
        cyl(.02,l,paper,None,(-.80+dx,.42+dy,.02),(R(rx),R(ry),0),e=.002)
    for k,c in enumerate(('#20243c','#2B3BE5','#d9d5ca')):box((.86,.10,.014+k*.026),(.34,.24,.022),mat(f'b{k}',c,0,.5),.003,rot=(0,0,R(-6+7*k)))
    box((.86,.08,.095),(.26,.032,.036),M['brass'],.003,rot=(0,0,R(9)));
    # linear lamp
    lampm=mat('lamp','#000000',emit='#FFD9A6',es=3.2);L=empty((.46,.38,1.93),(0,R(-14),R(12)));o=cyl(.017,.86,lampm,L,(-.43,0,0),(0,R(90),0),e=.01);o=box((0,0,.022),(.9,.03,.02),M['brass'],.004,L)
    for x in(-.3,.3):tube([(x,0,.03),(x-.02,0,1.4)],.0022,M['dark'],L)
    # props: object, birth, death, position, yaw, scale
    G['props']=[]
    def add(k,a,b,x,y,yaw,s):
        e=empty((x,y,0));PROPS[k](e);kids=[];st=[e]
        while st:c=st.pop();kids.append(c);st+=list(c.children)
        G['props'].append((k,e,kids,a,b,yaw,s))
    add('fan',-9,2.4,-.20,-.66,8,1.08);add('pipe',2.4,4.2,-.22,-.66,0,1.08);add('bulb',4.2,6,-.25,-.66,0,1.08);add('heater',6,12,-.33,-.66,16,1.08)
    add('bell',15.6,19.2,-.38,-.70,0,.95);add('watch',19.2,22.2,-.045,-.66,-14,.98);add('star',22.2,25.2,-.38,-.66,-8,1.08);add('cubes',25.2,28.2,-.38,-.66,-8,1.0)
    for i,(k,x,y,s) in enumerate((('bell',-.66,-.55,.62),('watch',-.45,-.62,.70),('star',-.25,-.60,.74),('cubes',-.10,-.54,.56))):add(k,28.5+i*.18,99,x,y,-12,s)
    # the logo that comes out of the screen
    L=empty((0,-.03,.725));G['L']=L;U=empty();U.parent=L;V=empty();V.parent=L;G['U'],G['V']=U,V
    upiece(mat('lu','#FFFBF0',0,.3,coat=.7),U,0);upiece(mat('lv','#6675FF',0,.24,coat=.9),V,1)
    G['ll']=[(area((-.45,-.95,1.25),(0,-.1,.72),.35,'#ffffff',1),5.5),(area((.55,-.9,.8),(0,-.1,.72),.3,'#FFF4E6',1),2.6),(area((0,-.55,.40),(0,-.1,.72),.25,'#6E7BFF',1),1.0)]
    # room lights: (light, colour index or None, day energy, night energy)
    l1=area((-1.5,-2.4,2.5),(0,-.2,.3),1.5,soft,46);l1.visible_glossy=False
    l2=area((1.7,-1.4,1.5),(.3,-.4,.25),.9,'#FFE3C2',24);l3=area((0,.35,.5),(0,-.9,.0),1.0,rim,7,.3);l3.visible_glossy=False
    l4=area((-1.35,-.1,1.0),(-.4,-.66,.25),.6,rim,26);l4.visible_glossy=False;l5=area((1.5,.2,.9),(.4,-.6,.25),.6,rim,20);l6=area((-.75,-1.9,.75),(-.4,-.66,.22),.5,'#ffffff',8)
    l7=area((-.9,.2,2.3),(-.5,.95,1.2),.5,rim,6);l8=area((.95,.2,2.3),(.6,.95,1.2),.5,rim,6)
    G['lights']=[(l1,1,46,30),(l2,None,24,15),(l3,0,7,7),(l4,0,26,22),(l5,0,20,20),(l6,None,8,6),(l7,0,6,6),(l8,0,6,6)]
    G['halo']=halo.node_tree.nodes['Principled BSDF'].inputs['Emission Color'];world(rim,.1);G['bg']=bpy.context.scene.world.node_tree.nodes['Background'].inputs
    camera((0,-5,1),(0,0,.7),64,4,(0,0,.5));G['cam']=bpy.context.scene.camera;G['P']=P
    G['td']=[n for n in SD.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE'][0];G['tp']=[n for n in SP.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE'][0]
    return G
def pose(G,f,ui):
    t=f/FPS;ng=night(t);rim=ucol(t,0);soft=ucol(t,1);dim=1-.55*sm((t-31.2)/1.2)
    for l,j,a,b in G['lights']:
        l.data.energy=(a+(b-a)*ng)*dim
        if j is not None:l.data.color=soft if j else rim
    G['halo'].default_value=(*rim,1);nc=np.array(lin('#1a2050')[:3])*.55;w=rim*.10*(1-ng)+nc*ng;G['bg'][0].default_value=(*w,1);G['bg'][1].default_value=1
    for n,k in((G['td'],'d'),(G['tp'],'p')):
        old=n.image;n.image=bpy.data.images.load(f'{ui}/{k}/{f+1:05d}.jpg');
        if old:bpy.data.images.remove(old)
    c=cam_at(t);loc=Vector(c[:3]);to=Vector(c[3:6]);o=G['cam'];o.location=loc;q=(to-loc);o.rotation_euler=q.to_track_quat('-Z','Y').to_euler();d=o.data.dof;d.aperture_fstop=math.exp(c[6]);d.focus_distance=(to+Vector((0,-.2 if c[1]<-3 else 0,0))-loc).dot(q.normalized())
    px=float(PX(t));G['P'].location.x=px;dx,dy=c[0]-px,c[1]+.64;G['P'].rotation_euler=(0,0,.62*math.atan2(dx,-dy))
    for k,e,kids,a,b,yaw,s in G['props']:
        i=back((t-a+.05)/.62);u=cl((t-b+.36)/.32);v=i*(1-u*u*u) if t>a-.05 else 0;vis=v>.012 and t<32.4
        for z in kids:z.hide_render=not vis
        if vis:
            e.scale=(s*v,)*3;age=t-a
            e.rotation_euler=(0,0,R(yaw+110*(1-outc((age+.12)/.8))-90*u*u+(age*9 if k in('star','cubes') else age*3)))
    MOV['fan'].rotation_euler=(0,0,.3-t*7.5)
    u=((t-2.6)%.9)/.9;MOV['drop'].location=(.085,0,.142-.125*cl((u-.35)/.4)**2);z=cl(u/.35) if u<.75 else .01;MOV['drop'].scale=(z,)*3
    MOV['bulb'].energy=5*cl((t-4.3)/.5)*(1-cl((t-5.75)/.25))
    MOV['hand'][0].rotation_euler=(0,0,-R(max(0,t-19.5)*(42/1.4) if t<20.15 else 42*min(1,(t-19.5)/1.4)));MOV['hand'][1].rotation_euler=(0,0,-R(42+(t-28)*6))
    for cu,a in zip(MOV['cube'],(25.2,28.5+.54)):
        if not hasattr(pose,'c0'):pose.c0=cu.location.z
        k=cl((t-a-.55)/.5);y=(1-k)**2*.32 if t<a+1.05 else 0;w=t-a-1.05;y+=.02*abs(math.sin(w*9))*math.exp(-w*6) if 0<w<1.2 else 0;cu.location.z=pose.c0-.012+y;cu.rotation_euler=(R(10)*(1),R(-14),R(12)+1.6*(1-k))
    for bt,a in zip(MOV['btn'],(16.05,29.1)):
        w=t-a;bt.location.z=.18-.012*(math.exp(-((w)/.05)**2))
    # logo: the u pops out of the screen, its twin lifts off, turns upside down and hooks in
    on=t>32.15
    for x in(G['U'],G['V']):
        for z in x.children:z.hide_render=not on
    for l,e in G['ll']:l.data.energy=e*sm((t-31.7)/.7);l.hide_render=t<31.7
    if on:
        a=(t-32.2);s=back(a/.65,2.0);k=sm((t-33.3)/.95);land=t-34.25
        jolt=math.exp(-land*7)*math.sin(land*26) if land>0 else 0
        G['L'].scale=(max(.01,s)*(1+.035*jolt),)*3;G['L'].location=(0,.03-.14*outc(a/.6)-.012*jolt,.725)
        yaw=-38*(1-outc(a/1.3))+(16*math.sin(cl((t-33.2)/2.6)*math.pi*2)*(1-cl((t-33.2)/2.9)));G['L'].rotation_euler=(R(5*math.sin(t*.9)*cl((t-35)/1)),0,R(yaw+2.5*math.sin((t-35.8)*1.1)*cl((t-35.8)/1.2)))
        G['V'].rotation_euler=(0,math.pi*(1-k),0);h=math.sin(k*math.pi);G['V'].location=(0,-.05*h-(.0 if k>0 else 0),.012*h);sep=cl((t-33.15)/.15)
        for z in G['V'].children:z.hide_render=t<33.2
if __name__=='__main__':
    w,h,spp=map(int,sys.argv[1:4]);fr=[int(x) for x in sys.argv[4].split(',')] if ',' in sys.argv[4] else list(range(int(sys.argv[4]),N,int(sys.argv[5])))
    G=build();s=cycles(w,h,spp);s.render.use_persistent_data=True;s.cycles.seed=7;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97;os.makedirs(D+'fr',exist_ok=True)
    for f in fr:
        pose(G,f,D+'ui');s.render.filepath=D+f'fr/{f:05d}.jpg';bpy.ops.render.render(write_still=True)
