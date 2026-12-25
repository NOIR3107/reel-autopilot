import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../kit/kit.py')).read())
"""The train that stops when it breaks. The track runs along y; a train is built with its nose at local y=0 and its cars behind it (+y). Train(rz=pi) heads +y."""
RT=.24; PI=math.pi; SIDE=-PI/2 # rail top; SIDE = cards turned to a camera at -x
def empty(parent=None,loc=(0,0,0),rz=0.): e=bpy.data.objects.new('e',None); COL.objects.link(e); e.parent=parent; e.location=loc; e.rotation_euler=(0,0,rz); return e
def cp(o,loc,rot=None): c=o.copy(); COL.objects.link(c); c.location=loc; c.rotation_euler=rot if rot is not None else o.rotation_euler; return c
def axes(x,y): x,y=V(x).normalized(),V(y).normalized(); return Matrix((x,y,x.cross(y))).transposed().to_euler()
def flip(a): a.o.scale.x*=-1 # look the other way
OX=wood('ox','#4f170f','#8a2f1e','#b4513a',.6,.7); OC=wood('oc','#8a5a16','#c98f2c','#e4b658',.6,.6); CABW=wood('cabw','#3a120c','#7a2a1a','#a34a30',.4,.3); ROOFW=wood('roofw','#3b3128','#75675a','#a3968a',.75,.7); DKGR=paintmat('dkgr','#1f4a3c',.28,.0,.6,.2); BLK=paintmat('blk','#24272b',.35,.35,.4,.25); RED=paintmat('red','#b02a1c',.3,0.,.5,.25); RUB=paintmat('rub','#2c2623',.55,0,.1,.1)
# ---- the land: a railway valley, straight and long
TUN=None; WL=-1.75
def land(x,y):
    r=np.abs(x); n=fbm(x*.35,y*.35,1); z=-.42+.5*ss(r+.6*(n-.5),2.,3.4)+(n-.5)*.4*ss(r,3,7)+ss(r,7.5,50)*(24*fbm(x*.022+3,y*.022,2,5)+6)+ss(y,128,165)*(16+10*n)+(fbm(x*1.6,y*1.6,5,4)-.5)*.2*ss(r,2,3.5)
    return z if TUN is None else z+ss(y,TUN+.2,TUN+1.2)*(5.5+4*n)*(r>3.)
VILLAGE[:]=[(15.5,16,-1.0,1.1),(19,34,-.7,1.15),(-15.5,27,.6,1.),(-20,40,.4,1.2),(16.5,58,-.9,1.1),(-16,66,.5,1.1),(22,-2,-1.2,1.2)]
def track(y0,y1):
    X,Y=np.meshgrid(np.linspace(-2.3,2.3,46),np.arange(y0,y1,.12)); grid(X,Y,-.46+.46*(1-ss(np.abs(X)+.25*(fbm(X*2,Y*2,4)-.5),1.35,2.2))+(fbm(X*5,Y*5,7)-.5)*.13,scanned('ballast','gravel_floor_02',.55,'#b9a994',.7,1.6,0.,True),'ballast')
    s=[box((2.5,.24,.16),OLD,(0,-99,0),bev=.02) for _ in range(4)]; y=y0
    while y<y1: cp(s[R.randrange(4)],(R.uniform(-.04,.04),y,.0),(0,R.uniform(-.01,.01),R.uniform(-.025,.025))); y+=.62
    RS=metal('railtop','#d9dde0',.16,1.,.05,.05); RB=metal('railside','#6a4a38',.6,.6,.5,.3)
    for x in(-.75,.75): box((.07,y1-y0,.03),RS,(x,(y0+y1)/2,RT-.015),bev=.006); box((.035,y1-y0,.1),RB,(x,(y0+y1)/2,RT-.08),bev=0); box((.15,y1-y0,.025),RB,(x,(y0+y1)/2,RT-.145),bev=0)
def place(g0,g1,grass=1300,sides=(-1,1),trees=100,stones=260,span_=(-32,168),poles=(1,),haze='y',ex=.3): # g0..g1: the stretch of y that the camera sees close up
    global EXP; EXP=ex; sky('kloofendal_48d_partly_cloudy_puresky',.8,.6,((-.7,-.45,.5),4.4,'#ffd9a0',.012)); f=lambda a,b,n:np.linspace(a,b,n); xs=np.concatenate([f(-75,-14,80)[:-1],f(-14,14,190),f(14,75,80)[1:]]); X,Y=np.meshgrid(xs,np.arange(*span_,.42)); Z=land(X,Y); grid(X,Y,Z,ground(WL),'land'); village(); fb=scanned('base','stone_wall',.42,'#cdbb9c'); [setattr(box((5.3*k,4.1*k,4.),fb,(x,y,H(x,y)-2.3),(0,0,q)),'name','base') for x,y,q,k in VILLAGE]; track(span_[0],min(span_[1],134))
    hz=mistmat('#dfe6ea',.3,.5); [card((x,y,z),w,h,hz) for x,y,z,w,h in[(-14,62,10,90,20),(18,92,14,130,30),(0,130,20,200,50)]] if haze=='y' else [] if not haze else [card((x,(g0+g1)/2+k,z),w,h,hz,rz=-PI/2) for x,k,z,w,h in[(30,-10,11,110,18),(48,12,18,160,30)]]
    rr=random.Random(8); P=[patch(i,h0=.15+.05*i) for i in range(5)]
    for p in P: p.location=(0,0,-80)
    for n in range(grass):
        y=rr.uniform(g0,g1); x=rr.choice(sides)*(2.05+rr.random()**1.7*13); z=H(x,y); o=cp(P[min(4,int(rr.random()**1.5*5))],(x,y,z-.02),(0,0,rr.random()*6.28)); o.scale=(rr.uniform(.9,1.5),)*3
        if n%5==0: put('grass_medium_01',(x+.3,y,H(x+.3,y)-.02),rr.uniform(1.5,2.8),rr=rr,k=rr.randrange(6))
        if n%16==0: x=rr.choice(sides)*rr.uniform(4.4,14); put(rr.choice(['shrub_02','shrub_02','fern_02']),(x,y,H(x,y)-.05),rr.uniform(.8,1.7),rr=rr)
        if n%14==0: x=rr.choice(sides)*rr.uniform(2.9,11); put('rock_moss_set_02',(x,y,H(x,y)-.12),rr.uniform(.35,1.1),rr=rr)
    for n in range(stones): x=rr.uniform(-1.95,1.95); y=rr.uniform(g0,g1); put('rock_07',(x,y,-.03-.2*max(0,abs(x)-1.3)),rr.uniform(.25,.6),rr=rr)
    n=0
    while n<trees:
        y=rr.uniform(-28,150); x=rr.choice(sides if haze!='y' else(-1,1))*rr.uniform(9.5,48); 
        if any(math.hypot(x-hx,y-hy)<6 or(abs(x)<abs(hx) and abs(y-hy)<4.5) for hx,hy,*_ in VILLAGE) or(TUN and y>TUN-3 and abs(x)<12): continue
        k=rr.randrange(4); put('fir_sapling_medium' if k<3 else 'island_tree_02',(x,y,H(x,y)-.2),rr.uniform(.75,1.35),rr=rr,k=k if k<3 else 0); n+=1
    W=[]
    for sd in poles:
        y=g0-20
        while y<min(g1+45,(TUN or 999)-3):
            x=sd*4.5; z=H(x,y); beam((x,y,z-.3),(x,y,z+5.6),.19,.19,OLD); beam((x-.75,y,z+5.1),(x+.75,y,z+5.1),.1,.12,OLD); [lathe([(0,0),(.05,0),(.06,.08),(.03,.13),(0,.14)],STEEL,(x+q,y,z+5.17),seg=12) for q in(-.65,-.3,.3,.65)]; W.append((x,y,z+5.27)); y+=13
        for q in(-.65,.65): curve([[(a[0]+q,mix(a[1],b[1],k/8),mix(a[2],b[2],k/8)-.35*math.sin(k/8*PI)) for k in range(9)] for a,b in zip(W,W[1:])],.012,BLK,1)
        W=[]
# ---- wheels, engine, cars
class Wheel: # rolls about x
    def __init__(s,par,loc,r,mat,n=8,w=.1,rim=STEEL): 
        s.r=r; s.e=empty(par,loc); d=1 if loc[0]<0 else -1; lathe([(r*.86,-w/2),(r,-w/2),(r,w*.3),(r+.035,w*.36),(r+.035,w*.6),(r*.86,w*.6),(r*.86,-w/2)],rim,(0,0,0),(0,PI/2*d,0),44,s.e); lathe([(r*.74,-w*.35),(r*.87,-w*.35),(r*.87,w*.4),(r*.74,w*.4),(r*.74,-w*.35)],mat,(0,0,0),(0,PI/2*d,0),44,s.e); lathe([(0,-w*.9),(r*.16,-w*.9),(r*.2,-w*.5),(r*.2,w*.5),(0,w*.5)],mat,(0,0,0),(0,PI/2*d,0),20,s.e)
        for i in range(n): a=i/n*2*PI; box((w*.42,r*.085+.018,r*.72),mat,(0,-math.sin(a)*r*.46,math.cos(a)*r*.46),(a,0,0),.008,s.e)
    def roll(s,d): s.e.rotation_euler.x=d/s.r
class BrakeWheel: # the hand brake on a roof
    def __init__(s,par,y,z0,z1): curve([[(0,y,z0),(0,y,z1)]],.026,IRON,parent=par); s.e=empty(par,(0,y,z1)); r=.27; lathe([(r+.022*math.cos(a),.022*math.sin(a)) for a in np.linspace(0,2*PI,11)],RED,seg=40,parent=s.e); lathe([(0,-.03),(.05,-.03),(.05,.04),(0,.05)],BRASS,seg=16,parent=s.e); [box((.24,.034,.018),RED,(math.cos(a)*.14,math.sin(a)*.14,0),(0,0,a),.005,s.e) for a in np.linspace(0,2*PI,6)[:-1]]
