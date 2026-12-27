"""The Walt and Dale story, shot by shot. Every frame builds its whole scene from the clock (seconds in the reel).
python3 film.py <WxH> <spp> <outdir> <frame> <frame> ..."""
import sys
A=sys.argv;sys.argv=[A[0],'x']+A[1:]
from scenes import *
NOW=0.
def E3(t,a,b):return io(seg(t,a,b))
def K(t,*ks):                                                    # value moving through (time, value) stops, eased
    if t<=ks[0][0]:return ks[0][1]
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if t<=b:
            k=io((t-a)/(b-a));return tuple(p+(q-p)*k for p,q in zip(x,y)) if isinstance(x,tuple) else x+(y-x)*k
    return ks[-1][1]
wob=lambda f,a,p=0:a*math.sin(2*pi*f*NOW+p)
def add(a,x=0,y=0,z=0):return(a[0]+x,a[1]+y,a[2]+z)
def clear():
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    for col in(bpy.data.meshes,bpy.data.curves,bpy.data.materials,bpy.data.lights,bpy.data.worlds):
        for x in list(col):col.remove(x)
    for x in list(bpy.data.images):
        if x.name.startswith('bg'):bpy.data.images.remove(x)
    global cam;cd_=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd_);C.objects.link(cam);S.camera=cam;cd_.sensor_fit='HORIZONTAL';cd_.sensor_width=36;cd_.dof.use_dof=True;cd_.clip_end=60;look.__globals__['cam']=cam;look.__globals__['cd']=cd_
def blink(lid,s=0):                                              # closes now and then
    x=(NOW+s*.7)%2.3;return lid if x>.16 else lid+(1.0-lid)*math.sin(pi*x/.16)
def jet(p,n,v0,spread,m,T=.6,seed=1,sz=.0035,g=3.2,ground=.004,tb=-9,te=99,sp=1.25):    # water that starts at tb and stops at te
    r=np.random.default_rng(seed);ph=r.uniform(0,T,n);cyc=(NOW*sp+ph)%T;born=NOW-cyc/sp;d=r.normal(size=(n,3))*spread+np.array(v0);d*=r.uniform(.7,1.15,(n,1));P=np.array(p)+d*cyc[:,None];P[:,2]-=g*cyc**2;v=d-np.array([0,0,1])*g*cyc[:,None];k=(P[:,2]>ground)&(born>tb)&(born<te);e=empty('sp');R=(r.gamma(1.8,sz*.55,n)+.0008)
    if k.any():drops(e,P[k],R[k],m,v[k],.9)
def talk(a='open',b='smile',f=5.5):return a if math.sin(2*pi*f*NOW)+.5*math.sin(2*pi*3.1*NOW)>-.1 else b
def who(cfg,loc,rot=(0,0,0),s=0,**k):
    br=wob(.45,.006,s);c=dict(cfg);c.update(k);c['lid']=blink(c.get('lid',.5),s);h=c.get('head',(0,0,0));c['head']=(h[0]+wob(.38,.018,s),h[1]+wob(.31,.022,s+1),h[2]+wob(.27,.03,s+2));R_,H_=person(c);R_.location=(loc[0],loc[1],loc[2]+br);R_.rotation_euler=rot;return R_
LOPEZ=dict(n='lop',skin='#c78a62',top='#e2553f',legs='#2c3a5a',hair='#2b1a14',hairdo='curly',w=.92,h=.98,belly=.35,nose=(.85,.95,.85),hw=.98,iris='#6b4226',lid=.42,mouth='open',boots='#f0b323',sleeve=.4,skirt=1,lips='#c2263a')
def ear(P_,scr='ph_ring.png',s=1,at=(.178,-.085,.985),rot=(.1,.18,1.45),k=1.15):p=phone(scr,.6,k);p.parent=P_;p.location=at;p.rotation_euler=rot;return p
def sun_in(e=95,f=34,to=(0,.1,.8)):lamp('AREA',e,(-1.7,-2.0,2.4),to,(1,.92,.80),size=1.2);lamp('AREA',f,(1.8,-.5,1.9),to,(.70,.84,1),size=.8)
def arcs(p,on):
    if not on:return
    rg=pl('ring','#ffffff',.5,0,1.6);q0=.5+.5*math.sin(2*pi*7*NOW)
    for s in(-1,1):
        for k in(1,2):
            z=1+.12*q0*k;q=tube([(s*(.075+.028*k)*z,0,-.040-.012*k),(s*(.090+.034*k)*z,0,0),(s*(.075+.028*k)*z,0,.040+.012*k)],[.0045]*3,rg);q.parent=p;q.location.z=.02
ringing=lambda t0:NOW>=t0 and (NOW-t0)%1.15<.78
def box_phone(loc,rz,scr,ring,k=2.05,s=1.12):                    # toolbox with the phone standing in it
    T=toolbox(loc,rz,s);j=math.sin(2*pi*21*NOW) if ring else 0;p=phone(scr,1.5,k);p.parent=T;p.location=(-.03+.004*j,-.045,.300+.004*abs(j));p.rotation_euler=(-.24,.05+.05*j,-.12);arcs(p,ring);lamp('POINT',1.2,(loc[0]-.04,loc[1]-.30,.50),(0,0,0),(.5,.58,1),shadow_soft_size=.08);return p
def pipework(fixed):
    cu=metal('cu','#cf7440',.16);tube([(.34,.74,.80),(.34,.40,.77),(.34,.04,.76),(.34,.0,.68),(.34,.0,.50)],[.021]*5,cu);tube([(.34,.0,.40),(.34,.0,.10),(.34,.0,-.02)],[.021]*3,cu);[cyl(.030,.035,(.34,0,z),cu,32,.004) for z in (.50,.40)]
    if fixed:b3=metal('br3','#e0b85a',.15);cyl(.029,.13,(.34,0,.45),b3,32,.004);cyl(.040,.04,(.34,0,.45),b3,6,.004)
def puddle(w,s):
    if s>.02:pu=lathe([(0,.62),(.003,.61),(.0045,.55),(.0046,.002)],96,w,'pud');pu.data.transform(Matrix.Rotation(-pi/2,4,'Y'));pu.location=(.12,-.10,.001);pu.scale=(s,.62*s,1)
SIT=dict(knees=[(-.20,-.36,.24),(.20,-.38,.20)],feet=[(-.27,-.64,-.03),(.27,-.70,-.02)],toe=(0,-.35,1))
def lights_u(a=5):lamp('AREA',95,(-1.7,-1.9,2.3),(0,.2,.4),(1,.92,.80),size=1.2);lamp('AREA',26,(1.7,-.6,1.5),(0,.3,.5),(.70,.82,1),size=.7);lamp('POINT',a,(.45,.85,.62),(0,0,0),(1,.80,.55),shadow_soft_size=.08)
def sandwich(par,at,rot=(0,0,0),k=1.35):
    e=bpy.data.objects.new('sw',None);C.objects.link(e);e.parent=par;e.location=at;e.rotation_euler=rot;e.scale=(k,)*3
    for i,(c_,a) in enumerate((('#d9a45c',.0),('#6aa84f',.012),('#f6d14a',.004),('#e0483a',.0),('#d9a45c',.0))):box(.13+a,.12+a,.022,(0,0,(i-2)*.022),pl(f'sw{i}',c_,.7),.008).parent=e
    return e
