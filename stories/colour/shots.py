import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../kit/kit.py')).read())
"""Colour Championship: toy F1 cars on a track drawn on paper, on a real desk. The Eraser hunts whoever is last. Cars drive towards -y, 1 car = 2 units, 28 units = 1 metre."""
PI=math.pi; K=28.
COLS=dict(red='#c80008',blue='#0030e0',green='#008f22',yellow='#ffd800',purple='#5c00c4',orange='#ff7300',pink='#ff1f8c',brown='#4a2008')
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
        s.n=name; s.e=emp(); s.b=emp(s.e); P=s.P=Paint('p_'+name,col); D=s.D=Paint('d_'+name,'#15161b',.5,0,.2); T=s.T=Paint('t_'+name,'#101013',.75,0,0.); L=s.L=Paint('l_'+name,'#f4f1ea',.3); M=Paint('m_'+name,'#b9bec8',.25,1.,0.); s.W=Paint('w_'+name,'#ffffff',.2); s.K=Paint('k_'+name,'#050506',.15); s.all=[P,D,T,L,M,s.W,s.K]; b=s.b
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
    def at(s,p,yaw=0.,t=0.,v=8.,roll=0.,mood='calm',pitch=0.,er=99.):
        s.e.location=p; s.e.rotation_euler=(pitch,roll,yaw); j=.012*math.sin(t*47+p[0]*5); s.b.location=(0,0,j); [setattr(e,'rotation_euler',(-v*t/r,0,0)) for e,r in s.w]; [setattr(q.v.outputs[0],'default_value',er) for q in s.all]; s.h.rotation_euler=(.0,0,.12*math.sin(t*3+p[0]))
        for e,l,q in s.eye: w=1.35 if mood=='fear' else 1.; e.scale=(w,1,w*(1.15 if mood=='fear' else .95)); l.location=(q*.076,-.232,.11 if mood=='fear' else .056); l.rotation_euler=(0,q*{'calm':-.05,'mad':-.42,'fear':.42}[mood],0)
class Eraser: # the hunter: a worn pink eraser as big as a truck, an evil face drawn on it
    W,H,L=4.4,3.,7.6
    def __init__(s):
        s.e=emp(s=1.55); s.trail=quad([(-3.7,0,.006),(3.7,0,.006),(3.7,40,.006),(-3.7,40,.006)],img('blank','blank.png',.75,True)); W,H,L=s.W,s.H,s.L; m=N('rubber'); co=m.coord((1,1,1),False); n=m.noise(co,1.3,5,.6); q=m.noise(co,11.,4,.7); m.l(m.mixc(mask(m,n,.42,.68),hexc('#f07a92'),hexc('#c9536e')),m.b.inputs['Base Color']); m.b.inputs['Roughness'].default_value=.62; m.b.inputs['Subsurface Weight'].default_value=.12; m.b.inputs['Subsurface Scale'].default_value=.15; m.bump(m.math('ADD',m.math('MULTIPLY',n,.7),m.math('MULTIPLY',q,.3)),.5,.12)
        # rounded block, lower front edge rubbed away and dirty
        U,V2=np.meshgrid(np.linspace(0,2*PI,150),np.linspace(-1,1,110)); 
        p=7.; f=lambda a:np.sign(a)*np.abs(a)**(2/p); X=W/2*f(np.cos(U)); Z=H/2+H/2*f(np.sin(U)); Y=L/2*V2; k=(1-np.abs(V2)**14)**(1/6.); X=X*k; Z=H/2+(Z-H/2)*k; wear=np.clip((-V2-.72)/.28,0,1)**2*np.clip(1-Z/1.5,0,1); Z=Z+wear*.75; b=grid(X,Y,Z,m.m,'rub'); b.parent=s.e
        sl=img('sleeve','sleeve.jpg',.55,coat=.15); y0,y1=-2.3,L/2-.35; w,h=W/2+.05,H+.05
        for P,uv in(([(-w,y1,-.02+.05),(-w,y0,.03),(-w,y0,h),(-w,y1,h)],None),([(w,y0,.03),(w,y1,.03),(w,y1,h),(w,y0,h)],None),([(-w,y0,h),(w,y0,h),(w,y1,h),(-w,y1,h)],((0,0),(1,0),(1,1),(0,1)))): quad(P,sl,uv or ((0,0),(1,0),(1,1),(0,1)),s.e)
        s.face=quad([(-1.95,-L/2-.03,.3),(1.95,-L/2-.03,.3),(1.95,-L/2-.03,2.85),(-1.95,-L/2-.03,2.85)],img('face','face.png',.45,True),parent=s.e)
    def at(s,p,r=(0,0,0)): s.e.location=p; s.e.rotation_euler=r; s.trail.location=(p[0],p[1]-3.6,0)
