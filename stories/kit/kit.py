"""Shared stage for the story reels. In stories/<slug>/shots.py: exec(open(<this file>).read()), define s_<shot id>() for every shot in tl.json (each builds its set and returns tick(t)), then run().
python shots.py <width> <samples> <outdir> <a-b>   (frames of the whole reel, 30 fps); every shot runs in its own process. STEP=n renders every n-th frame, SHOT=id only that shot."""
import sys,os,json,subprocess
B=os.path.dirname(os.path.abspath(__file__)); KIT=B+'/../kit'; W_,S_,OUT,AB=sys.argv[1:5]; A0,A1=map(int,AB.split('-')); ONE=os.environ.get('SHOT'); os.makedirs(OUT,exist_ok=True)
TL=json.load(open(B+'/tl.json')); T0=0
for s in TL: s['start']=T0; T0+=s['frames']
if not os.environ.get('CHILD'):
    bad=0
    for s in TL:
        a,b=max(A0,s['start']),min(A1,s['start']+s['frames'])
        if a<b and ONE in(None,s['id']): bad|=subprocess.call([sys.executable,os.path.abspath(__file__),W_,S_,OUT,f'{a}-{b}'],env={**os.environ,'SHOT':s['id'],'CHILD':'1'})
    sys.exit(bad)
sys.argv=['world.py',W_,S_,OUT+'/x.png','lib']; _story=__file__; __file__=KIT+'/world.py'; __name__='lib'; exec(compile(open(__file__).read(),__file__,'exec')); __file__=_story; HERE=B=os.path.dirname(os.path.abspath(_story)); import time,shutil
SH=next(s for s in TL if s['id']==ONE); DUR=SH['frames']/30; CUE=SH.get('cue',[]); R.seed(ONE); rng=np.random.default_rng(len(ONE)*7+ord(ONE[0]))
E3=lambda k:1-(1-min(1,max(0,k)))**3; sg=lambda t,a,b:min(1,max(0,(t-a)/(b-a))); sm=lambda k:k*k*(3-2*k); mix=lambda a,b,k:a+(b-a)*k
# ---- bridges, stone by stone, every stone tagged so it can be laid or thrown
TAG='x'; _blk=block
def block(*a,**k):
    n=len(STONES); _blk(*a,**k)
    for o in STONES[n:]: o['tag']=TAG
def core(q,w,MO):
    out=[]
    for q in(q.geoms if hasattr(q,'geoms') else [q]):
        q=q.simplify(.01)
        if q.geom_type!='Polygon' or q.area<.05: continue
        tri=list(shapely.constrained_delaunay_triangles(q).geoms); idx={}; K=lambda p:idx.setdefault((round(p[0],4),round(p[1],4)),len(idx)); F_=[[K(p) for p in list(t.exterior.coords)[:3]] for t in tri]; rings=[[K(p) for p in r.coords] for r in(q.exterior,*q.interiors)]; P=list(idx); n=len(P); me=bpy.data.meshes.new('core')
        me.from_pydata([(x,-w+.03,z) for x,z in P]+[(x,w-.03,z) for x,z in P],[],[tuple(k) for k in F_]+[tuple(i+n for i in k[::-1]) for k in F_]+[(a,b,b+n,a+n) for L in rings for a,b in zip(L,L[1:]) if a!=b]); me.update(); out.append(obj('core',me,MO))
    return out
