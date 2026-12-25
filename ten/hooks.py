"""Trade openings. python3 hooks.py <name> <WxH> <spp> <outdir> t1 t2 ...   (t = seconds in the film, 0 to about 7.4)"""
from kit import *
def smooth(o):
    for p in o.data.polygons:p.use_smooth=True
    return o
# ---------------------------------------------------------------- HVAC: a big thermometer climbs past 100 F and bursts
def hvac():
    HIT=2.75;env('park',150,2,80,.95,.75,rot=40,sun=(5.2,(-1.3,-1.6,2.2),(1,.86,.66)),exp=.0)
    W=wood_mat('wood',.9);table(W);en=plain('enamel','#fff0d2',.28,coat=.6,var=.10,sc=9);bk=plain('ink','#15161f',.5);rd=plain('red','#d3151b',.25);br=metal('brass','#c99a4a',.16)
    b=box(.23,.026,.66,(0,.03,.372),en,.012);box(.25,.02,.68,(0,.043,.372),wood_mat('frame',.5,2),.014);box(.27,.12,.034,(0,.03,.017),wood_mat('foot',.5,2),.008)
    Z=lambda f:.175+(f-70)*.0083
    for f in range(70,122,2):
        big=f%10==0;m=rd if f>=100 else bk
        for sx in(-1,1):box(.030 if big else .016,.002,.0036 if big else .0022,(sx*(.041 if big else .034),.0165,Z(f)),m,.0004)
        if big:text(str(f),.030,(-.083,.0162,Z(f)),m)
    text('°F',.030,(.083,.0162,Z(116)),bk);text('SHADE TEMP',.0155,(0,.0162,.066),bk)
    for z in(.165,.625):cyl(.025,.012,(0,0,z),br)
    G=juice('glass','#ffffff',1.);G.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.45
    R0,B0=.0165,.036;pr=[(.098+B0*(1-math.cos(a)),B0*math.sin(a)+.0004) for a in np.linspace(0,2.62,12)]+[(z,R0) for z in np.linspace(.17,.62,24)]+[(.62+R0*math.sin(a),R0*math.cos(a)+.0004) for a in np.linspace(.15,1.55,7)]
    sh=shell(pr,28,150,G,.0012,3);whole=shell(pr,48,1,G,.0012,3)
    liq=empty('liq');LM=plain('red liquid','#d8101a',.3,em=.35);JM=juice('drops','#d10a12',.35);jet=empty('jet');n=5200;r=np.random.default_rng(2);z0=r.uniform(.10,.64,n);a=r.uniform(0,2*pi,n);sp=r.gamma(2.,.30,n)*(1+.8*(z0<.18));v=np.stack([np.cos(a)*sp,np.sin(a)*sp*.8-.25,r.normal(.25,.35,n)],1);P0=np.stack([np.cos(a)*.012,np.sin(a)*.012,z0],1);rr=r.gamma(1.5,.0011,n)+.0005
    k=[(V((c.x*22*(1+q.random()),c.y*20-.35*q.random(),(q.random()-.35)*.9)),V(q.normal(size=3)).normalized(),q.uniform(8,30)) for q in(np.random.default_rng(4),) for _,c in sh]
    def pose(t):
        f=78+40.5*(1-(1-cl(t/HIT))**1.0)*(.55+.45*cl(t/HIT)) if t<HIT else 118.5;lv=Z(f)+.0025*math.sin(t*31)*cl(t/HIT);hit=t>=HIT;s=slowmo(t,HIT)
        if not hit:
            q=[(z,x-.0022) for z,x in pr if z<lv and x>.004]+[(lv,R0-.0022),(lv+.0015,.004)];me=liq.data;vs=[(x*math.cos(2*pi*j/40),x*math.sin(2*pi*j/40),z) for z,x in q for j in range(40)];m2=bpy.data.meshes.new('l');m2.from_pydata(vs,[],[(i*40+j,i*40+(j+1)%40,i*40+40+(j+1)%40,i*40+40+j) for i in range(len(q)-1) for j in range(40)]+[tuple(range(40))[::-1],tuple(range(len(vs)-40,len(vs)))]);m2.update();m2.polygons.foreach_set('use_smooth',[True]*len(m2.polygons));m2.materials.append(LM);liq.data=m2;bpy.data.meshes.remove(me)
        show([liq,whole[0][0]],not hit);show([o for o,_ in sh]+[jet],hit);whole[0][0].matrix_world=Matrix.Translation(whole[0][1])
        if hit:
            for (o,c),(vv,ax,w) in zip(sh,k):fly(o,Matrix(),c,vv,ax,w,s*.9,1.5,.004)
            P=P0+v*s;P[:,2]-=1.5*s*s;ok=(P[:,2]>.002)&((P[:,1]<.016)|(abs(P[:,0])>.13));drops(jet,P[ok],rr[ok],JM,v[ok])
        jit=.0025*cl((t-1.6)/1.1)*math.sin(t*95) if not hit else math.exp(-(t-HIT)*7)*.008*math.sin(t*90);look((jit,0,.345+.03*seg(t,0,HIT)),.60-.12*io(t/HIT)+.13*out((t-HIT)/1.6),1.5,-16+9*seg(t,0,7),7,2.4)
    return pose
