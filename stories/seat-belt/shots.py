import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../kit/kit.py')).read())
# ================= materials
def bright(name,col,e=.32,rough=.7): m=N(name); m.b.inputs['Base Color'].default_value=hexc(col); m.b.inputs['Roughness'].default_value=rough; m.b.inputs['Emission Color'].default_value=hexc(col); m.b.inputs['Emission Strength'].default_value=e; m.b.inputs['Specular IOR Level'].default_value=.2; return m.m
YEL=bright('strap','#bb7600',.04,.85); EDG=bright('edge','#17121a',.0); STI=bright('stit','#8a4a00',.0,.9); CHA=bright('chalk','#ffffff',1.6); CHROME=metal('chrome','#dfe4e8',.12,1.,0,.02); RUB=paintmat('rubber','#1d1c1c',.75,0,0,.5); WHT=paintmat('whitewall','#efe9da',.5,0,.1,.2); DARK=paintmat('dark','#241f1d',.7,0,0,.3); REDB=bright('btn','#e3261b',.3,.35); CUTR=bright('cutr','#ffd9a8',.12)
LEA=scanned('leather','fabric_leather_01',1.6,'#7a3f26',.85,.6); CLEAR_=glass('screen')
# ================= an open nineteen-fifties car, built from parts. Nose toward -y, driver on its left (+x), passenger seat at x -.36
SEAT=.82
def pod(c,r,mat,par,arch): # a wing: half an egg shell with a round hole for the wheel
    n,k=56,30; U,Vv=np.meshgrid(np.linspace(0,2*np.pi,n),np.linspace(0,np.pi,k)); X=c[0]+r[0]*np.sin(Vv)*np.cos(U); Y=c[1]+r[1]*np.cos(Vv); Z=c[2]+r[2]*np.sin(Vv)*np.sin(U); i=np.arange(n*k).reshape(k,n); q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); v=np.stack([X,Y,Z],-1).reshape(-1,3); m=v[q].mean(1); keep=((m[:,1]-arch[0])**2+(m[:,2]-arch[1])**2>arch[2]**2)&(m[:,2]>.24); o=mesh(v,q[keep],mat,'pod'); o.parent=par; return o
class Car:
    def __init__(s,col='#a30d0a',cut=False,scale=1.,seat=True):
        s.e=e=bpy.data.objects.new('car',None); COL.objects.link(e); s.k=scale; e.scale=(scale,)*3; PA=paintmat('car'+col,col,.26,0,.45,.18)
        ys=np.unique(np.concatenate([np.linspace(-2.15,-1.75,14),np.linspace(-1.75,-.5,22),np.linspace(-.5,.76,20),np.linspace(.76,1.75,18),np.linspace(1.75,2.15,14)])); a=np.linspace(np.pi,0,71); A,Yg=np.meshgrid(a,ys); f=np.where(np.abs(Yg)>1.75,np.sqrt(np.clip(1-((np.abs(Yg)-1.75)/.402)**2,0,1)),1.); w=.80-.10*ss(-Yg,.6,2.)-.06*ss(Yg,1.,2.); h=.80+.02*ss(Yg,-1.9,-.6)+.06*ss(Yg,.7,1.)-.12*ss(Yg,1.1,2.1)-.06*ss(-Yg,1.2,2.1); ca,sa=np.cos(A),np.sin(A); X=w*np.sign(ca)*np.abs(ca)**.42*f; Z=.28+(h-.28)*sa**.42+.028*np.exp(-(X/.12)**2)*(Yg<-.5)*(sa>.5); Z=.52+(Z-.52)*f
        i=np.arange(X.size).reshape(X.shape); q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); v=np.stack([X,Yg,Z],-1).reshape(-1,3); m=v[q].mean(1); hole=(m[:,1]>-.5)&(m[:,1]<.76)&(np.abs(m[:,0])<.70)&(m[:,2]>.7); side=(m[:,1]>-.44)&(m[:,1]<.70)&(m[:,0]<-.3) if cut else np.zeros(len(m),bool); o=mesh(v,q[~(hole|side)],PA,'body'); o.parent=e; B=lambda size,mat,loc,rot=(0,0,0),bev=.015: box(size,mat,loc,rot,bev,e); C=lambda P,r,mat,res=4: curve(P,r,mat,res,parent=e)
        for sx in(-1,1): pod((sx*.66,-1.32,.36),(.21,.60,.42),PA,e,(-1.32,.33,.365)); pod((sx*.66,1.32,.36),(.21,.66,.43),PA,e,(1.32,.33,.365))
        B((1.3,1.3,.05),DARK,(0,.12,.33)); B((1.34,.05,.44),DARK,(0,-.52,.56)); B((1.36,.05,.5),DARK,(0,.80,.56)); [B((.04,1.24,.42),PA,(sx*.72,.13,.55)) for sx in((1,) if cut else(-1,1))]
        B((1.36,.13,.17),PA,(0,-.47,.79),(.0,0,0),.05); [lathe([(0,.0),(.052,0),(.058,.014),(.05,.02),(0,.012)],CHROME if j%2 else WHT,(x,-.40,.80),(-math.pi/2,0,0),24,e) for j,x in enumerate((.18,.36,.54))]
        s.horn=lathe([(0,0),(.075,0),(.085,.02),(.07,.05),(0,.065)],REDB,(-.36,-.40,.87),(-.35,0,0),28,e); lathe([(0,0),(.1,0),(.1,.02),(0,.02)],CHROME,(-.36,-.40,.855),(-.35,0,0),28,e)
        if seat:
            for x0 in(-.38,.38):
                P=[[(x0+dx,y,z+.012*math.cos(dx*20)) for y,z in[(.00,.46),(-.03,.64),(-.02,.74),(.06,.77),(.3,.755),(.5,.75),(.57,.80),(.63,1.0),(.68,1.22),(.73,1.27),(.79,1.21),(.8,.8)]] for dx in np.arange(-.27,.28,.09)]; P=[[tuple(p) for p in cr(np.array(q),40)] for q in P]; C(P,.052,LEA,3)
        C([[(-.64,-.56,.80),(-.60,-.50,.88),(0,-.60,.90),(.60,-.50,.88),(.64,-.56,.80)]],.011,CHROME); gx=np.linspace(-.6,.6,24); GX,GK=np.meshgrid(gx,[0,1]); o=grid(GX,-.60+.10*(GX/.6)**2+.0*GK,.80+GK*(.10-.02*(GX/.6)**2),CLEAR_,'screen'); o.parent=e
        rim=[(x,-.5) for x in np.linspace(-.66,.66,14)]+[(.70,y) for y in np.linspace(-.44,.7,14)]+[(x,.77) for x in np.linspace(.66,-.66,14)]+([] if cut else[(-.70,y) for y in np.linspace(.7,-.44,14)]); zz=lambda x,y:.28+(.80+.02*float(ss(y,-1.9,-.6))+.06*float(ss(y,.7,1.))-.28)*math.sin(math.acos(min(1,(abs(x)/.80)**(1/.42))))**.42; L=[(x,y,zz(x,y)+.012) for x,y in rim]; C([L+([] if cut else[L[0]])],.017,CHROME)
        if cut: q=[(-.70,.74,.86),(-.79,.71,.72),(-.80,.70,.5),(-.79,.70,.30),(-.79,.13,.28),(-.79,-.44,.30),(-.80,-.44,.5),(-.79,-.45,.70),(-.70,-.48,.83)]; C([q],.026,CUTR)
        C([[(-.80,-1.98,.36),(-.72,-2.16,.36),(-.3,-2.25,.36),(.3,-2.25,.36),(.72,-2.16,.36),(.80,-1.98,.36)]],.05,CHROME); C([[(-.76,2.0,.38),(-.66,2.18,.38),(.66,2.18,.38),(.76,2.0,.38)]],.05,CHROME); [C([[(sx*.34,-2.24,.24),(sx*.34,-2.30,.36),(sx*.34,-2.24,.50)]],.045,CHROME) for sx in(-1,1)]
        th=np.linspace(0,2*np.pi,40); C([[(.42*math.cos(q),-2.13+.10*math.cos(q)**2,.54+.13*math.sin(q)) for q in th]],.024,CHROME); [C([[(x,-2.13+.1*(x/.42)**2,.54-.12*math.sqrt(1-(x/.43)**2)),(x,-2.17+.1*(x/.42)**2,.54),(x,-2.13+.1*(x/.42)**2,.54+.12*math.sqrt(1-(x/.43)**2))]],.015,CHROME) for x in np.linspace(-.35,.35,9)]
        for sx in(-1,1): lathe([(0,0),(.09,.02),(.125,.09),(.13,.13),(.115,.135)],CHROME,(sx*.64,-1.76,.66),(math.pi/2,0,0),30,e); lathe([(.115,.12),(.08,.15),(0,.165)],bright('lamp','#fff3cf',.6,.1),(sx*.64,-1.76,.66),(math.pi/2,0,0),30,e); lathe([(0,0),(.05,0),(.045,.05),(0,.07)],REDB,(sx*.62,2.02,.6),(-math.pi/2,0,0),20,e)
        C([[(.36+.15*math.cos(q),-.26+.06*math.sin(q),.93+.14*math.sin(q)) for q in th]],.014,WHT); C([[(.36,-.26,.93),(.36,-.44,.84)]],.016,CHROME); C([[(0,-2.12,.70),(0,-2.02,.80),(0,-1.86,.84)]],.02,CHROME)
        s.w=[]
        for sx in(-1,1):
            for y in(-1.32,1.32):
                g=bpy.data.objects.new('hub',None); COL.objects.link(g); g.parent=e; g.location=(sx*.70,y,.33); pr=[(.19,-.09),(.27,-.10),(.32,-.075),(.33,-.03),(.33,.03),(.32,.075),(.27,.10),(.19,.09)]; lathe(pr,RUB,rot=(0,math.pi/2,0),seg=44,parent=g); d=.099*sx; lathe([(.20,0),(.262,.006)],WHT,(d,0,0),(0,sx*math.pi/2,0),44,g); lathe([(0,.045),(.07,.04),(.10,.012),(.16,.02),(.20,.0),(.2,-.05)],CHROME,(d*.9,0,0),(0,sx*math.pi/2,0),36,g); [box((.02,.05,.13),CHROME,(d*1.12,.13*math.cos(q),.13*math.sin(q)),(q+math.pi/2,0,0),.004,g) for q in np.linspace(0,2*np.pi,7)[:-1]]; s.w.append(g)
        s.M=Matrix()
    def at(s,p=(0,0,0),rz=0.,pitch=0.,dist=0.,roll=0.):
        q=Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(pitch,4,'X')@Matrix.Rotation(roll,4,'Y'); s.M=Matrix.Translation(V(p))@q@Matrix.Scale(s.k,4); s.e.location=p; s.e.rotation_euler=q.to_euler()
        for g in s.w: g.rotation_euler=(-dist/.33,0,0)
    def P(s,*l): return s.M@V(l)
