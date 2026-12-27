"""Places. Each set: base camera (p, to, fov), lights(), build() for the still plate. The plate is rendered once; shots only render people."""
FOV=50
SET={'meadow':dict(p=(-2.9,-9.2,1.5),to=(-2.3,0,1.9),fov=50),'arena':dict(p=(0,-9,1.25),to=(0,0,1.95),fov=50),'box':dict(p=(0,-6.2,.9),to=(0,0,1.75),fov=46),'throne':dict(p=(0,-8.6,1.45),to=(0,0,1.95),fov=48),'gate':dict(p=(.35,-9.6,1.35),to=(0,0,2.35),fov=50),'tavern':dict(p=(0,-6.6,1.55),to=(0,0,1.45),fov=50),'sky':dict(p=(0,-9,29.6),to=(0,0,31.6),fov=50),'under':dict(p=(.1,-2.7,.62),to=(0,0,.52),fov=44)}
def camset(name):
    global CAM,CP,FWD,RT,UP,FV,CURSET; CURSET=name; s=SET[name]; CP=Vector(s['p']); to=Vector(s['to']); FV=s['fov']; FWD=(to-CP).normalized(); RT=FWD.cross(Vector((0,0,1))).normalized(); UP=RT.cross(FWD); cd=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',cd); col.objects.link(CAM); sc.camera=CAM; CAM.location=CP; CAM.rotation_euler=(to-CP).to_track_quat('-Z','Y').to_euler(); cd.sensor_fit='VERTICAL'; cd.sensor_height=24; cd.angle=D(FV); cd.clip_end=900
def at(d,x):
    f=Vector((FWD.x,FWD.y,0)).normalized(); p=CP+f*d+RT*x; return p.x,p.y
def lamp(kind,loc,to,e,c,size=1.,soft=.03):
    d=bpy.data.lights.new(kind,kind); d.energy=e; d.color=rgb(c)[:3]
    if kind=='SUN': d.angle=soft
    elif kind=='AREA': d.size=size
    else: d.shadow_soft_size=size
    o=bpy.data.objects.new(kind,d); col.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler() if kind!='POINT' else (0,0,0); return d
def sky(h,k,rot=0,tint=None):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; n=w.node_tree.nodes; l=w.node_tree.links; bg=n['Background']; bg.inputs[1].default_value=k
    if h[0]=='#': bg.inputs[0].default_value=rgb(h); return
    e=n.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(glob.glob(f'{TEX}/polyhaven-hdris-*/{h}/{h}_2k.hdr')[0]); c_=n.new('ShaderNodeTexCoord'); m=n.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value=(0,0,rot); l.new(c_.outputs['Generated'],m.inputs[0]); l.new(m.outputs[0],e.inputs[0]); o=e.outputs[0]
    if tint: mx=n.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; l.new(o,mx.inputs[1]); mx.inputs[2].default_value=rgb(tint); o=mx.outputs[0]
    l.new(o,bg.inputs[0])