# ---------------------------------------------------------------- Plumbing: the gauge climbs, joints leak, the pipe blows
def pipe():
    HIT=3.0;env('warehouse',60,-2,75,.55,.75,rot=120,exp=.35,area=(20,(-1.1,-1.2,1.3),(0,0,.3),.6))
    wl=plain('wall','#a9b7bd',.75,bump=.9,sc=14,var=.5);w=box(3,.05,3,(0,.16,.5),wl,.004)
    cu=metal('copper','#c8703a',.16);br=metal('brass','#c9a14e',.15);st=metal('steel','#c9ccd2',.2);hz=lambda x,r,l,m,bev=.002:cyl(r,l,(x,0,.30),m,64,bev,(0,pi/2,0))
    hz(-.40,.021,.78,cu);R=hz(.42,.021,.74,cu);J1,J2=hz(-.19,.027,.05,br,.004),hz(.19,.027,.05,br,.004)
    for x in(-.205,-.175,.175,.205):hz(x,.0295,.007,br)
    T=hz(0,.028,.12,br,.006);nk=cyl(.014,.07,(0,0,.355),br);nt=cyl(.022,.02,(0,0,.345),br,6,.002)
    for x in(-.33,.33):box(.022,.17,.062,(x,.075,.30),st,.003)
    G0=bpy.data.objects.new('g',None);C.objects.link(G0);G0.location=(0,0,.455)
    fa=plain('face','#f6f4ee',.3,coat=.5);bk=plain('ink','#15161f',.5);rd=plain('red','#d3151b',.4);P=[]
    P+=[cyl(.078,.034,(0,0,0),br,96,.006,(pi/2,0,0)),cyl(.069,.004,(0,-.0165,0),fa,96,.001,(pi/2,0,0))]
    an=lambda p:math.radians(225-p*270/160)
    for p in range(0,161,5):
        a=an(p);big=p%20==0;L=.010 if big else .005;q=box(L,.001,.0022 if big else .0012,(math.cos(a)*(.062-L/2),-.0190,math.sin(a)*(.062-L/2)),rd if p>=120 else bk,.0002);q.rotation_euler=(0,-a,0);P.append(q)
        if big:P.append(text(str(p),.0125,(math.cos(a)*.0425,-.0190,math.sin(a)*.0425),rd if p>=120 else bk))
    P.append(text('PSI',.012,(0,-.0190,-.036),bk));nd=box(.056,.0016,.0034,(0,0,0),rd,.0005);hb=cyl(.007,.006,(0,-.022,0),bk,32,.001,(pi/2,0,0));P+=[nd,hb]
    bpy.ops.mesh.primitive_torus_add(major_radius=.0735,minor_radius=.0062,major_segments=96,minor_segments=20,location=(0,-.0185,0),rotation=(pi/2,0,0));rim=smooth(bpy.context.object);rim.data.materials.append(br);P.append(rim)
    for o in P:o.parent=G0
    WM=juice('water','#e6f4ff',.62);WM.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(.75,.9,1,1);WM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.10;wat=empty('w');r=np.random.default_rng(8)
    def emit(n,t0,t1,p,dr,sp,spr,rad):                 # water leaving point p from t0 to t1
        a=r.uniform(t0,t1,n);v=(np.array(dr)[None]+r.normal(0,spr,(n,3)));v*=(sp*r.uniform(.55,1.15,n)/np.linalg.norm(v,axis=1))[:,None];return a,np.repeat(np.array([p],'f'),n,0)+r.normal(0,.004,(n,3)),v,r.gamma(1.6,rad,n)+.0004
    E1=emit(1500,.9,8,(-.19,-.027,.31),(-.35,-1,.75),.75,.16,.0007);E2=emit(1800,1.7,8,(.19,-.024,.315),(.5,-.8,.9),.95,.18,.0008);E3=emit(16000,HIT,HIT+2.2,(0,0,.335),(0,-.30,1.5),2.3,.36,.0016);E4=emit(7000,HIT,HIT+2.2,(0,-.02,.30),(.0,-1,.25),1.5,.75,.0013)
    def flow(E,T,g=3.2):a,p,v,q=E;u=T-a;ok=(u>0);u=u[:,None];P=p+v*u;P[:,2]-=g*(u[:,0]**2);w=v-np.array([0,0,1.])*2*g*u;ok&=(P[:,2]>-.45)&(P[:,1]<.13);return P[ok],q[ok],w[ok]
    def pose(t):
        hit=t>=HIT;T=t if not hit else HIT+slowmo(t,HIT,.22,.13,.09);p=28+122*io(cl(t/HIT)*.5+.0)*2 if t<HIT else 156;p=20+136*(cl(t/HIT)**1.25)+(2.2*math.sin(t*37)+1.5*math.sin(t*61))*cl(t/HIT)
        a=an(cl(p,0,162));nd.location=(math.cos(a)*.020,-.0205,math.sin(a)*.020);nd.rotation_euler=(0,-a,0)
        sh=.0035*cl((t-1.2)/1.6) if not hit else .004*math.exp(-(t-HIT)*3);jx,jz=sh*math.sin(t*83),sh*math.sin(t*97+1);s=T-HIT if hit else 0
        G0.location=(jx+.10*s,-1.35*s,.455+jz+1.05*s-1.3*s*s);G0.rotation_euler=(.9*s,1.6*s,-.8*s);nk.location=(jx+.05*s,-.4*s,.355+jz+1.6*s) ;nt.location=(jx-.3*s,-.5*s,.345+jz+1.2*s)
        A=[flow(E,T if hit else t) for E in(E1,E2)]+([flow(E3,T),flow(E4,T)] if hit else []);P_,q,w=[np.concatenate(z) for z in zip(*A)];drops(wat,P_,q,WM,w,1.3)
        k=io(t/HIT);look((jx*.5,0,mix(.385,.40,k)+.05*out((t-HIT)/1.5)),.52-.17*k+.24*out((t-HIT)/1.5),1.5,12-8*seg(t,0,7),4,2.6)
    return pose
# ---------------------------------------------------------------- Electrical: bulbs pop one after another, which one survives
def bulbs():
    K=[.45,1.05,1.55,1.95,2.30];n=6;env('hall',300,6,60,.05,.035,rot=30,exp=.25)
    wl=wood_mat('wood',.45);table(wl,0,-1.2,.9);gl=juice('glass','#fff6e8',1.);br=metal('brass','#b98a3e',.18);bk=plain('black','#101015',.45);X=[-.40+.158*i for i in range(n)];Yy=[.30-.105*i for i in range(n)];Zc=.30;F=[]
    pr=[(-.058+.0009,.0008)]+[(-.028-.030*math.cos(a),.030*math.sin(a)) for a in np.linspace(.2,1.95,12)]+[(.012,.0165),(.024,.0138),(.034,.0132)]
    cr=[]
    for i in range(n):
        H=Matrix.Translation((X[i],Yy[i],Zc));fm=plain(f'fil{i}','#ffb45a',.5,em=30);cu=bpy.data.curves.new('f','CURVE');cu.dimensions='3D';cu.bevel_depth=.00055;sp=cu.splines.new('POLY');pts=[(.011*math.cos(q*pi)*(1 if 1 else 0),.004*math.sin(q*7*pi),-.030+.013*math.cos(q*5*2*pi)*1) for q in np.linspace(0,1,60)];sp.points.add(59)
        for p,c in zip(sp.points,pts):p.co=(*c,1)
        fo=bpy.data.objects.new('f',cu);C.objects.link(fo);cu.materials.append(fm);fo.matrix_world=H;so=cyl(.0145,.034,(X[i],Yy[i],Zc+.046),br,48,.002);so2=cyl(.019,.045,(X[i],Yy[i],Zc+.075),bk,48,.004);co=cyl(.0028,1.2,(X[i],Yy[i],Zc+.69),bk,16,.0005);lt=lamp('POINT',1.35,(X[i],Yy[i],Zc-.028),(0,0,0),(1,.68,.36),shadow_soft_size=.012)
        wh=shell(pr,48,1,gl,.0007,i+1);sh=shell(pr,26,46,gl,.0007,i+1) if i<n-1 else [];q=np.random.default_rng(i);k=[(V((c.x*30+q.normal(0,.15),c.y*30+q.normal(0,.15)-.15,(c.z+.03)*24+q.normal(0,.2))),V(q.normal(size=3)).normalized(),q.uniform(10,40)) for _,c in sh];F.append((H,fm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],lt,wh,sh,k,fo))
    SM=plain('spark','#ffb04a',.5,em=45);sk=empty('sk');rs=np.random.default_rng(3);sv=rs.normal(size=(n,170,3));sv/=np.linalg.norm(sv,axis=2,keepdims=True);sv*=rs.gamma(2.,.32,(n,170,1))
    def pose(t):
        Pp,Vv=[],[]
        for i,(H,em,lt,wh,sh,k,fo) in enumerate(F):
            h=K[i] if i<n-1 else 99;hit=t>=h;u=t-h;fl=1.
            if i==n-1 and t>2.4:fl=(.15+.85*abs(math.sin(t*23)*math.sin(t*9.7+1))) if t<3.5 else 1.15
            if not hit and h-t<.12:fl=1+5*(1-(h-t)/.12)
            if hit:fl=9*math.exp(-u*26)
            em.default_value=30*fl;lt.data.energy=1.35*fl;show([o for o,_ in wh],not hit);show([o for o,_ in sh],hit);fo.hide_render=hit and u>.25
            for o,c in wh:o.matrix_world=H@Matrix.Translation(c)
            if hit:
                s=slowmo(t,h,.10,.22,.06)
                for (o,c),(vv,ax,w) in zip(sh,k):fly(o,H,c,vv,ax,w,s,2.6,-Zc+.003)
                if u<.9:
                    p=np.array([X[i],Yy[i],Zc-.03])+sv[i]*s*1.5;p[:,2]-=2.*s*s;Pp.append(p);Vv.append(sv[i])
        if Pp:P=np.concatenate(Pp);drops(sk,P,np.full(len(P),.0011)*max(.05,1),SM,np.concatenate(Vv),4)
        else:drops(sk,np.zeros((0,3)),None,SM)
        k=io(seg(t,0,3.2));look((mix(-.06,.22,k),mix(.05,-.10,k),mix(.255,.262,k)),mix(.80,.43,k),1.7,mix(16,6,k),5,1.8,0)
    return pose
