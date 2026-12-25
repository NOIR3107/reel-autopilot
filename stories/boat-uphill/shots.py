import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../kit/kit.py')).read())
S=math.sin; C_=math.cos; PI=math.pi; K1=1.25; GR=.42; BS=.95 # size of the cast, steepness of the hill, size of the boat
# ================= the hill. MODE: up = it climbs away from us, side = it climbs to the right, foot = flat canal basin with the hill behind, lock = a quay
MODE='up'; TILT=math.atan(GR)
def ramp(u,a,b,w=1.2): q=lambda k:np.logaddexp(0,(u-k)/w)*w; return GR*(q(a)-q(b))
POOL=(-4.4,4.4,-.7,6.4)
def land(x,y):
    n=fbm(x*.03+3,y*.03,2,5); far=ss(y,60,170)*(12+26*fbm(x*.012+5,y*.012,8,5)); fine=(fbm(x*1.5,y*1.5,5,4)-.5)*.12
    if MODE in('up','steep'): return ramp(y,-16,42)+(1.25*ramp(y,3.5,33) if MODE=='steep' else 0)+ss(np.abs(x),5,42)*(3+13*n)*ss(y,-22,14)+far+fine
    if MODE=='side': return ramp(x,-16,18)-2.4*ss(-x,17.5,22)*(1-ss(y,55,95))+ss(y,5,52)*(2+13*n)*(1-.9*ss(-x,8,20)*(1-ss(y,45,95)))+far+fine
    if MODE=='lock': return np.where(y>1.55,2.3+ramp(y,7,40)+ss(np.abs(x),7,40)*(2+9*n)*ss(y,3,14)+far+fine,-6.)
    a,b,c,d=POOL; return ramp(y,10,42)*1.1+ss(np.abs(x),8,40)*(2+10*n)*ss(y,0,16)+far+fine*ss(y,-1.2,9)-1.8*ss(x,a-.1,a+.2)*(1-ss(x,b-.2,b+.1))*ss(y,c-.1,c+.2)*(1-ss(y,d-.2,d+.1))
hillat=lambda x,y:float(land(np.array([x*1.]),np.array([y*1.]))[0])
BLK=scanned('blk','medieval_blocks_05',.42,'#f0dcb6',.6,1.2,world=True); STO=scanned('sto','medieval_blocks_05',.5,'#e6d0a6',.6,1.2); PLK=scanned('plk','wood_planks',.6,'#e0b27c',.5); SOIL=scanned('soil','brown_mud_leaves_01',.6,'#8d6b48',.7,1.2,world=True)
STEELB=paintmat('steelb','#2f7f9a',.32,.2,.4,.3); YEL=paintmat('yel','#e0a226',.35,.1,.4,.3); WHITE=paintmat('white','#f6f1e4',.35); BLACK=paintmat('black','#1c1b20',.3); REDP=paintmat('redp','#c2352a',.35)
def place(mode,trees=70,tufts=800,huts=()):
    global EXP,MODE,VILLAGE,H; MODE=mode; EXP=.3; q=random.Random(4); sky('kloofendal_48d_partly_cloudy_puresky',.8,.6,((-.55,-.66,.52),4.6,'#ffdcab',.012)); f=lambda a,b,n:np.linspace(a,b,n)
    xs=np.concatenate([f(-190,-20,70)[:-1],f(-20,20,230),f(20,190,70)[1:]]); ys=np.concatenate([f(-24,1.4,110)[:-1],f(1.4,1.7,4)[:-1],f(1.7,45,170)[:-1],f(45,260,110)]); X,Y=np.meshgrid(xs,ys); grid(X,Y,land(X,Y),ground(-30),'land')
    P=[patch(i,h0=.13+.05*i) for i in range(5)]; [setattr(p,'location',(0,0,-80)) for p in P]; up=mode in('up','steep'); path=lambda x,y:abs(x if up else y)<1.45 if mode in('up','steep','side') else y<-.4 or (mode=='foot' and abs(x)<5.2 and y<7) ; n=0
    while n<tufts:
        x,y=(q.uniform(-8,8),-11+q.random()**1.3*34) if up else (q.uniform(-15,17),-5+q.random()*15) if mode=='side' else (q.uniform(-11,11),-6+q.random()*22)
        if path(x,y) and not(mode=='foot' and y<-.4 and (abs(x)>3.4 and q.random()<.7)): continue
        if mode=='lock' and y<1.9: continue
        if mode=='side' and y<-1 and (y>-3.6 or q.random()<.6): continue
        o=P[min(4,int(q.random()**1.4*5))].copy(); COL.objects.link(o); o.location=(x,y,H(x,y)-.03); o.rotation_euler=(math.atan((H(x,y+.3)-H(x,y-.3))/.6),-math.atan((H(x+.3,y)-H(x-.3,y))/.6),q.random()*6.28); o.scale=(q.uniform(.9,1.5),)*3; n+=1
        if n%6==0: put('grass_medium_01',(x+.3,y,H(x+.3,y)-.02),q.uniform(1.4,2.4),rr=q,k=q.randrange(6))
        if n%17==0 and not path(x*.7,y*.7) and y>1: put(q.choice(['shrub_02','fern_02']),(x,y,H(x,y)-.05),q.uniform(.7,1.3),rr=q)
        if n%21==0 and y>1: put('rock_moss_set_02',(x,y,H(x,y)-.1),q.uniform(.35,.8),rr=q)
    n=0
    while n<trees:
        x,y=(q.uniform(-24,24),3+q.random()*41) if up else (q.uniform(-55,55),6+q.random()**1.4*95)
        if (up and abs(x)<4.4) or (mode=='side' and x<-15 and y<70) or (mode in('foot','lock') and (abs(x)<(6 if mode=='foot' else 3) or y<10)) or any(abs(x-hx)<4.6 and -9<hy-y<9 for hx,hy,*_ in huts): continue
        put(*(('island_tree_02',(x,y,H(x,y)-.2),q.uniform(1.1,1.9)) if q.random()<.62 else ('fir_sapling_medium',(x,y,H(x,y)-.2),q.uniform(.7,1.15))),rr=q,k=0 if n%2 else -1); n+=1
    h0=H; H=lambda x,y:h0(x,y)-(.75 if mode=='side' else 1.7 if mode=='steep' else .15); VILLAGE=list(huts); village(); H=h0; hz=mistmat('#dfe9f0',.3,.5); [card(p,w,h,hz) for *p,w,h in((-30,95,20,170,40),(40,130,28,220,50),(0,200,40,420,90))]
    if mode in('up','side','steep'): # the worn track with its sleepers
        U,Q=np.meshgrid(np.linspace(-15,17.5 if mode=='side' else 3.5 if mode=='steep' else 44,240),np.linspace(-1,1,26)); w=1.45+.25*(fbm(U*.7,Q*0,6)-.5)*2; X,Y=(Q*w,U) if up else (U,Q*w); grid(X,Y,land(X,Y)+.05+(fbm(X*2,Y*2,3)-.5)*.12-.2*ss(np.abs(Q),.72,1.),DIRT,'track')
        for u in np.arange(-14,16.5 if mode=='side' else 3 if mode=='steep' else 40,1.15): j=q.uniform(-.1,.1); a,b=((-1.05+j,u,0),(1.05+j,u+j,0)) if up else ((u,-1.05+j,0),(u+j,1.05+j,0)); a,b=[V((p[0],p[1],H(p[0],p[1])+.06)) for p in(a,b)]; rod(a,b,.085,OLD)
UP_H=((-9.5,17,.25,1.),(10.5,22,-.3,1.05),(-13,31,.3,1.1),(14,37,-.2,1.1),(-9.,43,.2,1.)); SIDE_H=((-3.,15,.1,1.),(7,19,-.15,1.1),(-9,27,.2,1.),(1,31,.05,1.1),(15,27,-.2,1.)); FOOT_H=((-8.5,17,.3,1.),(9.,19,-.3,1.),(-13,29,.3,1.),(13.5,31,-.3,1.1)); LOCK_H=((-5.5,13,.2,1.),(5.,17,-.2,1.05),(-1.,24,.1,1.1),(10.5,24,-.3,1.),(-12,22,.3,1.))
def template(f):
    global COL; c=bpy.data.collections.new('tpl'); old=COL; COL=c
    try: f()
    finally: COL=old
    return c