def span(wl,arches,holes=(),topf=top,parts='ring fill core para road plug',w=1.6,x0=9.6,face_s=(.42,1.)):
    global TAG
    ST=stone('st_face','rock_boulder_dry','#e0c9a2',wl,.55); RG=stone('st_ring','rock_face_03','#ead9b8',wl,.3,.5); MO=stone('st_mortar','rock_pitted_mossy','#8d7c60',wl,.4,.8); C={}; disc=lambda x,z,r:G.Point(x,z).buffer(r,64); hs=[(s*x,z,r) for x,z,r in holes for s in(-1,1)]; ht=lambda r:.32 if r>.4 else .22
    cut=shapely.union_all([disc(x,z,r) for x,z,r,th,n in arches]+[G.box(x-r,-3,x+r,z) for x,z,r,th,n in arches]+[disc(*h) for h in hs]); rings=shapely.union_all([disc(x,z,r+th) for x,z,r,th,n in arches]+[G.box(x-r-.02,-3,x+r+.02,z) for x,z,r,th,n in arches]+[disc(x,z,r+ht(r)) for x,z,r in hs]); body=G.Polygon([(-x0,-2.6)]+[(x,topf(x)) for x in np.linspace(-x0,x0,80)]+[(x0,-2.6)])
    ys=[(-w-.07,-w+.55),(w-.55,w+.07)]; mids=[(-w+.55,-.35),(-.35,.35),(.35,w-.55)]
    def ring(x,z,r0,r1,a0,a1,n,mat,yy,tag):
        global TAG
        for i in range(n):
            a,b=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n; TAG=f'{tag}{i}'; P=[(x+r*math.cos(q),z+r*math.sin(q)) for r,q in[(r0,a),(r0,(a+b)/2),(r0,b),(r1,b),(r1,(a+b)/2),(r1,a)]]; [block(G.Polygon(P),*y,mat,jit=.035) for y in yy]
    if 'ring' in parts: [ring(x,z,r,r+th,-.12 if r>3 else 0,math.pi+(.12 if r>3 else 0),n,RG,ys+mids,f'ring{k}_') for k,(x,z,r,th,n) in enumerate(arches)]
    if 'hring' in parts or 'fill' in parts: [ring(x,z,r,r+ht(r),0,2*math.pi,max(9,int(r*20)),RG,ys,'hole') for x,z,r in hs]
    if 'plug' in parts:
        TAG='plug'
        for x,z,r in hs: [block(G.Polygon([(x,z)]+[(x+r*.97*math.cos(q),z+r*.97*math.sin(q)) for q in np.linspace(a,a+2*math.pi/3,9)]),-w-.05,-w+.6,ST) for a in(.4,.4+2*math.pi/3,.4+4*math.pi/3)]
    if 'fill' in parts:
        TAG='fill'; face=body.difference(rings); z=-2.6
        while z<6.5:
            h=R.uniform(.3,.44); x=-x0-R.random()*.6
            while x<x0:
                l=R.uniform(*face_s); q=G.box(x,z,x+l,z+h).intersection(face); x+=l
                if not q.is_empty: [block(q,*y,ST) for y in ys]
            z+=h
    C['core']=core(body.difference(cut),w,MO) if 'core' in parts else []
    if 'para' in parts:
        TAG='para'; x=-x0
        while x<x0:
            l=R.uniform(.5,.95); a,b=x,x+l; x+=l
            for y in(-w,w-.34): block(G.Polygon([(a,topf(a)),(b,topf(b)),(b,topf(b)+.5),(a,topf(a)+.5)]),y-.02,y+.36,ST); block(G.Polygon([(a,topf(a)+.5),(b,topf(b)+.5),(b,topf(b)+.68),(a,topf(a)+.68)]),y-.1,y+.44,RG,jit=.02)
    if 'road' in parts: X,Y=np.meshgrid(np.linspace(-x0,x0,120),np.linspace(-w+.3,w-.3,24)); grid(X,Y,np.vectorize(topf)(X)+.02+(fbm(X*2,Y*2,3)-.5)*.1,DIRT,'road'); C['core'].append(bpy.data.objects['road'])
    L=[]
    for o in STONES: r=R; L.append(dict(o=o,h=o.location.copy(),tag=o['tag'],x=o.location.x,y=o.location.y,z=o.location.z,r=r.random(),s=V((r.uniform(-5,5),r.uniform(-5,5),r.uniform(-5,5))),v=V((r.uniform(-1,1),r.uniform(-1,1),r.uniform(0,1)))))
    STONES.clear(); C['s']=L; return C
OFF=V((0,0,-90))
def home(s): s['o'].location=s['h']; s['o'].rotation_euler=(0,0,0)
def fly(s,t,t0,v,wl,spin=1.): # thrown at t0 with speed v, sinks
    u=t-t0
    if u<=0: return home(s)
    p=s['h']+v*u+V((0,0,-4.9*u*u)); s['o'].location=OFF if p.z<wl-1.2 else p; s['o'].rotation_euler=s['s']*u*spin
