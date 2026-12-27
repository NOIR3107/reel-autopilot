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
def pass_(grass=1500,g0=-12,g1=26,trees=150,ex=.36):
    b=next(x for x in SPM.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs; b['Base Color'].default_value=hexc('#4f331f'); b['Transmission Weight'].default_value=0; b['Emission Strength'].default_value=0; b['Roughness'].default_value=.3 # what flies up here is mud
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
        s.m=[]; s.off=lambda n,t:(0,0); s.solo={}; s.bare=set() # off: (sideways, up) for man n; solo[n](t) -> pose or None
        for j,(x,y,i) in enumerate(spots): a=Act([f's{i}_{q}' for q in('aim','aim2','up','cheer','shout')],(x,y,H(x,y)),AS); s.m.append((a,Musket(),x,y,H(x,y),R.uniform(0,.13),i))
    def at(s,t,pose,to,up=1.,trem=.004): # up 0..1: muskets from the hip to the shoulder
        for n,(a,k,x,y,z,d,i) in enumerate(s.m):
            dx,dz=s.off(n,t); x=x+dx; z=z+dz; o=s.solo[n](t) if n in s.solo else None
            if o: a.at(t,o,(dx,0,dz),hop=.12,sq=.03,rate=16); k.e.location=OFF; continue
            u=up(t-d) if callable(up) else up; a.at(t,f's{i}_'+(pose if u>.5 else 'up'),(dx,0,dz),sq=.012); h=(mix(.80,1.09,u)*[.98,1.02,.95,1.04,.9][i])*AS/1.12; w=trem*math.sin(t*(17+n)+n*2.); k.aim((x+.07,y-.1,z+h+w),(to[0]*.55+x*.45,to[1],to[2]+w*3),0,mix(1.1,0,u)); k.e.location=OFF if n in s.bare else k.e.location
SPOTS=[(-2.95,.35,3),(-2.25,0,1),(-1.5,.05,0),(-.76,-.02,3),(0,0,1),(.74,.04,2),(1.48,-.03,0),(2.22,.02,3),(2.95,.3,4)]+[(x+.37,1.15+.1*(k%2),(k*2+1)%5) for k,x in enumerate([-3.3,-2.6,-1.85,-1.12,-.37,.37,1.1,1.85,2.6])]
def s_wall(): # a wall of guns, and one man walks at it
    pass_(); K=Rank(SPOTS); n=Act([f'n_back{i}' for i in range(6)],(0,-4.6,H(0,-4.6)),AS); t1=CUE[0]; K.m=[(*q[:5],q[5]+(.72 if j>8 else 0),q[6]) for j,q in enumerate(K.m)] # the second row aims a beat later
    def tick(t):
        K.at(t,'aim',(.2,-4.2,1.22),lambda u:E3((u-.02)/.16)); k=sm(sg(t,t1-.45,t1+.35)); w=max(0,t-t1+.3)
        n.at(t,fl(t,[f'n_back{i}' for i in range(6)],9),(0,-2.6*(1-k)+w*.62,0) if k>0 else OFF,hop=.05,sq=.01); p=sm(sg(t,.55,1.95)); look(V((mix(mix(.37,.16,p),.62,k),mix(mix(-2.62,-2.3,p),-8.9,k)+w*.45-t*.03*(1-k),mix(1.2,1.72,k)))+shake(t,[(.16,.06),(.86,.03)]),(mix(mix(.2,.09,p),.1,k),0,mix(mix(1.24,1.2,p),1.42,k)),mix(mix(64,40,p),38,k),(0,mix(-1.35,-2.4,k),1.2),mix(4.5,4,k))
    return tick
def drops_at(c,t0,n=500,sp=1.6,up=3.2,size=1.): return Spray(c,n,sp,-.4,up,(.25,.2,.08),.7,size=size,once=t0)
WALK=[f'n_walk{i}' for i in range(6)]; BACK=[f'n_back{i}' for i in range(6)]
def number(txt,h,mat,depth=.16):
    c=bpy.data.curves.new('num','FONT'); c.body=txt; c.font=bpy.data.fonts.load(B+'/font.ttf',check_existing=True); c.size=h/.7; c.extrude=depth; c.bevel_depth=.025; c.bevel_resolution=4; c.align_x='CENTER'; o=bpy.data.objects.new('num',c); COL.objects.link(o); c.materials.append(mat); e=bpy.data.objects.new('nume',None); COL.objects.link(e); o.parent=e; o.rotation_euler=(PI/2,0,0); return e
def s_five(): # he walks on, and a golden five drops out of the sky beside him
    pass_(g0=-20,g1=14,trees=170); G5=number('5',1.75,metal('gold5','#ffc23a',.16,1.,.0,.03),.2); n=Act(WALK+['n_flail','n_grit','n_smug'],(0,0,0),AS); a,b=CUE; M=[Musket(1.6) for _ in range(3)]; x5=.52; p=[Puffs((x5,-1.2,H(x5,-1.2)),a,7,'b',.85,2.2,.9,.7),Puffs((x5,-1.2,H(x5,-1.2)),b+.1,6,'b',.7,1.9,.7,.6)]; drops_at((x5,-1.4,.05),a,2200,2.4,4.2,.85); drops_at((x5,-1.4,.05),b+.1,1200,2.,3.4,.8)
    def tick(t):
        y=1.6-1.15*t; J=t-a; z0=H(x5,-1.2); y=max(y,-1.3); n.p=V((-.46,y,H(-.46,y))); n.at(t,'n_flail' if 0<J<.42 else 'n_smug' if t>b else fl(t,WALK,9),(0,0,max(0,.5*math.sin(min(1,max(0,J/.42))*PI))),hop=.05,sq=.015)
        u=min(1,max(0,t/a)); q=max(0,t-b-.1); g=(7*(1-u*u) if u<1 else .16*abs(math.sin(J*8))*math.exp(-J*5))+(.42*math.sin(min(1,(t-b+.22)/.32)*PI) if b-.22<t<b+.1 else 0); G5.location=(x5,-1.2,z0-.12+g); G5.rotation_euler=(-.05,.07*math.sin(J*13)*math.exp(-max(0,J)*3)+.05,-.12); G5.scale=(1,1,1)
        for i,(m,(x,z,k)) in enumerate(zip(M,[(-1.4,1.5,-1),(1.35,2.1,1),(-1.3,.42,-1)])): m.aim((x*1.0,-3.6,z+.01*math.sin(t*(15+i))),(-.5,y,1.2+.2*z)); m.e.rotation_euler=(m.e.rotation_euler[0],0,m.e.rotation_euler[2])
        for w in p: w.at(t)
        look(V((.02,-7.2-.1*t,1.25))+shake(t,[(a,.11),(b+.1,.06)]),(.02,0,1.12),35,(-.3,min(y,-1),1.2),3.2)
    return tick
def s_coat(): # he tears his coat open in front of the muzzles
    pass_(g0=-22,g1=14,trees=170); y0=-1.; n=Act(['n_grip','n_grit','n_open0','n_open1','n_open2','n_open3'],(0,y0,H(0,y0)),AS); t1,t2,t3=CUE; t1+=.18; drops_at((0,y0-.2,.1),t1,350,1.2,2.4); M=[Musket(1.5) for _ in range(5)]; Q=[(-.86,.98),(-.5,.3),(.52,.26),(.9,.86),(.84,1.62)]
    def tick(t):
        k=E3((t-t1)/.14); talk=t2<t<t2+1.45 or t3<t<t3+.8; j=sm(sg(t,t3-.08,t3+.1)); n.at(t,'n_grip' if t<t1 else fl(t,['n_open0','n_open1'],8) if talk or t<t1+.3 else 'n_open3' if t>t3 else 'n_open2',(0,-.55*j,0),lean=.03*math.sin(t*5),hop=.05*(t>t2),sq=.02+.06*math.exp(-abs(t-t1)*8)); c=V((0,-5.5+.12*t-.25*j,1.0))
        for i,(m,(x,z)) in enumerate(zip(M,Q)): m.e.location=(x*1.02,y0-2.05-.12*(i%2),z+.35+.006*math.sin(t*(15+i))); d=V((0,y0,1.15))-m.e.location; m.e.rotation_euler=(math.atan2(d.z,d.y),0,PI-math.atan2(d.x,d.y))
        look(c+shake(t,[(t1,.06),(t3,.07)]),(0,y0,1.06+.08*j),38-3*sm(sg(t,t1-.05,t1+.25))-2.*j,(0,y0-.55*j,1.1),2.6)
    return tick
# ---- the palace
VEL=scanned('velvet','velour_velvet',.8,'#a3131f',.94,.5,world=True); GLD=metal('gild','#f0b23a',.2,1.,.05,.04); MAR=scanned('marble','marble_01',.5,'#f3ead9',.7,.2,.6,world=True)
class Crown:
    def __init__(s,k=1.):
        s.e=e=bpy.data.objects.new('crown',None); COL.objects.link(e); r=.27; lathe([(r,0),(r+.02,0),(r+.03,.03),(r+.02,.06),(r+.03,.09),(r+.01,.09),(r,.06)],GLD,(0,0,0),(0,0,0),48,e); lathe([(0,.2),(r*.6,.19),(r*.95,.1),(r*.95,.03)],VEL,(0,0,0),(0,0,0),32,e); RB=N('ruby'); RB.b.inputs['Base Color'].default_value=hexc('#c0102a'); RB.b.inputs['Roughness'].default_value=.06; RB.b.inputs['Coat Weight'].default_value=1.
        for i in range(8):
            a=i*PI/4+PI/8; c,q=math.cos(a),math.sin(a); beam((c*r,q*r,.05),(c*(r+.05),q*(r+.05),.25),.05,.03,GLD,.01,e); lathe([(0,-.04),(.03,-.027),(.04,0),(.03,.027),(0,.04)],GLD,(c*(r+.055),q*(r+.055),.28),(0,0,0),16,e); a+=PI/8; lathe([(0,-.032),(.026,-.02),(.032,0),(.026,.02),(0,.032)],RB.m,(math.cos(a)*(r+.028),math.sin(a)*(r+.028),.047),(0,0,0),14,e)
        e.scale=(k,)*3
    def at(s,p,r=(0,0,0)): s.e.location=p; s.e.rotation_euler=r
def drape(x0,x1,y,z0,z1,mat,folds=9.,amp=.13,seed=1): X,Zz=np.meshgrid(np.linspace(x0,x1,260),np.linspace(z0,z1,60)); k=(z1-Zz)/(z1-z0); return grid(X,y+amp*(.5+.5*k)*np.sin(X*folds+1.2*np.sin(X*2.3+seed)+.5*k)+.05*np.sin(X*folds*2.3),Zz,mat,'drape')
def throne(y=2.3,z=.36):
    e=bpy.data.objects.new('th',None); COL.objects.link(e); e.location=(0,y,z); box((1.5,.2,2.2),GLD,(0,.42,1.35),parent=e); box((1.2,.2,1.75),VEL,(0,.36,1.3),parent=e); box((1.5,1.,.2),GLD,(0,0,.42),parent=e); box((1.3,.95,.16),VEL,(0,-.04,.55),parent=e)
    for q in(-1,1): [box((.16,.16,.5),GLD,(q*.66,yy,.2),parent=e) for yy in(-.4,.4)]; beam((q*.7,-.5,.95),(q*.7,.4,.95),.16,.12,GLD,.04,e); beam((q*.7,-.42,.4),(q*.7,-.42,.95),.12,.12,GLD,.03,e); lathe([(0,-.13),(.09,-.09),(.13,0),(.09,.09),(0,.13)],GLD,(q*.7,.42,2.55),(0,0,0),24,e); lathe([(0,-.1),(.07,-.07),(.1,0),(.07,.07),(0,.1)],GLD,(q*.7,-.5,1.02),(0,0,0),24,e)
    lathe([(.05,-.05),(.3,-.05),(.34,0),(.3,.05),(.05,.05)],GLD,(0,.42,2.62),(PI/2,0,0),40,e); lathe([(0,-.09),(.15,-.07),(.2,0),(.15,.07),(0,.09)],VEL,(0,.36,2.62),(PI/2,0,0),30,e); return e
def hall(dark=False):
    global EXP; EXP=.55; sky('overcast_soil_puresky',.1 if dark else .32,2.2); plane(-7,7,-9,5,0,scanned('floor','herringbone_parquet',.55,'#c98f5a',.6,.4,.55,world=True),4); w=scanned('wall','clay_plaster',.4,'#d8c49a',.8,.4,world=True); box((14,.2,9),w,(0,4.6,4)); [box((.2,14,9),w,(q*3.6,-2,4)) for q in(-1,1)]
    drape(-2.1,2.1,3.95,.02,6.5,VEL)
    for q in(-1,1):
        for y in(3.2,-.2): lathe([(0,0),(.36,0),(.36,.16),(.3,.2),(.31,.27),(.24,.34),(.225,.4)]+[(.225-.02*k,.4+4.4*k) for k in np.linspace(.05,1,8)]+[(.28,4.9),(.3,5.),(.38,5.05),(.38,5.2),(0,5.2)],MAR,(q*(1.72 if y>0 else 2.15),y,0),(0,0,0),40)
        box((.5,.14,.14),GLD,(q*2.6,4.45,1.1)); lathe([(0,0),(.25,0),(.25,.08),(.18,.14),(.18,.9),(.25,.96),(.25,1.02),(0,1.02)],MAR,(q*1.28,1.15,0),(0,0,0),32); put('marble_bust_01',(q*1.28,1.15,1.02),1.1,q*-.3)
    for i,(d,h) in enumerate([(1.5,.18),(1.1,.36)]): box((3.4-.6*i,2*d,h),MAR,(0,2.6,h/2))
    X,Y=np.meshgrid(np.linspace(-.62,.62,20),np.linspace(-9,1.1,200)); grid(X,Y,.012+.004*np.sin(Y*9),VEL,'carpet'); [box((.05,10.,.02),GLD,(q*.62,-3.9,.012)) for q in(-1,1)]
    if not dark: lamp((-3.2,-4.5,5.2),(0,1.5,1),2.2,430,'#ffd9a6'); lamp((3.2,-3.5,4.2),(0,1.5,1),2.4,170,'#b9ccff'); lamp((0,3.2,5.6),(0,1.6,1),1.6,190,'#ffcf8a')
NH=1.64; KH=1.75 # how high a crown sits on Napoleon's head, on the king's
def s_crown(): # the king plucks the crown off his head
    hall(); throne(); c=Crown(); n=Act(['c_proud','c_shock','c_grit'],(-.32,-.1,0),AS); k=Act(['k_grab','k_win','k_sit2'],(0,.25,0),AS); a=CUE[0]
    def tick(t):
        x=mix(1.9,.32,E3(t/(a-.02))) if t<a else mix(.32,.72,sm(sg(t,a+.05,a+.4))); k.at(t,'k_grab' if t<a+.55 else fl(t,['k_win','k_sit2'],5),(x,0,0),hop=.09,sq=.03,rate=13); n.at(t,'c_proud' if t<a+.02 else 'c_shock',(0,0,.1*math.sin(sg(t,a,a+.3)*PI)),sq=.03+.05*math.exp(-abs(t-a)*6),rate=11)
        h=V((x-.63,.0,1.62)); hd=V((-.32,-.1,NH)); kd=V((x,.25,KH+.05*abs(math.sin(t*6.5)))); u=sm(sg(t,a+.32,a+.62)); c.at(hd if t<a else h.lerp(kd,u)+V((0,-.1*(1-u),.45*math.sin(u*PI)+.05*(1-u))),(0,.06*math.sin(t*9)+(u%1)*6.283*(t>a),0)); look(V((.2,-6.1+.3*t,1.2))+shake(t,[(a,.04)]),(.2,0,1.2),36,(0,0,1.2),2.8)
    return tick
# ---- the sea
def seamat(a,b):
    m=water(False); L=[x for x in m.node_tree.nodes if x.type=='VALTORGB' and len(x.color_ramp.elements)==2]; q=next(x for x in L if tuple(round(k,3) for k in x.color_ramp.elements[0].color)==tuple(round(k,3) for k in hexc('#101c16'))); q.color_ramp.elements[0].color=hexc(a); q.color_ramp.elements[1].color=hexc(b); return m
class Sea:
    def __init__(s,mat,k=1.,v=2.): f=np.linspace; ys=np.concatenate([f(-16,8,260)[:-1],8+f(0,1,150)**2*170]); s.U,s.Y=np.meshgrid(f(-1,1,240),ys); s.X=s.U*(9+np.maximum(0,s.Y+16)*.75); s.m,s.k,s.v=mat,k,v
    def z(s,x,y,t): Y=y+s.v*t; return s.k*(.34*np.sin(Y*.62+x*.18+t*.9)+.17*np.sin(Y*1.25-x*.5+1.3+t)+.5*(fbm(x*.45,Y*.45+t*.3,3,5)-.5)+.16*(fbm(x*1.7,Y*1.7+t*.8,9,4)-.5))
    def at(s,t,hole=None): Z=s.z(s.X,s.Y,t); f=ss(Z/s.k,.18,.62)*.62; f=f+(hole(s.X,s.Y) if hole else 0); TMP.append(grid(s.X,s.Y,Z,s.m,'sea',foam=f))
    def h(s,x,y,t): return float(s.z(np.array([x*1.]),np.array([y*1.]),t)[0])
def s_island(): # alone on the smallest island in the world; the paper says it is over
    global EXP; EXP=.25; sky('kloofendal_48d_partly_cloudy_puresky',.75,.6,((-.7,-.5,.6),4.6,'#ffdcae',.012)); S_=Sea(seamat('#0b3a44','#2f8a8c'),.55,.5); X,Y=np.meshgrid(np.linspace(-3.2,3.2,160),np.linspace(-3.2,3.2,160)); r=np.hypot(X,Y*1.05)+.35*(fbm(X*.9,Y*.9,4)-.5); top_=lambda q:-1.+1.55*np.exp(-(q/1.75)**4); grid(X,Y,top_(r)+(fbm(X*3,Y*3,6)-.5)*.1,scanned('sand','aerial_beach_01',.35,'#ffe0a8',.45,.8,world=True),'isle')
    tr=lib('island_tree_02'); d=max(o.dimensions.z for o in tr); put('island_tree_02',(.78,.62,.42),2.7/d if d>1e-3 else .5,.6); rr=random.Random(3); [put('rock_07',(1.25*math.cos(q),1.25*math.sin(q)-.1,.36),rr.uniform(.8,1.9),rr=rr) for q in(.2,1.9,2.9,3.9,5.6)]; put('rock_moss_set_02',(-1.1,.55,.2),.9,rr=rr); [put('grass_medium_01',(rr.uniform(-.7,1),rr.uniform(.2,.9),.52),rr.uniform(.8,1.5),rr=rr,k=k%6) for k in range(16)]
    n=Act(['n_sad','n_sad2','n_flail','n_flail2'],(-.12,-.15,.53),AS); p=Act(['paper'],(0,-.32,0),AS*.72); a,b=CUE; [drops_at((x,-1.75,-.1),t0,700,1.,2.6,1.3) for x,t0 in((-.9,.25),(.8,1.35),(-.5,2.3),(1.,3.05))]
    def tick(t):
        S_.at(t,lambda x,y:.75*np.exp(-((np.hypot(x,y*1.05)-2.02-.1*math.sin(t*2))/.28)**2)); n.at(t,fl(t,['n_sad','n_sad','n_sad2'],2.2) if t<b else fl(t,['n_flail','n_flail2'],9),(0,0,0),lean=.05*math.sin(t*2.4),hop=.0 if t<b else .09,sq=.02,rate=7 if t<b else 15); u=sg(t,b-1.05,b); q=1-u; w=max(0,t-b)
        p.at(t,'paper',(-.12-4.8*q+.03*math.sin(w*30),0,1.24+1.5*q*(1-q)*2+.6*q*math.sin(u*9)+.02*math.sin(w*22)),lean=q*7+.1*math.sin(w*26)*math.exp(-w*2)) if u>0 else p.at(t,'paper',OFF)
        k=sm(sg(t,a-.35,a+.45)); j=sm(sg(t,2.2,b)); y=mix(mix(-5.1,-13.2,k),-7.,j); look(V((mix(.1,1.7,k)*(1-j*.6),y,mix(mix(1.55,4.3,k),2.5,j)))+shake(t,[(b,.07)]),(mix(0,.12,k),0,mix(mix(1.5,1.15,k),1.35,j)),mix(33,37,k),(0,-.2,1.4),mix(3,7,k))
    return tick
def s_boat(): # he stands at the front of a small boat and drives it through the waves
    global EXP; EXP=.32; sky('overcast_soil_puresky',.5,2.2,((-.75,-.35,.34),6.2,'#ffbe78',.012)); S_=Sea(seamat('#08262f','#23636a'),1.15,3.6); PL=wood('plank','#4a2c16','#8a5a30','#c08a50',.42,.2); e=bpy.data.objects.new('bt',None); COL.objects.link(e)
    u=np.linspace(0,1,70); v=np.linspace(-1,1,40); Uu,Vv=np.meshgrid(u,v,indexing='ij'); w=1.05*np.sin(np.clip(Uu*1.18+.02,0,1)*PI*.5)**.75*(1-.22*ss(Uu,.7,1)); y=-2.3+5.2*Uu; dp=.85*(.45+.55*np.sin(np.clip(Uu*1.3,0,1)*PI*.5)); rim=.42+.5*(1-Uu)**2.4+.16*Uu**3
    for q in(1.,.9): grid(w*q*np.sin(Vv*PI/2),y+(1-q)*1.,rim-(rim+dp*q)*np.cos(Vv*PI/2)**.8+0*y,PL,'hull').parent=e
    for g in(-1,1): curve([[(float(1.03*w[i,0]*-g*-1)*1.,float(y[i,0]),float(rim[i,0])) for i in range(70)]],.055,OAK).parent=e
    [setattr(curve([[(g*float(w[i,0])*1.01*math.sin(q),float(y[i,0]),float(rim[i,0]-(rim[i,0]+dp[i,0])*math.cos(q)**.8)) for i in range(1,69)]],.016,OLD),'parent',e) for q in(1.36,1.15,.95,.75) for g in(-1,1)]
    box((1.7,3.6,.06),PL,(0,.9,.02),parent=e); box((.62,.8,.07),PL,(0,-.95,.3),parent=e); beam((0,-2.36,-.75),(0,-2.42,1.2),.15,.17,OAK,.04,e); beam((0,1.7,-.3),(0,1.7,5.2),.14,.14,OAK,.05,e); beam((-1.6,1.62,4.5),(1.6,1.62,4.7),.1,.1,OAK,.04,e); CL=scanned('sail','velour_velvet',.3,'#f3e6c8',.96,.3); CL.use_backface_culling=False; n=Act(WALK+['n_point','n_point2','n_grit'],(0,0,0),AS*.96); C=[Act(['row0','row1'],(0,0,0),AS*.8) for _ in range(2)]; b=CUE[0]; o_=[]
    for g in(-1,1): z_=bpy.data.objects.new('oar',None); COL.objects.link(z_); beam((0,0,0),(g*1.7,-.1,-.75),.05,.05,OAK,.02,z_); beam((g*1.45,-.09,-.64),(g*2.05,-.12,-.9),.2,.04,PL,.02,z_); o_.append(z_)
    [Spray((lambda t,g=g:(g*.45,-2.3,.15+S_.h(0,-2.2,t))),1300,1.1,-1.2,2.6,(.25,.3,.1),.75,size=.75) for g in(-1,1)]; drops_at((0,-2.5,.3),b,3200,1.7,4.2,.8)
    def tick(t):
        S_.at(t,lambda x,y:.85*np.exp(-((np.abs(x)-.75-.32*np.maximum(0,y+2.2))/.4)**2)*(y>-2.8)*np.exp(-np.maximum(0,y)*.12)); h0,h1=S_.h(0,-1.8,t),S_.h(0,2.4,t); e.location=(0,0,(h0+h1)/2+.32); pit=math.atan2(h0-h1,4.2)*.85; e.rotation_euler=(-pit,.07*math.sin(t*2.3),0); M=Matrix.Translation(e.location)@e.rotation_euler.to_matrix().to_4x4()
        n.p=M@V((0,-1.,.35)); n.at(t,'n_grit' if t<.55 else 'n_point' if t<b-.1 else fl(t,['n_point','n_point2'],6),lean=.06*math.sin(t*2.3),hop=0,sq=.02); st=t*7.
        for i,c in enumerate(C): c.p=M@V(((-.62,.62)[i],.5,.05)); c.at(t,f'row{int(st/PI+i*.2)%2}',lean=.05*math.sin(st),sq=.03,rate=7)
        for g,z_ in zip((-1,1),o_): z_.matrix_world=M@Matrix.Translation((g*.95,.2,.5))@Euler((0,g*.22*math.sin(st),.45*math.cos(st)*g)).to_matrix().to_4x4()
        a,bb=np.meshgrid(np.linspace(-1,1,40),np.linspace(0,1,40)); P=np.stack([a*(1.5-.25*np.sin(bb*PI)*0),1.58-(.62+.08*np.sin(t*9+bb*5))*np.sin(bb*PI)*(1-a*a*.55)-.3*bb,4.6-3.*bb+.05*np.sin(a*7+t*8)],-1).reshape(-1,3); Mm=np.array(M); P=P@Mm[:3,:3].T+Mm[:3,3]; P=P.reshape(40,40,3); cloth_grid(P[...,0],P[...,1],P[...,2],CL); j=sm(sg(t,b-.12,b+.25)); look(V((1.15-.5*j,-7.2+.4*t+.9*j,1.35+.5*e.location.z))+shake(t,[(b,.08)]),(0,-.6,1.55+.6*e.location.z),40-3*j,(0,-1,1.5),4)
    return tick
def s_road(): # the regiment marches in and a barrier slams down
    pass_(g0=-14); K=Rank(SPOTS); a=CUE[0]; k=lambda t:min(1,.42+.58*max(0,t/(a-.12))); K.off=lambda n,t:((-1 if n<9 else 1)*5.2*(1-k(t)),.09*abs(math.sin(t*9.5+n%2*1.2))*(k(t)<1)+.16*math.sin(sg(t,a-.12,a+.06)*PI)); y=-.95; piv=bpy.data.objects.new('piv',None); COL.objects.link(piv); piv.location=(2.35,y,.78+H(2.35,y)); W_1,W_2=paintmat('barw','#f2ece0'),paintmat('barr','#c2281f')
    [beam((-.62*i,0,0),(-.62*(i+1),0,0),.16,.16,(W_1,W_2)[i%2],.03,piv) for i in range(8)]; [beam((x,y+.12,H(x,y)-.2),(x,y+.12,H(x,y)+.98),.2,.2,OAK,.04) for x in(2.35,-2.35)]; box((.42,.36,.36),paintmat('wt','#33343a',.5),(.32,0,0),parent=piv); P_=[Puffs((x,y-.1,H(x,y)),a+.03,4,'b',.7,1.4,.5,.6) for x in(-1.6,0,1.6)]; drops_at((-1.2,y-.2,.1),a+.03,1300,2.4,2.8,.8); drops_at((1.1,y-.2,.1),a+.03,1300,2.4,2.8,.8)
    def tick(t):
        K.at(t,'aim',(0,-6.,1.3),lambda q:E3((q-a-.2)/.2)); q=t-a; an=-1.25*(1-min(1,max(0,(t-a+.22)/.24))**2.2) if t<a+.02 else -.07*abs(math.sin(q*17))*math.exp(-q*6); piv.rotation_euler=(0,-an,0); [p.at(t) for p in P_]; look(V((.12,-7.1+.45*t,1.5))+shake(t,[(a+.02,.11)]),(0,0,1.22),36,(0,-.3,1.2),3.5)
    return tick
def s_alone(): # his boots in the mud, then how small he is against all of them
    pass_(g0=-19,trees=170); K=Rank(SPOTS); f=Act(WALK,(0,0,0),AS); n=Act(BACK,(0,0,0),AS); a=CUE[0]; cut=a-.12; [drops_at((x,-3.2-.55*q,.02),q,900,1.1,1.7,.6) for q,x in((.12,-.1),(.45,.12),(.79,-.1),(1.1,.12))]
    def tick(t):
        K.at(t,'aim',(0,-5.,1.2)); y=-2.9-.6*t
        if t<cut: f.p=V((0,y,H(0,y))); f.at(t,fl(t,WALK,9),hop=.04,sq=.01); n.at(t,None,OFF); look(V((.3,y-2.3,.4))+shake(t,[(.12,.02),(.45,.02),(.79,.02)]),(.02,y,.3),25,(0,y,.3),2.6); return
        u=t-cut; f.at(t,None,OFF); y=-5.2+.75*u; n.p=V((0,y,H(0,y))); n.at(t,fl(t,BACK,9),hop=.05,sq=.01); look(V((.9+.2*u,-11.2-1.5*u,2.6+.75*u)),(0,-1.,1.55+.25*u),40,(0,-3,1.2),5)
    return tick
QS=[(-2.25,0,1),(-1.5,.05,0),(-.76,-.02,3),(0,-.25,4),(.74,.04,2),(1.48,-.03,1),(2.22,.02,3)]+[(x+.37,1.15+.1*(k%2),(k*2+1)%4) for k,x in enumerate([-2.6,-1.85,-1.12,-.37,.37,1.1,1.85])]
def s_quiet(): # nobody shoots; one young soldier lets his musket sink
    pass_(g0=-10,trees=170); K=Rank(QS); K.bare=set(range(7,14)); a,b=CUE; K.solo[3]=lambda t:None if t<a+.1 else ('s4_up' if t<b-.05 else fl(t,['s4_shout','s4_cheer'],5)); g=Musket()
    def tick(t):
        K.at(t,'aim2',(0,-6,1.2),1.,.016); u=t-a-.1
        if u>0: g.e.location=(.12,-.45-.2*u,max(.12,1.02-2.6*u*u)); g.e.rotation_euler=(-.2-2.2*min(1,u*1.6)*.6,.4*min(1,u*2),.3)
        else: g.e.location=OFF
        k=sm(sg(t,0,a+.25)); look(V((mix(-1.75,.0,k),-3.9+.35*sm(sg(t,a,a+.8)),1.3)),(mix(-1.55,.0,k),0,1.27),mix(33,35,k),(0,-.1,1.3),3.4)
    return tick
def s_vive(): # and he shouts it out
    pass_(g0=-10,trees=170); K=Rank(QS); K.bare=set(range(7,14)); a=CUE[0]; K.solo[3]=lambda t:fl(t,['s4_shout','s4_cheer','s4_shout'],7); [K.solo.__setitem__(i,(lambda t,i=i,d=d:f's{QS[i][2]}_'+('cheer' if int(t*7+i)%2 else 'shout') if t>a+d else None)) for i,d in((2,.18),(4,.26),(1,.42),(5,.4),(9,.3),(10,.34),(11,.44))]; K.off=lambda n,t:(0,.2*abs(math.sin(t*8.5))) if n==3 else (0,0)
    def tick(t): K.at(t,'aim2',(0,-6,1.2),1.,.01); k=sm(sg(t,0,DUR)); look(V((.05,-3.3-1.1*k,1.2))+shake(t,[(.05,.05),(a,.06)]),(0,0,1.32),36,(0,-.2,1.3),2.4)
    return tick
FLC=[paintmat(f'flag{i}',c,.75,0.,.05,.12) for i,c in enumerate(('#2a4fa8','#f7f2e6','#c9252c'))]
def flag(t,o,w=1.5,h=1.,down=False,k=1.): # three bands; down=True hangs from a bar and unrolls (k 0..1)
    for i in range(3):
        A_,B_=np.meshgrid(np.linspace(i/3,(i+1)/3,16),np.linspace(0,1,30)); wv=.1*np.sin(A_*7-t*8+B_*1.5)*(A_ if not down else B_*.6)
        cloth_grid(o[0]+A_*w+(0 if down else -.04*B_),o[1]+wv*(2. if not down else 1),o[2]-B_*h*k+(.06*np.sin(A_*5-t*7) if not down else 0),FLC[i])
def s_join(): # they carry him
    pass_(g0=-14); L=[(-1.5,0,0),(-.76,-.02,3),(0,.02,1),(.74,.04,2),(1.48,-.03,0),(-2.2,.1,1),(2.2,.1,3),(-1.1,1.2,2),(-.37,1.25,0),(.37,1.2,4),(1.12,1.25,1),(1.85,1.2,3),(-1.85,1.2,1),(-1.2,-1.35,4),(1.15,-1.3,1)]; K=[(Act([f's{i}_cheer',f's{i}_shout'],(x,y,H(x,y)),AS),i,R.random()*3) for x,y,i in L]; n=Act(['n_ride','n_ride2'],(0,.45,0),AS); a=CUE[0]; beam((1.25,.9,0),(1.25,.9,3.9),.06,.06,OAK,.02); beam((-1.45,1.7,0),(-1.45,1.7,3.7),.06,.06,OAK,.02); P_=[Puffs((x,-.4,0),t0,4,'b',.55,1.2,.5,.6) for x,t0 in((-1,.1),(1,.5),(0,.95))]
    def tick(t):
        for c,i,s_ in K: c.at(t,f's{i}_'+('cheer' if int(t*5+s_)%2 else 'shout'),hop=.24,sq=.03,rate=13)
        n.at(t,fl(t,['n_ride','n_ride2'],5),(0,0,mix(.2,1.22,E3(t/.55))+.2*abs(math.sin(t*6.6))),lean=.1*math.sin(t*4.2),sq=.03); flag(t,(1.28,.9,3.85),1.15,.8); flag(t,(-1.42,1.7,3.65),1.05,.72); [p.at(t) for p in P_]; look(V((.0,-7.7+.5*t,1.7+.1*t)),(0,0,1.68),36,(0,.3,1.9),4)
    return tick
RUN=[f'k_run{i}' for i in range(6)]
def s_king(): # the king hears who is coming, and runs
    hall(); throne(); c=Crown(); k=Act(RUN+['k_sit','k_sit2','k_shock'],(0,1.75,.36),AS); a,b=CUE; dl=[drops_at((.2,-1,.1),b+.5,1,0,0)]; n=Act(['s1_shout','s1_up'],(-1.9,-.6,0),AS*.9)
    def tick(t):
        u=max(0,t-b+.05); v=min(1,u/.85); x,y,z=mix(0,.55,v),mix(1.75,-3.3,v**1.1),.36*(1-min(1,u/.3)); ho=.45*math.sin(sg(t,a-.02,a+.36)*PI); k.p=V((x,y,z)); k.at(t,fl(t,['k_sit','k_sit','k_sit2'],3) if t<a-.02 else 'k_shock' if u<=0 else fl(t,RUN,14),(0,0,ho+.32*(t<a)*0),hop=.0 if u<=0 else .13,sq=.025,rate=7 if t<a else 17)
        w=max(0,t-b-.12); hd=V((x,y-.02,z+KH+ho)); p0=V((mix(0,.55,.2),mix(1.75,-3.3,.14),KH+.1)); ln=p0+V((-.62*min(w,.95),-1.6*min(w,.95),0)); zz=max(.02,p0.z+1.2*w-4.9*w*w) if w<.75 else .02+.35*abs(math.sin((w-.75)*7))*math.exp(-(w-.75)*4); c.at(hd if w<=0 else V((ln.x,ln.y,zz)),(0,0,.1*math.sin(t*3)) if w<=0 else (w*5.5*math.exp(-w*.5),.4*math.sin(w*8),w*3))
        e=sg(t,a-.62,a-.3); n.at(t,'s1_shout',(-.6*(1-E3(e))+1.2,0,0) if e>0 else OFF,hop=.08,rate=14); j=sm(sg(t,a,a+.3)); look(V((.05,mix(-4.6,-6.1,sm(sg(t,b,b+.6)))+.25*t,1.45))+shake(t,[(a-.3,.05),(a+.36,.04)]),(0,1,mix(1.5,1.22,sm(sg(t,b,b+.7)))),36,(x,y,1.3),2.6)
    return tick
def s_paris(): # his palace now: the flags drop
    hall(); throne(); n=Act(['n_ride','n_ride2','n_open2'],(0,.25,0),AS); c=Crown(); S2=[(Act([f's{i}_cheer',f's{i}_shout'],(x,y,0),AS),i,q) for x,y,i,q in((-.92,-.35,0,.2),(.92,-.35,1,1.1),(-1.05,.75,3,.6),(1.05,.75,2,1.7))]; a=min(CUE[0],.5); [beam((q*1.0-.5,.98,4.35),(q*1.0+.5,.98,4.35),.05,.05,GLD,.02) for q in(-1,1)]; CF=[(R.uniform(-1.6,1.6),R.uniform(-2,1.5),R.uniform(3,6),R.uniform(0,6),box((.07,.01,.05),(GLD,FLC[0],FLC[2],FLC[1])[i%4],(0,0,-50))) for i in range(150)]
    def tick(t):
        n.at(t,'n_open2' if t<.25 else fl(t,['n_ride','n_ride2'],5),(0,-.25*t,.22*abs(math.sin(t*7))),lean=.05*math.sin(t*5),sq=.03); c.at((0,-1.45,.02+.12*abs(math.sin(t*8))*math.exp(-t*4)),(.3,.2,t*2))
        for s_,i,q in S2: s_.at(t,f's{i}_'+('cheer' if int(t*5+q)%2 else 'shout'),hop=.2,sq=.03,rate=13)
        [flag(t,(q*1.0-.4,1.0,4.3),.8,2.9,True,max(.02,E3((t-a+.3-.08*(q>0))/.32))) for q in(-1,1)]
        for x,y,z,s_,o in CF: zz=z-1.7*max(0,t-a+.35)-0; o.location=(x+.18*math.sin(t*3+s_),y,zz) if t>a-.35 and zz>.01 else OFF; o.rotation_euler=(t*6+s_,t*4+s_*2,s_)
        look(V((0,-6.9+.75*t,1.35))+shake(t,[(a,.03)]),(0,.5,1.6),36,(0,.1,1.3),3)
    return tick
def s_name(): # he crowns himself
    hall(); throne(); n=Act(['c_lift','c_lift2','c_hand','c_hand2'],(0,-.3,0),AS); c=Crown(); a=CUE[0]; gl=bulb((0,-1.2,2.4),0,'#ffd27a',.3); CF=[(R.uniform(-1.4,1.4),R.uniform(-2.4,1.),R.uniform(2.6,5.),R.uniform(0,6),box((.05,.01,.04),GLD,(0,0,-50))) for i in range(110)]
    def tick(t):
        h=V((.43,-.4,1.60)); u=V((0,-.3,2.02)); d=V((0,-.3,NH)); k1=sm(sg(t,a-.62,a-.3)); k2=sg(t,a-.16,a)**2; p=h.lerp(u,k1).lerp(d,k2); n.at(t,'c_lift' if k1<.5 else 'c_lift2' if t<a+.12 else fl(t,['c_hand','c_hand','c_hand2'],3),(0,0,0),hop=0,sq=.015+.07*math.exp(-abs(t-a-.05)*9),rate=9); c.at(p,(0,.12*math.sin(t*4)*(1-k1),t*1.5*(1-k1)+.2)); gl.data.energy=170*math.exp(-abs(t-a)*3.)*(t>a-.05)
        for x,y,z,s_,o in CF: zz=z-1.1*max(0,t-a); o.location=(x+.15*math.sin(t*3+s_),y,zz) if t>a else OFF; o.rotation_euler=(t*6+s_,t*4+s_*2,s_)
        look(V((mix(-.35,.0,sg(t,0,a)),-4.5+.42*t,1.05))+shake(t,[(a,.05)]),(0,-.3,1.27),mix(33,30,sm(sg(t,a-.1,a+.3))),(0,-.3,1.4),2.2)
    return tick
def s_one(): # someone is standing under a red cloth
    hall(True); G1=number('1',.78,metal('gold1','#ffc23a',.16,1.,.0,.03),.09); G1.location=(.52,.12,.2); lathe([(0,0),(1.02,0),(1.02,.14),(.9,.2),(.9,.86),(1.02,.92),(1.02,1.02),(0,1.02)],MAR,(.52,.95,0),(0,0,0),56); n=Act(['n_shh','n_shh2'],(-.5,-1.55,0),AS); a,b=CUE; L1=bpy.data.lights.new('sp','SPOT'); L1.spot_size=.62; L1.spot_blend=.35; L1.color=hexc('#ffe2b0')[:3]; L1.shadow_soft_size=.12; o=bpy.data.objects.new('sp',L1); o.location=(1.7,-2.6,5.6); o.rotation_euler=(V((.52,.95,1.5))-V(o.location)).to_track_quat('-Z','Y').to_euler(); COL.objects.link(o); lamp((-2.6,-5.2,3.4),(-.5,-1.5,1.1),1.3,150,'#ffd2a0'); gl=bulb((.5,-1.1,1.9),0,'#ffd9a0',.2); lamp((2.8,2.4,4.),(.4,.9,1.6),1.2,90,'#8fa8ff')
    def tick(t):
        A_,Zz=np.meshgrid(np.linspace(0,2*PI,170),np.linspace(0,1,110)); w=.12*math.sin(t*9)*math.exp(-max(0,t-b)*1.) if t>b-.1 else .03*math.sin(t*4); h=1.9; prof=np.interp(Zz,[0,.03,.1,.2,.3,.37,.45,.75,1],[.0,.13,.25,.27,.2,.38,.44,.47,.62]); fold=1+(.02+.14*Zz**1.5)*np.sin(A_*11+1.4*np.sin(A_*3)); r=prof*fold*(1+.06*np.sin(t*8+Zz*7)*(t>b-.1)); arm=.2*math.exp(-((t-b-.12)/.2)**2)*np.exp(-((Zz-.44)/.07)**2)*np.exp(-((A_-3.9)/.35)**2)
        cloth_grid(.52+w*(1-Zz)+(r+arm)*np.cos(A_),.95+(r+arm)*np.sin(A_),1.05+h*(1-Zz)-.12*Zz,VEL); L1.energy=mix(60,1500,sg(t,a-.02,a+.05)); gl.data.energy=mix(3,34,sg(t,a-.02,a+.05)); n.at(t,'n_shh' if t<b else 'n_shh2',(.05*math.sin(t*2),0,0),lean=.07+.04*math.sin(t*3),hop=.03,sq=.02); G1.location=(.56,.16,1.03+.1*abs(math.sin((t-b)*8))*math.exp(-(t-b)*4)*(t>b)); G1.rotation_euler=(0,0,-.12+.05*math.sin(t*2)); look(V((.05+.05*t,-6.6+.28*t,1.35))+shake(t,[(a,.03),(b+.1,.03)]),(.04,0,1.42),36,(-.3,-1.4,1.4) if t<a else (.3,-.2,1.6),3.4)
    return tick
def s_intro(): # five golden statues slam down on a winners' stand; four come alive, number one stays under his cloth. CUE: the five landings, then the moment they wake up
    hall(True); ST=[('p5',-.62,-1.3,.6,'5'),('p4',.62,-1.3,.6,'4'),('p3',-.6,-.2,1.9,'3'),('p2',.62,-.2,1.9,'2'),(None,0.,.9,3.12,'1')]; W=CUE[5]; k=AS*.8; C_=[]; GM=metal('gold1','#ffc23a',.16,1.,.0,.03); D_=[]; LP=[]
    for j,(n,x,y,z,num) in enumerate(ST):
        box((1.16 if n else 1.3,.98,z),MAR,(x,y,z/2)); box((1.2 if n else 1.34,1.02,.07),GLD,(x,y,z-.03)); q=number(num,.34,GM,.04); q.children[0].data.bevel_depth=.006; q.location=(x+(.0 if n else 0),y-.55,z-.47)
        if n: C_.append(Act([n+'_g',n+'_a',n+'_b'],(x,y-.1,z),k))
        D_.append(Puffs((x,y-.45,z+.02),CUE[j],6,'g',.55,1.5,.5,.6)); l=bpy.data.lights.new('sp','SPOT'); l.spot_size=.5; l.spot_blend=.5; l.color=hexc('#ffe2b0')[:3]; l.shadow_soft_size=.1; o=bpy.data.objects.new('sp',l); o.location=(x*1.6,y-4.4,z+4.6); o.rotation_euler=(V((x,y,z+.7))-V(o.location)).to_track_quat('-Z','Y').to_euler(); COL.objects.link(o); LP.append(l)
    lamp((-2.8,-6.2,4.2),(0,-1.,1.4),2.,110,'#ffd2a0'); lamp((2.8,1.5,5.4),(0,-.4,2.),1.4,120,'#8fa8ff'); fl_=lamp((0,-5.8,3.),(0,-.5,1.7),3.,0,'#fff0cf'); R.seed(4); CF=[(box((.035,.004,.05),GM,(0,0,-60)),R.uniform(-1.4,1.4),R.uniform(-2.2,.6),R.uniform(0,1.6),R.random()*6) for _ in range(90)]
    def tick(t):
        for j,(a,(n,x,y,z,num)) in enumerate(zip(C_,ST)): u=t-CUE[j]; h=(6 if j else 1.5)*(1-min(1,max(0,(t-CUE[j]+.2)/.2))**2) if u<0 else .05*abs(math.sin(u*16))*math.exp(-u*7); w=t-W-.05*j; a.at(t,n+('_g' if w<0 else '_b'),(0,0,h+(.16*math.sin(min(1,w/.3)*PI) if 0<w<.3 else 0)),sq=.0 if w<0 else .02,rate=9.); a.o.rotation_euler=(0,.07*math.sin(u*24)*math.exp(-max(0,u)*7) if u>0 and w<0 else a.o.rotation_euler[1],0)
        u=t-CUE[4]; h_=6*(1-min(1,max(0,(t-CUE[4]+.2)/.2))**2) if u<0 else 0; A_,Zz=np.meshgrid(np.linspace(0,2*PI,170),np.linspace(0,1,110)); w=.10*math.sin(t*12)*math.exp(-max(0,u)*2.5)+.02*math.sin(t*5); H0=1.42; prof=np.interp(Zz,[0,.03,.1,.2,.3,.37,.45,.75,1],[.0,.12,.24,.26,.19,.34,.39,.42,.52]); r=prof*(1+(.02+.14*Zz**1.5)*np.sin(A_*11+1.4*np.sin(A_*3)))*(1+.08*np.sin(t*9+Zz*7)*math.exp(-max(0,u)*2)); cloth_grid(ST[4][1]+w*(1-Zz)+r*np.cos(A_),ST[4][2]-.05+r*np.sin(A_),3.14+h_+H0*(1-Zz),VEL)
        for j,l in enumerate(LP): l.energy=900*sg(t,CUE[j]-.03,CUE[j]+.03)*(1+1.6*math.exp(-max(0,t-CUE[j])*7))
        fl_.data.energy=520*sg(t,W-.02,W+.04)*(.35+.65*math.exp(-max(0,t-W)*4)); [p.at(t) for p in D_]; e=t-W
        for o,x,y,z,q in CF: o.location=OFF if e<0 else (x+.1*math.sin(t*3+q),y,1.6+z+2.2*E3(e/.7)-1.1*e-.6*e*e*.4); o.rotation_euler=(t*7+q,t*5+q,q)
        s_=sm(sg(t,0,DUR)); look(V((.04,mix(-8.6,-7.7,s_),mix(2.1,2.2,s_)))+shake(t,[(c,.055) for c in CUE[:5]]+[(W,.05)]),(0,0,mix(2.3,2.38,s_)),39.5,(0,-1.,1.8),5.)
    return tick
run()
