import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../kit/kit.py')).read())
"""Napoleon at Laffrey. The road runs along y. The regiment stands at y=0 facing -y; Napoleon comes from -y."""
PI=math.pi; AS=1.12; PXM=.00175*AS # size of the people, metres per drawing unit
def land(x,y):
    r=np.abs(x-.9*np.sin(y*.05)); n=fbm(x*.35,y*.35,1); rut=np.exp(-((r-1.05)/.2)**2)*.1; z=-rut+(fbm(x*2.1,y*2.1,5,4)-.5)*.13+ss(r+.8*(n-.5),3.1,5.)*.5+(n-.5)*.5*ss(r,4,8)+ss(r,8,60)*(30*fbm(x*.022+3,y*.022,2,5)+9)
    return z+ss(y,55,175)*(16+78*(1-np.abs(2*fbm(x*.016+1.7,y*.012+5,8,6)-1))**2.2)*(.35+.65*ss(np.abs(x-6),4,46))
def terrain(name='terrain'):
    m=N(name); p,nn,g=sep(m); a=flat(m,'leafy_grass',.36); b=flat(m,'brown_mud_03',.42); r=flat(m,'rock_face_03',.05); s=flat(m,'rocky_terrain_02',.16); n=m.noise(g.outputs['Position'],.55,8,.65); n2=m.noise(g.outputs['Position'],.09,7,.62)
    ax=m.math('ABSOLUTE',m.math('SUBTRACT',p[0],m.math('MULTIPLY',m.math('SINE',m.math('MULTIPLY',p[1],.05),0.),.9)),0.); road=m.math('SUBTRACT',1.,rng01(m,m.math('ADD',ax,m.math('MULTIPLY',n,1.5)),3.2,4.5))
    gc=m.mixc(mask(m,n2,.38,.62),m.mixc(.9,a['diff'],hexc('#9aa35a'),'MULTIPLY'),m.mixc(.9,a['diff'],hexc('#6f8a45'),'MULTIPLY')); steep=m.math('SUBTRACT',1.,rng01(m,m.math('ADD',nn[2],m.math('MULTIPLY',n,.16)),.78,.95)); c=m.mixc(steep,gc,s['diff'])
    far=rng01(m,p[2],9.,20.); c=m.mixc(far,c,m.mixc(.6,r['diff'],hexc('#8c93a2'),'MULTIPLY'))
    sn=m.math('MULTIPLY',rng01(m,m.math('ADD',p[2],m.math('MULTIPLY',n2,26.)),24.,36.),rng01(m,m.math('ADD',nn[2],m.math('MULTIPLY',n,.35)),.62,.86)); near=m.math('MULTIPLY',mask(m,m.noise(g.outputs['Position'],.33,7,.62),.6,.66),m.math('SUBTRACT',1.,road)); snow=m.math('MAXIMUM',sn,near); c=m.mixc(snow,c,hexc('#e9f0fa'))
    pud=m.math('MULTIPLY',m.math('SUBTRACT',1.,rng01(m,p[2],-.085,-.035)),road); mud=m.mixc(.8,b['diff'],hexc('#9a7a5c'),'MULTIPLY'); mud=m.mixc(m.math('MULTIPLY',pud,.8),mud,hexc('#3a2c20'),'MULTIPLY'); c=m.mixc(road,c,mud); m.l(c,m.b.inputs['Base Color'])
    ro=m.mixc(road,a['rough'],(.42,.42,.42,1)); ro=m.mixc(pud,ro,(.05,.05,.05,1)); m.l(ro,m.b.inputs['Roughness']); h=m.mixc(road,m.mixc(steep,a['disp'],s['disp']),b['disp']); m.bump(m.mixc(pud,h,(.5,.5,.5,1)),1.,.09); return m.m