def drop(s,t,t0,h=5.,d=.24): # laid from above, with a small bounce
    u=(t-t0)/d
    if u<0: s['o'].location=OFF; return
    s['o'].location=s['h']+V((0,0,h*(1-min(u,1))**1.4 if u<1 else .07*abs(math.sin((u-1)*5))*math.exp(-(u-1)*2.2))); s['o'].rotation_euler=s['s']*.12*(1-min(u,1))
def hide(L,k=True): [setattr(o,'hide_render',k) for o in L]
# ---- living water
class River:
    def __init__(s,muddy=True,y1=110,n=(720,320)):
        f=lambda a,b,n:np.linspace(a,b,n); a,b,c=int(n[0]*.48),int(n[0]*.18),int(n[0]*.34); ys=np.concatenate([f(-26,-3,a)[:-1],f(-3,8,b)[:-1],f(8,y1,c)]); s.U,s.Y=np.meshgrid(f(-1,1,n[1]),ys); s.X=s.U*10.5+cx(s.Y); s.d=np.abs(s.X-cx(s.Y)); s.mat=water(muddy); s.o=grid(s.X,s.Y,s.X*0,s.mat,'river',foam=s.X*0); s.maps=[(n,n.inputs['Scale'].default_value[1]) for n in s.mat.node_tree.nodes if n.type=='MAPPING']; s.co=np.stack([s.X,s.Y,s.X*0],-1).reshape(-1,3).astype(np.float32)
    def put(s,Z,foam,flow): s.co[:,2]=Z.ravel(); me=s.o.data; me.vertices.foreach_set('co',s.co.ravel()); me.attributes['foam'].data.foreach_set('value',foam.ravel().astype(np.float32)); me.update(); [setattr(n.inputs['Location'],'default_value',(0,k*flow,0)) for n,k in s.maps]
    def calm(s,t,wl=-1.1,v=1.3,extra=0,ex=0): Yt=s.Y+v*t; s.put(wl+(fbm(s.X*1.1,Yt*.8,3,5)-.5)*.14+extra,.42*ss(s.d,5.4,7.2)+ex,v*t)
    def flood(s,t,D,U,a=1.,chute=1.,open_=None,v=8.,hyd=1.,front=None,back=0.):
        X,Y=s.X,s.Y; Yt=Y+v*t; Ys=Y+v*.28*t; up=ss(Y,-1.2,1.); op=(np.exp(-(X/4.3)**4) if open_ is None else open_)*ss(Y,-8,-.6)*chute; w=fbm(X*.4,Yt*.2,3,4)-.5; big=fbm(X*.42+w,Ys*.2,11,4,.45)-.5; rid=(1-np.abs(2*fbm(X*.75+w*3,Yt*.24,9,4,.5)-1))**2; H_=U-D
        Z=D*(1-up)+U*up+op*H_*.8*(1-up)+a*(big*(2.4-1.5*up)+(rid-.5)*(.75-.4*up)+(fbm(X*2.6,Yt*.9,6,4)-.5)*.2); hy=np.exp(-((Y+8.5+X*X*.05)/1.5)**2)*(1-up)*hyd; Z=Z+hy*(.5+.9*(fbm(X*1.2,Y*1.2+t*3,21,5)-.4)); foam=.12+.55*ss(rid,.72,.98)+.3*op+.62*hy+back*np.exp(-((Y-2.2)/.8)**2)-.12*up
        if front is not None: k=ss(Y,front-1,front+5); lip=np.exp(-((Y-front-2.2)/2.2)**2); Z=(-1.1+(fbm(X*1.1,Y*.8+t,3,5)-.5)*.1)*(1-k)+Z*k+lip*(1.5+1.6*(fbm(X*.8,t*2+Y*.2,31,5)-.4)); foam=foam*k+lip*1.1
        s.put(Z,foam,v*t)