# ---------------------------------------------------------------- shots
def burst(t):                                                    # hook: the pipe swells, shakes and blows while his phone rings
    B=1.0;u=max(0,t-B);on=t>=B;k=out(u/.32);sw=min(1,t/B)**1.6;base('apartment',90,70,.45,.15);kitchen();w=WAT();a=.004+.012*sw;sh=wob(13,a)*(not on)+wob(9,.012)*on
    cu=metal('cu','#cf7440',.16);tube([(.34,.74,.80),(.34,.40,.77),(.34,.04,.76),(.34+sh,.0,.68),(.34+sh*1.3,.0,.50)] if not on else [(.34,.74,.80),(.34,.40,.77),(.34,.04,.76),(.36,-.03,.69),(.43+wob(7,.03),-.10,.63)],[.021]*5,cu);tube([(.34+sh*1.3 if not on else .36,.0,.40 if not on else .34),(.34,.0,.10),(.34,.0,-.02)],[.021]*3,cu)
    if not on:
        ball(.034+.062*sw,(.34+sh*1.5,-.01,.45),cu,(1,1,1.12),48);[cyl(.030,.030,(.34+sh*1.4,0,z),cu,32,.004) for z in(.54+.03*sw,.36-.03*sw)];q=(.34+sh*1.5,-.03,.45);[jet(q,260,v,.10,w,.5,s,.0026,tb=-.6+.5*n) for n,(v,s) in enumerate((((-.9,-.7,.9),1),((1.1,-.5,1.1),2),((-.2,-1.0,1.7),3)))]
    else:
        nt=cyl(.040,.036,(0,0,0),metal('nut','#e0b85a',.15),6,.004);f=u/.36;nt.location=(.34+.02*f,-.05-2.75*f,.45+.44*f);nt.rotation_euler=(1.2+16*u,9*u,5*u);nt.hide_render=f>1.15
        P=(.38,-.06,.52);jet(P,2700,(.15,-1.7,1.9),.62,w,.62,1,.0046,tb=B);jet(P,3200,(.9,-1.0,1.7),.60,w,.6,2,.0046,tb=B);jet(P,1800,(-.25,-.2,3.3),.38,w,.75,4,.0046,tb=B);jet((.34,-.02,.34),1500,(.2,-.8,1.8),.5,w,.5,9,.004,tb=B)
    sit=dict(SIT);sit['knees']=[(-.20,-.36,.24+.10*k),(.20,-.38,.20+.14*k)];sit['feet']=[(-.27-.05*k,-.64-.10*k,-.03+.26*k+wob(3,.03)*k),(.27+.05*k,-.70-.10*k,-.02+.34*k-wob(3,.03)*k)]
    R_=who(WALT,(-.10-.05*k+sh,.28+.06*k,.13),(.10-.24*k,.05-.05*k,.06),lh=(mix(.37+sh,-.46+wob(4,.04),k),mix(-.30,-.20,k),mix(.13,.80,k)),rh=(mix(.41+sh,.50,k),mix(-.28,-.20,k),mix(.52,.86+wob(4,.04,1),k)),le=(mix(-.10,-.42,k),mix(-.32,.0,k),mix(.22,.46,k)),re=(.50,-.06,mix(.42,.50,k)),lg=mix(.85,.05,k),rg=mix(.85,.05,k),lp=(1,0,0) if not on else (0,-1,0),rp=(-1,0,0) if not on else (0,-1,0),head=(mix(.10+wob(13,.02),-.26,k),mix(.08,-.06,k),mix(.24,.02,k)),look=(mix(.62,.0,k),mix(-.45,.35,k)),lid=mix(.30,.02,k),brow=(mix(1.0,2.0,k),-.8),mouth='open',**sit)
    if on:                                                       # his hat takes off
        for o in[o for o in bpy.data.objects if o.name.split('.')[0] in('bn','cuff')]:o.location=(o.location.x-.10*u,o.location.y+.02,o.location.z+1.15*u-.75*u*u);o.rotation_euler=(-.20+1.2*u,-1.6*u,0)
    puddle(w,.4+.35*sw+.25*u);box_phone((-.20,-1.0,.06*math.sin(pi*seg(u,.03,.30))),.24+.05*k,'ph_ring.png',ringing(-.1));lights_u();s=.030*math.exp(-u*5)*on;look((K(t,(0,.0),(B,.03),(B+.45,.0))+s*math.sin(u*70),-.12,K(t,(0,.46),(B,.50),(B+.45,.62))+s*math.cos(u*83)),K(t,(0,1.42),(B,1.24),(B+.40,1.72),(2.7,1.60)),3.0,K(t,(0,10),(2.7,4)),8,9,.25)
def water(LV,sw=1.):
    n=150;x=np.linspace(-3.2,3.2,n);y=np.linspace(-4,.52,n);X,Y=np.meshgrid(x,y);q=NOW*2.6;Z=LV+sw*(.010*np.sin(X*9+Y*4+q)+.008*np.sin(Y*13-X*5-q*1.3)+.006*np.sin(X*21+Y*17+q*1.7))
    for cx,cy,a,k in((-.05,-.15,.020,38),(.0,.50,.028,30),(.55,-.75,.012,44)):d=np.hypot(X-cx,Y-cy);Z+=a*np.cos(d*k-NOW*11)*np.exp(-d*3.2)
    i,j=np.meshgrid(np.arange(n-1),np.arange(n-1),indexing='ij');a=(i*n+j).ravel();me=bpy.data.meshes.new('w');me.from_pydata(np.stack([X,Y,Z],2).reshape(-1,3).tolist(),[],np.stack([a,a+1,a+n+1,a+n],1).tolist());m,t,b=mat('flood');b.inputs['Base Color'].default_value=(*lin('#7fc4d8'),1);b.inputs['Roughness'].default_value=.04;b.inputs['Transmission Weight'].default_value=.82;b.inputs['IOR'].default_value=1.2;sm(obj('w',me,m))
def duck(loc,rz,k=1.25):
    ye=pl('duck','#ffd21f',.3,.6);e=bpy.data.objects.new('dk',None);C.objects.link(e);ball(.075,(0,0,.035),ye,(1.25,.95,.75),40,e);ball(.048,(-.055,0,.115),ye,(1,1,1),32,e);ball(.020,(-.105,0,.108),pl('beak','#ff7a1a',.4,.3),(1.3,1,.55),20,e);[ball(.007,(-.088,s*.026,.128),pl('eyeb','#0a0a0a',.1,1),(1,1,1),12,e) for s in(-1,1)];ball(.03,(.09,0,.075),ye,(1,.7,1),20,e);e.location=loc;e.rotation_euler=(.06+wob(.9,.08),-.10+wob(.7,.09),rz);e.scale=(k,)*3
def floats(LV):
    po=metal('pot','#d7dbe0',.15);q=lathe([(0,.10),(.005,.115),(.13,.12),(.135,.126),(.13,.112),(.012,.105),(.010,.002)],72,po,'pot');q.data.transform(Matrix.Rotation(-pi/2,4,'Y'));q.location=(-.58+wob(.25,.03),-.70,LV-.05+wob(.8,.012));q.rotation_euler=(.35+wob(.6,.06),.25,NOW*.3);sw=wood_mat('chair',1.2,1.);box(.36,.36,.03,(.78,.10+wob(.3,.02),LV+.10+wob(.7,.012)),sw,.008).rotation_euler=(.35,.5+wob(.5,.05),.6)
    ld=lathe([(0,.002),(.004,.115),(.010,.118),(.012,.08),(.014,.002)],64,pl('plate','#f7f4ea',.15,.6),'plate');ld.data.transform(Matrix.Rotation(-pi/2,4,'Y'));ld.location=(-.20+wob(.2,.04,1),-1.05,LV+.004+wob(.9,.008));ld.rotation_euler=(.05,.06,0)
