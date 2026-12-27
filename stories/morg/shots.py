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
def tube(pts,rad,mat,parent,seg=28,rib=0.,n=140,part_=(0,1)): # a tapering horn or claw along a smooth path
    p=np.array(pts,float); u=np.linspace(*part_,n); k=np.linspace(0,1,len(p)); C=np.stack([np.polyval(np.polyfit(k,p[:,i],len(p)-1),u) for i in range(3)],1); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; a=np.cross(T,[.3,.2,1.]); a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(T,a); r=np.interp(u,np.linspace(0,1,len(rad)),rad)*(1+rib*np.abs(np.sin(u*46))**.5*(1-u*.7)); th=np.linspace(0,2*PI,seg+1)
    X=C[:,None]+r[:,None,None]*(np.cos(th)[None,:,None]*a[:,None]+np.sin(th)[None,:,None]*b[:,None]); o=grid(X[...,0],X[...,1],X[...,2],mat,'tube'); o.parent=parent; return o
def bone(name,a,b,rough=.4): m=N(name); co=m.coord((1,1,1),False); m.l(m.mixc(mask(m,m.noise(co,7.,7,.65),.35,.68),hexc(a),hexc(b)),m.b.inputs['Base Color']); m.b.inputs['Roughness'].default_value=rough; m.bump(m.noise(co,22.,6,.6),.5,.02); return m.m
class Giant:
    def __init__(s,loc,size,rot=(0,0,0),bells=True,cut=None): # cut: his right horn is in two pieces, the end one hangs on s.tip
        s.root=emp(None,loc,rot,size); SK=skin('skin'); s.body=part('body',SK,s.root); s.head=emp(s.root); part('head',SK,s.head); s.jaw=emp(s.head,(0,.2,-.25)); s.tip=emp(s.head); s.ee=[]; j=part('jaw',SK,s.jaw); j.location=(0,-.2,.25); TH=bone('teeth','#d8c493','#6b4a2a'); HO=bone('horn','#2a2228','#7a6a5c',.45); rr=random.Random(5)
        for up in(1,-1): # crooked teeth along both jaws
            for k in range(13):
                a=(k-6)/6*1.12; x,y=.53*math.sin(a),-.42-.6*math.cos(a)+(.0 if up>0 else .06); L=rr.uniform(.16,.3)*(1.45 if abs(k-6) in(2,3) else 1)*(1 if up>0 else .9); z=-.42 if up>0 else -.47; q=s.head if up>0 else s.jaw; o=(0,0,0) if up>0 else (0,-.2,.25); b=(x+o[0],y+o[1],z+o[2]+.07*up); tip=(b[0]*1.02+rr.uniform(-.03,.03),b[1]-.05,b[2]-L*up); m_=[(p_+q_)/2 for p_,q_ in zip(b,tip)]; tube([b,(m_[0],m_[1]-.035,m_[2]),tip],[.085,.066,.004],TH,q,14,0,24)
        EY=N('eye'); co=EY.coord((1,1,1),False); EY.l(EY.mixc(mask(EY,EY.noise(co,9.,5,.6),.35,.7),hexc('#ff2602'),hexc('#ff9a1e')),EY.b.inputs['Emission Color']); EY.b.inputs['Emission Strength'].default_value=13; s.eyes=[]
        for q in(-1,1):
            e=emp(s.head,(q*.42,-.80,-.0),(0,q*.5,0)); s.ee.append(e); o=lathe([(0,-.12),(.09,-.1),(.17,-.04),(.18,.02),(.12,.08),(0,.11)],EY.m,(0,0,0),(PI/2,0,0),32,e); o.scale=(1.15,.55,1.); o=lathe([(0,-.004),(.03,0),(.03,.012),(0,.02)],HOLE_,(-q*.02,-.125,0),(PI/2,0,0),20,e); o.scale=(.55,2.6,1.); l=bulb((0,0,0),0,'#ff5a1a',.1); l.parent=s.head; l.location=(q*.4,-1.35,.05); s.eyes.append(l)
            HP=[(q*.66,-.02,1.0),(q*1.12,.05,1.5),(q*1.72,-.06,1.62),(q*2.06,-.42,1.3),(q*1.98,-.8,.98)]; HR_=[.3,.27,.21,.13,.012]; ([tube(HP,HR_,HO,s.head,30,.11)] if not cut or q<0 else [tube(HP,HR_,HO,s.head,30,.11,70,(0,.4)),tube(HP,HR_,HO,s.tip,30,.11,90,(.4,1))]); tube([(q*.32,-.28,.98),(q*.44,-.5,1.45),(q*.42,-.86,1.72)],[.17,.095,.006],HO,s.head,20,.08,60); tube([(q*.86,-.12,-.05),(q*1.2,-.1,-.2),(q*1.42,-.3,-.5)],[.12,.08,.006],HO,s.head,18,.06,50)
        s.mouth=bulb((0,0,0),0,'#ff4a10',.3); s.mouth.parent=s.head; s.mouth.location=(0,-.45,-.62); TG=skin('tongue',.8,3.,30.,'#5a2a26'); lathe([(0,-.1),(.3,-.08),(.42,0),(.3,.07),(0,.1)],TG,(0,-.22,-.42),(0,0,0),30,s.jaw)
        s.bells=[]; BR=metal('bell','#a8762e',.32,1.,.35,.2); IR=metal('chain','#4a4648',.45,1.,.3,.1)
        if bells:
            for q,(x,y,z,L,k) in enumerate([(-1.95,-.38,1.2,.42,.3),(1.98,-.36,1.2,.5,.34),(-1.5,-.02,1.42,.62,.24),(1.42,.0,1.42,.55,.22)]): # one bell for every town he ate
                e=emp(s.tip if cut and q in(1,3) else s.head,(x,y,z)); s.bells.append(e); curve([[(0,0,-L*i/5) for i in range(6)]],.014,IR).parent=e; [lathe([(.016,-.0),(.034,.0),(.034,.016),(.016,.016)],IR,(0,0,-L*(i+.5)/7),(PI/2*(i%2),PI/2,0),12,e) for i in range(7)]; lathe([(0,0),(k*.18,-.01),(k*.34,-.06*k),(k*.42,-.3*k),(k*.5,-.8*k),(k*.72,-1.12*k),(k*.8,-1.25*k),(k*.7,-1.25*k),(k*.42,-.8*k),(0,-.2*k)],BR,(0,0,-L),(0,0,0),40,e); lathe([(0,-.07*k),(.1*k,0),(0,.1*k)],IR,(0,0,-L-1.3*k),(0,0,0),14,e)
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
    def __init__(s,k=1.): s.e=e=emp(None,(0,0,0),(0,0,0),k); GL=glow('blade','#ffb42e',7.); CO=glow('bladec','#fff0c4',30.); q=[(-.0,1.75),(.085,1.5),(.1,.22),(-.1,.22),(-.085,1.5)]; me=bpy.data.meshes.new('bl'); th=.02; vs=[(x,-th,z) for x,z in q]+[(x,th,z) for x,z in q]; n=len(q); me.from_pydata(vs,[],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]); s.g=g=emp(e,(0,0,.2)); o=obj('bl',me,GL); o.parent=g; o.location=(0,0,-.2); box((.07,.06,1.25),CO,(0,0,.62),parent=g); q=[(-.075,.17),(.075,.17),(.075,.62),(.045,.5),(.02,.72),(-.02,.55),(-.05,.66),(-.075,.58)]; n=len(q); me=bpy.data.meshes.new('stub'); me.from_pydata([(x,-.012,z) for x,z in q]+[(x,.012,z) for x,z in q],[],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]); obj('stub',me,metal('steel','#aab2c4',.3,1.,.1,.3)).parent=e; box((.42,.09,.075),metal('grd','#c98f2e',.25,1.),(0,0,.17),parent=e); beam((0,0,-.22),(0,0,.15),.065,.065,wood('grip','#3a1c0f','#6a3a20','#8a5a30',.5,.3),.02,e); s.l=bulb((0,0,0),60,'#ffc566',.25); s.l.parent=e; s.l.location=(0,-.25,.9)
    def at(s,p,r,k=1.): s.e.location=p; s.e.rotation_euler=r; s.g.scale=(max(k,.001)**.5,1 if k>.01 else .001,max(k,.001)); s.l.data.energy=60*k