# ================= straps: flat bands with an ink edge, redrawn every frame
def cr(P,n): # a smooth line through points
    P=np.asarray(P,float); Q=np.concatenate([[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]); m=len(P)-1; t=np.linspace(0,m-1e-6,n); i=t.astype(int); u=(t-i)[:,None]; a,b,c,d=Q[i],Q[i+1],Q[i+2],Q[i+3]; return .5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)
def band(pts,w=.10,part=1.,mat=None,edge=True,lift=0.):
    if part<=.02: return
    L=cr(pts,46); L=L[:max(3,int(46*part))]; T=np.gradient(L,axis=0); n=np.stack([-T[:,2],T[:,0]*0,T[:,0]],1); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    def strip(hw,dy,m,k=np.array([-1,1.])): G_=L[None]+n[None]*(k[:,None,None]*hw)+np.array([0,dy-lift,0]); cloth_grid(G_[...,0],G_[...,1],G_[...,2],m).visible_shadow=dy==0
    if edge: strip(w/2+.021,.006,EDG); strip(w*.40,-.004,STI,np.array([.82,1.])); strip(w*.40,-.004,STI,np.array([-1,-.82]))
    strip(w/2,0,mat or YEL)
class Straps: # the seat's anchors, and the ways to be tied to it (front view). m=-1 passenger, +1 driver
    def __init__(s,car,m=-1): s.c=car; s.m=m; s.bk=[box((.13,.05,.105),CHROME,bev=.02),box((.07,.03,.05),REDB,bev=.012)]; s.ink=box((.155,.04,.13),EDG,bev=.02)
    def buckle(s,p,k=1.,press=0.): p=V(p); [setattr(o,'scale',(k,)*3) for o in(*s.bk,s.ink)]; s.bk[0].location=p+V((0,-.03,0)); s.bk[1].location=p+V((0,-.055*k**.5-.012+.018*press,0)); s.ink.location=p+V((0,-.012,0))
    def nob(s): [setattr(o,'location',OFF) for o in(*s.bk,s.ink)]
    def L(s,*q): return [s.c.P((x if s.m<0 else -x),y,z) for x,y,z in q]
    def lap(s,part=1.,d=0.,dz=0.,hi=0.): band(s.L((-.72,.34,.78),(-.68,.04,.90),(-.36,-.07-d,.98+dz),(-.10,-.02-d*.5,.94),(-.02,.02,.90)),part=part)
    def diag(s,part=1.,d=0.,dz=0.): band(s.L((-.62,.62,1.40),(-.67,.08,1.31+dz),(-.36,-.07-d,1.13+dz*.6),(-.12,-.03-d*.5,.98),(-.02,.01,.90)),part=part,lift=.012)
    def chest(s,part=1.,d=0.,dz=0.): band(s.L((-.62,.62,1.32),(-.67,.08,1.20+dz),(-.36,-.07-d,1.08+dz),(-.05,.08,1.13+dz),(-.02,.62,1.26)),part=part)
    def belly(s,k=1.,d=0.,r=0.): # both straps through one buckle in the middle; r slides that buckle down to the hip
        x,z=mix(-.36,-.02,r),mix(1.04,.90,r); c=(x,-.10-d*(1-r),z); band(s.L((-.72,.34,.78),(mix(-.66,-.68,r),.03,.90),(mix(-.48,-.36,r),-.08-d*(1-r),mix(1.0,.98,r)),c),part=k); band(s.L((-.62,.62,1.40),(-.67,.08,1.30),(mix(-.49,-.36,r),-.08-d*(1-r),1.14),c),part=k,lift=.012)
        if r<.98: band(s.L(c,(mix(-.2,-.02,r),-.07,mix(1.0,.90,r)),(-.02,.06,.88)),part=1 if k>=1 else 0)
        return s.L(c)[0]
    def vee(s,k,d=0.): # the chalk V
        band(s.L((-.67,.04,1.31),(-.36,-.09-d,1.13),(-.12,-.06-d,.99),(-.02,-.04,.905),(-.12,-.06-d,.93),(-.36,-.09-d,.98),(-.68,-.0,.90)),.026,k,CHA,False,.05)
class Flat: # a loose cut-out held by its middle
    def __init__(s,names,k=1.,w=560): s.c=Cut(names if isinstance(names,list) else [names],w,560,k); s.o=s.c.o; s.k=k
    def at(s,p,a=0.,k=1.,rz=0.,name=None,rx=0.): 
        if name: s.c.show(name)
        q=Euler((rx,a,rz)); s.o.rotation_euler=q; s.o.scale=(k,k,k); s.o.location=V(p)-q.to_matrix()@V((0,0,.42*s.k*k))