def ring_float(par):                                             # striped swim ring round the waist
    bpy.ops.mesh.primitive_torus_add(major_radius=.255,minor_radius=.085,major_segments=96,minor_segments=32);o=sm(bpy.context.object);o.data.materials.append(pl('ra','#f4f1ea',.3,.6));o.data.materials.append(pl('rb','#e2553f',.3,.6));o.parent=par
    for f in o.data.polygons:f.material_index=int((math.atan2(f.center.y,f.center.x)+pi)/(2*pi)*12)%2
    o.location=(0,0,.045);o.scale=(1,.92,1)
def flooded(t,t0,LV,cab=None,night=False):
    base('apartment',90,70,.5 if not night else .22,.15);kitchen(night,False,**(cab or {}));w=WAT();water(LV);floats(LV);jet((0,.82,1.12),4200,(0,-.25,3.3),.34,w,.60,6,.005,3.0,LV);jet((0,.80,1.95),2600,(0,-.5,.2),.75,w,.75,7,.005,2.2,LV);sun_in(110 if not night else 70)
def splash(t):                                                   # the worst one, proudly
    flooded(t,2.55,.40);b=abs(wob(1.4,.02));R_=who(DALE,(0,-.15,.86+b),(0,wob(1.4,.05),.05),lh=(-.46,-.18,.50+wob(2.8,.03)),le=(-.40,.02,.36),lg=.9,rh=add((.42,-.20,.92),0,0,wob(2.8,.05)),re=(.42,.02,.52),rg=.95,rp=(0,-1,0),lp=(0,0,-1),head=(-.06,wob(1.4,.10),-.05),look=(0,.05),lid=.35,brow=(1.,0));q=wrench(metal('wst','#c9ced6',.2),.34);q.parent=R_;q.location=add((.42,-.22,1.02),0,0,wob(2.8,.05));q.rotation_euler=(0,-1.45+wob(2.8,.12),.2)
    duck((.46-.12*(t-2.55),-.75,.405),.5);look((0,-.1,1.10),K(t,(2.55,1.95),(3.7,1.62)),3.6,K(t,(2.55,-12),(3.7,-3)),6,4,.2)
def isWalt(t):
    base('apartment',90,70,.7,.15);kitchen();st=metal('wst','#c9ced6',.2);k=out(seg(t,3.66,4.2));R_=who(WALT,(0,-.35,.84),(0,0,.10*(1-k)),lh=(-.30,-.10,.10),le=(-.42,.02,.36),lg=.7,lp=(1,0,0),rh=(.36,-.30,.56+.05*k),re=(.44,-.04,.40),rg=.95,rp=(-1,0,0),head=(-.02,0,.05*(1-k)),look=(0,0),lid=.70,brow=(K(t,(4.3,.3),(4.5,1.2),(4.9,.7)),.1),mouth='smile');q=wrench(st,.34);q.parent=R_;q.location=(.36,-.33,.66);q.rotation_euler=(0,-1.45+6.28*out(seg(t,3.7,4.6)),.2);sun_in();look((0,-.4,K(t,(3.66,1.32),(5.2,1.42))),K(t,(3.66,1.62),(5.2,1.20)),3.2,K(t,(3.66,8),(5.2,0)),4,2.4,-.1)
def sandw(t):                                                    # one hand on the pipe, water stops, sandwich comes up
    base('apartment',90,70,.55,.15);kitchen();w=WAT();pipework(0);g=E3(t,5.55,6.02);s=E3(t,7.05,7.6);bite=E3(t,8.05,8.35)
    R_=who(WALT,(-.10,.28,.13),(.10,.05,.06),rh=K(t,(5.5,(.62,-.42,.60)),(6.05,(.40,-.32,.32))),re=(.52,-.10,.40),rg=K(t,(5.6,.1),(6.05,.95)),rp=(-1,0,0),lh=K(t,(7.0,(-.30,-.42,.16)),(7.6,(-.20,-.42,.66)),(8.05,(-.20,-.42,.66)),(8.35,(-.05,-.30,.80))),le=(-.42,-.12,.34),lg=.45,lp=(0,.3,-1) if s<.1 else (0,1,.2),head=K(t,(5.2,(.10,.08,.24)),(6.3,(.10,.08,.24)),(6.7,(0,0,.04)),(7.1,(0,0,.04)),(7.5,(.04,-.06,-.16))),look=K(t,(6.3,(.6,-.5)),(6.6,(0,0)),(7.1,(0,0)),(7.4,(-.5,-.2))),lid=.66,brow=(K(t,(6.4,.2),(6.7,1.1)),.1),mouth='smile',**SIT)
    P=(.34,-.01,.45);jet(P,1500,(.05,-.75,1.05),.34,w,.62,1,.0036,te=6.0);jet(P,2600,(1.25,-.15,.75),.30,w,.55,2,.0038,te=6.0);jet(P,1300,(-.75,.15,1.5),.22,w,.45,4,.0036,te=6.0);puddle(w,.8)
    if s>.02:h=K(t,(7.0,(-.30,-.42,.16)),(7.6,(-.20,-.42,.66)),(8.05,(-.20,-.42,.66)),(8.35,(-.05,-.30,.80)));sandwich(R_,add(h,.03,-.06,.07),(.25,0,.2))
    lights_u();look((K(t,(5.2,.16),(6.5,.10),(7.6,-.08)),-.1,K(t,(5.2,.52),(6.8,.56),(8.9,.78))),K(t,(5.2,1.25),(6.6,1.20),(8.9,1.02)),3.0,K(t,(5.2,16),(8.9,-12)),7,7,.1)
def isDale(t):
    base('apartment',90,70,.7,.15);kitchen(open_=False,cab='#6f9a78',wall='#ffdf9e',f2c='#c8674f');k=out(seg(t,8.98,9.5));h=wob(3.2,.09);R_=who(DALE,(K(t,(8.98,.7),(9.45,0)),-.35,.84),(0,(1-k)*-.25,.0),lh=(-.44+h,-.18,.92),le=(-.42,.0,.50),lg=.05,lp=(0,-1,0),rh=(.36,-.26,.42),re=(.42,.02,.30),rg=.95,rp=(0,-1,0),head=(-.05,.08,0),look=(0,.02),lid=.42,brow=(1.1,0));q=wrench(metal('wst','#c9ced6',.2),.34);q.parent=R_;q.location=(.36,-.29,.36);q.rotation_euler=(0,1.45,.2);sun_in();look((0,-.4,K(t,(8.98,1.22),(10.5,1.36))),K(t,(8.98,1.72),(10.5,1.28)),3.2,K(t,(8.98,-9),(10.5,0)),4,2.4,-.1)