def inst(c,loc,rz=0,s=1.): e=bpy.data.objects.new('inst',None); e.instance_type='COLLECTION'; e.instance_collection=c; COL.objects.link(e); e.location=loc; e.rotation_euler=(0,0,rz); e.scale=(s,)*3; return e
def empty(p=(0,0,0),parent=None): e=bpy.data.objects.new('e',None); COL.objects.link(e); e.location=p; e.parent=parent; return e
# ================= the boat, plank by plank. bow = +x, keel at z 0, 5 m long at size 1
class Boat:
    L=5.
    def __init__(s,size=BS,low='#b8322a',mid='#f1e7d0',topc='#23807c',mast=True,loose=False):
        s.k=size; s.e=empty(); s.e.scale=(size,)*3; s.low=[]; L=s.L; A,M_,T=paintmat('bl'+low,low,.4),paintmat('bm'+mid,mid,.4),paintmat('bt'+topc,topc,.4); st=np.linspace(0,1,46)
        bw=lambda q:np.where(q<.42,.74+.26*ss(q,-.1,.42),np.clip(1-np.clip((q-.42)/.58,0,1)**2.5,.0,1))+.02; kz=lambda q:.62*np.clip((q-.66)/.34,0,1)**2.4+.1*np.clip((.2-q)/.2,0,1)**1.5; sh=lambda q:1.+.42*np.clip((q-.35)/.65,0,1)**2+.12*np.clip((.35-q)/.35,0,1)**2
        def P(q,th,o=0.): return (q-.5)*L+o*0,bw(q)*np.sin(th)+o*np.sin(th),kz(q)+(sh(q)-kz(q))*(1-np.cos(th))-o*np.cos(th)
        s.P=P; n=8; par=lambda o:setattr(o,'parent',s.e)
        for i in range(n):
            for sd in(-1,1):
                a,b=i/n*PI/2,(i+1.12)/n*PI/2; b=min(b,PI/2); prof=[(a+(b-a)*k,.036*(1-k)+.006) for k in(0,.33,.67,1)]; prof=prof+[(t_,o-.03) for t_,o in prof[::-1]]+[prof[0]]; X,Y,Z=[],[],[]
                for th,o in prof: x,y,z=P(st,th,o); X.append(x); Y.append(np.maximum(y,.0)*sd); Z.append(z)
                g_=grid(np.array(X),np.array(Y),np.array(Z),A if i<5 else T if i==n-1 else M_,'strake'); [setattr(p,'use_smooth',False) for p in g_.data.polygons]
                (s.low.append(g_) if loose and i<5 else par(g_))
        k=curve([[(float(x),0.,float(z)-.05) for x,z in((P(q,0)[0],P(q,0)[2]) for q in st)]],.06,OLD); s.low.append(k) if loose else par(k)
        for sd in(-1,1): par(curve([[tuple(float(v)*(sd if j==1 else 1) for j,v in enumerate(P(q,PI/2,.03))) for q in st]],.05,OAK)); par(curve([[tuple(float(v)*(sd if j==1 else 1) for j,v in enumerate(P(q,PI/2*6.4/8,.045))) for q in st]],.022,OLD))
        par(beam((L/2-.02,0,.5),(L/2+.1,0,1.62),.13,.13,OLD)); X=float(P(0,0)[0])-.0; tr=[P(0.,th) for th in np.linspace(0,PI/2,9)]; pts=[(X,float(p[1]),float(p[2])) for p in tr]+[(X,-float(p[1]),float(p[2])) for p in tr[::-1][:-1]]; me=bpy.data.meshes.new('tr'); me.from_pydata(pts,[],[tuple(range(len(pts)))]); par(obj('tr',me,T))
        for q in(.1,.24,.38,.52,.66,.8): r=curve([[(float(P(q,th,-.045)[0]),float(P(q,th,-.045)[1])*(1 if th>0 else 1),float(P(q,abs(th),-.045)[2])) for th in np.linspace(-PI/2*.98,PI/2*.98,17)]],.028,OAK); (s.low.append(r) if loose else par(r))
        for q in(.16,.42,.7): w=float(bw(np.array(q)))*2-.06; par(box((.3,w,.05),PLK,((q-.5)*L,0,.66)))
        if not loose: par(box((3.2,1.05,.05),PLK,(-.2,0,.2)))
        for q,sd in((.2,1),(.2,-1),(.5,1),(.5,-1),(.75,1),(.75,-1)): x,y,z=[float(v) for v in P(q,PI/2,.13)]; par(lathe([(.001,-.17),(.08,-.13),(.105,0),(.08,.13),(.001,.17)],REDP if q!=.5 else WHITE,(x,y*sd,z-.3),seg=16)); par(rod((x,y*sd,z-.14),(x,(y-.1)*sd,z+.03),.012,ROPE))
        par(lathe([(.001,0),(.34,0),(.36,.05),(.3,.1),(.001,.12)],ROPE,(1.35,.0,.72),seg=24)); s.mt=(.3,0,3.1)
        if mast:
            par(lathe([(.06,0),(.055,1.5),(.035,2.9),(.001,2.95)],OAK,(.3,0,.2),seg=16)); par(rod((.25,0,1.55),(-1.9,0,1.75),.035,OAK)); SA=cloth('sail','#efe3c4'); [par(lathe([(.001,-.24),(.08,-.2),(.115,0),(.08,.2),(.001,.24)],SA,(-.1-.4*i,0,1.68+.035*i),(0,PI/2,0),14)) for i in range(5)]; par(curve([[(.3,0,3.05),(L/2,0,1.55)]],.012,ROPE)); par(curve([[(.3,0,3.05),(-L/2+.05,0,1.12)]],.012,ROPE)); [par(curve([[(.3,0,2.9),(.1,sd*.97,1.02)]],.01,ROPE)) for sd in(-1,1)]
        s.lm=[(o,o.matrix_basis.copy()) for o in s.low]; s.fc=cloth('flag'+low,'#f2b632')
    def at(s,p,pitch=0.,yaw=0.,roll=0.): s.e.location=p; s.e.rotation_euler=(roll,pitch,yaw); s.M=Matrix.Translation(V(p))@Euler((roll,pitch,yaw)).to_matrix().to_4x4()@Matrix.Scale(s.k,4)
    def pt(s,x,y,z): return s.M@V((x,y,z))
    def flag(s,t,wind=(1,0,0)): a=s.pt(*s.mt); U,Q=np.meshgrid(np.linspace(0,1,14),np.linspace(-1,1,5)); w=V(wind); cloth_grid(a.x+U*w.x*.75,a.y+U*w.y*.75+.05*np.sin(U*8-t*16)*U,a.z+.02+Q*.16*(1-U)+U*w.z+.05*np.sin(U*7-t*15)*U,s.fc)
# ================= people and small things
class Man(Act):
    def __init__(s,names,p=(0,0,0),k=K1,rz=0.,w=1500,h=1500): s.c=Cut(names,w,h,k); s.o=s.c.o; s.p=V(p); s.rz=rz; s.k=k; s.o.rotation_euler=(0,0,rz); s.o.location=s.p; s.sd=R.random()*6
    def go(s,t,name,p,lean=0.,sq=.02,rate=7.,flip=False,k=1.,sz=1.,sx=1.): s.c.show(name); b=S(t*rate+s.sd); s.o.location=p; s.o.rotation_euler=(0,lean,s.rz); s.o.scale=((-1 if flip else 1)*(1-sq*b)*k*sx,1,(1+sq*b)*k*sz)
    def pt(s,x,y,q=1.): return s.o.location+s.o.rotation_euler.to_matrix()@V((x*q*PX*s.k*s.o.scale.x,0,-y*q*PX*s.k*s.o.scale.z))
    def off(s): s.o.location=OFF
seq=lambda n,k:[f'{n}{i}' for i in range(k)]; cyc=lambda t,n,k,r=8.:f'{n}{int(t*r)%k}'
class Rider: # Mort on his donkey
    def __init__(s,names,p,k=K1,rz=0.,d=('d_std0','d_std1','d_std2')): s.p=V(p); s.D=Man(d,k=k,w=1300,h=1240,rz=rz); s.M=Man(names,k=k,rz=rz)
    def go(s,t,name,dn,hop=0.,dx=0.): z=abs(S(t*9))*hop; s.D.go(t,dn,s.p+V((dx,0,z*.4)),.02*S(t*5),.02,9); s.M.go(t,name,s.p+V((dx+.1,-.05,.70*s.D.k/1.25+z)),.04*S(t*7),.03,11)
class Clods: # dirt thrown up from a moving point: path(times) -> (n,3)
    def __init__(s,path,on,off,n=500,v=(1.6,1.2,2.6),v0=(0,0,2.2),size=.05,mat=None,life=1.1,spread=(.5,.3,.05)): g=rng; s.b=np.sort(g.uniform(on,off,n)); s.p=np.array([path(b) for b in s.b])+g.normal(size=(n,3))*spread; s.v=g.normal(size=(n,3))*np.array(v)*.5+v0; s.z=g.random(n)**4*size+size*.22; s.m=mat or SOIL; s.l=life; s.w=g.normal(size=(n,3))
    def at(s,t):
        a=t-s.b; ok=(a>0)&(a<s.l)
        if ok.any(): u=a[ok][:,None]; TMP.append(drops(s.p[ok]+s.v[ok]*u+[0,0,-4.9]*u*u,s.w[ok]*.02,s.z[ok],s.m))
def spring(u,f=16.,d=5.): return 0. if u<=0 else 1-math.exp(-u*d)*C_(u*f) # 0 -> 1 with a wobble
def wfront():
    m=N('wfront'); d=m.n('BsdfDiffuse'); d.inputs[0].default_value=hexc('#2f94ae'); e=m.n('Emission'); e.inputs[0].default_value=hexc('#3fb0c8'); e.inputs[1].default_value=.25; a=m.n('AddShader'); m.l(d.outputs[0],a.inputs[0]); m.l(e.outputs[0],a.inputs[1]); t=m.n('BsdfTransparent'); t.inputs[0].default_value=hexc('#d6f4f8'); x=m.n('MixShader'); x.inputs[0].default_value=.42; m.l(t.outputs[0],x.inputs[1]); m.l(a.outputs[0],x.inputs[2]); m.l(x.outputs[0],m.t.nodes['Material Output'].inputs[0]); return m.m
WF=wfront(); WT=water(False)
def foamw(): m=N('foamw'); n=m.noise(m.coord((3.,)*3),2.2,8,.7); m.l(m.ramp(n,[(.3,'#8fc8d8'),(.5,'#d8f0f4'),(.65,'#ffffff')]),m.b.inputs['Base Color']); m.b.inputs['Roughness'].default_value=.12; m.b.inputs['Emission Color'].default_value=hexc('#cfeef4'); m.b.inputs['Emission Strength'].default_value=.18; m.bump(n,.7,.05); return m.m
FOAM=foamw()
def fallmat(): # falling water: white streaks with gaps you see through; FALLM moves the streaks
    m=N('fall'); g=m.n('NewGeometry'); mp=m.n('Mapping'); mp.inputs['Scale'].default_value=(7.,2.,.9); m.l(g.outputs['Position'],mp.inputs[0]); n=m.noise(mp.outputs[0],1.7,8,.62,.5); m.l(m.ramp(n,[(.35,'#5fb4cc'),(.5,'#bfe6ee'),(.62,'#ffffff')]),m.b.inputs['Base Color']); m.b.inputs['Roughness'].default_value=.1; m.bump(n,.8,.06); t=m.n('BsdfTransparent'); x=m.n('MixShader'); m.l(m.ramp(n,[(.36,(.12,.12,.12,1)),(.56,(.92,.92,.92,1))]),x.inputs[0]); m.l(t.outputs[0],x.inputs[1]); m.l(m.b.outputs[0],x.inputs[2]); m.l(x.outputs[0],m.t.nodes['Material Output'].inputs[0]); return m.m,mp
FALL,FALLM=fallmat()
def pool(t,x0,x1,y0,y1,z,amp=.05,foam=.1,front=None,n=(70,34)): # one frame of a water surface, with its cut front face down to z=front
    X,Y=np.meshgrid(np.linspace(x0,x1,n[0]),np.linspace(y0,y1,n[1])); w=(fbm(X*1.6+t*.9,Y*1.6-t*.7,3,4)-.5)*2*amp+np.sin(X*3.1-t*5)*amp*.3; TMP.append(grid(X,Y,z+w,WT,'pool',foam=foam+0*X+w*2))
    if front is not None: U,Q=np.meshgrid(X[0],np.linspace(0,1,3)); o=grid(U,U*0+y0,(z+w[0])*Q+front*(1-Q),WF,'front'); TMP.append(o); TMPC.append(curve([[(float(a),y0-.005,float(z+b)) for a,b in zip(X[0],w[0])]],.022,FOAM))
