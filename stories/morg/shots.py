import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../kit/kit.py')).read())
"""Morg, the giant who eats towns, and Ash. The street runs along y; Ash stands near y=0, the giant leans over the houses from behind. GS = his size (head about 2 units wide)."""
PI=math.pi; AS=1.0; HX=1.
# ---- what he is made of
def skin(name,scale=.5,crack=2.,hot=7.,tint='#7d7680'):
    m=N(name); co=m.coord((1,1,1),False); A=scan(m,'rock_face_03',m.coord((scale,)*3,False),.35); warp=m.noise(co,2.6,6,.6); w=m.n('VectorMath'); w.operation='ADD'; m.l(co,w.inputs[0]); sc_=m.n('VectorMath'); sc_.operation='SCALE'; sc_.inputs[3].default_value=.32; n2=m.n('TexNoise'); n2.inputs['Scale'].default_value=2.4; n2.inputs['Detail'].default_value=5; m.l(co,n2.inputs['Vector']); m.l(n2.outputs[1],sc_.inputs[0]); m.l(sc_.outputs[0],w.inputs[1])
    v=m.n('TexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=crack; m.l(w.outputs[0],v.inputs['Vector']); d=v.outputs['Distance']; where=mask(m,m.noise(co,.95,3,.5),.47,.6); th=m.math('SUBTRACT',1.,rng01(m,d,.004,.05)); hot_=m.math('MULTIPLY',th,where); core_=m.math('MULTIPLY',m.math('SUBTRACT',1.,rng01(m,d,.0,.022)),where)
    c=m.mixc(1.,A['diff'],hexc(tint),'MULTIPLY'); c=m.mixc(m.math('MULTIPLY',m.math('SUBTRACT',1.,rng01(m,d,.0,.09)),.85),c,hexc('#0b090c')); m.l(c,m.b.inputs['Base Color']); m.b.inputs['Roughness'].default_value=.62; m.l(m.mixc(core_,hexc('#ff2203'),hexc('#ff8a1e')),m.b.inputs['Emission Color']); m.l(m.math('MULTIPLY',hot_,hot),m.b.inputs['Emission Strength']); m.bump(m.math('ADD',m.math('MULTIPLY',rng01(m,d,.0,.12),.6),m.math('MULTIPLY',A['disp'],.55)),1.,.09); return m.m
def part(name,mat,parent): z=np.load(f'{B}/{name}.npz'); me=bpy.data.meshes.new(name); me.from_pydata(z['v'].tolist(),[],z['t'].tolist()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=obj(name,me,mat); o.parent=parent; return o
def emp(p=None,loc=(0,0,0),rot=(0,0,0),s=1.): e=bpy.data.objects.new('e',None); COL.objects.link(e); e.parent=p; e.location=loc; e.rotation_euler=rot; e.scale=(s,)*3; return e
def tube(pts,rad,mat,parent,seg=28,rib=0.,n=140): # a tapering horn or claw along a smooth path
    p=np.array(pts,float); u=np.linspace(0,1,n); k=np.linspace(0,1,len(p)); from scipy.interpolate import CubicSpline; C=CubicSpline(k,p)(u); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; a=np.cross(T,[.3,.2,1.]); a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(T,a); r=np.interp(u,np.linspace(0,1,len(rad)),rad)*(1+rib*np.abs(np.sin(u*46))**.5*(1-u*.7)); th=np.linspace(0,2*PI,seg+1)
    X=C[:,None]+r[:,None,None]*(np.cos(th)[None,:,None]*a[:,None]+np.sin(th)[None,:,None]*b[:,None]); o=grid(X[...,0],X[...,1],X[...,2],mat,'tube'); o.parent=parent; return o
def bone(name,a,b,rough=.4): m=N(name); co=m.coord((1,1,1),False); m.l(m.mixc(mask(m,m.noise(co,7.,7,.65),.35,.68),hexc(a),hexc(b)),m.b.inputs['Base Color']); m.b.inputs['Roughness'].default_value=rough; m.bump(m.noise(co,22.,6,.6),.5,.02); return m.m
class Giant:
    def __init__(s,loc,size,rot=(0,0,0),bells=True):
        s.root=emp(None,loc,rot,size); SK=skin('skin'); s.body=part('body',SK,s.root); s.head=emp(s.root); part('head',SK,s.head); s.jaw=emp(s.head,(0,.2,-.25)); j=part('jaw',SK,s.jaw); j.location=(0,-.2,.25); TH=bone('teeth','#d8c493','#6b4a2a'); HO=bone('horn','#2a2228','#7a6a5c',.45); rr=random.Random(5)
        for up in(1,-1): # crooked teeth along both jaws
            for k in range(13):
                a=(k-6)/6*1.12; x,y=.53*math.sin(a),-.42-.6*math.cos(a)+(.0 if up>0 else .06); L=rr.uniform(.16,.3)*(1.45 if abs(k-6) in(2,3) else 1)*(1 if up>0 else .9); z=-.42 if up>0 else -.47; q=s.head if up>0 else s.jaw; o=(0,0,0) if up>0 else (0,-.2,.25); b=(x+o[0],y+o[1],z+o[2]+.07*up); tip=(b[0]*1.02+rr.uniform(-.03,.03),b[1]-.05,b[2]-L*up); m_=[(p_+q_)/2 for p_,q_ in zip(b,tip)]; tube([b,(m_[0],m_[1]-.035,m_[2]),tip],[.085,.066,.004],TH,q,14,0,24)
        EY=N('eye'); co=EY.coord((1,1,1),False); EY.l(EY.mixc(mask(EY,EY.noise(co,9.,5,.6),.35,.7),hexc('#ff2602'),hexc('#ff9a1e')),EY.b.inputs['Emission Color']); EY.b.inputs['Emission Strength'].default_value=13; s.eyes=[]
        for q in(-1,1):
            e=emp(s.head,(q*.42,-.80,-.0),(0,q*.5,0)); o=lathe([(0,-.12),(.09,-.1),(.17,-.04),(.18,.02),(.12,.08),(0,.11)],EY.m,(0,0,0),(PI/2,0,0),32,e); o.scale=(1.15,.55,1.); o=lathe([(0,-.004),(.03,0),(.03,.012),(0,.02)],HOLE_,(-q*.02,-.125,0),(PI/2,0,0),20,e); o.scale=(.55,2.6,1.); l=bulb((0,0,0),0,'#ff5a1a',.1); l.parent=s.head; l.location=(q*.4,-1.35,.05); s.eyes.append(l)
            tube([(q*.66,-.02,1.0),(q*1.12,.05,1.5),(q*1.72,-.06,1.62),(q*2.06,-.42,1.3),(q*1.98,-.8,.98)],[.3,.27,.21,.13,.012],HO,s.head,30,.11); tube([(q*.32,-.28,.98),(q*.44,-.5,1.45),(q*.42,-.86,1.72)],[.17,.095,.006],HO,s.head,20,.08,60); tube([(q*.86,-.12,-.05),(q*1.2,-.1,-.2),(q*1.42,-.3,-.5)],[.12,.08,.006],HO,s.head,18,.06,50)
        s.mouth=bulb((0,0,0),0,'#ff4a10',.3); s.mouth.parent=s.head; s.mouth.location=(0,-.45,-.62); TG=skin('tongue',.8,3.,30.,'#5a2a26'); lathe([(0,-.1),(.3,-.08),(.42,0),(.3,.07),(0,.1)],TG,(0,-.22,-.42),(0,0,0),30,s.jaw)
        s.bells=[]; BR=metal('bell','#a8762e',.32,1.,.35,.2); IR=metal('chain','#4a4648',.45,1.,.3,.1)
        if bells:
            for q,(x,y,z,L,k) in enumerate([(-1.95,-.38,1.2,.42,.3),(1.98,-.36,1.2,.5,.34),(-1.5,-.02,1.42,.62,.24),(1.42,.0,1.42,.55,.22)]): # one bell for every town he ate
                e=emp(s.head,(x,y,z)); s.bells.append(e); curve([[(0,0,-L*i/5) for i in range(6)]],.014,IR).parent=e; [lathe([(.016,-.0),(.034,.0),(.034,.016),(.016,.016)],IR,(0,0,-L*(i+.5)/7),(PI/2*(i%2),PI/2,0),12,e) for i in range(7)]; lathe([(0,0),(k*.18,-.01),(k*.34,-.06*k),(k*.42,-.3*k),(k*.5,-.8*k),(k*.72,-1.12*k),(k*.8,-1.25*k),(k*.7,-1.25*k),(k*.42,-.8*k),(0,-.2*k)],BR,(0,0,-L),(0,0,0),40,e); lathe([(0,-.07*k),(.1*k,0),(0,.1*k)],IR,(0,0,-L-1.3*k),(0,0,0),14,e)
        s.sk=SK; s.ho=HO
    def at(s,t,open_=.1,turn=(0,0,0),eyes=1.,fire=1.): s.jaw.rotation_euler=(open_,0,0); s.head.rotation_euler=(turn[0],turn[1],turn[2]); [setattr(l.data,'energy',eyes*(1+.12*math.sin(t*23))) for l in s.eyes]; s.mouth.data.energy=fire*(1+.2*math.sin(t*17)); [setattr(b,'rotation_euler',(.12*math.sin(t*2.1+i),.16*math.sin(t*1.7+i*2),0)) for i,b in enumerate(s.bells)]
class Hand: # q=1 right, -1 left; curl per finger 0..1
    def __init__(s,sk,ho,size,q=1):
        s.e=emp(None,(0,0,0),(0,0,0),size); part('palm',sk,s.e); s.f=[]
        for i,(x,k) in enumerate([(-.44,.86),(-.15,1.),(.15,1.02),(.44,.9)]):
            a=emp(s.e,(x,-.04,-.5),(0,0,0),k); part('fin0',sk,a); b=emp(a,(0,0,-.5)); part('fin1',sk,b); c=emp(b,(0,0,-.42)); part('fin2',sk,c); tube([(0,-.02,-.2),(0,.0,-.42),(0,.09,-.62)],[.1,.075,.004],ho,c,16,.04,40); s.f.append((a,b,c,x))
        a=emp(s.e,(-.5*q,-.06,.12),(0,0,0),.95); part('fin0',sk,a); b=emp(a,(0,0,-.5)); part('fin2',sk,b); tube([(0,-.02,-.2),(0,.0,-.42),(0,.09,-.6)],[.1,.075,.004],ho,b,16,.04,40); s.th=(a,b,q)
    def at(s,p,r,curl=.5,spread=.1): s.e.location=p; s.e.rotation_euler=r; [(setattr(a,'rotation_euler',(curl*1.1,x*spread*1.6,0)),setattr(b,'rotation_euler',(curl*1.35,0,0)),setattr(c,'rotation_euler',(curl*1.0,0,0))) for a,b,c,x in s.f]; a,b,q=s.th; a.rotation_euler=(curl*.7,.75*q,0); b.rotation_euler=(curl*1.1,0,0)
HOLE_=N('hole'); HOLE_.b.inputs['Base Color'].default_value=(.004,.0,.0,1); HOLE_=HOLE_.m
# ---- the town
WAL=scanned('wl','stone_wall',.42,'#a99c92',.9,.7,world=True); ROO=scanned('rf','roof_slates_02',.42,'#6d7482',.7,.8); WIN=glow('win','#ff8a2a',3.2); DARK=glow('dk','#1a0f0a',.05)
def house(x,y,rz=0.,s=1.,w=4.6,d=4.4,h=4.2,g=2.3,lit=1.,top_=True):
    e=emp(None,(x,y,0),(0,0,rz),s); a,b=w/2,d/2; me=bpy.data.meshes.new('house'); me.from_pydata([(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0),(-a,-b,h),(a,-b,h),(a,b,h),(-a,b,h),(0,-b,h+g),(0,b,h+g)],[],[(0,1,5,8,4),(2,3,7,9,6),(1,2,6,5),(3,0,4,7)]); obj('house',me,WAL).parent=e; ln=math.hypot(a,g); an=math.atan2(g,a)
    if top_: [box((ln+.6,d+.7,.16),ROO,(q*(a/2+.12),0,h+g/2),(0,q*an,0),parent=e) for q in(-1,1)]; box((.7,.7,1.7),WAL,(a*.5,.6,h+g*.8),parent=e)
    box((.95,.12,2.1),OLD,(-.9,-b-.03,1.05),parent=e); rr=random.Random(int(x*7+y*3))
    for wx,wz in((.95,1.6),(-1.1,3.35),(1.05,3.35),(0,h+.75)):
        L=rr.random()<.75*lit; box((.74,.05,.95),WIN if L else DARK,(wx,-b-.02,wz),parent=e); [box((.09,.1,1.12),OAK,(wx+k,-b-.06,wz),parent=e) for k in(-.42,0,.42)]; [box((.96,.1,.09),OAK,(wx,-b-.06,wz+k),parent=e) for k in(-.52,0,.52)]
    [box((.05,.74,.95),WIN if rr.random()<.7*lit else DARK,(-q*a-q*.02*-1,wy,wz),parent=e) for q in(1,-1) for wy in(-1.,1.) for wz in(1.7,3.3)]; [box((w+.1,.12,.16),OAK,(0,-b-.04,k),parent=e) for k in(2.6,h)]; return e
def embers(n,seed,vol,mat): rr=random.Random(seed); return [(rr.uniform(vol[0],vol[1]),rr.uniform(vol[2],vol[3]),rr.uniform(vol[4],vol[5]),rr.uniform(0,9),lathe([(0,-.5),(.5,0),(0,.5)],mat,(0,0,-50),(0,0,0),6)) for _ in range(n)]
def fly_(E_,t,size,v=1.2,top__=9.): [(setattr(o,'location',(x+.3*math.sin(t*1.7+q),y,.05+(z+v*t*(.6+.1*q))%top__)),setattr(o,'scale',(size*(.4+.1*q),)*3)) for x,y,z,q,o in E_]
def ribbon(p,t,L=1.5,w=.17,wind=(1.,.35),mat=None,ph=0.): # the scarf's tail in the wind
    u,v=np.meshgrid(np.linspace(0,1,50),np.linspace(-1,1,6),indexing='ij'); k=u**1.1; X=p[0]+L*k*wind[0]+.05*np.sin(u*9-t*9+ph)*u; Y=p[1]+.02+.16*np.sin(u*7-t*8+ph)*u+v*.03; Z=p[2]+L*k*wind[1]+.17*np.sin(u*6.5-t*8.5+ph)*u+v*w*(.75+.5*u); return cloth_grid(X,Y,Z,mat)
SCARF=paintmat('scarf','#c01d1d',.8,0.,.05,.1)
class Blade: # a broken sword that grows a blade of light
    def __init__(s,k=1.): s.e=e=emp(None,(0,0,0),(0,0,0),k); GL=glow('blade','#ffb42e',7.); CO=glow('bladec','#fff0c4',30.); q=[(-.0,1.75),(.085,1.5),(.1,.22),(-.1,.22),(-.085,1.5)]; me=bpy.data.meshes.new('bl'); th=.02; vs=[(x,-th,z) for x,z in q]+[(x,th,z) for x,z in q]; n=len(q); me.from_pydata(vs,[],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]); obj('bl',me,GL).parent=e; box((.07,.06,1.25),CO,(0,0,.82),parent=e); box((.42,.09,.075),metal('grd','#c98f2e',.25,1.),(0,0,.17),parent=e); beam((0,0,-.22),(0,0,.15),.065,.065,wood('grip','#3a1c0f','#6a3a20','#8a5a30',.5,.3),.02,e); s.l=bulb((0,0,0),60,'#ffc566',.25); s.l.parent=e; s.l.location=(0,-.25,.9)
    def at(s,p,r): s.e.location=p; s.e.rotation_euler=r
def night(ex=.25,moon=(.35,-.9,.55)):
    global EXP; EXP=ex; sky('rogland_moonlit_night',.16,1.,(moon,.55,'#8fb0ff',.02)); co=scanned('cob','cobblestone_03',.38,'#8a8d99',.42,1.,.55,world=True); plane(-30,30,-14,60,0,co,200,.16,3); hz=mistmat('#5a4038',.34,.5); [card((x,y,z),w,h,hz) for x,y,z,w,h in[(0,9.5,2.2,40,6),(0,24,6,70,18)]]
FIRE=glow('ember','#ff7a1e',26.)
def warrior(E=1.5): # the light warriors shine by themselves
    for n,m in MATS.items():
        if n[0]=='l' and n[1].isdigit(): T=m.node_tree; em=next(x for x in T.nodes if x.type=='EMISSION'); em.inputs[1].default_value=E; mx=T.nodes.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[2].default_value=hexc('#ff9a12'); T.links.new(em.inputs[0].links[0].from_socket,mx.inputs[1]); T.links.new(mx.outputs[0],em.inputs[0])
def town(n=5): return [house(q*(5.15+.12*(i%2)),2.6+5.3*i,-.07*q+.05*(i%2),1.+.06*i,lit=1-.13*i) for i in range(n) for q in(-1,1)]
def rubble(n=40,y0=-2,y1=9): rr=random.Random(3); [put('rock_07',(rr.uniform(-3,3),rr.uniform(y0,y1),0),rr.uniform(.3,1.6),rr=rr) for _ in range(n)]
def s_street(): # he leans over the last street; one boy stands in the way
    night(.35); town(2); rubble(); g=Giant((.25,15.5,10.9),4.2,(.27,0,.05)); h2=Hand(g.sk,g.ho,1.75,-1); a=Act(['a_back','a_back2'],(-.1,-.4,0),AS); bl=Blade(.8); E_=embers(320,4,(-6,6,-4,12,0,9),FIRE); lamp((0,12,.6),(0,16,9),7.,1500,'#ff5a1a'); lamp((-10,19,19),(.3,15,12),5.,9000,'#7fa2ff'); lamp((11,20,16),(.3,15,12),5.,3500,'#7fa2ff'); lamp((5,-3,6),(0,1,0),3.,200,'#8fb0ff'); lamp((-3,-5,4),(0,0,1),2.,90,'#ffb27a')
    def tick(t):
        g.at(t,.34+.05*math.sin(t*3),(.05+.06*math.sin(t*1.3),.04*math.sin(t),.05*math.sin(t*.9)),420,1300); h2.at((-2.95,4.75,4.75),(-.75,-.25,.3),.42,.3); a.at(t,'a_back',hop=0,sq=.008); bl.at((.31,-.47,.62),(0,2.45,0)); [ribbon((.1,-.33,1.12),t,1.5,.13,(-1.,.22+.1*q),SCARF,q*1.7) for q in(0,1)]; fly_(E_,t,.036); look(V((.3,-7.3,.75)),(.1,6.,4.7),49,(0,-.4,1),7.)
    return tick
def s_rise(): # every follower becomes a warrior of light
    night(.3); town(3); rubble(26,-1,8); a=Act(['a_raise','a_grit'],(0,-1.1,0),AS); bl=Blade(.92); rr=random.Random(9); W=[]
    for r in range(7):
        for k in range(-3-r//2,4+r//2): i=rr.randrange(3); W.append((Act([f'l{i}_grit',f'l{i}_raise'],(k*.82+(r%2)*.41+rr.uniform(-.08,.08),.7+r*.95+rr.uniform(-.1,.1),0),AS*.92),i,rr.random()*6))
    warrior(1.15); SP=glow('spear','#ffb22e',5.); SR=[emp() for _ in W]; [(box((.035,.035,1.9),SP,(0,0,.5),parent=e),lathe([(0,0),(.06,.03),(0,.32)],SP,(0,0,1.44),(0,0,0),4,e)) for e in SR]; G_=glow('spark','#ffcf6a',22.); E_=embers(420,5,(-5,5,-3,9,0,8),G_); lamp((0,5,7),(0,1,1),5.,420,'#ffbe5a'); lamp((-4,-5,4),(0,-1,1),2.,120,'#ffd9a0'); lamp((5,8,8),(0,2,1),3.,700,'#7fa2ff')
    def tick(t):
        a.at(t,'a_raise',hop=0,sq=.01); bl.at((.51,-1.16,1.42),(0,.32,0)); [(w.at(t,f'l{i}_grit',hop=.06),setattr(e,'location',w.o.location+V((.31,-.02,.62)))) for (w,i,q),e in zip(W,SR)]; [ribbon((-.1,-1.0,1.12),t,1.4,.13,(-1.,.25+.1*q),SCARF,q*1.7) for q in(0,1)]; fly_(E_,t,.03,1.6); look(V((-.25,-5.6,1.0)),(.02,0,1.62),43,(0,-1.1,1.1),3.5)
    return tick
def s_face(): # nose to nose
    night(.3); g=Giant((0,3.2,2.75),1.5,(.12,0,.0)); E_=embers(300,6,(-3,3,-3,6,0,6),FIRE); lamp((0,1.3,-.6),(0,2.6,2),2.5,120,'#ff5a1a'); lamp((-4.5,5,6.5),(0,3,3),2.5,1100,'#7fa2ff'); lamp((4.5,5.5,5.5),(0,3,3),2.5,600,'#7fa2ff'); lamp((1.5,-3,5.),(0,2.4,3),1.5,45,'#ffb27a')
    def tick(t): g.at(t,.5,(.1,.05*math.sin(t),.12),40,160); fly_(E_,t,.02); look(V((.3,-1.75,2.05)),(.0,2.4,2.95),56,(0,1.9,2.9),4.)
    return tick
run()