def sun(d,e,c,soft=.03): lamp('SUN',Vector(d)*30,(0,0,0),e,c,soft=soft)
KLO='kloofendal_48d_partly_cloudy_puresky'
def lights(name,mood='day'):
    global CURMOOD; CURMOOD=mood
    if name=='meadow':
        if mood=='night': sky('#2f4c88',.75); sun((-.35,.55,.62),3.1,'#a9c4ff',.05); lamp('AREA',tuple(CP+FWD*1.5+UP*1.6-RT*1.5),tuple(CP+FWD*5),120,'#b4c8ff',2.2); lamp('AREA',tuple(CP+FWD*7+RT*3+UP*2.5),tuple(CP+FWD*5),95,'#ffc890',1.2)
        elif mood=='sunset': sky(KLO,.6,.6,'#ffdcc0'); sun((-.75,-.35,.26),4.2,'#ffb070',.04); lamp('AREA',tuple(CP+UP*1.),tuple(CP+FWD*5),45,'#ffe6d6',3)
        elif mood=='morning': sky(KLO,.7,.6,'#ffe2c4'); sun((.70,-.35,.30),4.6,'#ffc07a',.04)
        elif mood=='snow': sky('#cfdcec',.95); sun((-.62,-.5,.42),2.0,'#fff0dc',.12)
        else: sky(KLO,.85,.6); sun((-.62,-.5,.42),4.5,'#ffd6a0',.012)
    if name=='arena': sky(KLO,.8,2.2); sun((-.55,-.62,.55),4.6,'#ffe0b0',.012)
    if name=='sky': sky('#39407e',.85); lamp('AREA',(-3.5,-6,35),(0,0,31.3),420,'#aeb8ff',2.6); lamp('AREA',(3.5,3.,34.5),(0,0,31.5),620,'#b08cff',2.2); lamp('AREA',(0,-4,27.5),(0,0,31),70,'#8a6cff',2.)
    if name=='box': sky(KLO,.75,2.2); sun((-.6,-.7,.6),3.6,'#ffe0b0',.02); lamp('AREA',(1.5,-4.5,2.4),(0,0,1.7),35,'#ffe8d0',2)
    if name=='throne': sky('#8a7a68',.75); lamp('AREA',(0,6.6,5.2),(0,-1,.6),900,'#fff0cf',3.4); lamp('AREA',(-4.6,-1,4.2),(0,0,1),230,'#ffd9a0',2); lamp('AREA',(3.5,-6.5,3.4),(0,0,1.4),430,'#ffe0b8',2.6)
    if name=='gate': sky('#33486e',.55); lamp('AREA',(-3,-7,5),(0,0,1.2),460,'#b4c9f0',3.0); lamp('POINT',(-1.95,-.75,2.55),0,95,'#ff9a45',.12) if False else None; [lamp('AREA',(x,-.9,2.8),(x*.3,-4,1.0),95,'#ff9a45',.5) for x in(-2.36,2.36)]; lamp('AREA',(2.8,1.5,5),(0,-2,1),60,'#b8ccff',2)
    if name in('tavern','under'):
        k=1 if name=='tavern' else .35; sky('#5a4a3a',.35); lamp('AREA',(-1.95,1.6,.9),(0,-1.6,1.1),88*k,'#ff9a4d',1.0); lamp('AREA',(0,-.6,3.5),(0,-.8,0),135*k,'#ffdcb0',1.6); lamp('AREA',(2.4,-5.4,2.6),(0,-.5,1.2),78*k,'#ffe6c8',2.0); lamp('AREA',(4.2,-2.5,3.2),(0,0,1.),60*k,'#8fa9e0',1.4)
        if name=='under': lamp('AREA',(-.9,-1.2,1.0),(0,0,.4),14,'#ffb060',.5)
def quad(x0,x1,y0,y1,z,m): return obj('q',[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)],m,smooth=False)
def wall(size,loc,m,rot=(0,0,0),bev=.02): return box('w',size,m,None,loc,rot,bev=bev,seg=2)
def cyl(r,h,loc,m,r2=None,n=28,cap_=True,parent=None):
    r2=r if r2 is None else r2; v=[];f=[]
    for i in range(n): a=2*math.pi*i/n; v+=[(r*math.cos(a),r*math.sin(a),0),(r2*math.cos(a),r2*math.sin(a),h)]
    f=[(2*i,2*((i+1)%n),2*((i+1)%n)+1,2*i+1) for i in range(n)]+([tuple(2*i+1 for i in range(n)),tuple(2*i for i in reversed(range(n)))] if cap_ else []); o=obj('cy',v,f,m,loc=loc,parent=parent); o.data.polygons.foreach_set('use_smooth',[i<n for i in range(len(f))]); return o
def banner(loc,w,h,c,rz=0,crest=True):
    e=E(None,loc); e.rotation_euler=(0,0,D(rz)); m=cloth(c); rows,cols=16,9; v=[]
    for i in range(rows):
        for j in range(cols): u=i/(rows-1); x=(j/(cols-1)-.5)*w; tail=.18*h*(1-abs(x)/(w/2)) if i==rows-1 else 0; v.append((x,.05*math.sin(j*1.6+u*2)*(.3+u)-.02,-u*h*.84-tail))
    obj('ba',v,[(i*cols+j,i*cols+j+1,(i+1)*cols+j+1,(i+1)*cols+j) for i in range(rows-1) for j in range(cols-1)],m,parent=e); box('ro',(w*1.15,.06,.06),gold(),e,(0,0,.02),bev=.02); [box('tr',(.05*w,.02,h*.80),gold(),e,(s*w*.46,-.045,-h*.41),bev=.01) for s in(-1,1)]; crest and stag(e,gold(),(0,-.08,-h*.42),w*1.15); return e
def candle(loc,h=.2,s=1.):
    cyl(.028*s,h,loc,plain('#efe3c6',.5)); o=cyl(.012*s,.055*s,(loc[0],loc[1],loc[2]+h),glowm('#ffb350',28),.001)
def torch(x,y,z):
    e=E(None,(x,y,z)); box('t',(.09,.09,.6),woodm('#4b2f1a'),e,(0,-.18,0),(-22,0,0),bev=.02); box('ir',(.16,.16,.16),metal('#2f3036',.5),e,(0,-.28,.28),(-22,0,0),bev=.03); box('br',(.12,.3,.08),metal('#2f3036',.5),e,(0,-.03,-.12),bev=.02)
    for i in range(5): a=i*1.3; cyl(.075-.01*i,.24+.05*i,(x+.03*math.cos(a),y-.30+.03*math.sin(a),z+.34),glowm(['#ff8a2a','#ffb347','#ffd27a'][i%3],5),.004,n=9)