EK=.95; EZ=SEAT-175*PX*EK # the egg's card stands this high when he sits
CAPZ=(175+600)*PX*EK
# ================= the desert test track
def desert(side=False,tent=(3.6,7.5,0.),ex=.22,sun_=(-.55,-.6,.62),seed=3):
    global EXP; EXP=ex; sky('kloofendal_48d_partly_cloudy_puresky',.85,.9,(sun_,4.6,'#ffe0b4',.012)); rr=random.Random(seed)
    m=N('sand'); p,nn,g=sep(m); a=flat(m,'dry_ground_01',.33); b=flat(m,'coast_sand_01',.4); r=flat(m,'rock_face_03',.07); n=m.noise(g.outputs['Position'],.5,8,.65); at_=m.n('Attribute',attribute_name='road'); sand=m.mixc(mask(m,n,.38,.62),m.mixc(.7,a['diff'],hexc('#f0b482'),'MULTIPLY'),m.mixc(.75,b['diff'],hexc('#e8ac74'),'MULTIPLY')); road=m.mixc(.8,a['diff'],hexc('#c99870'),'MULTIPLY'); c=m.mixc(at_.outputs['Fac'],sand,road); strata=m.ramp(m.math('ADD',m.math('MULTIPLY',p[2],.045),m.math('MULTIPLY',n,.14)),[(.08,'#b5613a'),(.3,'#d98a55'),(.45,'#a84f2f'),(.62,'#e3a06a'),(.8,'#b9663f')]); steep=m.math('SUBTRACT',1.,rng01(m,nn[2],.62,.88)); far=rng01(m,p[2],.8,2.2); c=m.mixc(m.math('MULTIPLY',far,.75),c,strata); c=m.mixc(m.math('MULTIPLY',steep,.75),c,m.mixc(.8,r['diff'],strata,'MULTIPLY')); m.l(c,m.b.inputs['Base Color']); m.b.inputs['Roughness'].default_value=.93; m.bump(m.mixc(steep,a['disp'],r['disp']),1.,.05); MAT=m.m
    rd=lambda X,Y:(lambda q:ss(-np.abs(q)+fbm(X*.7,Y*.7,7)*.8,-1.9,-1.5)*(.75+.5*np.exp(-((np.abs(q)-.7)/.14)**2)))(Y if side else X)
    X,Y=np.meshgrid(np.linspace(-26,26,300),np.linspace(-14,42,320)); k=rd(X,Y); grid(X,Y,(fbm(X*.9,Y*.9,2)-.5)*.10*(1-k*.8)-.03*np.clip(k,0,1)+.0*X,MAT,'near',road=np.clip(k,0,1))
    X,Y=np.meshgrid(np.linspace(-170,170,420),np.linspace(24,260,330)); D=np.hypot(X*.8,Y); q=fbm(X*.030+2.1+seed*.37,Y*.024+.6,11,4,.5); ed=(fbm(X*.13,Y*.13,5,4)-.5)*.10; q=q+ed; e=ss(D,62,90); Z=e*(ss(q,.50,.525)*9+ss(q,.565,.585)*9+ss(q,.625,.645)*7)*(.9+.25*fbm(X*.03,Y*.03,9))+e*(fbm(X*.05,Y*.05,4)-.3)*3-.25*(1-e); grid(X,Y,Z,MAT,'mesas',road=X*0)
    hz=mistmat('#ecdccb',.24,.5); [card((x,y,z),w,h,hz) for x,y,z,w,h in[(-20,56,5,110,16),(25,95,9,170,28),(0,170,14,260,40)]]
    clear=lambda x,y:(y>2.3 if side else abs(x)>(2.3 if y>3 else 3.1)) and not(abs(x-tent[0])<3 and abs(y-tent[1])<2.6) and y>-3.4
    n=0
    while n<46:
        y=-3+rr.random()**1.3*38; x=rr.uniform(-16,16)
        if clear(x,y): put(rr.choice(['wild_rooibos_bush','wild_rooibos_bush','shrub_04']),(x,y,-.03),rr.uniform(.5,1.05),rr=rr); n+=1
    n=0
    while n<44:
        y=-3+rr.random()**1.4*40; x=rr.uniform(-17,17)
        if clear(x,y): put('sand_rocks_small_01',(x,y,-.03),rr.uniform(.22,.5),rr=rr); n+=1
    for x,y,s_ in[(-7,13,1.),(6.5,17,1.1),(-3.4,21,1.2),(-11,24,1.3),(10,27,1.3),(1.9,30,1.2),(-6,33,1.3)]: put(rr.choice(['quiver_tree_01','quiver_tree_02']),(x,y,-.1),s_,rr=rr)
    for x,y,s_ in[(-5.2,9,1.1),(7.6,11,1.2),(-9,17,1.8),(4.6,22,1.7),(-2.6,27,1.6)]: put('namaqualand_boulder_02',(x,y,-.25),s_,rr=rr)
    POST=[paintmat('pw','#f2ece0',.5),paintmat('pr','#d2321f',.5)]
    for i in range(9):
        for q in(-2.15,2.15):
            u=-1.+i*3. if not side else -10+i*2.6
            if side and q<0: continue
            x,y=(q,u+.6) if not side else (u,q+.3); [lathe([(.045,0),(.045,.2)],POST[j%2],(x,y,j*.2-.03),seg=14) for j in range(4)]; lathe([(0,0),(.06,.02),(.07,.06),(.05,.11),(0,.12)],POST[1],(x,y,.77),seg=16)
    s=booth(*tent); fl_=bunting([(-4.6,10.5),(-2.4,10.),(2.3,10.),(4.7,10.6)] if not side else [(-6,5.4),(-2.6,5.),(1.2,5.),(5.,5.4)])
    return lambda t:(s(t),fl_(t))
