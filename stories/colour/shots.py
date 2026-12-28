import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../kit/kit.py')).read())
"""Colour Championship: toy F1 cars on a track drawn on paper, on a real desk. The Eraser hunts whoever is last. Cars drive towards -y, 1 car = 2 units, 28 units = 1 metre."""
PI=math.pi; K=28.
COLS=dict(red='#c80008',blue='#0030e0',green='#008f22',yellow='#e8d400',purple='#5c00c4',orange='#ff7300',pink='#ff1f8c',brown='#4a2008')
def emp(p=None,loc=(0,0,0),rot=(0,0,0),s=1.): e=bpy.data.objects.new('e',None); COL.objects.link(e); e.parent=p; e.location=loc; e.rotation_euler=rot; e.scale=(s,)*3; return e
def img(name,f,rough=.6,alpha=False,rep=None,coat=0.): # a drawn picture on a surface, by its uv
    m=N(name); x=m.n('TexImage'); x.image=bpy.data.images.load(f'{B}/art/{f}',check_existing=True); m.l(x.outputs[0],m.b.inputs['Base Color']); m.b.inputs['Roughness'].default_value=rough; m.b.inputs['Coat Weight'].default_value=coat
    if alpha: m.l(x.outputs[1],m.b.inputs['Alpha'])
    return m.m
def quad(P,mat,uv=((0,0),(1,0),(1,1),(0,1)),parent=None): me=bpy.data.meshes.new('q'); me.from_pydata(P,[],[(0,1,2,3)]); u=me.uv_layers.new(); [setattr(u.data[i],'uv',uv[i]) for i in range(4)]; o=obj('q',me,mat); o.parent=parent; return o
class Paint: # car paint that can be rubbed out: everything behind the line y = er turns to pale smears, then to nothing
    def __init__(s,name,col,rough=.18,met=.0,coat=1.):
        m=N(name); g=m.n('NewGeometry'); a=m.n('SeparateXYZ'); m.l(g.outputs['Position'],a.inputs[0]); s.v=m.n('Value'); s.v.outputs[0].default_value=99.; co=m.coord((1,1,1),True); n=m.noise(g.outputs['Position'],5.,4,.6); d=m.math('SUBTRACT',m.math('ADD',a.outputs[1],m.math('MULTIPLY',n,.7)),s.v.outputs[0]); c=m.mixc(rng01(m,d,-.05,.18),hexc(col),hexc('#e9e4e2')); m.l(c,m.b.inputs['Base Color']); m.l(m.math('SUBTRACT',1.,rng01(m,d,.42,.6)),m.b.inputs['Alpha']); m.b.inputs['Roughness'].default_value=rough; m.b.inputs['Metallic'].default_value=met; m.b.inputs['Coat Weight'].default_value=coat; s.m=m.m
def loft(S,mat,parent,seg=30): # S: (y, centre x, half width, bottom, top, squareness)
    V_=[];Q=[]
    for y,cx_,w,z0,z1,p in S:
        for k in range(seg): a=2*PI*k/seg; c,s_=math.cos(a),math.sin(a); V_.append((cx_+w*math.copysign(abs(c)**(2/p),c),y,(z0+z1)/2+(z1-z0)/2*math.copysign(abs(s_)**(2/p),s_)))
    for i in range(len(S)-1):
        for k in range(seg): a,b=i*seg+k,i*seg+(k+1)%seg; Q.append((a,b,b+seg,a+seg))
    Q+=[tuple(range(seg))[::-1],tuple(range((len(S)-1)*seg,len(S)*seg))]; me=bpy.data.meshes.new('loft'); me.from_pydata(V_,[],Q); me.polygons.foreach_set('use_smooth',[len(p.vertices)==4 for p in me.polygons]); o=obj('loft',me,mat); o.parent=parent; return o