# ---------------------------------------------------------------- Roofing: wind strips a slate roof, how many tiles hold
def roof():
    env('sky',20,14,70,.42,.55,rot=200,sun=(2.4,(-1.8,-.9,1.6),(1,.93,.86)),exp=.05);PT=math.radians(38);B=Matrix.Rotation(PT,4,'X')
    dk=wood_mat('deck',.75);y=-.62
    while y<.75:o=box(2.2,.118,.02,(0,0,0),dk,.002);o.matrix_world=B@Matrix.Translation((0,y,-.016));y+=.122
    ms=[plain(f's{i}',c,.55,bump=.8,sc=30,var=.55) for i,c in enumerate(('#4a5160','#3d4452','#585f70','#454a5a'))];me=[]
    for m in ms:
        bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
        for v in bm.verts:v.co=V((v.co.x*.112,v.co.y*.150,v.co.z*.0075))
        bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.0018,segments=2,affect='EDGES');e=bpy.data.meshes.new('t');bm.to_mesh(e);bm.free();e.materials.append(m);me.append(e)
    r=np.random.default_rng(6);TL=[]
    for j in range(13):
        for i in range(-6,7):
            x=i*.116+(.058 if j%2 else 0)+r.normal(0,.0012);y=-.56+j*.092;o=bpy.data.objects.new('t',me[r.integers(4)]);C.objects.link(o);keep=(i,j) in((-1,5),(2,8),(1,3));TL.append((o,B@Matrix.Translation((x,y,.010))@Matrix.Rotation(math.radians(3.6),4,'X')@Matrix.Rotation(r.normal(0,.008),4,'Z'),keep,.45+(x+.75)*1.72+(.5-y)*.34+r.normal(0,.13),r.normal(size=4),r.uniform(.8,1.25)))
    TL2=sorted(q[3] for q in TL if not q[2]);cnt=lambda t:sum(1 for q in TL if q[2] or t<q[3]);import json;json.dump([cnt(i/30) for i in range(230)],open(D+'/roof_count.json','w'))
    leaf=plain('leaf','#7d5a22',.6);lv=empty('lv');rl=np.random.default_rng(1);lp=rl.uniform([-3.5,-1.0,-.2],[.6,.5,1.1],(260,3));lr=rl.gamma(2.,.0016,260)+.001
    def pose(t):
        T=t if t<3.3 else 3.3+(t-3.3)*.22
        for o,H,keep,h,w,sp in TL:
            if keep:o.matrix_world=H@Matrix.Rotation(.10*abs(math.sin(T*23+h*9))*seg(T,h,h+.4),4,'X');continue
            u=T-h;o.hide_render=u>1.5
            if u<=-.28:o.matrix_world=H;continue
            if u<0:q=(u+.28)/.28;o.matrix_world=H@Matrix.Translation((0,.075,0))@Matrix.Rotation(-(.10*math.sin(q*22)**2+.5*q**3),4,'X')@Matrix.Translation((0,-.075,0));continue
            p=H.translation+V((.55*u+1.9*u*u,(-.55-.2*w[0])*u-.5*u*u,(.95+.25*w[1])*u*sp-.55*u*u));o.matrix_world=Matrix.Translation(p)@Matrix.Rotation(u*(7+2*w[2]),4,V((w[3],1,.4*w[0])).normalized())@H.to_3x3().to_4x4()@Matrix.Rotation(-.6,4,'X')
        P=lp+np.stack([T*(1.9+.3*np.sin(lp[:,1]*9)),.05*np.sin(T*5+lp[:,0]*7),.06*np.sin(T*7+lp[:,0]*5)],1);drops(lv,P,lr,leaf,np.tile([.4,0,0.],(260,1)),3,0)
        k=io(seg(t,0,3.4));look((.0,0.02,.10),mix(.88,.74,k)-.05*seg(t,3.4,7),1.9,mix(-14,6,k),24,3.2)
    return pose