def bunting(P,h=3.1):
    [curve([[(x,y,-.1),(x,y,h)]],.035,OLD) for x,y in P]; F=[]; C_=[bright('fl%d'%i,c,.12,.9) for i,c in enumerate(('#e23b2a','#ffb000','#2f8f8a','#f4ead2'))]
    for (a,b),(c,d) in zip(P,P[1:]):
        L=[V((mix(a,c,k),mix(b,d,k),h-.06-.42*4*k*(1-k))) for k in np.linspace(0,1,22)]; curve([L],.009,DARK)
        for j in range(1,21,2): me=bpy.data.meshes.new('flag'); me.from_pydata([(-.13,0,0),(.13,0,0),(0,0,-.32)],[],[(0,1,2)]); o=obj('flag',me,C_[(j//2)%4]); o.location=L[j]; F.append((o,R.random()*6))
    return lambda t:[setattr(o,'rotation_euler',(.35+.45*math.sin(t*6+q),.12*math.sin(t*4+q*2),.1*math.sin(t*3+q))) for o,q in F]
def booth(x,y,rz): # the striped workshop tent, open at the front
    e=bpy.data.objects.new('tent',None); COL.objects.link(e); e.location=(x,y,0); e.rotation_euler=(0,0,rz); W2,D2,H0,H1=2.2,1.7,2.15,3.25; CL=[bright('cv0','#f6ead0',.10,.95),bright('cv1','#2f8f8a',.06,.95)]; n=14
    for i in range(n):
        a,b=-W2+2*W2*i/n,-W2+2*W2*(i+1)/n; U,Vv=np.meshgrid(np.linspace(a,b,5),np.linspace(-1,1,25)); Zr=H1-(H1-H0)*np.abs(Vv)**.85-.05*np.sin((U-a)/(b-a)*np.pi)*0-.06*np.sin(np.abs(Vv)*np.pi); o=grid(U,Vv*(D2+.15),Zr,CL[i%2],'roof'); o.parent=e
        U,Vv=np.meshgrid(np.linspace(a,b,9),np.linspace(0,1,4)); o=grid(U,U*0-D2-.16,H0-Vv*(.18+.12*np.sqrt(np.clip(1-((U-(a+b)/2)/(b-a)*2)**2,0,1))),CL[i%2],'val'); o.parent=e
        U,Vv=np.meshgrid(np.linspace(a,b,5),np.linspace(0,H0,8)); o=grid(U,U*0+D2+.04*np.sin(U*7),Vv,CL[i%2],'back'); o.parent=e
    [curve([[(sx*W2,sy*D2,-.1),(sx*W2,sy*D2,H0+.03)]],.045,OAK,parent=e) for sx in(-1,1) for sy in(-1,1)]; box((2.3,.75,.07),OAK,(-.5,.9,.86),parent=e); [box((.09,.09,.86),OLD,(-.5+q*1.05,.9+w*.3,.43),parent=e) for q in(-1,1) for w in(-1,1)]
    wx=lambda a,b,c=0.:V((x+a*math.cos(rz)-b*math.sin(rz),y+a*math.sin(rz)+b*math.cos(rz),c)); Prop('tool_cart',None,1.).at(wx(1.3,.2),(0,0,rz)); Prop('Barrel_02',None,1.).at(wx(-1.7,-1.2),(0,0,.4)); Prop('metal_jerrycan',None,1.).at(wx(-1.15,-1.35),(0,0,rz+.3)); [Prop('old_tyre',None,1.1).at(wx(1.75,-1.4,.09+.175*j),(math.pi/2,0,j)) for j in range(4)]; Prop('wooden_crate_01',None,1.).at(wx(-.8,.95,.9),(0,0,.3)); bu=bulb(wx(0,0,1.85),60,'#ffc67a',.1)
    return lambda t:setattr(bu.data,'energy',60+8*math.sin(t*9))
def tyres(L): # stacks the car runs into: they jump at the hit
    T=[]
    for i,(x,y,n) in enumerate(L): T+=[(Prop('old_tyre',None,1.12),V((x,y,.09+j*.18)),R.uniform(-1,1),R.random()*6) for j in range(n)]
    def at(t,h,d=(0,-1,0)):
        for p,b,r,q in T: u=max(0,t-h-.01*b.z); z=(1.6+1.2*abs(r)+b.z*1.5)*u-4.9*u*u; f=u>0 and z<0; s_=E3(u*1.6) if u else 0; p.at(b+V((r*.35*s_,0,max(0,z)))+V(d)*(.35+.25*b.z)*s_,(math.pi/2+(.5*r*math.sin(min(u*5,3.14))),.4*r*math.sin(min(u*5,3.14)),q+r*s_))
    return at
def run_in(t,h,v=10.5): # where the car is: rushing in, then stopped dead, nose down, rocking back
    if t<h: return v*(h-t),.012*math.sin(t*40),0
    u=t-h; return -.16*math.sin(min(u*22,3.14))*math.exp(-u*4),.115*math.exp(-u*4.5)*math.cos(u*13)*min(1,u*30),u
def trail(h,v,n=7,x=.75,off=1.7,side=False): # dust thrown up behind the wheels while it rushes in
    P=[]
    for i in range(n):
        q=h-.02-i*.075
        for sx in(-1,1): y=v*(h-q)+off; P.append(Puffs((sx*x,y,.15) if not side else (-y,sx*x,.15),q,3,'d',1.1,.9,.9,.75))
    return lambda t:[p.at(t) for p in P]
def aim(p,to,roll=0.): cam.location=p; q=(V(to)-V(p)).to_track_quat('-Z','Y'); cam.rotation_euler=(q@Euler((0,0,roll)).to_quaternion()).to_euler(); AT[0]=to
FOC=[None]; AT=[None]
def sit(egg,car,t,name,d=(0,0,0),lean=0.,x=-.36,sq=.018,rate=7.,z=0.): p=car.P(x,.06,0); egg.at(t,name,(p.x+d[0],p.y+d[1],p.z+EZ+z+d[2]),lean,0,sq,rate)
# ================= the shots
WIDE=((.12,-6.3,1.75),(-.10,0,1.12),47)
def s_hook(): # the car stops, the egg does not
    H_,TOP,CT=CUE; p,to,f=WIDE; look(p,to,f,(-.3,-2,1),5.); BG=desert(); C=Car(); K=Act(['sack0','sack1'],(0,0,0),.9); E_=Act(['e_ride0','e_ride1','e_shock0','e_fly0','e_fly1','e_fly2','e_reach','e_land','e_dz0','e_dz1','e_dz2'],(0,0,0),EK); W_a=Act(['v_dive0','v_hold0','v_hold1','v_hold2'],(0,0,0),.95); cap=Flat('cap',.63); T=tyres([(-.95,-2.62,3),(.95,-2.62,3),(-.52,-2.75,1),(.52,-2.75,1)]); tr=trail(H_,10.5); PF=[Puffs((x,-1.9,.0),H_,8,'d',.85,1.5,.8,.9) for x in(-1.35,1.35)]+[Puffs((0,-3.0,.0),CT,9,'d',.6,2.2,.3,.7)]; FE=[(Flat(f'feather{i%2}',.22),R.choice([-1,1])*R.uniform(.38,1),R.uniform(.4,1.),R.random()*6) for i in range(16)]; S0=V((-.36,.06,EZ)); CP=V((.02,-3.3,1.30))
    def fly_(u): k=u/(CT-H_); y=mix(S0.y,CP.y,1-(1-k)**1.5); z=mix(S0.z,CP.z,k)+4*.42*k*(1-k); return V((mix(S0.x,CP.x,min(1,k*2.2)**.7)+.05*math.sin(k*6),y,z))
    def tick(t):
        BG(t); y,pi,u=run_in(t,H_); C.at((0,y,0),0,pi,-y); tr(t); T(t,H_); [q.at(t) for q in PF]; q=C.P(.36,.10,0); K.at(t,'sack0' if t<H_ else 'sack1',(q.x,q.y,q.z+SEAT-.2),0,0,.03,9)
        if t<H_: sit(E_,C,t,fl(t,['e_ride0','e_ride1'],10)); cap.at((0,0,-90))
        else:
            if t<CT: P_=fly_(u); E_.at(t,'e_shock0' if u<.09 else 'e_reach' if .5<u<1.0 else fl(u,['e_fly0','e_fly1','e_fly2'],9),P_,mix(0,-.42,math.sin(min(1,u/(CT-H_))*3.14))+.10*math.sin(u*13),0,.05,20)
            else: v=t-CT; E_.at(t,'e_land' if v<.22 else fl(v,['e_dz0','e_dz1','e_dz2','e_dz1'],6),CP+V((.0,0,.10*abs(math.sin(v*9))*math.exp(-v*4))),.06*math.sin(v*8),0,.10*math.exp(-v*5)+.02,16)
            # the cap leaves late and comes down last
            c=t-H_-.12; e0=S0+V((0,0,CAPZ)); land=CT+.62; g=CP+V((.0,-.04,(20+600*.86)*PX*EK-.03))
            if c<0: cap.at(e0)
            else: k=min(1,(t-H_-.12)/(land-H_-.12)); b=max(0,t-land); cap.at(V((mix(e0.x,g.x,k)+.35*math.sin(k*3.14),mix(e0.y,g.y,1-(1-k)**1.8),mix(e0.z,g.z,k)+4*.75*k*(1-k)-(.05*math.exp(-b*6)*math.cos(b*22) if b else 0))),k*12.566*(1-0*k) if k<1 else .06*math.sin(b*9))
        a=CT-.55; k=E3(sg(t,a,CT)); W_a.at(t,'v_dive0' if t<CT-.06 else 'v_hold0' if t<CT+.35 else fl(t,['v_hold1','v_hold2'],3),(OFF if t<a else V((mix(2.2,.02,k),-3.2,.25*math.sin(k*3.14)*(1-k)))),mix(-.75,0,sg(t,CT-.25,CT+.02)),0,.03+.10*math.exp(-max(0,t-CT)*6)*(t>CT),14)
        for i,(o,x,s_,q) in enumerate(FE): v=t-CT; o.at(OFF if v<0 else CP+V((x*1.3*E3(v*1.6)+.12*math.sin(v*3+q),-.12-.2*(i%3),.1+s_*1.2*E3(v*2)-.5*v*v)),v*2+q)
        k=sm(sg(t,H_+.1,CT)); CAM.angle=math.radians(mix(36,47,sm(sg(t,0,H_)))); aim(V((mix(.12,.0,k),mix(-6.3,-7.35,k),mix(1.75,1.6,k)))+shake(t,[(H_,.30),(CT,.08)])+V((.04*math.sin(t*2),0,0)),(mix(-.10,-.05,k),mix(0,-3.3,k),mix(1.12,1.16,k)),.012*math.sin(t*3))
    return tick
def s_idea():
    NO,ID=CUE; look((0,-5.3,1.45),(0,0,1.02),45,(0,0,1),4.); BG=desert(tent=(2.7,5.2,.0),seed=5); C=Car(); C.at((-1.5,3.4,0),.62); Prop('wooden_crate_01',None,1.).at((-.80,.02,0),(0,0,.2)); PL=Flat(['pillow1','pillow'],.62,760); E_=Act(['e_diz0','e_diz1','e_diz2','e_sad','e_look'],(-.80,-.12,.42-.10),.9); W_a=Act(['v_talk0','v_talk1','v_talk2','v_idea'],(.03,.25,0),.98); G_=Act([f'g_walk{i}' for i in range(4)]+['g_nose0','g_nose1','g_stand0'],(.86,-.15,0),.98); cap=Flat('cap',.60); PF=Puffs((-.8,-.2,.6),.02,6,'d',.5,1.2,.5,.6); FE=[(Flat(f'feather{i%2}',.17),R.uniform(-1.1,1.1),R.uniform(0,1),R.random()*6) for i in range(9)]
    def tick(t):
        BG(t); PF.at(t); PL.at((-.80,-.02,.52),.03*math.sin(t*8),1.); E_.at(t,fl(t,['e_diz0','e_diz1','e_diz2','e_diz1'],7) if t<1.5 else 'e_sad' if t<ID else 'e_look',(0,0,0),.16*math.sin(t*7)*math.exp(-t*.9),0,.03,9)
        W_a.at(t,'v_talk0' if t<.5 else fl(t,['v_talk1','v_talk0'],3) if t<ID else 'v_idea',(0,0,.16*abs(math.sin((t-ID)*9))*math.exp(-(t-ID)*2.5) if t>ID else 0),0,0,.028,8)
        k=sg(t,0,NO+.25); x=mix(1.35,0,k); G_.at(t,f'g_walk{int(t*9)%4}' if t<NO else 'g_nose0' if t<NO+.55 else fl(t,['g_nose1','g_nose1','g_nose0'],4) if t<ID+.3 else 'g_nose1',(x,0,.05*abs(math.sin(t*14))*(k<1)),-.10*math.exp(-abs(t-NO)*7)*(t>NO),0,.03,8)
        u=sg(t,0,NO); g=V((.86+x,-.2,1.24)); cap.at(OFF if t>=NO else V((mix(-.7,g.x,u),-.25,mix(2.2,g.z,u)+4*.75*u*(1-u))),u*9.42)
        for i,(o,x0,s_,q) in enumerate(FE): o.at((-.5+x0+.2*math.sin(t*2+q),-.3+.1*(i%3),max(.03,2.+s_*.9-.55*t)),t*1.4+q)
        aim(V((mix(-.08,.12,t/DUR),-6.35+.14*t,1.5)),(.05,0,.98))
    return tick
def s_lap():
    CL,GA,SN=CUE; look((-.6,-3.7,1.75),(-.6,0,1.16),42,(-.4,0,1.2),3.5); BG=desert(tent=(2.2,6.,0),seed=7); C=Car(); C.at(); S_=Straps(C); K=Act(['sack0'],(.36,.10,SEAT-.2),.9); E_=Act(['e_look','e_calm0','e_proud','e_brow','e_calm1'],(0,0,0),EK); W_a=Act(['v_pull0','v_pull1','v_done'],(-1.14,.42,.05),.95); G_=Act(['g_laugh0','g_laugh1','g_snap0','g_snap1','g_stand0'],(2.7,-1.4,0),1.); FL=[Puffs((-.02,-.12,.94),CL,5,'g',.28,.5,.3,.4)]
    def tick(t):
        BG(t); K.at(t,None,(0,0,0),.03*math.sin(t*3)); k=sm(sg(t,.12,CL)); c=sg(t,CL,CL+.12); S_.lap(k,dz=.012*math.sin(t*50)*math.exp(-abs(t-CL)*8)); S_.buckle(C.P(-.02,.0,.90) if t>CL-.02 else OFF,1+.35*math.exp(-max(0,t-CL)*9)); [q.at(t) for q in FL]
        sit(E_,C,t,'e_look' if t<CL else 'e_proud' if t<GA else fl(t,['e_brow','e_calm1','e_brow'],3),(0,0,.05*math.exp(-max(0,t-CL)*7)*math.sin((t-CL)*24)*(t>CL)),0); W_a.at(t,('v_pull0' if k<.45 else 'v_pull1') if t<CL+.12 else 'v_done',(.10*k-.05*c,0,0),.05*k,0,.03,13)
        l=t-GA; sn=next((q for q in(SN-GA-.05,SN-GA+.32) if 0<=l-q<.16),None); pull=any(-.16<l-q<0 for q in(SN-GA-.05,SN-GA+.32)); G_.at(t,'g_snap0' if pull else 'g_snap1' if sn is not None else fl(l,['g_laugh0','g_laugh1','g_laugh0','g_laugh0','g_laugh1'],7),(0,0,.09*(sn is not None)),.05*math.sin(l*7),.03,.035,10)
        if t<GA: aim(V((-.62+.05*t,-3.75+.22*t,1.95)),(-.58,0,1.20))
        else: FOC[0]=(2.7,-1.4,1.2); aim(V((2.45+.10*l,-4.95+.16*l,1.35))+shake(t,[(SN-.05,.03),(SN+.32,.03)]),(2.62,-1.4,1.02)); return
        FOC[0]=(-.4,0,1.2)
    return tick
SB=[-.14,.0,.25,.55,.85,1.15,1.42,1.62]
def s_fold(): # from the side, with the car cut open: the legs stay, the rest folds
    H_,F_=CUE; look((-.2,-6.2,1.7),(0,0,1.),44,(-.3,-.5,1),5.); BG=desert(True,tent=(-.6,7.5,0),seed=9); C=Car(cut=True); K=Act(['sack0'],(0,0,0),.86); E_=Act([f's_fold{i}' for i in range(8)]+['s_ride','s_dizzy0','s_dizzy1'],(0,0,0),EK); T=tyres([(2.58,-.75,3),(2.58,.0,3),(2.58,.7,3)]); [beam((3.35,-1.5+i*.0,.22+i*.27),(3.35,1.5,.22+i*.27),.16,.25,PINE if i%2 else OAK) for i in range(5)]; [beam((3.5,y,-.1),(3.5,y,1.7),.2,.2,OLD) for y in(-1.1,0,1.1)]; tr=trail(H_,11.,side=True); PF=[Puffs((2.3,y,.0),H_,7,'d',.7,1.5,1.,1.) for y in(-.6,.5)]; HK=Puffs((.45,-.75,1.05),F_+.05,6,'g',.4,1.,.8,.5); EY=-.52
    v=11.; BO=F_+.55
    def bend(t):
        if t<H_: return -.06+.05*math.sin(t*20)
        if t<F_: return 1.62*sm(sg(t,H_,F_+.02))
        if t<BO: u=t-F_; return 1.62-.22*abs(math.sin(u*14))*math.exp(-u*5)
        return mix(1.62,-.14,E3(sg(t,BO,BO+.3)))+.0
    def tick(t):
        BG(t); y,pi,u=run_in(t,H_,v); X=-y; C.at((X,0,0),math.pi/2,pi,X); tr(t); T(t,H_,(1,0,0)); [q.at(t) for q in PF]; HK.at(t); b=bend(t); q=C.P(.36,.30,SEAT-.2); K.at(t,None,(q.x+.12*math.sin(min(1,u*3)*3.14)*(t>H_),q.y,q.z),.25*math.exp(-u*4)*math.sin(min(u*8,3.14))*(t>H_)); q=C.P(-.36,.34,0); i=min(range(8),key=lambda j:abs(SB[j]-b)); nm='s_ride' if t<H_ else fl(t,['s_dizzy0','s_dizzy1'],7) if t>BO+.24 else f's_fold{i}'; sh=.07*sm(sg(t,H_,F_))*(t<BO); E_.at(t,nm,(q.x+sh,EY,q.z+EZ),(.10*math.sin((t-BO)*6)*(t>BO+.24)),0,.02,9)
        x0,z0=q.x+sh,q.z+SEAT; band([V(p) for p in((x0-.36-sh,EY+.3,z0-.05),(x0-.30,EY-.03,z0+.03),(x0-.02,EY-.06,z0+.13),(x0+.21,EY-.05,z0+.215),(x0+.31,EY+.12,z0+.20))]); C.horn.scale=(1,1,.4 if F_<t<BO else 1)
        k=sm(sg(t,H_-.05,F_+.15)); aim(V((mix(X*.96+.15,.05,k),mix(-7.,-4.35,k),mix(1.75,1.55,k)))+shake(t,[(H_,.22),(F_,.09)]),(mix(X*.96+.15,-.02,k),0,mix(1.05,1.08,k)),.01*math.sin(t*3)); FOC[0]=(X,EY,1.)
    return tick
def s_soap():
    CL,CU,H_,BO=CUE; look((-.6,-3.7,1.75),(-.6,0,1.16),44,(-.4,0,1.2),4.); BG=desert(tent=(2.6,6.5,0),seed=11); C=Car(); S_=Straps(C); K=Act(['sack0','sack1'],(0,0,0),.9); E_=Act(['e_look','e_calm2','e_ride0','e_ride1','e_slip0','e_slip1','e_skate0','e_skate1','e_skate2'],(0,0,0),EK); W_a=Act(['v_pull0','v_pull1','v_done'],(-1.14,.42,.05),.95); G_=Act(['g_stand0','g_stand1','g_eek','g_flip0','g_flip1'],(.46,-3.45,0),.92); T=tyres([(-.98,-2.62,3),(.98,-2.62,3)]); tr=trail(H_,10.5); PF=[Puffs((x,-1.9,.0),H_,7,'d',.8,1.4,.8,.9) for x in(-1.3,1.3)]+[Puffs((-.1+.05*i,-2.6-.42*i,.08),H_+.45+.11*i,3,'d',.34,.9,.22,.5) for i in range(6)]+[Puffs((.4,-3.1,.0),BO,7,'d',.42,1.8,.4,.6)]
    def tick(t):
        BG(t); A_=t<CU; y,pi,u=(0,0,0) if A_ else run_in(t,H_); C.at((0,y,0),0,pi,-y); tr(t); T(t,H_) ; [q.at(t) for q in PF]; q=C.P(.36,.10,0); K.at(t,'sack0' if t<H_ else 'sack1',(q.x,q.y,q.z+SEAT-.2)); k=sm(sg(t,.1,CL)); sl=sg(t,H_,H_+.34); S_.chest(k if A_ else 1.,d=.05*math.exp(-u*5)*(t>H_),dz=.10*sm(sl)+.05*math.sin(u*30)*math.exp(-u*4)*(t>H_+.3)); S_.nob(); W_a.at(t,('v_pull0' if k<.45 else 'v_pull1') if t<CL+.15 else 'v_done',(.10*k,0,0) if A_ else OFF,.05*k,0,.03,13)
        if A_: sit(E_,C,t,'e_look' if t<CL else 'e_calm2',(0,0,.04*math.exp(-max(0,t-CL)*7)*math.sin((t-CL)*24)*(t>CL)))
        elif t<H_: sit(E_,C,t,fl(t,['e_ride0','e_ride1'],10))
        elif u<.40: sit(E_,C,t,'e_slip0' if u<.16 else 'e_slip1',(0,-.10*sl,-1.15*sl**1.6),.06*math.sin(u*30))
        else: v=u-.40; k=E3(v/1.25); E_.at(t,fl(v,['e_skate0','e_skate1','e_skate2','e_skate1'],9),(mix(-.30,-.10,k)+.06*math.sin(v*6),mix(-2.2,-4.35,k),.02+.05*abs(math.sin(v*16))*math.exp(-v*2)),.16*math.sin(v*9)*math.exp(-v*.8),0,.05,18)
        w=t-BO; SP=-6.28*sm(min(1,max(0,w)/.68)); CZ_=.80*.92; G_.at(t,OFF and ('g_stand0' if t<H_ else 'g_eek' if w<0 else 'g_flip0' if w<.35 else 'g_flip1' if w<.7 else 'g_eek'),(OFF if A_ else (0,0,0) if w<0 else (-CZ_*math.sin(SP),0,CZ_*(1-math.cos(SP))+max(0,3.6*w-5.3*w*w))),SP,.05*(H_<t<BO),.03,12)
        if A_: aim(V((-.62+.06*t,-3.7+.2*t,1.78)),(-.58,0,1.16)); FOC[0]=(-.4,0,1.2)
        else: k=sm(sg(t,H_+.05,BO)); aim(V((.24,mix(-7.0,-7.4,k),mix(1.75,1.3,k)))+shake(t,[(H_,.24),(BO,.12)]),(mix(.14,.24,k),mix(0,-3.9,k),mix(1.12,.80,k))); FOC[0]=(0,mix(0,-4.1,k),1)
    return tick
def s_belly():
    X_,CL,H_,GA=CUE; look((-.36,-3.,1.6),(-.36,0,1.1),42,(-.36,0,1.),4.); BG=desert(tent=(2.6,8.,0),seed=13); C=Car(); S_=Straps(C); K=Act(['sack0','sack1'],(0,0,0),.9); E_=Act(['e_wait','e_calm0','e_belly0','e_belly1','e_belly2','e_pop','e_sick'],(0,0,0),EK); SW=Flat('sandwich',.42); G_=Act(['g_stand0','g_stand1','g_bread0','g_bread1'],(2.7,-1.4,0),1.); PO=H_+.34; PF=[Puffs((x,-1.9,.0),H_,7,'d',.8,1.4,.8,.9) for x in(-1.3,1.3)]+[Puffs((2.7,-1.6,1.2),GA+.16,6,'g',.35,1.2,.7,.5)]; T=tyres([(-.98,-2.62,2),(.98,-2.62,2)]); CR=[(Flat('sandwich',.05),R.uniform(-1,1),R.uniform(.3,1)) for _ in range(8)]
    def tick(t):
        BG(t); y,pi,u=run_in(t,H_,9.); C.at((0,y,0),0,pi,-y); T(t,H_); [q.at(t) for q in PF]; q=C.P(.36,.10,0); K.at(t,'sack0' if t<H_ else 'sack1',(q.x,q.y,q.z+SEAT-.2)); k=.9*sm(sg(t,.08,max(.7,X_))); on=t>CL-.03; hit=math.exp(-max(0,u-.1)*2.5)*min(1,u*8) if u else 0; b=S_.belly(1. if on else k,d=.03+.10*hit)
        S_.buckle(b if on else S_.L((mix(-.02,-.36,k),-.12,mix(.88,1.04,k)))[0],1.55+.5*math.exp(-max(0,t-CL)*8)*on+.25*hit); pop=t-PO
        sit(E_,C,t,('e_calm0' if t<.3 else 'e_wait') if t<H_ else 'e_belly0' if u<.08 else 'e_belly1' if u<.2 else 'e_belly2' if pop<0 else 'e_pop' if pop<.10 else 'e_belly2' if pop<.35 else 'e_sick',(.012*math.sin(t*40)*(H_<t<PO),-.06*hit,0),.05*math.sin(u*20)*math.exp(-u*4),sq=.02+.05*hit,rate=20 if u else 7)
        g0=V((-.36,-.1,1.24)); l=t-GA; face=V((2.7,-1.52,1.17))
        if pop<0: SW.at(OFF)
        elif t<GA: SW.at(g0+V((1.5*pop,-3.0*pop,1.6*pop-2.2*pop*pop)),pop*9,.6+1.0*min(1,pop*3))
        else: k=min(1,l/.16); SW.at(OFF if k>=1 else V((mix(1.5,2.7,k),mix(-2.4,-1.52,k),mix(1.5,1.17,k))),l*20,1.5)
        for i,(o,x,s_) in enumerate(CR): v=l-.16; o.at(OFF if v<0 else face+V((x*1.3*v,-.1-.4*v,s_*2.6*v-4.9*v*v)),v*12*x)
        v=l-.16; G_.at(t,fl(t,['g_stand0','g_stand0','g_stand1'],4) if v<0 else 'g_bread0' if v<.6 else 'g_bread1',(0,0,0),-.16*math.exp(-max(0,v)*4)*math.cos(v*14)*(v>=0),0,.03+.05*math.exp(-max(0,v)*5)*(v>=0),12)
        if t<GA: k=sm(sg(t,.1,CL+.2)); k2=sm(sg(t,H_,PO+.1)); aim(V((-.36+.10*math.sin(t*.9),y+mix(mix(-2.85,-3.0,k),-3.35,k2),mix(1.45,1.62,k)))+shake(t,[(H_,.10),(PO,.05)]),(-.36+.12*k2,y*1.,mix(1.12,1.18,k)) if u==0 else (-.24,0,1.16)); FOC[0]=(-.36,y,1.)
        else: FOC[0]=(2.7,-1.4,1.2); aim(V((2.45+.10*l,-4.95+.2*l,1.35))+shake(t,[(GA+.16,.08)]),(2.62,-1.4,1.02))
    return tick
def s_hip():
    M_,K_=CUE; look((-.1,-3.4,1.75),(-.1,0,1.1),42,(-.2,0,1.),4.); BG=desert(tent=(2.6,7.,0),seed=15); C=Car(); C.at(); S_=Straps(C); E_=Act(['e_brow','e_wait','e_calm0','e_click0','e_click1','e_cheer0','e_cheer1'],(0,0,0),EK); W_a=Act(['v_wr0','v_wr1','v_wr2'],(.50,.12,.16),.95); ON=min(K_-.05,M_+.95); CK=[K_+.05,K_+.42,K_+.79]; PF=[Puffs((-.02,-.16,.78),q,4,'g',.15,.9,.15,.35) for q in CK]; r0=lambda t:sum(.2*sm(sg(t,M_+i*(ON-M_)/5,M_+(i+.55)*(ON-M_)/5)) for i in range(5))
    def tick(t):
        BG(t); r=r0(t); [q.at(t) for q in PF]; ck=next((q for q in CK if 0<=t-q<.2),None); op=max([math.sin(sg(t,q-.2,q)*3.14) for q in CK[1:]]); b=S_.belly(1.,.02,r) if op<=0 or t<CK[0] else S_.belly(1-.10*op,.02+.03*op,1.); S_.buckle(b+V((.05*op,0,.05*op)),mix(1.5,1.15,r)+.35*math.exp(-min([abs(t-q) if t>=q else 9 for q in CK])*12),1. if ck else 0)
        sit(E_,C,t,('e_wait' if t<M_ else 'e_brow') if t<K_-.1 else ('e_click1' if ck else 'e_click0') if t<CK[2]+.22 else fl(t,['e_cheer0','e_cheer1'],7),(0,0,.05*(ck is not None)),0,sq=.02+.03*(ck is not None)); w=(t-M_)*5/(ON-M_)
        W_a.at(t,('v_wr1' if (w%1)<.55 and M_<t<ON else 'v_wr0') if t<ON+.1 else 'v_wr2',(0,0,.06*abs(math.sin(t*10))*(t>ON+.1)),.05*math.sin(w*6.28)*(M_<t<ON),0,.025,9)
        k=sm(sg(t,0,ON)); aim(V((mix(-.45,.02,k),mix(-3.7,-3.35,k),mix(2.35,1.62,k)))+shake(t,[(q,.02) for q in CK]),(mix(-.12,-.05,k),0,mix(1.18,1.08,k))); FOC[0]=(-.3,0,1.)
    return tick
def s_holds(): # the same stop as the first shot. This time only the cap leaves
    H_,VV,ST=CUE; p,to,f=WIDE; look(p,to,f,(-.3,0,1),5.); BG=desert(); C=Car(); S_=Straps(C); K=Act(['sack0','sack1'],(0,0,0),.9); E_=Act(['e_ride0','e_ride1','e_jerk','e_tea0','e_tea1'],(0,0,0),EK); cap=Flat('cap',.63); G_=Act(['g_stand0','g_stand1','g_nose0','g_nose1'],(.86,-2.8,0),.80); T=tyres([(-.95,-2.62,3),(1.6,-2.3,3)]); tr=trail(H_,10.5); PF=[Puffs((x,-1.9,.0),H_,8,'d',.85,1.5,.8,.9) for x in(-1.35,1.35)]; GH=H_+.5
    def tick(t):
        BG(t); y,pi,u=run_in(t,H_); C.at((0,y,0),0,pi,-y); tr(t); T(t,H_); [q.at(t) for q in PF]; q=C.P(.36,.10,0); K.at(t,'sack0' if t<H_ else 'sack1',(q.x,q.y,q.z+SEAT-.2),0,0,.03,9); jk=.16*math.sin(min(u*9,3.14))*math.exp(-u*1.5) if u else 0; S_.lap(d=jk); S_.diag(d=jk); S_.buckle(C.P(-.02,-.01,.90),1.15); S_.vee(sm(sg(t,VV,VV+.6)),jk) if t>VV else 0
        sit(E_,C,t,fl(t,['e_ride0','e_ride1'],10) if t<H_ else 'e_jerk' if u<.42 else 'e_tea0' if t<ST-.1 else fl(t-ST,['e_tea1','e_tea0'],2.4),(0,-jk,0),.05*math.sin(u*16)*math.exp(-u*4),sq=.015+.05*math.exp(-u*5)*(u>0)); e0=C.P(-.36,.02,EZ+CAPZ); g=V((.86,-2.9,1.02)); k=sg(t,H_+.03,GH); cap.at(e0 if t<H_+.03 and t>=H_ else OFF if t<H_ or t>=GH else V((mix(e0.x,g.x,k),mix(e0.y,g.y,k),mix(e0.z,g.z,k)+1.2*k*(1-k))),k*12.5)
        G_.at(t,fl(t,['g_stand0','g_stand1'],3) if t<GH else 'g_nose0' if t<GH+.4 else 'g_nose1',(0,0,0),.22*math.exp(-max(0,t-GH)*4)*math.cos((t-GH)*12)*(t>GH),0,.03,9); k=sm(sg(t,GH+.12,GH+.85)); aim(V((mix(.32,-.40+.13*(t-GH),k),mix(-6.7,-3.65+.12*(t-GH),k),mix(1.75,1.80,k)))+shake(t,[(H_,.28),(GH,.05)])+V((.03*math.sin(t*2),.05*t,0)),(mix(.20,-.30,k),mix(-1.,0,k),mix(1.10,1.18,k)),.01*math.sin(t*3)); FOC[0]=(-.36,mix(-1.5,0,k),1.)
    return tick
def s_free():
    GO,FR=CUE; look((0,-6.4,1.7),(0,0,1.35),46,(0,0,1.2),6.); BG=desert(tent=(-1.9,3.4,.12),seed=17); CS=[Car(c,scale=.78) for c in('#2f7f8f','#e2a72a','#4c8a3c')]; DR=[Act([f'f{i}_{q}' for q in range(3)],(0,0,0),.80) for i in(1,4,6)]; W_a=Act(['v_give0','v_give1','v_cheer0','v_cheer1','v_done','v_talk2'],(-.62,.0,0),1.); G_=Act(['g_sale0','g_sale1','g_eek','g_free0','g_free1'],(.66,-.55,0),1.); FS=Flat('t_free',.40); SA=Flat('t_sale',.62); PF=[Puffs((-1.3,-.2,.3+.5*i),GO+.05*i,6,'d',.8,2.4,.6,.9) for i in range(3)]
    e=bpy.data.objects.new('board',None); COL.objects.link(e); e.location=(-1.18,.55,0); e.rotation_euler=(0,0,.1); box((1.15,.06,1.3),OLD,(0,0,1.35),parent=e); [box((.09,.09,2.1),OAK,(q*.6,.02,1.0),parent=e) for q in(-1,1)]; PN=Flat('plan',.95); PP=[(Flat('plan',.42),R.uniform(-1,1),R.uniform(-1,1),R.random()*6,R.uniform(0,.9)) for _ in range(26)]; PARK=[(.0,4.6,.12),(1.85,4.2,-.22),(.75,8.2,-.1)]; HP=[Flat('plan',.34) for _ in range(3)]
    def tick(t):
        BG(t); [q.at(t) for q in PF]; u=t-GO; gust=sm(sg(t,GO-.1,GO+.4))
        for i,(c,(x,y,rz)) in enumerate(zip(CS,PARK)): k=E3(sg(t,.0+.35*i,1.5+.35*i)); c.at((x+(1-k)*(1.5 if i else -1.),y+(1-k)*12,.015*abs(math.sin(t*17+i))),rz,.03*math.sin(t*11+i)*(1-k),-(1-k)*12); q=c.P(.0,.1,0); hop=.16*abs(math.sin(t*9+i*2))*(u>.6+.25*i); got=u>.6+.25*i; D_=(q.x,q.y,q.z+.24+hop); DR[i].at(t,f'f{(1,4,6)[i]}_0' if not got else fl(t+i*.2,[f'f{(1,4,6)[i]}_1',f'f{(1,4,6)[i]}_2'],5),D_,0,0,.03,9); HP[i].at(V(D_)+V((.36 if int((t+i*.2)*5)%2==0 else .42,-.05,1.32-.10*(int((t+i*.2)*5)%2))) if got else OFF,.2*math.sin(t*8+i))
        kp=sm(sg(t,.18,.48)); PN.at((mix(-.15,-1.18,kp),mix(-.15,.46,kp),mix(1.75,1.38,kp)+.25*math.sin(kp*3.14)),mix(.5,0,kp)+.02*math.sin(t*5)+.05*gust*math.sin(t*23)+.10*math.exp(-max(0,t-.48)*6)*math.sin((t-.48)*28)*(t>.48),1.); W_a.at(t,'v_talk2' if t<.6 else fl(t,['v_give0','v_give1','v_done','v_give0','v_give1'],2.6) if t<GO else fl(t,['v_cheer0','v_cheer1'],6),(0,0,0),.03*math.sin(t*4),.03+.10*(u>0),.03,9)
        for i,(o,a,b,q,d) in enumerate(PP):
            v=u-d*.9
            if v<0: o.at(OFF); continue
            k=1-math.exp(-v*1.3); o.at((-1.1+(2.6+1.6*a)*k+.25*math.sin(v*3+q),.1+(1.6+2.6*b)*k,1.4+(1.5+.9*b)*k+.3*math.sin(v*4+q)-.18*v*v),.6*math.sin(v*5+q),1.,.7*math.sin(v*4+q),rx=.5*math.sin(v*6+q))
        sale=t<GO+.45; G_.at(t,fl(t,['g_sale0','g_sale1'],3.5) if sale else 'g_eek' if t<FR else 'g_free0' if t<FR+.45 else 'g_free1',(0,0,0),.10*math.sin(t*6)*(not sale)*math.exp(-max(0,u-.4)*1.5),.03,.03,8); v=max(0,t-GO-.45); SA.at(OFF if sale else (.66+2.4*v,-.62,.85+2.2*v),v*7); k=sg(t,GO+.55,FR); h=V((.66,-.62,1.63)); FS.at(OFF if k<=0 or k>=1 else V((mix(-1.2,h.x,k),-.7,mix(1.6,h.z,k)+1.6*k*(1-k))),k*6.28-.1,1+.6*math.sin(k*3.14))
        k=sm(sg(t,.0,DUR)); aim(V((mix(-.12,.10,k),mix(-5.9,-6.5,k),mix(1.55,2.75,k)))+shake(t,[(.48,.05),(FR,.05)]),(mix(-.12,.10,k),0,mix(1.22,1.45,k)))
    return tick
def grubb_car(): return Car('#4a2560')
GZ=SEAT-250*PX*.92+.02
def s_take():
    CL,FA=CUE; look((.3,-3.8,1.95),(.3,0,1.28),44,(.3,0,1.3),4.); BG=desert(tent=(-1.9,5.,0),seed=19); C=grubb_car(); C.at(); S_=Straps(C,1); G_=Act(['g_spy0','g_spy1','g_ask0','g_ask1','g_found','g_grin'],(0,0,0),.92); BE=Flat('beard',.92); W_a=Act(['v_talk0','v_done','v_cheer0','v_cheer1'],(-.62,2.6,0),1.05); PF=[Puffs((.02,-.14,.94),CL,5,'g',.28,.5,.4,.4)]
    def tick(t):
        BG(t); [q.at(t) for q in PF]; k=sm(sg(t,.75,CL)); S_.lap(k); S_.diag(k); S_.buckle(C.P(.02,-.01,.90) if t>CL-.02 else OFF,1.15+.4*math.exp(-max(0,t-CL)*9)); q=C.P(.36,.06,0); j=.05*math.exp(-max(0,t-CL)*7)*math.sin((t-CL)*24)*(t>CL); G_.at(t,('g_spy0' if t<.27 else 'g_spy1') if t<.55 else fl(t,['g_ask0','g_ask1'],7) if t<CL-.15 else 'g_spy0' if t<FA else 'g_found' if t<FA+.38 else 'g_grin',(q.x,q.y,q.z+GZ+j),(-.10 if t<.27 else .10) if t<.55 else .03*math.sin(t*8),0,.025,8)
        v=t-FA; z0=q.z+GZ+628*PX*.92; BE.at(OFF if v<0 else (q.x+.05*math.sin(v*9),-.12-.55*min(v,.5),max(.98,z0-3.2*v*v+.35*v) if v<.9 else .98),.5*math.sin(v*6)); W_a.at(t,'v_talk0' if t<CL-.2 else 'v_done' if t<FA+.3 else fl(t,['v_cheer0','v_cheer1'],6),(0,0,0),.04*math.sin(t*5),0,.03,8); aim(V((mix(.10,.30,t/DUR),-3.95+.15*t,1.95)),(.18,0,1.30))
    return tick
def s_pants(): # the belt holds him. It does not hold his trousers
    H_=CUE[0]; look((.1,-6.,1.75),(.1,0,1.2),46,(.2,0,1.2),5.); BG=desert(tent=(2.8,7.5,0),seed=21); C=grubb_car(); S_=Straps(C,1); G_=Act(['g_ride0','g_ride1','g_jerk','g_bare0','g_bare1'],(0,0,0),.92); TR=Flat(['trous0','trous1'],.92,760); T=tyres([(-.95,-2.62,3),(.95,-2.62,3)]); tr=trail(H_,8.); PF=[Puffs((x,-1.9,.0),H_,8,'d',.85,1.5,.8,.9) for x in(-1.35,1.35)]; LN=H_+.75; W_a=Act(['v_talk0','v_shock','v_cheer0','v_cheer1'],(-1.02,.9,0),.95)
    def tick(t):
        BG(t); y,pi,u=run_in(t,H_,8.); C.at((0,y,0),0,pi,-y); tr(t); T(t,H_); [q.at(t) for q in PF]; jk=.18*math.sin(min(u*9,3.14))*math.exp(-u*1.5) if u else 0; up=.60*sm(sg(t,H_+.05,H_+.3)); S_.lap(d=jk+.02,dz=up*.16); S_.diag(d=jk+.02,dz=up*.45); S_.buckle(C.P(.02,-.01,.90),1.15); q=C.P(.36,.06,0); G_.at(t,fl(t,['g_ride0','g_ride1'],8) if t<H_ else 'g_jerk' if u<.55 else 'g_bare0' if u<1.25 else fl(t,['g_bare1','g_bare0'],3),(q.x,q.y-jk,q.z+GZ+up),.06*math.sin(u*14)*math.exp(-u*3),0,.025+.04*math.exp(-u*4)*(u>0),12)
        s0=V((q.x,q.y-.3,1.1)); e_=V((.08,-3.6,1.45)); k=sg(t,H_+.04,LN); v=max(0,t-LN); TR.at(OFF if k<=0 else V((mix(s0.x,e_.x,k),mix(s0.y,e_.y,k),mix(s0.z,e_.z,k)+.9*k*(1-k)-1.25*v*v-.12*v)),.5*math.sin(k*8)+.10*math.sin(v*9),1.+.12*math.sin(t*20)*math.exp(-v*5),name=fl(t,['trous0','trous1'],11 if v<.3 else 5)); W_a.at(t,OFF and ('v_talk0' if t<H_ else 'v_shock' if u<1.2 else fl(t,['v_cheer0','v_cheer1'],6)),(0,0,0) if t>H_-.1 else (0,0,0),.03*math.sin(t*6),0,.03,9)
        k=sm(sg(t,LN+.25,LN+.9)); aim(V((mix(.0,.12,k),mix(-5.9,-4.7,k),mix(1.75,1.9,k)))+shake(t,[(H_,.26),(LN,.08)]),(mix(-.10,.14,k),0,mix(1.2,1.42,k))); FOC[0]=(.3,mix(-1.,0,k),1.2)
    return tick
def s_again(): # click, and the car runs straight back into the first frame
    CK,CU=CUE; p,to,f=WIDE; look((-.2,-2.7,1.6),(-.2,0,1.05),42,(-.3,0,1),5.); BG=desert(); C=Car(); S_=Straps(C); K=Act(['sack0'],(0,0,0),.9); E_=Act(['e_click0','e_click1','e_ride0','e_ride1','e_proud'],(0,0,0),EK); T=tyres([(-.95,-2.62,3),(.95,-2.62,3),(-.52,-2.75,1),(.52,-2.75,1)]); PF=Puffs((-.02,-.14,.94),CK+.0,5,'g',.28,.5,.4,.4); H0=next(s for s in TL if s['id']=='hook')['cue'][0]; Y0=10.5*H0; tr=trail(DUR+H0,10.5,16)
    def tick(t):
        BG(t); A_=t<CU; T(t,99); y=0 if A_ else Y0+10.5*(DUR-1/30-t); C.at((0,y,0),0,0 if A_ else .012*math.sin(t*40),-y); q=C.P(.36,.10,0); K.at(t,None,(q.x,q.y,q.z+SEAT-.2),0,0,.03,9); PF.at(t); tr(t); op=1-sm(sg(t,CK-.14,CK)); S_.lap(1-.12*op,dz=.01*math.sin(t*45)*math.exp(-max(0,t-CK)*7)); S_.diag(1-.12*op); S_.buckle(C.P(-.02+.10*op,-.01,.90+.08*op),1.15+.4*math.exp(-max(0,t-CK)*9)*(t>CK),1. if 0<t-CK<.15 else 0)
        sit(E_,C,t,('e_click0' if t<CK else 'e_click1' if t<CK+.4 else 'e_proud') if A_ else fl(t,['e_ride0','e_ride1'],10),(0,0,.04*math.exp(-max(0,t-CK)*7)*math.sin((t-CK)*24)*(t>CK)))
        if A_: aim(V((-.28+.08*t,-3.05+.25*t,1.62)),(-.26,0,1.10)); FOC[0]=(-.3,0,1)
        else: k=sm(sg(t,CU,DUR-.12)); CAM.angle=math.radians(36); aim(V((p[0],mix(y-4.6,p[1],k),p[2])),(to[0],mix(y,to[1],k),to[2]),.012*math.sin((t-DUR)*3)); FOC[0]=(-.3,y,1)
    return tick
def focused(make): # the focus is set last, from this frame's own point, so any frame can be rendered on its own
    tick=make()
    def f(t): tick(t); CAM.dof.focus_distance=max(1.,(V(FOC[0] or AT[0])-cam.location).length)
    return f
globals()['s_'+ONE]=(lambda m:lambda:focused(m))(globals()['s_'+ONE])
run()