L_=5.6; RWL=3.41; RW=RWL+RT; GAP=.8
class Car:
    def __init__(s,par,y,kind='box',mat=None,trim=None):
        s.e=E=empty(par,(0,y,0)); s.y=y; s.kind=kind; s.w=[]; s.bw=[]; mat=mat or OX; trim=trim or ROOFW
        for x in(-1.08,-.35,.35,1.08): beam((x,0,.98),(x,L_,.98),.15,.24,OLD,parent=E)
        for y_ in(.07,L_-.07): beam((-1.2,y_,.98),(1.2,y_,.98),.16,.28,OLD,parent=E); lathe([(0,-.1),(.13,-.1),(.13,-.06),(.05,-.05),(.05,.12),(0,.12)],IRON,(0,y_+(-.13 if y_<1 else .13),.86),(PI/2,0,0),20,E)
        for y_ in(1.35,L_-1.35):
            for x in(-.75,.75): s.w+=[Wheel(E,(x,y_+q,.42),.42,BLK,7) for q in(-.52,.52)]
            for x in(-.9,.9): beam((x,y_-.8,.5),(x,y_+.8,.5),.07,.13,BLK,parent=E); box((.1,.34,.3),IRON,(x,y_,.68),parent=E); [lathe([(0,-.06),(.09,-.06),(.07,.04),(0,.05)],BRASS,(x,y_+q,.45),(0,PI/2*(1 if x>0 else -1),0),16,E) for q in(-.52,.52)]
        if kind=='flat':
            p=box((2.5,.2,.07),ROOFW,(0,.1,1.14),parent=E); [cp(p,(R.uniform(-.02,.02),.1+i*.205,1.14)) for i in range(1,27)]
            for x in(-1.27,1.27):
                for y_ in(.9,2.3,3.7,5.1): beam((x,y_,.85),(x,y_,1.95),.08,.1,OAK,parent=E)
            return
        v=(0,-PI/2,0); p=box((1.94,.136,.045),mat,(-1.2,.07,2.07),v,.008,E); n=round(L_/.14); [cp(p,(x,.07+i*.14,2.07+R.uniform(-.008,.008)),v) for x in(-1.2,1.2) for i in range(n) if i or x>0]
        q=axes((0,0,1),(1,0,0)); [cp(p,(-1.13+i*.141,y_,2.07),q) for y_ in(.0,L_) for i in range(17)]
        for y_ in(0,L_):
            c=-1 if y_<1 else 1; [beam((x,y_+c*.03,1.1),(x,y_+c*.03,3.05),.1,.1,trim,parent=E) for x in(-1.2,1.2)]; beam((-1.2,y_+c*.05,2.05),(1.2,y_+c*.05,2.05),.05,.12,trim,parent=E); me=bpy.data.meshes.new('g'); me.from_pydata([(-1.25,y_,3.0),(1.25,y_,3.0),(0,y_,3.33)],[],[(0,1,2)]); obj('g',me,mat).parent=E; [curve([[(x-.17,y_+c*.02,z),(x-.17,y_+c*.12,z),(x+.17,y_+c*.12,z),(x+.17,y_+c*.02,z)]],.013,IRON,2,parent=E) for x in(-.95,) for z in np.arange(1.35,3.1,.34)]
        for x in(-1.24,1.24):
            beam((x,0,1.12),(x,L_,1.12),.05,.12,trim,parent=E); beam((x,0,3.0),(x,L_,3.0),.05,.12,trim,parent=E); o=x*1.035; D=[(o,1.95,1.2),(o,3.65,1.2),(o,3.65,2.95),(o,1.95,2.95)]; [beam(D[i],D[(i+1)%4],.05,.11,trim,parent=E) for i in range(4)]; beam(D[0],D[2],.045,.1,trim,parent=E); beam((o,1.,3.08),(o,4.7,3.08),.04,.05,IRON,parent=E)
        a=math.atan2(.33,1.32); r=box((1.42,.195,.035),ROOFW,(-.68,.1,3.18),(0,-a,0),.006,E); [cp(r,(sx*.68,-.02+i*.2,3.18+R.uniform(-.006,.006)),(0,a*sx,0)) for sx in(-1,1) for i in range(29) if i or sx>0]; [beam((x,-.16,3.385),(x,L_+.16,3.385),.19,.05,PINE,parent=E) for x in(-.2,0,.2)]
        s.bw=[BrakeWheel(E,.15,3.3,RWL+.78),BrakeWheel(E,L_-.15,3.3,RWL+.78)]
def ring(r,y0,y1,mat,par,z,seg=48): return lathe([(0,y0),(r,y0),(r,y1),(0,y1)],mat,(0,0,z),(-PI/2,0,0),seg,par)
def loco(par): # an original old American style engine; nose at y=0
    E=empty(par); W=[]; Zb=1.95; B=lambda *a,**k:box(*a,parent=E,**k)
    for i in range(-5,6): x=i*.205; beam((x,.06+abs(x)*.42,.17),(x*.72,1.12,.93),.075,.05,RED,parent=E)
    for s in(-1,1): beam((0,.03,.15),(s*1.06,.48,.15),.09,.09,BLK,parent=E); beam((s*1.03,.47,.16),(s*.78,1.14,.95),.09,.07,RED,parent=E)
    B((2.35,.24,.32),RED,(0,1.24,1.0)); [lathe([(0,0),(.15,0),(.15,.05),(.06,.07),(.06,.2),(0,.2)],IRON,(x,1.1,1.02),(PI/2,0,0),24,E) for x in(-.8,.8)]; B((1.9,6.2,.1),BLK,(0,4.4,1.17)); [B((.32,4.2,.06),BLK,(x,4.0,1.55)) for x in(-.98,.98)]
    ring(.64,1.5,2.65,BLK,E,Zb); ring(.58,2.6,5.7,DKGR,E,Zb); [ring(.6,y-.035,y+.035,BRASS,E,Zb) for y in(2.7,3.5,4.4,5.3)]
    lathe([(0,.1),(.12,.1),(.16,.05),(.5,.03),(.54,.0),(.56,-.02),(.66,-.02),(.66,-.08)],BLK,(0,1.5,Zb),(PI/2,0,0),48,E); lathe([(.555,.0),(.58,.05),(.62,.05),(.64,0)],BRASS,(0,1.48,Zb),(PI/2,0,0),48,E); [B((.05,.05,.34),BRASS,(0,1.37,Zb),rot=(0,a,0)) for a in(.4,.4+PI/2)]
    B((.5,.55,.08),BLK,(0,1.62,2.62)); B((.5,.46,.56),RED,(0,1.6,2.95)); lathe([(0,.0),(.2,.0),(.23,.05),(.25,.05),(.25,-.05)],BRASS,(0,1.37,2.96),(PI/2,0,0),32,E); lathe([(0,.012),(.2,.012)],glow('lens','#ffe9a8',5.),(0,1.36,2.96),(PI/2,0,0),32,E); B((.58,.54,.05),BRASS,(0,1.6,3.26)); lathe([(.1,0),(.13,.12),(0,.17)],BRASS,(0,1.6,3.28),seg=20,parent=E)
    lathe([(.27,0),(.22,.1),(.2,.55),(.24,.68),(.56,1.12),(.58,1.2),(.5,1.27),(.36,1.42),(.36,1.36),(.0,1.3)],BLK,(0,2.25,2.52),seg=40,parent=E); lathe([(.57,-.03),(.6,0),(.57,.03)],BRASS,(0,2.25,3.7),seg=40,parent=E)
    bell=empty(E,(0,3.05,3.05)); lathe([(.0,0),(.05,.0),(.09,-.05),(.11,-.17),(.18,-.26),(.16,-.26),(0,-.1)],BRASS,seg=28,parent=bell); curve([[(-.24,3.05,2.5),(-.24,3.05,3.0),(-.14,3.05,3.1),(.14,3.05,3.1),(.24,3.05,3.0),(.24,3.05,2.5)]],.025,IRON,parent=E)
    dome=[(.34,0),(.3,.06),(.26,.12),(.26,.42),(.3,.46),(.24,.6),(.1,.68),(0,.7)]; lathe(dome,BRASS,(0,3.75,2.47),seg=36,parent=E); lathe(dome,DKGR,(0,4.7,2.47),(0,0,0),36,E); lathe([(.05,0),(.05,.18),(.08,.2),(.08,.3),(0,.36)],BRASS,(0,3.75,3.15),seg=20,parent=E); curve([[(x,1.6,2.35),(x,5.6,2.35)] for x in(-.72,.72)],.022,BRASS,parent=E)
    for s in(-1,1): lathe([(0,-.4),(.24,-.4),(.26,-.36),(.26,.36),(.24,.4),(0,.4)],DKGR,(s*1.0,2.15,.78),(PI/2,0,0),32,E); [lathe([(.265,-.03),(.285,-.03),(.285,.03),(.265,.03)],BRASS,(s*1.0,y,.78),(PI/2,0,0),32,E) for y in(1.8,2.5)]
    for s in(-1,1): W+=[Wheel(E,(s*.75,y,.36),.36,RED,8) for y in(1.7,2.6)]+[Wheel(E,(s*.75,y,.76),.76,RED,12,.12) for y in(3.95,5.65)]
    rods=[]; 
    for s in(-1,1): e=empty(E); beam((s*.9,3.95,0),(s*.9,5.65,0),.05,.11,STEEL,parent=e); [lathe([(0,-.05),(.09,-.05),(.09,.05),(0,.05)],BRASS,(s*.92,y,0),(0,PI/2,0),16,e) for y in(3.95,5.65)]; m=empty(E); beam((s*.98,0,0),(s*.98,1.75,0),.045,.09,STEEL,parent=m); rods.append((s,e,m))
    # cab
    for x in(-1.2,1.2): B((.06,1.75,.95),CABW,(x,6.55,1.65)); B((.06,.3,.95),CABW,(x,5.82,2.6)); B((.06,.3,.95),CABW,(x,7.28,2.6)); beam((x*1.02,5.95,2.12),(x*1.02,7.15,2.12),.05,.07,BRASS,parent=E)
    B((2.4,.07,1.0),CABW,(0,5.7,1.65)); [B((.3,.07,.95),CABW,(x,5.7,2.6)) for x in(-1.05,1.05)]; B((2.6,2.3,.07),RED,(0,6.5,3.16)); B((2.3,2.1,.08),BLK,(0,6.5,3.23)); B((2.4,1.9,.08),OLD,(0,6.6,1.16))
    # tender
    for x in(-1.1,1.1): B((.07,2.7,.95),DKGR,(x,9.35,1.65)); B((.09,2.5,.05),BRASS,(x,9.35,2.0))
    B((2.2,.07,.95),DKGR,(0,10.68,1.65)); B((2.2,.07,.6),DKGR,(0,8.05,1.45)); B((2.3,2.8,.2),OLD,(0,9.35,1.08)); coalmat=paintmat('coal','#17171a',.3,.1,.5,.1)
    c=[]
    for k in range(3): me=bpy.data.meshes.new('coal'); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.16); [setattr(v,'co',v.co*R.uniform(.65,1.25)) for v in bm.verts]; bm.to_mesh(me); bm.free(); o=obj('coal',me,coalmat); o.location=OFF; c.append(o)
    for i in range(150): x=R.uniform(-.95,.95); y=R.uniform(8.2,10.5); o=cp(c[i%3],(x,y,1.75+.55*(1-abs(x))*(1-abs(y-9.3)/1.4)+R.uniform(0,.12)),(R.random()*6,R.random()*6,0)); o.parent=E
    for y in(8.6,9.5,10.2): W+=[Wheel(E,(s*.75,y,.42),.42,BLK,8) for s in(-1,1)]
    return E,W,rods,bell,c