def fence(d,x0,x1,seed=0):
    R=np.random.default_rng(seed); w=tex('weathered_planks',1.2); x=x0
    while x<=x1: px,py=at(d,x); box('fp',(.13,.13,1.12+R.uniform(-.08,.1)),w,None,(px,py,.5),(R.uniform(-3,3),R.uniform(-3,3),R.uniform(-9,9)),bev=.03); x+=1.25
    for z in(.42,.84):
        x=x0
        while x<x1: a=Vector((*at(d-.07,x),z+R.uniform(-.03,.03))); b_=Vector((*at(d-.07,x+1.3),z+R.uniform(-.03,.03))); v=b_-a; box('fr',(v.length,.05,.12),w,None,(a+b_)/2,(0,-math.degrees(math.asin(v.z/v.length)),math.degrees(math.atan2(v.y,v.x))),bev=.02); x+=1.25
def bale(loc,rz=0,s=1.,parent=None):
    e=E(parent,loc); e.rotation_euler=(0,0,D(rz)); e.scale=(s,)*3; m=M_('hay',lambda: mat('hay','#c8a24c',.9,bump=1.,bscale=26,noise=.35,nscale=9,stretch=(.6,3,3))); box('ba',(1.15,.62,.60),m,e,(0,0,.3),bev=.06); [box('tw',(.03,.645,.625),cloth('#7a5a30',40),e,(x,0,.3),bev=.01) for x in(-.3,.3)]
    R=np.random.default_rng(int(abs(loc[0]*100))+3); V=[];F=[]; mm=M_('straw',lambda: mat('straw','#d2b25e',.8))
    for i in range(420):
        f=R.integers(3); p=np.array([R.uniform(-.57,.57),-.31,R.uniform(.02,.6)]) if f==0 else np.array([R.uniform(-.57,.57),R.uniform(-.31,.31),.60]) if f==1 else np.array([.575*R.choice([-1,1]),R.uniform(-.3,.3),R.uniform(0,.6)]); d=R.normal(size=3)*np.array([1.4,.5,.5]); d/=np.linalg.norm(d); a=np.cross(d,[.2,1,.4]); a/=np.linalg.norm(a); L=R.uniform(.06,.17); k=len(V); V+=[p-d*L/2-a*.004,p-d*L/2+a*.004,p+d*L/2+a*.003,p+d*L/2-a*.003]; F.append((k,k+1,k+2,k+3))
    obj('st',V,F,mm,smooth=False,parent=e); return e
TUFT={}
def tufts(d,x0,x1,h=1.,hold=True):
    """a strip of blade shapes cut out of the picture, so the photo grass shows in front of feet"""
    R=np.random.default_rng(int(d*100+x0*37)&0xffff); V=[];F=[]; n=int((x1-x0)*420)
    for i in range(n):
        x=R.uniform(x0,x1); dd=d+R.uniform(-.07,.05); px,py=at(dd,x); H_=R.uniform(.05,.17)*h; w=R.uniform(.004,.009); lx=R.uniform(-.05,.05); k=len(V); V+=[(px-RT.x*w,py-RT.y*w,-.05),(px+RT.x*w,py+RT.y*w,-.05),(px+RT.x*lx,py+RT.y*lx,H_)]; F.append((k,k+1,k+2))
    a,b_=at(d,x0),at(d,x1); k=len(V); V+=[(*a,-.03),(*b_,-.03),(*b_,.035*h),(*a,.035*h)]; F.append((k,k+1,k+2,k+3)); o=obj('tuft',V,F,plain('#5f7a2c'),smooth=False); o.is_holdout=hold; o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False; return o
def flowers(n,d0,d1,seed=1):
    R=np.random.default_rng(seed); C=['#ffffff','#b48cf2','#ffb3c4','#ffd34d']
    for i in range(n):
        d=R.uniform(d0,d1); x=R.uniform(-.30,.30)*d; px,py=at(d,x); e=E(None,(px,py,0)); s=R.uniform(.7,1.2)*.8; e.scale=(s,)*3; e.rotation_euler=(R.uniform(-.2,.5),R.uniform(-.2,.2),R.uniform(0,6)); h=R.uniform(.14,.24); box('s',(.008,.008,h),plain('#55702c'),e,(0,0,h/2),bev=.002,seg=1); m=plain(C[R.integers(4)],.6)
        V=[];F=[]
        for p_ in range(6): a=p_*math.pi/3; k=len(V); u=np.array([math.cos(a),math.sin(a)]); q=np.array([-u[1],u[0]]); V+=[(0,0,h),(*(u*.035+q*.02),h+.012),(*(u*.062),h+.004),(*(u*.035-q*.02),h+.012)]; F.append((k,k+1,k+2,k+3))
        obj('pe',V,F,m,smooth=False,parent=e); box('c',(.02,.02,.014),plain('#e8b23a'),e,(0,0,h+.008),bev=.006)
