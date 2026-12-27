"""Sample frames for Walt and Dale. python3 scenes.py <scene> <WxH> <spp> <outdir> 0"""
from people import *
def img(nm,f,em=1.6):
    m,t,b=mat(nm);n=N(t);q=n('ShaderNodeTexImage');q.image=bpy.data.images.load(D+'/../story/'+f if not os.path.exists(D+'/'+f) else D+'/'+f);t.links.new(q.outputs[0],b.inputs['Base Color']);t.links.new(q.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=em;b.inputs['Roughness'].default_value=.12;return m
def phone(f,em=1.6,k=1.):                                        # stands up facing -y, origin at its centre
    E=bpy.data.objects.new('phone',None);C.objects.link(E);w,h=.074*k,.152*k;b=box(w,.009*k,h,(0,0,0),pl('ph','#0a0b12',.25,1),.0035*k);b.parent=E;me=bpy.data.meshes.new('s');x,z=w*.47,h*.483;me.from_pydata([(-x,-.0048*k,-z),(x,-.0048*k,-z),(x,-.0048*k,z),(-x,-.0048*k,z)],[],[(0,1,2,3)]);uv=me.uv_layers.new();uv.data.foreach_set('uv',[0,0,1,0,1,1,0,1]);o=obj('s',me,img('scr'+f,f,em));o.parent=E;return E
def put(o,loc,rot=(0,0,0),par=None):o.location=loc;o.rotation_euler=rot;o.parent=par or o.parent;return o
def wrench(m,L=.26):
    E=bpy.data.objects.new('wr',None);C.objects.link(E)
    for q in(box(L,.020,.026,(0,0,0),m,.005),box(.055,.024,.050,(L/2+.012,0,.010),m,.006),box(.045,.024,.018,(L/2+.030,0,-.030),m,.005)):q.parent=E
    return E
def toolbox(loc,rz=0,k=1.):
    E=bpy.data.objects.new('tb',None);C.objects.link(E);rd=pl('tbox','#d8342b',.35,.6);st=metal('ts','#c9ced6',.2)
    P=[box(.50,.012,.20,(0,-.12,.10),rd,.004),box(.50,.012,.20,(0,.12,.10),rd,.004),box(.012,.24,.24,(-.25,0,.12),rd,.004),box(.012,.24,.24,(.25,0,.12),rd,.004),box(.50,.24,.010,(0,0,.006),rd,.003),box(.48,.22,.10,(0,0,.06),pl('fill','#2a2c35',.8),.004),cyl(.012,.50,(0,0,.262),st,32,.002,(0,pi/2,0))]
    for i,(x,y,a,c) in enumerate(((-.17,.05,.25,'#f0b323'),(-.10,.07,-.15,'#2B3BE5'),(.16,.06,.2,'#f0b323'))):P+=[cyl(.013,.10,(x,y,.20),pl(f'gr{i}',c,.35,.4),24,.004,(a,a*.6,0)),cyl(.0045,.12,(x,y,.12),st,16,.001,(a,a*.6,0))]
    w=wrench(st,.24);w.location=(.10,.075,.17);w.rotation_euler=(0,-1.1,.2);P.append(w)
    for q in P:q.parent=E
    E.location=loc;E.rotation_euler.z=rz;E.scale=(k,)*3;return E
def kitchen(night=False,open_=True,cab='#e8a13c',wall='#f3dfb8',f2c='#4f8290'):             # floor at 0, cabinets along y=.75
    r=np.random.default_rng(3);wl=pl('wall',wall,.85);box(7,.1,4,(0,1.12,1.6),wl,.01)
    f1,f2=pl('fa','#efe6d2',.42,.2),pl('fb',f2c,.42,.2)
    for i in range(-8,9):
        for j in range(-9,4):box(.297,.297,.02,(i*.30,j*.30+.15,-.010),f1 if (i+j)%2 else f2,.003)
    tl=[pl(f't{i}',c,.12,.7) for i,c in enumerate(('#f5f1e6','#efe9da','#fbf8ef'))]
    for j in range(9):
        for i in range(-13,14):box(.156,.014,.074,(i*.16+(j%2)*.08,1.066,.94+j*.078),tl[int(r.integers(3))],.004)
    cb=pl('cab',cab,.35,.35);inn=pl('cabin','#8a6a45',.8);br=metal('br','#d8b25a',.2);wt=pl('top','#f6f4ee',.16,.5)
    for i in(-3,-2,2,3):
        x=i*.62;box(.60,.56,.80,(x,.80,.46),cb,.006);box(.52,.014,.50,(x,.513,.36),cb,.008);box(.52,.014,.14,(x,.513,.72),cb,.006);cyl(.006,.14,(x,.49,.72),br,20,.002,(0,pi/2,0))
    for x in(-.93,.93):box(.02,.56,.80,(x,.80,.46),inn,.002)
    box(1.86,.02,.80,(0,1.05,.46),inn,.002);box(1.86,.56,.02,(0,.80,.07),inn,.002);box(1.86,.02,.10,(0,.525,.81),cb,.004)
    if open_:
        for s in(-1,1):d=box(.90,.018,.68,(0,0,0),cb,.008);d.data.transform(Matrix.Translation((-s*.45,0,0)));d.location=(s*.93,.52,.42);d.rotation_euler.z=s*(1.95)
    else:[(box(.92,.02,.72,(s*.465,.515,.42),cb,.008),box(.80,.012,.60,(s*.465,.503,.42),cb,.02),cyl(.006,.14,(s*.08,.49,.60),br,20,.002)) for s in(-1,1)]
    box(4.6,.62,.045,(0,.79,.885),wt,.006);si=pl('sink','#dfe3e8',.2);bpy.data.materials['sink'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1;box(.70,.42,.16,(0,.80,.80),si,.03);box(.62,.34,.02,(0,.80,.905),pl('hole','#4a4f58',.4),.01)
    tube([(0,1.0,.90),(0,1.0,1.16),(0,.93,1.24),(0,.84,1.20),(0,.82,1.13)],[.016]*4+[.014],br);[cyl(.022,.03,(x,1.0,.92),br,24,.004) for x in(-.09,.09)]
    wn=pl('win','#1d2a55' if night else '#ffe9bf',.4,0,.5 if night else 4.5);box(.95,.02,.80,(-.95,1.065,1.95),wn,.002);fr=pl('fr','#fbf9f2',.5);[box(a,.05 if b<.1 else .044,b,(-.95+x,1.05,1.95+z),fr,.006) for a,b,x,z in((1.05,.06,0,.42),(1.05,.06,0,-.42),(.06,.9,-.50,0),(.06,.9,.50,0),(.035,.84,0,0),(1.0,.035,0,0))]
    sh=wood_mat('sh',1.2,.9);box(1.3,.24,.035,(.95,.95,1.78),sh,.004);[lathe([(0,.045),(.10,.05),(.13,.035),(.14,.03)],40,pl(f'j{i}',c,.3,.5),'jar').__setattr__('matrix_world',Matrix.Translation((.45+i*.20,.95,1.80))@Matrix.Rotation(-pi/2,4,'Y')) for i,c in enumerate(('#2B3BE5','#f4efe4','#e2553f','#9cc5b0','#f4efe4'))]
def spray(p,n,v0,spread,m,T=.5,seed=1,sz=.0035,g=3.2,ground=.004):
    r=np.random.default_rng(seed);t=r.uniform(0,T,n);d=r.normal(size=(n,3))*spread+np.array(v0);d*=r.uniform(.7,1.15,(n,1));P=np.array(p)+d*t[:,None];P[:,2]-=.5*g*t**2*2;k=P[:,2]>ground;v=d-np.array([0,0,1])*g*2*t[:,None]*.5;e=empty('sp');drops(e,P[k],(r.gamma(1.8,sz*.55,n)+.0008)[k],m,v[k],.9);return e
WAT=lambda:(lambda m:(m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].__setattr__('default_value',(.85,.94,1,1)),m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].__setattr__('default_value',.10),m)[2])(juice('wat','#eaf6ff',.8))
def base(h,yaw,rot,li,exp,sun=0):
    env(h,yaw,2,70,0,li,rot=rot,exp=exp);[bpy.data.objects.remove(o) for o in list(C.objects) if o.get('bg') or o.type=='LIGHT']