def tap(t):                                                      # one dripping tap, one very big fix
    base('apartment',90,70,.65,.15);kitchen(open_=False,cab='#6f9a78',wall='#ffdf9e',f2c='#c8674f');w=WAT();wt=pl('top2','#f6f4ee',.16,.5);cb=pl('cab2','#6f9a78',.35,.35);box(3.2,.40,.05,(0,-.50,.90),wt,.008);box(3.2,.34,.88,(0,-.48,.44),cb,.01);box(.62,.10,.24,(0,-.705,.83),pl('snk','#fbfbf8',.18,.6),.025)
    P=12.50;cr=metal('chr','#dfe5ea',.08);cyl(.045,.02,(0,-.50,.935),cr,40,.004);cyl(.026,.16,(0,-.50,1.01),cr,40,.004);sh=wob(17,.004)*seg(t,11.3,12.4);hd=bpy.data.objects.new('hd',None);C.objects.link(hd);q=tube([(0,0,.0),(0,0,.09),(-.04,-.02,.14),(-.12,-.04,.14),(-.16,-.05,.09)],[.020,.020,.019,.018,.017],cr,hd);cyl(.030,.03,(0,0,.0),cr,6,.004).parent=hd;f=max(0,t-P);hd.location=(sh-.35*f,-.50-.1*f,1.10+max(0,3.6*f-3.6*f*f));hd.rotation_euler=(0,-7*f,3*f)
    d=(t*2.1)%1
    if t<P-.3:ball(.012,(-.16,-.55,1.18-.30*d*d),w,(1,1,1.35),20)
    tw=wob(2.4,.45)*seg(t,11.2,11.4)*(t<P);lean=E3(t,P,P+.22);R_=who(DALE,(.05,-.12,.84),(-.20*lean,0,0),lh=K(t,(P,(-.24,-.30,.30)),(P+.2,(-.50,-.20,.80))),le=(-.40,.0,.34),lg=.3,rh=K(t,(P,(.19+.02*tw,-.40+.04*tw,.29)),(P+.2,(.46,-.20,.84))),re=(.42,-.05,.38),rg=.95,rp=(0,-.3,-1),head=K(t,(10.6,(.28,-.05,-.12)),(P,(.32,.05,-.05)),(P+.18,(-.22,0,0))),look=K(t,(11.2,(-.5,-.6)),(11.5,(-.1,-.65)),(P,(-.1,-.65)),(P+.15,(0,.35))),lid=K(t,(P,.56),(P+.1,.02)),brow=(K(t,(P,.1),(P+.1,1.6)),K(t,(P,.5),(P+.1,-.4))),mouth='smile' if t<P else 'open')
    q=wrench(metal('wst','#c9ced6',.2),.30);q.parent=R_;q.location=add(K(t,(P,(.10+.01*tw,-.40+.02*tw,.29)),(P+.2,(.46,-.22,.94))));q.rotation_euler=(0,-1.4*E3(t,P,P+.2),pi+tw*.5)
    if t>P:jet((0,-.50,1.10),3000,(0,-.05,3.9),.26,w,.62,6,.0052,3.0,.93,tb=P);jet((0,-.50,1.10),1800,(0,-.3,1.8),.95,w,.7,7,.005,3.0,.93,tb=P)
    sun_in(110);look((-.02,-.45,K(t,(10.5,1.25),(P,1.32),(13.4,1.40))),K(t,(10.5,1.0),(P-.1,1.08),(P+.45,1.60)),3.2,K(t,(10.5,-14),(13.4,4)),5,4,-.05)
def deep(t):
    L=.80;flooded(t,0,L,dict(cab='#6f9a78',wall='#ffdf9e',f2c='#c8674f'));b=wob(.9,.03);R_=who(DALE,(wob(.35,.05),-.25,.80+b),(wob(.9,.05),wob(.7,.07),.10),lh=(-.48,-.18,.66),le=(-.42,.0,.38),lg=.05,lp=(0,-1,0),rh=(.48,-.18,.66),re=(.42,.0,.38),rg=.05,rp=(0,-1,0),head=(-.05,.12,.05),look=(0,.05),lid=.40,brow=(1.1,-.3),mouth='smile');ring_float(R_);duck((K(t,(13.4,.80),(15.1,.36)),-.85,L+.005),.25,1.5)
    s=box(.50,.02,.30,(.66,1.04,1.40),pl('sg','#2B3BE5',.35,.4),.02);text('6 FT',.17,(.66,1.02,1.40),pl('sgt','#ffffff',.5,0,.3));look((0,-.2,1.24),K(t,(13.4,1.45),(15.1,1.80)),3.6,K(t,(13.4,8),(15.1,-4)),7,4,.2)
LK=dict(cab='#7a6bb0',wall='#ffe2b8',f2c='#5b77a8')
def lopez(t):                                                    # her kitchen sprays, she calls Walt first
    base('apartment',90,70,.6,.15);kitchen(open_=False,**LK);w=WAT();jet((0,.82,1.12),3600,(.1,-.35,3.0),.32,w,.62,6,.005,3.0,.02);jet((0,.82,1.12),1600,(.8,-.6,1.6),.4,w,.7,7,.005,3.0,.02);puddle(w,1.5);t0=15.10
    if t<20:k=E3(t,16.35,16.75);R_=who(LOPEZ,(0,-.35,.82),(0,wob(1.6,.03),.05),lh=K(t,(15.1,(-.42,-.18,.86)),(15.7,(-.36,-.20,.96)),(16.3,(-.44,-.20,.70))),le=(-.42,.02,.46),lg=.08,lp=(0,-1,0),rh=K(t,(16.3,(.16,-.42,.50)),(16.75,(.200,-.085,.905))),re=(.42,-.04,.42),rg=.62,rp=(-1,0,0) if k>.5 else (0,.6,-1),head=K(t,(15.1,(-.05,0,.35)),(15.75,(-.05,0,.35)),(16.1,(.18,.05,.05)),(16.4,(.18,.05,.05)),(16.8,(-.04,.12,.08))),look=K(t,(15.8,(.5,.1)),(16.1,(.1,-.6)),(16.4,(.1,-.6)),(16.8,(-.1,.1))),lid=.34,brow=(1.2,-.9),mouth='open' if t<16.3 else talk());a=K(t,(16.3,(.155,-.45,.56)),(16.75,(.190,-.095,.935)));r=K(t,(16.3,(-.7,0,.1)),(16.75,(.1,.18,1.45)))
    else:k=E3(t,25.05,25.35);R_=who(LOPEZ,(0,-.35,.82),(0,0,-.05),lh=(-.34,-.12,.10),le=(-.44,.04,.36),lg=.7,lp=(1,0,0),rh=K(t,(24.7,(.200,-.085,.905)),(24.95,(.16,-.42,.52)),(25.3,(.16,-.42,.52)),(25.6,(.200,-.085,.905))),re=(.42,-.04,.42),rg=.62,rp=(-1,0,0),head=K(t,(24.55,(-.04,.12,.08)),(24.9,(.16,.0,.05)),(25.35,(.16,0,.05)),(25.65,(-.02,.10,.05))),look=K(t,(24.6,(-.3,.5)),(24.9,(.1,-.6)),(25.35,(.1,-.6)),(25.6,(0,.05))),lid=.55,brow=(.2,.7),mouth='flat');a=K(t,(24.7,(.190,-.095,.935)),(24.95,(.155,-.45,.58)),(25.3,(.155,-.45,.58)),(25.6,(.190,-.095,.935)));r=K(t,(24.7,(.1,.18,1.45)),(24.95,(-.7,0,.1)),(25.3,(-.7,0,.1)),(25.6,(.1,.18,1.45)))
    p=phone('ph_ring.png',1.2,1.15);p.parent=R_;p.location=a;p.rotation_euler=r;sun_in(105)
    if t<20:look((0,-.35,K(t,(15.1,1.14),(18.1,1.30))),K(t,(15.1,1.62),(18.1,1.22)),3.4,K(t,(15.1,-10),(18.1,2)),5,3.2,-.05)
    else:look((0,-.35,1.36),K(t,(24.55,1.22),(25.9,1.10)),3.4,K(t,(24.55,10),(25.9,5)),4,3.2,-.05)