def rack(d,x):
    px,py=at(d,x); e=E(None,(px,py,0)); e.rotation_euler=(0,0,D(14)); w=tex('weathered_planks',1.2); [box('p',(.09,.09,1.25),w,e,(s*.62,0,.6),bev=.02) for s in(-1,1)]; [box('r',(1.4,.07,.08),w,e,(0,-.03,z),bev=.02) for z in(.35,1.0)]
    for i in range(4): s=E(e,(-.42+.28*i,-.12,1.02)); s.rotation_euler=(D(188),D(3*(-1)**i),0); s.scale=(.40,)*3; (sword_wood if i!=2 else sword_steel)(s)
    scan('kite_shield',(px+.95,py-.1,.30),1.0,0,(D(90-14),0,D(20)))
def crowd(phase,rows=6,cols=24,y0=5.9,seed=4):
    R=np.random.default_rng(seed); bank=[]
    for i in range(8):
        for k in range(3):
            p=folk(i); p.look(f'{p.who}_{["see","cheer","laugh"][k]}_{[0,2,1][k]}'); a={0:dict(shR=(-30,8,0),shL=(-30,-8,0),elR=-70,elL=-70),1:dict(shR=(-168,-16,0),shL=(-168,16,0),elR=-12,elL=-12),2:dict(shR=(-120,-20,0),shL=(-150,30,0),elR=-50,elL=-20)}[k]; p.put(0,0,0); p.pose(i*.7+k,**a); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); G=[]
            for o in p.b['root'].children_recursive:
                if o.type=='MESH': me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); G.append(me)
            bank.append(G)
            for o in list(p.b['root'].children_recursive)+[p.b['root']]: bpy.data.objects.remove(o)
    for r in range(rows):
        for c_ in range(cols):
            i=R.integers(8); ph=R.integers(4); fast=R.random()<.8; st=[0,1,1,2][(phase+ph)%4] if fast else 0; x=(c_-cols/2+.5+.25*(r%2))*.72+R.uniform(-.08,.08); e=E(None,(x,y0+r*.85,.95+r*.62+(.14 if st else 0))); e.rotation_euler=(0,0,R.uniform(-.25,.25)-x*.03); e.scale=(R.uniform(.92,1.05),)*3
            for me in bank[i*3+st]: o=bpy.data.objects.new('f',me); col.objects.link(o); o.parent=e
def tower(x,y,r,h,seed=0):
    m=tex('medieval_blocks_05',3.); cyl(r,h,(x,y,-1),m); cyl(r*1.16,.9,(x,y,h-1),m); [box('me',(.5,.4,.7),m,None,(x+r*1.12*math.cos(a),y+r*1.12*math.sin(a),h+.2),(0,0,math.degrees(a)+90),bev=.03) for a in np.linspace(0,2*math.pi,13)[:-1]]; cyl(r*1.22,r*2.5,(x,y,h+.1),tex('roof_slates_02',2.2,(.55,.68,1.)),.02); cyl(.05,1.4,(x,y,h+r*2.5),gold())
    for z in(.45,.72): box('wi',(.42,.2,1.05),plain('#141821',.3),None,(x,y-r*.99,h*z),bev=.08)
    e=banner((x,y-r-.12,h*.62),1.1,3.0,'#23417a')
def b_meadow():
    fence(12.5,-4.4,4.6,3); rack(9.6,-1.75); bale((*at(8.3,1.72),0),-14); bale((*at(8.9,2.25),0),10); bale((*at(8.75,1.95),.60),4,.92); e=E(None,(*at(7.7,-1.9),0)); cyl(.17,.34,(*at(7.9,-1.95),0),tex('medieval_wood',.6),.21); scan('wooden_barrels_01' if False else 'wine_barrel_01',(*at(10.4,2.4),0),1.); flowers(150,4.2,11,2)
    for d,a,b_ in((12.35,-5,5),(9.35,-2.8,-.6),(7.95,1.0,2.9),(7.68,-2.3,-1.6),(10.0,1.7,3.1)): tufts(d,a,b_,1.25)
