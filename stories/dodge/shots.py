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
WAL=scanned('wl','stone_wall',.42,'#a99c92',.9,.7,world=True); ROO=scanned('rf','roof_slates_02',.42,'#6d7482',.7,.8); WIN=glow('win','#ff8a1a',1.15); DARK=glow('dk','#1a0f0a',.05)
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
# ================= the run: you are the runner, Morg is behind you. Everything follows the time of the whole reel, so the pieces join without a jump
import importlib.util as _u; _s=_u.spec_from_file_location('plan',B+'/plan.py'); PL=_u.module_from_spec(_s); _s.loader.exec_module(PL); P_,dist=PL.P,PL.dist
TS=SH['start']/30; TE=TS+DUR; SIDE={'R':1.,'L':-1.,'D':0.}; YG=dist(26.5)+4.6; EYE=1.62
GL_=glow('goldline','#ffa814',3.2)
def key(K,t):
    if t<=K[0][0]: return K[0][1]
    for (a,u),(b,v) in zip(K,K[1:]):
        if t<b: return mix(u,v,sm((t-a)/(b-a)))
    return K[-1][1]
KX,KZ=[(0,0.)],[(0,EYE)]
for i,(T,m,*_) in enumerate(P_): # where your head goes
    g=min(T-P_[i-1][0] if i else 2,1.5); a=.13 if g<.9 else .16; w=.4 if g>.9 else .24
    if g>.9: KX.append((T-a-w,0.)); KZ.append((T-a-w,EYE))
    KX+=[(T-a,1.28*SIDE[m]),(T+.07,1.28*SIDE[m])]; KZ+=[(T-a,.78 if m=='D' else EYE),(T+.07,.78 if m=='D' else EYE)]
KX.append((25.5,0.)); KZ.append((25.5,EYE)); KP=[(q,v) for i,(q,v) in enumerate(KX)]; KX=[k for i,k in enumerate(KX) if i==0 or k[0]>KX[i-1][0]+1e-6]; KZ=[k for i,k in enumerate(KZ) if i==0 or k[0]>KZ[i-1][0]+1e-6]
YAW=[(0,PI),(.92,PI),(1.2,0.),(13.62,0.),(13.86,PI),(14.42,PI),(14.68,0.)]
def horn_bar(): # a horn as thick as a tree, across the whole street, bells under it
    e=emp(); HO=bone('hornb','#2a2228','#7a6a5c',.45); tube([(5.2,0,2.9),(2.2,-.1,2.2),(-1.2,-.1,2.12),(-4.6,0,2.75)],[.62,.52,.36,.03],HO,e,34,.11,220); BR=metal('bell','#a8762e',.32,1.,.35,.2); s=[]
    for x,k in((-1.3,.3),(.2,.36),(1.6,.32)): b=emp(e,(x,-.1,1.86)); lathe([(0,0),(k*.18,-.01),(k*.34,-.06*k),(k*.42,-.3*k),(k*.5,-.8*k),(k*.72,-1.12*k),(k*.8,-1.25*k),(k*.7,-1.25*k),(k*.42,-.8*k),(0,-.2*k)],BR,(0,0,0),(0,0,0),40,b); s.append(b)
    return e,s