def night(ex=.25,moon=(.35,-.9,.55)):
    global EXP; EXP=ex; sky('rogland_moonlit_night',.16,1.,(moon,.55,'#8fb0ff',.02)); co=scanned('cob','cobblestone_03',.38,'#8a8d99',.42,1.,.55,world=True); plane(-30,30,-14,60,0,co,200,.16,3); hz=mistmat('#5a4038',.34,.5); [card((x,y,z),w,h,hz) for x,y,z,w,h in[(0,9.5,2.2,40,6),(0,24,6,70,18)]]
FIRE=glow('ember','#ff7a1e',26.)
def warrior(E=1.5): # the light warriors shine by themselves
    for n,m in MATS.items():
        if n[0]=='l' and n[1].isdigit(): T=m.node_tree; em=next(x for x in T.nodes if x.type=='EMISSION'); em.inputs[1].default_value=E; mx=T.nodes.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[2].default_value=hexc('#ff9a12'); T.links.new(em.inputs[0].links[0].from_socket,mx.inputs[1]); T.links.new(mx.outputs[0],em.inputs[0])
def town(n=5,a=0): return [house(q*(5.15+.12*(i%2)),2.6+5.3*i,-.07*q+.05*(i%2),1.+.06*max(i,0),lit=1-.13*max(i,0)) for i in range(a,n) for q in(-1,1)]
def rubble(n=40,y0=-2,y1=9): rr=random.Random(3); [put('rock_07',(rr.uniform(-3,3),rr.uniform(y0,y1),0),rr.uniform(.3,1.6),rr=rr) for _ in range(n)]
ENV=SH.get('env',[]); talk=lambda t:ENV[min(len(ENV)-1,max(0,int(t*30)))] if ENV else 0.
pop=lambda u:0. if u<=0 else 1. if u>=1 else 1+2.2*(u-1)**3+1.2*(u-1)**2 # comes in with a little overshoot
class Bits: # pieces thrown from c at t0: wreckage (g pulls it down) or sparks of light
    def __init__(s,c,t0,n=40,sp=3.,up=4.,size=.12,mats=None,g=9.8,life=9.,seed=1,to=(0,0,0)): s.c,s.t0,s.g,s.life=V(c),t0,g,life; rr=random.Random(seed); mats=mats or [WAL,OAK,ROO,WAL]; q=lambda:size*rr.uniform(.35,1.5); s.o=[(box((q(),q()*.6,q()),mats[i%len(mats)],(0,0,-60)),V((rr.gauss(0,1)*sp+to[0],rr.gauss(0,.6)*sp+to[1],rr.uniform(.1,1.1)*up+to[2])),V((rr.uniform(-9,9),rr.uniform(-9,9),rr.uniform(-9,9)))) for i in range(n)]
    def at(s,t):
        u=t-s.t0
        for o,v,w in s.o: o.location=OFF if not 0<u<s.life else s.c+v*u+V((0,0,-s.g/2*u*u)); o.rotation_euler=w*u; o.scale=(max(.01,1-max(0,u)/s.life),)*3
def number(txt,h,mat,depth=.16):
    c=bpy.data.curves.new('num','FONT'); c.body=txt; c.font=bpy.data.fonts.load(B+'/font.ttf',check_existing=True); c.size=h/.7; c.extrude=depth; c.bevel_depth=.025; c.bevel_resolution=4; c.align_x='CENTER'; o=bpy.data.objects.new('num',c); COL.objects.link(o); c.materials.append(mat); e=emp(); o.parent=e; o.rotation_euler=(PI/2,0,0); return e