def b_arena(ph=0):
    quad(-40,40,-14,60,0,tex('sand_01',2.4,(1.,.93,.80))); pl=tex('weathered_planks',1.6,(.95,.8,.65)); wall((26,.16,1.35),(0,5.05,.62),pl); wall((26,.26,.12),(0,5.05,1.34),tex('medieval_wood',1.)); [wall((.22,.24,1.6),(x,4.98,.75),tex('medieval_wood',1.)) for x in np.arange(-12,12.1,2.)]
    for i,x in enumerate(np.arange(-11,11.1,2.)): e=E(None,(x,4.9,.70)); box('sh',(.70,.06,.80),plain(['#23417a','#7d1f2b'][i%2],.5),e,bev=.14,seg=5); box('sg',(.76,.04,.86),gold(),e,(0,.03,0),bev=.15,seg=5); stag(e,gold(),(0,-.045,0),.95)
    for r in range(7): wall((26,.9,.62),(0,5.95+r*.85,.62+r*.62-.31),pl)
    crowd(ph); wall((60,1.,11),(0,17,4.5),tex('castle_wall_varriation',4.)); [wall((.9,1.1,1.),(x,17,10.4),tex('castle_wall_varriation',4.)) for x in np.arange(-29,30,1.9)]; tower(-7.2,16,2.1,13); tower(7.6,16.5,2.3,15); tower(-15,21,2.6,18); tower(1.4,26,3.0,21); tower(15,20,2.4,14)
    for x in(-9.5,-4.8,0,4.8,9.5): cyl(.05,6.2,(x,12.2,1),gold()); b=banner((x,12.1,7.1),1.15,2.6,'#7d1f2b' if int(x*2)%2 else '#23417a')
    R=np.random.default_rng(5)
    for i in range(60): d=R.uniform(2.5,12); px,py=at(d,R.uniform(-.5,.5)*d); box('pb',(R.uniform(.02,.07),)*3,tex('medieval_wall_01',1.),None,(px,py,.01),(R.uniform(0,90),R.uniform(0,90),0),bev=.01,seg=2)
def b_box():
    m=tex('castle_wall_varriation',2.4); wall((14,.6,9),(0,3.4,3),m); wall((9,3,.3),(0,1.4,-.15),tex('marble_tiles',1.2)); dr=cloth('#7d1f2b',60,.6); [cyl(.13,4.4,(x,.05,0),tex('medieval_wood',.8)) for x in(-1.75,1.75)]
    for s in(-1,1):
        v=[];rows,cols=18,20
        for i in range(rows):
            for j in range(cols): u=i/17;k=j/19; v.append((s*(1.72-.95*k*(1-u*.85)**1.3-.04),.02+.06*math.sin(j*1.9)*(1-.4*u),3.9-u*3.2-.35*math.sin(k*3.1)*(1-u)))
        obj('dr',v,[(i*cols+j,i*cols+j+1,(i+1)*cols+j+1,(i+1)*cols+j) for i in range(rows-1) for j in range(cols-1)],dr); box('ti',(.28,.2,.1),gold(),None,(s*1.62,-.03,1.35),bev=.04)
    wall((4.2,.5,.42),(0,-.02,4.0),dr,bev=.12); wall((4.3,.54,.08),(0,-.03,3.77),gold()); [box('ta',(.05,.05,.2),gold(),None,(x,-.28,3.68),bev=.015) for x in np.arange(-2,2.1,.2)]; banner((-1.0,3.0,3.5),.8,2.2,'#23417a'); banner((1.0,3.0,3.5),.8,2.2,'#23417a'); banner((0,3.0,4.1),.9,2.6,'#7d1f2b')
def rail(): # stone balcony in front of the royals, part of the moving layer
    m=tex('castle_wall_varriation',2.4); wall((4.6,.34,.16),(0,-.62,.98),m,bev=.04); wall((4.6,.28,.12),(0,-.62,.06),m); [cyl(.075,.8,(x,-.62,.12),m,.075) for x in np.arange(-2.1,2.2,.3)]; e=E(None,(0,-.83,.90)); 
    b=banner((0,-.84,1.02),1.5,1.35,'#23417a'); [box('ga',(.10,.09,.08),plain(['#f2ede0','#d98fa0','#5f7a3c'][i%3],.7),None,(x,-.84,1.02-.13*abs(math.sin(x*2.1))),(20*i,30*i,0),bev=.03) for i,x in enumerate(np.arange(-2.1,2.15,.09))]