class Thing:
    def __init__(s,i,sk,ho):
        s.T,s.m,s.k,s.call,s.sw=P_[i]; s.y=dist(s.T); g=s.T-(P_[i-1][0] if i else 0); s.t0=s.T-(1.3 if s.T<7.5 else 1.22 if s.T<21 else 1.0); q=-SIDE[s.m]; s.q=q; s.i=i # q: the side it blocks
        if s.k=='hand': s.o=Hand(sk,ho,2.55 if s.m!='D' else 2.3,1 if q>=0 else -1)
        elif s.k=='house': s.o=house(0,-60,0,.62,lit=1.4)
        else: s.o,s.b=horn_bar()
        s.e=emp(); c0=(1.7*q*(-1 if s.sw else 1),s.y-.6,.3) if s.m!='D' else (0,s.y,2.2); s.d=Puffs(c0,s.t0,6,'g',1.,2.4,.9,.7) if s.m!='D' else None; s.bits=Bits(c0,s.t0,34,2.4,4.,.16,[WAL,OAK,ROO] if s.k=='house' else [WAL],9.8,1.1,i)
        if s.m=='D': box((5.4,.05,.05),GL_,(0,-.55,1.36),parent=s.e)
        else: box((.05,.05,3.6),GL_,(.16*q,-1.1,1.8),parent=s.e); [box((.09,.62,.02),GL_,(-q*1.35+d*.2,-3.2-1.5*k,.13),(0,0,d*.75),parent=s.e) for k in range(3) for d in(-1,1)]
    def at(s,t):
        u=(t-s.t0+.17)/.17; on=u>0 and t<s.T+.35; dn=E3(u)**2 if u<1 else 1; j=.05*math.sin((t-s.t0)*40)*math.exp(-max(0,t-s.t0)*9); q=s.q; w=sm(sg(t,s.T-.86,s.T-.56)) if s.sw else 1.; x=mix(-q,q,w)
        if s.k=='hand' and s.m!='D': s.o.at((1.62*x,s.y,mix(12,4.15,dn)+j) if on else OFF,(-.1,.12*q*math.sin(w*PI)*s.sw,.1*q),.16+.05*math.sin(t*9),.12)
        elif s.k=='hand': s.o.at((mix(9.,2.7,dn),s.y,2.5+j) if on else OFF,(0,PI/2,0),.12+.04*math.sin(t*9),.1)
        elif s.k=='house': s.o.location=(1.62*q,s.y+1.,mix(13,-.25,dn)+j) if on else OFF; s.o.rotation_euler=(.1*(1-dn),.07*q+.9*(1-min(1,u)),.1*q)
        else:
            s.o.location=(mix(12.,0,dn),s.y,.0+j) if on else OFF; [setattr(b,'rotation_euler',(.2*math.sin(t*9+i),.5*math.sin(t*8+i)*math.exp(-max(0,t-s.t0)*1.2)+.1*math.sin(t*6+i),0)) for i,b in enumerate(s.b)]
        s.e.location=(0,s.y,0) if on and u>=1 and (not s.sw or w>=1) else OFF
        if s.d: s.d.at(t)
        s.bits.at(t)