# ---------------------------------------------------------------- Dental: tooth dominoes run until one is missing
def teeth():
    env('lab',95,2,70,.75,.8,rot=60,exp=.12,area=(14,(-1.1,-.8,1.5),(0,0,0),.9));tb=plain('top','#1c2cb8',.16,coat=.7);box(3,3,.03,(0,.2,-.015),tb,.004)
    a=[]                                                   # one tooth: crown + cusps + two roots fused, then smoothed
    def ball_(p,s):bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=p,scale=s,segments=32,ring_count=20);a.append(bpy.context.object)
    ball_((0,0,.066),(.030,.0175,.024));ball_((0,0,.050),(.027,.0155,.022))
    for sx in(-1,1):
        ball_((sx*.0145,0,.026),(.0118,.0115,.030));ball_((sx*.0145,0,.007),(.0105,.0115,.0105))
        for sy in(-1,1):ball_((sx*.0145,sy*.0065,.083),(.0125,.0085,.0095))
    bpy.ops.object.select_all(action='DESELECT')
    for o in a:o.select_set(True)
    bpy.context.view_layer.objects.active=a[0];bpy.ops.object.join();t0=bpy.context.object;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);md=t0.modifiers.new('r','REMESH');md.mode='VOXEL';md.voxel_size=.0011;sm=t0.modifiers.new('s','SMOOTH');sm.iterations=14;sm.factor=.6;e=bpy.data.meshes.new_from_object(t0.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(t0);zmin=min(v.co.z for v in e.vertices)
    for v in e.vertices:v.co.z=max(0,v.co.z-zmin-.0016)
    e.polygons.foreach_set('use_smooth',[True]*len(e.polygons));e.materials.clear();m,tt,b=mat('tooth');b.inputs['Base Color'].default_value=(*lin('#fbfaf3'),1);b.inputs['Roughness'].default_value=.12;b.inputs['Coat Weight'].default_value=.8;b.inputs['Coat Roughness'].default_value=.04;b.inputs['Subsurface Weight'].default_value=.12;b.inputs['Subsurface Scale'].default_value=.006;e.materials.append(m)
    n=34;GAP=25;sp=.0405;pts=[];x,y,h=-.46,.95,-.35                    # an S from the back to the front
    for i in range(n):
        pts.append((x,y,h));h=-.9+1.15*math.sin(i/n*2*pi*1.05+.2)*1.0-.35*(i/n);x+=math.cos(h)*sp*.98 if 0 else math.sin(h+pi/2+.0)*0+math.cos(h)*sp;y+=math.sin(h)*sp
    x0=np.mean([p[0] for p in pts]);T=[]
    for i,(x,y,h) in enumerate(pts):
        if i==GAP:T.append(None);gp=(x-x0,y,h);continue
        o=bpy.data.objects.new('t',e);C.objects.link(o);T.append((o,Matrix.Translation((x-x0,y,0))@Matrix.Rotation(h,4,'Z')@Matrix.Rotation(pi/2,4,'Z')))
    ring=lathe([(-.0006,.024),(0,.024),(.0006,.027),(-.0006,.027)],64,plain('ringm','#ffd23d',.4,em=.5),'ring');ring.matrix_world=Matrix.Translation((gp[0],gp[1],.001))@Matrix.Rotation(pi/2,4,'Y');D0=.45;DT=.098;print('gap',gp)
    lean=math.asin(min(1,(sp-.031)/.088))+.33
    def ang(i,t):
        u=(t-D0-i*DT)/.24
        if u<=0:return 0
        mx=lean if i!=GAP-1 else pi/2-.17;w=mx*min(1,u**2) if i!=GAP-1 else mx*min(1,(u*.62)**2);return w+(0 if u<1 else .02*math.exp(-(u-1)*5)*math.sin(u*14))
    def pose(t):
        for i,q in enumerate(T):
            if q is None:continue
            o,H=q;a=ang(i,t) if i<GAP else .012*math.exp(-max(0,t-3.2)*2)*math.sin(t*30)*(t>3.05)*(i==GAP+1);d=.0115*(1 if a>=0 else -1);o.matrix_world=H@Matrix.Translation((0,-d,0))@Matrix.Rotation(a,4,'X')@Matrix.Translation((0,d,0))
        f=cl((t-D0)/DT/ n*1.0,0,.80);i=f*n;j=int(i);p=V(pts[min(j,n-1)][:2]).lerp(V(pts[min(j+1,n-1)][:2]),i-j);k=io(seg(t,2.6,3.5));ey=mix(p.y+.02,gp[1]+.0,k);ex=mix((p.x-x0)*.75,gp[0]+.01,k);ring.hide_render=t<3.0;ring.scale=(1,)*3 if t>3.3 else (cl((t-3.)/.3)+.01,)*3
        look((ex,ey,.035),mix(mix(.50,.42,seg(t,0,2.6)),.30,k)-.02*seg(t,3.5,7),1.5,mix(18,8,k),mix(30,24,k),2.4)
    return pose
# ---------------------------------------------------------------- Med spa: a broken vase comes back together, joined with gold
def vase():
    env('apartment',190,3,70,.6,.75,rot=20,exp=.12,sun=(2.6,(-1.6,-1.1,1.5),(1,.9,.78)));table(wood_mat('wood',1.05));po=plain('porcelain','#f1ece2',.12,coat=.9,var=.06,sc=8);go=plain('gold','#e6a62e',.17,metal=1,bump=.35,sc=120)
    pr=[(0,.0),(.0,.046),(.004,.050),(.03,.066),(.07,.083),(.11,.086),(.15,.072),(.185,.047),(.205,.036),(.235,.034),(.262,.047),(.268,.050),(.270,.046),(.270,.0)];Z=np.array(pr);u=np.linspace(0,1,70);d=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(Z,axis=0).T))]);d/=d[-1];zz=np.interp(u,d,Z[:,0]);rr=np.interp(u,d,Z[:,1]);q=np.ones(9)/9;rr[8:-12]=np.convolve(np.pad(np.convolve(np.pad(rr,4,'edge'),q,'valid'),4,'edge'),q,'valid')[8:-12]
    bm=bmesh.new();ng=96;R=[[bm.verts.new((q*math.cos(2*pi*k/ng),q*math.sin(2*pi*k/ng),z)) for k in range(ng)] for z,q in zip(zz[1:-1],rr[1:-1])]
    for a,b in zip(R,R[1:]):
        for k in range(ng):bm.faces.new((a[k],a[(k+1)%ng],b[(k+1)%ng],b[k])).smooth=True
    bm.faces.new(R[0][::-1]);bm.faces.new(R[-1]);r=np.random.default_rng(12);sd=[]
    while len(sd)<30:
        p=np.array([*r.uniform(-.09,.09,2),r.uniform(0,.27)]);q=np.interp(p[2],Z[1:-1,0],Z[1:-1,1]);l=math.hypot(p[0],p[1])
        if .35*q<l<q*.98:sd.append(p)
    ce=bpy.data.meshes.new('core');bm.to_mesh(ce);core=obj('core',ce,go);[setattr(v,'co',V((v.co.x*.982,v.co.y*.982,mix(.135,v.co.z,.985)))) for v in ce.vertices];F=fracture(bm,np.array(sd),po,go,gap=.0010);k=[(V((c.x*r.uniform(2.6,4.4),c.y*r.uniform(1.8,3.)-.05,(c.z-.10)*1.05+r.uniform(-.02,.09))),V(r.normal(size=3)).normalized(),r.uniform(1.2,3.6),r.uniform(0,1)) for _,c in F]
    order=np.argsort(np.argsort([c.z for _,c in F]));du=plain('dust','#e9b23f',.3,metal=1,em=.6);ds=empty('ds');rp=np.random.default_rng(4);da=rp.uniform(0,2*pi,420);dz=rp.uniform(.0,.27,420);dv=rp.gamma(2.,.05,420)
    def pose(t):
        A=Matrix.Rotation(math.radians(-25+26*t-(0 if t<3.6 else 14*(t-3.6))),4,'Z');sq=1
        for i,((o,c),(d_,ax,sp,j)) in enumerate(zip(F,k)):
            t0=.35+order[i]*.062+.15*j;e=io((t-t0)/.95)**1.0;s=1-e;o.matrix_world=A@Matrix.Translation(c+d_*s*(1+.05*math.sin(t*1.7+i))+V((0,0,.012*s*math.sin(t*2+i))))@Matrix.Rotation(sp*s,4,ax)
        core.matrix_world=A;core.hide_render=t<3.02;u=t-3.05;P=np.zeros((0,3));vv=None
        if u>0:q=np.interp(dz,Z[1:-1,0],Z[1:-1,1])+dv*(1-math.exp(-u*3))*1.5;P=np.stack([np.cos(da)*q,np.sin(da)*q,dz+.02*u-.05*u*u],1);P[:,2]=np.maximum(P[:,2],.001)
        drops(ds,P,np.full(len(P),.0011)*(1-.6*seg(t,4,7)),du)
        z=io(seg(t,0,3.1));look((0,0,mix(.150,.135,z)),mix(.70,.42,z)-.03*seg(t,3.5,7),1.5,0,mix(14,8,z),2.4)
    return pose