def b_throne():
    st=tex('castle_wall_varriation',3.2); quad(-8,8,-10,9,0,tex('marble_tiles',1.6,(.95,.86,.76))); wall((16,.5,10),(0,7.6,4.9),st); wall((.5,20,10),(-6.2,0,4.9),st); wall((.5,20,10),(6.2,0,4.9),st); rug=cloth('#7a1a24',50,.3); wall((1.9,18,.03),(0,-1,.015),rug,bev=.01); [wall((.09,18,.035),(s*.88,-1,.018),gold(),bev=.01) for s in(-1,1)]
    [wall((4.6-.7*i,2.6-.5*i,.18),(0,5.4+.2*i,.09+.18*i),tex('marble_tiles',1.2)) for i in range(3)]; wall((1.5,2.3,.04),(0,5.0,.56),rug)
    e=E(None,(0,5.9,.54)); g=gold(); v=cloth('#7a1a24',50); box('se',(1.2,.9,.55),g,e,(0,0,.3),bev=.06); box('cu',(1.0,.8,.14),v,e,(0,-.03,.62),bev=.06); box('bk',(1.25,.18,2.2),g,e,(0,.42,1.35),bev=.08); box('bc',(.92,.08,1.6),v,e,(0,.31,1.35),bev=.08); stag(e,g,(0,.24,2.35),1.7); [box('ar',(.16,.85,.14),g,e,(s*.58,0,.92),bev=.05) for s in(-1,1)]; [cyl(.09,.5,(s*.58,6.32,2.95),g,.02) for s in(-1,1)]
    for x in(-2.6,0,2.6): wall((1.25,.14,4.6),(x,7.35,4.6 if x else 5.1),glowm('#ffe6b8',2.6)); [wall((.06,.2,4.6),(x+dx,7.28,4.6 if x else 5.1),metal('#2f3036',.5)) for dx in(-.6,-.2,.2,.6)]; [wall((1.3,.2,.06),(x,7.28,z),metal('#2f3036',.5)) for z in np.arange(2.6,7,.7)]
    for i,(cx_,cz) in enumerate([(x+dx,z) for x in(-2.6,0,2.6) for dx in(-.4,0,.4) for z in np.arange(2.95,6.9,.7)]): wall((.36,.05,.62),(cx_,7.25,cz),glowm(['#3b6fd0','#d04a4a','#e0a030','#4aa070','#7a4fc0'][(i*7)%5],1.3))
    for y in(-4.5,-1.2,2.1,5.2):
        for s in(-1,1): cyl(.42,8,(s*3.7,y,0),tex('medieval_blocks_05',2.2)); wall((1.15,1.15,.4),(s*3.7,y,.2),tex('marble_tiles',1.)); wall((1.1,1.1,.35),(s*3.7,y,6.6),tex('marble_tiles',1.)); banner((s*3.62,y-.47,5.6),.72,2.5,'#23417a' if s<0 else '#7d1f2b')
    for y in(-3,.4,3.7):
        for s in(-1,1): cyl(.03,1.5,(s*2.35,y,0),metal('#2f3036',.45)); wall((.5,.06,.05),(s*2.35,y,1.5),metal('#2f3036',.45)); [candle((s*2.35+dx,y,1.52),.2,1.2) for dx in(-.2,0,.2)]

    for i in range(8): p=folk(i); s=-1 if i%2 else 1; p.put(s*(2.95+.25*(i%3)),1.0+i*.55,-s*42); p.pose(i,shR=(-34,6,0),shL=(-34,-6,0),elR=-80,elL=-80); p.look(f'{p.who}_smileR_0')
    for s in(-1,1): f=P('ra','man',SKIN['a'],'foe'); f.put(s*1.75,4.6,-s*12); f.pose(0,shR=(-20,14,0),elR=-60); f.look('ra_focus_0'); sp=E(None,(s*1.75-.42,4.35,0)); cyl(.03,2.7,(0,0,0),woodm(),parent=sp); cyl(.08,.35,(0,0,2.7),metal('#c9d0dc',.2),.005,parent=sp)