SPR=[]
class Spray: # a fountain of drops: born all the time between on and off, each lives `life` seconds
    def __init__(s,c,n,sp,vy=0,up=4,spread=(.8,.8,.3),life=.8,on=-9,off=99,size=1.,once=None):
        s.c=c; s.n=n; s.life=life; s.on,s.off=on,off; s.once=once; g=rng; s.p=g.normal(size=(n,3))*spread; s.v=g.normal(size=(n,3))*[sp,sp,sp*.6]+[0,vy,up]; s.b=g.random(n)*life; s.z=(g.random(n)**7*.018+.003)*size; SPR.append(s)
    def at(s,t):
        if s.once is not None: a=np.full(s.n,t-s.once); ok=(a>0)&(a<s.life*2.2)
        else: a=(t-s.b)%s.life; ok=(t-a>=s.on)&(t-a<s.off)
        c=np.array(s.c(t) if callable(s.c) else s.c); a=a[:,None]; return (c+s.p+s.v*a+[0,0,-4.9]*a*a)[ok],((s.v+[0,0,-9.8]*a)*.4)[ok],s.z[ok]
TMP=[]; SPM=spraymat()
def sprays(t):
    P=[s.at(t) for s in SPR]; P=[p for p in P if len(p[0])]
    if P: TMP.append(drops(*[np.concatenate(k) for k in zip(*P)],SPM))
def jet_at(t,x,z,r,v0,mat,seed,pw=1.): # a rope of water out of a hole
    T=np.linspace(0,1.35,80); a=np.linspace(0,2*np.pi,56); TT,AA=np.meshgrid(T,a,indexing='ij'); s=TT-t*1.1; n=fbm(np.cos(AA)*2.2+seed+9,np.sin(AA)*2.2+s*2.+40,seed,5,.55)-.5; n2=fbm(np.cos(AA)*5+seed+9,np.sin(AA)*5+s*5+60,seed+3,5,.6)-.5; rad=r*(.93+.35*TT+1.1*ss(TT,.5,1.35))*(1+n*(.3+.8*TT)+n2*(.16+.5*TT)); y=-1.55-v0*pw*TT; zz=z+.4*TT-4.9*TT**2; X=x+np.cos(AA)*rad; Z=zz+np.sin(AA)*rad*(1-.1*TT); TMP.append(grid(X,y+n*.8*TT,Z,mat,'jet',foam=.1+.75*TT+n2*1.1))
def mist(L,mat): return [card((x,y,z),w,w*h,mat) for x,y,z,w,h in L]
def rain(n=900,k=.32):
    m=N('rain'); e=m.n('Emission'); e.inputs[0].default_value=hexc('#dfe6ea'); e.inputs[1].default_value=.55; t=m.n('BsdfTransparent'); x=m.n('MixShader'); x.inputs[0].default_value=k; m.l(t.outputs[0],x.inputs[1]); m.l(e.outputs[0],x.inputs[2]); m.l(x.outputs[0],m.t.nodes['Material Output'].inputs[0]); P=rng.random((n,3))
    def at(t):
        c=np.array(cam.location); z=((P[:,2]*14-t*17)%14); q=np.stack([c[0]-7+P[:,0]*14+z*.12,c[1]+2+P[:,1]*13,c[2]-6+z],1); w=np.array([.0045,0,0]); d=np.array([.07,0,.62]); v=np.stack([q-w,q+w,q+w+d,q-w+d],1).reshape(-1,3); o=mesh(v,np.arange(n*4).reshape(-1,4),m.m,'rain'); o.visible_shadow=False; TMP.append(o)
    return at
class Prop: # a scanned model on one handle
    def __init__(s,name,k=None,scale=1.,skip=()):
        s.e=bpy.data.objects.new('prop',None); COL.objects.link(s.e); L=[o for o in lib(name) if not any(q in o.name for q in skip)]; L=L if k is None else [L[k%len(L)]]; s.p=[]
        for o in L: c=o.copy(); COL.objects.link(c); c.parent=None; m=o.matrix_world.copy(); c.parent=s.e; c.matrix_parent_inverse=Matrix(); c.matrix_basis=m; s.p.append(c)
        s.e.scale=(scale,)*3
    def at(s,p,r=(0,0,0)): s.e.location=p; s.e.rotation_euler=r