class Train:
    def __init__(s,cars=('box','box'),rz=0.,engine=True,first=11.45):
        s.T=empty(None,(0,0,RT),rz); s.h=-1 if rz==0 else 1; s.W=[]; s.rods=[]; s.cars=[]; s.bell=None
        if engine: s.E,s.W,s.rods,s.bell,s.coal=loco(s.T)
        for i,k in enumerate(cars): s.cars.append(Car(s.T,first+i*(L_+GAP),k,[OX,OC][i%2],[ROOFW,CABW][i%2]))
    def w(s,x,ly,z): return V((x*-s.h,s.Y-s.h*ly,z)) # place on the train -> place in the world (z from the ground)
    def at(s,Y,d=None,t=0.,sway=1.): # Y nose, d distance rolled
        s.Y=Y; d=(Y*s.h) if d is None else d; s.T.location=(0,Y,RT)
        for q in s.W+[q for c in s.cars for q in c.w]: q.roll(d)
        a=d/.76
        for sd,e,m in s.rods: b=a+(PI/2 if sd>0 else 0); y,z=-math.sin(b)*.3,math.cos(b)*.3; e.location=(0,y,.76+z); u=V((0,3.95+y,.76+z))-V((0,2.3-math.sin(b)*.3,.78)); m.location=(0,2.3-math.sin(b)*.3,.78); m.rotation_euler=(math.atan2(u.z,u.y),0,0)
        if s.bell: s.bell.rotation_euler.x=.7*math.sin(t*9)
        for i,c in enumerate(s.cars): c.e.rotation_euler=(.004*sway*math.sin(t*15+i),.011*sway*math.sin(t*8+i*1.7),0); c.e.location.z=.014*sway*math.sin(t*19+i)
class Smoke: # inked puffs left behind by a moving chimney. src(time) gives the place, time may be before the shot
    def __init__(s,src,kind='smoke',n=13,rate=7.,size=1.5,v=(0,.6,1.6),rz=0.,grow=1.,spread=.35): s.src,s.n,s.rate,s.k,s.v,s.g,s.sp=src,n,rate,size,V(v),grow,spread; s.o=[Cut([f'{kind}{i%3}'],560,560,1.) for i in range(n)]; [setattr(c.o,'rotation_euler',(0,0,rz)) for c in s.o]; [setattr(c.o,'visible_shadow',False) for c in s.o]
    def at(s,t,on=True,t0=-99.,t1=99.):
        b=math.floor(t*s.rate)
        for i,c in enumerate(s.o):
            k=b-((b-i)%s.n); q=k/s.rate; u=(t-q)/(s.n/s.rate); r=random.Random(k)
            if not on or not t0<=q<=t1: c.o.location=OFF; continue
            c.o.location=s.src(q)+s.v*(t-q)+V((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.5,.5)))*s.sp*(.3+u); z=s.k*r.uniform(.55,1.15)*(.35+s.g*u**.6)*(1 if u<.75 else (1-u)/.25); c.o.scale=(max(z,1e-3),)*3
def sparks(t,pts,v=(0,3.,2.2),n=70,sp=1.1,life=.34,size=1.,seed=3):
    g=np.random.default_rng(seed); P=[];D=[];S=[]
    for p in pts:
        a=((t/life+g.random(n))%1)[:,None]*life; u=np.array(v)+g.normal(size=(n,3))*sp; P.append(np.array(p)+u*a+[0,0,-4.9]*a*a); D.append((u+[0,0,-9.8]*a)*.9); S.append((.004+.009*g.random(n)**3)*size*(1-a[:,0]/life*.6))
    TMP.append(drops(np.concatenate(P),np.concatenate(D),np.concatenate(S),SPARK))
def contacts(tr,x=-.75): return [tr.w(x*-tr.h,0,RT+.02)+V((0,-tr.h*(c.y+y),0)) for c in tr.cars for y in(1.87,L_-.83)]
run6=lambda v,t,r=15,i=0:f'p{v}_run{int(t*r+i)%6}'
CH=['cow_ch0','cow_ch1','cow_ch2','cow_ch3']; CHEW=lambda t:fl(t,['cow_ch0','cow_ch1','cow_ch2','cow_ch3','cow_ch2'],7)
LOOK=['cow_look0','cow_look1','cow_look2']; WALK=[f'cow_walk{i}' for i in range(6)]
class Item: # a loose drawn thing: cap, hat, handkerchief
    def __init__(s,n,k=1.,rz=0.,w=560,h=560): s.c=Cut([n],w,h,k); s.o=s.c.o; s.rz=rz
    def at(s,p,a=0.,k=1.): s.o.location=p; s.o.rotation_euler=(0,a,s.rz); s.o.scale=(k,1,1)
# ================= the shots
def s_hook(): # the engine roars past, the cow chews, Pete pops up
    place(-20,42); tr=Train(('box','box')); C1,C2=CUE; COW=Act(CH+LOOK,(0.05,-8,RT-.05),1.05); PE=Act(['p0_talk0','p0_talk1','p0_talk2','p0_leap']+[f'p0_run{i}' for i in range(6)],(0,0,0),1.05); X2=[Act(['p0_flail0','p0_flail1'],(0,0,0),1.05)]
    Y=lambda t:2.2-9.6*t if t<C1 else 9-6.6*(t-C1) if t<C2 else 42-11*(t-C2); SM=Smoke(lambda q:V((0,Y(max(q,0) if q<C1 else q)-0+(-9.6*q if q<0 else 0)+2.25,RT+3.95)),n=16,rate=9,size=1.7); S2=Smoke(lambda q:V((.9,Y(max(q,C2))+(-11*(q-C2) if q<C2 else 0)+2.25,RT+4.1)),'smoke',12,8,1.4); ST=[Smoke(lambda q,x=x:V((x,Y(q)+1.9,RT+.6)),'steam',6,9,.55,(x*1.6,.5,.7)) for x in(-1.1,1.1)]
    def tick(t):
        y=Y(t); tr.at(y,-y*1.0,t); part=0 if t<C1 else 1 if t<C2 else 2; SM.at(t,part<2,-9 if part==0 else C1-0.0 if part==1 else 0); S2.at(t,part==2); [q.at(t,part<2,0 if part==0 else C1) for q in ST]
        if part==0: COW.o.location=OFF; k=t/C1; look((2.05-.2*k,-11.2-.3*k,.62),(.15,-2.,1.95+.5*k),56,(0,y,2),8.); cam.location+=shake(t,[(0,.05),(.35,.06),(.62,.09),(.85,.14)])
        else: COW.at(t,CHEW(t) if not C1+.55<t<C1+1.15 else fl(t,LOOK,6),(0,0,0),0,.0,.012,5)
        if part==1: k=t-C1; look((-.5+.15*k,-16.4+.3*k,2.75-.1*k),(.05,-8,1.72),32,(0,-8,1.2),9.); cam.location+=V((.012*math.sin(t*50),0,.014*math.sin(t*61)))
        if part<2: sparks(t,[(x,y+q,RT+.04) for x in(-.82,.82) for q in(1.7,2.6,4,5.7)],(0,4.,1.8),50); PE.o.location=OFF; a=tr.w(-.1,12.1,RW); X2[0].p=a; X2[0].at(t,fl(t,X2[0].c.n,9),(0,0,0),0,.12,.03,14)
        else:
            X2[0].o.location=OFF; u=t-C2; PE.p=tr.w(.08,12.25,RW); h=-1.7*(1-E3(u/.2))+.25*math.sin(min(1,u/.34)*PI); PE.at(t,'p0_leap' if u<.26 else fl(u,['p0_talk1','p0_talk0','p0_talk1','p0_talk2','p0_talk0'],6),(0,0,h),.05*math.sin(t*6),.05,.035,13); look(tr.w(.75-.2*u,8.6+.25*u,RW+1.15),tr.w(.05,12.3,RW+.78),44,tr.w(0,12.2,RW+1),4.); cam.location+=V((.02*math.sin(t*23),0,.025*math.sin(t*31)))
    return tick