# ---------------------------------------------------------------- Auto repair: a wheel builds itself
def rev(pf,seg_,mt):                                       # closed outline [(x,r)] turned around the x axis
    n=len(pf);vs=[(x,r*math.cos(2*pi*k/seg_),r*math.sin(2*pi*k/seg_)) for x,r in pf for k in range(seg_)];fs=[(i*seg_+k,i*seg_+(k+1)%seg_,((i+1)%n)*seg_+(k+1)%seg_,((i+1)%n)*seg_+k) for i in range(n) for k in range(seg_)];me=bpy.data.meshes.new('r');me.from_pydata(vs,[],fs);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',[True]*len(fs));me.set_sharp_from_angle(angle=.7);return obj('r',me,mt)
def wheel():
    env('workshop',300,3,70,.6,.85,rot=0,exp=.1,area=(20,(-1.0,-1.3,1.4),(0,0,.17),.7));fl=plain('floor','#6d7176',.32,bump=.3,sc=9,var=.5,coat=.25);box(4,4,.03,(0,.6,-.015),fl,.002)
    ru=plain('rubber','#17181b',.62,bump=.5,sc=160);al=metal('alloy','#e3e6ec',.16);st=metal('steel','#aab0b8',.22);rd=plain('red','#d2121c',.22,coat=.9);dk=plain('dark','#1b1c22',.4,metal=.6);bl=plain('blue','#2B3BE5',.3,coat=.7);G=[]
    def grp(objs,n):
        e=bpy.data.objects.new(n,None);C.objects.link(e)
        for o in objs:o.parent=e
        G.append(e);return e
    def boxes(L,mt,bev):                                   # many bevelled boxes as one mesh: (matrix, size)
        bm=bmesh.new()
        for M_,s in L:
            q=bmesh.new();bmesh.ops.create_cube(q,size=1);[setattr(v,'co',V((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))) for v in q.verts];bmesh.ops.bevel(q,geom=q.edges[:],offset=bev,segments=3,affect='EDGES');q.transform(M_);e=bpy.data.meshes.new('q');q.to_mesh(e);q.free();bm.from_mesh(e);bpy.data.meshes.remove(e)
        me=bpy.data.meshes.new('bx');bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=.6);return obj('bx',me,mt)
    RX=lambda a:Matrix.Rotation(a,4,'X')
    # x = axle, outside of the wheel = +x
    disc=grp([rev([(-.006,.040),(-.006,.098),(.006,.098),(.006,.040)],96,st),rev([(-.02,.004),(-.02,.044),(.012,.044),(.016,.036),(.016,.004)],64,dk),boxes([(RX(2*pi*k/36+(.05 if k%2 else 0))@Matrix.Translation((.0062,0,.062+.022*(k%3)/2)),(.0012,.005,.005)) for k in range(36)],dk,.0004)],'disc')
    cal=grp([boxes([(RX(.55)@Matrix.Translation((0,0,.092)),(.046,.078,.036)),(RX(.55)@Matrix.Translation((.018,0,.075)),(.016,.066,.034))],rd,.007)],'cal')
    rim=grp([rev([(-.050,.122),(-.050,.116),(-.038,.108),(.030,.108),(.046,.114),(.052,.122),(.052,.126),(.046,.120),(.028,.113),(-.036,.113),(-.044,.121)],120,al),lathe([(.012,.030),(.030,.034),(.040,.031),(.041,.018)],64,al,'hubc'),boxes([(RX(2*pi*k/5+s*.17)@Matrix.Translation((.034,0,.072))@Matrix.Rotation(-.10,4,'Y'),(.013,.013,.088)) for k in range(5) for s in(-1,1)],al,.004)],'rim')
    tp=[(-.052,.118),(-.060,.130),(-.062,.150),(-.054,.166),(-.040,.1725),(.040,.1725),(.054,.166),(.062,.150),(.060,.130),(.052,.118)];tyre=grp([rev(tp,144,ru),boxes([(RX(2*pi*(k+.5*(j%2))/64)@Matrix.Translation(((j-1.5)*.0265,0,.1735))@Matrix.Rotation(.35*(1 if j<2 else -1),4,'Z'),(.0205,.0122,.006)) for k in range(64) for j in range(4)],ru,.0012),rev([(.0625,.146),(.0632,.146),(.0632,.143),(.0625,.143)],120,bl)],'tyre')
    nuts=[grp([cyl(.0068,.018,(0,0,0),st,6,.0015,(0,pi/2,0))],f'n{i}') for i in range(5)];cap=grp([lathe([(.0,.019),(.004,.0195),(.007,.017),(.0078,.010),(.008,.001)],64,bl,'cap')],'cap')
    PT=[(disc,.30,(-.42,0,0)),(cal,.75,(-.1,0,.42)),(rim,1.15,(.62,0,0)),(tyre,1.65,(.95,0,.0))]+[(n,2.10+.13*i,(.55,0,0)) for i,n in enumerate(nuts)]+[(cap,2.85,(.6,0,0))];ZC=.177;B=Matrix.Translation((0,0,ZC))@Matrix.Rotation(-pi/2+.0,4,'Z')
    def pose(t):
        sp=0 if t<3.05 else 9*((t-3.05)**2)/(1+.55*(t-3.05));sp=min(sp,99)
        for i,(g,t0,d) in enumerate(PT):
            e=1-out((t-t0+.26)/.36) if t>t0-.26 else 1;fl=V(d)*(e if e<1 else 1)*.62;w=B
            if g in nuts:a=2*pi*nuts.index(g)/5+pi/5;loc=Matrix.Rotation(a,4,'X')@Matrix.Translation((.044,0,.0245))@Matrix.Rotation(e*14,4,'X')
            elif g is cap:loc=Matrix.Translation((.040,0,0))
            else:loc=Matrix()
            hov=.010*math.sin(t*2.2+i*1.3)*(e if e<1 else 1);kn=.004*math.exp(-max(0,t-t0-.09)*16)*(t>t0+.09)
            g.matrix_world=w@Matrix.Translation(fl+V((-kn,0,hov)))@(Matrix.Rotation(sp,4,'X') if g is not cal else Matrix())@loc@Matrix.Rotation((e if e<1 else 1)*(.5 if g not in nuts else 0),4,'Z')
        z=io(seg(t,.2,3.0));look((.03*(1-z),mix(-.13,-.0,z),mix(.215,.18,z)),mix(.80,.50,z)-.03*seg(t,3.4,7),1.6,mix(48,26,z),mix(13,6,z),3.0)
    return pose