def tools(t):                                                    # phone, then toolbox, then the legs under the sink: one long pull back
    base('apartment',90,70,.55,.15);kitchen();rz=.24;L=(-.20,-1.0,0);box_phone(L,rz,'ph_ring.png',ringing(18.45))
    if t>19.6:
        pat=[(20.9,0),(21.3,1),(21.6,0),(21.9,1),(22.2,0),(22.9,0),(23.2,1),(23.45,0),(23.7,1),(23.95,0)];p=K(t,*pat);x=K(t,(20.5,-.36),(22.9,-.40),(23.3,-.50));R_=who(WALT,(.30,.22,.15),(-pi/2,0,-.03),knees=[(-.12,.02+.02*wob(1.1,1),-.40),(.13,.16+.03*wob(1.3,1),-.36)],feet=[(-.15,-.02,-.80),(.17,-.05,-.72)],toe=(wob(1.3,.25),1,0),lh=(x,-.10*p*1.6+.10,-.36),le=(-.40,.03,.10),lg=.10,lp=(0,1,0),rh=(.10,-.30,.50),re=(.35,-.10,.40),rg=.8)
    lights_u(2);z=K(t,(18.05,.41),(19.2,.41),(21.4,.32),(24.0,.40));look((K(t,(18.05,-.24),(19.2,-.24),(21.4,-.16),(23.6,.05)),K(t,(19.2,-1.04),(23.6,-.45)),z),K(t,(18.05,.40),(19.3,.36),(21.4,.98),(23.8,1.72)),K(t,(19.2,2.2),(23.6,3.0)),K(t,(18.05,14),(21.4,9),(24.5,2)),K(t,(19.2,6),(23.6,13)),K(t,(19.2,4),(21.4,9)),0)
def pick(t):
    base('apartment',90,70,.7,.15);kitchen(open_=False,cab='#2f8f88',wall='#ffc7b0',f2c='#d59b3a');P=26.15;R_=who(DALE,(0,-.35,.84),(0,K(t,(P,.06),(P+.4,-.06)),0),lh=K(t,(P,(-.36,-.20,.12)),(P+.45,(-.44,-.18,.80))),le=(-.42,.02,.40),lg=.10,lp=(0,-1,0),rh=K(t,(25.85,(.36,-.30,.30)),(P,(.36,-.30,.24)),(P+.32,(.185,-.075,.945))),re=(.42,-.05,.50),rg=.62,rp=(-1,0,0),head=K(t,(P,(.12,.0,-.10)),(P+.35,(-.06,.12,.08))),look=K(t,(P,(.5,-.6)),(P+.3,(0,.03))),lid=.36,brow=(K(t,(P,.4),(P+.3,1.2)),0),mouth='smile' if t<P+.2 else 'open');a=K(t,(25.85,(.36,-.34,.36)),(P,(.36,-.34,.30)),(P+.32,(.178,-.085,.985)));p=phone('ph_ring.png',1.2,1.15);p.parent=R_;p.location=a;p.rotation_euler=K(t,(P,(-.4,wob(20,.1),.1)),(P+.32,(.1,.18,1.45)));arcs(p,t<P);sun_in(105);look((0,-.35,1.30),K(t,(25.85,1.50),(27.1,1.26)),3.3,K(t,(25.85,-8),(27.1,2)),4,3,-.05)
def dinner(t):
    base('apartment',90,70,.6,.15);kitchen(open_=False,cab='#2f8f88',wall='#ffc7b0',f2c='#d59b3a');c1,c2=pl('c1','#e2553f',.8),pl('c2','#f7f2e6',.8);box(1.9,.62,.04,(0,-.72,.74),c2,.006)
    for i in range(-9,10):
        for j in range(6):
            if (i+j)%2:box(.1,.1,.006,(i*.1,-.97+j*.1,.763),c1,.001)
        if i%2:box(.1,.006,.46,(i*.1,-1.033,.53),c1,.001)
    box(1.9,.004,.46,(0,-1.030,.53),c2,.001);wp=pl('plate','#f7f4ea',.15,.6);q=lathe([(0,.002),(.004,.10),(.022,.155),(.026,.153),(.010,.10),(.008,.002)],64,wp,'plate');q.data.transform(Matrix.Rotation(-pi/2,4,'Y'));q.location=(-.10,-.80,.768);r=np.random.default_rng(4);sp=pl('spag','#f3cf6b',.45)
    for i in range(26):a=np.cumsum(r.uniform(.5,1.1,7));R0=r.uniform(.02,.10,7);tube([(-.10+R0[k]*math.cos(a[k]),-.80+R0[k]*math.sin(a[k]),.79+.05*(1-R0[k]/.12)+r.uniform(0,.012)) for k in range(7)],[.0055]*7,sp,None,3)
    ball(.045,(-.10,-.80,.845),pl('sauce','#c8321f',.3,.5),(1.2,1.2,.55),24);[ball(.022,(-.10+x,-.80+y,.868),pl('meat','#6e3b22',.6),(1,1,1),18) for x,y in((-.02,.01),(.03,-.01),(.0,.035))];cd_=pl('cand','#fbf8ef',.5);cyl(.016,.20,(.42,-.72,.86),cd_,24,.003);ball(.014,(.42,-.72,.985),pl('flame','#ffb347',.5,0,18),(.8,.8,1.7+wob(6,.2)),16);lamp('POINT',2,(.42,-.72,1.02),(0,0,0),(1,.7,.35),shadow_soft_size=.03)
    b=K(t,(27.05,0.),(27.55,1.),(28.2,.55));h=(-.30+.17*b,-.42,.42+.42*b);R_=who(DALE,(0,-.22,.47),(0,.04,.05),lh=h,le=(-.42,-.10,.36),lg=.9,lp=(0,.4,-1),rh=(.185,-.075,.945),re=(.40,-.06,.60),rg=.62,rp=(-1,0,0),head=(-.02,.10,.06),look=(0,.0),lid=.42,brow=(.9,0),mouth=talk());ear(R_);fk=metal('fk','#d7dbe0',.15);q=cyl(.006,.20,add(h,.05,-.02,.05),fk,16,.001,(0,1.0,0));q.parent=R_;q=ball(.026,add(h,.13,-.03,.10),sp,(1.2,1,1),16);q.parent=R_;tube([add(h,.13,-.03,.09),add(h,.13+wob(2,.01),-.03,.02),add(h,.12+wob(2,.02),-.03,-.05)],[.005]*3,sp,R_,3)
    sun_in(90);look((0,-.5,1.17),K(t,(27.05,1.50),(28.2,1.30)),3.2,K(t,(27.05,-8),(28.2,4)),7,3.6,0)