def s_roof(): # crank, leap, crank; the first wheel spins itself loose
    y0=62; V0=11.; place(y0-V0*DUR-4,y0+24,1500,(1,),70,60,haze='x'); tr=Train(('box','box'),engine=False,first=0.); A,LP,UN=CUE; g=L_+GAP/2; P=Act([f'p0_run{i}' for i in range(6)]+['p0_crank0','p0_crank1','p0_leap','p0b_leap','p0b_crank0','p0b_crank1','p0b_shock'],(0,0,0),1.12,SIDE); CAP=Item('cap',.66,SIDE); wa,wb=tr.cars[0].bw[1],tr.cars[1].bw[0]; AR=min(A,.85); LD=LP+.46; PF=[Puffs((0,0,0),q,6,'d',.45,.8,.5,.5) for q in(AR,LD)]; SM=Smoke(lambda q:V((.9,y0-V0*q-9,RW+1.9)),n=22,rate=11,size=1.25,v=(0,.5,.9),rz=SIDE,spread=.8)
    def tick(t):
        y=y0-V0*t; tr.at(y,None,t); SM.at(t); s0=1.02; u=sg(t,LP,LD); jump=0
        if t<AR: q=-s0-2.4*(1-t/AR)**.9; n=run6(0,t,17)
        elif t<LP: q=-s0; n=fl(t,['p0_crank0','p0_crank1'],7)
        elif t<LD: q=mix(-s0,s0,u); jump=1.05*math.sin(u*PI); n='p0_leap' if u<.35 else 'p0b_leap'
        elif t<UN+.12: q=s0; n=fl(t,['p0b_crank0','p0b_crank1'],8)
        else: q=s0+.02*math.sin(t*40); n='p0b_shock'
        P.p=tr.w(0,g+q,RW); P.at(t,n,(0,0,jump),0,.05*(t>UN),.035,11); (t<LD) and flip(P) # he works towards the back of the train
        wa.e.rotation_euler.z=(9*max(0,min(t,LP)-AR)) if t<LD+.25 else 9*(LP-AR)-22*(t-LD-.25)**1.25; wb.e.rotation_euler.z=-9*max(0,min(t,UN+.1)-LD); hp_=P.p+V((0,0,jump+1.62)); wp=tr.w(0,g-.55,RW+.84); TC=LP+.17
        if t<TC: CAP.at(OFF)
        else: k=sg(t,TC,LD+.3); a=tr.w(0,g+mix(-s0,s0,.37),RW+2.55); p=a.lerp(wp,k)+V((0,0,.75*math.sin(k*PI))); CAP.at(p if k<1 else wp+V((0,.0,.03*abs(math.sin(t*20)))),(-9*k if k<1 else .12*math.sin(t*17)),1 if k<1 else math.cos((t-LD-.3)*(8+9*(t-LD)))*.96+.02)
        [setattr(p,'c',tr.w(0,g+c,RW)) for p,c in zip(PF,(-s0,s0))]; [p.at(t) for p in PF]; f=.32*q if q>-s0 else -.326+.8*(q+s0); look(tr.w(-5.3,g+f,RW+.55),tr.w(0,g+f,RW+.42),53,tr.w(0,g,RW+1),5.); cam.location+=V((0,.018*math.sin(t*21),.03*math.sin(t*17)))+shake(t,[(LD,.05)])
    for p in PF: # drawn for a camera on -x
        for o in p.o: o.data.transform(Matrix.Rotation(SIDE,4,'Z'))
    return tick
def portal(y): # a stone tunnel mouth
    C=span(-3,[(0,2.75,2.42,.55,17)],(),lambda x:6.3,'ring fill core para',.6,9.6)
    for o in[s['o'] for s in C['s']]+C['core']: o.location.y+=y
    a=np.linspace(0,PI,30); T,Yg=np.meshgrid(np.concatenate([[-1],a,[4.2]]),np.arange(y-.5,y+40,.5)); X=np.where(T<0,2.5,np.where(T>4,-2.5,2.5*np.cos(T))); Z=np.where((T<0)|(T>4),-.5,2.75+2.5*np.sin(T)); k=1+(fbm(X*1.2+Z,Yg*1.2,6)-.5)*.1; grid(X*k,Yg,Z*k,scanned('tube','rock_face_03',.35,'#8a7a68',.8,1.5),'tube')
    Xm,Ym=np.meshgrid(np.linspace(-3.6,3.6,30),np.linspace(y+.55,y+45,90)); grid(Xm,Ym,6.1+2.6*ss(Ym,y,y+9)+(fbm(Xm*.5,Ym*.5,3)-.5)*1.1,ground(WL),'mound'); rr=random.Random(4); [put(['shrub_02','fern_02'][i%2],(rr.uniform(-7,7),y+rr.uniform(.7,3),6.2),rr.uniform(.8,1.5),rr=rr) for i in range(16)]
def s_petes(): # too many Petes, then a tunnel
    global TUN; TUN=80.; V0=9.; C0,C1=CUE; near=19.55; Y=lambda t:TUN+near+V0*(t-C1) if t<C1 else TUN+near+V0*(1-math.exp(-(t-C1)*1.1))/1.1; y0=Y(0)-23; place(y0-1,TUN+1,1500,trees=90,stones=0,haze=''); portal(TUN); tr=Train(('box','box'),PI); LIP=5.12
    Q=[(1,-.62,18.15),(2,.6,17.95),(3,-.15,16.75),(4,.72,16.1),(5,-.72,15.9)]; AC=[(v,x,ly,Act([f'p{v}_run{i}' for i in range(6)]+[f'p{v}_{n}' for n in('shock','flail0','flail1','crank0','crank1','duck')],(0,0,0),1.03),Item('cap',.6),C1-(near-ly)/V0) for v,x,ly in Q]; ME=Act(['p0_talk0','p0_talk1','p0_talk2','p0_thumb','p0_shock','p0_look','p0_crank0'],(0,0,0),1.05); SM=Smoke(lambda q:V((0,Y(q)-2.25,RT+4.0)),n=14,rate=8,size=1.3,v=(0,-.3,1.3)); BK=[Puffs((0,0,0),q,6,'d',.5,.8,.6,.45) for q in(.35,1.05,1.75)]; LB=bulb((0,0,0),0,'#ffd09a',.3); L2=bulb((0,0,0),0,'#ffb870',.4)
    def tick(t):
        y=Y(t); tr.at(y,None,t); SM.at(t,True,-9,C1-(near-2.25)/V0); GX=17.35
        for i,(v,x,ly,a,cap,T) in enumerate(AC):
            wob=.55*math.sin(t*5.2+i*2.2)*(1-sg(t,T-.7,T-.4)); hit=abs(math.sin(t*4.4+i)); a.p=tr.w(-(x+wob*.55),ly+.22*math.sin(t*4+i*1.3),RW)
            if t<T-.42: n=fl(t+i*.21,[f'p{v}_flail0',f'p{v}_crank1',f'p{v}_flail1',f'p{v}_crank0'],4.5) if i%2 else run6(v,t,14,i); a.at(t,n,(0,0,.16*hit),.16*math.sin(t*6+i*1.9),.0,.04,12); (math.cos(t*5.2+i*2.2)<0) and flip(a); cap.at(OFF)
            elif t<T-.1: a.at(t,f'p{v}_shock',(0,0,.12*math.sin(sg(t,T-.42,T-.1)*PI)),0,0,.03,20); cap.at(OFF)
            else: a.at(t,f'p{v}_duck',(0,0,-.05),0,0,.03,22); a.o.scale.z*=mix(1,.6,E3(sg(t,T-.1,T))); hz=RW+1.38*mix(1,.6,E3(sg(t,T-.1,T)))
            if T-.1<=t<C1: k=E3(sg(t,T-.1,T+.06)); w=V((-x*(1-.6*sg(t,T,C1))*tr.h*1.,min(TUN-.75,a.p.y-.04) if t<T else TUN-.75,mix(hz+.1,LIP-.28,k))); w.x=a.p.x*(1-.8*sg(t,T,C1)); cap.at(w,.5*math.sin(t*25+i))
            elif t>=C1: u=t-C1-.045*i; top_=RW+.93+.1*i; p=tr.w(0,near+.03+.004*i,top_); cap.at(p+V((.05*math.sin(t*5+i*.35)*(i+1)*.35,0,.35*(1-E3(u/.16)) if u<.16 else .05*abs(math.sin(u*14))*math.exp(-u*4))),.1*math.sin(t*5+i*.3))
        u=t-C1; ME.p=tr.w(0,near,RW); ME.at(t,fl(t,['p0_talk0','p0_talk2','p0_talk1','p0_talk0'],4) if t<C0 else fl(t,['p0_thumb','p0_crank0'],3) if t<C1-.05 else 'p0_shock' if u<.5 else fl(t,['p0_thumb','p0_shock'],2.5),(0,0,0),.05*math.sin(t*5),.04*(u<0),.03,10); ME.o.scale.z*=mix(1,.63,E3(sg(t,C1-.06,C1+.04)))*(1+.12*math.exp(-max(0,u)*6)*math.sin(max(0,u)*30))
        for b,q in zip(BK,(17.9,16.6,17.6)): b.c=tr.w(.1,q,RW+.8); b.at(t)
        dk=sm(sg(t,C1-.1,C1+.22)); look(tr.w(.35*(1-dk),23.3-.2*t,RW+1.62-.72*dk),tr.w(0,16.5+2.*dk,RW+.72-.1*dk),46,tr.w(0,near,RW+1),4.5); cam.location+=V((.015*math.sin(t*19),0,.03*math.sin(t*16)))+shake(t,[(C1,.09)]); LB.location=tr.w(.9,22.2,RW+1.9); LB.data.energy=300*sg(t,C1-.05,C1+.25); L2.location=tr.w(.2,13.6,RW+.9); L2.data.energy=520*sg(t,C1-.25,C1+.1)
    return tick