# ---------------------------------------------------------------- Landscaping: one mower pass leaves five stars in the lawn
def lawn():
    env('park',130,1,80,.8,.7,rot=0,exp=.42,sun=(5.2,(-1.4,-1.0,1.8),(1,.92,.76)));so=plain('soil','#33291a',.9,bump=.8,sc=30);box(5,5,.02,(0,.8,-.012),so,.002);r=np.random.default_rng(3);n=300000;X=r.uniform(-1.0,1.0,n);Y=np.where(r.random(n)<.32,r.uniform(-.17,.17,n),r.uniform(-1.05,1.75,n))
    def star(px,py,R):                                      # inside a five-pointed star
        a=(np.arctan2(px,py)%(2*pi/5));a=np.minimum(a,2*pi/5-a);l=np.hypot(px,py);ri=.45*R;k1=R*math.sin(0);p1=np.array([0,R]);p2=np.array([math.sin(pi/5),math.cos(pi/5)])*ri;x,y=l*np.sin(a),l*np.cos(a);return (p2[0]-p1[0])*(y-p1[1])-(p2[1]-p1[1])*(x-p1[0])<0
    BD=.135;SX=[-.40,-.20,0,.20,.40];ins=np.zeros(n,bool)
    for q in SX:ins|=star(X-q,Y+.0,.094)
    band=(abs(Y)<BD+r.normal(0,.002,n))&(abs(X)<.98);hT=r.uniform(.040,.062,n);hC=np.where(ins,r.uniform(.020,.027,n),r.uniform(.007,.011,n));az=r.uniform(0,2*pi,n);w=r.uniform(.0016,.0028,n);ln=r.uniform(.1,.55,n);dx,dy=np.cos(az),np.sin(az)
    g0=np.array(lin('#2f6a1c'))*r.uniform(.55,1.25,(n,1))*np.array([[1,1,1]]);gC=np.where(ins[:,None],np.array(lin('#ffe01c'))*r.uniform(.8,1.2,(n,1)),np.array(lin('#79c23c'))*r.uniform(.75,1.2,(n,1)))
    vb=np.empty((n,5,3),'f');me=bpy.data.meshes.new('grass');me.vertices.add(n*5);i5=np.arange(n)[:,None]*5;L=np.concatenate([i5+[0,1,3,2],i5+[2,3,4]],1).ravel();me.loops.add(len(L));me.loops.foreach_set('vertex_index',L.astype('i'));me.polygons.add(2*n);me.polygons.foreach_set('loop_start',np.stack([np.arange(n)*7,np.arange(n)*7+4],1).ravel().astype('i'));ca=me.attributes.new('col','FLOAT_COLOR','POINT');me.update(calc_edges=True)
    m,tt,b=mat('grass');nn=N(tt);tt.links.new(nn('ShaderNodeAttribute',attribute_name='col').outputs['Color'],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.45;b.inputs['Transmission Weight'].default_value=0;b.inputs['Subsurface Weight'].default_value=0;gr=obj('grass',me,m)
    rd=plain('red','#d2121c',.2,coat=1);bk=plain('black','#15151a',.5);st=metal('steel','#c6cad0',.2);MW=bpy.data.objects.new('m',None);C.objects.link(MW);P=[box(.165,.250,.040,(0,0,.050),rd,.016),box(.10,.12,.030,(0,0,.080),bk,.010),cyl(.030,.034,(0,0,.108),st,48,.004),cyl(.013,.012,(0,0,.130),rd,32,.003),box(.055,.05,.022,(.052,0,.078),st,.005)]
    WH=[];
    for x in(-.072,.072):
        for y_ in(-.132,.132):q=cyl(.030,.018,(x,y_,.030),bk,48,.004,(pi/2,0,0));h2=cyl(.016,.0195,(x,y_,.030),st,32,.002,(pi/2,0,0));P+=[q,h2]
    for y_ in(-.075,.075):
        cu=bpy.data.curves.new('h','CURVE');cu.dimensions='3D';cu.bevel_depth=.0048;sp=cu.splines.new('POLY');sp.points.add(1);sp.points[0].co=(-.07,y_,.055,1);sp.points[1].co=(-.30,y_,.265,1);o=bpy.data.objects.new('h',cu);C.objects.link(o);cu.materials.append(bk);P.append(o)
    P.append(cyl(.0062,.168,(-.30,0,.265),rd,24,.002,(pi/2,0,0)))
    for o in P:o.parent=MW
    CM,_,cb=mat('clip');cb.inputs['Base Color'].default_value=(*lin('#5fae2c'),1);cb.inputs['Roughness'].default_value=.5;cp=empty('cp');T0,T1=.0,3.05;nc=2600;ct=r.uniform(T0,T1,nc);cy=r.uniform(-.12,.12,nc);cv=np.stack([r.normal(-.35,.25,nc),r.normal(-.35,.3,nc),r.uniform(.5,1.15,nc)],1);cr=r.gamma(2.,.0009,nc)+.0008
    xm=lambda t:-.62+1.60*(lambda u:u*u*(3-2*u)*.35+u*.65)(cl((t-T0+.25)/(T1-T0+.5)))
    def pose(t):
        x=xm(t);c=band&(X<x+.02);h=np.where(c,hC,hT);sw=.10*np.sin(t*2.6+X*7+Y*5)*(h/.05);bx=(dx*ln*.5+.35*sw)*h;by=(dy*ln*.5)*h;cg=np.where(c[:,None],gC,g0)
        z0=np.zeros(n);vb[:,0]=np.stack([X-dy*w,Y+dx*w,z0],1);vb[:,1]=np.stack([X+dy*w,Y-dx*w,z0],1);vb[:,2]=np.stack([X-dy*w*.75+bx*.35,Y+dx*w*.75+by*.35,h*.55],1);vb[:,3]=np.stack([X+dy*w*.75+bx*.35,Y-dx*w*.75+by*.35,h*.55],1);vb[:,4]=np.stack([X+bx,Y+by,h],1)
        me.vertices.foreach_set('co',vb.ravel());col=np.ones((n,5,4),'f');col[:,:2,:3]=(cg*.45)[:,None];col[:,2:4,:3]=cg[:,None];col[:,4,:3]=cg*1.25;ca.data.foreach_set('color',col.ravel());me.update()
        MW.location=(x+.07,0,.004+.0015*math.sin(t*70));MW.rotation_euler=(0,.010*math.sin(t*43),0)
        u=t-ct;ok=(u>0)&(u<1.2);uu=u[ok][:,None];p=np.stack([np.array([xm(q) for q in ct[ok]])-.02,cy[ok],np.full(ok.sum(),.04)],1)+cv[ok]*uu;p[:,2]-=1.6*uu[:,0]**2;k=p[:,2]>.004;drops(cp,p[k],cr[ok][k],CM,cv[ok][k],1.5,0)
        z=io(seg(t,0,3.2));look((mix(-.30,0,z),mix(.02,-.03,z),.03),mix(.66,1.02,z)-.06*seg(t,3.4,7),2.0,mix(-20,0,z),mix(38,58,z),4.5)
    return pose
# ---------------------------------------------------------------- Cleaning: three strokes of a squeegee on a filthy tile wall
def wipe():
    env('apartment',250,4,60,.7,.85,rot=130,exp=.45,area=(22,(-.9,-1.5,1.5),(0,0,.4),.8));wd=.232;K=[(-.222,.35),(0,1.30),(.222,2.25)];DU=.78;Z0,Z1=.90,.06;ZV=[]
    def mask(n,pos):                                        # 1 = still dirty
        x,y,z=n('ShaderNodeSeparateXYZ',{0:pos}).outputs;wb=n.m('MULTIPLY',n.m('SUBTRACT',n.noise(pos,45,3),.5),.010);o=None
        for k,(kx,_) in enumerate(K):
            v=n('ShaderNodeValue');v.outputs[0].default_value=9;ZV.append((k,v.outputs[0]));side=n.m('SUBTRACT',wd/2,n.m('ADD',n.m('ABSOLUTE',n.m('SUBTRACT',x,kx)),wb));e=n.m('MULTIPLY',n('ShaderNodeClamp',{0:n.m('DIVIDE',side,.004)}).outputs[0],n('ShaderNodeClamp',{0:n.m('DIVIDE',n.m('SUBTRACT',z,v.outputs[0]),.006)}).outputs[0]);o=e if o is None else n.m('MAXIMUM',o,e)
        return n.m('SUBTRACT',1,o)
    m,tt,b=mat('tile');n=N(tt);pos=n('ShaderNodeNewGeometry').outputs['Position'];mk=mask(n,pos)
    g1=n.noise(pos,5,8,.7);g2=n.noise(n('ShaderNodeMapping',{0:pos,'Scale':(26,26,3)}).outputs[0],1.2,6,.65);gm=n.m('MULTIPLY',mk,n.ramp(n.m('ADD',n.m('MULTIPLY',g1,.6),n.m('MULTIPLY',g2,.45)),[(.30,(.62,.62,.62)),(.62,(1,1,1))]))
    gc=n.ramp(n.noise(pos,11,7,.7),[(.3,lin('#3a2c18')),(.5,lin('#6b5230')),(.72,lin('#8f7a4d'))]);tt.links.new(n.mix(gm,lin('#eef3f4'),gc),b.inputs['Base Color']);tt.links.new(n.m('ADD',.05,n.m('MULTIPLY',gm,.65)),b.inputs['Roughness']);tt.links.new(n('ShaderNodeBump',{'Height':n.m('MULTIPLY',n.noise(pos,60,6),gm),'Strength':.9,'Distance':.0025}).outputs[0],b.inputs['Normal']);b.inputs['Coat Weight'].default_value=.4;b.inputs['Coat Roughness'].default_value=.03
    gr=mat('grout')[0];t2=gr.node_tree;b2=t2.nodes['Principled BSDF'];n2=N(t2);b2.inputs['Roughness'].default_value=.9;ps=n2('ShaderNodeNewGeometry').outputs['Position'];t2.links.new(n2.mix(mask(n2,ps),lin('#b9c0c4'),lin('#241b0f')),b2.inputs['Base Color']);box(3,.02,3,(0,.016,.8),gr,.001)
    S_=.108;bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:v.co=V((v.co.x*(S_-.004),v.co.y*.012,v.co.z*(S_-.004)))
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.003,segments=4,affect='EDGES');me=bpy.data.meshes.new('t');bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',[p.area<.002 for p in me.polygons]);me.materials.append(m);rr=np.random.default_rng(1)
    for i in range(-7,8):
        for j in range(-3,17):o=bpy.data.objects.new('t',me);C.objects.link(o);o.location=(i*S_,rr.normal(0,.0003),j*S_);o.rotation_euler=(rr.normal(0,.0035),0,rr.normal(0,.0035))
    st=metal('steel','#dfe3e8',.14);rb=plain('rubber','#17181b',.5);bl=plain('blue','#2B3BE5',.28,coat=.8);SQ=bpy.data.objects.new('s',None);C.objects.link(SQ)
    for o in(box(wd,.006,.020,(0,-.010,.0),rb,.0015),box(wd-.004,.014,.016,(0,-.018,.014),st,.004),box(.05,.022,.028,(0,-.028,.018),bl,.006),cyl(.0125,.20,(0,-.085,.080),bl,48,.005,(math.radians(40),0,0)),cyl(.0140,.05,(0,-.050,.038),st,48,.004,(math.radians(40),0,0))):o.parent=SQ
    fo=plain('foam','#f4f8fb',.25,coat=.5);fm=empty('foam');fr=np.random.default_rng(6);nf=900;fx=fr.uniform(-.5,.5,nf);fz=fr.gamma(1.5,.006,nf);fy=fr.uniform(0,.012,nf);fs=fr.gamma(2.,.0016,nf)+.001;wa=juice('water','#ffffff',1.);dp=empty('dp')
    zof=lambda k,t:mix(Z0,Z1,(lambda u:u*u*(3-2*u))(cl((t-K[k][1])/DU)))
    def pose(t):
        for k,v in ZV:v.default_value=zof(k,t) if t>K[k][1] else 9
        a=max([k for k in range(3) if t>=K[k][1]-.17],default=0);kx,t0=K[a];px=K[a-1][0] if a else kx-.25;u=io((t-t0+.17)/.17);bk=seg(t,K[2][1]+DU,K[2][1]+DU+.5);z=zof(a,t) if t>=t0 else mix(zof(a-1,t) if a else 1.05,Z0,u);X_=mix(px,kx,u) if t<t0 else kx;lift=-.05*math.sin(pi*u)*(t<t0)-.55*io(bk);SQ.location=(X_+.5*io(bk),lift,z);SQ.rotation_euler=(0,0,.0)
        on=t0<t<t0+DU+.05;v=np.zeros(0)
        if on:zz=z-.012-fz*(.4+.9*seg(t,t0,t0+DU));drops(fm,np.stack([X_+fx*wd*1.0,-.004-fy,zz],1),fs*(.3+.7*seg(t,t0,t0+.4)),fo,None,1,1)
        else:drops(fm,np.zeros((0,3)),None,fo)
        q=io(seg(t,0,3.2));look((0,0,mix(.52,.50,q)),mix(.60,.72,q)-.05*seg(t,3.4,7),1.6,mix(-10,8,seg(t,0,7)),2,4.0)
    return pose