def shower(t):
    base('apartment',90,70,.8,.15);w=WAT();T1=[pl(f't{i}',c,.12,.7) for i,c in enumerate(('#bfe0e6','#aad3dc','#d3ecef'))];r=np.random.default_rng(8);box(4,.1,4,(0,.42,1.6),pl('gr','#f4f7f6',.8),.004)
    for j in range(24):
        for i in range(-9,10):box(.146,.014,.146,(i*.15,.365,.2+j*.15),T1[int(r.integers(3))],.006)
    cr=metal('chr','#dfe5ea',.08);tube([(.05,.36,2.42),(.05,.10,2.46),(.05,-.12,2.40)],[.014]*3,cr);q=lathe([(0,.02),(.03,.03),(.06,.11),(.075,.115),(.08,.002)],48,cr,'sh');q.data.transform(Matrix.Rotation(pi/2,4,'Y'));q.location=(.05,-.13,2.40)
    jet((.05,-.14,2.30),5200,(0,-.02,-1.3),.34,w,.62,3,.0042,2.6,.3);sk=DALE['skin'];R_=who(dict(DALE,top=sk,hat='beanie',hatc='#f6c61f',hairdo=None),(0,-.12,.80),(0,wob(1.1,.05),.05),lh=K(t,(28.2,(-.30,-.20,.96)),(28.6,(-.24,-.14,1.06)),(29.0,(-.32,-.20,.98)),(29.4,(-.24,-.14,1.06))),le=(-.44,.0,.66),lg=.35,lp=(1,0,0),rh=(.185,-.075,.945),re=(.40,-.06,.62),rg=.62,rp=(-1,0,0),head=(-.04,.10,.05),look=(0,.05),lid=.48,brow=(1.,0),mouth=talk());ear(R_);fo=pl('foam','#ffffff',.6,0,.12)
    for i in range(150):
        z=r.uniform(-.05,.70);a=r.uniform(-pi*1.02,.02);k=.175 if z<.5 else .15;ball(r.uniform(.028,.055),(k*math.cos(a)*1.02,.86*k*math.sin(a),z),fo,(1,1,1),14,R_)
    for i in range(34):a=r.uniform(-2.6,-.5);ball(r.uniform(.014,.030),(.13*math.cos(a),-.02+.15*math.sin(a),.735*1.06+.060+r.uniform(-.02,.02)-.03*abs(math.cos(a))*0),fo,(1,1,1),12,R_)
    ca,cb_=pl('cu1','#2B3BE5',.6),pl('cu2','#f4f1ea',.6)
    for i in range(16):x=.44+i*.05;cyl(.034,2.6,(x,-.42+.03*math.sin(i*1.9+NOW*1.5),1.35),ca if i%4<2 else cb_,20,.004)
    box(4,.09,1.02,(0,-.50,.49),pl('tub','#fbfbf8',.15,.7),.035)
    cyl(.012,3,(0,-.42,2.66),cr,20,.002,(0,pi/2,0));lamp('AREA',120,(-1.4,-2.0,2.9),(0,0,1.3),(1,.95,.88),size=1.1);lamp('AREA',30,(1.4,-1.5,1.6),(0,0,1.4),(.8,.9,1),size=.8);look((.03,-.15,1.52),K(t,(28.2,1.42),(29.5,1.24)),3.2,K(t,(28.2,7),(29.5,-3)),3,3.6,0)
def knee(t):
    flooded(t,0,.40,dict(cab='#6f9a78',wall='#ffdf9e',f2c='#c8674f'));R_=who(DALE,(-.05,-.15,.84),(0,.04+wob(.6,.02),.10),lh=add((-.52,-.16,.66),wob(1.7,.03),0,wob(2.2,.06)),rh=(.185,-.075,.945),le=(-.38,.02,.42),re=(.40,-.06,.64),lg=.12,rg=.62,lp=(0,-1,0),rp=(-1,0,0),head=(-.04,.10,.10),look=K(t,(30.6,(-.05,.05)),(30.9,(-.6,.35)),(31.5,(-.6,.35)),(31.75,(0,.05))),brow=(.9,.0),lid=.45,mouth=talk());ear(R_);duck((K(t,(29.5,.72),(32,.38)),-.72,.405),.5);look((0,-.1,1.06),K(t,(29.5,1.86),(32,1.55)),3.6,K(t,(29.5,6),(32,-6)),6,4,.2)
def booked(t):
    base('apartment',90,70,.7,.15);box(9,.1,6,(0,.9,2),pl('wall','#c9d8ea',.85),.01);wd=wood_mat('fl',1.3,.6);box(9,8,.05,(0,-2,-.03),wd,.002);bd=pl('bd','#f7f4ea',.6);box(1.44,.05,1.00,(0,.70,2.08),wood_mat('frm',.9,1),.012);box(1.36,.03,.92,(0,.672,2.08),bd,.006);box(1.36,.034,.20,(0,.668,2.44),pl('hd','#2B3BE5',.5),.006);tx=pl('tx','#ffffff',.5,0,.3);ik=pl('ik','#0B0C1A',.5);rd=pl('rd','#e0342c',.5,0,.15);text('THIS WEEK',.115,(0,.648,2.44),tx)
    for i,d in enumerate(('MON','TUE','WED','THU','FRI')):
        x=-.52+i*.26;box(.004,.004,.70,(x+.13,.654,1.98),pl('ln','#c8c2b2',.6),.001) if i<4 else 0;text(d,.085,(x,.652,2.26),ik);h=32.15+i*.30
        if t>h-.12:
            k=seg(t,h-.12,h);z=1+1.6*(1-k)**2;y=.64-.35*(1-k);e=bpy.data.objects.new('st',None);C.objects.link(e);e.location=(x,y,1.95);e.rotation_euler=(0,.35 if i%2 else .22,0);e.scale=(z,)*3;box(.25,.012,.115,(0,.008,0),rd,.004).parent=e;text('BOOKED',.060,(0,-.004,0),tx).parent=e
    j=max(0,.03*math.sin(pi*((t-32.15)%.30)/.30)) if t<33.6 else 0;R_=who(DALE,(0,-.05,.34+j),(0,wob(1.6,.05),0),rh=(.185,-.075,.945),re=(.40,-.06,.62),rg=.62,rp=(-1,0,0),lh=K(t,(33.3,(-.42,-.16,.62)),(33.6,(-.50,-.10,1.02))),le=(-.42,.0,.42),lg=K(t,(33.3,.1),(33.6,.9)),lp=(0,-1,0),head=(-.05,.10,.05),look=K(t,(33.3,(0,.5)),(33.6,(0,.02))),lid=.42,brow=(1.1,0),mouth=talk());ear(R_);lamp('AREA',150,(-1.9,-2.6,3.2),(0,.3,1.5),(1,.93,.82),size=1.1);lamp('AREA',40,(2.0,-1.8,2.0),(0,.2,1.4),(.75,.86,1),size=.9);look((0,.2,K(t,(31.95,1.72),(34.2,1.62))),K(t,(31.95,1.60),(34.2,1.78)),3.6,K(t,(31.95,6),(34.2,-3)),2,5,.1)
def van_set(warm=0):
    n0=set(bpy.data.objects);van();P_=[o for o in bpy.data.objects if o not in n0]
    for o in P_:
        if o.name.startswith('person') and o.parent is None:                                  # the sample frame's Walt goes, ours comes
            for q in [*o.children_recursive,o]:bpy.data.objects.remove(q)
            break
VS=dict(knees=[(-.14,-.40,.0),(.14,-.40,-.01)],feet=[(-.15,-.42,-.40),(.17,-.44,-.40)])
def quiet(t):                                                    # eleven missed calls, then the lonely van
    van_set();scr='ph_m1.png' if t<34.75 else 'ph_m2.png' if t<34.95 else 'ph_m3.png' if t<35.12 else 'ph_missed.png';R_=who(WALT,(0,.50,.60),(.06,0,.06),lh=(-.10,-.40,.20),rh=(.17,-.38,.27),le=(-.33,-.10,.26),re=(.36,-.06,.28),lg=.55,rg=.6,lp=(.6,.2,-1),rp=(-1,0,0),head=K(t,(36.6,(.30,.06,.16)),(37.1,(.10,.10,-.25))),look=K(t,(36.6,(.30,-.55)),(37.0,(-.5,-.1))),lid=.82,mouth='sad',brow=(.2,-1.5),**VS);p=phone(scr,1.1,1.7);p.parent=R_;p.location=(.115,-.445,.37);p.rotation_euler=(-.42,-.05,.10);sandwich(R_,(-.105,-.445,.285),k=1);k=E3(t,35.5,37.6);look((K(t,(35.5,.125),(37.6,0)),K(t,(35.5,.06),(37.6,.1)),K(t,(35.5,.955),(37.6,1.12))),.36*(2.9/.36)**k*(1-.05*seg(t,34.2,35.5)),K(t,(35.5,1.7),(37.6,4.8)),K(t,(34.2,-4),(37.9,5)),K(t,(35.5,20),(37.6,4)),K(t,(35.5,6),(36.5,3)),0)