def cab(): # the driver's cab, seen from behind; forward is +y
    F=1.3; r=empty(); B=lambda *a,**k:box(*a,parent=r,**k); [beam((-1.5,-3.6+i*.21,F-.04),(1.5,-3.6+i*.21,F-.04),.2,.07,ROOFW,parent=r) for i in range(18)]
    for i in range(22): x=-1.5+i*.143; z1=2.02 if abs(x)<.74 else 3.6; box((.146,.05,z1-F+.1),CABW,(x,0,(z1+F-.1)/2),parent=r); (abs(x)<.74) and box((.146,.05,.7),CABW,(x,0,3.37),parent=r)
    for s in(-1,1):
        for i in range(15): y=-.07-i*.143; w=.3<-y<1.6; z1=2.25 if w else 3.6; box((.05,.146,z1-F+.1),CABW,(s*1.52,y,(z1+F-.1)/2),parent=r); w and box((.05,.146,.45),CABW,(s*1.52,y,3.37),parent=r)
        beam((s*1.5,-1.7,2.27),(s*1.5,-.2,2.27),.12,.06,BRASS,parent=r); beam((s*.75,-.05,2.0),(s*.75,-.05,3.05),.08,.09,OAK,parent=r)
    for z in(2.02,3.03): beam((-.8,-.05,z),(.8,-.05,z),.09,.08,OAK,parent=r)
    for i in range(18): x=-1.6+(i+.5)*3.2/18; box((.2,2.7,.05),CABW,(x,-1.1,3.5+.42*math.sqrt(1-(x/1.6)**2)),(0,math.atan(.42*x/1.6/1.6/math.sqrt(1-(x/1.6)**2)),0),parent=r)
    for i in range(6): x=-1.25+i*.5; box((.5,.05,.42),CABW,(x,.07,3.7),parent=r) if abs(x)<1.3 else 0
    lathe([(0,.0),(.6,.0),(.64,-.03),(.66,-.12),(.66,-.3)],BLK,(0,-.42,F+.12),(PI/2,0,0),48,r); [lathe([(0,.0),(.02,.0),(.02,.02),(0,.03)],BRASS,(.6*math.cos(a),-.44,F+.12+.6*math.sin(a)),(PI/2,0,0),10,r) for a in np.linspace(0,PI,15)]; B((.5,.05,.34),IRON,(0,-.46,F+.12)); FG=glow('fire','#ff7a22',9); [B((.36,.04,.035),FG,(0,-.48,F+.02+i*.075)) for i in range(4)]
    G_=[]
    for x,z,q in((-.42,F+.6,.13),(.62,F+.66,.17)): lathe([(0,.0),(q*.86,.0),(q*.88,.03),(q,.03),(q,-.05)],BRASS,(x,-.5,z),(PI/2,0,0),32,r); lathe([(0,.0),(q*.86,.0)],glow(f'dial{x}','#f3ecd8',.35),(x,-.51,z),(PI/2,0,0),32,r); [B((.008,.004,q*.18),BLK,(x+math.sin(a)*q*.68,-.515,z+math.cos(a)*q*.68),rot=(0,a,0)) for a in np.linspace(-2.2,2.2,9)]; n=empty(r,(x,-.525,z)); box((.014,.006,q*.7),RED,(0,0,q*.28),parent=n); G_.append(n)
    LV=empty(r,(.1,-.62,F+.44)); curve([[(0,0,0),(0,0,.36)]],.024,BRASS,parent=LV); lathe([(0,-.075)]+[(.075*math.sin(a),-.075*math.cos(a)) for a in np.linspace(.3,2.9,10)]+[(0,.075)],RED,(0,0,.42),seg=24,parent=LV); lathe([(0,-.06),(.1,-.06),(.1,.06),(0,.06)],BRASS,(.1,-.62,F+.44),(0,PI/2,0),24,r); curve([[(.1,-.6,F+.4),(.1,-.5,F+.2)]],.04,IRON,parent=r)
    PZ=F+1.115; pp=[(.4,-.78,PZ),(1.2,-.78,PZ),(1.33,-.78,PZ+.04),(1.38,-.78,PZ+.17),(1.38,-.78,PZ+1.),(1.3,-.6,PZ+1.12),(1.2,-.1,PZ+1.12)]; curve([pp],.062,BRASS,6,parent=r); [lathe([(.05,-.03),(.095,-.03),(.095,.03),(.05,.03),(.05,-.03)],BRASS,(x,-.78,PZ),(0,PI/2,0),28,r) for x in(.39,1.1)]; lathe([(0,0),(.055,0)],BLK,(.362,-.78,PZ),(0,-PI/2,0),24,r)
    CO=[]
    m=paintmat('coal','#17171a',.3,.1,.5,.1)
    for i in range(12): me=bpy.data.meshes.new('coal'); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.085); [setattr(v,'co',v.co*R.uniform(.65,1.25)) for v in bm.verts]; bm.to_mesh(me); bm.free(); o=obj('coal',me,m); o.parent=r; CO.append((o,R.uniform(-1.1,1.1),R.uniform(-1.9,-1.3),R.random()*6))
    wd=bulb((0,-2.4,3.0),90,'#ffe2b8',.35); wd.parent=r; fb=bulb((0,-.9,F+.15),16,'#ff8a3a',.2); fb.parent=r
    def at(Y,t,pull=0.,press=0.): r.location=(.0,Y,.016*math.sin(t*19)); LV.rotation_euler=(1.15*pull+.03*math.sin(t*30),0,0); [setattr(n.rotation_euler,'y',-1.4+2.4*press+.25*math.sin(t*(11+4*i))) for i,n in enumerate(G_)]; [setattr(o,'location',(x+.03*math.sin(t*7+p),y,F+.06+.13*abs(math.sin(t*9+p)))) for o,x,y,p in CO]; [setattr(o,'rotation_euler',(p+t*3*(1 if i%2 else -1),t*2+p,0)) for i,(o,x,y,p) in enumerate(CO)]; fb.data.energy=16+5*math.sin(t*23)+3*math.sin(t*37)
    return F,at
def s_idea(): # one handle, one pipe, one moustache
    Y0=20.; V0=7.5; place(Y0-2,72,900,trees=90,stones=60); F,cb=cab(); A,ON=CUE; COW=Act(CH,(.75,62,RT-.05),1.05); GE=Act(['g_calm','g_think','g_idea','g_suck0','g_suck1','g_curl','g_curlc','g_pull0','g_pull1'],(-.37,-.78,F),1.); PO=min(A+.62,ON-.08); PL=ON+.32; ST=Smoke(lambda q:V((.42,Y0+V0*q-.85,F+1.05)),'steam',5,10,.22,(-.8,V0,.25),spread=.06); S2=Smoke(lambda q:V((.8,Y0+V0*q+.6,1.6)),'steam',9,8,.8,(.6,V0*.5,1.4))
    def tick(t):
        y=Y0+V0*t; pull=E3(sg(t,PL,PL+.22)); cb(y,t,pull,.35+.6*sg(t,A,PL)-.7*pull); S2.at(t,True,PL,PL+1); n='g_calm' if t<.45 else 'g_think' if t<1. else 'g_idea' if t<A else fl(t,['g_suck0','g_suck1'],14) if t<PO else 'g_curl' if t<PO+.22 else 'g_curlc' if t<ON-.02 else 'g_pull0' if t<PL else 'g_pull1'
        if ON-PO<.35 and PO<=t<ON: n='g_curl'
        j=.012*math.sin(t*70)*(A<t<PO); GE.at(t,n,(j+.05*(A<t<PO),y,.10*math.sin(sg(t,1.,1.25)*PI)+.08*math.sin(sg(t,PO,PO+.2)*PI)),0,.0,.02+.05*math.exp(-abs(t-PO)*8),9); COW.at(t,CHEW(t),(0,0,0),0,0,.012,5); ST.at(t,True,PO,PO+.4)
        if A<t<PO: g=np.random.default_rng(4); m=26; a=((t*3+g.random(m))%1)[:,None]; q0=np.stack([.0-g.random(m)*.6,y-.95-g.random(m)*.1,F+1.115+(g.random(m)-.5)*.9],1); q1=np.array([[.38,y-.8,F+1.115]]); P=q0+(q1-q0)*a**1.6; TMP.append(drops(P,(q1-q0)*3.,np.full(m,.0035),SPM))
        k=sm(sg(t,0,DUR)); look((.1-.05*k,y-4.55+.45*k,2.6),(.0,y,2.45),46,(-.4,y-.78,2.4),3.2); cam.location+=V((.008*math.sin(t*23),0,.012*math.sin(t*31)))+shake(t,[(PO,.04),(PL+.15,.06)])
    return tick
def s_doubt(): # Mister Grubb's opinion
    Y0=20.; V0=5.; place(Y0-2,60,900,trees=90,stones=60); F,cb=cab(); TR,SN=CUE; COW=Act(CH+LOOK,(.1,Y0+V0*DUR+7.5,RT-.05),1.05); GE=Act(['g_side','g_sidec','g_pull1','g_curl'],(-.5,-.62,F),.9); GR=Act(['b_talk0','b_talk1','b_talk2','b_wind','b_wind2','b_snz','b_mask'],(.38,-.95,F),.9); HK=Item('hanky',.5); CG=Smoke(lambda q:V((.62,Y0+V0*q-1.,F+.98)),'steam',6,6,.13,(.35,V0-.1,.55),spread=.05); AH=Smoke(lambda q:V((.3,Y0+V0*q-1.05,F+.9)),'steam',5,14,.3,(-1.6,V0,.2),spread=.12); BL=SN+.3
    def tick(t):
        y=Y0+V0*t; cb(y,t,.9,.3); n=fl(t,['b_talk1','b_talk0','b_talk2','b_talk1','b_talk0'],6.5) if t<TR else fl(t,['b_wind2','b_wind'],7) if t<SN else 'b_snz' if t<BL else 'b_mask'
        GR.at(t,n,(.35*(1-E3(t/.25)),y,0),.05*math.sin(t*5)-.02,.04*(t<TR),.03,10); GE.at(t,'g_side' if (t%1.7)<1.5 else 'g_sidec',(0,y,0),.025*math.sin(t*3),0,.02,6); COW.at(t,CHEW(t) if t<TR else fl(t,LOOK,6),(0,0,0),0,0,.012,5); CG.at(t,t<TR,-9); AH.at(t,True,SN,SN+.2)
        if t<SN+.06: HK.at(OFF)
        else: u=sg(t,SN+.06,BL); b=math.sin(u*PI); q=max(0,t-BL); HK.at(V((.38-.5*b,y-1.0,F+.72+.02*math.sin(q*30)*math.exp(-q*4)+.12*b)),-3.*b+.12*math.sin(t*9),1)
        k=sm(sg(t,0,DUR)); look((-.02+.04*k,y-4.6+.35*k,2.6),(-.02,y,2.45),46,(.4,y-.95,2.4),3.2); cam.location+=V((.008*math.sin(t*23),0,.012*math.sin(t*31)))+shake(t,[(SN,.05),(BL,.04)])
    return tick
def hosecurve(t,a,b,sag,amp=0.,n=26): return [V(a).lerp(V(b),k/n)+V((0,0,-sag*math.sin(k/n*PI)))+V((amp*math.sin(t*40+k),amp*.5*math.sin(t*33+k*1.7),amp*math.cos(t*37+k))) for k in range(n+1)]
def whip(t,a,dirn,L=.62,n=22,k0=1.): # a loose hose end that snakes about; returns points
    p=V(a); P=[p.copy()]; ang=math.atan2(.35,dirn)
    for i in range(n): f=i/n; q=ang+dirn*(k0*(1.5*math.sin(t*19-f*4)*f+.7*math.sin(t*31+f*3)*f)-.9*(1-k0)*f*2); p=p+V((.25*math.sin(t*13+f*3)*f*L/n*k0,-math.cos(q)*L/n,math.sin(q)*L/n)); P.append(p.copy())
    return P