def under(calm=False):                                           # Walt under the sink, phone ringing in the toolbox
    base('apartment',90,70,.45 if not calm else .7,.15);kitchen();w=WAT();cu=metal('cu','#cf7440',.16);tube([(.34,.74,.80),(.34,.40,.77),(.34,.04,.76),(.34,.0,.68),(.34,.0,.50)],[.021]*5,cu);tube([(.34,.0,.40),(.34,.0,.10),(.34,.0,-.02)],[.021]*3,cu);[cyl(.030,.035,(.34,0,z),cu,32,.004) for z in (.50,.40)]
    if calm:cyl(.029,.13,(.34,0,.45),metal('br3','#e0b85a',.15),32,.004);cyl(.040,.04,(.34,0,.45),metal('br3','#e0b85a',.15),6,.004)
    c=dict(WALT,knees=[(-.20,-.36,.24),(.20,-.38,.20)],feet=[(-.27,-.64,-.03),(.27,-.70,-.02)],toe=(0,-.35,1),lh=(.37,-.33,.15) if not calm else (-.10,-.36,.30),rh=(.41,-.30,.47) if not calm else (.40,-.34,.62),le=(-.10,-.32,.22) if not calm else (-.36,-.14,.26),re=(.50,-.10,.42),lg=.8,rg=.8 if not calm else .95,lp=(1,0,0),rp=(-1,0,0),head=(.06,-.10,-.20) if not calm else (0,-.05,.10),look=(-.50,-.42) if not calm else (.1,.0),lid=.50 if not calm else .70,brow=(.9,-1.0) if not calm else (.7,.1),mouth='open' if not calm else 'smile')
    R_,H_=person(c);R_.location=(-.10,.28,.13);R_.rotation_euler=(.10,.05,.06);st=metal('wst','#c9ced6',.2)
    if calm:q=wrench(st,.30);q.parent=R_;q.location=(.40,-.36,.63);q.rotation_euler=(0,-1.35,.3)
    if not calm:
        spray((.34,-.01,.45),1500,(.05,-.75,1.05),.34,w,.62,1,.0036);spray((.34,-.01,.45),2600,(1.25,-.15,.75),.30,w,.55,2,.0038);spray((.34,-.01,.45),1300,(-.75,.15,1.5),.22,w,.45,4,.0036)
    pu=lathe([(0,.62),(.003,.61),(.0045,.55),(.0046,.002)],96,w,'pud');pu.data.transform(Matrix.Rotation(-pi/2,4,'Y'));pu.location=(.12,-.10,.001);pu.scale=(1.0,.62,1) if not calm else (.001,.001,1)
    T=toolbox((-.20,-1.00,0),.24,1.12);p=phone('ph_ring.png' if not calm else 'ph_ok.png',2.4,2.05);p.parent=T;p.location=(-.03,-.045,.300);p.rotation_euler=(-.24,.05,-.12);l=lamp('POINT',1.2,(-.24,-1.30,.50),(0,0,0),(.45,.55,1) if not calm else (.55,.62,1),shadow_soft_size=.08)
    if not calm:
        rg=pl('ring','#ffffff',.5,0,1.6)
        for s in(-1,1):
            for k in(1,2):q=tube([(s*(.075+.028*k),0,-.040-.012*k),(s*(.090+.034*k),0,0),(s*(.075+.028*k),0,.040+.012*k)],[.0045]*3,rg);q.parent=p;q.location.z=.02
    lamp('AREA',95,(-1.7,-1.9,2.3),(0,.2,.4),(1,.92,.80),size=1.2);lamp('AREA',26,(1.7,-.6,1.5),(0,.3,.5),(.70,.82,1),size=.7);lamp('POINT',5 if not calm else 3,(.45,.85,.62),(0,0,0),(1,.80,.55),shadow_soft_size=.08)
    return lambda t:look((-.02,-.12,.44),1.45,3.0,7,8,9,.25)