def cp(o,loc,rot=None): c=o.copy(); COL.objects.link(c); c.location=loc; c.rotation_euler=rot or (0,0,0); return c
def pass_(grass=1500,g0=-12,g1=26,trees=150,ex=.3):
    global EXP; EXP=ex; sky('overcast_soil_puresky',.5,2.2,((-.72,-.42,.36),6.2,'#ffc07a',.012)); f=lambda a,b,n:np.linspace(a,b,n); xs=np.concatenate([f(-110,-10,110)[:-1],f(-10,10,300),f(10,110,110)[1:]]); ys=np.concatenate([f(-22,16,420)[:-1],f(16,55,110)[:-1],f(55,230,210)]); X,Y=np.meshgrid(xs,ys); grid(X,Y,land(X,Y),terrain(),'land')
    hz=mistmat('#b9c9dc',.34,.5); [card((x,y,z),w,h,hz) for x,y,z,w,h in[(-20,48,7,110,18),(22,78,13,150,28),(0,112,18,230,44)]]
    rr=random.Random(8); P=[patch(i,h0=.13+.05*i) for i in range(5)]
    for p in P: p.location=(0,0,-80)
    for n in range(grass):
        y=rr.uniform(g0,g1); x=rr.choice((-1,1))*(3.7+rr.random()**1.7*12)+.9*math.sin(y*.05); o=cp(P[min(4,int(rr.random()**1.5*5))],(x,y,H(x,y)-.02),(0,0,rr.random()*6.28)); o.scale=(rr.uniform(.9,1.5),)*3
        if n%5==0: put('grass_medium_01',(x+.3,y,H(x+.3,y)-.02),rr.uniform(1.4,2.6),rr=rr,k=rr.randrange(6))
        if n%18==0: put('shrub_02',(x*1.2,y,H(x*1.2,y)-.05),rr.uniform(.8,1.6),rr=rr)
        if n%8==0: x=rr.choice((-1,1))*rr.uniform(3.3,9); put('rock_moss_set_02',(x,y,H(x,y)-.1),rr.uniform(.4,1.3),rr=rr)
        if n%5==0: x=rr.uniform(-3,3); put('rock_07',(x,y,H(x,y)-.02),rr.uniform(.2,.7),rr=rr)
    n=0
    while n<trees:
        y=rr.uniform(8,110); x=rr.choice((-1,1))*rr.uniform(9,60); k=rr.randrange(3); put('fir_sapling_medium',(x,y,H(x,y)-.2),rr.uniform(1.,2.),rr=rr,k=k); n+=1
# ---- a musket: muzzle at local -y, the hands hold it at the origin
WAL=wood('walnut','#3a1c0f','#7a4322','#b0713c',.32,.35); BAR=metal('barrel','#b9c0c8',.2,1.,.04,.04); BRS=metal('brs','#e0a53a',.22,1.,.0,.05); HOLE=N('hole'); HOLE.b.inputs['Base Color'].default_value=(.002,.002,.002,1); HOLE=HOLE.m
class Musket:
    def __init__(s,L=1.62):
        s.e=e=bpy.data.objects.new('mk',None); COL.objects.link(e); r=.034; rx=(PI/2,0,0)
        lathe([(r*.55,0),(r,0),(r*1.02,.02),(r,.05),(r*1.12,L),(0,L)],BAR,(0,-L+.12,.02),(-PI/2,0,0),28,e); lathe([(0,.012),(r*.56,.012)],HOLE,(0,-L+.12,.02),(-PI/2,0,0),24,e)
        beam((0,-L+.34,-.022),(0,.12,-.03),.062,.07,WAL,.02,e); beam((0,.08,-.035),(0,.5,-.13),.06,.13,WAL,.03,e)
        for y in(-L+.42,-L+.72,-L*.35): lathe([(r*1.45,-.022),(r*1.7,-.022),(r*1.7,.022),(r*1.45,.022)],BRS,(0,y,.0),(-PI/2,0,0),24,e)
        box((.02,.16,.06),BRS,(.042,.02,-.01),parent=e); beam((.05,.03,.03),(.05,.07,.1),.022,.03,BAR,parent=e)
        b=bpy.data.meshes.new('bay'); q=.013; b.from_pydata([(-q,0,0),(q,0,0),(0,0,.03),(0,-.42,.012)],[],[(0,1,2),(0,3,1),(1,3,2),(2,3,0)]); o=obj('bay',b,BAR); o.parent=e; o.location=(.052,-L+.2,.02); lathe([(r*1.1,-.05),(r*1.35,-.05),(r*1.35,.05),(r*1.1,.05)],BAR,(0,-L+.2,.02),(-PI/2,0,0),20,e)
    def aim(s,p,to,kick=0.,rise=0.): d=(V(to)-V(p)).normalized(); s.e.location=V(p)-d*kick; s.e.rotation_euler=(math.asin(-d.z)-rise,0,math.atan2(d.x,-d.y))