class Car:
    def __init__(s,name,col,num):
        s.n=name; s.e=emp(); s.b=emp(s.e); P=s.P=Paint('p_'+name,col,*((.32,0,.25) if name=='yellow' else ())); D=s.D=Paint('d_'+name,'#15161b',.5,0,.2); T=s.T=Paint('t_'+name,'#101013',.75,0,0.); L=s.L=Paint('l_'+name,'#f4f1ea',.3); M=Paint('m_'+name,'#b9bec8',.25,1.,0.); s.W=Paint('w_'+name,'#ffffff',.2); s.K=Paint('k_'+name,'#050506',.15); s.all=[P,D,T,L,M,s.W,s.K]; b=s.b
        loft([(-1.02,0,.05,.13,.2,2.2),(-.96,0,.1,.12,.25,2.4),(-.6,0,.135,.12,.36,2.6),(-.2,0,.2,.1,.46,3.),(.0,0,.235,.1,.47,3.2)],P.m,b); loft([(-.02,0,.235,.1,.47,3.2),(.3,0,.25,.1,.4,3.2),(.62,0,.19,.12,.4,2.8),(.98,0,.08,.16,.32,2.2)],P.m,b)
        loft([(.2,0,.09,.38,.7,2.),(.3,0,.105,.36,.74,2.2),(.6,0,.07,.34,.6,2.2),(.96,0,.02,.3,.42,2.)],P.m,b); [loft([(-.12,q*.3,.05,.12,.3,3.),(-.05,q*.33,.13,.1,.35,4.),(.35,q*.32,.13,.1,.33,4.),(.75,q*.2,.08,.12,.26,3.)],P.m,b) for q in(-1,1)]
        box((.86,1.45,.025),D.m,(0,.05,.095),parent=b); [box((.17,.03,.13),D.m,(q*.33,-.13,.24),parent=b) for q in(-1,1)]
        box((.98,.2,.022),P.m,(0,-1.0,.1),(.1,0,0),parent=b); box((.94,.12,.02),L.m,(0,-.91,.145),(.25,0,0),parent=b); [box((.022,.3,.15),P.m,(q*.49,-.97,.15),parent=b) for q in(-1,1)] # front wing
        box((.74,.2,.022),P.m,(0,.98,.66),(-.18,0,0),parent=b); box((.74,.11,.02),L.m,(0,1.07,.73),(-.5,0,0),parent=b); [box((.024,.32,.32),P.m,(q*.375,1.0,.62),parent=b) for q in(-1,1)]; [box((.022,.08,.36),D.m,(q*.07,.98,.46),(.15,0,0),parent=b) for q in(-1,1)] # rear wing
        s.w=[]
        for x,y,r,w in((-.44,-.62,.2,.17),(.44,-.62,.2,.17),(-.42,.68,.23,.22),(.42,.68,.23,.22)):
            e=emp(b,(x,y,r)); h=emp(e,rot=(0,PI/2,0)); lathe([(r*.55,-w/2),(r*.9,-w/2),(r*.985,-w*.4),(r,-w*.2),(r,w*.2),(r*.985,w*.4),(r*.9,w/2),(r*.55,w/2)],T.m,(0,0,0),(0,0,0),44,h); lathe([(0,-w*.36),(r*.3,-w*.42),(r*.56,-w*.44),(r*.62,-w*.51),(r*.66,-w*.51),(r*.66,w*.51),(r*.62,w*.51),(r*.56,w*.44),(r*.3,w*.42),(0,w*.36)],P.m,(0,0,0),(0,0,0),36,h); [box((r*.13,r*.5,w*.93),L.m,(math.cos(a)*r*.36,math.sin(a)*r*.36,0),(0,0,a+PI/2),parent=h) for a in [k*2*PI/5 for k in range(5)]]; s.w.append((e,r)); o=curve([[(0,0,.0),(-x*.75,(.05 if y<0 else -.05),.03)]],.012,D.m); o.parent=e; o.location=(0,0,0)
        # the driver: a round helmet with two eyes that show how the race is going
        h=s.h=emp(b,(0,.07,.6)); r=.2; lathe([(r*math.sin(a),-r*math.cos(a)*1.02) for a in np.linspace(0,PI,26)],P.m,(0,0,0),(0,0,0),40,h); loft([(-.196,0,.075,-.055,.075,2.6),(-.17,0,.135,-.075,.09,2.8),(-.08,0,.186,-.08,.092,3.)],D.m,h); s.eye=[]
        for q in(-1,1): e=emp(h,(q*.074,-.205,.012)); lathe([(0,.026),(.03,.022),(.056,.01),(.066,-.006),(.05,-.02),(0,-.02)],s.W.m,(0,0,0),(PI/2,0,0),28,e); lathe([(0,.014),(.018,.012),(.027,.004),(.02,-.006),(0,-.006)],s.K.m,(q*-.014,-.024,-.004),(PI/2,0,0),20,e); l=emp(h,(q*.076,-.232,.062),(0,q*.38,0)); box((.16,.03,.045),P.m,parent=l); s.eye.append((e,l,q))
        c=curve([[(-.24,.2,.44),(-.25,-.08,.42),(-.17,-.3,.41),(0,-.36,.41),(.17,-.3,.41),(.25,-.08,.42),(.24,.2,.44)]],.021,D.m); c.parent=b
        t=bpy.data.curves.new('n','FONT'); t.body=str(num); t.font=bpy.data.fonts.load(B+'/font.ttf',check_existing=True); t.size=.34; t.extrude=.005; t.align_x='CENTER'; t.align_y='CENTER'; o=bpy.data.objects.new('n',t); COL.objects.link(o); t.materials.append(D.m if name=='yellow' else L.m); o.parent=b; o.location=(0,-.36,.44); o.rotation_euler=(.25,0,0)
    def at(s,p,yaw=0.,t=0.,v=8.,roll=0.,mood='calm',pitch=0.,er=99.,head=None):
        s.e.location=p; s.e.rotation_euler=(pitch,roll,yaw); j=.012*math.sin(t*47+p[0]*5); s.b.location=(0,0,j); [setattr(e,'rotation_euler',(-v*t/r,0,0)) for e,r in s.w]; [setattr(q.v.outputs[0],'default_value',er) for q in s.all]; s.h.rotation_euler=(.0,0,.12*math.sin(t*3+p[0]) if head is None else head)
        for e,l,q in s.eye: w=1.35 if mood=='fear' else 1.; e.scale=(w,1,w*(1.15 if mood=='fear' else .95)); l.location=(q*.076,-.232,.11 if mood=='fear' else .056); l.rotation_euler=(0,q*{'calm':-.05,'mad':-.42,'fear':.42}[mood],0)