def rumble(t,a): return V((a*S(t*41),0,a*S(t*53+1)))
def wheelp(r,w,mat,p,parent=None,ax=0): return lathe([(.02,-w),(r*.9,-w*.9),(r,-w),(r*1.08,-w*.8),(r*.86,-w*.2),(r*.86,w*.2),(r*1.08,w*.8),(r,w),(r*.9,w*.9),(.02,w)],mat,p,(PI/2,0,ax),36,parent)
def text(s_,p,size,mat,parent=None): c=bpy.data.curves.new('t','FONT'); c.body=s_; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.012; c.materials.append(mat); o=bpy.data.objects.new('t',c); COL.objects.link(o); o.location=p; o.rotation_euler=(PI/2,0,0); o.parent=parent; return o
# ================= the runaway boat (first and last shot): it leaves at t0; who runs ahead of it, the hat stays in the air at th
class Slide:
    def __init__(s,B,t0,th,dur,run,runn,hat,y0=13.): 
        s.B,s.t0,s.th,s.y0=B,t0,th,y0; s.run,s.runn=run,runn; s.M=Man(seq(run,6)+seq(runn,6)); s.HT=hat; hb=B.k*2.5; s.hb=hb; s.v=(2.,.95); L=lambda sd:(lambda t:(sd,s.by(t)-hb*.55,H(0,s.by(t)-hb*.55)+.15)); s.c=[Clods(L(sd),t0+.05,dur,520,(2.4,1.6,2.),(sd*1.3,-2.2,2.9),.055) for sd in(-.75,.75)]; s.g=[Clods(L(sd),t0+.05,dur,260,(2.4,1.6,2.),(sd*1.6,-1.8,3.2),.03,BLADE_) for sd in(-.9,.9)]
        s.pf=[Puffs((sd*1.15,s.by(q)-hb*.2,H(0,s.by(q))+.1),q,5,'d',.7,1.3,1.,.75) for q in np.arange(t0+.08,dur,.32) for sd in(-1,1)]
    def by(s,t): u=max(0.,t-s.t0); return s.y0-s.v[0]*u-s.v[1]*u*u+(.05*S(t*30)*(t<s.t0))
    def gy(s,t): u=max(0.,t-s.t0); return s.by(t)-s.hb-1.05+.05*sm(sg(u,.1,1.))+.45*sm(sg(u,1.5,3.))
    def at(s,t,D=4.7):
        u=t-s.t0; y=s.by(t); z=H(0,y)+.16; s.B.at((.28+.05*S(t*13)*(u>0),y,z+.05*abs(S(t*17))*(u>0)),TILT+.03*S(t*19)*(u>0),-PI/2+.05*S(t*7)*(u>0),.06*S(t*11)*(u>0)); s.B.flag(t,(.35,.8,.25) if u>0 else (.8,.1,0)); [c.at(t) for c in s.c+s.g+s.pf]
        gy=s.gy(t); g=V((-.52+.16*S(t*5)*(u>0),gy,H(0,gy)+.02))
        if u>.12: s.M.go(t,f'{s.run if t<s.th else s.runn}{int((t-s.t0)*13)%6}',g+V((0,0,.16*abs(S(t*13*PI/6*1.)))),.06*S(t*8),.03,13)
        else: s.M.off()
        q=t-s.th; hh=g+V((0,0,.92*1.0*K1+1.12)) 
        if q>0: s.HT.go(t,s.HT.c.n[0],V((g.x,gy+.05+.75*q*q,hh.z-.35+.9*(1-math.exp(-q*4))-6*max(0,q-1.)**2+GR*.75*q*q)),.25*S(q*7),.02,5)
        else: s.HT.off()
        cy=gy-D; look(V((.42+.2*S(t*1.3),cy,H(0,cy)+1.15))+(rumble(t,.018+.012*max(0,u)) if u>0 else V((0,0,0))),(.0,gy+.5,H(0,gy)+1.36),54,(0,gy,H(0,gy)+1.2),3.5); return u,g
BLADE_=N('bl2'); BLADE_.b.inputs['Base Color'].default_value=hexc('#5f8a2c'); BLADE_=BLADE_.m
def gallows(y,x=0.): # the post with the pulley at the top of the track
    z=H(x,y); [beam((x+q*1.3,y,z-.3),(x+q*.25,y,z+4.7),.22,.22,OAK) for q in(-1,1)]; beam((x-.8,y,z+4.5),(x+.8,y,z+4.5),.24,.24,OAK); beam((x-.85,y,z+2.),(x+.85,y,z+2.),.16,.16,OLD); wheelp(.34,.09,IRON,(x,y-.1,z+4.05)); return V((x,y-.1,z+4.4))
def s_hook(): # he pushes, the rope snaps, he runs
    place('up',huts=UP_H); SN,RN=CUE; TP=gallows(18.,-2.3); B=Boat(1.25); A=Slide(B,SN,RN,DUR,'g_run','g_runn',Man(['cap'],w=460,h=460)); G_=Man(seq('g_push',3)); FB=Clods(lambda t:(0,15.4,H(0,15.4)+2.6),SN,SN+.05,160,(5,3,5),(0,-1.5,1.),.025,ROPE,.9); D_=Rider(['m_watch1','m_laugh1','m_laugh0'],(2.5,10.2,H(2.5,10.2)),rz=.1)
    def tick(t):
        u,g=A.at(t,4.7-.55*sm(sg(t,SN,SN+1.4))); m=B.pt(.25,0,2.5)
        if u<.12: G_.go(t,'g_push2' if u>0 else cyc(t,'g_push',2,10),g+V((0,.1,.06*max(0,u)*8)),.05*S(t*20),.03,20)
        else: G_.off()
        if u<0: rope_at([m,TP],.05,ROPE)
        else: # two loose ends fly apart
            w=lambda k,a:V((a*S(k*9+t*23)*k,0,a*.8*S(k*7-t*19)*k)); d=(TP-m).normalized(); q=min(1,u*3.2); rope_at([m+(d*(1-q)+V((0,.55,-.5))*q)*2.4*k+w(k,.45*math.exp(-u*1.2)) for k in np.linspace(0,1,16)],.05,ROPE); l=(TP-m).length*.86*(1-.8*E3(u/.5)); rope_at([TP-d*l*k+w(k,1.3*math.exp(-u*1.6))+V((0,0,-1.8*q*k*k)) for k in np.linspace(0,1,18)],.05,ROPE)
        FB.at(t); D_.go(t,cyc(t,'m_laugh',2,7) if u>.1 else 'm_watch1',cyc(t,'d_std',3,5),.12*(u>.1)); cam.location+=shake(t,[(SN,.12)])
    return tick
def s_mort(): # the boat has stopped on top of him; the donkey eats the hat
    place('up',huts=UP_H); LA,BD_=CUE; B=Boat(); gx=-.92; GY=.2; G_=Man(seq('g_flat',4),k=K1); D_=Rider(seq('m_laugh',4),(.74,.75,H(.74,.75)),k=1.3,d=seq('d_std',3)+seq('d_chew',3)+seq('d_bray',2)); HT=Man(['cap'],w=460,h=460); PF=Puffs((gx,.2,H(0,.2)+.1),.02,11,'d',.95,2.6,1.3,1.); P2=Puffs((gx,-.1,H(0,-.1)),BD_,5,'d',.5,1.4,.7,.6); CL=Clods(lambda t:(gx,.7,H(0,.7)+.2),-.12,.12,420,(3.5,2.,3.),(0,-1.6,3.6),.06)
    X,Q=np.meshgrid(np.linspace(-1.5,1.5,40),np.linspace(-1,1,24)); g=np.exp(-(X/.95)**4)*np.clip(1-Q**2,0,1); grid(gx+X,.95+Q*.5,H(0,.95)+Q*.5*GR-.05+.42*g+(fbm(X*3,Q*3,4)-.5)*.2*g,SOIL,'mound'); mz=H(0,GY)
    def tick(t):
        k=math.exp(-t*9); y=.95+2.5*BS+.1+1.6*k; B.at((gx-.05,y,H(0,y)+.1+.12*math.exp(-t*4)*abs(S(t*15))),TILT+.05+.1*math.exp(-t*5)*S(t*16),-PI/2+.1,.13+.05*S(t*9)*math.exp(-t*2)); B.flag(t,(.8,.2,.1)); PF.at(t); P2.at(t); CL.at(t)
        u=t-BD_; f=spring(u,20,6); G_.go(t,'g_flat0' if t<.8 else 'g_flat1' if t<1.45 else 'g_flat2' if u<.3 else cyc(t,'g_flat',4,4),(gx,GY-.35,H(0,GY-.35)+.02),(.03 if u<0 else .06)*S(t*7),.03,14,sz=mix(.46+.06*math.exp(-t*3)*S(t*20),1.,f),sx=mix(1.22,1.,f))
        eat=t>.78; D_.go(t,cyc(t,'m_laugh',4,7),cyc(t,'d_chew',3,8) if eat else cyc(t,'d_std',3,5) if t>.3 else 'd_bray0',.2); m=D_.D.pt(-520,-700); s0=V((-.55,.4,m.z+2.2)); q=sg(t,.0,.78); HT.off() if eat else HT.go(t,'cap',s0.lerp(m,q)+V((.5*S(q*7)*(1-q),-.05,-.1*0)),.6*S(q*8)*(1-q),.02)
        kx=sm(sg(t,0,.35)); look(V((mix(-.9,.0,kx)+.05*t,-8.1+.3*t,H(0,-8.1)+2.35+.0*t))+shake(t,[(0,.2),(BD_,.05)]),(mix(-.7,-.02,kx),.4,H(0,.4)+1.02),43,(0,.4,1.+H(0,.4)),4.)
    return tick
def s_drag(): # he pulls up, the boat pulls down
    place('side',huts=SIDE_H); D0=CUE[0]; B=Boat(); G_=Man(seq('g_pull',4)+seq('g_drag',4)+['g_oh0']); D_=Rider(seq('m_watch',3)+seq('m_laugh',4),(3.1,3.2,H(3.1,3.2)),k=1.3,d=seq('d_chew',3)); X0=5.2; T0=D0+.22
    bx=lambda t:X0+.28*t if t<D0 else X0+.28*D0-.9*(t-D0)-1.75*(t-D0)**2; gx0=X0+.28*D0+BS*2.5+2.3; gx=lambda t:X0+.28*t+BS*2.5+2.3-.25*(t<0) if t<D0 else min(gx0,bx(t)+BS*2.5+2.3)
    CL=Clods(lambda t:(gx(t)-1.4,-.35,H(gx(t)-1.4,-.35)+.1),D0+.25,DUR,700,(1.6,2.,2.2),(-1.,0,3.),.05); C2=Clods(lambda t:(bx(t)-1.7,-.5,H(bx(t)-1.7,-.5)+.1),D0,DUR,420,(2.,2.4,2.),(-1.4,-.5,2.6),.05); pf=[Puffs((gx(q)-.9,-.6,H(gx(q)-.9,-.6)+.05),q,5,'d',.55,1.2,.8,.7) for q in np.arange(D0+.3,DUR,.28)]
    [inst(MOOR(),p,r,s_) for p,r,s_ in(((-23,14,-1.15),.5,1.),((-27,24,-1.15),-.3,1.2),((-24,36,-1.15),.9,1.3),((-33,30,-1.15),.2,1.4))]; plane(-150,-17,-24,130,-.85,WTS(),60,.12)
    for i in range(7): beam((-21-i*1.6,18.2,-1.6),(-21-i*1.6,18.2,.25),.2,.2,OLD); beam((-20.2-i*1.6,18,.05),(-21.8-i*1.6,18,.05),1.5,.1,PLK)
    def tick(t):
        b=bx(t); u=t-D0; B.at((b,.0,H(b,0)+.16+.04*abs(S(t*18))*(u>0)),-TILT+.03*S(t*17)*(u>0),0,.05*S(t*12)*(u>0)); B.flag(t,(.8,0,.35) if u>0 else (-.8,.1,0)); ring=B.pt(2.55,0,1.45); x=gx(t); z=H(x,-.25)
        if u<0: G_.go(t,cyc(t,'g_pull',4,8),(x+.05*S(t*16),-.25,z+.02),.05+.03*S(t*16),.03,12); h=G_.pt(150,-440); h2=G_.pt(290,-500)
        else: k=sm(sg(u,0,.24)); G_.go(t,'g_oh0' if u<.07 else cyc(t,'g_drag',4,11),(x+.3*k,-.3,z+.1+.38*k+.75*S(min(1,u/.4)*PI)+.07*abs(S(t*15))),-(PI/2+TILT)*k+.05*S(t*13),.03,15); h=G_.pt(0,-990); h2=G_.pt(0,-960)
        r=.0 if u>0 else .22; rope_at([ring.lerp(h,k)-V((0,0,r*4*k*(1-k))) for k in np.linspace(0,1,14)]+[h2],.034,ROPE)
        if u>.3: # the trench he ploughs
            U,Q=np.meshgrid(np.linspace(x-.9,gx0-1.,90),np.linspace(-1,1,17)); q=np.abs(Q); Y=-.42+Q*.62; w=.2*np.exp(-((q-.72)/.2)**2)-.03*(q<.5)+(fbm(U*3,Q*2,3)-.45)*.13*(q>.4); TMP.append(grid(U,Y,land(U,Y*0)+.09+w*np.clip((U-x+.9)*1.5,0,1),SOIL,'trench'))
        CL.at(t); C2.at(t); [p.at(t) for p in pf]; D_.go(t,cyc(t,'m_laugh',4,8) if u>.35 else cyc(t,'m_watch',2,4),cyc(t,'d_chew',3,7),.18*(u>.35)); f=sm(sg(t,D0+.1,D0+1.)); c=mix(x-1.1,x-1.75,f); look(V((c+1.2,-9.6,H(c,0)+2.7))+shake(t,[(D0,.09)])+rumble(t,.012*(u>0)),(c-.75,0,H(c,0)+.75),50,(c,-.3,H(c,0)+1),4.)
    return tick
