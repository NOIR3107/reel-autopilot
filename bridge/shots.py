"""The river that eats bridges, animated. python shots.py <width> <samples> <outdir> <a-b>   (frames of the whole reel, 30 fps). Each shot runs in its own process."""
import sys,os,json,subprocess
B=os.path.dirname(os.path.abspath(__file__)); W_,S_,OUT,AB=sys.argv[1:5]; A0,A1=map(int,AB.split('-')); ONE=os.environ.get('SHOT'); os.makedirs(OUT,exist_ok=True)
TL=json.load(open(B+'/tl.json')); T0=0
for s in TL: s['start']=T0; T0+=s['frames']
if not ONE:
    bad=0
    for s in TL:
        a,b=max(A0,s['start']),min(A1,s['start']+s['frames'])
        if a<b: bad|=subprocess.call([sys.executable,os.path.abspath(__file__),W_,S_,OUT,f'{a}-{b}'],env={**os.environ,'SHOT':s['id']})
    sys.exit(bad)
sys.argv=['world.py',W_,S_,OUT+'/x.png','lib']; __file__=B+'/world.py'; __name__='lib'; exec(compile(open(__file__).read(),__file__,'exec')); import time,shutil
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
    def __init__(s,names,p,k=.86,rz=0.): s.c=Cut(names,1500,1500,k); s.o=s.c.o; s.p=V(p); s.rz=rz; s.o.rotation_euler=(0,0,rz); s.o.location=s.p; s.sd=R.random()*6
    def at(s,t,name=None,d=(0,0,0),lean=0.,hop=0.,sq=.022,rate=7.): 
        if name: s.c.show(name)
        b=math.sin(t*rate+s.sd); s.o.location=s.p+V(d)+V((0,0,abs(math.sin(t*rate/2+s.sd))*hop)); s.o.scale=(1-sq*b,1,1+sq*b); s.o.rotation_euler=(0,lean+.02*math.sin(t*3.1+s.sd),s.rz)