class Eraser: # the hunter: a worn pink eraser as big as a truck, an evil face drawn on it
    W,H,L=4.4,3.,7.6
    def __init__(s):
        s.e=emp(s=1.55); m=N('blank'); x=m.n('TexImage'); x.image=bpy.data.images.load(B+'/art/blank.png',check_existing=True); m.l(x.outputs[0],m.b.inputs['Base Color']); g=m.n('NewGeometry'); a=m.n('SeparateXYZ'); m.l(g.outputs['Position'],a.inputs[0]); s.cut=m.n('Value'); m.l(m.math('MULTIPLY',x.outputs[1],m.math('GREATER_THAN',a.outputs[1],s.cut.outputs[0])),m.b.inputs['Alpha']); [quad([(-4.,28*i,.006),(4.,28*i,.006),(4.,28*i+28,.006),(-4.,28*i+28,.006)],m.m) for i in range(-5,3)]; W,H,L=s.W,s.H,s.L; m=N('rubber'); co=m.coord((1,1,1),False); n=m.noise(co,1.3,5,.6); q=m.noise(co,11.,4,.7); m.l(m.mixc(mask(m,n,.42,.68),hexc('#f07a92'),hexc('#c9536e')),m.b.inputs['Base Color']); m.b.inputs['Roughness'].default_value=.62; m.b.inputs['Subsurface Weight'].default_value=.12; m.b.inputs['Subsurface Scale'].default_value=.15; m.bump(m.math('ADD',m.math('MULTIPLY',n,.7),m.math('MULTIPLY',q,.3)),.5,.12)
        # rounded block, lower front edge rubbed away and dirty
        U,V2=np.meshgrid(np.linspace(0,2*PI,150),np.linspace(-1,1,110)); 
        p=7.; f=lambda a:np.sign(a)*np.abs(a)**(2/p); X=W/2*f(np.cos(U)); Z=H/2+H/2*f(np.sin(U)); Y=L/2*V2; k=(1-np.abs(V2)**14)**(1/6.); X=X*k; Z=H/2+(Z-H/2)*k; wear=np.clip((-V2-.72)/.28,0,1)**2*np.clip(1-Z/1.5,0,1); Z=Z+wear*.75; b=grid(X,Y,Z,m.m,'rub'); b.parent=s.e
        sl=img('sleeve','sleeve.jpg',.55,coat=.15); y0,y1=-2.3,L/2-.35; w,h=W/2+.05,H+.05
        for P,uv in(([(-w,y1,-.02+.05),(-w,y0,.03),(-w,y0,h),(-w,y1,h)],None),([(w,y0,.03),(w,y1,.03),(w,y1,h),(w,y0,h)],None),([(-w,y0,h),(w,y0,h),(w,y1,h),(-w,y1,h)],((0,0),(1,0),(1,1),(0,1)))): quad(P,sl,uv or ((0,0),(1,0),(1,1),(0,1)),s.e)
        f=s.f=emp(s.e,(0,-L/2-.03,.3)); fq=lambda n,y: quad([(-1.95,y,0),(1.95,y,0),(1.95,y,2.55),(-1.95,y,2.55)],img(n,n+'.png',.45,True),parent=f); fq('eyes',0); s.mo=emp(f,(0,-.004,1.12)); q=quad([(-1.95,0,-1.12),(1.95,0,-1.12),(1.95,0,1.43),(-1.95,0,1.43)],img('mouth','mouth.png',.45,True),parent=s.mo); PU=img('pupil','pupil.png',.4,True); s.pu=[(quad([(-.175,-.008,-.175),(.175,-.008,-.175),(.175,-.008,.175),(-.175,-.008,.175)],PU,parent=f),q) for q in(-1,1)]
    def at(s,p,r=(0,0,0),see=(0,0),talk=0.,trail=True): # see: where the pupils look, talk: 0..1 mouth open
        s.e.location=p; s.e.rotation_euler=r; s.cut.outputs[0].default_value=p[1]-4.2 if trail else 99; s.mo.scale=(1-.06*talk,1,.62+.5*talk)
        for o,q in s.pu: o.location=(q*.836+see[0]*.17,0,1.61+see[1]*.09)
def crumbs(n,c,sp,seed=2): # rolled-up bits of rubber
    rr=random.Random(seed); ms=[metal('cr0','#e88a9c',.8,0.,.1,.2),metal('cr1','#9a8d92',.8,0.,.1,.2),metal('cr2','#d9ced0',.8,0.,.1,.2)]; O=[]
    for i in range(n): l=rr.uniform(.1,.34); r=rr.uniform(.025,.06); o=lathe([(0,-l),(r*.8,-l*.8),(r,0),(r*.7,l*.85),(0,l)],ms[i%3],(c[0]+rr.gauss(0,1)*sp[0],c[1]+rr.gauss(0,1)*sp[1],c[2]+abs(rr.gauss(0,1))*sp[2]+.05),(rr.uniform(1.2,1.9),rr.uniform(-.4,.4),rr.random()*6),8); O.append(o)
    return O
def desk(hdr='reading_room',k=.2,rot=2.2,ex=-.05): # a lamp-lit desk in a dark room
    global EXP; EXP=ex; sky(hdr,k,rot); wd=scanned('oak','black_walnut_veneer_01',.045,'#c79a6c',.35,.3,.35,world=True); plane(-90,90,-180,150,-.03,wd,30); tr=img('track','track.jpg',.7); [quad([(-8,48*i-24,0),(8,48*i-24,0),(8,48*i+24,0),(-8,48*i+24,0)],tr) for i in(-3,-2,-1,0,1)]
    global RIG; RIG=emp(); L=[lamp((-9,-7,17),(0,2,0),2.6,6200,'#ffd2a0'),lamp((12,6,14),(0,4,0),6.,2600,'#7fa8ff'),lamp((0,-14,6),(0,0,1),5.,500,'#fff0dd')]; [setattr(o,'parent',RIG) for o in L]
def props(ys=(0,-44,-88)): # real things along the road
    for i,y in enumerate(ys):
        Prop('stationery_supplies',8,K*1.25).at((-13.5,y+25,.0),(0,0,.4)); [Prop('stationery_supplies',n,K*1.3).at((p[0],p[1]+y,p[2]),r) for n,p,r in((4,(12.5,4,-.2),(0,0,1.35)),(3,(-11.8,2,-.2),(0,0,1.75)),(1,(14.,15,-.9),(0,0,1.9)))]; Prop('vintage_stapler',None,K*1.3).at((13.5,y-3.5,.37),(0,0,1.1))
        Prop('pot_enamel_01',None,K*1.3).at((-14 if i%2 else 15,y+30,0),(0,0,.5))
    Prop('book_encyclopedia_set_01',None,K*1.1).at((-16,48,0)); Prop('desk_lamp_arm_01',None,K*1.1).at((-20,34,0),(0,0,-2.2))
def field(names=None): return {n:Car(n,c,i+1) for i,(n,c) in enumerate(COLS.items()) if names is None or n in names}
V_=11. # cars' speed, units a second
def view(p,to,fov,focus,f,g=0.,sh=(0,0,0)): RIG.location=(0,g,0); look((p[0]+sh[0],p[1]+g+sh[1],p[2]+sh[2]),(to[0],to[1]+g,to[2]),fov,(focus[0],focus[1]+g,focus[2]),f)
class Bits: # crumbs of rubber thrown forward and out at each time in T; they land and lie on the desk
    def __init__(s,T,n=34,sp=(3.4,2.,5.),seed=2,c=(0,0,0)):
        rr=random.Random(seed); s.o=[]
        for t0,g in T:
            for o in crumbs(n,(0,0,-60),(0,0,0),rr.randint(0,999)): s.o.append((o,t0,V((c[0]+rr.uniform(-2.9,2.9),c[1]+g+rr.uniform(-.6,.4),c[2]+.15)),V((rr.gauss(0,1)*sp[0],rr.gauss(-.5,1)*sp[1],rr.uniform(.25,1)*sp[2])),V([rr.uniform(-12,12) for _ in range(3)])))
    def at(s,t):
        for o,t0,p,v,w in s.o:
            u=t-t0; T=(v.z+math.sqrt(v.z**2+4*9.*max(p.z-.05,0)))/18.; u2=min(u,T); o.location=OFF if u<0 else p+v*u2+V((0,0,-9.*u2*u2)); o.rotation_euler=w*u2+V((1.5,0,0))*(u>=T)