def s_snap(): # it works, then it does not
    place(-14,34,1500,(1,),70,120,haze='x'); 
    rr=random.Random(5); [cp(o,(x,y,H(x,y)-.02),(0,0,rr.random()*6)) for o in[o for o in COL.objects if o.name.startswith('patch')][:5] for _ in range(40) for x,y in[(rr.choice([-1,1])*rr.uniform(2.1,7),rr.uniform(-12,0))]]; hz=mistmat('#dfe6ea',.3,.5); [card(p,w,h,hz) for p,w,h in(((-14,62,10),90,20),((18,92,14),130,30))]
    tr=Train(('box','box')); U,SP,NO=CUE; B0=.22; PS=[Act([f'p{v}_flail0',f'p{v}_flail1',f'p{v}_shock'],(0,0,0),1.1,SIDE) for v in(0,2,4)]; UP=Act(['p0_shock','p0b_shock','p0b_up','p0_look'],(0,0,0),1.,SIDE); COW=Act(CH+LOOK+WALK,(.0,-5.6,RT-.05),1.12); FR=[Act([f'p{v}_flail0',f'p{v}_flail1',f'p{v}_shock'],(0,0,0),1.1) for v in(0,3)]; vb=1.2
    def pos(t): # nose of the engine and distance rolled
        if t<U: u=max(0,t-B0); k=min(u,.8); return 9-8*min(t,B0)-(8*k-4.6*k*k),9*min(t,B0)
        if t<NO: return 14-vb*(t-U)-2.2*max(0,t-SP)**2,vb*(t-U)*.4+2.2*max(0,t-SP)**2
        u=t-NO; um=DUR-NO; q=3*u+(13.5-3*um)*(u/um)**2; return 9.5-q,q # ends a step short of the cow
    SM=Smoke(lambda q:V((0,pos(max(q,NO))[0]+(-4*(q-NO) if q<NO else 0)+2.25,RT+3.95)),n=15,rate=8,size=1.6); AIR=[Smoke(lambda q,s=s:V((-.32,pos(max(q,SP))[0]+11.45+L_+GAP/2+s*.35,RT+1.25)),'steam',9,16,.3,(-.5,-s*.9,.7),SIDE,spread=.25) for s in(-1,1)]; HISS=[Smoke(lambda q,y=y:V((-1.05,pos(q)[0]+y,RT+.5)),'steam',6,9,.55,(-.6,.4,.9),SIDE) for y in(12.8,16.2)]
    def tick(t):
        y,d=pos(t); tr.at(y,d,t,.4 if t<NO else 1.); part=0 if t<U else 1 if t<NO else 2; SM.at(t,part==2); [a.at(t,part==1,SP) for a in AIR]; [h.at(t,part==0,B0) for h in HISS]; [a.o.__setattr__('location',OFF) for a in PS+[UP]+FR]; COW.o.location=OFF; g=11.45+L_+GAP/2
        if part==0:
            if t>B0: sparks(t,[p+V((-.1,0,0)) for p in contacts(tr)],(-.5,-3.4,2.2),90,1.,.34,1.3)
            for i,a in enumerate(PS): sl=1.5*E3(max(0,t-B0-.05*i)/.6); a.p=tr.w(-.1*i,14.0+i*1.0-sl+.0,RW); a.at(t,f'p{[0,2,4][i]}_shock' if t<B0 else fl(t+i*.1,a.c.n[:2],9),(0,0,.02),.35*sg(t,B0,B0+.15),0,.03,14)
            look(tr.w(-9.2,14.4,2.6),tr.w(0,14.1,2.75),50,tr.w(-1,14.4,2),7.); cam.location+=shake(t,[(B0,.16)])
        elif part==1:
            u=t-SP; za=RT+1.18; A,B=tr.w(-.32,11.45+L_+.02,za),tr.w(-.32,11.45+L_+GAP-.02,za); r=.052*(1+.25*sg(t,U,SP)+.12*math.sin(t*45)*sg(t,U,SP))
            if u<0: rope_at(hosecurve(t,A,B,.34,.012*sg(t,U,SP)),r,RUB)
            else: rope_at(whip(t,A,-1.,.5),.052,RUB); rope_at(whip(t+.4,B,1.,.5),.052,RUB)
            for p in(A,B): TMP.append(lathe([(0,-.05),(.085,-.05),(.085,.05),(0,.05)],BRASS,p,(PI/2,0,0),16))
            UP.p=tr.w(-1.5,11.45+L_-.02,RW-.12); UP.at(t,'p0b_shock' if u<0 else 'p0b_up',(0,0,.03*math.sin(t*9)),PI+.06*math.sin(t*6),0,.03,10 if u<0 else 20); (u>0) and sparks(t,[tr.w(-.4,g,za)],(-1.2,0,1.),18,1.6,.25) if u<.2 and u>0 else 0
            look(tr.w(-4.6,g-.2,1.95),tr.w(0,g-.2,2.0),45,tr.w(-.35,g,1.5),4.); cam.location+=shake(t,[(SP,.12)])+V((0,.006*math.sin(t*31),.008*math.sin(t*37)))
        else:
            u=t-NO; st=sg(u,.05,.55); COW.at(t,f'cow_walk{int(u*13)%6}' if st<1 else fl(t,LOOK,6) if u<1.2 else CHEW(t),(.35-.5*st,-.0,0),0,0,.012,5)
            for i,a in enumerate(FR): a.p=tr.w(-.45+.95*i,12.1+.1*i,RW); a.at(t,fl(t+i*.13,a.c.n[:2],8),(0,0,0),.1*math.sin(t*7+i*2),.14,.03,13)
            look((-.3+.1*u,-14.2+.15*u,1.15),(.02,-5.6,2.05),33,(0,-5.6,1.2),9.); cam.location+=V((.012*math.sin(t*50),0,.014*math.sin(t*61)))
    return tick