def studio(t):                                                   # the best plumber against the one who answers
    base('studio',0,0,.10,.35);bd=pl('cyc','#f08a5d',.75);box(14,14,.1,(0,0,-.05),bd,.001);box(14,.1,9,(0,2.2,4),bd,.001);X=.47;u=pl('pl','#F2F0EA',.5,.2);go=pl('gold','#f5b52e',.25,1);ik=pl('ik','#0B0C1A',.5);H=.36
    for s,tx in((-1,'BEST'),(1,'ANSWERS')):box(.86,.70,H,(s*X,0,H/2),u,.02);text(tx,.155 if s>0 else .19,(s*X,-.354,H/2),ik)
    sw=E3(t,40.2,40.75);A_=40.95;W_=who(WALT,(-X,0,H+.84),(0,0,.08),1 and 0,lh=(-.20,-.36,.44),le=(-.42,-.08,.30),lg=.8,lp=(1,0,0),rh=(.20,-.36,.44),re=(.42,-.08,.30),rg=.8,rp=(-1,0,0),head=K(t,(40.3,(-.03,0,.0)),(40.7,(.02,.0,.42)),(41.3,(.02,.0,.42)),(41.7,(.10,.05,.10))),look=K(t,(40.2,(0,.02)),(40.5,(.6,0)),(41.3,(.6,.1)),(41.7,(0,0))),lid=K(t,(40.3,.68),(40.7,.40),(41.6,.80)),brow=K(t,(40.3,(.8,.1)),(40.7,(1.2,-.5)),(41.6,(.2,-1.3))),mouth='smile' if t<40.4 else 'flat')
    tr=bpy.data.objects.new('tr',None);C.objects.link(tr);tr.parent=W_;tr.location=(0,-.40,.36);q=lathe([(0,.075),(.03,.075),(.04,.03),(.10,.022),(.13,.05),(.17,.095),(.27,.115),(.275,.108),(.18,.085),(.15,.002)],64,go,'cup');q.data.transform(Matrix.Rotation(-pi/2,4,'Y'));q.parent=tr;[tube([(s*.10,0,.25),(s*.165,0,.24),(s*.155,0,.17),(s*.085,0,.155)],[.010]*4,go,tr,6) for s in(-1,1)]
    D_=who(DALE,(X,0,H+.84),(0,wob(1.5,.05)*sw,-.05),2,lh=K(t,(40.8,(-.34,-.12,.14)),(41.2,(-.42,-.18,.90))),le=(-.40,.02,.42),lg=.12,lp=(0,-1,0),rh=K(t,(40.55,(.26,-.34,.36)),(40.9,(.185,-.075,.945))),re=(.42,-.05,.48),rg=.62,rp=(-1,0,0),head=K(t,(40.5,(.10,0,.10)),(40.9,(-.05,.10,.03))),look=K(t,(40.5,(.4,-.5)),(40.8,(0,.03))),lid=.42,brow=(K(t,(40.5,.4),(40.8,1.1)),0),mouth='smile' if t<40.8 else talk());p=phone('ph_ring.png',1.6,1.15);p.parent=D_;p.location=K(t,(40.55,(.26,-.38,.42)),(40.9,(.178,-.085,.985)));p.rotation_euler=K(t,(40.55,(-.35,wob(20,.08)*(t>39.6),.05)),(40.9,(.1,.18,1.45)));arcs(p,39.6<t<40.6)
    k=t-A_
    if k>-.45:
        z=2.86+(max(0,-k)/.45)**2*1.4+(.05*math.exp(-k*6)*math.sin(k*22) if k>0 else 0);e=bpy.data.objects.new('hs',None);C.objects.link(e);e.location=(X,-.05,z);e.rotation_euler=(0,.10*math.exp(-max(0,k)*2.5)*math.sin(max(0,k)*9),0);box(.84,.05,.30,(0,0,0),pl('hi','#2fbf71',.45,.3,.15),.03).parent=e;text('HIRED',.20,(0,-.030,-.004),pl('hw','#ffffff',.5,0,.5)).parent=e;[cyl(.006,3,(s*.34,0,1.6),u,12,.001).__setattr__('parent',e) for s in(-1,1)]
    for s,en in((-1,1-.88*sw),(1,.16+.84*sw)):lamp('SPOT',620*en,(s*X*1.1,-2.3,4.6),(s*X,0,1.3),(1,.93,.82),spot_size=.42,spot_blend=.35,shadow_soft_size=.12)
    lamp('AREA',150,(0,-4,2.4),(0,0,1.4),(.65,.75,1),size=2.2);[lamp('AREA',26,(s*2.0,1.2,2.6),(s*X,0,1.5),(.5,.6,1),size=.6) for s in(-1,1)];look((K(t,(38,-.10),(40.2,-.08),(40.9,.10)),0,K(t,(38,1.62),(42,1.72))),K(t,(38,2.10),(40.1,1.98),(42,1.98)),4.6,K(t,(38,-6),(42,5)),4,6,0)
def idea(t):                                                     # Walt decides, and the phone is switched to answered
    van_set();b=E3(t,43.05,43.35);on=t>45.12;tap_=K(t,(44.6,0.),(45.08,1.),(45.45,0.));R_=who(WALT,(0,.50,.60),(.06,0,.06),lh=K(t,(43.8,(-.10,-.40,.20)),(44.6,(-.06,-.52,.34)),(45.08,(.055,-.545,.375)),(45.5,(-.10,-.50,.28))),rh=(.17,-.38,.27),le=(-.33,-.14,.26),re=(.36,-.06,.28),lg=.55 if t<44 else .30,rg=.6,lp=(.6,.2,-1),rp=(-1,0,0),head=K(t,(43.0,(.28,.06,.10)),(43.35,(-.04,.04,.03)),(43.9,(-.04,.04,.03)),(44.4,(.24,.0,.12))),look=K(t,(43.0,(.3,-.55)),(43.3,(0,.10)),(43.9,(0,.05)),(44.2,(.3,-.55))),lid=K(t,(43.0,.82),(43.3,.45),(44,.62)),mouth='smile' if b>.5 else 'sad',brow=K(t,(43.0,(.2,-1.4)),(43.3,(1.4,.1))),**VS);p=phone('ph_missed.png' if t<43.9 else 'ph_on.png' if on else 'ph_off.png',1.1,1.7);p.parent=R_;p.location=(.115,-.445,.37+(.004 if tap_>.9 else 0));p.rotation_euler=(-.42,-.05,.10)
    if t<43.8:sandwich(R_,(-.105,-.445,.285),k=1)
    lamp('POINT',3.*b,(.12,-.35,1.15),(0,0,0),(.6,.68,1),shadow_soft_size=.06);k=E3(t,43.75,44.75);look((mix(.02,.125,k),mix(.1,.05,k),mix(1.30,.965,k)),mix(K(t,(42,1.30),(43.75,1.02)),.37,k)*(1+.10*E3(t,45.3,46.2)),mix(3.6,1.8,k),mix(6,-3,k),mix(4,20,k),mix(3,6,k),0)