def flood():                                                     # Dale, knee-deep, on the phone
    base('apartment',90,70,.5,.15);kitchen(open_=False);w=WAT();r=np.random.default_rng(5);LV=.40;n=150;x=np.linspace(-3.2,3.2,n);y=np.linspace(-4,.52,n);X,Y=np.meshgrid(x,y);Zz=LV+.010*np.sin(X*9+Y*4)+.008*np.sin(Y*13-X*5)+.006*np.sin(X*21+Y*17)
    for cx,cy,a,k in((-.05,-.15,.020,38),(.0,.60,.028,30),(.55,-.75,.012,44)):d=np.hypot(X-cx,Y-cy);Zz+=a*np.cos(d*k)*np.exp(-d*3.2)
    me=bpy.data.meshes.new('w');me.from_pydata(np.stack([X,Y,Zz],2).reshape(-1,3).tolist(),[],[(i*n+j,i*n+j+1,i*n+n+j+1,i*n+n+j) for i in range(n-1) for j in range(n-1)]);m,t,b=mat('flood');b.inputs['Base Color'].default_value=(*lin('#7fc4d8'),1);b.inputs['Roughness'].default_value=.04;b.inputs['Transmission Weight'].default_value=.82;b.inputs['IOR'].default_value=1.2;sm(obj('w',me,m))
    D_,_=person(dict(DALE,lh=(-.52,-.16,.66),rh=(.185,-.075,.945),le=(-.38,.02,.42),re=(.40,-.06,.64),lg=.12,rg=.62,lp=(0,-1,0),rp=(-1,0,0),head=(-.04,.10,.10),look=(-.15,.05),brow=(.9,.0)));D_.location=(-.05,-.15,.84);D_.rotation_euler=(0,.04,.10);p=phone('ph_ring.png',.6,1.15);p.parent=D_;p.location=(.178,-.085,.985);p.rotation_euler=(.1,.18,1.45)
    spray((0,.82,1.12),4200,(0,-.25,3.3),.34,w,.60,6,.005,3.0,LV);spray((0,.80,1.95),2600,(0,-.5,.2),.75,w,.75,7,.005,2.2,LV)
    ye=pl('duck','#ffd21f',.3,.6);e=bpy.data.objects.new('dk',None);C.objects.link(e);ball(.075,(0,0,.035),ye,(1.25,.95,.75),40,e);ball(.048,(-.055,0,.115),ye,(1,1,1),32,e);ball(.020,(-.105,0,.108),pl('beak','#ff7a1a',.4,.3),(1.3,1,.55),20,e);[ball(.007,(-.088,s*.026,.128),pl('eyeb','#0a0a0a',.1,1),(1,1,1),12,e) for s in(-1,1)];ball(.03,(.09,0,.075),ye,(1,.7,1),20,e);e.location=(.50,-.72,LV+.005);e.rotation_euler=(.06,-.10,.5);e.scale=(1.25,)*3
    po=metal('pot','#d7dbe0',.15);q=lathe([(0,.10),(.005,.115),(.13,.12),(.135,.126),(.13,.112),(.012,.105),(.010,.002)],72,po,'pot');q.data.transform(Matrix.Rotation(-pi/2,4,'Y'));q.location=(-.58,-.70,LV-.05);q.rotation_euler=(.35,.25,0);sw=wood_mat('chair',1.2,1.);[box(*a,sw,.008).__setattr__('rotation_euler',(.35,.5,.6)) for a in((.36,.36,.03,(.78,.10,LV+.10)),)];ld=lathe([(0,.002),(.004,.115),(.010,.118),(.012,.08),(.014,.002)],64,pl('plate','#f7f4ea',.15,.6),'plate');ld.data.transform(Matrix.Rotation(-pi/2,4,'Y'));ld.location=(-.20,-1.05,LV+.002);ld.rotation_euler=(.05,.06,0)
    lamp('AREA',110,(-1.7,-2.0,2.4),(0,.1,.8),(1,.92,.80),size=1.2);lamp('AREA',34,(1.8,-.5,1.9),(0,.2,.8),(.70,.84,1),size=.8)
    return lambda t:look((0,-.1,1.02),1.72,3.6,-5,6,3.2,.2)