class Act: # a flat character: pose, hop, squash, sway
    def __init__(s,names,p,k=.86,rz=0.): s.c=Cut(names,1500,1500,k); s.o=s.c.o; s.p=V(p); s.rz=rz; Act.n=getattr(Act,'n',0)+1; s.dy=V((0,.0031*Act.n,0)); s.o.rotation_euler=(0,0,rz); s.o.location=s.p; s.sd=R.random()*6 # dy: two cards at the same depth make each other see-through
    def at(s,t,name=None,d=(0,0,0),lean=0.,hop=0.,sq=.022,rate=7.): 
        if name: s.c.show(name)
        b=math.sin(t*rate+s.sd); s.o.location=s.p+s.dy+V(d)+V((0,0,abs(math.sin(t*rate/2+s.sd))*hop)); s.o.scale=(1-sq*b,1,1+sq*b); s.o.rotation_euler=(0,lean+.02*math.sin(t*3.1+s.sd),s.rz)
fl=lambda t,L,r=8.: L[int(t*r)%len(L)]
g3=lambda x,y,d=-.04:(x,y,H(x,y)+d)
def calmset(wl=-1.1,near=1500,trees=130,ex=.3): global EXP; EXP=ex; sky('kloofendal_48d_partly_cloudy_puresky',.8,.6,((-.7,-.45,.5),4.4,'#ffd9a0',.012)); valley(wl); village(); hz=mistmat('#dfe6ea',.3,.5); [card((x,y,z),w,h,hz) for x,y,z,w,h in[(-14,52,10,90,20),(18,72,14,130,30),(0,110,20,200,50)]]; dress(wl,near,trees)
def stormset(wl=.2,near=1200,trees=130,ex=.45): global EXP; EXP=ex; sky('overcast_soil_puresky',.62,2.4,((-.8,-.3,.36),5.,'#ffc98a',.03)); valley(wl); village(); hz=mistmat('#a9b0b2',.42,.5); [card((x,y,z),w,h,hz) for x,y,z,w,h in[(-14,50,10,90,20),(18,72,14,130,30),(0,110,20,200,50)]]; dress(wl,near,trees)
def shake(t,L): return V((sum(a*math.exp(-(t-q)*6)*math.sin((t-q)*61) for q,a in L if t>=q),0,sum(a*math.exp(-(t-q)*6)*math.sin((t-q)*47+1) for q,a in L if t>=q)))
ONEA=[(0,CZ,RI,.62,31)]
def trunks(n,sc_=1.): return [Prop(['dead_tree_trunk','dead_tree_trunk_02'][i%2],None,sc_*R.uniform(.8,1.1)) for i in range(n)]
# ---- more places than the valley
EXP=.35
def lamp(loc,to,size,e,col='#ffffff'): l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=e; l.color=hexc(col)[:3]; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); COL.objects.link(o); return o
def bulb(loc,e,col='#ffcf8a',r=.12): l=bpy.data.lights.new('p','POINT'); l.energy=e; l.shadow_soft_size=r; l.color=hexc(col)[:3]; o=bpy.data.objects.new('p',l); o.location=loc; COL.objects.link(o); return o
def scanned(name,tex_,scale=.5,tint='#ffffff',k=.6,bump=1.,wet=0.,world=False): # a photo-scanned surface; scale = repeats per metre; world=True lines it up across objects
    m=N(name); q=flat(m,tex_,scale) if world else scan(m,tex_,m.coord((scale,)*3)); m.l(m.mixc(k,q['diff'],hexc(tint),'MULTIPLY'),m.b.inputs['Base Color']); m.l(m.mixc(wet,q['rough'],(.08,.08,.08,1)),m.b.inputs['Roughness']); m.bump(q['disp'],bump,.05); return m.m
def paintmat(name,col,rough=.35,metal_=0.,coat=.3,dirt=.25): # painted or plain metal with a little dirt and wear
    m=N(name); n=m.noise(m.coord((1.7,)*3),2.2,8,.68); c=m.mixc(m.math('MULTIPLY',mask(m,n,.5,.72),dirt),hexc(col),hexc('#4a3a2a')); m.l(c,m.b.inputs['Base Color']); m.b.inputs['Metallic'].default_value=metal_; m.b.inputs['Coat Weight'].default_value=coat; m.l(m.math('ADD',rough,m.math('MULTIPLY',n,.18)),m.b.inputs['Roughness']); m.bump(n,.12,.02); return m.m