def b_gate():
    st=tex('castle_wall_varriation',3.0,(.62,.70,.85)); g=tex('cobblestone_floor_08',2.2,(.50,.56,.70)); g.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.85; g.node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value=.07; quad(-14,14,-9,4,0,g); wall((3.4,.8,9),(-3.35,.4,4.4),st); wall((8,.8,9),(5.65,.4,4.4),st); wall((8,.8,9),(-9,.4,4.4),st); wall((3.4,.8,4.6),(0,.4,6.7),st); tower(-6.4,1.0,1.7,11); tower(6.6,1.2,1.7,12)
    m=tex('medieval_blocks_05',1.3,(.7,.76,.9))
    for a in np.linspace(0,180,15): box('vo',(.50,1.0,.43),m,None,(1.86*math.cos(D(a)),-.04,2.85+1.86*math.sin(D(a))),(0,-a,0),bev=.03)
    for s in(-1,1): [box('vb',(.5,1.0,.46),m,None,(s*1.88,-.04,.24+.48*i),(0,0,0),bev=.03) for i in range(6)]
    pl=tex('medieval_wood',1.3,(.85,.72,.62)); ir=metal('#2b2d33',.5)
    for s in(-1,1): wall((1.66,.16,2.9),(s*.835,.12,1.45),pl); [wall((.02,.18,4.4),(s*(.12+.27*i),.10,2.2),plain('#1a120c',.9)) for i in range(6)]; [wall((1.6,.05,.13),(s*.83,.0,z),ir) for z in(.55,1.5,2.55)]; [box('nl',(.06,.05,.06),ir,None,(s*(.15+.27*i),-.03,z),bev=.02) for z in(.55,1.5,2.55) for i in range(6)]
    for a in np.linspace(4,176,40): wall((.16,.16,.95),(.86*math.cos(D(a)),.13,2.9+.86*math.sin(D(a))),pl,(0,90-a,0)) if False else None
    v=[(0,.05,2.88)]+[(1.7*math.cos(D(a)),.05,2.88+1.7*math.sin(D(a))) for a in np.linspace(0,180,24)]; obj('ar',v,[(0,i,i+1) for i in range(1,24)],pl,smooth=False); wall((.02,.02,2.85),(0,.03,1.45),glowm('#ffb964',9)); torch(-2.36,-.10,2.5); torch(2.36,-.10,2.5)
    R=np.random.default_rng(8); lf=plain('#48622f',.7)
    for a in np.linspace(-14,194,150): r=2.12+R.uniform(-.09,.09); x,z=r*math.cos(D(a)),2.85+r*math.sin(D(a)); s=R.uniform(.07,.15); box('fl',(s,s*.7,s*.8),[plain('#f4efe4',.6),plain('#efc9cf',.6),lf][R.integers(3)],None,(x,-.62+R.uniform(-.06,.05),z),(R.uniform(0,90),R.uniform(0,90),R.uniform(0,90)),bev=.03,seg=2)
    for s in(-1,1): banner((s*3.2,-.08,5.4),1.05,3.3,'#e9e2d2'); wall((.7,.2,1.5),(s*3.2,-.02,7.2),glowm('#ffbe6a',3.2)); [wall((.05,.24,1.5),(s*3.2+dx,-.03,7.2),ir) for dx in(-.2,0,.2)]
    [wall((4.6-.5*i,.5,.14),(0,-.55+.22*i,.07+.13*i),tex('medieval_wall_01',1.4,(.6,.66,.8))) for i in range(2)]; scan('wooden_crate_01',(3.1,-1.1,0),1.2,22); scan('wine_barrel_01',(-3.2,-1.0,0),1.1); scan('wine_barrel_01',(-3.9,-1.5,0),1.1,50)
def b_tavern():
    fl=tex('wood_floor_worn',2.2,(.9,.72,.55)); quad(-7,7,-7,4.5,0,fl); st=tex('medieval_wall_01',3.4,(1.,.92,.82),bump=.25); wall((14,.4,5),(0,3.4,2.4),st); wall((.4,14,5),(-4.9,0,2.4),st); wall((.4,14,5),(4.9,0,2.4),st); bm=tex('medieval_wood',1.2,(.75,.58,.45)); [wall((.28,.3,4.4),(x,3.15,2.2),bm) for x in(-4.6,-1.55,1.55,4.6)]; [wall((10,.26,.3),(0,3.1,z),bm) for z in(1.25,3.35)]; [wall((.26,10,.3),(x,-1,3.75),bm) for x in(-3.6,-1.2,1.2,3.6)]; wall((14,14,.1),(0,-1,4.0),tex('old_planks_02',1.6,(.5,.4,.32)))
    hs=tex('medieval_blocks_05',1.4,(.8,.7,.62)); wall((1.75,.7,.5),(-2.05,2.9,1.95),hs); [wall((.42,.7,1.8),(-2.05+s*.68,2.9,.9),hs) for s in(-1,1)]; wall((1.35,.6,2.),(-2.05,3.0,3.2),hs); wall((1.4,.1,1.6),(-2.05,3.18,.8),plain('#120b07',.95))
    for i in range(16): a=i*2.4; cyl(.13-.005*i,.34+.05*(i%5),(-2.05+.36*math.cos(a)*(i/16),2.85+.12*math.sin(a),.16),glowm(['#ff6a18','#ff9a2e','#ffc861'][i%3],3.5),.004,n=9)
    [cyl(.08,1.0,(-3.75,2.8+.14*i,.10+.05*i),bm) and None for i in range(0)]; [box('lg',(.95,.13,.13),woodm('#3a2416'),None,(-2.05,2.72+.13*i,.12+.05*(i%2)),(0,4,8*(-1)**i),bev=.05) for i in range(3)]
    for i,(x,z) in enumerate(((1.75,.0),(2.5,.0),(2.12,.62))): scan('wine_barrel_01',(x,2.6,z+.0),.95,i*40)
    for z in(1.75,2.35):
        wall((2.5,.32,.06),(.1,3.0,z),bm)
        for i in range(12): x=-.95+.19*i; (cyl(.05,.2,(x,2.98,z+.03),plain(['#3f5a34','#5a2f24','#6b5a2c'][i%3],.15)) and cyl(.018,.10,(x,2.98,z+.23),plain('#3f3a24',.2))) if i%3 else mug((x,2.98,z+.03),.8)

    for x,y,rz in((-1.75,.9,8),(1.85,.7,-12)):
        table((x,y),rz); [mug((x+dx,y+dy,.80),1.) for dx,dy in((-.35,-.1),(.2,.15),(.42,-.18))]; candle((x-.05,y+.02,.80),.16); [scan('wooden_stool_01',(x+dx,y+dy,0),1.,30*dx) for dx,dy in((-.5,.62),(.5,.6))]
    banner((-.95,2.95,3.0),.45,.9,'#5c2a22',crest=False); e=E(None,(1.55,2.9,2.75)); [box('an',(.8,.05,.09),bm,e,rot=(0,a,0),bev=.02) for a in(40,-40)]