fl=lambda t,L,r=8.: L[int(t*r)%len(L)]
g3=lambda x,y,d=-.04:(x,y,H(x,y)+d)
def calmset(wl=-1.1,near=1500,trees=130,ex=.3): global EXP; EXP=ex; sky('kloofendal_48d_partly_cloudy_puresky',.8,.6,((-.7,-.45,.5),4.4,'#ffd9a0',.012)); valley(wl); village(); hz=mistmat('#dfe6ea',.3,.5); [card((x,y,z),w,h,hz) for x,y,z,w,h in[(-14,52,10,90,20),(18,72,14,130,30),(0,110,20,200,50)]]; dress(wl,near,trees)
def stormset(wl=.2,near=1200,trees=130,ex=.45): global EXP; EXP=ex; sky('overcast_soil_puresky',.62,2.4,((-.8,-.3,.36),5.,'#ffc98a',.03)); valley(wl); village(); hz=mistmat('#a9b0b2',.42,.5); [card((x,y,z),w,h,hz) for x,y,z,w,h in[(-14,50,10,90,20),(18,72,14,130,30),(0,110,20,200,50)]]; dress(wl,near,trees)
def shake(t,L): return V((sum(a*math.exp(-(t-q)*6)*math.sin((t-q)*61) for q,a in L if t>=q),0,sum(a*math.exp(-(t-q)*6)*math.sin((t-q)*47+1) for q,a in L if t>=q)))
OLD3=[(-5.2,.35,1.95,.42,11),(0,.35,1.95,.42,11),(5.2,.35,1.95,.42,11)]; flat3=lambda x:3.45+.25*math.cos(x/9.6*1.5); ONEA=[(0,CZ,RI,.62,31)]
def trunks(n,sc_=1.): return [Prop(['dead_tree_trunk','dead_tree_trunk_02'][i%2],None,sc_*R.uniform(.8,1.1)) for i in range(n)]
# ================= the shots: each builds its set and returns tick(t)
def s_hook(): # the flood eats a bridge, the mayor runs for it
    look((-2.6,-16.6,3.9),(.5,0,2.75),50,(0,-1.7,3),4.); stormset(.6); C=span(.6,OLD3,(),flat3); RV=River(); HIT=.2; rn=rain(); M=Act([f'mayor_run{i}' for i in range(6)]+['mayor_shock'],(0,-1.0,3.75),1.4); lg=trunks(4,1.15); sk=[(HIT,.22),(1.05,.12),(2.0,.14),(2.75,.16)]; PI=lambda s:1.85<s['x']<3.35 and s['z']<3.8; TIP=[s for s in C['s'] if PI(s)]
    def t0(s):
        if PI(s): return 99
        x=s['x']; return HIT+(x+2.6)*.235+s['r']*.12 if -2.6<x<3.4 else HIT+(-2.6-x)*.17+s['r']*.2 if x<0 else 1.62+(x-3.4)*.12+s['r']*.2
    for s in C['s']: s['t0']=t0(s) if s['z']<9 else 99; out=s['x']*.35; s['vel']=V((out+s['v'].x*1.6,-4.2-3.4*s['r'],2.2+3.2*s['v'].z))
    for x,q in((-2.6,HIT),(0,.95),(5.2,1.75),(-5.6,1.0),(2.6,2.75)): Spray((x,-1.8,1.4),5200,2.6,-3,5.2,(1.1,.6,.7),.75,once=q,size=1.15)
    for x in(-5.2,0,5.2): Spray((x,-3.4,1.1),3000,1.3,-2.4,2.6,(1.3,.7,.25),.7)
    mist([(0,-5,1.7,8,.6),(-5,-6,1.4,6,.6),(5,-6,1.4,6,.6)],mistmat('#e6dfd0',.45)); MM=[Prop('rock_07',i,1.) for i in range(0)]
    def tick(t):
        [fly(s,t,s['t0'],s['vel'],.6) for s in C['s']]; hide(C['core'],t>HIT+.05); w=.05*math.exp(-max(0,t-2.75)*1.5)*(t>2.75)*math.sin(t*16)+.012*math.sin(t*9)*(t>1.6); [setattr(s['o'],'location',s['h']+V((w*(s['z']+1),0,0))) for s in TIP]; op=sum(np.exp(-((RV.X-c)/1.9)**4) for c in(-5.2,0,5.2)); k=sm(sg(t,HIT,HIT+1.)); RV.flood(t+3,.6-.1*k,2.2-.7*k,.72,.8,op*(1-k)+k*np.exp(-(RV.X/8)**6),8.5,.6*(1-k*.5),back=.5)
        x=mix(-1.9,2.6,sg(t,0,1.5)); on=t>1.5; z=flat3(x)+.02+(.24*abs(math.sin(t*15)) if not on else 0); M.at(t,'mayor_shock' if on else f'mayor_run{int(t*15)%6}',(x+w*5.5,.55*on,z-3.75),.0 if not on else .13*math.sin(t*9)+w*2,0,.03,15 if on else 7); 
        for i,l in enumerate(lg): u=t-[HIT,1.1,1.9,2.75][i]; q=[-2.6,-5.,5.,1.2][i]; y=-u*8.5+.2 if u>0 or i else -u*13+.5; l.at((q+.5*math.sin(t*2+i),y,1.35+.5*math.sin(t*5+i*2)+(1.3*math.exp(-(u*3)**2) if i==0 else 0)),(.25*math.sin(t*4+i),.3*math.sin(t*3+i),1.4+.5*i+t*.7))
        rn(t); cam.location=V((-2.6+.3*t,-16.6+.45*t,3.9))+shake(t,sk)
    return tick
def meet(cam_y=0.): # where the three stand in the grass, near the camera
    return dict(bruno=g3(-11.12,-12.35),mayor=g3(-10.32,-12.75),nell=g3(-9.52,-13.0))
def s_gold():
    look((-12.6,-18.,H(-12.6,-18.)+1.75),(-4.4,0,4.5),50,(-10.1,-13.,5),2.2); calmset(); C=span(-1.1,OLD3,(),flat3); q=meet(); RV=River(False)
    for s in C['s']:
        if -3.2+.5*math.sin(s['z']*5)<s['x']<6.4+.5*math.sin(s['z']*4): s['o'].hide_render=True
    hide(C['core']); BR=Act(['bruno_proud','bruno_talk0','bruno_talk1'],q['bruno'],.86,-.45); M=Act(['mayor_talk0','mayor_talk1'],q['mayor'],.86,-.45); L=Act(['nell_calm','nell_think'],q['nell'],.8,-.45)
    def tick(t):
        RV.calm(t); M.at(t,fl(t,['mayor_talk0','mayor_talk1','mayor_talk0','mayor_talk0','mayor_talk1'],5.5) if t<2.6 else 'mayor_talk0',(0,0,.0),.05*math.sin(t*5),.05,.03,9); BR.at(t,'bruno_proud' if t<1.5 else fl(t,['bruno_talk0','bruno_talk1'],4),(0,0,0),-.03+.05*sm(sg(t,1.3,1.7)),.07*(t>1.5),.03,8); L.at(t,'nell_calm' if t<1.7 else 'nell_think',(0,0,0),0,0,.018,5); cam.location=V((-12.6+.03*t,-18.05+.13*t,H(-12.6,-18.)+1.75))
    return tick