def glass(name='glass',tint='#eaf6f4',rough=.02): m=N(name); m.b.inputs['Base Color'].default_value=hexc(tint); m.b.inputs['Transmission Weight'].default_value=1.; m.b.inputs['Roughness'].default_value=rough; m.b.inputs['IOR'].default_value=1.12; return m.m
def glow(name,col,e): m=N(name); m.b.inputs['Emission Color'].default_value=hexc(col); m.b.inputs['Emission Strength'].default_value=e; m.b.inputs['Base Color'].default_value=hexc(col); return m.m
def plane(x0,x1,y0,y1,z,mat,n=60,bumps=0.,seed=1): X,Y=np.meshgrid(np.linspace(x0,x1,n),np.linspace(y0,y1,n)); return grid(X,Y,X*0+z+(fbm(X*.8,Y*.8,seed)-.5)*bumps,mat,'plane')
def cloth_grid(X,Y,Z,mat): TMP.append(grid(X,Y,Z,mat,'cloth')); return TMP[-1] # one frame of moving cloth, rope sheet, flag...: call it from tick with this frame's shape
def rope_at(pts,r=.03,mat=None): TMPC.append(curve([pts],r,mat or ropemat())); return TMPC[-1] # one frame of a moving rope
TMPC=[]
class Puffs: # inked cartoon dust or smoke: burst n clouds at c at time t0. kind: 'd' sand, 'g' grey, 'b' brown
    def __init__(s,c,t0,n=9,kind='d',size=1.,sp=2.2,up=1.2,life=.9): s.c,s.t0,s.life=V(c),t0,life; s.o=[Cut([f'dust{kind}{i%3}'],560,560,size).o for i in range(n)]; s.r=[(R.uniform(-1,1),R.uniform(-.7,.2),R.uniform(0,1),R.uniform(.6,1.25),R.uniform(0,.12)) for _ in s.o]; s.sp,s.up=sp,up
    def at(s,t):
        for o,(x,y,z,k,d) in zip(s.o,s.r):
            u=(t-s.t0-d)/s.life
            if not 0<u<1: o.location=OFF; continue
            e=1-(1-u)**2.4; o.location=s.c+V((x*s.sp*e,y*s.sp*.5*e,z*s.up*e+.1)); q=k*(math.sin(min(1,u*2.6)*1.57)*(1-u**3)); o.scale=(q,q,q); o.rotation_euler=(0,x*u*1.5,0)
class Flash: # an explosion's light and fire ball
    def __init__(s,c,t0,e=6000,size=1.4): s.t0=t0; s.l=bulb(c,0,'#ffb14a',.5); s.e=e; s.b=lathe([(0,-1)]+[(math.sin(a),-math.cos(a)) for a in np.linspace(.1,3.04,14)]+[(0,1)],glow('fire','#ff8a1f',18),c,seg=24); s.k=size
    def at(s,t): u=t-s.t0; s.l.data.energy=s.e*math.exp(-u*7)*(u>=0); q=s.k*(1-(1-min(1,u/.12))**3)*max(0,1-u/.3) if u>0 else 0; s.b.scale=(max(q,1e-3),)*3
# ================= render
def run():
  tick=globals()['s_'+ONE](); r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.samples=SPP; c.use_adaptive_sampling=True; c.adaptive_threshold=.04; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=6; c.transparent_max_bounces=40; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=3; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=4; r.use_persistent_data=False
  r.resolution_x=W; r.resolution_y=W*16//9; r.resolution_percentage=100; r.image_settings.file_format='JPEG'; r.image_settings.quality=94; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=EXP
  for f in range(A0,A1,int(os.environ.get('STEP','1'))):
      a=time.time(); t=(f-SH['start'])/30
      for o in TMP: d=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
      TMP.clear(); [bpy.data.objects.remove(o) for o in TMPC]; TMPC.clear(); tick(t); sprays(t); r.filepath=f'{OUT}/{f:04d}.jpg'; bpy.ops.render.render(write_still=True); print('FRAME',f,ONE,round(time.time()-a,1),'s',flush=True)