def s_flip(): # the workshop: the same parts, turned round
    global EXP; EXP=.35; sky('kloofendal_48d_partly_cloudy_puresky',.35,.6); FL_,NW,LO,SL=CUE; plane(-4,4,-6,2,0,scanned('floor','old_wood_floor',.45,'#d9b48a',.5)); w=box((8,.2,5),scanned('bricks','red_brick_03',.5,'#d8a58a',.55),(0,1.5,2.5)); beam((-4,1.0,4.05),(4,1.0,4.05),.2,.24,OLD); [beam((x,-3,3.95),(x,1.4,3.95),.14,.2,OLD) for x in(-1.3,0,1.3)]
    GW=glow('win','#dff0ff',4.); box((1.25,.04,1.35),GW,(-.75,1.39,2.55)); [beam((x,1.36,1.85),(x,1.36,3.25),.06,.06,OAK) for x in(-1.4,-.96,-.53,-.1)]; [beam((-1.43,1.36,z),(-.07,1.36,z),.06,.06,OAK) for z in(1.86,2.32,2.78,3.24)]; box((1.6,.18,.08),OAK,(-.75,1.32,1.8))
    beam((-2.4,1.0,.95),(2.4,1.0,.95),.7,.08,OAK); [beam((x,1.0,0),(x,1.0,.92),.1,.1,OAK) for x in(-1.6,1.6,-.2)]; put('wooden_crate_01',(-1.2,.95,1.0),.8,.2); [put('small_oil_can_01',p,1.2,q) for p,q in(((-.35,.8,.99),.5),((1.05,.85,.99),2.)) ]; bx=beam((.6,1.33,2.95),(1.7,1.33,2.95),.22,.05,OAK); [box((.05,.03,.4+.1*(i%3)),STEEL if i%2 else IRON,(.7+i*.17,1.36,2.6)) for i in range(6)]; put('wine_barrel_01',(-1.55,.1,0),1.,0,k=0); put('wine_barrel_01',(1.55,.45,0),1.,0,k=0)
    lamp((-2.6,-3.4,3.8),(.2,0,1.5),1.6,230,'#ffe4bd'); lamp((2.6,-2.6,2.6),(.3,0,1.8),1.,70,'#bcd8ff'); bulb((.35,.7,3.5),26,'#ffcf8a')
    X=.42; ZW=1.12; r=.5; hub=empty(None,(X,0,ZW),PI/2); WH=Wheel(hub,(0,0,0),r,RED,9,.14)
    for s in(-1,1): [beam((X+s*.42,q,0),(X,q,ZW),.09,.08,IRON) for q in(.16,)]; 
    beam((X-.55,.16,.05),(X+.55,.16,.05),.14,.1,IRON); lathe([(0,-.05),(.07,-.05),(.07,.3),(0,.3)],STEEL,(X,.1,ZW),(-PI/2,0,0),20); [beam((X+s*.78,.32,0),(X+s*.78,.32,3.25),.1,.1,IRON) for s in(-1,1)]; beam((X-.8,.32,3.2),(X+.8,.32,3.2),.12,.12,IRON)
    SH_=empty(None,(X,0,0)); n=14; a=np.linspace(PI/2-.62,PI/2+.62,n); me=bpy.data.meshes.new('shoe'); prof=[((r+.045)*math.cos(q),(r+.045)*math.sin(q)-r-.045) for q in a]+[(-.33,.17),(.33,.17)]; v=[(x,y,z) for y in(-.09,.09) for x,z in prof]; m=len(prof); me.from_pydata(v,[],[tuple(range(m)),tuple(range(m,2*m))[::-1]]+[(i,i+m,(i+1)%m+m,(i+1)%m) for i in range(m)]); obj('shoe',me,PINE).parent=SH_; curve([[(0,0,.1),(0,0,.62)]],.032,STEEL,parent=SH_)
    GL=glass('gl','#e6f6ff',.03); AIRM=glow('air','#0a63ff',.85); PS_=lathe([(0,-.025),(.1,-.025),(.1,.025),(0,.025)],BRASS,(0,0,.6),seg=28,parent=SH_); CY=empty(None,(X,0,2.45)); lathe([(.115,-.21),(.115,.21)],GL,seg=36,parent=CY); lathe([(0,.21),(.135,.21),(.135,.27),(0,.27)],BRASS,seg=32,parent=CY); lathe([(.035,-.21),(.135,-.21),(.135,-.27),(.035,-.27)],RED,seg=32,parent=CY)
    AU=lathe([(0,0),(.1,0),(.1,1),(0,1)],AIRM,seg=28); AD=lathe([(0,0),(.1,0),(.1,1),(0,1)],AIRM,seg=28); TK=V((X+.02,0,3.0)); hx=(0,PI/2,0); lathe([(.19,-.42),(.19,.42)],GL,TK,hx,40); [lathe([(.19,0),(.215,0),(.215,.05),(.12,.1),(0,.11)],BRASS,TK+V((s*.41,0,0)),(0,s*PI/2,0),36) for s in(-1,1)]; TA=lathe([(0,-.41),(.165,-.41),(.165,.41),(0,.41)],AIRM,TK,hx,36); lathe([(.045,2.7),(.045,2.83)],BRASS,(X,0,0),seg=16)
    PTH=catmull([V(p) for p in[(1.3,-.12,1.75),(1.0,-.12,1.78),(.95,-.12,2.1),(.95,-.1,2.7),(.96,-.03,2.95),(.87,0,3.0)]],60); curve([PTH[22:]],.05,GL,6); PX_=PTH[22]; FIX=curve([PTH[:23]],.05,GL,6); LOOSE=empty(None,PX_); lo=curve([[p-PX_ for p in PTH[:23]]],.05,GL,6,parent=LOOSE); [lathe([(.05,-.03),(.075,-.03),(.075,.03),(.05,.03),(.05,-.03)],BRASS,PTH[i],seg=20) for i in(24,40)]
    bead=lathe([(0,-1)]+[(math.sin(q),-math.cos(q)) for q in np.linspace(.3,2.9,8)]+[(0,1)],AIRM,OFF,seg=14); BD=[bead]+[cp(bead,OFF) for _ in range(25)]; BL=[cp(bead,OFF) for _ in range(40)]; GE=Act(['g_flip0','g_flip1','g_nod','g_nodb','g_look','g_shock','g_idea','g_think','g_calm'],(-.5,-.55,0),1.02); MO=Act(['m_calm','m_calmb','m_shock','m_flat','m_flat2'],(0,0,0),.36); PF=[Puffs((X-.62,-.1,2.3),FL_+.32,6,'d',.35,.5,.4,.45),Puffs((X,-.15,1.68),SL,8,'g',.5,.9,.5,.6)]; ST=Smoke(lambda q:V((PX_.x,-.2,PX_.z)),'steam',9,18,.26,(.5,-.2,-.9),spread=.2); rs=np.random.default_rng(6).random((40,4))
    def tick(t):
        dn=sg(t,SL-.07,SL); up=.12+.02*math.sin(t*6)-.05*(1-sm(sg(t,NW,NW+.4))); z=ZW+r+up*(1-dn)+.02*math.sin(max(0,t-SL)*50)*math.exp(-max(0,t-SL)*9)*(t>SL); SH_.location=(X,0,z); ph=9.*min(t,SL)+(1.2*(1-math.exp(-max(0,t-SL)*7.5)) if t>SL else 0); WH.e.rotation_euler.x=ph; k=sm(sg(t,FL_,FL_+.38)); CY.rotation_euler=(0,PI*k*1.0+.12*math.sin(max(0,t-FL_-.38)*30)*math.exp(-max(0,t-FL_-.38)*8)*(t>FL_+.38),0)
        pz=z+.6; f=sg(t,NW,NW+.45); ls=sg(t,LO+.05,SL-.05); lo_,hi=2.25,2.65; a=max(.004,(pz-.03-lo_)*f*(1-ls)); AU.location=(X,0,lo_); AU.scale=(1,1,a); b=max(.004,(hi-pz-.03)*sg(t,SL-.12,SL)); AD.location=(X,0,hi-b); AD.scale=(1,1,b); TA.scale=(1,1,1) ; q=.25+.75*sg(t,.0,NW+.5) if t<SL-.12 else 1-.42*sg(t,SL-.12,SL+.1); TA.scale=(.35+.65*q,.35+.65*q,1); hide([FIX],t>=LO); hide([lo],t<LO); LOOSE.rotation_euler=(0,-1.0*E3(sg(t,LO,LO+.16))+.1*math.sin(t*28)*math.exp(-max(0,t-LO)*3),0); LOOSE.location=PX_+V((.05,0,-.06))*sg(t,LO,LO+.1)
        for i,o in enumerate(BD):
            u=((t*.75+i/26)%1); on=t<LO; j=int(u*60); o.location=PTH[j] if on else(OFF if u*60<22 or t>LO+.3 else PTH[max(22,int(22+(u*60-22)*(1-sg(t,LO,LO+.3))))]); s=.03*(.8+.3*math.sin(i*2.1)); o.scale=(s,s,s)
        for i,o in enumerate(BL): a0=(t*2.4+rs[i,0])%1; ok=LO<t<SL+.5 and t-a0/2.4>LO; o.location=PX_+V(((rs[i,1]-.25)*1.1*a0,-.5*rs[i,2]*a0,-.3*a0-(.4+.7*rs[i,3])*a0*a0)) if ok else OFF; s=.028*(1-a0)*(.6+rs[i,3]); o.scale=(s,)*3
        ST.at(t,True,LO,SL+.2); u=t-SL; mz=z+.17; h=max(0,1.9*u-4.9*u*u*.8) if u>0 else 0; h=min(h,.24); MO.p=V((X-.19,-.14,mz)); MO.at(t,('m_calm' if t%1.1<.9 else 'm_calmb') if t<LO+.1 else 'm_shock' if u<.1 else 'm_flat' if u<.75 else 'm_flat2',(.0,0,h),.25*math.sin(u*22)*math.exp(-u*3) if u>0 else .06*math.sin(t*5),0,.03+(.22*math.exp(-u*5) if u>0 else 0),26 if u>0 else 7)
        GE.at(t,'g_flip0' if t<FL_-.02 else 'g_flip1' if t<FL_+.4 else ['g_idea','g_calm','g_look','g_nod','g_idea','g_think'][int((t-FL_-.4)/.62)%6] if t<LO else 'g_shock' if t<SL else 'g_look',(0,0,0),(-.1*math.sin(sg(t,FL_-.1,FL_+.4)*PI)+.07*math.sin(t*4)),.03+.10*abs(math.sin((t-FL_-.4)/.62*PI))*(FL_+.4<t<LO),.03+.05*abs(math.sin(t*9))*(t<LO),9); [p.at(t) for p in PF]
        if 0<u<.45: sparks(t,[(X+.2,-.05,ZW+r*.93),(X-.2,-.05,ZW+r*.93)],(1.9,-1.,1.3),60,.9,.3,.9)
        c=sm(sg(t,0,DUR)); look((-.2+.2*c,-4.9+.4*c,1.95),(.0,0,1.93),46,(X,0,1.9),4.); cam.location+=shake(t,[(FL_+.36,.04),(SL,.13)])
    return tick
def s_cut(): # the giant scissors
    y0=44; V0=10.; place(y0-V0*DUR-4,y0+22,1500,(1,),70,120,haze='x'); tr=Train(('box','flat'),engine=False,first=0.); SN=CUE[0]; g=L_+GAP/2; f=tr.cars[1].e; beam((-.32,.1,1.1),(-.32,.1,1.78),.09,.09,OAK,parent=f); [setattr(put('wine_barrel_01',(x,y,1.18),1.,q,k=0),'parent',f) for x,y,q in((.5,3.3,0),(-.35,3.7,1),(.3,4.4,2),(.62,2.3,.5))]
    GR=Act(['b_grin','b_grin2','b_snip','b_blow'],(0,0,0),1.12,SIDE); SM=Smoke(lambda q:V((1.2,y0-V0*q-8,RW+1.3)),n=12,rate=8,size=1.2,v=(0,.5,.5),rz=SIDE); AIR=[Smoke(lambda q,s=s:V((-.35,y0-V0*q+g+s*.3,RT+2.0)),'steam',10,20,.34,(-.4,-V0*1.+s*1.3*(1 if s>0 else .4),.5),SIDE,spread=.25) for s in(-1,1)]; HAT=0
    def tick(t):
        k=max(0,t-SN-.12); y=y0-V0*t+(2.2*k*k if k else 0); tr.at(y,None,t); SM.at(t); za=RT+1.9; A,B=tr.w(-.34,L_+.03,za),tr.w(-.34,L_+GAP+.1,za-.32); u=t-SN
        for a in AIR: a.v.y=-(V0-4.4*k)+(1.3 if a is AIR[1] else -.5); a.at(t,True,SN)
        if u<0: rope_at(hosecurve(t,A,B,-.1,.01),.055,RUB)
        else: rope_at(whip(t,A,-1.,.42),.055,RUB); rope_at(whip(t+.3,B,1.,.42),.055,RUB)
        for p in(A,B): TMP.append(lathe([(0,-.05),(.09,-.05),(.09,.05),(0,.05)],BRASS,p,(PI/2,0,0),16))
        GR.p=tr.w(-.42,g+.93,RT+1.18); n=fl(t,['b_grin','b_grin2','b_grin','b_snip'],5.5) if t<SN-.28 else 'b_grin' if t<SN-.05 else 'b_snip' if u<.12 else 'b_blow'; GR.at(t,n,(0,.12*E3(sg(u,.12,.3)),0),(.05*math.sin(t*6) if u<.12 else -.16*E3(sg(u,.12,.25))+.03*math.sin(t*30)),.04*(u<0),.03,9 if u<0 else 22)
        if u>.1: sparks(t,[p+V((-.1,0,0)) for p in contacts(tr)],(-.5,1.4,2.),80,1.,.34,1.3)
        look(tr.w(-5.4+.12*t,g+.55,2.35),tr.w(0,g+.5,2.2),48,tr.w(-.4,g+.6,2.3),4.); cam.location+=V((0,.01*math.sin(t*23),.018*math.sin(t*19)))+shake(t,[(SN,.08),(SN+.14,.12)])
    return tick