def mug(loc,s=1.,parent=None):
    e=E(parent,loc); e.scale=(s,)*3; w=woodm('#7a5230'); ir=metal('#6b6b70',.4); cyl(.075,.19,(0,0,0),w,.068,n=16,parent=e); [cyl(.079-.003*i,.018,(0,0,.03+.12*i),ir,n=16,parent=e) for i in range(2)]; box('h',(.03,.03,.13),w,e,(.125,0,.10),bev=.01); [box('h',(.06,.03,.03),w,e,(.10,0,z),bev=.01) for z in(.045,.155)]
    for i in range(7): a=i*.9; box('fo',(.06,.06,.05),plain('#f4ead2',.7),e,(.035*math.cos(a),.035*math.sin(a),.195),bev=.022,seg=3)
    return e
def table(xy,rz=0,w=1.7,d=.85,h=.78):
    e=E(None,(xy[0],xy[1],0)); e.rotation_euler=(0,0,D(rz)); m=tex('old_planks_02',1.1,(.95,.78,.62)); [box('tp',(w,d/4-.01,.07),m,e,(0,-d/2+d/8+i*d/4,h-.035),bev=.015) for i in range(4)]; [box('lg',(.11,.11,h-.06),m,e,(sx*(w/2-.16),sy*(d/2-.12),(h-.06)/2),bev=.02) for sx in(-1,1) for sy in(-1,1)]; [box('cr',(w-.3,.06,.09),m,e,(0,sy*(d/2-.12),.24),bev=.02) for sy in(-1,1)]; return e
def b_under():
    quad(-5,5,-4,3,0,tex('wood_floor_worn',1.3,(.85,.68,.52))); wall((8,.3,4),(0,1.15,2),tex('medieval_wall_01',2.6,(1.,.9,.8),bump=.25)); bm=tex('medieval_wood',.9,(.75,.58,.45)); wall((8,.12,.2),(0,.96,.1),bm); wall((1.5,.42,.07),(0,.45,.80),tex('old_planks_02',.9,(.9,.72,.56))); [wall((.12,.36,.78),(x,.45,.39),bm) for x in(-.62,.62)]; scan('wine_barrel_01',(1.05,.7,0),.75); straw(None,(.45,.05,.03),40,.09,3,5); mug((-.36,-.15,.07),1.0).rotation_euler=(D(90),0,D(60)); [box('cb',(.05,.05,.04),tex('medieval_wall_01',1.),None,(x,y,.02),(0,0,x*200),bev=.01) for x,y in((-.3,-.5),(.55,-.35),(.8,.1),(-.8,-.1))]
PLATES=['meadow','arena0','arena1','arena2','arena3','box','throne','gate','tavern','under']
def render_setup(W,spp,H=None):
    r=sc.render; r.resolution_x=W; r.resolution_y=H or W*16//9; r.film_transparent=False; r.image_settings.file_format='PNG'; q=sc.cycles; q.samples=spp; q.use_adaptive_sampling=True; q.adaptive_threshold=.04; q.use_denoising=True; q.max_bounces=5; q.diffuse_bounces=3; q.glossy_bounces=3; q.sample_clamp_indirect=4; q.caustics_reflective=False; q.caustics_refractive=False; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.38
def plate(name,W,spp,out):
    import cv2
    fresh(); LIBM.clear(); s=name.rstrip('0123'); camset(s); lights(s); globals()['b_'+s](*([int(name[-1])] if s=='arena' else [])); render_setup(W,spp); p='/tmp/plate.png'; sc.render.filepath=p
    if s=='meadow': g=quad(-14,14,-9,14,0,plain('#5f7a2c',.95)); g.is_shadow_catcher=True; sc.render.film_transparent=True; sc.render.image_settings.color_mode='RGBA'
    bpy.ops.render.render(write_still=True); im=cv2.imread(p,-1)
    if s=='meadow': b=cv2.resize(cv2.imread(HERE+'/toe.jpg'),(im.shape[1],im.shape[0]),interpolation=cv2.INTER_AREA).astype(np.float32); a=im[...,3:].astype(np.float32)/255; im=(b*(1-a)+im[...,:3]*a).astype(np.uint8)
    cv2.imwrite(out,im[...,:3],[1,95])