def van():                                                       # Walt alone at the back of his van at night
    base('city',90,40,.17,.55);r=np.random.default_rng(9);bl=pl('van','#2a3fae',.28,.8);dk=pl('vin','#8b8f99',.6);bk=pl('blk','#111218',.5);wd=wood_mat('ply',1.15,.8);m,t,b=mat('road');n=N(t);o=n('ShaderNodeTexCoord').outputs['Object'];g=n.noise(o,30,6,.7);w=n.ramp(n.noise(o,1.1,4,.5),[(.45,(.06,)*3),(.56,(.72,)*3)]);t.links.new(n.ramp(g,[(.3,lin('#1b1d25')),(.7,lin('#3a3d48'))]),b.inputs['Base Color']);t.links.new(w,b.inputs['Roughness']);t.links.new(n('ShaderNodeBump',{'Height':g,'Strength':.35,'Distance':.006}).outputs[0],b.inputs['Normal']);box(24,30,.1,(0,6,-.05),m,.001)
    y0=.55
    for a in((1.95,2.6,.10,(0,y0+1.3,.50)),(1.95,2.6,.08,(0,y0+1.3,2.16)),(.08,2.6,1.7,(-.94,y0+1.3,1.33)),(.08,2.6,1.7,(.94,y0+1.3,1.33)),(1.9,.06,1.7,(0,y0+2.3,1.33))):box(*a,bl,.03)
    box(1.78,2.2,.02,(0,y0+1.15,.565),wd,.002);[box(.02,2.2,1.5,(x,y0+1.15,1.33),wd,.002) for x in(-.885,.885)];box(1.78,.02,1.5,(0,y0+2.25,1.33),wd,.002)
    for s in(-1,1):d=box(.93,.06,1.62,(0,0,0),bl,.03);d.data.transform(Matrix.Translation((s*.465,0,0)));d.location=(s*.95,y0,1.34);d.rotation_euler.z=-s*.95;w_=box(.55,.066,.42,(0,0,0),pl('gls','#20305c',.06,1),.02);w_.data.transform(Matrix.Translation((s*.465,0,.42)));w_.location=d.location;w_.rotation_euler=d.rotation_euler
    box(2.0,.24,.13,(0,y0-.06,.44),pl('bump','#3a3d47',.5),.03);[box(.12,.05,.34,(x,y0-.01,.75),pl('tail','#ff2a1a',.3,.6,5),.015) for x in(-.955,.955)];[cyl(.33,.24,(x,y0+.55,.33),bk,64,.05,(0,pi/2,0)) for x in(-.82,.82)];box(.44,.02,.12,(0,y0-.185,.44),pl('plate','#f3efe2',.4),.006)
    cl=['#e2553f','#f0b323','#2B3BE5','#9cc5b0','#f4efe4']
    for z in(1.15,1.62):
        for s in(-1,1):box(.34,1.9,.025,(s*.70,y0+1.2,z),wd,.003);[box(.20,.20,.16+.06*r.random(),(s*.72,y0+.42+i*.30,z+.10),pl(f'bx{z}{s}{i}',cl[int(r.integers(5))],.5),.012) for i in range(6)]
    cu=metal('cu','#cf7440',.18);[cyl(.018,1.6,(-.35+i*.05,y0+1.4,.62+.02*(i%2)),cu,24,.002,(pi/2,0,0)) for i in range(5)];st=metal('st','#c9ced6',.2)
    for i in range(4):q=wrench(st,.20+.03*i);q.location=(-.30+i*.20,y0+2.22,1.62);q.rotation_euler=(0,pi/2,0)
    sw=dict(WALT,knees=[(-.14,-.40,.0),(.14,-.40,-.01)],feet=[(-.15,-.42,-.40),(.17,-.44,-.40)],lh=(-.10,-.40,.20),rh=(.17,-.38,.27),le=(-.33,-.10,.26),re=(.36,-.06,.28),lg=.55,rg=.6,lp=(.6,.2,-1),rp=(-1,0,0),head=(.30,.06,.16),look=(.30,-.55),lid=.80,mouth='sad',brow=(.2,-1.5));R_,_=person(sw);R_.location=(0,y0-.05,.60);R_.rotation_euler=(.06,0,.06);p=phone('ph_missed.png',1.9,1.7);p.parent=R_;p.location=(.115,-.445,.37);p.rotation_euler=(-.42,-.05,.10);b1=pl('bread','#d9a45c',.8);[box(.13,.12,.022,(-.105,-.445,.245+k*.022),pl(f'sw{k}',c_,.7),.008).__setattr__('parent',R_) for k,c_ in enumerate(('#d9a45c','#6aa84f','#e0483a','#d9a45c'))]
    lamp('POINT',34,(0,y0+.9,2.02),(0,0,0),(1,.80,.52),shadow_soft_size=.12);lamp('AREA',210,(1.9,-3.2,2.9),(0,.3,1.0),(1,.80,.55),size=.7);lamp('AREA',150,(-2.2,-3.0,2.8),(0,.3,.9),(.55,.68,1),size=1.4);lamp('POINT',1.6,(.12,-.25,1.02),(0,0,0),(.70,.76,1),shadow_soft_size=.06)
    pole=pl('pole','#23262f',.5);gl=pl('lampg','#ffd79a',.4,0,22)
    for x,y in((-1.55,4.2),(3.0,9),(-4.4,13)):cyl(.05,4.2,(x,y,2.1),pole,24,.01);ball(.17,(x,y,4.2),gl,(1,1,1.1),24);lamp('POINT',60,(x,y-.3,4.0),(0,0,0),(1,.80,.52),shadow_soft_size=.2)
    for i in range(9):
        x=-9+i*2.6;hh=3.2+(i*37%10)*.12;box(2.3,3,hh,(x,16,hh/2),pl(f'hs{i}',('#1c2138','#232a45','#191d30')[i%3],.9),.02);[box(.42,.04,.6,(x+q,14.48,1.6),pl(f'wi{i}{q}','#ffcf86',.4,0,3 if (i*7+int(q*10))%3 else .15),.004) for q in(-.55,.55)]
    return lambda t:look((0,.1,1.02),1.98,4.4,4,4,2.4,.1)
SC=dict(under=under,flood=flood,van=van,calm=lambda:under(True))
if __name__=='__main__':render(SC[sys.argv[1]]())