class Balls: # pooled small balls: water, sparks, smoke. f(i,t) -> (place, size) or None
    def __init__(s,n,mat,seg=10): s.o=[lathe([(math.sin(a),-math.cos(a)) for a in np.linspace(0,PI,seg)],mat,(0,0,-60),(0,0,0),seg+4) for _ in range(n)]
    def at(s,t,f):
        for i,o in enumerate(s.o): q=f(i,t); o.location=OFF if q is None else q[0]; o.scale=(1,1,1) if q is None else (max(q[1],1e-3),)*3
def rn(i,k): return math.modf(math.sin(i*127.1+k*311.7)*43758.5453)[0]%1.
def smoke(n=60): m=N('smoke'); m.b.inputs['Base Color'].default_value=hexc('#f3f1ee'); m.b.inputs['Roughness'].default_value=1.; m.b.inputs['Subsurface Weight'].default_value=.6; m.b.inputs['Subsurface Scale'].default_value=.3; return Balls(n,m.m,12)
def puff(c,t0,n,sp=1.6,size=.5,life=.8): # a burst of cotton smoke around c(t0)
    def f(i,t):
        u=(t-t0-.12*rn(i,9))/life
        if not 0<u<1: return None
        e=1-(1-u)**2.5; a=rn(i,1)*6.28; return V(c)+V((math.cos(a)*sp*e*rn(i,2),math.sin(a)*sp*e*rn(i,3),.2+sp*.7*e*rn(i,4))),size*(.5+.8*rn(i,5))*math.sin(min(1,u*3)*1.57)*(1-u**2)
    return f
LINE=dict(red=(-.72,-3.5),blue=(.62,-2.3),yellow=(-1.35,-.7),green=(1.45,.2),purple=(-.1,.5),orange=(-1.75,2.4),pink=(1.65,3.1),brown=(.05,4.4))
def pack(C,L,t,g,mood=None,skip=()): # the field in formation, weaving a little
    for i,(n,(x,y)) in enumerate(L.items()):
        if n in C and n not in skip: w=math.sin(t*2.3+i*1.9); C[n].at((x+.09*w,y+g+.16*math.sin(t*1.7+i*2.7),0),.05*math.cos(t*2.3+i*1.9),t+i,V_,.02*w,(mood or {}).get(n,'mad'))
ENV=SH.get('env',[]); talk=lambda t: ENV[min(len(ENV)-1,max(0,int(t*30)))] if ENV else 0.
hop=lambda u,T: abs(math.sin(PI*u/T)) # 0 at each landing
def slam(t,L,h=3.4): # height and tilt of the eraser that comes down at each time in L
    z,p=0.,0.
    for q in L:
        u=q-t
        if 0<=u<.42: k=1-u/.42; z=h*(1-k**2.6); p=.3*(1-k**3)
        elif -.5<u<0 and not any(0<=w-t<.42 for w in L): z+=.28*math.exp(u*7)*abs(math.sin(-u*17))
    for q in L: # wind up before the next one
        u=q-t
        if .42<=u<.95: k=sm(1-(u-.42)/.53); z=max(z,h*k); p=max(p,.3*k)
    return z,p
def s_hook(): # it drops out of the sky behind eight colours
    desk(); props(); C=field(); E=Eraser(); L=[.18]+CUE; BT=Bits([(q,-V_*q+5.4) for q in L],40)
    def tick(t):
        g=-V_*t; z,p=slam(t,L,6. if t<.18 else 3.2); jump={n:0. for n in LINE}; q=max([w for w in L if w<=t],default=None); S=shake(t,[(w,.3) for w in L]); pack(C,LINE,t,g,dict(brown='fear',pink='fear'))
        if q is not None: [setattr(C[n].e,'location',C[n].e.location+V((0,0,max(0,(.75 if y>1.5 else .4)*math.sin(min(1,(t-q-.02*(4.4-y))/.36)*PI) if t-q>.02*(4.4-y) else 0)))) for n,(x,y) in LINE.items()]
        E.at((.25+.35*math.sin(t*5)*(t>.5),10.4-.5*sg(t,.6,3.)+g,z+.05),(p,-.05,.05*math.sin(t*5)),(.3*math.sin(t*3),-.7),.5+.5*abs(math.sin(t*7))); BT.at(t); k=sm(sg(t,0,DUR)); view((-.5+.9*k,-7.6-.9*k,1.75+.55*k),(.1,3.2,2.9-.2*k),50,(-.4,-1.8,.5),7.,g,S)
    return tick
def s_meet(): # the hunter, from the side: ERASER on his sleeve
    desk(); props(); C=field(('brown','pink')); E=Eraser(); BT=Bits([(.18*i,-5.5*.18*i+5.) for i in range(int(DUR/.18))],9,(2.4,1.6,3.6),5)
    def tick(t):
        v=5.5; g=-v*t; x=.75*math.sin(t*11); E.at((x,9.4+g-.8*sm(sg(t,CUE[0],CUE[0]+.5)),.12+.1*abs(math.sin(t*11))),(.05,.03*math.sin(t*11),.07*math.cos(t*11)),(-.9+1.2*sg(t,1.2,1.5),-.6),.25+.6*sg(t,CUE[0]-.1,CUE[0]+.2)); BT.at(t)
        C['brown'].at((.3+.2*math.sin(t*4),1.0+g,0),.12*math.sin(t*4),t,v,0,'fear'); C['pink'].at((-1.6,-1.6+g,0),0,t,v,0,'fear'); k=sm(sg(t,.55,CUE[0]+.45)); view((-17.+14.2*k,5.6-12.*k,4.2-1.4*k),(-3.+3.6*k,10.7-6.9*k,2.4-.1*k),50,(-3.*(1-k),9.*(1-k)+1.*k,1.8-.8*k),6.3,g)
    return tick