def s_jam(): # logs pile up on the legs until they give way
    look((-7.6,-6.8,11.2),(.5,1.5,1.5),54,(-1,0,3),5.); stormset(.2,900); C=span(.2,OLD3,(),flat3); RV=River(); rn=rain(500,.2); lg=trunks(11,1.25); BK=CUE[0] if CUE else 2.35; S=[(-2.6,.1),(2.4,.35),(-1.4,.6),(3.4,.8),(-3.4,1.),(1.,1.2),(-2.,1.45),(2.8,1.6),(0.,1.8),(-3.,1.95),(1.8,2.1)]
    for s in C['s']: s['t0']=BK+abs(s['x']-.0)*.05+s['r']*.12 if abs(s['x'])<7.2 else 99; s['vel']=V((s['v'].x*2,-5.-3*s['r'],2.6+3*s['v'].z))
    for x in(-2.6,2.6): Spray((x,2.2,1.9),3000,1.1,1.,2.6,(1.4,.5,.2),.6)
    Spray((0,-.5,2.6),9000,3.,-3,5.,(3.,.7,.8),.8,once=BK); FK=[Act([f'f{i}_1',f'f{i}_0'],(x,0,flat3(x)+.03),1.0,-.6) for i,x in((0,-1.6),(3,.2),(2,1.7))]
    def tick(t):
        U=.9+2.0*sm(sg(t,.2,BK)); k=sm(sg(t,BK,BK+.6)); op=sum(np.exp(-((RV.X-c)/1.9)**4) for c in(-5.2,0,5.2))*.5; RV.flood(t+5,.2+.6*k,U-1.*k,.8,.8+.3*k,op*(1-k)+k,7.,.6,back=.7*(1-k)); sh=.035*sg(t,1.2,BK)
        for s in C['s']:
            fly(s,t,s['t0'],s['vel'],.0)
            if t<s['t0'] and abs(s['x'])<7.2: s['o'].location=s['h']+V((math.sin(t*50+s['r']*40)*sh,-sh*2,math.sin(t*43+s['r']*30)*sh))
        hide(C['core'],t>=BK)
        for i,(l,(x,q)) in enumerate(zip(lg,S)): y=max(2.3+(i%3)*.5,2.6+(q+.45-t)*15); on=y<2.3+(i%3)*.5+.01; b=max(0,t-BK); l.at((x+.1*math.sin(t*4+i),y-b*9,U*(1-.3*k)+.1+(i//3)*.28*on+.12*math.sin(t*7+i)),(.15*math.sin(i*3),.22*math.cos(i*2)+.05*math.sin(t*6+i),1.35+.55*math.sin(i*4)+(0 if on else (y-3)*.12)+b))
        for i,f in enumerate(FK): b=max(0,t-BK); f.at(t,f.c.n[1] if t<.9+.2*i else f.c.n[0],(0,-3*b,5.5*b-4.9*b*b),b*3*(1 if i%2 else -1),.16*(t>.9+.2*i),.03,14)
        rn(t); cam.location=V((-7.6+.3*t,-6.8+.1*t,11.2-.3*t))+shake(t,[(q+.45,.05) for _,q in S]+[(BK,.25)])
    return tick
def ringi(s): return int(s['tag'].split('_')[1]) if s['tag'].startswith('ring') else None
def s_nolegs(): # two half arches grow, then fall in
    look((-4.6,-20.,3.9),(.1,0,2.2),48,(0,-1.6,3),4.); calmset(); C=span(-1.1,ONEA,parts='ring'); RV=River(False); FA=CUE[0] if CUE else 2.5; L=Act(['nell_ham0','nell_ham1','nell_ham2','nell_shock','nell_point'],(-1.1,-9.4,-.82),1.05); RF=bpy.data.objects.new('raft',None); COL.objects.link(RF); [box((1.9,.24,.2),PINE if i%2 else OAK,(0,-.6+i*.26,0),parent=RF) for i in range(6)]; [box((.16,1.6,.1),OLD,(q,.05,.14),parent=RF) for q in(-.6,.6)]
    for s in C['s']: i=ringi(s); k=min(i,30-i); s['k']=k; s['side']=1 if i<15 else -1; s['t0']=-1. if k<3 else .02+(k-3)*.2+(s['y']+1.6)*.02 if k<=12 else 99
    for q,x in((FA+.62,-2.4),(FA+.7,2.4),(FA+.85,0)): Spray((x,-.6,-.9),4200,2.1,0,5.6,(1.3,.9,.2),.8,once=q)
    def tick(t):
        RV.calm(t,ex=.8*np.exp(-((RV.X/4)**4+((RV.Y)/4)**4))*sm(sg(t,FA+.6,FA+.9)))
        for s in C['s']:
            if s['k']>12: s['o'].location=OFF; continue
            if t<FA: drop(s,t,s['t0'],4.); z=.03*sg(t,1.6,FA)*s['k']/12; s['o'].location.z-=z*(s['k']) if t>s['t0']+.3 else 0; continue
            u=t-FA-(12-s['k'])*.028
            if s['k']<3 or u<0: s['o'].location=s['h']+V((0,0,-.03*s['k']**2/12)); continue
            fly(dict(s,h=s['h']+V((0,0,-.03*s['k']**2/12))),u,0,V((-s['side']*(1.1+.8*s['r']),s['v'].y*.8,.3*s['r'])),-1.1,.55)
        q=max(0,t-FA-.95); bb=.05*math.sin(t*3)+.75*math.exp(-((q-.35)/.25)**2)*(q>0); rk=.05*math.sin(t*2.4)+.3*math.sin(q*7)*math.exp(-q*1.5)*(q>0)
        L.at(t,fl(t,['nell_ham1','nell_ham1','nell_ham2','nell_ham0'],12) if t<FA-.25 else ('nell_point' if t<FA+.05 else 'nell_shock'),(0,0,bb),.5*rk,.0,.03,9); RF.location=(-1.1,-9.4,-.98+bb); RF.rotation_euler=(rk*.5,rk,.2); cam.location=V((-4.6+.3*t,-20.+.55*t,3.9))+shake(t,[(FA+.65,.12)])
    return tick
def timber(): # the wooden frame under the arch
    P=[]; r=RI-.16; n=10
    for y in(-1.2,0,1.2):
        A_=[V((r*math.cos(q),y,CZ+r*math.sin(q))) for q in np.linspace(.12,math.pi-.12,n+1)]; P+=[(a,b,.26,.3) for a,b in zip(A_,A_[1:])]+[(V((A_[i].x*.34,y,-1.6)),A_[i],.18,.2) for i in range(1,n)]+[(V((-4.6,y,.7)),V((4.6,y,.7)),.22,.24)]
    return [beam(a,b,w,h,PINE if i%3 else OAK) for i,(a,b,w,h) in enumerate(P)]
def s_wood():
    look((3.6,-17.5,2.6),(-.2,0,2.7),46,(0,-1.6,3.5),4.); calmset(); C=span(-1.1,ONEA,parts='ring'); RV=River(False); WD=[dict(o=o,h=o.location.copy(),r=R.random(),re=o.rotation_euler.copy()) for o in timber()]; KEY=CUE[0] if CUE else 2.6; L=Act(['nell_ham0','nell_ham1','nell_ham2','nell_jump'],(-.95,-.2,CZ+RI+.6),1.02)
    for s in C['s']: i=ringi(s); k=min(i,30-i); s['k']=k; s['t0']=.75+k*.11+(s['y']+1.6)*.03 if k<15 else KEY
    Spray((0,-.4,4.75),900,1.3,0,2.,(.3,.8,.1),.4,once=KEY+.24)
    def tick(t):
        RV.calm(t)
        for i,w in enumerate(WD): u=(t-.02-i*.0085)/.2; w['o'].location=OFF if u<0 else w['h']+V((0,0,-3.2*(1-E3(u))+.12*math.sin(min(u,2)*3.14)*(u>1)))
        [drop(s,t,s['t0'],6. if s['k']<15 else 3.2) for s in C['s']]
        on=t>.75+13*.11+.3; L.at(t,('nell_ham0' if t<KEY-.35 else 'nell_ham1' if t<KEY+.16 else fl(t,['nell_ham2','nell_ham1'],10)),(0,0,0 if on else 30),0,.0,.03,8); k=sm(sg(t,.9,KEY)); cam.location=V((mix(3.6,1.7,k),mix(-17.5,-11.,k),mix(2.6,4.6,k)))+shake(t,[(KEY+.24,.12)]); cam.rotation_euler=(V((-.2,0,mix(2.7,4.7,k)))-cam.location).to_track_quat('-Z','Y').to_euler()
    TK=tick; tick.wd=WD; tick.C=C; tick.L=L; tick.RV=RV; return tick
def s_itself(): # the frame drops away, the arch stays
    TK=s_wood(); C,WD,RV,L=TK.C,TK.wd,TK.RV,TK.L; look((-3.2,-18.5,2.4),(.1,0,3.),48,(0,-1.6,3),4.); SPR.clear(); [Spray((x,-.4,-.9),2600,1.7,0,4.2,(1.1,1.2,.2),.8,once=q) for x,q in((-2.5,.85),(1.6,.95),(3.4,1.05),(-.4,1.1))]
    def tick(t):
        RV.calm(t); [home(s) for s in C['s']]
        for w in WD: u=t-.12-w['r']*.22; p=w['h']+V((w['h'].x*.25*max(0,u),0,-4.9*max(0,u)**2)); w['o'].location=OFF if p.z<-2.4 else p; q=w['re']; w['o'].rotation_euler=(q.x,q.y+max(0,u)*(w['r']-.5)*5,q.z)
        L.at(t,'nell_jump' if t>.75 else 'nell_ham0',(.95,0,0),0,.62*(t>.75),.05,11); cam.location=V((-3.2+.5*t,-18.5+.9*t,2.4))
    return tick
def s_heavy(): # full sides pinch the crown until the middle pops
    look((-3.6,-19.,3.2),(.1,0,3.2),50,(0,-1.7,4),4.); calmset(); C=span(-1.1,ONEA,(),parts='ring fill para'); RV=River(False); POP=CUE[0] if CUE else 2.35; L=Act(['nell_calm','nell_shock','nell_fly','nell_jump'],(0,-.6,top(0)+.55),1.02); BR=Act(['bruno_proud','bruno_talk1'],g3(9.4,-4.6),1.4)
    for s in C['s']:
        i=ringi(s); s['k']=i; a=abs(s['x'])
        if i is None: s['t0']=.05+(9.6-a)*.07+max(0,s['z'])*.1+s['r']*.12 if s['tag']=='fill' else 1.15+(9.6-a)*.03
        s['br']=POP+.08+a*.09+s['r']*.12 if a<5.4 and s['z']>1.2 else 99; s['vel']=V((s['x']*.35+s['v'].x*1.2,-1.6-1.8*s['r'],(4.6 if a<1. else 1.5)*(1-.1*a)+2*s['v'].z))
    Spray((0,-1.2,5.),1500,2.2,-1,3.4,(.8,.7,.2),.5,once=POP); [Spray((x,-2,-.9),4000,1.9,-.5,5.,(1.2,.9,.2),.8,once=POP+q) for x,q in((0,1.05),(-2.5,1.15),(2.6,1.2))]
    def tick(t):
        RV.calm(t); k=sm(sg(t,1.35,POP)); 
        for s in C['s']:
            if t>=s['br']: fly(s,t,s['br'],s['vel'],-1.1,.8); continue
            if s['k'] is None: drop(s,t,s['t0'],5.5)
            else: home(s)
            a=abs(s['x'])
            if t>1.3 and (s['k'] is not None or t>s['t0']+.25): s['o'].location=s['h']+V((-math.copysign(.16*k*ss(a,1.,5.),s['x'])+math.sin(t*55+s['r']*50)*.02*k,0,.62*k*math.exp(-(a/1.5)**2)))
        z=.62*k; u=max(0,t-POP); L.at(t,'nell_calm' if t<1.45 else 'nell_shock' if t<POP else 'nell_fly',(1.2*u,-1.*u,-1.05*(1-sm(sg(t,1.15,1.4)))+(z if t<POP else .62+8.6*u-4.9*u*u)),0 if t<POP else u*4.2,0,.03,14 if t>1.45 else 6); BR.at(t,fl(t,['bruno_proud','bruno_talk1'],5) if t>POP else 'bruno_proud',(0,0,0),0,.1*(t>POP),.03,8); cam.location=V((-3.6+.3*t,-19.+.8*min(t,POP),3.2))+shake(t,[(POP,.2)])
    return tick
wallt=lambda x:4.75+.2*math.cos(x/9.6*1.5); TINY=[(0,-1.2,1.25,.42,13)]
def s_more(): # Bruno's answer: a solid wall
    look((-5.6,-15.5,3.),(.3,0,3.6),50,(0,-1.7,4),4.); calmset(); C=span(-1.1,TINY,(),wallt,'ring fill para'); RV=River(False); BR=Act(['bruno_stone','bruno_haul','bruno_talk1','bruno_proud'],(-1.2,-.9,wallt(0)+.62),1.25)
    for s in C['s']: s['t0']=-1. if s['tag'].startswith('ring') or s['z']<.4 else (s['z']-.4)*.3+s['r']*.16+abs(s['x']+1)*.015 if s['tag']=='fill' else 1.5+abs(s['x']+1)*.03
    def tick(t):
        RV.calm(t); [home(s) if s['t0']<0 else drop(s,t,s['t0'],6.) for s in C['s']]; lv=min(wallt(0)+.62,.6+t/.3*1.) if t<1.6 else wallt(0)+.62; BR.at(t,fl(t,['bruno_stone','bruno_haul'],4) if t<1.85 else fl(t,['bruno_talk1','bruno_proud'],4),(0,0,lv-wallt(0)-.62),0,.16,.04,11)
        cam.location=V((-5.6+.5*t,-15.5+.2*t,3.+.35*t))+shake(t,[(.3*i,.05) for i in range(1,8)])
    return tick
def s_holes(): # Nell knocks the stones out
    look((-6.2,-13.6,3.3),(-4.1,0,3.1),50,(-4,-1.7,3),4.); calmset(-1.1,1100); C=span(-1.1,ONEA,HOLES); RV=River(False); PL=[s for s in C['s'] if s['tag']=='plug']; Q=CUE or [.35,.6,.85]; L=Act(['nell_ham0','nell_ham1','nell_ham2','nell_point'],(-4.75,-2.35,1.02),1.0); [box((2.6,.3,.1),PINE if i%2 else OAK,(-4.7,-2.6+i*.31,.95)) for i in range(3)]; [curve([[(x,-2.3,1.),(x,-2.05,top(x)+.7),(x,-1.2,top(x)+.72)]],.035,ropemat()) for x in(-5.85,-3.55)]
    for s in PL: n=min(range(3),key=lambda i:abs(abs(s['x'])-HOLES[i][0])); s['t0']=Q[n]+.05*(s['x']>0); s['vel']=V((s['v'].x*1.3,-6.5-2*s['r'],1.4+1.6*s['v'].z)); 
    for n,(x,z,r) in enumerate(HOLES): [Spray((q*x,-1.9,z),int(900*r)+200,1.3,-3,1.2,(r*.5,.2,r*.5),.45,once=Q[n]+.05*(q>0)) for q in(-1,1)]; [Spray((q*x,-7.6,-.95),2400,1.5,-1,4.4,(.7,.7,.2),.7,once=Q[n]+.95) for q in(-1,1)]
    def tick(t):
        RV.calm(t); [fly(s,t,s['t0'],s['vel'],-1.1) for s in PL]; h=next((q for q in Q if -.12<t-q<.13),None); L.at(t,'nell_ham1' if h and t<h else 'nell_ham2' if h else 'nell_ham0' if t<Q[-1]+.2 else 'nell_point',(0,0,0),0,0,.03,8); cam.location=V((-6.2+.25*t,-13.6+.6*t,3.3))+shake(t,[(q,.09) for q in Q])
    return tick
def s_cheese(): # Bruno and the town laugh at it
    look((-12.6,-18.,H(-12.6,-18.)+1.75),(-4.4,0,4.5),50,(-10.1,-13.,5),2.2); calmset(); span(-1.1,ONEA,HOLES,parts='ring fill hring core para road'); RV=River(False); q=meet(); BR=Act(['bruno_talk0','bruno_talk1','bruno_talk2','bruno_laugh'],g3(-10.75,-12.75),.92,-.45); F_=[Act([f'f{i}_laugh',f'f{i}_2',f'f{i}_0'],p,k,-.45) for i,p,k in((0,g3(-9.5,-12.2),.8),(3,g3(-8.6,-11.6),.84),(1,g3(-10.2,-10.6),.84),(2,g3(-8.9,-9.6),.9))]; END=CUE[0] if CUE else 2.5
    def tick(t):
        RV.calm(t); BR.at(t,fl(t,['bruno_talk0','bruno_talk2','bruno_talk1','bruno_talk0','bruno_talk1'],6) if t<END else fl(t,['bruno_laugh','bruno_talk1'],7),(0,0,0),.05*math.sin(t*6)-.04,.05+.06*(t>END),.03,9); [f.at(t,fl(t+i*.13,[f'{f.c.n[0]}',f.c.n[1]],6),(0,0,0),.06*math.sin(t*8+i),.12,.035,12+i) for i,f in enumerate(F_)]; cam.location=V((-12.6+.1*t,-18.+.35*t,H(-12.6,-18.)+1.75))
    return tick
def s_his(): # the flood climbs Bruno's wall until the wall goes
    look((-4.2,-17.5,10.2),(.3,1.2,3.5),54,(0,-1.7,4),5.); stormset(-.6,1000); C=span(-.6,TINY,(),wallt,'ring fill para core road'); RV=River(); rn=rain(); Q=CUE or [1.5,3.9]; HT,BO=Q; BR=Act(['bruno_proud','bruno_talk1','bruno_panic','bruno_shout','bruno_barrel1'],(-1.,-.9,wallt(0)+.62),1.25); lg=trunks(5,1.2); JM=water(True); LK=[(-3.4,2.6,.13,HT+.7),(2.2,3.3,.12,HT+1.),(4.6,1.6,.15,HT+1.3),(-1.6,1.2,.16,HT+1.5),(-5.8,3.4,.1,HT+1.7),(.6,3.9,.12,HT+1.85)]
    for s in C['s']: a=math.hypot(s['x']-.2,(s['z']-2.2)*1.2); s['t0']=BO+a*.035+s['r']*.05 if abs(s['x'])<7.4 and s['z']>-1.5 else 99; s['vel']=V((s['x']*.9+s['v'].x*2,-9-5*s['r'],2.5+4.5*s['v'].z+.5*s['z']))
    Spray((0,-2.2,2.6),16000,4.2,-8,4.5,(3.4,.8,1.3),.9,once=BO,size=1.5); Spray((0,1.6,5.2),6000,2.4,.5,4.6,(5.,.5,.3),.6,on=HT,off=BO,size=1.1); Spray((0,-7,1.4),9000,2.6,-5,3.6,(4,1.5,.5),.8,on=BO+.25,size=1.3); mm=mist([(0,-7,2.6,13,.6),(-4,-10,2.,9,.6),(4,-10,2.,9,.6)],mistmat('#e6dfd0',.55))
    def tick(t):
        fr=mix(62,1.,sg(t,.0,HT)**.85) if t<HT else None; U=mix(2.2,5.6,sm(sg(t,HT,BO-.2))); k=sm(sg(t,BO,BO+.45)); D=-.6+(.4*sg(t,HT+.6,BO)); 
        if t<HT: RV.flood(t+2,-.9,2.2,1.,0.,None,9.,0.,front=fr)
        else: RV.flood(t+2,mix(D,2.4,k),mix(U,3.6,k),mix(.45,1.35,k),k,np.exp(-(RV.X/8)**6),mix(5,13,k),k,back=.8*(1-k))
        [fly(s,t,s['t0'],s['vel'],-.6+2*k,1.2) for s in C['s']]; hide(C['core'],t>=BO+.02); hide(mm,t<BO+.1); sh=.03*sg(t,HT+1.,BO)
        if sh:
            for s in C['s']:
                if t<s['t0']<90: s['o'].location=s['h']+V((math.sin(t*52+s['r']*40)*sh,-sh*2.5,math.sin(t*44+s['r']*30)*sh))
        [jet_at(t,x,z,r*(1+.5*sg(t,q,BO)),6.,JM,i) for i,(x,z,r,q) in enumerate(LK) if q<t<BO]; u=max(0,t-BO-.03)
        BR.at(t,'bruno_proud' if t<HT-.35 else fl(t,['bruno_proud','bruno_talk1'],3) if t<HT+.75 else fl(t,['bruno_panic','bruno_shout'],5) if t<BO else 'bruno_barrel1',(.4*u,-4.2*u,9.*u-4.9*u*u),u*3.4,.12*(t>HT+.75),.03,13 if t>HT+.75 else 6)
        for i,l in enumerate(lg): x=[-3,2.4,-.6,4.,-5][i]; y=(fr+1.5+i*2.2 if fr is not None else max(2.4+(i%2)*.6,2.5+(i*2.2-(t-HT)*7)))-k*0-max(0,t-BO)*12; l.at((x,y,(U if t>=HT else 2.4)+.25+.2*math.sin(t*6+i)),(.2*math.sin(t*3+i),.2*math.cos(t*4+i),1.4+.4*i+t*.3))
        rn(t); cam.location=V((-4.2+.2*t,-17.5+.3*min(t,BO)-1.2*k,10.2-.3*t))+shake(t,[(HT,.14),(BO,.4),(BO+.25,.2)])
    return tick
def s_hers(): # hers lets it through, and Bruno too
    look((-3.4,-23.,4.4),(.1,0,3.35),50,(-2,-3,4),4.); stormset(.2); span(.2,ONEA,HOLES,parts='ring fill hring core para road'); RV=River(); JM=water(True); rn=rain(700,.24); L=Act(['nell_calm','nell_jump','nell_point'],(1.3,-.9,top(1.3)+.32),1.25); M=Act(['mayor_calm','mayor_shock'],(-.9,-.9,top(.9)+.25),1.25); BR=Act(['bruno_barrel','bruno_barrel1','bruno_shout'],(0,0,0),1.05); BA=Prop('wine_barrel_01',None,1.3,('Lid',)); GO=CUE[0] if CUE else 1.05
    for x,y,z,n,sp,up in((0,-8.5,.9,11000,2.1,3.8),(6,-6.6,.6,5000,1.5,3.4),(-6,-6.6,.6,6000,1.5,3.6),(4.6,-5.4,.7,2200,1.1,2.7),(-4.6,-5.4,.7,2200,1.1,2.7)): Spray((x,y,z),n,sp,-2,up,(1.8 if n>9500 else .7,.7,.3),.8)
    mist([(0,-9.3,2.7,7.5,.5),(6,-7.6,2.1,5,.6),(-6,-7.6,2.1,5,.6),(2.6,-12,2.5,5,.55),(-2.6,-12,2.5,5,.55)],mistmat('#efe8da',.5)); Spray((-3.2,-12.2,.6),6000,2.,-1,5.4,(.8,.8,.2),.8,once=GO+1.02,size=1.3)
    def pos(t): # out of the big left hole, down, then riding the water
        u=t-GO
        if u<0: return None
        if u<1.05: return V((-5.9+2.7*(1-(1-u/1.05)**2),-1.2-10.4*u,2.55+3.4*u-5.1*u*u)),-.35-.75*math.sin(u*3)
        w=u-1.05; return V((-3.2+.75*w,-12.1-.95*w,.95+.28*math.sin(w*7)+.35*math.exp(-w*4)*math.sin(w*9))),-.25+.22*math.sin(w*6)
    def tick(t):
        RV.flood(t+4,.2,2.6,1.,1.,None,8.,1.); [jet_at(t,s*x,z-.05,r*.95,6.4 if i==0 else 5.4,JM,7*i+s+3) for i,(x,z,r) in enumerate(HOLES[:2]) for s in(-1,1)]; q=pos(t)
        if q: p,a=q; BR.p=p+V((0,.0,-.05)); BR.at(t,fl(t,['bruno_barrel','bruno_barrel1'],7),(0,0,0),0,0,.02,9); BR.o.rotation_euler=(0,a,0); BA.at(p-V((math.sin(a),0,math.cos(a)))*.3+V((0,.02,0)),(.1,a,.5))
        else: BR.o.location=OFF; BA.at(OFF)
        L.at(t,'nell_calm' if t<GO+.2 else 'nell_point' if t<GO+1.1 else 'nell_jump',(0,0,0),0,.25*(t>GO+1.1),.03,9); M.at(t,'mayor_calm' if t<GO else 'mayor_shock',(0,0,0),0,.1*(t>GO),.03,9); rn(t); cam.location=V((-3.4+.12*t,-23.+.45*t,4.4))+shake(t,[(GO+1.02,.12)])+V((.015*math.sin(t*19),0,.015*math.sin(t*23)))
    return tick
def s_end():
    look((-12.6,-18.,H(-12.6,-18.)+1.75),(-4.4,0,4.5),50,(-10.1,-13.,5),2.2); calmset(); span(-1.1,ONEA,HOLES,parts='ring fill hring core para road'); RV=River(False); q=meet(); L=Act(['nell_gold','nell_jump'],g3(-10.22,-12.8),.88,-.45); M=Act(['mayor_calm','mayor_gold'],g3(-11.08,-12.4),.84,-.45); BR=Act(['bruno_eat0','bruno_eat1','bruno_soaked'],g3(-9.42,-13.05),.82,-.45); F_=[Act([f'f{i}_2',f'f{i}_3'],(x,-.7,top(x)+.3),1.1) for i,x in((0,-6.4),(3,-4.9),(1,-3.3),(2,-1.6),(5,.1))]; GV=.55
    Spray(lambda t:(-9.42,-13.15,H(-9.4,-13.1)+1.2),160,.5,0,.4,(.25,.1,.4),.6,size=.35)
    def tick(t):
        RV.calm(t); M.at(t,'mayor_gold' if t<GV else 'mayor_calm',(.25*sm(sg(t,.2,GV))*(t<GV),0,0),0,.03,.03,8); L.at(t,'nell_jump' if t<GV else 'nell_gold',(0,0,0),.05*math.sin(t*7),.16,.04,10); BR.at(t,fl(t,['bruno_eat0','bruno_eat0','bruno_eat1'],3.2),(0,0,0),.03,0,.03,5); [f.at(t,fl(t+i*.17,f.c.n,5),(0,0,0),.05*math.sin(t*7+i),.3,.03,11+i) for i,f in enumerate(F_)]; cam.location=V((-12.6,-17.85-.05*t,H(-12.6,-18.)+1.75))
    return tick
# ================= render
tick=globals()['s_'+ONE](); r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.samples=SPP; c.use_adaptive_sampling=True; c.adaptive_threshold=.04; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=6; c.transparent_max_bounces=16; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=3; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=4; r.use_persistent_data=False
r.resolution_x=W; r.resolution_y=W*16//9; r.resolution_percentage=100; r.image_settings.file_format='JPEG'; r.image_settings.quality=94; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=EXP
for f in range(A0,A1,int(os.environ.get('STEP','1'))):
    a=time.time(); t=(f-SH['start'])/30
    for o in TMP: d=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
    TMP.clear(); tick(t); sprays(t); r.filepath=f'{OUT}/{f:04d}.jpg'; bpy.ops.render.render(write_still=True); print('FRAME',f,ONE,round(time.time()-a,1),'s',flush=True)