def s_stop(): # the train stops, he does not
    place(-14,40,1400); tr=Train(('box','flat')); ST,GO=CUE; V0=11.; D=6.6; TS=2*D/V0; YS=D+V0*ST; fl_=tr.cars[1].e; [setattr(put('wine_barrel_01',(x,y,1.18),1.,q,k=0),'parent',fl_) for x,y,q in((.5,3.3,0),(-.35,3.7,1))]
    def Y(t): u=min(max(0,t-ST),TS); return YS-V0*min(t,ST)-V0*u+V0*u*u/(2*TS) if t>ST else YS-V0*t
    COW=Act(CH+LOOK,(-.25,-.55,RT-.05),1.05); GR=Act(['b_fly0','b_fly1','b_flyb0','b_flyb1','b_blow'],(0,0,0),1.35); HAT=Item('tophat',1.15,0,700,800); PE=Act(['p0_hang0','p0_hang1'],(0,0,0),1.); SM=Smoke(lambda q:V((0,Y(q)+2.25,RT+3.95)),n=15,rate=8,size=1.5); HS=[Smoke(lambda q,x=x:V((x,Y(q)+2.2,RT+.7)),'steam',8,12,.8,(x*1.5,-.4,.9)) for x in(-1.2,1.2)]; PF=[Puffs((x,.6,.2),ST+TS*.95,7,'d',.8,1.4,.7,.8) for x in(-1.3,1.3)]; L0=GO+.05; y0=Y(L0)+11.45+L_+GAP+.9; TA=1.55; VG=(y0-2.2)/TA; HT=L0+TA*.93
    def tick(t):
        y=Y(t); tr.at(y,None,t,1-sg(t,ST+TS,ST+TS+.2)); SM.at(t); [h.at(t,True,ST) for h in HS]; [p.at(t) for p in PF]; COW.at(t,CHEW(t) if t<ST+.3 or t>ST+TS+.3 else fl(t,LOOK,6),(0,0,0),0,0,.012,5); (ST<t<ST+TS) and sparks(t,[(x,y+q,RT+.04) for x in(-.84,.84) for q in(1.7,2.6,4,5.7,8.6,10.2)],(0,-4.6,2.6),70,1.2,.36,1.5)
        PE.p=V((-.36,y+1.42,RT+3.35)); a=1.25*sm(sg(t,ST,ST+.25))*(1-sm(sg(t,ST+TS,ST+TS+.35)))+.15*math.sin(t*12); h=930*PX; PE.at(t,fl(t,PE.c.n,8),(0,0,0),a,0,.02,14); PE.o.location=PE.p-V((math.sin(PE.o.rotation_euler.y)*h,0,math.cos(PE.o.rotation_euler.y)*h))
        u=t-L0
        if u<0: GR.p=V((-.2,y+11.45+L_+GAP+.9,RT+1.18)); GR.at(t,'b_blow',(0,0,0),.05*math.sin(t*20),0,.03,18); HAT.at(OFF)
        else:
            g_=3.1; p=V((-.2-.75*u,y0-VG*u,RT+1.3+g_*TA*u-.5*g_*u*u)); s=u*3.0; c=V((0,0,.72)); GR.p=p; bare=t>HT; GR.at(t,fl(t,GR.c.n[2:4] if bare else GR.c.n[:2],8),(0,0,0),0,0,.03,12); a=.35*math.sin(u*5)+(.5 if u<TA else .5+1.2*(u-TA)); GR.o.rotation_euler=(0,a,0); GR.o.location=p+c-V((math.sin(a)*.72,0,math.cos(a)*.72))
            if bare: b=t-HT; hp0=V((-.2-.75*(HT-L0),y0-VG*(HT-L0),RT+1.3+g_*TA*(HT-L0)-.5*g_*(HT-L0)**2+1.2)); f=max(0,b-.42); HAT.at(hp0+V((0,-.8*b,.04*math.sin(b*9)-4.9*f*f)),.18*math.sin(b*8)+.3*f)
            else: HAT.at(OFF)
        k=sm(sg(t,0,DUR)); look((-2.7+.3*k,-8.2+.4*k,1.5),(-.2,0,2.5+.55*sm(sg(t,GO+.2,GO+1.2))),53,(0,0,2),7.); cam.location+=shake(t,[(ST,.12),(ST+TS,.2)])+V((.01*math.sin(t*41),0,.012*math.sin(t*47)))*(t<ST+TS)
    return tick
def s_mud(): # an inch from the cow
    global SPM; place(-8,26,1100,trees=90); tr=Train(('box',)); m=N('mudw'); m.b.inputs['Base Color'].default_value=hexc('#4a3220'); m.b.inputs['Roughness'].default_value=.18; SPM=m.m; HX,HY=.42,-2.5; a=np.linspace(0,2*PI,60); RR,AA=np.meshgrid(np.linspace(0,1,24),a); rad=.95*(1+.22*np.sin(AA*3+1)+.12*np.sin(AA*7)); MX,MY=HX+RR*rad*np.cos(AA),HY+RR*rad*np.sin(AA)*.8; mudm=scanned('mud','brown_mud_leaves_01',.7,'#5a3c26',.8,.8,.9,True)
    SP=.24; HF=.62; CH_,EN=CUE; Spray((HX,HY-.1,.35),2600,1.5,-.6,3.4,(.35,.25,.1),.7,once=SP,size=1.5); Spray((HX,HY-.1,.3),300,.5,-.2,1.2,(.3,.2,.1),.5,once=HF,size=1.2); COW=Act(CH+LOOK+WALK+['cow_shock','cow_moo'],(-.12,-.62,RT-.05),1.05); GR=Act(['b_mud0','b_mud1','b_hat','b_ah','b_choo','b_bless0','b_bless1','b_flyb1'],(HX,HY,-.12),1.08); HAT=Item('tophat',.92,0,700,800); ST=[Smoke(lambda q,x=x:V((x,1.6,RT+.6)),'steam',7,6,.7,(x*.8,-.5,.8)) for x in(-1.05,1.05)]; SM=Smoke(lambda q:V((0,2.25,RT+3.95)),n=9,rate=4,size=1.3,v=(.3,.2,1.)); SZ=Smoke(lambda q:V((HX-.25,HY-.1,1.05)),'steam',8,26,.5,(-1.9,-.1,.35),spread=.35); PF=Puffs((HX,HY-.2,.25),SP,8,'b',.6,1.2,.7,.6)
    def tick(t):
        tr.at(0,0,t,.15); [s.at(t) for s in ST]; SM.at(t); SZ.at(t,True,CH_+.02,CH_+.3); PF.at(t); q=max(0,t-SP); TMP.append(grid(MX,MY,.13-.1*RR**6+.05*np.sin(RR*16-q*16)*np.exp(-q*2.2)*(t>SP)*RR,mudm,'mud'))
        if t<SP: k=t/SP; GR.at(t,'b_flyb1',(-.5*(1-k)*1.2,0,3.2*(1-k)),2.2*(1-k)+.0,0,.02,9)
        else: n='b_mud1' if t<HF-.02 else 'b_hat' if t<.8 else 'b_ah' if t<CH_ else 'b_choo' if t<CH_+.38 else fl(t,['b_bless0','b_bless1'],5) if t<EN+.1 else 'b_bless1'; w=.35*math.exp(-q*6)*math.cos(q*26)+(.28*math.exp(-(t-HF)*9)*math.cos((t-HF)*28) if t>HF else 0); GR.at(t,n,(0,0,0),.03*math.sin(t*5)-(.14*math.exp(-(t-CH_)*6) if t>CH_ else 0),0,.02,8); GR.o.scale=(GR.o.scale.x*(1+w*.6),1,GR.o.scale.z*(1-w*.6))
        if t<HF: HAT.at(V((HX+.05*math.sin(t*9),HY-.02,-.12+1.08*(668+92)*.9*PX+(3.4*(1-(t/HF))**1.0 if t>.1 else 9))),.5*math.sin(t*10)*(1-t/HF))
        else: HAT.at(OFF)
        u=t-CH_-.42; COW.at(t,CHEW(t) if t<SP else fl(t,LOOK,6) if t<SP+.45 else CHEW(t) if t<CH_+.05 else 'cow_shock' if u<0 else f'cow_walk{int(u*12)%6}',(-1.35*max(0,u) if u>0 else 0,0,.16*math.sin(sg(t,CH_+.05,CH_+.3)*PI)),0,0,.014,6); k=sm(sg(t,0,DUR)); look((.12-.1*k,-7.4+.3*k,1.12),(.03,-1.6,1.42),41,(HX,HY,1.),6.); cam.location+=shake(t,[(SP,.12),(HF,.04),(CH_+.02,.07)])
    return tick
def s_end(): # a car breaks loose and stops by itself
    place(-20,42); tr=Train(('box',),engine=False,first=0.); BR,SP=CUE; V0=6.4; D=V0*(SP+.32-BR)/2; TS=2*D/V0; YE=-7.5; YS=YE+D+V0*BR; COW=Act(CH+LOOK,(0.05,-8.05,RT-.05),1.05); PE=Act(['p0_shock','p0_flail0','p0_flail1','p0_proud','p0_cheer','p0_thumb'],(0,0,0),1.05); PF=[Puffs((x,YE+1.2,.2),SP+.1,7,'d',.7,1.2,.6,.8) for x in(-1.1,1.1)]; HS=Smoke(lambda q:V((-.35,Y(q)-.45,RT+1.0)),'steam',9,13,.32,(-.5,-.6,.5),spread=.25); PU=Puffs((0,0,0),.12,6,'g',.5,.8,.6,.5)
    def Y(t): u=min(max(0,t-BR),TS); return YS-V0*min(t,BR)-(V0*u-V0*u*u/(2*TS))
    CHN=[lathe([(.05+.016*math.cos(a),.016*math.sin(a)) for a in np.linspace(0,2*PI,9)],IRON,OFF,seg=20) for _ in range(5)]
    def tick(t):
        y=Y(t); on=BR<t<BR+TS; tr.at(y,None,t,1-sg(t,BR+TS,BR+TS+.15)); [p.at(t) for p in PF]; PU.c=V((0,y-.3,RT+.9)); PU.at(t); HS.at(t,True,-9,SP+.5); COW.at(t,CHEW(t) if not SP+.35<t<SP+.95 else fl(t,LOOK,6),(0,0,0),0,0,.012,5); on and sparks(t,[(x,y+q,RT+.04) for x in(-.84,.84) for q in(.8,1.9,3.7,4.8)],(0,-3.4,2.4),70,1.1,.36,1.4)
        w=whip(t,(-.35,y-.02,RT+1.0),1.,.55,22,1-.75*sg(t,SP,SP+.6)); rope_at([V((p.x,2*(y-.02)-p.y-.0,p.z)) if p.y>y else p for p in w],.05,RUB); sw=.5*math.sin(t*9)*(1-.6*sg(t,SP,SP+1)); [setattr(c,'location',(.0+math.sin(sw*(i+1)/5)*.08*(i+1),y-.32,RT+.8-.085*i)) for i,c in enumerate(CHN)]; [setattr(c,'rotation_euler',(PI/2*(i%2),sw,PI/2*(i%2))) for i,c in enumerate(CHN)]
        PE.p=V((.12,y+.62,RW)); e=t-SP-.3; PE.at(t,'p0_shock' if t<BR else fl(t,['p0_flail0','p0_flail1'],9) if e<0 else fl(t,['p0_proud','p0_cheer'],2.6),(0,0,0),(-.28*sm(sg(t,BR,BR+.2))*(1-sm(sg(t,SP+.2,SP+.4)))+.03*math.sin(t*6)),.1*(e>.1),.03+(.1*math.exp(-e*6) if e>0 else 0),13)
        k=t/DUR; look((-.5+.3*k,-16.3+.35*k,1.1),(.05,-8,2.62),41,(0,-8,1.5),9.); cam.location+=shake(t,[(.1,.05),(BR,.06),(SP+.28,.13)])
    return tick
run()