def s_red(): # red takes the lead, right past the lens
    desk(); props(); C=field([n for n in COLS if n!='brown']); W_=Balls(26,glow('spk','#ffb347',14.),6); L=dict(blue=(.9,1.6),yellow=(-1.3,2.6),green=(1.8,3.5),purple=(-.2,4.4),orange=(-1.9,5.4),pink=(1.3,6.4))
    def tick(t):
        g=-V_*t; k=E3(sg(t,.0,.75)); y=6.-10.2*k; x=-.4+1.5*math.sin(k*PI)*-.6; pack(C,L,t,g); C['red'].at((x,y+g,.0),-.28*math.cos(k*PI)*(1-k)+.03*math.sin(t*9),t,V_*1.6,-.05*math.sin(k*PI),'mad',-.05*(1-k))
        W_.at(t,lambda i,t:(lambda u:(V((x+(-.3 if i%2 else .3)+.4*(rn(i,2)-.5)*u*3,y+g+1.1+u*5.,.08+1.4*u*rn(i,3)-3*u*u)),.035*(1-u)))(((t*2.6+rn(i,1))%1.)*.5)); view((-1.+.4*sg(t,0,1.4),-7.7,.62),(-.42,1.5,.95),46,(x,y,.4),5.6,g,shake(t,[(.5,.08)]))
    return tick
def s_blue(): # two hoses of water, everyone behind aquaplanes
    desk(); props(); C=field([n for n in COLS if n not in('brown','red')]); m=N('wet'); m.b.inputs['Base Color'].default_value=hexc('#38a8ff'); m.b.inputs['Roughness'].default_value=.03; m.b.inputs['Coat Weight'].default_value=1.; m.b.inputs['Transmission Weight'].default_value=.2; m.b.inputs['IOR'].default_value=1.33; D=Balls(300,m.m,9); PD=N('pud'); PD.b.inputs['Base Color'].default_value=hexc('#2f8fe0'); PD.b.inputs['Roughness'].default_value=.02; PD.b.inputs['Alpha'].default_value=.55; pud=[lathe([(0,.008),(1,.008),(1,.0)],PD.m,(0,0,-9),(0,0,0),40) for _ in range(9)]; L=dict(yellow=(-1.4,2.6),green=(1.5,3.),purple=(.1,4.6),orange=(-1.9,5.8),pink=(1.7,6.4)); c=CUE[0]
    def tick(t):
        g=-V_*t; C['blue'].at((.0+.25*math.sin(t*6),-2.4+g,0),.1*math.cos(t*6),t,V_,0,'mad',head=.5*math.sin(t*5)); 
        for i,(n,(x,y)) in enumerate(L.items()): h=sg(t,c+.25+.07*y,c+.5+.07*y); C[n].at((x+.8*h*math.sin(t*5+i*2),y+g+.8*h,.03*h),h*(.75*math.sin(t*6+i*2.2)+(t-c)*(3.5 if i%2 else -3.)*(i in(0,1))),t+i,V_,.1*h*math.sin(t*8+i),'fear' if h>.2 else 'mad')
        def f(i,t):
            T=.55; ph=rn(i,1)*T; n=math.floor((t-ph)/T); b=n*T+ph; u=t-b
            if b<c: return None
            q=1 if i%2 else -1; return V((q*.3+.25*math.sin(b*6)+q*(.6+2.2*rn(i,2))*u+(rn(i,3)-.5)*u,-1.4-V_*t+u*(5.+3*rn(i,4)),.45+(3.4+1.4*rn(i,5))*u-9*u*u)) if .45+(3.4+1.4*rn(i,5))*u-9*u*u>.02 else None,.05+.09*rn(i,6)*(1-u)
        def f2(i,t): q=f(i,t); return None if q is None or q[0] is None else q
        D.at(t,f2)
        for i,o in enumerate(pud): b=c+.3+i*.14; k=E3(sg(t,b,b+.35)); o.location=((-1.4,1.2,-.1)[i%3],-V_*b+2.2,.012) if t>b else OFF; o.scale=(max(1e-3,1.1*k),max(1e-3,1.7*k),1)
        view((-1.7,-7.,2.2),(1.05,1.5,.85),48,(0,-1.6,.5),6.3,g)
    return tick