def world():
    global EXP; EXP=.42; sky('rogland_moonlit_night',.2,1.,((.35,.9,.5),.6,'#8fb0ff',.02)); co=scanned('cob','cobblestone_03',.38,'#8a8d99',.42,1.,.55,world=True); X,Y=np.meshgrid(np.linspace(-9,9,90),np.linspace(dist(TS)-26,dist(TE)+70,int((dist(TE)-dist(TS)+96)*4))); grid(X,Y,(fbm(X*.8,Y*.8,3)-.5)*.13,co,'street'); hz=mistmat('#6a3a28',.3,.5); HZ=[(card((0,0,2.6),46,8,hz),17),(card((0,0,7),90,22,hz),36)]
    TOWN=[(house(q*(5.15+.12*(i%2)),-60,-.07*q+.05*(i%2),1.+.05*(i%3),lit=1.1),i) for i in range(9) for q in(-1,1)]; G_=Giant((0,-60,0),2.5,(0,0,0)); TH=[Thing(i,G_.sk,G_.ho) for i in range(22) if P_[i][0]-1.5<TE and P_[i][0]+1.>TS]; hd=Hand(G_.sk,G_.ho,1.3,-1); EM=embers(170,4,(-5,5,0,26,0,7),FIRE)
    LA=[(lamp((-7,0,16),(0,0,0),5.,5200,'#7fa2ff'),(-8,7,15),(0,9,0)),(lamp((6,0,7),(0,0,0),4.,1500,'#ff7a2a'),(5,15,6),(0,6,1)),(lamp((0,0,5),(0,0,0),3.,260,'#ffc08a'),(1.,-3,4.6),(0,6,1.4))]; back=lamp((0,0,5),(0,0,0),3.,0,'#ff8a4a'); FM=[glow('f0','#ff3000',.75),glow('f1','#ff6a00',1.1),glow('f2','#ffa800',1.7)]; [setattr(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'],'default_value',(0,0,0,1)) for m in FM]; rf=random.Random(8); FL=[(h,[(lathe([(0,-.25),(.16,-.12),(.2,.05),(.12,.4),(0,.95)],FM[k%3],(0,0,-50),(0,0,0),8),rf.random(),rf.uniform(-1,1),rf.uniform(-2.2,2.2),rf.uniform(.7,1.4)) for k in range(46)],bulb((0,0,-50),260,'#ff7a22',.5)) for h,i in TOWN if (i*2+(h.location.x>0))%5 in(0,3)]
    gate=TE>25.; FINAL=TS>=28.29
    if gate and not FINAL: # the "safe" gate at the end of the street, and what it really is
        GT=emp(None,(0,YG,0)); [box((2.1,1.1,7.),WAL,(q*2.75,0,3.5),parent=GT) for q in(-1,1)]; box((3.6,1.1,3.),WAL,(0,0,5.5),parent=GT); [box((.3,.3,4.),OAK,(q*1.72,-.62,2.),parent=GT) for q in(-1,1)]; box((3.9,.34,.34),OAK,(0,-.62,4.05),parent=GT); SG=emp(GT,(0,-.78,5.05)); box((3.5,.16,1.2),OAK,parent=SG); tx=number('SAFE',.8,GOLD,.05); tx.children[0].data.bevel_depth=.012; tx.parent=SG; tx.location=(0,-.12,-.3); WH=box((3.4,.05,4.),glow('safe','#ffb648',1.5),(0,.3,2.),parent=GT); gl=bulb((0,YG-.9,1.9),0,'#ffcf7a',.5); R.seed(3); CF=[(box((.05,.005,.07),[GOLD,SCARF,GL_][k%3],(0,0,-60)),R.uniform(-1.8,1.8),R.uniform(-1.5,3.5),R.uniform(0,2.4),R.random()*6) for k in range(110)]; WR=[Bits((0,YG-.4,2.6),26.95,150,3.,4.5,.3,[WAL,WAL,OAK],9.8,3.,4,(0,-2.2,0)),Bits((0,YG-.4,2.4),26.95,90,3.4,4.,.07,[FIRE],6.,1.2,6,(0,-4,0))]
    def tick(t_):
        t=t_+TS; y=dist(t); x=key(KX,t); z=key(KZ,t); yaw=key(YAW,t); run_=min(1,PL.dist(t+.05)-PL.dist(t))/.4; run_=min(1.,run_); ph=2*PI*t*2.; bob=.05*abs(math.sin(ph))*run_; p=V((x+.03*math.sin(ph)*run_,y,z+bob))
        for h,i in TOWN: k=math.floor((y-9-(2.6+5.3*i))/47.7)+1; h.location.y=2.6+5.3*i+47.7*k; h.hide_render=False
        for h,F_,l in FL:
            l.location=h.location+V((-1.7*(1 if h.location.x>0 else -1),0,6.6)); l.data.energy=420*(1+.25*math.sin(t*27+h.location.x))
            for o,q,u,v,w in F_: k=(t*1.7*w+q)%1; o.location=h.location+V((u*2.1,v,6.5-abs(u)*2.3+1.9*k+.0)); e=1.15*math.sin(min(1,k*4+.15)*1.57)*(1-k)**.8; o.scale=(e*1.7,e*1.7,e*1.35)
        for c,d in HZ: c.location.y=y+d if abs(yaw)<1.5 else y-60
        for l,a,b in LA: l.location=V(a)+V((0,y,0)); l.rotation_euler=(V(b)-V(a)).to_track_quat('-Z','Y').to_euler()
        [o.at(t) for o in TH]; [(setattr(o,'location',(a+.3*math.sin(t*1.7+q),y+(b-y*.9-t)%26-1,.05+(c+1.2*t*(.6+.1*q))%7)),setattr(o,'scale',(.022*(.4+.1*q),)*3)) for a,b,c,q,o in EM]
        L=[(o.t0,.05 if o.T<21 else .035) for o in TH]+[(o.T,.03) for o in TH]; sh=shake(t,L)
        if t<1.3 or 13.5<t<14.8: # he is right behind you
            a=t if t<1.3 else t-13.62; far=5.7+.35*math.sin(t*7) if t<1.3 else 4.3+.3*math.sin(t*9); G_.root.location=(.1*math.sin(t*6),y-far,3.55+.22*abs(math.sin(t*9))); G_.root.rotation_euler=(.28,0,PI); G_.at(t,.62+.3*math.sin(t*11),(.05,.08*math.sin(t*5),.1*math.sin(t*4)),420,1500); k=(a*1.5)%1; hd.at((mix(1.9,-.9,sm(k)),y-2.3,mix(2.9,1.15,sm(k))),(-.5,.5-k,PI),.55*k,.35); back.location=(1.2,y+1.,4.2); back.rotation_euler=(V((0,y-5,2.6))-V(back.location)).to_track_quat('-Z','Y').to_euler(); back.data.energy=420
        elif not gate or t<25.2: G_.root.location=(0,-300,0); hd.at(OFF,(0,0,0)); back.data.energy=0
        fov=mix(70,79,sg(PL.dist(t+.05)-PL.dist(t),.4,.8)); tgt=p+V((.35*math.sin(yaw)*0+math.sin(yaw),math.cos(yaw),.02 if abs(yaw)<1 else .27)); roll=-.15*x*(1 if abs(yaw)<1 else 0)+.012*math.sin(ph)
        if gate and t>=25.2 and not FINAL: # the gate is his mouth
            r=1. if t>=26.95 else 0.; u=E3(sg(t,26.9,27.3)); sn=sg(t,28.02,28.2)**2; far=mix(mix(13.,6.6,u),2.7,sn)-.35*sg(t,27.3,28.); G_.root.location=(.0,y+far if t>26.88 else -300,3.75+.05*math.sin(t*30)*r); G_.root.scale=(3.,)*3; G_.root.rotation_euler=(.2,0,0); G_.at(t,mix(.35+.45*talk(t_)+.7*sg(t,27.9,28.05),.0,sg(t,28.2,28.29)),(.05,.06*math.sin(t*4),.05*math.sin(t*3)),520*r,1300*r); GT.location.y=YG if not r else -400; gl.data.energy=420*(1-r); sh=sh+shake(t,[(26.95,.16),(28.2,.2)]); e=t-25.5; [o.at(t) for o in WR]
            for o,a,b,c,q in CF: o.location=OFF if e<0 or r>=1 else (a+.1*math.sin(t*3+q),y+3.5+b,3.6+c-1.5*e); o.rotation_euler=(t*7+q,t*5+q,q)
            back.location=(1.5,y-1.5,5.); back.rotation_euler=(V((0,y+6,3.4))-V(back.location)).to_track_quat('-Z','Y').to_euler(); back.data.energy=330*r; tgt=tgt+V((0,0,.2*sm(sg(t,26.9,27.2))*(1-sn))); hd.at(OFF,(0,0,0))
        if FINAL: # face to face
            m=talk(t_); k=sg(t,30.5,30.9)**2; G_.root.scale=(1.5,)*3; G_.root.location=(0,3.2-1.6*k,2.75+.03*math.sin(t*3)); G_.root.rotation_euler=(.12,0,0); G_.at(t,.06+.55*m+.55*k,(.05*m,.08*math.sin(t*1.6),.1*(1-k)*math.sin(t*1.2)),130+190*k,120+500*m+900*k); p=V((.2,mix(-3.1,-2.3,sg(t_,0,2.2)),2.2)); tgt=V((0,2.4,2.9)); fov=57; roll=0; back.location=(1.5,-4,5); back.rotation_euler=(V((0,2.4,3))-V(back.location)).to_track_quat('-Z','Y').to_euler(); back.data.energy=70; [setattr(l.data,'energy',(1000,300,40)[i]) or setattr(l,'location',((-4.5,5,6.5),(4.5,5.5,5.5),(0,-3,4))[i]) or setattr(l,'rotation_euler',(V((0,3,3))-V(((-4.5,5,6.5),(4.5,5.5,5.5),(0,-3,4))[i])).to_track_quat('-Z','Y').to_euler()) for i,(l,_,_) in enumerate(LA)]
        look(p+sh,tgt+sh,fov,tuple(p+(tgt-p)*7),14.); cam.rotation_euler=(cam.rotation_euler.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
    return tick
s_a=s_b=s_c=s_d=s_e=s_f=world
run()