class Rank: # the regiment: men and muskets, each a beat apart
    def __init__(s,spots):
        s.m=[]
        for j,(x,y,i) in enumerate(spots): a=Act([f's{i}_{q}' for q in('aim','aim2','up','cheer','shout')],(x,y,H(x,y)),AS); s.m.append((a,Musket(),x,y,H(x,y),R.uniform(0,.13),i))
    def at(s,t,pose,to,up=1.,trem=.004): # up 0..1: muskets from the hip to the shoulder
        for n,(a,k,x,y,z,d,i) in enumerate(s.m):
            u=up(t-d) if callable(up) else up; a.at(t,f's{i}_'+(pose if u>.5 else 'up'),sq=.012); h=(mix(.80,1.09,u)*[.98,1.02,.95,1.04,.9][i])*AS/1.12; w=trem*math.sin(t*(17+n)+n*2.); k.aim((x+.07,y-.1,z+h+w),(to[0]*.55+x*.45,to[1],to[2]+w*3),0,mix(1.1,0,u))
SPOTS=[(-2.95,.35,3),(-2.25,0,1),(-1.5,.05,0),(-.76,-.02,3),(0,0,1),(.74,.04,2),(1.48,-.03,0),(2.22,.02,3),(2.95,.3,4)]+[(x+.37,1.15+.1*(k%2),(k*2+1)%5) for k,x in enumerate([-3.3,-2.6,-1.85,-1.12,-.37,.37,1.1,1.85,2.6])]
def s_wall(): # a wall of guns, and one man walks at it
    pass_(); K=Rank(SPOTS); n=Act([f'n_back{i}' for i in range(6)],(0,-4.6,H(0,-4.6)),AS); t1=CUE[0]
    def tick(t):
        K.at(t,'aim',(.3,-4.2,1.24),lambda u:E3((u-.02)/.16)); k=sm(sg(t,t1-.45,t1+.35)); w=max(0,t-t1+.3)
        n.at(t,fl(t,[f'n_back{i}' for i in range(6)],9),(0,-2.6*(1-k)+w*.62,0) if k>0 else OFF,hop=.05,sq=.01); look(V((mix(.37,.62,k),mix(-2.62,-8.9,k)+w*.45-t*.06*(1-k),mix(1.2,1.72,k)))+shake(t,[(.16,.06)]),(mix(.2,.1,k),0,mix(1.24,1.42,k)),mix(64,38,k),(0,mix(-1.35,-2.4,k),1.2),mix(4.5,4,k))
    return tick
def s_coat(): # he tears his coat open in front of the muzzles
    pass_(g0=-22,g1=14,trees=170); y0=-1.; n=Act(['n_grip','n_open0','n_open1','n_open2'],(0,y0,H(0,y0)),AS); t1=CUE[0]; M=[Musket(1.5) for _ in range(5)]; Q=[(-.86,.98),(-.5,.3),(.52,.26),(.9,.86),(.84,1.62)]
    def tick(t):
        k=E3((t-t1)/.14); n.at(t,'n_grip' if t<t1 else fl(t,['n_open0','n_open1'],7),(0,0,0),hop=0,sq=.02+.05*math.exp(-abs(t-t1)*8)); c=V((0,-5.5+.12*t,1.0))
        for i,(m,(x,z)) in enumerate(zip(M,Q)): m.e.location=(x*1.02,y0-2.05-.12*(i%2),z+.35+.006*math.sin(t*(15+i))); d=V((0,y0,1.15))-m.e.location; m.e.rotation_euler=(math.atan2(d.z,d.y),0,PI-math.atan2(d.x,d.y))
        look(c+shake(t,[(t1,.05)]),(0,y0,1.06),38-3*sm(sg(t,t1-.05,t1+.25)),(0,y0,1.1),2.6)
    return tick
run()