def crumbs(n,c,sp,seed=2): # rolled-up bits of rubber
    rr=random.Random(seed); ms=[metal('cr0','#e88a9c',.8,0.,.1,.2),metal('cr1','#9a8d92',.8,0.,.1,.2),metal('cr2','#d9ced0',.8,0.,.1,.2)]; O=[]
    for i in range(n): l=rr.uniform(.1,.34); r=rr.uniform(.025,.06); o=lathe([(0,-l),(r*.8,-l*.8),(r,0),(r*.7,l*.85),(0,l)],ms[i%3],(c[0]+rr.gauss(0,1)*sp[0],c[1]+rr.gauss(0,1)*sp[1],c[2]+abs(rr.gauss(0,1))*sp[2]+.05),(rr.uniform(1.2,1.9),rr.uniform(-.4,.4),rr.random()*6),8); O.append(o)
    return O
def desk(hdr='reading_room',k=.2,rot=2.2,ex=-.05): # a lamp-lit desk in a dark room
    global EXP; EXP=ex; sky(hdr,k,rot); wd=scanned('oak','black_walnut_veneer_01',.045,'#c79a6c',.35,.3,.35,world=True); plane(-90,90,-60,150,-.03,wd,30); tr=img('track','track.jpg',.7); [quad([(-8,48*i-24,0),(8,48*i-24,0),(8,48*i+24,0),(-8,48*i+24,0)],tr) for i in(-1,0,1)]
    lamp((-9,-7,17),(0,2,0),2.6,6200,'#ffd2a0'); lamp((12,6,14),(0,4,0),6.,2600,'#7fa8ff'); lamp((0,-14,6),(0,0,1),5.,500,'#fff0dd')
def props():
    P=Prop('stationery_supplies',8,K*1.25); P.at((-13.5,25,.0),(0,0,.4)); [Prop('stationery_supplies',i,K*1.3).at(p,r) for i,p,r in((4,(12.5,4,-.2),(0,0,1.35)),(3,(-11.8,2,-.2),(0,0,1.75)),(1,(14.,15,-.9),(0,0,1.9)))]
    b=Prop('book_encyclopedia_set_01',None,K*1.1); b.at((-16,48,0)); Prop('pot_enamel_01',None,K*1.3).at((15,30,0),(0,0,.5)); Prop('desk_lamp_arm_01',None,K*1.1).at((-20,34,0),(0,0,-2.2)); Prop('office_notepads',7,K*1.4).at((-1.5,18,0),(0,0,.3)) if 0 else None; Prop('vintage_stapler',None,K*1.3).at((13.5,-3.5,.37),(0,0,1.1))
def field(names=None): return {n:Car(n,c,i+1) for i,(n,c) in enumerate(COLS.items()) if names is None or n in names}
def s_a(): # the hook: eight colours flat out, the eraser right behind them, brown is last
    desk(); props(); C=field(); E=Eraser(); L=dict(red=(-.72,-3.5),blue=(.62,-2.3),yellow=(-1.35,-.7),green=(1.45,.2),purple=(-.1,.5),orange=(-1.75,2.4),pink=(1.65,3.1),brown=(.05,4.4)); crumbs(90,(0,6.,0),(2.6,1.6,.7))
    def tick(t):
        for i,(n,(x,y)) in enumerate(L.items()): C[n].at((x,y,0),.05*math.sin(i*2.1),t+i,9,0,'fear' if n in('brown','pink') else 'mad')
        E.at((.25,10.6,3.3),(.26,-.09,.05)); look((-.1,-8.3,2.35),(.1,3.2,2.75),50,(-.4,-1.8,.5),7.)
    return tick
def s_b(): # brown is rubbed out
    desk(); props(); C=field(('brown','pink','orange')); E=Eraser(); crumbs(170,(.6,.9,0),(1.1,1.0,.5),5)
    def tick(t): C['brown'].at((.2,-.6,.05),-.22,t,3,-.05,'fear',.05,er=-.1); C['pink'].at((1.75,-2.7,0),.12,t,9,0,'fear'); C['orange'].at((1.9,-5.4,0),.1,t,9,0,'mad'); E.at((.5,5.9,.75),(.12,.03,.05)); look((-2.5,-5.9,2.0),(.35,1.6,1.85),46,(.45,-.8,.5),6.3)
    return tick
def s_c(): # seven are left
    desk(); props(); C=field([n for n in COLS if n!='brown']); E=Eraser(); X=[(-1.35,-1.9),(-.45,-2.2),(.45,-2.2),(1.35,-1.9),(-1.1,.5),(0,.5),(1.1,.5)]
    def tick(t): [C[n].at((x[0]*1.05,x[1],0),0,t+i,0,0,'fear' if i%3==1 else 'calm') for i,(n,x) in enumerate(zip(C,X))]; E.at((0,10.2,.0),(.04,0,0)); look((0,-9.6,3.2),(0,2.4,2.2),44,(0,-1.4,.5),7.)
    return tick
run()