def s_green(): # vines lasso blue and drag it back
    desk(); props(); C=field([n for n in COLS if n!='brown']); VI=metal('vine','#1f7a22',.55,0.,.1,.1); LF=metal('leaf','#3fb02a',.5,0.,.05,.1); lv=[lathe([(0,-.17),(.06,-.1),(.085,0),(.05,.1),(0,.17)],LF,(0,0,-9),(0,0,0),10) for _ in range(44)]; c=CUE[0]; L=dict(yellow=(-1.9,3.2),purple=(1.9,3.8),orange=(-.6,5.),pink=(1.,6.4))
    def tick(t):
        g=-V_*t; a=sm(sg(t,c-.35,c)); d=sm(sg(t,c+.12,c+.85)); G=(1.0-.5*d,.6-3.4*d); Bx=(-.75+.1*d,-2.6+3.6*d); C['green'].at((G[0],G[1]+g,0),.0,t,V_*(1+d),0,'mad',-.09*math.sin(d*PI)); C['blue'].at((Bx[0],Bx[1]+g,.18*math.sin(d*PI)),.25*math.sin(t*13)*d,t,V_*(1-d),.16*math.sin(t*15)*d,'fear' if d>0 or a>.6 else 'mad'); C['red'].at((-1.9,7.6+g,0),0,t,V_); pack(C,L,t,g); j=0
        for v in range(4):
            s0=V((G[0]-.2+.13*v,G[1]+.1,.45)); e=V((Bx[0]+(-.2,.2,-.1,.15)[v],Bx[1]+(-.5,-.1,.35,.7)[v],.42)); P_=[]; n=30
            for i in range(int(n*a)+2 if a>0 else 0):
                k=i/n; q=s0.lerp(e,min(k,1)); w=(1-d*.6)*math.sin(k*PI); q=q+V((.32*w*math.sin(k*9+t*8+v*1.7),.2*w*math.cos(k*8+v),.75*w*(.6+.3*v)*math.sin(k*PI)+.12*w*math.sin(k*13+t*9))); P_.append((q.x,q.y+g,q.z))
            if a>=1: P_+=[(e.x+.42*math.cos(u),e.y+g+.05*math.sin(u*2),e.z+.0+.34*math.sin(u)) for u in np.linspace(PI,3.4*PI,22)]
            if len(P_)>2: rope_at(P_,.045,VI)
            for i in range(3,len(P_),5):
                if j<len(lv): lv[j].location=V(P_[i])+V((0,0,.07)); lv[j].rotation_euler=(1.2+math.sin(j),j*1.3,j*2.1); lv[j].scale=(1,.4,1); j+=1
        for o in lv[j:]: o.location=OFF
        view((1.4-.5*sg(t,0,DUR),-8.1,2.1),(-.3,.6,.8),44,(0,-1.4,.5),6.3,g,shake(t,[(c,.07)]))
    return tick