_t={}
def MOOR(): # a moored boat for the harbour, reused
    if 'm' not in _t: _t['m']=template(lambda:Boat(1.,'#2f5f8f','#f1e7d0','#d99a2c'))
    return _t['m']
def WTS(): # wide water with small waves
    m=N('sea'); n=m.noise(m.coord((.8,.8,.8)),3,8,.6); m.b.inputs['Base Color'].default_value=hexc('#1f5a6c'); m.b.inputs['Roughness'].default_value=.12; m.bump(n,.5,.12); return m.m
def duck(): def_=lambda:(setattr(lathe([(.001,-.1),(.13,-.08),(.17,0),(.13,.08),(.001,.11)],YELD,(0,0,.1),seg=20),'scale',(1.25,.95,1.)),lathe([(.001,-.1),(.07,-.07),(.1,0),(.07,.07),(.001,.1)],YELD,(.12,0,.27),seg=18),setattr(lathe([(.001,-.05),(.05,0),(.001,.05)],ORGD,(.235,0,.26),seg=12),'scale',(1.3,1,.5)),[lathe([(.001,-.018),(.018,0),(.001,.018)],BLACK,(.19,q*.065,.31),seg=8) for q in(-1,1)],box((.12,.05,.07),YELD,(-.2,0,.17),(0,.7,0),.02)); return template(def_)
YELD=paintmat('yeld','#ffc917',.22,0,.6,.0); ORGD=paintmat('orgd','#f0701c',.3,0,.4,0.)
def s_winch(): # the ramp strips the bottom off the boat
    place('side',huts=SIDE_H); P0,AR=CUE; B=Boat(loose=True); WX=9.4; wz=H(WX,0); RZ=.42
    U,Q=np.meshgrid(np.linspace(-9,8.3,2),[-1,1]); SL=ramp(np.array([0.]),-16,18)[0]; rz=lambda x:float(ramp(np.array([x*1.]),-16,18)[0])+RZ
    q=random.Random(3)
    for x in np.arange(-9,8.4,.3): box((.27,2.5+q.uniform(-.12,.12),.07),PLK,(x,q.uniform(-.04,.04),rz(x)),(0,-TILT,0),.012)
    for y in(-.95,.95): beam((-9,y,rz(-9)-.1),(8.4,y,rz(8.4)-.1),.16,.2,OAK)
    for x in np.arange(-8.4,8.6,1.7): [beam((x,y*1.02,rz(x)-1.),(x,y*1.02,rz(x)-.1),.16,.16,OLD) for y in(-1,1)]; beam((x,-1.2,rz(x)-.55),(x,1.2,rz(x)-.2),.09,.09,OLD)
    box((2.7,3.,.12),PLK,(WX+.4,-.1,wz+.36)); [box((.16,.16,.9),OLD,(WX+.4+a*1.2,b*1.35-.1,wz)) for a in(-1,1) for b in(-1,1)]; WZ=wz+1.35
    for y in(-.62,.62): beam((WX-.5,y,wz+.4),(WX,y,WZ+.1),.16,.14,OAK); beam((WX+.5,y,wz+.4),(WX,y,WZ+.1),.16,.14,OAK)
    dr=empty((WX,0,WZ)); lathe([(.001,-.5),(.4,-.5),(.4,-.44),(.22,-.43),(.22,.43),(.4,.44),(.4,.5),(.001,.5)],OAK,(0,0,0),(PI/2,0,0),32,dr); [curve([[(.25*C_(a),y,.25*S(a)) for a in np.linspace(0,2*PI,20)]],.034,ROPE,parent=dr) for y in np.linspace(-.38,.38,12)]; rod((0,-.95,0),(0,.75,0),.05,IRON,dr); beam((0,-.93,0),(.42,-.93,0),.07,.05,IRON,parent=dr); rod((.42,-1.12,0),(.42,-.9,0),.035,IRON,dr); gear=lathe([(.44,-.03),(.44,.03),(.001,.03)],IRON,(0,.56,0),(PI/2,0,0),32,dr); [box((.09,.07,.09),IRON,(.46*C_(a),.56,.46*S(a)),(0,-a,0),.01,dr) for a in np.linspace(0,2*PI,17)[:-1]]
    G_=Man(seq('g_crank',6)+['g_oh0','g_oh1'],k=1.32); x0,x1=2.7,5.75; bx=lambda t:mix(x0,x1,sm(sg(t,-.3,AR)*.94+.03)); n=len(B.low); det=[P0-.05+.15*(j//2)+.05*(j%2) if j<10 else P0+.5+.06*(j-10) for j in range(n)]; vr=[(V((q.uniform(-1.8,-.3),(-1 if j%2==0 else 1)*q.uniform(.8,2.),q.uniform(3.2,5.2))),V((q.uniform(-3,3),q.uniform(-3,3),q.uniform(-2,2)))) for j in range(n)]
    DK=duck(); dk=[(inst(DK,OFF,0,q.uniform(.9,1.25)),P0+.28+.045*j,q.uniform(-.75,.75),q.uniform(.35,1.9),q.uniform(3.6,6.5),q.random()*6) for j in range(22)]; CL=Clods(lambda t:(bx(t)-q.uniform(-1.4,1.4),-.6,rz(bx(t))+.1),P0-.1,P0+1.2,260,(3.,2.4,2.6),(-1.6,-.8,2.6),.04,PINE); [PF_.at for PF_ in()]; pf=[Puffs((bx(P0+a)-.5,-.9,rz(bx(P0+a))+.1),P0+a,5,'d',.6,1.5,.9,.7) for a in(0,.3,.6)]+[Puffs((x1,-.9,rz(x1)),AR,7,'d',.7,2.2,.9,.8)]
    def tick(t):
        x=bx(t); sink=.42*BS*sm(sg(t,P0+.3,P0+.75)); jit=.05*abs(S(t*21))*(P0-.1<t<P0+1.1); up=V((-S(TILT),0,C_(TILT))); p=V((x,0,rz(x)))+up*(.14-sink+jit); B.at(p,-TILT+.03*S(t*19)*(jit>0),0,.03*S(t*15)*(jit>0)+.02*S(t*4)); B.flag(t,(-.8,.1,.1)); ang=-(x-x0)/.25; dr.rotation_euler=(0,-ang,0)
        for (o,lm),d,(v,w) in zip(B.lm,det,vr):
            u=t-d
            if u<=0: o.matrix_world=B.M@lm; continue
            x_=bx(d); p0=V((x_,0,rz(x_)))+up*.14; M0=Matrix.Translation(p0+v*u+V((0,0,-4.9*u*u)))@Euler(w*u).to_matrix().to_4x4()@Euler((0,-TILT,0)).to_matrix().to_4x4()@Matrix.Scale(B.k,4)@lm; c=M0.translation
            if c.z<rz(c.x)-.1-(abs(c.y)>1.3)*.4: M0.translation=V((c.x,c.y,rz(c.x)-.1-(abs(c.y)>1.3)*.4))
            o.matrix_world=M0
        for e,d,y,v,h,sd in dk:
            u=t-d
            if u<0: e.location=OFF; continue
            a=u*3.1; f=math.exp(-u*.25); X=bx(d)-.3-v*u-.2*v*u*u+1.3*S(sd); Y=y*(1+.25*u); e.location=(X,Y,rz(X)+.05+h*.17*abs(S(a*1.5+.9))*f); e.rotation_euler=(S(a+sd)*.7,-u*7-sd,sd)
        ring=B.pt(2.5,0,1.35); T_=V((WX-.25*S(.35),0,WZ+.25)); rope_at([ring,T_],.034,ROPE); CL.at(t); [k.at(t) for k in pf]
        oh=t>AR+.18; G_.go(t,cyc(t,'g_oh',2,7) if oh else f'g_crank{int((-ang/(2*PI)*6)*1.)%6 if t<AR else 1}',(WX+.45,-1.32,wz+.42+.09*abs(S(t*12))*oh),.04*S(t*8),.03,10,flip=True); f=sm(sg(t,.9,AR+.1)); cx_=mix(7.,7.55,f); cz=rz(cx_); look(V((cx_-.4,-12.6+.7*f,cz+2.6+.6*f))+shake(t,[(P0,.06),(P0+.3,.07),(P0+.6,.07),(AR,.09)]),(cx_,0,cz+1.0-.1*f),53,(cx_,-1,cz+1),5.)
    return tick
def gatebox(w,h,parent,col=BLACK): # a timber lock gate leaf from x 0 to w
    n=max(3,int(w/.24)); [box((w/n-.015,.1,h),PLK,((i+.5)*w/n,0,h/2),parent=parent) for i in range(n)]; [box((w,.2,.18),col,(w/2,-.02,z),parent=parent) for z in(.1,h*.5,h-.08)]; [box((.18,.22,h),col,(x,-.02,h/2),parent=parent) for x in(.09,w-.09)]; beam((.1,-.1,.2),(w-.1,-.1,h*.5-.05),.12,.08,col,parent=parent)
def s_lock(): # two gates, water, up
    place('lock',trees=46,tufts=420,huts=LOCK_H); GA,WA,UP=CUE; W0,W1=.35,2.12; X0=2.75; q=random.Random(2); y0,y1=-1.35,1.45
    box((18,.7,6.4),BLK,(0,1.8,-.85)); box((18,2.9,6.),BLK,(0,.0,-3.75)); box((7,2.9,2.6),BLK,(X0+.55+3.5,0,.55)); lv=lambda t:mix(W0,W1,sm(sg(t,WA+.05,DUR-.45)))
    z=-.6
    while z<2.1:
        h=.42; x=-9+q.random()*.5
        while x<9: l=q.uniform(.55,1.05); box((l-.025,.14,h-.025),STO,(x+l/2,1.44-q.uniform(0,.04),z+h/2),bev=.03); x+=l
        z+=h
    x=-9.
    while x<9: l=q.uniform(.9,1.4); box((l-.02,.9,.2),STO,(x+l/2,1.75,2.32),bev=.04); box((l-.02,.26,.42),STO,(x+l/2,-1.4,-.98+q.uniform(-.01,.01)),bev=.04); x+=l
    x=X0+.6
    while x<9: l=q.uniform(.7,1.1); [box((l-.02,.24,.4),STO,(x+l/2+q.uniform(-.1,.1)*0,-1.4,z_),bev=.04) for z_ in(1.62,1.2,.78,.36,-.06,-.48)]; x+=l
    g=[empty(),empty()]
    for e in g: k=empty((0,0,0),e); k.rotation_euler=(0,0,-PI/2); k.location=(0,1.3,0); gatebox(2.72,3.25,k); box((.24,4.6,.24),WHITE,(0,2.0,3.42),parent=e); box((.27,.5,.27),BLACK,(0,4.1,3.42),parent=e)
    holes=[(X0-.12,y,1.02) for y in(-.75,.55)]; [lathe([(.17,-.03),(.23,-.03),(.23,.03),(.17,.03),(.17,-.03)],IRON,(p[0]-.02,p[1],p[2]),(0,PI/2,0),20,g[1]) and None for p in()]
    SP=[Spray(lambda t,p=p:(p[0]-1.5+.25*S(t*9),p[1],lv(t)+.05),1500,1.5,0,2.4,(.35,.3,.05),.55,WA+.1,DUR-.2,1.5) for p in holes]; B=Boat(.86); G_=Man(seq('g_ride',4)+seq('g_step',3)); BR=Prop('wine_barrel_01',None,1.75,('Lid',)); M_=Man(seq('m_brl',4)); D_=Man(seq('d_std',3)+seq('d_bray',2),k=1.45,w=1300,h=1240); PF=[Puffs((s_*X0,-1.0,-.4+0*s_),GA+.0+.2*i,6,'w',.6,1.5,1.2,.7) for i,s_ in enumerate((-1,1))]
    def tick(t):
        l=lv(t); bob=.05*S(t*4.3)+.06*S(t*9)*(t>WA)
        for i,e in enumerate(g): u=t-GA-.2*i+.17; s_=(-1,1)[i]; e.location=(s_*X0,0,-.72+(0 if u>.17 else 5.5*(1-max(0,u)/.17)**1.3)+.1*math.exp(-max(0,u-.17)*7)*abs(S(max(0,u-.17)*24)))
        pool(t,-9,-X0-.1,y0,y1,W0,.03,.05,-.72,(40,20)); pool(t,-X0+.1,X0-.1,y0,y1,l,.035+.05*sm(sg(t,WA,WA+.3)),.12+.35*sm(sg(t,WA,WA+.4)),-.72); pool(t,X0+.1,9,y0,y1,W1,.03,.05,1.86,(40,20))
        if t>WA:
            for i,p in enumerate(holes):
                hz=max(p[2],l-.12); T=np.linspace(0,1,14)*math.sqrt(max(.02,(p[2]-l+.35))/4.9 if p[2]>l else .16); v=3.6*min(1,(t-WA)*8); pts=[(p[0]-v*a-.0,p[1]+.05*S(a*30-t*30+i),(p[2] if p[2]>l else l-.05)-(4.9*a*a if p[2]>l else 0)+.03*S(a*40-t*33)) for a in T]; [rope_at([(x_,y_+dy,z_+dz) for x_,y_,z_ in pts],.10+.012*S(t*37+dy*50),FOAM) for dy,dz in((0,.07),(-.07,-.04),(.07,-.04))]
        B.at((.42+.08*S(t*2),-.1,l-.36+bob),.04*S(t*3.7)+.05*S(t*8)*(t>WA),0,.04*S(t*5)); B.flag(t,(-.8,.1,.1)); r=t>UP-.1; G_.go(t,cyc(t,'g_ride',4,8) if t>WA else cyc(t,'g_step',3,5),(.2,-.42,l+.05+bob+.22*abs(S(t*9))*r),.05*S(t*6),.03,11)
        bx_=-1.72+.12*S(t*1.7); bz=l-.62+.08*S(t*4.9+1); a=.1*S(t*4.1); BR.at((bx_,-.45,bz),(0,a,t*.3)); M_.go(t,'m_brl0' if t<GA else cyc(t,'m_brl',4,6),(bx_,-.45,bz+.33),a,.02,8); D_.go(t,cyc(t,'d_bray',2,6) if t>UP+.2 else cyc(t,'d_std',3,4),(1.75,3.0,2.42+.06*abs(S(t*8))*(t>UP)),.02*S(t*4),.02,6)
        [k.at(t) for k in PF]; f=sm(sg(t,0,DUR)); look(V((.15+.35*f,-11.6+1.1*f,3.9+.5*f))+shake(t,[(GA,.12),(GA+.2,.12)]),(-.12,0,1.42+.45*f),50,(0,-.5,1.5),5.)
    return tick
def s_stairs(): # eleven of them; time passes, the beard grows
    place('steep',huts=((-8.,11,.25,1.),(9.,14,-.3,1.),(-9.5,24,.3,1.),(10.5,29,-.2,1.))); O,BE,EN=CUE; GT=[]; NM=paintmat('nm','#f6f1e4',.4)
    for i in range(11):
        y=4.6+2.35*i; z=H(0,y); zt=z+2.
        for s_ in(-1,1): box((.55,2.38,3.4),STO,(s_*1.62,y+1.15,zt-1.7),bev=.04); [box((.62,.66,.16),STO,(s_*1.62,y+.33+.6*j,zt+.06),bev=.03) for j in range(4)]; e=empty((s_*1.34,y+.12,zt-1.72)); k=empty((0,0,0),e); k.scale=(-s_,1,1); gatebox(1.32,1.72,k); box((1.5,.18,.18),WHITE,(s_*.2,0,1.86),parent=e); box((.34,.21,.21),BLACK,(s_*.95,0,1.86),parent=e); GT.append((e,s_,i))
        box((2.7,.4,2.6),BLK,(0,y+.1,zt-3.05)); box((2.7,2.3,.06),SOIL,(0,y+1.2,zt-1.4)); box((.74,.08,.52),NM,(1.62,y-.09,zt-.42)); text(str(i+1),(1.62,y-.15,zt-.42),.44,BLACK)
    G_=Man(seq('g_step',3)+seq('g_sag',3)+[f'g_brd{n}{c}' for n in(1,2,3) for c in'ab'],k=1.32); M_=Man(seq('m_sgn',4),k=1.12); sun=next(o for o in bpy.data.objects if o.type=='LIGHT' and o.data.type=='SUN' and o.data.energy>4); r0=sun.rotation_euler.copy(); D_=Man(seq('d_std',3),k=1.1,w=1300,h=1240); BI=[BE,mix(BE,EN,.42),mix(BE,EN,.84)]; PF=Puffs((-.88,-2.6,H(0,-2.5)+1.),BI[2],7,'d',.5,1.8,.8,.6); SW=O+.1
    def tick(t):
        for e,s_,i in GT: a=SW+.075*i; w=1.25*(sm(sg(t,a,a+.13))-sm(sg(t,a+.3,a+.42))); w2=1.25*sum(sm(sg(t,b,b+.12))-sm(sg(t,b+.2,b+.32)) for b in(BE-.2+.11*(i%4)+.45*j for j in range(5))); e.rotation_euler=(0,0,s_*(w+min(1.25,w2))*-1)
        k=sum(t>=b for b in BI); u=min([t-b for b in BI if t>=b] or [9]); p=V((-.85,-2.2,H(0,-2.2)+.02)); n=cyc(t,'g_step',3,6) if t<O else 'g_sag0' if t<O+.75 else f'g_sag{1+int(t*3)%2}' if not k else f'g_brd{k}{"ab"[int(t*3)%2]}'; ht=.18*abs(S(t*8))*(t<O); G_.go(t,n,p+V((0,0,ht)),.04*S(t*5),.025,8,sz=1+.16*math.exp(-u*9)*C_(u*30)*(k>0),sx=1-.1*math.exp(-u*9)*C_(u*30)*(k>0))
        M_.go(t,f'm_sgn{0 if t<O+.5 else min(3,1+k-(k>1))}',(1.02,-1.55,H(0,-1.55)+.1*abs(S(t*9))*(t>O+.4)),.04*S(t*6),.03,10); D_.go(t,cyc(t,'d_std',3,3),(2.55,2.2,H(2.55,2.2)),.02*S(t*4),.02,5); PF.at(t)
        d=sg(t,BE-.35,EN+.1); c=(d*3)%1; sun.rotation_euler=(r0.x,r0.y+S(c*2*PI)*.9*(0<d<1),r0.z); sun.data.energy=4.6*(1 if not 0<d<1 else .35+.65*abs(C_(c*PI)))
        f=sm(sg(t,O-.15,O+.75)); g=sm(sg(t,BE-.3,BE+.5)); y=mix(-7.2,-10.6,f)+1.5*g; look(V((mix(-.75,.1,f)-.15*g,y,H(0,y)+mix(1.8,3.,f)-.3*g)),(mix(-.75,.02,f)-.1*g,0,H(0,0)+mix(.25,3.0,f)-.5*g),mix(50,58,f),(-.6,-1,H(0,-1)+1),7.)
    return tick
# ================= the canal basin, the tubs and the wheel
R_=2.5; ZC=3.4; HW,HH,TL=.95,.62,4.0; WL=.22 # arm, height of the axle, half width, half height and length of a tub, water level in it
def basin(pylon=True):
    place('foot',trees=60,tufts=620,huts=FOOT_H); q=random.Random(5); a,b,c,d=POOL
    for x0,x1,y in((a-.4,b+.4,c-.35),(a-.4,b+.4,d+.35)):
        x=x0-.3
        while x<x1: l=q.uniform(.6,1.1); box((l-.02,.75,.3),STO,(x+l/2,y,.0+q.uniform(-.012,.012)),bev=.04); box((l-.02,.5,1.5),STO,(x+l/2,y+.05*(1 if y<0 else -1),-.85),bev=.03); x+=l
    for x in(a-.35,b+.35):
        y=c
        while y<d: l=q.uniform(.6,1.1); box((.75,l-.02,.3),STO,(x,y+l/2,q.uniform(-.012,.012)),bev=.04); box((.5,l-.02,1.5),STO,(x,y+l/2,-.85),bev=.03); y+=l
    X,Y=np.meshgrid(np.linspace(-8,8,120),np.linspace(-13,c-.65,50)); grid(X,Y,.03+(fbm(X*1.4,Y*1.4,3)-.5)*.1-.25*ss(np.abs(X)+1.2*(fbm(X*.6,Y*.6,4)-.5),4.6,6.5),SOIL,'quay')
    y=c-.95
    for w in(.62,.55,.6): # slabs along the edge, thinning out towards us
        x=-6.
        while x<6.:
            l=q.uniform(.5,1.)
            if q.random()<(.96 if y>c-1.2 else .72 if y>c-1.9 else .45): box((l-.04,w-.04,.1),STO,(x+l/2,y,.045+q.uniform(-.012,.012)),(q.uniform(-.015,.015),0,q.uniform(-.03,.03)),.03)
            x+=l
        y-=w
    PD=N('puddle'); PD.b.inputs['Base Color'].default_value=hexc('#6a5640'); PD.b.inputs['Roughness'].default_value=.07
    for px,py,pr in((-2.5,-3.7,.75),(1.1,-3.9,.6),(2.9,-4.6,.7),(-.9,-5.3,.5),(.5,-6.4,.55),(-2.2,-6.2,.5)): A_=np.linspace(0,2*PI,41); a_,r_=np.meshgrid(A_,np.linspace(0,1,6)); k=pr*(1+.5*(fbm(np.cos(a_)*1.5+px+9,np.sin(a_)*1.5+py+9,7,3)-.5)*2); grid(px+r_*k*np.cos(a_),py+r_*k*np.sin(a_)*.6,.055+0*r_,PD.m,'puddle')
    for i in range(150): put('rock_moss_set_02',(q.uniform(-5,5),-2.6-q.random()*5.2,.03),q.uniform(.03,.13),rr=q)
    for i in range(46): x,y_=q.uniform(-4.5,4.5),-3.-q.random()*4.6; put('grass_medium_01',(x,y_,.0),q.uniform(.5,1.1),rr=q,k=q.randrange(6))
    for px,py,rz,l in((-2.9,-4.3,.25,2.2),(-2.75,-4.55,.34,2.),(2.5,-3.5,-.5,1.9),(2.9,-6.,.2,1.8)): box((l,.24,.06),PLK,(px,py,.12),(0,.01,rz),.012)
    for px,py,pr in((-1.75,-3.05,.3),(1.75,-5.9,.26)): curve([[(px+(pr-.0009*k)*C_(k*PI/12),py+(pr-.0009*k)*S(k*PI/12),.12+.0024*k) for k in range(100)]+[(px+pr+.15*k,py-.12*S(k*1.3),.11) for k in range(1,8)]],.032,ROPE)
    zt=ZC+R_-HH-.05; Y1=34 # the aqueduct from the hill
    for i,y in enumerate((7.4,12.2,17.,21.8,26.6)): h=zt-.25; box((1.9,1.5,h+1),BLK,(0,y,h/2-.5),bev=.05); box((2.4,1.9,.3),STO,(0,y,h-.1),bev=.05)
    box((2.5,Y1-5.2,.35),BLK,(0,(Y1+5.2)/2,zt-.12)); [box((.28,Y1-5.2,1.35),BLK,(s_*1.12,(Y1+5.2)/2,zt+.55)) for s_ in(-1,1)]; [box((.4,.9,.14),STO,(s_*1.12,5.7+.92*j,zt+1.28),bev=.03) for s_ in(-1,1) for j in range(30)]; box((1.96,.12,1.15),PLK,(0,5.35,zt+.6)); [box((2.,.18,.12),BLACK,(0,5.33,zt+z)) for z in(.15,.65,1.1)]
    if pylon: box((1.7,1.1,ZC+.9),BLK,(0,5.6,(ZC+.9)/2-.4),bev=.05); box((2.1,1.4,.3),STO,(0,5.6,ZC+.15),bev=.06)
    put('wine_barrel_01',(-3.7,-1.9,0),1.3,.3); put('wooden_crate_02',(3.9,-1.8,0),1.4,.5); put('wooden_crate_02',(3.95,-1.8,.62),1.2,1.); put('wine_barrel_01',(4.6,-2.,0),1.3,1.)
class Tub: # a steel trough with a glass front; bow of the boat looks at us (-y)
    def __init__(s,col=None,ring=True):
        m=col or STEELB; s.e=e=empty(); b=lambda sz,p,mt=m,bv=.02:box(sz,mt,p,bev=bv,parent=e); b((2*HW,TL,.1),(0,TL/2,-HH)); [b((.1,TL,2*HH),(q*HW,TL/2,0)) for q in(-1,1)]; b((2*HW,.1,2*HH),(0,TL,0)); [b((.09,.12,2*HH+.12),(q*(HW+.08),.08+j*(TL-.16)/5,0),YEL) for q in(-1,1) for j in range(6)]; [b((.2,TL+.1,.1),(q*HW,TL/2,HH+.02),YEL) for q in(-1,1)]; [b((2*HW+.1,.09,.12),(0,0,z),YEL) for z in(-HH,)]; [b((.1,.1,2*HH),(q*HW,0,0),YEL) for q in(-1,1)]
        [lathe([(.001,-.02),(.03,-.015),(.03,.015),(.001,.02)],BRASS,(q*HW,-.055,z),(PI/2,0,0),10,e) for q in(-1,1) for z in np.linspace(-HH+.1,HH-.1,5)]
        if ring: [curve([[((HW+.42)*C_(a),y,(HW+.42)*S(a)) for a in np.linspace(0,2*PI,60)]],.075,YEL,parent=e) for y in(-.12,TL+.05)]; [beam((q*HW,-.12,s_*HH),(q*(HW+.42)*C_(.62),-.12,s_*(HW+.42)*S(.62)),.09,.09,YEL,parent=e) for q in(-1,1) for s_ in(-1,1)]
    def at(s,p,roll=0.): s.e.location=p; s.e.rotation_euler=(0,roll,0); s.p=V(p)
    def water(s,t,z=WL,amp=.02,foam=.08): p=s.p; pool(t,p.x-HW+.05,p.x+HW-.05,p.y+.01,p.y+TL-.05,p.z+z,amp,foam,p.z-HH+.05,(36,26))
def boatin(B,p,t,dz=0.,z=WL): B.at((p.x,p.y+1.95,p.z+z-.2+dz+.015*S(t*4)),.015*S(t*3),-PI/2,.03*S(t*3.3))
class Wheel:
    def __init__(s,**k):
        s.C=V((0,0,ZC)); s.h=[empty((0,y,ZC)) for y in(-.12,TL+.05)]
        for e in s.h:
            for q in(-1,1): beam((q*.25,0,.2),(q*(R_-HW-.36),0,.09),.16,.16,YEL,parent=e); beam((q*.25,0,-.2),(q*(R_-HW-.36),0,-.09),.16,.16,YEL,parent=e); [beam((q*(.3+.16*j),0,(.18-.018*j)*(-1)**j),(q*(.46+.16*j),0,(.17-.018*j)*(-1)**(j+1)),.06,.06,STEELB,parent=e) for j in range(5)]
            lathe([(.001,-.2),(.42,-.2),(.46,-.14),(.46,.14),(.42,.2),(.001,.2)],STEELB,(0,0,0),(PI/2,0,0),40,e); [lathe([(.001,-.25),(.05,-.25),(.05,.0),(.001,0)],BRASS,(.32*C_(a),0,.32*S(a)),(-PI/2,0,0),10,e) for a in np.linspace(0,2*PI,9)[:-1]]
        rod((0,-.3,ZC),(0,5.2,ZC),.16,IRON); s.A,s.B=Tub(),Tub()
    def at(s,a,b=True): # a = direction of tub A
        for e in s.h: e.rotation_euler=(0,-(a-PI),0)
        d=V((C_(a),0,S(a)))*R_; s.A.at(s.C+d); b and s.B.at(s.C-d)
def dial(x,parent=None): # a round scale face; returns the needle
    e=empty((x,-.52,ZC+.86),parent); lathe([(.001,-.05),(.33,-.05),(.37,-.02),(.37,.05),(.001,.05)],BRASS,(0,0,0),(-PI/2,0,0),40,e); lathe([(.001,0),(.315,0)],WHITE,(0,-.056,0),(PI/2,0,0),40,e); [box((.018,.012,.07 if j%3 else .11),BLACK,(.25*S(a),-.065,.25*C_(a)),(0,a,0),0,e) for j,a in enumerate(np.linspace(-2.1,2.1,13))]; beam((0,.03,-.35),(0,.25,-.86),.07,.07,IRON,parent=e); n=empty((0,-.08,0),e); box((.035,.012,.27),REDP,(0,0,.1),bev=.004,parent=n); lathe([(.001,-.02),(.04,-.02),(.04,.02),(.001,.02)],IRON,(0,0,0),(PI/2,0,0),12,n); return n
def crane(x,y): # yellow mast; the bending jib is drawn every frame by crane.jib
    for a in(-.28,.28):
        for b in(-.28,.28): beam((x+a,y+b,-.1),(x+a,y+b,6.),.11,.11,YEL)
    for j in range(8): z=.1+j*.74; [beam((x-.28*s_,y+b,z),(x+.28*s_,y+b,z+.74),.06,.06,YEL) for b in(-.28,.28) for s_ in((-1)**j,)]; [beam((x+a,y-.28,z),(x+a,y+.28,z+.74),.06,.06,YEL) for a in(-.28,.28)]; box((.64,.64,.06),YEL,(x,y,z))
    box((1.,1.,.16),IRON,(x,y,6.05)); box((1.5,1.5,.3),STO,(x,y,.05))
def jib(x,y,tip,bend): # truss from the mast head to the tip, sagging by "bend"
    A,Z=V((x+.9,y,6.0)),V(tip); up=lambda k:A.lerp(Z,k)+V((0,0,.55*4*k*(1-k)*(1+bend*1.5)+.5*(1-k)*0)); lo=[up(k) for k in np.linspace(0,1,15)]; hi=[p+V((0,0,.55*(1-k)**.8+.08)) for p,k in zip(lo,np.linspace(0,1,15))]
    for dy in(-.2,.2): d=V((0,dy,0)); rope_at([p+d for p in lo],.055,YEL); rope_at([p+d for p in hi],.05,YEL); rope_at([(hi if i%2 else lo)[i]+d for i in range(15)],.03,YEL)
    return lo[-1]
def s_crane(): # too heavy
    basin(False); BN,BG=CUE; X,Y=2.25,.6; crane(X,Y); T_=Tub(ring=False); B=Boat(.6); TX=-1.15; G_=Man(seq('g_lev',4)+seq('g_soot',4),k=1.4); GX,GY=.35,-2.3; wx,wy,wz=1.95,-1.5,.62; e=empty((wx,wy,wz)); lathe([(.001,-.42),(.42,-.42),(.42,-.36),(.2,-.35),(.2,.35),(.42,.36),(.42,.42),(.001,.42)],IRON,(0,0,0),(PI/2,0,0),32,e); [curve([[(.22*C_(a),y,.22*S(a)) for a in np.linspace(0,2*PI,18)]],.02,STEEL,parent=e) for y in np.linspace(-.32,.32,14)]; [box((.09,.06,.7),YEL,(wx+a,wy+b,.35)) for a in(-.2,.2) for b in(-.5,.5)]; box((.8,1.1,.85),REDP,(wx+.75,wy,.45),bev=.06); lathe([(.08,0),(.08,.8),(.13,.85),(.13,.92)],IRON,(wx+.9,wy,.85),seg=20); [box((.5,.03,.04),BLACK,(wx+.75,wy-.56,.3+.12*j)) for j in range(4)]; lv=empty((1.02,-2.35,.05)); rod((0,0,0),(0,0,1.45),.045,IRON,lv); lathe([(.001,-.09),(.08,0),(.001,.09)],REDP,(0,0,1.5),seg=16,parent=lv)
    FL=Flash((wx,wy-.2,wz+.2),BG,2600,.9); PF=[Puffs((wx,wy-.5,wz+.1),BG+a,11,'g',s_,2.8,2.3,1.3) for a,s_ in((0,1.),(.16,.9))]; SM=[Puffs((wx+.9,wy-.1,1.75),q,3,'g',.35,.4,1.1,.6) for q in np.arange(.15,BG,.2)]; P3=Puffs((GX,GY-.1,1.9),BG+1.05,4,'g',.32,.6,.9,.8); SW=[Spray((TX,-.2,-.2),2600,2.6,-1.2,4.2,(1.2,.4,.1),.5,once=BG+.24,size=1.6),Spray((TX-1.2,1.5,-.2),1500,2.,-.5,4.2,(.3,1.,.1),.5,once=BG+.24,size=1.6)]; BT=Clods(lambda t:(wx,wy-.2,wz+.3),BG,BG+.03,130,(7,4,5),(-.5,-2.2,4.),.06,IRON,1.4)
    def tick(t):
        k=sm(sg(t,.15,BN+.2)); s_=sm(sg(t,BN-.35,BG-.05)); u=t-BG; bend=(.35*k+.65*s_) if u<0 else math.exp(-u*3.)*C_(u*14)*.8; tip=jib(X,Y,(TX,.0+.0,7.35-1.55*bend),bend); lift=(1.05*sm(sg(t,.3,BN-.1))-.3*sm(sg(t,BN,BG)))+.05*S(t*24)*(u<0)*s_; z0=.15; z=z0+lift if u<0 else max(z0-.32+.12*math.exp(-u*3)*S(u*8),z0+.75-4.9*u*u); p=V((TX,-.2,z+HH*.4)); r=.05*S(t*3.1)*(u<0)+.07*S(u*7)*math.exp(-max(0,u)*2)*(u>0); T_.at(p,r); T_.water(t,WL,.03+.12*math.exp(-max(0,u-.25)*2)*(u>.25)); boatin(B,p,t); B.flag(t,(.7,.1,.1)); pool(t,POOL[0],POOL[1],POOL[2],POOL[3],-.32,.03+.09*math.exp(-abs(u-.35)*2)*(u>.2),.06)
        w=lambda a,b:rope_at([a,b],.026,IRON); wt=V((wx-.1,wy,wz+.22)); hd=V((X-.35,Y-.35,6.15))
        if u<0: hk=p+V((0,1.9,2.6)); hk.y=.0; w(wt,hd); w(hd,tip); w(tip,hk); [w(hk,p+V((q*HW,a,HH))) for q in(-1,1) for a in(.05,TL-.1)]; lathe_=0
        else: wv=lambda n,a:V((a*S(n*8+t*21),0,a*S(n*6-t*17)))*math.exp(-u*1.2)*n; rope_at([hd.lerp(tip,a) for a in(0,1)]+[tip+V((0,0,-2.4*a))+wv(a,.9) for a in np.linspace(.1,1,12)],.026,IRON); rope_at([wt+V((-.2*a,-.1,1.1*a*math.exp(-u*2)))+wv(a,.5) for a in np.linspace(0,1,10)],.026,IRON)
        e.rotation_euler=(0,(t*4.-.6*S(t*3) if t<BN-.3 else 5+.12*S(t*40)) if u<0 else 5-9*(1-math.exp(-u*2)),0); lv.rotation_euler=(0,mix(.5,-.55,sm(sg(t,.1,BN-.1)))+.04*S(t*30)*s_*(u<0),0)
        soot=u>.1; dz=.35*S(min(1,max(0,u)/.4)*PI)*(u>0); G_.go(t,(f'g_lev{min(3,int(sg(t,.05,BN)*3.4))}' if t<BN else cyc(t,'g_lev',2,9) if t<BG-.1 else 'g_lev3') if not soot else f'g_soot{0 if u<.55 else 1+int(u*4)%3}',(GX-.35*sm(sg(u,0,.3))*(u>0),GY,.03+dz),(.03*S(t*20)*(u<0))-.12*math.exp(-max(0,u)*4)*(u>0),.03,14,sx=1-.1*(0<u<.2))
        FL.at(t); [q.at(t) for q in PF+SM]; P3.at(t); BT.at(t); f=sm(sg(t,BN,BG)); g=sm(sg(t,BG+.15,BG+.9)); look(V((.05,-11.4+.5*f+1.5*g,1.0+.1*g))+shake(t,[(BN,.03),(BG,.24),(BG+.24,.14)])+rumble(t,.012*s_*(u<0)),(.12,0,4.0-.1*f-.5*g),52,(GX,GY,1.4),6.)
    return tick
def cup(p,parent=None): e=empty(p,parent); lathe([(.001,0),(.07,0),(.12,.05),(.15,.2),(.135,.2),(.1,.05),(.001,.03)],WHITE,(0,0,.02),seg=28,parent=e); lathe([(.001,.155),(.13,.155)],paintmat('tea','#a5602a',.1),(0,0,.02),seg=24,parent=e); lathe([(.001,0),(.12,0),(.2,.03),(.001,.012)],WHITE,(0,0,0),seg=28,parent=e); curve([[(.13+.08*S(a),0,.13+.06*C_(a)) for a in np.linspace(0,PI,10)]],.015,WHITE,parent=e); return e
def s_balance(): # the second tub makes it level
    basin(); HK,LV=CUE; W=Wheel(); N_=[dial(q*.95) for q in(-1,1)]; G_=Man(seq('g_hook',3)+seq('g_off',3),k=1.45); D_=Rider(['m_watch0','m_watch1','m_watch2'],(1.42,-4.9,.02),k=1.0); CP=cup(OFF); LO=.6; hook=lathe([(.001,-.12),(.1,-.06),(.1,.06),(.001,.12)],IRON,OFF,seg=16); PF=Puffs((R_*C_(LO)+.2,-.4,ZC+R_*S(LO)),HK,8,'w',.6,2.2,1.1,.7)
    def tick(t):
        u=t-HK; a=PI+LO-LO*(0 if u<0 else 1-math.exp(-u*1.3)*C_(max(0,u)*PI/(2*max(.2,LV-HK)))) if u<0 or True else 0; W.at(a+.015*S(t*5)*(u<0)); b=W.C-V((C_(a),0,S(a)))*R_
        if u<0: k=1-sg(t,-.25,HK)**1.6; b=V((R_*C_(LO),0,ZC+R_*S(LO)))+V((1.0*k+.0,0,2.6*k)); W.B.at(b,.12*S(t*6)*(k+.2))
        up=b+V((0,1.8,1.9)); rl=max(0,u-.25)*7; [rope_at([up+V((0,0,rl)),b+V((q*HW,y,HH))] if u<.25 else [up+V((0,0,rl)),up+V((q*.3,0,rl-1.2))],.022,IRON) for q in(-1,1) for y in(.1,TL-.1)]; rope_at([up+V((0,0,rl)),up+V((0,0,rl+14))],.03,IRON); hook.location=up+V((0,0,rl)); 
        [T_.water(t,WL+.12,.02+.05*math.exp(-abs(u)*2)) for T_ in(W.A,W.B)]; pool(t,*POOL,-.32,.03,.06); [setattr(n,'rotation_euler',(0,(.25+q*(a-PI)*2.4 if q<0 or u>0 else -1.8)+.05*S(t*11+q)*math.exp(-max(0,t-LV)*3),0)) for n,q in zip(N_,(1,-1))]
        c=t-LV-.1; q=max(0,.0 if c>.3 else 1-max(0,c)/.3); CP.location=OFF if c<0 else W.C+V((.0,-.12,.47+1.9*q*q+.12*abs(S(c*16))*math.exp(-c*7)*(c>.3))); PF.at(t); r=t>LV-.1; G_.go(t,cyc(t,'g_hook',2,6) if t<LV-.35 else f'g_off{0 if t<LV+.15 else 1+int(t*6)%2}',(-.15,-5.,.03+.14*abs(S(t*9))*r),.04*S(t*6),.03,10); D_.go(t,'m_watch0' if t<HK else 'm_watch2' if t>LV else 'm_watch1',cyc(t,'d_std',3,4),.03)
        f=sm(sg(t,0,DUR)); look(V((-.7+.9*f,-13.8+.5*f,1.15))+shake(t,[(HK,.1)]),(0,0,4.27),50,(-.1,-5,1.8),7.)
    return tick
def s_weigh(): # the boat goes in, its own weight of water goes out, on to Mort
    basin(); IN,WT_,EQ,NO=CUE; W=Wheel(); N_=[dial(q*.95) for q in(-1,1)]; B=Boat(.62); G_=Man(['g_wave0','g_wave1']+seq('g_step',3)+seq('g_tea',4),k=1.05); M_=Man(seq('m_point',4)+seq('m_wet',4),k=1.4); D_=Man(seq('d_std',3)+seq('d_bray',2),k=1.2,w=1300,h=1240); MX,MY=-2.05,-2.35; HAT=2.75; T1=WT_-.32; hook=lathe([(.001,-.12),(.1,-.06),(.1,.06),(.001,.12)],IRON,OFF,seg=16); A0=W.C+V((-R_,0,0)); lip=A0.z+HH*.62; TF=math.sqrt((lip-HAT+.15)/4.9); END=EQ-.35
    SP=[Spray((MX-.1,MY-.1,HAT+.05),5000,1.6,-.8,1.9,(.35,.2,.06),.6,T1+TF,END+TF,.95),Spray((-R_,-.1,lip),1800,.7,-1.6,.6,(.6,.05,.05),.7,IN+.1,END,.9)]; PF=[Puffs((MX,MY-.2,HAT),T1+TF+a,5,'w',.34,1.8,.9,.6) for a in(0,.5)]; NW=lambda t:.1+.5*S(t*16)*math.exp(-max(0,t-IN)*1.6)*(t>IN)
    def tick(t):
        W.at(PI+.018*S((t-IN)*9)*math.exp(-max(0,t-IN)*2.)*(t>IN)); k=sm(sg(t,IN-.5,WT_-.1)); dz=mix(1.75-.35*sg(t,0,IN-.5),0,k)+.04*S(t*5)*(1-k); full=WL+.17; boatin(B,W.A.p+V((.3*S(t*2.3)*(1-k),0,0)),t,dz,full); B.flag(t,(.7,.1,.1)); out=sg(t,IN,IN+.25)*(1-sg(t,END-.2,END+.1)); W.A.water(t,full,.02+.05*out,.08+.3*out); W.B.water(t,full,.015); pool(t,*POOL,-.32,.03,.06)
        g=B.pt(-.2,0,.2); G_.go(t,('g_step0' if t<.5 else cyc(t,'g_wave',2,5)) if t<IN else cyc(t,'g_step',3,7) if t<END else cyc(t,'g_tea',4,3),(g.x+.12,g.y-.2,g.z+.3+.06*abs(S(t*8))),.03*S(t*5),.025,8)
        hk=B.pt(0,0,3.6)+V((0,0,0)); fr=max(0,t-WT_-.1); hk.z+=5*fr*fr; [rope_at([hk,B.pt(x,y,1.05)] if fr==0 else [hk,hk+V((y*.4,0,-1.1))],.02,IRON) for x in(-1.9,1.7) for y in(-.6,.6)]; rope_at([hk,hk+V((0,0,14))],.028,IRON); hook.location=hk
        if IN<t<END+TF: # the sheet of water over the glass
            a0=max(0,t-END); a1=min(TF,t-IN if t<T1+9 else TF); hit=T1+TF; v=(-MY-.25)/TF; n=22; U,Q=np.meshgrid(np.linspace(-1,1,26),np.linspace(a0,max(a0+.02,a1),n)); w=mix(.62,.34,1)*0+.66-.5*Q; far=mix(.25,1.,sm(sg(t,IN,T1))); cx_=-R_+(MX-.12+R_)*Q/TF; X=cx_+U*w+.03*np.sin(U*9+t*21+Q*9); Y=-.03-v*far*Q+.03*np.sin(U*13-Q*18+t*27); Z=lip+.05-4.9*Q**2+.02*np.sin(U*11+t*30); FALLM.inputs['Location'].default_value=(0,0,t*4.2); TMP.append(grid(X,Y,Z,FALL,'spill')); TMP.append(grid(X*.96-R_*.04,Y+.07,Z-.05,FALL,'spill'))
        wet=t>T1+TF; M_.go(t,(cyc(t,'m_point',4,7) if t<IN else 'm_point1') if not wet else ('m_wet0' if t<END+.2 else f'm_wet{1+int(t*3)%3}'),(MX,MY,.03+.1*abs(S(t*9))*(t<IN)-.1*(T1+TF<t<END)*(1+S(t*30))*.5),.04*S(t*7),.03,12,sz=1-.09*(T1+TF<t<END)); [p.at(t) for p in PF]; D_.go(t,cyc(t,'d_bray',2,6) if T1+TF<t<END+1 else cyc(t,'d_std',3,4),(1.25,-2.,.02),.02*S(t*4),.02,7)
        [setattr(n,'rotation_euler',(0,.35+q*NW(t)-.0+.3*sm(sg(t,END,EQ))*0+.4*math.exp(-abs(t-EQ)*9)*S((t-EQ)*20)*(t>EQ),0)) for n,q in zip(N_,(1,-1))]
        a=sm(sg(t,NO-.1,NO+.8)); b=sm(sg(t,EQ-1.0,EQ-.25)); c=a*(1-b); look(V((mix(mix(-.35,-1.6,a),.0,b),mix(-13.8+.25*S(t*.6),-9.6,c),mix(1.0,3.3,c)))+shake(t,[(T1+TF,.07)])*1.+V((.12*S(t*.9),0,0)),(mix(mix(-.25,-2.15,a),0.,b),0,mix(4.45,3.05,c)),mix(50,48,c),(-1.4,-1.8,2.6),7.)
    return tick
def s_wheel(): # half a turn with a cup of tea
    basin(); SW,TU=CUE; W=Wheel(); B=Boat(.62); G_=Man(['g_sw0','g_sw1']+seq('g_tea',4),k=1.12); M_=Man(seq('m_jaw',3)+seq('m_wet',4),k=1.3); D_=Man(seq('d_std',3)+seq('d_bray',2),k=1.15,w=1300,h=1240); mx,my=1.05,-2.9; END=DUR-.35
    box((.95,.6,.1),PLK,(mx,my,.4)); [box((.09,.09,.4),OAK,(mx+a*.4,my+b*.22,.2)) for a in(-1,1) for b in(-1,1)]; lathe([(.001,-.2),(.13,-.2),(.16,-.16),(.16,.16),(.13,.2),(.001,.2)],REDP,(mx+.12,my,.63),(PI/2,0,0),28); [box((.02,.3,.05),BRASS,(mx+.12+.165*C_(a),my,.63+.165*S(a)),(0,-a,0),.004) for a in np.linspace(.4,2.8,5)]; pu=empty((mx+.12,my-.28,.63)); wheelp(.1,.035,BRASS,(0,0,0),pu); box((.03,.02,.16),BLACK,(0,-.04,0),parent=pu)
    kt=empty((mx-.68,my-.15,.0)); lathe([(.001,0),(.2,0),(.23,.05),(.22,.2),(.15,.36),(.06,.4),(.001,.4)],STEEL,(0,0,.02),seg=36,parent=kt); lathe([(.001,0),(.05,.02),(.03,.06),(.001,.07)],BLACK,(0,0,.42),seg=14,parent=kt); curve([[(.16+.06*k+.0,0,.2+.17*k) for k in np.linspace(0,1,6)]],.035,STEEL,parent=kt); curve([[(-.18-.1*S(a),0,.21+.12*C_(a)) for a in np.linspace(0,PI,10)]],.022,BLACK,parent=kt); box((.22,.1,.3),WHITE,(mx+.62,my-.02,.6)); [lathe([(.001,0),(.03,0)],BLACK,(mx+.62,my-.075,.6+q),(PI/2,0,0),12) for q in(-.07,.07)]; curve([catmull([(mx-.68,my+.05,.04),(mx-.3,my-.3,.03),(mx+.4,my-.35,.05),(mx+.75,my-.2,.3),(mx+.63,my-.09,.53)],30)],.016,BLACK); curve([catmull([(mx+.28,my-.1,.6),(mx+.45,my-.2,.5),(mx+.6,my-.09,.67)],16)],.016,BLACK)
    ST=[Puffs((mx-.42,my-.2,.5),q,3,'w',.2,.35,.75,.8) for q in np.arange(-.3,DUR,.3)]; BW=empty((0,-.42,ZC)); wheelp(.52,.05,REDP,(0,0,0),BW); [beam((0,-.06,0),(.44*C_(q),-.06,.44*S(q)),.09,.05,YEL,parent=BW) for q in np.linspace(0,2*PI,7)[:-1]]; s_=lambda t:.5-.5*C_(PI*(.88*sg(t,TU-.35,END)+.12*sm(sg(t,TU-.35,END)))); BI=[Man(['g_tea1'],k=.01)]
    def tick(t):
        k=s_(t); a=-PI/2-.6-k*(PI-.6); W.at(a); p=W.A.p; full=WL+.12; boatin(B,p,t,0,full); B.flag(t,(.7,.1,.1)); W.A.water(t,full,.012); W.B.water(t,full,.012); pool(t,*POOL,-.32,.03,.06); g=B.pt(-.1,0,.2); G_.go(t,('g_sw0' if t<SW else 'g_sw1') if t<TU+.25 else cyc(t,'g_tea',4,2.4),(g.x-.03,g.y-.25,g.z+.36+.03*abs(S(t*6))),.025*S(t*4),.02,6)
        w=t*26*(t>SW); pu.rotation_euler=(0,w,0); BW.rotation_euler=(0,w/5.2,0); d=(V((0,0,ZC))-V((mx+.12,0,.63))).normalized(); n=V((-d.z,0,d.x)); bl=lambda q,o:rope_at([V((mx+.12,my-.28,.63))+n*(q*.1)+V((0,0,.01*S(t*60))),V((0,-.42,ZC))+n*(q*.52)],.014,BLACK); bl(1,0); bl(-1,0); kt.rotation_euler=(.02*S(t*47),.03*S(t*41),0); [q.at(t) for q in ST]
        M_.go(t,'m_wet3' if t<TU else cyc(t,'m_jaw',3,4),(1.95,-2.1,.03+.05*abs(S(t*8))*(t>TU)),.03*S(t*5),.025,8); D_.go(t,cyc(t,'d_std',3,4),(-2.3,-2.,.02),.02*S(t*4),.02,6,flip=True); f=sm(sg(t,TU-.1,END)); f0=sm(sg(t,TU-.1,TU+1.3)); f2=sm(sg(t,END-1.5,END+.2)); cy=mix(-10.6,-13.4,f0)+1.7*f2; look(V((.05-.35*S(f*PI),cy,mix(.95,1.15,f))),(-.1-.3*S(f*PI),0,1.+mix(.247,.236,f)*-cy),50,(0,-1,2.),8.)
    return tick
def s_end(): # Mort's own boat
    place('up',huts=UP_H); BO,HT_=CUE; TP=None; B=Boat(1.15,'#2f5f8f','#f4d78a','#d9622c'); A=Slide(B,BO,HT_,DUR,'m_run','m_runn',Man(['straw'],w=640,h=460),13.); M_=Man(seq('m_trust',2)+['m_run0']); D_=Man(seq('d_run',4)+seq('d_std',3)+seq('d_bray',2),k=1.3,w=1300,h=1240); G_=Man(seq('g_wave',3)+seq('g_tea',4),k=1.2); gp=V((2.05,10.6,H(2.05,10.6))); PF=[Puffs((-1.3-3*a,9.9,H(-1.3-3*a,9.9)+.1),BO+a,5,'d',.6,1.4,.9,.7) for a in(0,.2,.4)]
    def tick(t):
        u,g=A.at(t,7.2-2.6*sm(sg(t,BO-.1,BO+1.3))); go=max(0,u+.12); dp=V((-1.2-2.2*go-4.5*go*go,9.7+.7*go,0)); dp.z=H(dp.x,dp.y)+.25*abs(S(t*14))*(go>0); D_.go(t,cyc(t,'d_run',4,14) if go>0 else ('d_bray0' if u>-.45 else cyc(t,'d_std',3,5)),dp+V((-.12*abs(S(t*5))*(u<0),0,0)),.04*S(t*9),.03,9)
        if u<.12: M_.go(t,'m_run0' if u>-.05 else cyc(t,'m_trust',2,4),g+V((1.05*(1-sm(sg(u,-.5,.12))),.1,.02+.05*abs(S(t*7)))),.04*S(t*6),.025,8)
        else: M_.off()
        h=D_.pt(130,-520); m=B.pt(2.5,0,1.4)
        if u<0: rope_at([h.lerp(m,k)-V((0,0,.25*4*k*(1-k)*(u<-.12))) for k in np.linspace(0,1,12)],.034,ROPE)
        else: rope_at([h+V((1.9*k,.1,-.9*k*k+.2*S(k*9-t*21)*k)) for k in np.linspace(0,1,12)],.034,ROPE)
        G_.go(t,cyc(t,'g_tea',4,3) if u<0 else cyc(t,'g_wave',3,7),gp,.04*S(t*5),.025,7); [p.at(t) for p in PF]; cam.location+=shake(t,[(BO,.1)])
    return tick
run()