GOLD=metal('gold5','#ffc23a',.16,1.,.0,.03); GOLD.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=hexc('#ffa014'); GOLD.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.55
def moonlit(c,k=1.): lamp((-10,c[1]+4,19),c,5.,9000*k,'#7fa2ff'); lamp((11,c[1]+5,16),c,5.,3500*k,'#7fa2ff')
def slab(k=1): lamp((5,-3,6),(0,1,0),3.,200*k,'#8fb0ff'); lamp((-3,-5,4),(0,0,1),2.,90*k,'#ffb27a')
class Fire: # flames running up a blade held at p, pointing along d
    def __init__(s,n=110,seed=4): rr=random.Random(seed); M=[glow('f0','#ff5200',1.2),glow('f1','#ff8c00',2.),glow('f2','#ffcc20',3.2)]; [setattr(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'],'default_value',(0,0,0,1)) for m in M]; s.o=[(lathe([(0,-.25),(.16,-.12),(.2,.05),(.12,.4),(0,.95)],M[i%3],(0,0,-50),(0,0,0),10),rr.random(),rr.uniform(.2,1.95),rr.uniform(-1,1),rr.uniform(-1,1),rr.uniform(.7,1.4)) for i in range(n)]; s.l=bulb((0,0,0),0,'#ff7a22',.4)
    def at(s,t,p,d,k,sc_=1.):
        d=V(d).normalized(); s.l.location=V(p)+d*1.1+V((0,-.5,0)); s.l.data.energy=420*k*(1+.25*math.sin(t*31))
        for o,ph,a,x,y,z in s.o: u=(t*2.3*z+ph)%1; o.location=OFF if a/1.95>k*1.05 else V(p)+d*a*sc_+V((x*.1+.14*math.sin(u*5+ph*9)*u,y*.06-.03,.62*u))*sc_; q=.34*sc_*math.sin(min(1,u*4+.15)*1.57)*(1-u)**.8; o.scale=(q,q,q*1.6)
class Army: # rows of warriors with spears: L = [(x, y, when it appears)]
    def __init__(s,L,k=.92,poses=('grit','raise'),E=1.15,spears=True):
        rr=random.Random(9); s.w=[]; SP=glow('spear','#ffb22e',5.)
        for x,y,t0 in L:
            i=rr.randrange(3); e=emp()
            if spears: box((.035,.035,1.9),SP,(0,0,.5),parent=e); lathe([(0,0),(.06,.03),(0,.32)],SP,(0,0,1.44),(0,0,0),4,e)
            s.w.append([Act([f'l{i}_{q}' for q in poses],(x,y,0),k),i,t0,e,rr.random()])
        warrior(E)
    def at(s,t,pose='grit',hop=.06,d=(0,0,0),lean=0.,rate=7.,low=0.):
        for a,i,t0,e,q in s.w:
            a.at(t,f'l{i}_{pose}',hop=hop,d=d,lean=lean,rate=rate); u=pop((t-t0)/.24); a.o.scale=[x*max(u,.001) for x in a.o.scale]
            if u<=0: a.o.location=OFF
            e.location=a.o.location+V((.31,-.02,.62)); e.rotation_euler=(low*(1+.1*math.sin(t*9+q*9)),0,0); e.scale=(max(u,.001),)*3
def ranks(n,dx=.62,x0=3.6,y0=.7,dy=.75,when=lambda r,q:-9.): # n warriors, filling row after row
    rr=random.Random(9); L=[]; r=0
    while len(L)<n:
        x=-x0+(r%2)*dx/2
        while x<=x0 and len(L)<n: L.append((x+rr.uniform(-.07,.07),y0+r*dy+rr.uniform(-.1,.1),when(r,rr.random()))); x+=dx
        r+=1
    return L
# ---- the little town he is eating, seen from its own street
HB=(0,.35); JAW0,ROOT0=.95,(0,2.75,3.95) # where he hangs over the last house: the last picture runs into the first one
def mini():
    night(.3); g=Giant((0,3.2,2.75),1.5,(.12,0,0)); [house(x+.16*(r%2),y,.06*((r+k)%3-1),.2,lit=.9) for r,y in enumerate((-1.1,.45,1.8)) for k,x in enumerate((-3.1,-2.1,-1.12,1.12,2.1,3.1)) if not(r==0 and abs(x)<1.5)]; h=house(HB[0],HB[1],0,.21,lit=2.); GT=emp(None,(0,-.75,0)); [box((.055,.055,1.5),OAK,(q*.72,0,.75),parent=GT) for q in(-1,1)]; box((1.62,.05,.3),OAK,(0,-.02,1.3),parent=GT); T_=number('YOUR TOWN',.17,GOLD,.012); T_.children[0].data.bevel_depth=.004; T_.parent=GT; T_.location=(0,-.06,1.215); h=(h,GT); lamp((0,1.3,-.2),(0,2.6,2),2.5,120,'#ff5a1a'); lamp((-4.5,5,6.5),(0,3,3),2.5,1100,'#7fa2ff'); lamp((4.5,5.5,5.5),(0,3,3),2.5,600,'#7fa2ff'); lamp((1.5,-4,5.),(0,2.4,3),1.5,60,'#ffb27a'); return g,h,embers(300,6,(-3,3,-3,6,0,6),FIRE)
def over(g,t,k=0.): g.root.location=V(ROOT0)+V((.05*math.sin(t*9)*k,0,.04*math.sin(t*11)*k)); g.root.rotation_euler=(.42,0,0); g.at(t,JAW0+.05*math.sin(t*13),(.05,.03*math.sin(t*7),0),60,420)
CAM0=((0,-4.2,.78),(0,1.2,2.0),62)
def s_eat(): # his mouth is already over the last house. CUE: the word "ate"
    g,h,E_=mini(); bt=.36; c=(0,.1,.8); P=[Bits(c,bt,110,2.1,4.6,.17,None,9.8,9.,3,(0,-2.6,0)),Bits(c,bt,90,2.6,4.,.05,[FIRE],6.,1.1,8,(0,-1.6,0))]; D_=[Puffs(c,bt,10,'g',1.,2.6,1.4,.8),Puffs((0,-.6,.2),bt+.08,9,'g',.8,2.8,.7,.8)]; b=CUE[0]+.12
    def tick(t):
        if t<bt+.1: u=min(1,max(0,(t-.1)/(bt-.1)))**2; over(g,t,1-u); g.root.location=V(ROOT0).lerp(V((0,2.2,1.75)),u); g.root.rotation_euler=(mix(.42,.3,u),0,0); g.at(t,mix(JAW0,.04,u),(.05,0,0),60,420*(1-u)+60)
        else: k=sm(sg(t,bt+.1,1.15)); g.root.location=V((0,2.2,1.75)).lerp(V((0,3.2,2.75)),k); g.root.rotation_euler=(mix(.3,.1,k),0,0); w=t-bt; g.at(t,.05+.17*abs(math.sin(w*8.5))*math.exp(-w*.45),(.05*math.sin(w*8.5),.05*math.sin(w*4),.05*math.sin(w*3)),70,90)
        [setattr(o,'rotation_euler',(.12*math.sin(t*2.1+i),(.16+.5*math.exp(-max(0,t-bt)*1.2))*math.sin(t*5.+i*2),0)) for i,o in enumerate(g.bells)]; h[0].location=(HB[0],HB[1],0) if t<bt else OFF; h[1].location=(0,-.75,0) if t<bt else OFF; u=(t-b)/.16; q=g.bells[1]; q.scale=(max(.001,min(1,u)),)*3; q.location=(1.98,-.36,1.2+(.0 if u<1 else -.1*abs(math.sin((t-b)*14))*math.exp(-(t-b)*4)))
        [p.at(t) for p in P+D_]; fly_(E_,t,.02); p0,l0,f0=CAM0; k=sm(sg(t,bt+.05,CUE[0]+.1)); look(V(p0).lerp(V((.0,-7.3,2.9)),k)+shake(t,[(bt,.12),(b+.1,.04)]),V(l0).lerp(V((0,2.6,3.35)),k),mix(f0,60,k),(0,mix(.6,2.2,k),2.2),5.)
    return tick
def s_yours(): # nose to nose, then he comes for the camera. CUE: "yours"
    g,h,E_=mini(); h[0].location=OFF; h[1].location=OFF; a=CUE[0]; e=DUR-.42
    def tick(t):
        k=E3(sg(t,a-.08,a+.12)); L=sg(t,e,DUR)**2; g.root.location=(0,mix(3.2,-.1,L),2.75+.03*math.sin(t*3)+.1*L); g.root.rotation_euler=(.12,0,0); g.at(t,mix(.1,.3,k)+.95*sm(sg(t,e-.12,DUR-.1)),(.04+.05*k,.09*math.sin(t*1.4),.10*(1-k)),40+190*k*math.exp(-max(0,t-a)*1.4),80+500*L); [setattr(q,'scale',(1,1,mix(.62,1.12,k))) for q in g.ee]; fly_(E_,t,.02); look(V((.3,mix(-3.3,-2.2,sm(sg(t,0,1.2))),2.2))+shake(t,[(a,.05),(e+.1,.08)])+V((.05*math.sin(t*50),0,.05*math.sin(t*43)))*L,(0,2.4,2.95),56,(0,1.7,2.9),4.)
    return tick
FOLK=[(-2.6,6.2,0),(-1.3,4.4,1),(1.5,5.,2),(2.9,6.8,3),(.2,7.6,4),(-2.1,9.,5),(1.,9.6,6),(2.3,3.1,7),(-.6,2.1,8),(3.1,10.4,0),(-3.1,3.2,2),(.7,6.2,5),(-1.,11.,7),(1.9,12.,1)]
def s_run(): # the whole street runs at us, a fist comes down on a house
    night(.35); town(3,-2); rubble(16); g=Giant((.25,17.5,10.9),4.2,(.27,0,.05)); h2=Hand(g.sk,g.ho,2.3,1); F_=[Act([f'f{i}_a',f'f{i}_b'],(x,y,0),AS*.95) for x,y,i in FOLK]; E_=embers(220,4,(-6,6,-6,12,0,9),FIRE); lamp((0,13,.6),(0,18,9),7.,1500,'#ff5a1a'); moonlit((.3,16,12)); slab(1.4); c=(4.3,7.4,5.); bt=.34; P=[Bits(c,bt,90,3.4,5.,.5,None,9.8,9.,5,(-2.5,-3.5,0)),Bits(c,bt,70,4.,5.,.1,[FIRE],7.,1.2,6,(-2,-3,0))]; D_=[Puffs(c,bt,9,'g',2.4,3.4,2.,1.),Puffs((3.4,6.6,.2),bt+.1,8,'g',1.6,3.,.8,.9)]
    def tick(t):
        g.at(t,.55+.1*math.sin(t*6),(.05+.06*math.sin(t*2),.05*math.sin(t*2),.0),420,1500); u=E3(t/bt)**2; h2.at((4.4,8.,mix(12.5,5.9,u)),(-.35,0,-.1),.95,.05); [a.at(t,fl(t+i*.09,[f'f{q[2]}_a',f'f{q[2]}_b'],9),(0,-(6.4+.5*(i%3))*t,0),hop=.2,sq=.03,rate=15.) for i,(a,q) in enumerate(zip(F_,FOLK))]; [p.at(t) for p in P+D_]; fly_(E_,t,.036); look(V((.1,-6.2-3.*t,.8))+shake(t,[(bt,.14)]),(.1,4.-2*t,3.7),52,(0,0,1),6.)
    return tick
def s_stand(): # one boy does not run. CUE: "boy", "broken"
    night(.35); town(2,-1); rubble(); g=Giant((.25,15.5,10.9),4.2,(.27,0,.05)); h2=Hand(g.sk,g.ho,1.75,-1); a=Act(['a_back','a_back2'],(-.1,-.4,0),AS); bl=Blade(.8); E_=embers(320,4,(-6,6,-4,12,0,9),FIRE); lamp((0,12,.6),(0,16,9),7.,1500,'#ff5a1a'); moonlit((.3,15,12)); slab(); b=CUE[1]; chip=box((.07,.014,.16),metal('steel','#aab2c4',.3,1.,.1,.3),(0,0,-50))
    def tick(t):
        g.at(t,.34+.05*math.sin(t*3),(.05+.06*math.sin(t*1.3),.04*math.sin(t),.05*math.sin(t*.9)),420,1300); h2.at((-2.95,4.75,4.75),(-.75,-.25,.3),.42+.1*math.sin(t*2),.3); a.at(t,'a_back',hop=0,sq=.008); k=sm(sg(t,b-.32,b+.06)); u=t-b-.34; w=.05*math.sin(u*40)*math.exp(-u*8) if u>0 else 0; bl.at((.31,-.47,.62),(0,2.45+w,0),0); chip.location=OFF if u<0 else (.31+.44+.25*u,-.5,max(.03,.24-4.9*u*u)); chip.rotation_euler=(0,min(u,.2)*22,0)
        [ribbon((.1,-.33,1.12),t,1.5,.13,(-1.,.22+.1*q),SCARF,q*1.7) for q in(0,1)]; fly_(E_,t,.036); p=E3(t/1.1); look(V((mix(.0,-.3,p),mix(-3.6,-7.3,p),.75)).lerp(V((.62,-2.5,.42)),k),V((.1,6.,4.7)).lerp(V((.58,-.4,.42)),k),mix(49,33,k),(mix(0,.5,k),-.45,.6),mix(7.,3.2,k))
    return tick
def s_laugh(): # he bends down to the boy. CUE: his line, "Alone?"
    night(.33); town(3,0); rubble(20); g=Giant((.1,8.6,5.6),2.6,(.35,0,0)); a=Act(['a_back2'],(-.12,-.9,0),AS*.8); E_=embers(260,4,(-5,5,-3,9,0,8),FIRE); lamp((0,5.5,.6),(0,8,5),5.,700,'#ff5a1a'); moonlit((.1,8,6),.55); slab(.8); c0,c1=CUE
    def tick(t):
        L=sg(t,0,.15)*(1-sg(t,c0-.25,c0-.05)); ha=abs(math.sin(t*14))*L; m=talk(t); k=sm(sg(t,c0-.2,c0+.5)); w=E3(sg(t,c1-.05,c1+.2)); g.root.location=(.1,mix(8.6,7.5,k),mix(5.6,5.,k)+.16*ha); g.root.rotation_euler=(.35+.06*k,0,0); g.at(t,.12+.42*ha+.6*m,(-.12*ha*1.5+.06*m,.05*math.sin(t*2)+.1*w,.17*w),200+260*w,500+900*max(ha,m)); [setattr(q,'scale',(1,1,mix(1,.6,k))) for q in g.ee]; [setattr(q,'rotation_euler',(.2*math.sin(t*9+i),(.1+.35*L)*math.sin(t*12+i),0)) for i,q in enumerate(g.bells)]
        a.at(t,hop=0,sq=.006,d=(.02*math.sin(t*40)*k,0,0)); [ribbon((.02,-.84,.9),t,1.2,.1,(-1.,.22+.1*q),SCARF,q*1.7) for q in(0,1)]; fly_(E_,t,.03); look(V((.35,mix(-6.4,-5.4,sm(sg(t,0,DUR))),.7))+shake(t,[(c0,.03),(c1,.04)]),(.05,4.,3.35),52,(0,4.5,4),5.)
    return tick
def s_rise(): # light grows out of the broken sword, and every follower steps out of it. CUE: "Every", "warrior"
    night(.3); town(3); rubble(26,-1,8); a=Act(['a_raise','a_grit'],(0,-1.1,0),AS); bl=Blade(.92); c0,c1=CUE; A_=Army([(k*.82+(r%2)*.41,.7+r*.95,c0-.15+r*.13+.05*abs(k)+.12*((k*7+r*3)%5)/5) for r in range(7) for k in range(-3-r//2,4+r//2)]); G_=glow('spark','#ffcf6a',22.); E_=embers(420,5,(-5,5,-3,9,0,8),G_); lg=[lamp((0,5,7),(0,1,1),5.,420,'#ffbe5a'),lamp((-4,-5,4),(0,-1,1),2.,120,'#ffd9a0')]; lamp((5,8,8),(0,2,1),3.,700,'#7fa2ff'); u0=.28; P=[Bits((.6,-1.2,2.1),u0,60,1.7,2.6,.05,[G_],3.,.9,2),Bits((0,1.4,.4),c0,120,2.6,3.6,.05,[G_],3.,1.2,3)]
    def tick(t):
        k=sm(sg(t,0,.2)); q=pop((t-u0)/.3); a.at(t,'a_raise' if t>.1 else 'a_grit',hop=0,sq=.01); bl.at((mix(.4,.51,k),-1.16,mix(.62,1.42,k)),(0,mix(1.8,.32,k),0),max(0,q)); A_.at(t); lg[0].data.energy=420*sg(t,c0-.2,c0+.5); [ribbon((-.1,-1.0,1.12),t,1.4,.13,(-1.,.25+.1*j),SCARF,j*1.7) for j in(0,1)]; [p.at(t) for p in P]; fly_(E_,t,.03 if t>u0 else 0,1.6); z=sm(sg(t,c0-.3,c1)); look(V((-.25,mix(-4.5,-6.3,z),mix(.8,1.5,z)))+shake(t,[(u0,.05),(c0,.03)]),(.02,0,mix(1.45,1.62,z)),mix(40,45,z),(0,-1.1,1.1),3.5)
    return tick
NUM=int(json.load(open(B+'/count.json')))
def s_charge(): # exactly as many warriors as there are followers. CUE: "came", "charge"
    night(.32); town(5,-4); rubble(20,-9,2); a=Act(['a_raise'],(0,-.5,0),AS); bl=Blade(.92); A_=Army(ranks(NUM)); G_=glow('spark','#ffcf6a',22.); E_=embers(420,5,(-5,5,-14,12,0,8),G_); lamp((0,6,9),(0,3,0),7.,900,'#ffbe5a'); f=lamp((-4,-9,5),(0,-1,1),3.,300,'#ffd9a0'); moonlit((0,6,2),.4); N_=number(f'{NUM}',1.35,GOLD,.2); c0,c1=CUE; go=c1-.3; D_=[]
    def tick(t):
        v=max(0,t-go); y=-(2.2*v*v if v<1.2 else 3.168+5.28*(v-1.2)); a.at(t,'a_raise',d=(0,y,0),hop=.16 if v else .02,rate=15 if v else 7,lean=.05 if v else 0); bl.at((.51+.0,-.56+y,1.42+a.o.location.z),(-.25*min(1,v*2),.32,0)); A_.at(t,'raise' if v else 'grit',.17 if v else .05,(0,y,0),0,15. if v else 7.,-.9*min(1,v*3)*0-.55*min(1,v*3)); [ribbon((-.1,-.4+y,1.12+a.o.location.z),t,1.4,.13,(-1.,.3+.1*q),SCARF,q*1.7) for q in(0,1)]
        J=t-.22; N_.location=(0,.2,4.3+(6*(1-min(1,t/.22)**2) if J<0 else .14*abs(math.sin(J*8))*math.exp(-J*5))+4.5*sg(t,go-.05,go+.3)**2); N_.rotation_euler=(-.04,.05*math.sin(J*13)*math.exp(-max(0,J)*3),0); [p.at(t) for p in D_]; fly_(E_,t,.03,1.6); f.location=(-4,-9+y,5); z=sm(sg(t,go-.25,go+.45)); look(V((mix(0,.5,z),mix(-7.6,-6.2,z)+y*.93,mix(4.6,.75,z)))+shake(t,[(.22,.07)])+V((.02*math.sin(t*37),0,.03*math.sin(t*31)))*min(1,v),(0,mix(3.,2.,z)+y,mix(2.25,1.75,z)),mix(47,50,z),(0,-.4+y,1.1),5.)
    return tick
def onhim(g,name,parent,n,seed,ok,k,gap=.17): # warriors standing on his skin
    v=np.load(f'{B}/{name}.npz')['v']; rr=random.Random(seed); L=[]
    for _ in range(60000):
        p=v[rr.randrange(len(v))]
        if ok(*p) and all((p[0]-q[0])**2+(p[2]-q[2])**2>gap*gap for q in L): L.append(p)
        if len(L)>=n: break
    W=[]
    for p in L: i=rr.randrange(3); w=Act([f'l{i}_raise',f'l{i}_grit',f'l{i}_shock'],(float(p[0]),float(p[1])-.07,float(p[2])-.02),k); w.o.parent=parent; w.dy=V((0,-.0006*len(W),0)); W.append((w,i,rr.random()))
    return W
HC=(1.6,-.0,1.62) # where the horn is cut
def s_climb(): # they climb, they hit, and the horn comes off. CUE: "They hit", "horn"
    night(.33); town(3,0); g=Giant((0,14,8.2),3.,(.16,0,0),cut=1); W=onhim(g,'head',g.head,46,3,lambda x,y,z:y<.25 and (z>.35 or abs(x)>.62) and z>-.3,.19)+onhim(g,'body',g.root,44,5,lambda x,y,z:y<.6 and z>-2. and abs(x)>.5,.21,.24); warrior(1.6); G_=glow('spark','#ffcf6a',22.); E_=embers(300,5,(-7,7,2,14,2,14),G_); lamp((0,9.5,1.),(0,14,7),6.,900,'#ff5a1a'); moonlit((0,14,9),.8); lamp((0,4,12),(0,13,8),5.,700,'#ffc566'); c0,c1=CUE; cu=c1+.0
    H_=[(c0+.02,(-.62,-.95,.2)),(c0+.22,(.7,-.9,.45)),(c0+.45,(-.2,-1.,.7)),(c0+.62,(.9,-.7,-.1)),(.5,(-1.6,-.6,-.9)),(.72,(1.5,-.7,-1.))]; M_=lambda p:V((p[0]*3,14+p[1]*3-.5,8.2+p[2]*3)); P=[Bits(M_(p),a,34,3.6,4.,.1,[G_,G_,WAL],6.,.7,i) for i,(a,p) in enumerate(H_)]+[Bits(M_(HC),cu,150,4.5,5.5,.13,[G_,g.ho,FIRE],7.,1.3,30)]; FL=[Flash(M_(p),a,1500,.7) for a,p in H_[:4]]+[Flash(M_(HC),cu,9000,1.3)]
    a=Act(['a_raise'],(0,0,0),1.5); a.o.parent=None; bl=Blade(1.9); SL=glow('slash','#fff2c4',40.); th=np.linspace(-1.9,1.1,40); me=bpy.data.meshes.new('sl'); me.from_pydata([(2.6*math.cos(q),0,2.6*math.sin(q)) for q in th]+[((2.6-.55*math.sin((q+1.9)/3*PI))*math.cos(q),0,(2.6-.55*math.sin((q+1.9)/3*PI))*math.sin(q)) for q in th],[],[(i,i+1,i+41,i+40) for i in range(39)]); sl=obj('sl',me,SL)
    def tick(t):
        T0=sg(t,cu,cu+.1); ro=math.exp(-max(0,t-cu)*2)*T0; g.at(t,.3+.12*math.sin(t*9)+.7*ro,(.03*math.sin(t*7)-.22*ro,.07*math.sin(t*3.3)+.1*ro,.06*math.sin(t*2.7)-.16*ro),260,900)
        for j,(w,i,q) in enumerate(W): t0=.02+q*1.15; u=sg(t,t0,t0+.34); w.at(t,fl(t+q*3,[f'l{i}_raise',f'l{i}_grit'],7),(0,-.5*math.sin(u*PI)*(u<1),-2.4*(1-u)**1.6),hop=.03,sq=.03,rate=13.); w.o.location=w.o.location if t>t0 else OFF
        u=max(0,t-cu); g.tip.location=(.22*u*2,-.5*u,-1.63*u*u); g.tip.rotation_euler=(1.1*u,1.9*u,0); [p.at(t) for p in P]; [p.at(t) for p in FL]; fly_(E_,t,.05,2.); s_=M_(HC); v=sg(t,cu-.34,cu+.02); pA=V((mix(-1.,s_.x-.6,v),7.9,mix(4.6,s_.z-1.1,v)+.9*math.sin(v*PI)*.6))+V((.8,0,1.3))*max(0,t-cu)*1.4+V((0,0,-4.)) *max(0,t-cu)**2; a.p=pA; a.at(t,hop=0,d=(0,0,0)) if t>cu-.34 else setattr(a.o,'location',OFF); bl.at(a.o.location+V((.51*1.5,-.1,1.42*1.5)) if t>cu-.34 else OFF,(0,mix(-.9,1.5,sg(t,cu-.12,cu+.06)),0))
        q=sg(t,cu-.03,cu+.05); sl.location=V((s_.x-.9,7.6,s_.z-.5)) if 0<q and t<cu+.2 else OFF; sl.scale=(1,1,1) if t<cu+.07 else (1.12,1,1.12); sl.rotation_euler=(0,-.5+q*.5,0)
        k=sm(sg(t,cu-.55,cu-.1)); k2=sm(sg(t,cu+.12,cu+.7)); look(V((mix(mix(-1.,2.6,k),1.4,k2),mix(mix(-3.2,-1.2,k),-6.5,k2),mix(mix(5.4,8.6,k),7.6,k2)))+shake(t,[(x,.05) for x,_ in H_]+[(cu,.2)]),V((mix(mix(-.6,4.3,k),1.6,k2),13,mix(mix(8.3,12.,k),9.6,k2))),mix(48,50,k),(0,10.6,8.5),6.)
    return tick
def s_smile(): # everything stops, and he smiles. CUE: "smiles"
    night(.3); g=Giant((0,3.2,2.75),1.5,(.12,0,0),cut=1); g.tip.location=(0,0,-60); W=onhim(g,'head',g.head,17,7,lambda x,y,z:y<.0 and (z>.42 or abs(x)>.72) and z>-.2 and abs(x)<1.,.17,.25); warrior(1.5); E_=embers(300,6,(-3,3,-3,6,0,6),FIRE); lamp((0,1.3,-.6),(0,2.6,2),2.5,120,'#ff5a1a'); lamp((-4.5,5,6.5),(0,3,3),2.5,1100,'#7fa2ff'); lamp((4.5,5.5,5.5),(0,3,3),2.5,600,'#7fa2ff'); lamp((1.5,-3,5.),(0,2.4,3),1.5,45,'#ffb27a'); c=CUE[0]
    def tick(t):
        k=sm(sg(t,c-.35,c+.3)); f=sg(t,c,c+.1); g.at(t,mix(.02,.2,k),(.02+.12*k,.0,.0+.24*k),mix(14,130,f)+160*f*math.exp(-max(0,t-c)*5),mix(20,150,k)); g.root.rotation_euler=(.12,0,0); [setattr(q,'scale',(1.05,1,mix(.95,.5,k)+.25*sg(t,c+.35,c+.5))) for q in g.ee]; [w.at(t,f'l{i}_shock',d=(.004*math.sin(t*50+q*9),0,0),hop=0,sq=.004) for w,i,q in W]; fly_(E_,t,.02,.4); look(V((.3,mix(-3.0,-1.9,sm(sg(t,0,DUR))),2.15)),(0,2.4,2.98),56,(0,1.9,2.9),4.)
    return tick
def s_swing(): # one swing of the hand. CUE: "swing", "gone"
    night(.33); town(3,-1); rubble(20); g=Giant((.25,15.5,10.9),4.2,(.27,0,.05),cut=1); g.tip.location=(0,0,-90); h2=Hand(g.sk,g.ho,2.7,1); L=ranks(60,.8,3.3,-.4,.95); A_=Army(L,.92,('grit','shock'),1.2); G_=glow('spark','#ffcf6a',22.); E_=embers(260,4,(-6,6,-4,12,0,9),FIRE); lamp((0,12,.6),(0,16,9),7.,1500,'#ff5a1a'); moonlit((.3,15,12)); slab(); w=lamp((0,-3,6),(0,2,0),4.,500,'#ffbe5a'); c0,c1=CUE; hx=lambda t:mix(9.5,-10.5,sm(sg(t,c0-.16,c0+.5))); rr=random.Random(4)
    hit=[]
    for a,i,t0,e,q in A_.w: h_=next(k/200 for k in range(2000) if hx(k/200)<a.p.x+.9); hit.append((h_,V((rr.uniform(-9,-5),rr.uniform(-6,-1),rr.uniform(3,8))),rr.uniform(-14,14),Bits(a.p+V((-2.2,-1.2,2.1)),h_+.34,16,2.2,3.,.085,[G_],3.,1.1,int(q*999),(-2,-1,0))))
    D_=[Puffs((x,-.5,.1),next(k/200 for k in range(2000) if hx(k/200)<x+.5),6,'g',1.05,2.6,1.,.8) for x in(3.4,1.4,-.8,-3.)]
    def tick(t):
        g.at(t,.5+.05*math.sin(t*5),(.08,.05*math.sin(t*2),-.12*sg(t,c0-.2,c0+.4)),420,1300); k=sg(t,c0-.45,c0-.15); h2.at((hx(t),1.4,mix(5.2,2.5,sm(k))+3.5*sg(t,c0+.35,c0+.7)),(-.3,1.25,0),.35,.5); A_.at(t,'shock' if t>c0-.4 else 'grit',.03)
        for (a,i,t0,e,q),(h_,v,s_,b) in zip(A_.w,hit):
            u=t-h_
            if u>0: p=a.p+v*u+V((0,0,-4.9*u*u)); a.o.location=p if u<.36 else OFF; a.o.rotation_euler=(0,s_*u,0); e.location=(p+V((.3,0,.6))) if u<.36 else OFF; e.rotation_euler=(s_*u,s_*u*.7,0)
            b.at(t)
        w.data.energy=500*(1-sg(t,c0+.1,c0+.6)); [p.at(t) for p in D_]; fly_(E_,t,.036); look(V((.2,-7.6,1.3))+shake(t,[(c0+.05,.14),(c0+.2,.1)]),(.1,6.,mix(3.4,4.4,sm(sg(t,c0+.5,DUR)))),51,(0,0,1),7.)
    return tick
def s_kneel(): # Ash on his knees, the last bits of light around him. CUE: his line, "you"
    night(.22); town(2); rubble(34); g=Giant((.3,16,8.6),3.2,(.2,0,0),cut=1); g.tip.location=(0,0,-90); a=Act(['a_kneel','a_talk0','a_talk1','a_talk2'],(0,0,-.34),AS); bl=Blade(.92); G_=glow('spark','#ffcf6a',22.); E_=embers(150,5,(-3,3,-2,4,0,4),G_); lamp((0,12,.6),(0,16,9),7.,500,'#ff3a10'); moonlit((.3,15,10),.35); slab(1.3); c0,c1=CUE
    def tick(t):
        g.at(t,.3,(.05,.05*math.sin(t),.05),300,700); m=talk(t); a.at(t,('a_talk2' if m>.6 else 'a_talk1' if m>.24 else 'a_talk0') if t>c0-.25 else 'a_kneel',hop=0,sq=.022,rate=5.); fk=.24*max(0,math.sin(t*9)*math.sin(t*23+1))*(1-sg(t,c0,c0+.8)); bl.at((.56,-.12,.2),(0,-.38,0),fk); ribbon((-.1,.1,.78),t*.5,.9,.12,(-1.,-.35),SCARF,0); fly_(E_,t,.03*(1-.5*sg(t,0,DUR)),.5); look(V((.1,mix(-4.,-2.7,sm(sg(t,0,DUR))),mix(1.0,.95,sg(t,0,DUR)))),(0,0,mix(1.2,1.0,sg(t,0,DUR))),44,(0,0,.9),2.6)
    return tick
def s_fire(): # what 500 followers bring. CUE: "five hundred", "fire"
    night(.25); town(3); rubble(20); a=Act(['a_raise','a_grit'],(-.25,-1.1,0),AS); bl=Blade(.92); F=Fire(); E_=embers(420,5,(-4,4,-3,7,0,7),FIRE); lamp((0,5,6),(0,0,1),4.,300,'#ff6a1e'); moonlit((0,5,3),.12); slab(.9); c0,c1=CUE; N5=number('500',1.25,GOLD,.2); f=c1+.0; P=[Bits((.4,-1.3,2.3),f,130,2.6,3.4,.07,[FIRE],4.,1.1,2)]; FL=Flash((.45,-1.,2.4),f,2600,.8)
    def tick(t):
        a.at(t,'a_raise' if t>.05 else 'a_grit',hop=0,sq=.012); k=E3(sg(t,f,f+.3)); bl.at((.26,-1.16,1.42),(0,.32,0),.55+.45*k); F.at(t,(.26,-1.2,1.42),(math.sin(.32),0,math.cos(.32)),k,1.15); J=t-c0; u=min(1,max(0,t/max(c0,.05))); N5.location=(-.45,1.6,3.75+(5*(1-u*u) if J<0 else .12*abs(math.sin(J*8))*math.exp(-J*5))); N5.rotation_euler=(-.05,.05*math.sin(J*13)*math.exp(-max(0,J)*3),0); [ribbon((-.35,-1.0,1.12),t,1.4,.13,(-1.,.25+.1*q),SCARF,q*1.7) for q in(0,1)]; [p.at(t) for p in P]; FL.at(t); fly_(E_,t,.03*(.3+k),2.4); look(V((.1,mix(-6.4,-5.4,sm(sg(t,0,DUR))),.95))+shake(t,[(c0,.06),(f,.08)]),(.05,0,mix(1.75,1.85,k)),46,(0,-1.2,1.1),4.)
    return tick
def s_fall(): # what 1,000 followers bring. CUE: "one thousand", "falls"
    night(.32); town(4); piv=emp(None,(0,15,0)); g=Giant((0,0,7.),2.75,(.1,0,0),cut=1); g.root.parent=piv; g.tip.location=(0,0,-90); a=Act(['a_raise'],(0,-1.3,0),AS); bl=Blade(.92); F=Fire(80); A_=Army(ranks(74,.7,3.5,.2,.8),.92,('grit','raise'),1.2); G_=glow('spark','#ffcf6a',22.); E_=embers(420,5,(-6,6,-3,12,0,10),G_); lamp((0,10.5,.8),(0,15,8),7.,900,'#ff5a1a'); moonlit((0,15,9)); lamp((0,4,9),(0,1,0),5.,420,'#ffbe5a'); lamp((-4,-6,4),(0,-1,1),2.,130,'#ffd9a0'); c0,c1=CUE; N1=number('1,000',1.5,GOLD,.2); fl0=c1-.12; land_=fl0+.62; D_=[Puffs((x,13+abs(x)*.2,.5),land_+.02*i,9,'g',4.6,5.,3.4,1.4) for i,x in enumerate((-5,0,5))]; P=[Bits((0,13,1),land_,150,6.,9.,.5,None,9.8,9.,5,(0,-3,0)),Bits((0,12,4),fl0,150,6.,6.,.14,[FIRE,G_],5.,1.5,6)]
    def tick(t):
        u=min(1,max(0,(t-fl0)/.62)); piv.rotation_euler=(-1.42*u*u+(.05*math.sin((t-land_)*14)*math.exp(-(t-land_)*5) if t>land_ else 0),0,.1*u); r=sg(t,fl0-.15,fl0+.05); g.at(t,.25+.8*r,(-.3*r,0,.1*math.sin(t*5)),320*(1-sg(t,land_,land_+.3)),1200*(1-u)); a.at(t,'a_raise',hop=.05,sq=.012); z=a.o.location.z; bl.at((.51,-1.36,1.42+z),(0,.32,0)); F.at(t,(.51,-1.4,1.42+z),(math.sin(.32),0,math.cos(.32)),1.,1.15); A_.at(t,'raise',.16 if t>land_ else .05,rate=11.)
        J=t-c0; q=min(1,max(0,t/max(c0,.05))); N1.location=(0,3.,7.35+(5*(1-q*q) if J<0 else .12*abs(math.sin(J*8))*math.exp(-J*5))); N1.rotation_euler=(-.05,.04*math.sin(J*13)*math.exp(-max(0,J)*3),0); [ribbon((-.1,-1.2,1.12+z),t,1.4,.13,(-1.,.25+.1*j),SCARF,j*1.7) for j in(0,1)]; [p.at(t) for p in P+D_]; fly_(E_,t,.035,2.); look(V((.1,-8.8,1.9))+shake(t,[(c0,.05),(land_,.24),(land_+.16,.12)]),(0,6.,mix(4.6,3.9,u)),50,(0,-1.2,1.1),6.)
    return tick
def s_follow(): # he is already leaning over the next town. CUE: "Before", "town"
    g,h,E_=mini(); c0,c1=CUE;
    def tick(t):
        k=sm(sg(t,c0-.45,c1-.1)); g.root.location=V((0,4.6,mix(-1.2,2.6,E3(sg(t,.0,.8))))).lerp(V(ROOT0),k)+V((.05*math.sin(t*9),0,.04*math.sin(t*11)))*k*0; g.root.rotation_euler=(mix(.16,.42,k),0,0); g.at(t,mix(.12+.05*math.sin(t*3),JAW0,k),(.05,.05*math.sin(t*1.6)*(1-k),.1*(1-k)*math.sin(t*1.1)),60+120*math.exp(-max(0,t-.5)*3)*(t>.5),mix(90,420,k)); fly_(E_,t,.02); p,l,f=CAM0; q=sm(sg(t,0,DUR-.1)); look(V((.35,-3.3,.5)).lerp(V(p),q),V((0,1.2,1.5)).lerp(V(l),q),mix(60,f,q),(0,.3,.6),5.)
    return tick
run()