# ---------------------------------------------------------------- Painting: a needle meets a balloon full of paint
def balloon():
    HIT=2.95;env('apartment',60,3,55,.8,.9,rot=200,exp=.15,area=(20,(-1.1,-1.2,1.5),(0,0,.35),.8));wl=plain('wall','#ece7dc',.7,bump=.25,sc=60);box(4,.05,3,(0,.42,1.2),wl,.002);dc=plain('cloth','#e9e3d3',.85,bump=.9,sc=14);box(4,3,.02,(0,-.6,-.01),dc,.002)
    sk=plain('latex','#ff7a1a',.10,coat=1);pt=plain('paint','#2338e8',.10,coat=1);st=metal('steel','#dfe3e8',.10);rp=plain('string','#f3efe6',.8);ZC=.40;R,Hh=.105,.128
    f=lambda a:(Hh*-math.cos(a)*(1 if a>pi/2 else 1.0)-(0 if a<pi/2 else 0),R*math.sin(a)*(1-.07*math.cos(a)));pr=[(q[0],max(.0012,q[1])) for q in(f(a) for a in np.linspace(.03,pi-.12,44))]
    pr=[(-z,x) for z,x in pr][::-1];pr=[(-z,x) for z,x in pr]
    top=pr[-1];neck=[(top[0]+.006,.0085),(top[0]+.014,.0070),(top[0]+.020,.0105),(top[0]+.024,.0145)];wh=shell(pr+neck,96,1,sk,.0006,2);H0=Matrix.Translation((0,0,ZC));kn=cyl(.0014,.9,(0,0,ZC+top[0]+.46),rp,16,.0003);tie=cyl(.0095,.006,(0,0,ZC+top[0]+.013),rp,32,.002)
    sh=shell(pr,56,70,sk,.0006,5);ps=V((-R*1.0,0,0));kk=[]
    r=np.random.default_rng(5)
    for _,c in sh:d=(c-ps);kk.append((V((d.x*9+.3,d.y*10+(1 if c.y>0 else -1)*.5,c.z*11)),V(r.normal(size=3)).normalized(),r.uniform(20,60)))
    U,Vv=200,130;th,ph=np.meshgrid(np.linspace(0,2*pi,U,endpoint=False),np.linspace(.03,pi-.03,Vv));bx,by,bz=np.sin(ph)*np.cos(th),np.sin(ph)*np.sin(th),-np.cos(ph);fs=[(i*U+j,i*U+(j+1)%U,(i+1)*U+(j+1)%U,(i+1)*U+j) for i in range(Vv-1) for j in range(U)]+[tuple(range(U))[::-1],tuple(range((Vv-1)*U,Vv*U))]
    n1=np.array([noise.fractal(V((a*2.1,b*2.1,c*2.1)),1,2,5) for a,b,c in zip(bx.ravel(),by.ravel(),bz.ravel())]).reshape(Vv,U);n2=np.array([noise.noise(V((a*7+3,b*7,c*7))) for a,b,c in zip(bx.ravel(),by.ravel(),bz.ravel())]).reshape(Vv,U)
    pm=bpy.data.meshes.new('paint');pm.from_pydata([(0,0,0)]*(U*Vv),[],fs);pm.update();pm.polygons.foreach_set('use_smooth',[True]*len(fs));po=obj('paint',pm,pt);dr=empty('dr');nd=9000;dd=r.normal(size=(nd,3));dd/=np.linalg.norm(dd,axis=1,keepdims=True);sp=r.gamma(2.2,.30,nd)*(1+.9*np.clip(-dd[:,0],0,1));dv=dd*sp[:,None];drr=r.gamma(1.5,.0014,nd)+.0006;tm=r.uniform(0,.12,nd)
    nl=lathe([(-.26,.0052),(-.255,.0056),(-.05,.0052),(-.012,.0022),(0,.0002)],48,st,'needle')
    def pose(t):
        hit=t>=HIT;s=slowmo(t,HIT,.10,.045,.05);show([wh[0][0],kn,tie],not hit);show([o for o,_ in sh],hit and s<.30);show([po,dr],hit);sw=math.sin(t*2.3)*.012;press=seg(t,HIT-.55,HIT)
        nx=-R*1.02+.0065-.40*(1-out(seg(t,.0,.7)))-.055*(1-io(seg(t,.7,HIT))) if not hit else -R*1.02+.0065-.10*out((t-HIT)/2);nl.location=(nx,0,ZC)
        if not hit:wh[0][0].matrix_world=H0@Matrix.Translation(wh[0][1])@Matrix.Diagonal((1-.03*press+.012*math.sin(t*7)*(1-press),1+.012*press,1+.010*math.sin(t*7+1)*(1-press),1))
        else:
            for (o,c),(vv,ax,w) in zip(sh,kk):fly(o,H0,c,vv,ax,w,s*1.3,.3)
            g=s*1.0;k=1+g*1.5*(n1*1.1+.30)+g*1.1*np.maximum(0,n2)*2.2;fl=.75*g*g*4;zz=bz*Hh*k*(1+.25*g)-fl*.35;co=np.stack([bx*R*k*(1+.35*g)+.10*g,by*R*k,zz+ZC],2);co[...,2]=np.maximum(co[...,2],.004);pm.vertices.foreach_set('co',co.astype('f').ravel());pm.update()
            u=np.maximum(0,s-tm*.6);p=np.array([0,0,ZC])+dd*np.array([R,R,Hh])*(.98)+dv*u[:,None]*1.35;p[:,2]-=1.5*u*u;ok=(u>0)&(p[:,2]>.003)&(p[:,1]<.39);drops(dr,p[ok],drr[ok],pt,dv[ok],1.6)
        z=io(seg(t,.2,HIT));look((mix(-.05,0,z),0,mix(.38,.375,z)-.02*out((t-HIT)/1.5)),mix(.62,.40,z)+.24*out((t-HIT)/1.5),1.5,mix(10,-6,seg(t,0,7)),3,2.6)
    return pose
HOOKS={f.__name__:f for f in(hvac,pipe,bulbs,roof,teeth,vase,wheel,lawn,wipe,balloon)}
if __name__=='__main__':render(HOOKS[sys.argv[1]]())