def calm(t):                                                     # it rings, it is answered, it is booked, and he keeps working
    base('apartment',90,70,.7,.15);kitchen();w=WAT();pipework(1);tw=.5+.5*math.sin(2*pi*1.05*(t-48.4));R_=who(WALT,(-.10,.28,.13),(.10,.05,.06),lh=(.36,-.32,.18),le=(-.12,-.32,.24),lg=.85,lp=(1,0,0),rh=(.46+.02*tw,-.46+.04*tw,.24+.10*tw),re=(.54,-.14,.34),rg=.95,rp=(-1,0,0),head=K(t,(48.9,(.12,.08,.24)),(49.3,(-.03,-.04,-.02)),(50.2,(-.03,-.08,-.02))),look=K(t,(48.9,(.5,-.5)),(49.2,(0,0))),lid=.66,brow=(.9,.1),mouth='smile',**SIT);q=wrench(metal('wst','#c9ced6',.2),.30);q.parent=R_;q.location=(.44,-.36+.02*tw,.27+.05*tw);q.rotation_euler=(0,pi+.35-.35*tw,.55);a,b=47.30,47.98
    scr='ph_ring.png' if t<a else 'ph_ans.png' if t<b else 'ph_ok.png';p=box_phone((-.20,-1.0,0),.24,scr,46.3<t<a);pop=1+.05*sum(math.sin(pi*seg(t,z,z+.22)) for z in(a,b));p.scale=(pop,)*3;lights_u(3);k=E3(t,48.45,49.9);look((mix(-.24,-.02,k),mix(-1.04,-.12,k),mix(.41,.46,k)),mix(K(t,(46.2,.46),(48.4,.40)),1.42,k),mix(2.2,3.0,k),mix(10,4,k),mix(6,8,k),mix(5,9,k),mix(0,.25,k))
def night(t):
    van_set();r_=ringing(51.75);j=math.sin(2*pi*21*NOW) if r_ else 0;eat=K(t,(50.7,1.),(51.2,1.),(51.6,.5));h=(-.03-.10*(1-eat),-.33-.05*(1-eat),.50+.27*eat)
    R_=who(WALT,(-.12,.50,.60),(.06,0,.06),lh=h,le=(-.36,-.12,.36),lg=.45,lp=(0,1,.2),rh=(.22,-.36,.06),re=(.40,-.04,.30),rg=.4,rp=(0,0,-1),head=K(t,(51.8,(.04,0,0)),(52.15,(.12,.05,.36)),(53.0,(.12,.05,.36)),(53.4,(-.04,.08,.04))),look=K(t,(51.75,(0,-.1)),(52.0,(.6,-.45)),(53.0,(.6,-.45)),(53.3,(0,.05))),lid=K(t,(52.9,.68),(53.3,.35)),brow=K(t,(52.9,(.7,.1)),(53.25,(1.6,.1))),mouth='smile',**VS);sandwich(R_,add(h,.03,-.06,.07),(.25,0,.2))
    p=phone('ph_dale.png' if r_ or t>51.75 else 'ph_on.png',1.7,2.0);p.location=(.47+.004*j,.36,.575+.155);p.rotation_euler=(-.18,.04*j,-.10);arcs(p,r_);lamp('POINT',1.2,(.47,.1,.85),(0,0,0),(.55,.62,1),shadow_soft_size=.06);k=E3(t,53.15,53.95);look((mix(.08,.47,k),mix(.1,.36,k),mix(1.16,.74,k)),mix(K(t,(50.7,1.75),(53.1,1.50)),.44,k),mix(4.0,2.0,k),mix(-5,4,k),mix(4,7,k),mix(3,5,k),0)
def karma(t):                                                    # Dale's own kitchen
    L=.86;flooded(t,0,L,dict(cab='#2f8f88',wall='#ffc7b0',f2c='#d59b3a'),True);R_=who(DALE,(wob(.35,.05),-.25,.84+wob(.9,.03)),(wob(.9,.06),wob(.7,.09),K(t,(54.4,-.25),(56.2,.25))),lh=add((-.46,-.18,.86),wob(2.6,.05),0,wob(3.1,.07)),le=(-.42,.0,.50),lg=.05,lp=(0,-1,0),rh=(.185,-.075,.945),re=(.40,-.06,.64),rg=.62,rp=(-1,0,0),head=(-.02,.06,.0),look=K(t,(55.2,(0,.05)),(55.4,(-.4,.6)),(55.8,(0,.05))),lid=.22,brow=(1.4,-1.4),mouth='sad' if math.sin(NOW*17)>.2 else 'open');ear(R_);ring_float(R_);duck((K(t,(54.4,-.75),(56.2,.30)),-.85,L+.005),2.8,1.5);look((0,-.2,1.26),K(t,(54.4,1.85),(56.2,1.45)),3.6,K(t,(54.4,-8),(56.2,4)),7,4,.2)
def hero(t):                                                     # the fix, held up to the camera
    base('apartment',90,70,.75,.15);kitchen(open_=False,**LK);k=out(seg(t,56.2,56.75));R_=who(WALT,(-.20,-.35,.84),(0,0,.06),lh=(-.34,-.12,.12),le=(-.46,.02,.36),lg=.7,lp=(1,0,0),rh=K(t,(56.2,(.30,-.30,.20)),(56.7,(.22,-.52,.44))),re=(.42,-.10,.26),rg=.65,rp=(-1,0,0),head=(-.02,.03,.05),look=(0,0),lid=.68,brow=(1.,.1),mouth='smile');p=phone('ph_ok.png',1.5,2.3);p.parent=R_;p.location=K(t,(56.2,(.24,-.36,.32)),(56.7,(.16,-.60,.56)));p.rotation_euler=(-.10,0,mix(.8,-.02,k));L_=who(LOPEZ,(.42,.05,.80),(0,wob(1.4,.03),-.12),3,lh=(-.14,-.30,.50),le=(-.40,-.06,.34),lg=.6,lp=(1,0,0),rh=add((.40,-.18,.92),wob(2.8,.07)),re=(.42,.0,.50),rg=.05,rp=(0,-1,0),head=(-.03,-.08,-.08),look=(-.1,.0),lid=.50,brow=(1.,0),mouth='smile');sun_in(115);look((K(t,(56.2,-.02),(58.4,.02)),-.4,1.24),K(t,(56.2,1.75),(58.4,1.42)),3.6,K(t,(56.2,8),(58.4,0)),4,6,0)
SHOTS=[(0,burst),(2.55,splash),(3.66,isWalt),(5.15,sandw),(8.98,isDale),(10.5,tap),(13.4,deep),(15.1,lopez),(18.05,tools),(24.55,lopez),(25.85,pick),(27.05,dinner),(28.2,shower),(29.5,knee),(31.95,booked),(34.2,quiet),(38.,studio),(42.,idea),(46.2,calm),(50.7,night),(54.4,karma),(56.2,hero)];CARD=58.35
def pose(t):
    global NOW;NOW=t;clear();[f for a,f in SHOTS if t>=a-1e-6][-1](t)
if __name__=='__main__':
    fr=[int(x) for x in A[4:]];sys.argv=[A[0],'x',A[1],A[2],A[3]]+[str(f/30) for f in fr];render(pose)