def s_purple(): # it is not where it was
    desk(); props(); C=field([n for n in COLS if n!='brown']); GL=glow('pp','#a33bff',9.); SP=Balls(90,GL,6); RI=[lathe([(.93,-.03),(1.,-.05),(1.,.05),(.93,.03),(.93,-.03)],GL,(0,0,-9),(PI/2,0,0),48) for _ in range(6)]; P_=[(-1.6,3.2),(1.5,.4),(-1.2,-1.2),(.35,-3.7)]; T_=[CUE[0],CUE[1],CUE[2]]; L=dict(red=(-.7,-4.6),blue=(1.8,-2.),green=(-.2,1.),yellow=(-1.9,1.3),orange=(1.,3.),pink=(-.3,5.4)); lp=[bulb((0,0,-9),0,'#a33bff',.4) for _ in range(2)]
    L['red']=(-1.6,-3.9)
    def tick(t):
        g=-V_*t; pack(C,L,t,g,{n:'fear' for n in('green','yellow')}); i=sum(t>=q for q in T_); q0=T_[i-1] if i else -9; q1=T_[i] if i<3 else 99; k=min(E3((t-q0)/.16),1.) if t-q0<.16 else (max(0.,(q1-t)/.1) if q1-t<.1 else 1.); x,y=P_[i]; C['purple'].at((x,y+g,.3*(1-k)),(1-k)*2.5,t,V_,0,'calm',head=.7*math.sin(t*4)); C['purple'].e.scale=(max(k,1e-3),max(k,1e-3)*(1+.9*(1-k)),max(k,1e-3))
        for j,o in enumerate(RI): h,w=divmod(j,2); q=T_[h]; u=(t-q)/.42; a,b=P_[h+w]; o.location=(a,b+g,.45) if 0<u<1 else OFF; o.scale=(max(1e-3,1.5*E3(u))*(1-.0*u),max(1e-3,1.5*E3(u)),max(.02,1-u)) if 0<u<1 else (1,1,1)
        for w,l in enumerate(lp): q=max([v for v in T_ if v<=t],default=None); u=9 if q is None else t-q; h=max(0,i-1); a,b=P_[h+w]; l.location=(a,b+g,1.); l.data.energy=900*math.exp(-u*8) if u<1 else 0
        def f(n,t):
            h=n%3; q=T_[h]; u=(t-q)/(.35+.35*rn(n,1))
            if not 0<u<1: return None
            a,b=P_[h+(n//3)%2]; r=E3(u)*1.7; A=rn(n,2)*6.28; e=rn(n,3)*1.4; return V((a+r*math.cos(A)*math.cos(e),b+g+r*math.sin(A)*math.cos(e),.4+r*math.sin(e))),.05*(1-u)
        SP.at(t,f); view((.4+.6*sg(t,0,DUR),-8.2,2.7),(.0,.6,.7),46,(0,-1.,.5),7.,g)
    return tick
def tube(pts,rad,mat,parent,seg=16,n=40):
    p=np.array(pts,float); u=np.linspace(0,1,n); k=np.linspace(0,1,len(p)); C=np.stack([np.polyval(np.polyfit(k,p[:,i],len(p)-1),u) for i in range(3)],1); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; a=np.cross(T,[.3,.2,1.]); a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(T,a); r=np.interp(u,np.linspace(0,1,len(rad)),rad); th=np.linspace(0,2*PI,seg+1); X=C[:,None]+r[:,None,None]*(np.cos(th)[None,:,None]*a[:,None]+np.sin(th)[None,:,None]*b[:,None]); o=grid(X[...,0],X[...,1],X[...,2],mat,'tube'); o.parent=parent; return o
def s_yellow(): # bananas; orange finds one
    desk(); props(); C=field([n for n in COLS if n!='brown']); YB=metal('bana','#ffcc10',.35,0.,.03,.06); BR=metal('tip','#4a3210',.6,0.,.1,.1); BA=[]; SM=smoke(80); c0,c1=CUE[0],CUE[1]
    for i in range(7): e=emp(s=1.25); tube([(-.42,0,.2),(-.22,0,-.02),(0,0,-.1),(.22,0,-.02),(.42,0,.2)],[.03,.1,.125,.1,.03],YB,e); [lathe([(0,-.05),(.035,-.04),(.03,.05),(0,.05)],BR,(q*.44,0,.23),(0,q*.8,0),10,e) for q in(-1,1)]; BA.append(e)
    L=dict(red=(1.6,-4.4),blue=(-1.7,1.4),green=(1.8,.6),purple=(-1.9,-3.),pink=(1.5,4.6)); hit=c1-.12
    def tick(t):
        g=-V_*t; Y=(-.1+.25*math.sin(t*4),-2.4); C['yellow'].at((Y[0],Y[1]+g,0),.08*math.cos(t*4),t,V_,0,'mad',head=.5*math.sin(t*9)); pack(C,L,t,g,dict(blue='fear',green='fear'))
        for i,e in enumerate(BA):
            b=c0-.1+i*.2; u=t-b; x=(-.6,.7,-1.4,.15,1.5,-.4,.9)[i]
            if u<0: e.location=OFF; continue
            T=.5; k=min(u/T,1); e.location=(Y[0]+(x-Y[0])*k,-V_*(b+min(u,T)*.55)-1.3,.5*(1-k)+4*1.1*k*(1-k)+.16); e.rotation_euler=(0,9*k,i+7*k)
        u=t-hit; s_=max(0,u); xo=.1+.35*s_; C['orange'].at((xo,(2.2+g) if u<0 else 2.2-V_*hit-V_*(1-math.exp(-1.3*s_))/1.3,.75*math.sin(min(1,s_/.55)*PI) if s_<.55 else .12*abs(math.sin((s_-.55)*9))*math.exp(-(s_-.55)*4)),13.5*(1-math.exp(-1.5*s_)),t,V_,.35*math.sin(min(1,s_/.55)*PI*2),'fear' if u>-.3 else 'mad')
        SM.at(t,lambda i,t:puff((xo*.6,2.2-V_*(hit+.02*(i%30))+.4,.1),hit+.03*(i%30),0,1.3,.42,.9)(i,t)); k=sm(sg(t,hit-.35,hit+.25)); view((-1.6+2.*k,-7.4+1.5*k,2.5),(0,.4+2.6*k,.7),48-5*k,(0,-1.4+3.4*k,.5),6.3,g+3.6*max(0,s_-.0),shake(t,[(hit,.12)]))
    return tick
def s_pink(): # last! one bubble, and she sails over everybody
    desk(); props(); C=field(('pink','brown','orange','green','yellow')); E=Eraser(); m=N('gum'); m.b.inputs['Base Color'].default_value=hexc('#ff5fae'); m.b.inputs['Roughness'].default_value=.06; m.b.inputs['Transmission Weight'].default_value=.62; m.b.inputs['IOR'].default_value=1.18; m.b.inputs['Coat Weight'].default_value=1.; BU=lathe([(math.sin(a),-math.cos(a)) for a in np.linspace(0,PI,40)],m.m,(0,0,-9),(0,0,0),48); SP=Balls(40,m.m,8); c0,c1=CUE[0],CUE[1]; L=dict(brown=(1.75,2.6),orange=(1.9,.5),green=(.75,-1.3),yellow=(2.1,-2.9)); S0=[.5+.62*i for i in range(12) if .5+.62*i<c0]; BT=Bits([(q,-V_*q+4.7) for q in S0],22); a0,a1=c1-.15,c1+1.15; pop=a1
    def tick(t):
        g=-V_*t; z,p=slam(t,S0,2.2); lag=2.5*sg(t,a0+.2,a0+1.2); E.at((.2,9.5+lag+g,z+.05),(p+.03,0,.04*math.sin(t*6)),(.2,-.9+1.9*sg(t,a0+.1,a0+.6)),.9-.6*sg(t,a0+.3,a0+.9)); BT.at(t); pack(C,L,t,g,dict(brown='fear' if t>a0+.8 else 'calm',orange='calm',green='calm',yellow='calm'))
        k=sg(t,a0,a1); y=3.0-6.3*sm(k); h=2.*math.sin(k*PI); PX=-.7+.45*k; C['pink'].at((PX+(.14*math.sin(t*22) if t<a0 else 0),y+g,h),.1*math.sin(t*16)*(1-k),t,V_,.18*math.sin(k*9)*(0<k<1),'fear' if k<=.15 else 'calm',-.25*math.sin(k*PI*2)); r=1.25*E3(sg(t,c0+.02,a0+.1)) if t<pop else 0; o=V((PX,y+g-.15,h+.95+r*.72)); BU.location=o if r>.02 else OFF; w=.06*math.sin(t*15); BU.scale=(max(r*(1+w),1e-3),max(r*(1+w),1e-3),max(r*(1-w),1e-3))
        SP.at(t,lambda i,t:None if not 0<t-pop<.45 else (V((-.25,-3.4+g,1.9))+V((rn(i,1)-.5,rn(i,2)-.5,rn(i,3)-.3))*(9*(t-pop)),.11*(1-(t-pop)/.45)))
        q=sm(k); view((-3.3+1.9*q,-4.2-5.4*q,1.7+.9*q),(-.35+.45*q,3.8-2.2*q,1.75+.35*math.sin(q*PI)-.2*q),50,(-.6,4.-6.*q,1.),6.3,g,shake(t,[(w,.16) for w in S0]))
    return tick
def s_brown(): # he relaxes. Then the light goes out
    desk(); props(); C=field(('brown',)); E=Eraser(); c0,c1,c2=CUE; v=7.; stop=c2; S=lambda t: v*min(t,stop)+v*.12*(1-math.exp(-max(0,t-stop)/.12)); G0=-S(99); n=int((DUR-c2)/.11)+1; BT=Bits([(c2+.05+.11*i,G0+1.4-1.9*min(1,(.11*i)/1.5)) for i in range(n)],15,(2.6,2.,4.2),7,(0,0,.2)); q0=max(.2,c0-.9)
    def tick(t):
        g=-S(t); a=sm(sg(t,q0,c0+.25)); b=sg(t,c2-.28,c2); r=sg(t,c2,c2+1.5); x=.5*math.sin((t-c2)*17)*(r>0); y=9.4-.5*a-1.65*b*b-2.55*r; z=.06+2.7*a*(1-b**2.4) if t<c2 else .06+.14*abs(math.sin((t-c2)*17)); z=z if a>0 else -30
        E.at((.1+x,y+g+(9*(1-a)),z),(.3*a*(1-b)+.03,.03*math.sin(t*17)*(r>0),.05*math.cos(t*17)*(r>0)),(-.1,-1.),talk(t) if t<c2 else .55+.4*abs(math.sin(t*9))); look_=1.*math.sin(min(1,t/max(.1,q0))*2*PI) if t<q0 else 0
        C['brown'].at((0+.05*math.sin(t*50)*(t>c2),g,.0),.04*math.sin(t*3)+.2*r,t,v if t<stop else 16,.06*math.sin(t*40)*(t>c2),'calm' if t<c0+.1 else 'fear',er=(g+1.35-2.55*r) if t>c2 else 99,head=look_); BT.at(t)
        k=sm(sg(t,0,c0+.3)); q=sm(sg(t,c2-.3,c2+1.2)); view((-1.5+.2*k-1.1*q,-4.1-1.6*k+.3*q,1.0+.4*k+.7*q),(.05,1.2+1.*k-.4*q,.85+1.45*k-.75*q),46,(0,-.6,.5),5.6,g,shake(t,[(c2,.3)]+[(c2+.18*i,.05) for i in range(9)]))
    return tick
def s_gone(): # bare paper, crumbs, one wheel
    desk(); props(); E=Eraser(); crumbs(95,(0,.9,0),(1.9,1.3,.04),9); D=Paint('w0','#1a1a1c',.7,0,0.); P=Paint('w1',COLS['brown']); L=Paint('w2','#f4f1ea'); e=emp(); h=emp(e,rot=(0,PI/2,0)); r,w=.42,.34; lathe([(r*.55,-w/2),(r*.9,-w/2),(r,-w*.2),(r,w*.2),(r*.9,w/2),(r*.55,w/2)],D.m,(0,0,0),(0,0,0),44,h); lathe([(0,-w*.36),(r*.56,-w*.44),(r*.66,-w*.51),(r*.66,w*.51),(r*.56,w*.44),(0,w*.36)],P.m,(0,0,0),(0,0,0),36,h); [box((r*.13,r*.5,w*.93),L.m,(math.cos(a)*r*.36,math.sin(a)*r*.36,0),(0,0,a+PI/2),parent=h) for a in [k*2*PI/5 for k in range(5)]]; c=CUE[0]
    def tick(t):
        k=min(1,t/max(.3,c)); f=k*k; A=1.1+4.4*(1-(1-k)**2); R_=1.15*(1-k)+.02; e.location=(-.05+R_*math.cos(A),-1.9+R_*math.sin(A)*.7,.42*(1-f)+.17*f); wob=(.28*math.sin(t*26)*(1-sg(t,c,c+.6))) if t>c-.25 else 0; e.rotation_euler=(-t*9*(1-f*.8),PI/2*f*.97+wob*.5,A+PI/2)
        [setattr(q.v.outputs[0],'default_value',99.) for q in(D,P,L)]; m=sm(sg(t,0,DUR)); E.at((.3+.25*math.sin(t*2),9.6+1.2*m,.05),(.02,0,.05*math.sin(t*2)),(-.1,-1.),.12+.1*math.sin(t*5)); E.cut.outputs[0].default_value=-9; view((-.9+.5*m,-7.2+.8*m,1.9-.3*m),(0,1.6,1.35),46,(-.05,-1.9,.3),5.6)
    return tick
ROW=[(-1.42,-1.9),(-.47,-2.25),(.47,-2.25),(1.42,-1.9),(-1.15,.5),(0,.35),(1.15,.5)]
def s_next(): # seven are left, and he is choosing
    desk(); props(); C=field([n for n in COLS if n!='brown']); E=Eraser(); c=CUE[0]
    def tick(t):
        s_=math.sin(t*1.9-.6); [C[n].at((x,y,.03*abs(math.sin(t*9+i))),0,t+i,0,0,'fear' if abs((x/1.42)-s_)<.55 or t>c else 'calm',head=.5*s_*(t<c)) for i,(n,(x,y)) in enumerate(zip(C,ROW))]; d=sm(sg(t,c-.35,c+.15)); E.at((.12*s_,10.4-1.1*d,.0),(.03+.16*d,0,-.05*s_),(1.1*s_*(1-d),-1.),talk(t)*(t>c-.1)+.06); m=sm(sg(t,0,DUR)); view((.5*math.sin(t*.55-.6),-9.9+1.3*m,3.2-.3*m),(0,2.4,2.25),45,(0,-1.4,.5),7.)
    return tick
def s_vote(): # the rule, slapped over his mouth
    desk(); props(); C=field([n for n in COLS if n!='brown']); E=Eraser(); c0,c1=CUE; note=emp(); quad([(-2.45,0,-1.37),(2.45,0,-1.37),(2.45,0,1.37),(-2.45,0,1.37)],img('note','note.jpg',.75),parent=note); T0=c0
    def tick(t):
        k=sg(t,T0-.2,T0); E.at((0+.06*math.sin(t*31)*math.exp(-max(0,t-T0)*5)*(t>T0),10.2,.0),(.03,0,.02*math.sin(t*2)),(.9*math.sin(t*2.7),(-1.) if t<c1 else .3),.9 if t<T0 else .4+.12*math.sin(t*13)); note.location=(0,3.55-9*(1-k**1.5),1.62+5.*(1-k)**1.2); note.rotation_euler=(-.03+1.2*(1-k),.05+.02*math.sin(t*2.2)+.5*(1-k),0)
        if t<T0-.2: note.location=OFF
        for i,(n,(x,y)) in enumerate(zip(C,ROW)): u=(t*1.25+i*3/7.)%3; h=max(0,math.sin(min(1,u/.42)*PI)) if u<.42 else 0; C[n].at((x,y,.55*h),0,t+i,0,.16*h*(-1)**i,'mad' if h>0 else 'calm',-.12*h,head=.22*math.sin(t*3+i))
        m=sm(sg(t,0,DUR)); view((.25*math.sin(t*.8),-9.8+.7*m,3.05),(0,2.4,2.2),45,(0,1.4,1.2),9.,0,shake(t,[(T0,.18)]))
    return tick
run()
