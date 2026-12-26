"""Third batch of openings: python3 hooks3.py <name> <WxH> <spp> <outdir> t1 t2 ..."""
from hooks2 import *
env0=env
def env(*a,dist=5.2,**k):                             # wider backdrop when it stands further away
    o=env0(*a,dist=dist,**k);f=max(1,dist/5.2);o.scale=(9.8*f,14.2*f,1);return o
ss=lambda u:(lambda u:u*u*(3-2*u))(cl(u))
def sm(o):o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));return o
def candy(name,c,tr=.55,em=0):
    m,t,b=mat(name);n=N(t);o=n('ShaderNodeTexCoord').outputs['Object'];b.inputs['Base Color'].default_value=(*lin(c),1);b.inputs['Roughness'].default_value=.12;b.inputs['Transmission Weight'].default_value=tr;b.inputs['IOR'].default_value=1.5;b.inputs['Coat Weight'].default_value=.6;t.links.new(n('ShaderNodeBump',{'Height':n.noise(o,45,4),'Strength':.12,'Distance':.001}).outputs[0],b.inputs['Normal']);return m
# ---------------------------------------------------------------- Dental: three pistons, three hard candies
def press():
    HF=[.42,1.55,2.88];env('workshop',200,2,62,.42,.55,rot=60,exp=.25,area=(26,(-1.2,-1.3,1.5),(0,0,.1),.7));X=[-.34,0,.34];R=.062;Zb=.03
    st=metal('steel','#c3c7cd',.2);dk=plain('press','#1d2a6e',.35,coat=.5,var=.35,sc=14);pl=plain('plate','#6d7178',.4,.9,bump=.3,sc=30,var=.4);box(2.4,.62,.06,(0,.02,0),pl,.006);box(2.4,.56,.5,(0,.05,-.28),dk,.006);bpy.data.objects.new
    MA=[candy('red','#e01228'),candy('green','#19c26a'),None];MI=[candy('red in','#ff5a66',.35),candy('green in','#7ff0ae',.35),plain('jaw in','#fff3e0',.6,bump=.5,sc=60)]
    m,t,b=mat('jaw');n=N(t);o=n('ShaderNodeTexCoord').outputs['Object'];w=n.noise(o,26,3,.5);t.links.new(n.ramp(w,[(.40,lin('#ff4fa0')),(.47,lin('#ffd21f')),(.53,lin('#28b7ff')),(.60,lin('#ffffff'))]),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.22;b.inputs['Coat Weight'].default_value=.7;MA[2]=m
    # layered inside for the last one
    m,t,b=mat('jaw layers');n=N(t);g=n('ShaderNodeNewGeometry').outputs['Position'];d=n('ShaderNodeAttribute',attribute_name='rad').outputs['Fac'];t.links.new(n.ramp(d,[(0,lin('#fff6e6')),(.30,lin('#ff6fb1')),(.45,lin('#fff6e6')),(.60,lin('#39c0ff')),(.75,lin('#ffd83a')),(.9,lin('#ffffff'))]),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.55;MI[2]=m
    r=np.random.default_rng(4);P=[]
    for i in range(3):
        rr=R*(1,1,1.12)[i];bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=rr);w=sm(bpy.context.object);w.data.materials.append(MA[i]);w.location=(X[i],0,Zb+rr)
        bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=4,radius=rr);k=(46,46,80)[i];sd=r.normal(size=(k,3));sd=sd/np.linalg.norm(sd,axis=1)[:,None]*rr*r.uniform(.15,.98,k)[:,None]
        ps=fracture(bm,sd,MA[i],MI[i],near=22)
        for o,c in ps:
            a=o.data.attributes.new('rad','FLOAT','POINT');a.data.foreach_set('value',[(v.co+c).length/rr for v in o.data.vertices])
            for f in o.data.polygons:f.use_smooth=f.material_index==0
        kk=[(V((c.x*(30+16*q.random())+q.normal(0,.12),c.y*(30+16*q.random())-.22*q.random(),abs(c.z)*7+.25*q.random())),V(q.normal(size=3)).normalized(),q.uniform(8,34)) for q in(np.random.default_rng(i+9),) for _,c in ps]
        ro=[cyl(.075,.09,(X[i],0,0),st,96,.006),cyl(.034,.9,(X[i],0,0),metal(f'rod{i}','#dfe3e8',.08),64,.003),cyl(.058,.05,(X[i],0,0),dk,64,.006)];P.append((w,ps,kk,ro,rr))
    box(1.6,.26,.34,(0,.02,.86),dk,.02);[cyl(.052,.10,(x,.02,.66),pl,64,.006) for x in X]
    dp=[empty(f'd{i}') for i in range(3)];dm=[candy('c0','#ff3046',.3),candy('c1','#4be08e',.3),plain('c2','#ffe9c9',.6)];nn=2400;dd=[]
    for i in range(3):v=r.normal(size=(nn,3));v/=np.linalg.norm(v,axis=1)[:,None];v[:,2]=abs(v[:,2])*.55;v*=r.gamma(2.2,.55,(nn,1));dd.append((v,r.gamma(1.5,.0009,nn)+.0006))
    def pose(t):
        for i,(w,ps,kk,ro,rr) in enumerate(P):
            h=HF[i];top=Zb+2*rr;hit=t>=h;s=slowmo(t,h,.14,.10,.10)
            z=(top+.012+.17*(1-ss((t-h+.42)/.26))+.03*math.sin(t*3+i)*0 if t<h-.10 else mix(top+.012,top,cl((t-h+.10)/.10))) if not hit else mix(top,Zb+.012,out((t-h)/.10));
            if i==2 and h-.5<t<h:z=top+.0015*math.sin(t*140)
            for o,dz in zip(ro,(.045,.54,.115)):o.location=(X[i],0,z+dz)
            show([w],not hit);show([o for o,_ in ps]+[dp[i]],hit)
            if hit:
                H=Matrix.Translation((X[i],0,Zb+rr))
                for (o,c),(v,ax,wv) in zip(ps,kk):fly(o,H,c,v*(1.5 if i==2 else 1.15),ax,wv,s,2.6,-rr+.004)
                v,q=dd[i];p=np.array([X[i],0,Zb+rr*.8])+v*s*(1.5 if i==2 else 1.1);p[:,2]-=2.6*s*s;p[:,2]=np.maximum(p[:,2],Zb+.001);drops(dp[i],p,q,dm[i],v,1.2)
        j=sum((.010,.012,.022)[i]*math.exp(-(t-h)*9)*math.sin((t-h)*95) for i,h in enumerate(HF) if t>=h)
        cx=pch([0,HF[0],.8,1.4,1.9,2.6,3.3,7.4],[-.33,-.33,-.30,-.02,0,.32,.33,.30])(t);k=out((t-HF[2])/2);look((cx,0,.105+j),mix(.42,.56,k)-.05*ss((t-1.9)/.9)*(1-k),1.5,mix(-9,7,seg(t,0,7)),6,2.6)
    return pose
# ---------------------------------------------------------------- Painting: four colours race down a wall
def drip():
    env('apartment',250,4,60,.7,.8,rot=130,exp=.35,area=(30,(-1.1,-1.6,1.7),(0,0,.5),.7));wl=plain('wall','#ece7dc',.75,bump=.35,sc=60);box(4,.05,4,(0,.030,.8),wl,.002);wd=wood_mat('shelf',1.15,1.4);box(.92,.15,.026,(0,-.07,1.02),wd,.005);mt=metal('can','#c9ccd1',.18)
    CO=['#ff5a1f','#2B3BE5','#ffc21a','#f0338a'];X=[-.255,-.085,.085,.255];Z0,ZF=1.035,.44;r=np.random.default_rng(3);cans=[];dr=[];D=[]
    F=[pch([0,.25,.8,1.4,2.0,2.5,3.2,7.4],y) for y in([0,.0,.30,.46,.58,.74,.86,.93],[0,.0,.16,.36,.66,.86,1.04,1.06],[0,.0,.24,.50,.70,.80,.90,.96],[0,.0,.20,.52,.60,.70,.80,.90])]
    PM=[]
    for i,c in enumerate(CO):
        m,t,b=mat(f'p{i}');b.inputs['Base Color'].default_value=(*lin(c),1);b.inputs['Roughness'].default_value=.10;b.inputs['Coat Weight'].default_value=1;b.inputs['Coat Roughness'].default_value=.02;PM.append(m)
        e=bpy.data.objects.new('c',None);C.objects.link(e);q=[lathe([(0,.050),(.004,.053),(.104,.053),(.108,.056),(.112,.053),(.108,.049),(.012,.048),(.010,.001)],64,mt,'can'),cyl(.0545,.062,(0,0,.052),plain(f'lab{i}',c,.4,coat=.3),64,.001),cyl(.047,.002,(0,0,.088),m,48,.0005)];q[0].rotation_euler=(0,-pi/2,0)
        for o in q:o.parent=e
        cans.append(e);dr.append(empty(f'dr{i}'));a=r.uniform(0,100,3);D.append(a)
    ln=plain('line','#15161f',.6);[box(.030,.0016,.012,(-.375+k*.050,.0042,ZF-(.006 if k%2 else -.006)),ln if 1 else 0,.0003) for k in range(16)];sp=[empty(f's{i}') for i in range(4)];sv=[]
    for i in range(4):a=r.uniform(0,2*pi,500);g=r.gamma(2.,.16,500);sv.append((np.stack([np.cos(a)*g,-abs(r.normal(0,.35,500)),np.sin(a)*g*.8+.12],1),r.gamma(1.5,.0011,500)+.0006))
    T0=.18
    def tube(i,L):                                          # trail with a fat head, flattened on the wall
        n=120;zz=1-(1-np.linspace(0,1,n))**2.2;z=Z0-.035-L*(Z0-.035-ZF)*zz**.92;a=D[i];x=X[i]+.010*np.sin(z*17+a[0])+.006*np.sin(z*41+a[1]);d=(1-zz)*L*(Z0-ZF)
        w=.027+.005*np.sin(z*23+a[2])+.017*np.exp(-((d-.03)/.038)**2);w*=np.sqrt(np.clip(1-(1-np.clip(d/.040,0,1))**2,0,1));w*=np.minimum(1,.35+zz*9);th=.0065+.018*np.exp(-(d/.040)**2);th*=np.sqrt(np.clip(1-(1-np.clip(d/.040,0,1))**2,0,1))
        k=np.linspace(0,pi,20);vs=np.stack([x[:,None]+w[:,None]*np.cos(k),.0045-th[:,None]*np.sin(k),np.repeat(z[:,None],20,1)],2).reshape(-1,3);fs=[(p*20+q,p*20+q+1,p*20+20+q+1,p*20+20+q) for p in range(n-1) for q in range(19)];me=bpy.data.meshes.new('t');me.from_pydata(vs.tolist(),[],fs);me.update();me.polygons.foreach_set('use_smooth',[True]*len(fs));me.materials.append(PM[i]);return me,x[-1],z[-1]
    def pose(t):
        for i in range(4):
            tp=out((t-T0+.14-i*.02)/.30);cans[i].location=(X[i],-.075+.035*tp,1.034+.028*tp);cans[i].rotation_euler=(-math.radians(103)*tp,0,0)
            L=F[i](t);o=dr[i];old=o.data
            if L>.004:o.data,hx,hz=tube(i,L)
            else:o.data=bpy.data.meshes.new('e');hx,hz=X[i],Z0-.04
            bpy.data.meshes.remove(old);v,q=sv[i];S_=[(T0+.10,Z0-.05,.55)]+([(2.72,ZF,2.0)] if i==1 else []);P=[];Q=[]
            for h,z0,g in S_:
                u=slowmo(t,h,.18,.20,.10)
                if u>0:p=np.array([X[i],-.012,z0])+v*u*g*1.5;p[:,2]-=2.2*u*u;P.append(p);Q.append(q)
            drops(sp[i],np.concatenate(P) if P else np.zeros((0,3)),np.concatenate(Q) if Q else None,PM[i])
        z=ss(t/2.7);look((0,0,mix(.86,.60,z)),mix(.74,.66,z)+.10*out((t-2.8)/2.2),1.7,mix(-13,9,seg(t,0,7)),mix(3,0,z),3.2)
    return pose
# ---------------------------------------------------------------- Electrical: a spark runs along the wire to the bulb
def spark():
    TB_=2.86;env('hall',300,6,60,.05,.03,rot=30,exp=.3);wl=wood_mat('wood',.5);table(wl,0,-1.4,1.4,3.4);cu=metal('copper','#d0713a',.2);br=metal('brass','#c39a4a',.18);bk=plain('black','#101015',.45)
    pts=np.array([(-.62,.95),(-.30,.80),(.10,.86),(.34,.66),(.12,.48),(-.24,.50),(-.40,.30),(-.16,.14),(.16,.20),(.34,.02),(.16,-.12),(0,-.12)],float);tt=np.arange(len(pts));fx,fy=pch(tt,pts[:,0]),pch(tt,pts[:,1])
    u=np.linspace(0,len(pts)-1,700);P=np.array([(np.interp(q,tt,pts[:,0]),0) for q in u]);
    def cr(q):                                              # Catmull-Rom through the points
        i=int(min(len(pts)-2,max(0,math.floor(q))));f=q-i;p=[pts[min(len(pts)-1,max(0,i+k))] for k in(-1,0,1,2)];return .5*((2*p[1])+(p[2]-p[0])*f+(2*p[0]-5*p[1]+4*p[2]-p[3])*f*f+(3*p[1]-p[0]-3*p[2]+p[3])*f**3)
    P=np.array([cr(q) for q in u]);ds=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];TL=ds[-1];at=lambda s:np.array([np.interp(s,ds,P[:,0]),np.interp(s,ds,P[:,1])])
    G=[.36*TL,.70*TL];gw=.045;segs=[(0,G[0]),(G[0]+gw,G[1]),(G[1]+gw,TL)];wires=[]
    for a,b in segs:
        k=80;c=bpy.data.curves.new('w','CURVE');c.dimensions='3D';c.bevel_depth=.0052;c.bevel_resolution=5;sp=c.splines.new('POLY');sp.points.add(k-1)
        for p,s in zip(sp.points,np.linspace(a,b,k)):p.co=(*at(s),.0075,1)
        o=bpy.data.objects.new('w',c);C.objects.link(o);c.materials.append(cu);wires.append(o)
        for s in(a,b):
            if .01<s<TL-.01:q=at(s);cyl(.010,.016,(q[0],q[1],.008),br,32,.002)
    m,t_,b_=mat('hot');b_.inputs['Emission Color'].default_value=(1,.33,.06,1);hot=b_.inputs['Emission Strength'];hot.default_value=9;gc=bpy.data.curves.new('g','CURVE');gc.dimensions='3D';gc.bevel_depth=.0058;gs=gc.splines.new('POLY');gs.points.add(59);go=bpy.data.objects.new('g',gc);C.objects.link(go);gc.materials.append(m)
    B=V((0,-.12,0));cyl(.052,.030,(0,-.12,.015),wood_mat('base',.8,2),96,.005);cyl(.030,.034,(0,-.12,.046),br,64,.003);gl=juice('glass','#fff7ea',1.)
    pr=[(0,.026),(.010,.029)]+[(.075-.060*math.cos(a)+.0,.062*math.sin(a)) for a in np.linspace(.55,pi-.02,28)];sh=shell(pr,72,1,gl,.0011,1)
    for o,c in sh:o.location=V(c)+V((0,-.12,.062))
    fm=plain('fil','#ffb45a',.5,em=0);fe=fm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'];c=bpy.data.curves.new('f','CURVE');c.dimensions='3D';c.bevel_depth=.0011;sp=c.splines.new('POLY');q=np.linspace(0,1,90);sp.points.add(89)
    for p,s in zip(sp.points,q):p.co=(.024*math.cos(s*pi),.010*math.sin(s*9*pi),.128+.020*math.cos(s*12*pi)*.8,1)
    fo=bpy.data.objects.new('f',c);C.objects.link(fo);c.materials.append(fm);fo.location=(0,-.12,0);[cyl(.0012,.075,(x,-.12,.098),br,12,.0003) for x in(-.024,.024)]
    lp_=lamp('POINT',0,(0,-.12,.13),(0,0,0),(1,.72,.42),shadow_soft_size=.03);sl=lamp('POINT',.8,(0,0,.05),(0,0,0),(1,.62,.28),shadow_soft_size=.008);SM=plain('spark','#ffb04a',.5,em=60);sk=empty('sk');core=empty('core');lamp('AREA',2.2,(-1.3,1.6,1.2),(0,.2,0),(.45,.55,1),size=1.2)
    pos=pch([0,.80,1.02,1.75,1.98,TB_-.06,TB_,7.4],[.10*TL,G[0],G[0]+gw,G[1],G[1]+gw,TL*.995,TL,TL]);r=np.random.default_rng(8);n=5200;bt=r.uniform(-.4,TB_,n);v=r.normal(size=(n,3));v/=np.linalg.norm(v,axis=1)[:,None];v[:,2]=abs(v[:,2])*1.1+.2;v*=r.gamma(2.,.20,(n,1));bp_=np.array([[*at(pos(max(0,q))),.012] for q in bt]);ev=r.normal(size=(900,3));ev/=np.linalg.norm(ev,axis=1)[:,None];ev[:,2]=abs(ev[:,2]);ev*=r.gamma(2.5,.34,(900,1))
    def pose(t):
        s=pos(t);x,y=at(s);on=t<TB_;gap=any(g<s<g+gw for g in G);k=.5+.5*abs(math.sin(t*61)*math.sin(t*37));zz=.012+(.05*math.sin(pi*(s-[g for g in G if g<s<g+gw][0])/gw) if gap else 0)
        sl.location=(x,y-.02,zz+.045);sl.data.energy=(1.5+1.6*k+(3 if gap else 0))*on
        for p,q in zip(gs.points,np.linspace(max(0,s-.30),s,60)):a=at(q);p.co=(*a,.0078,1);p.radius=max(.05,((q-s+.30)/.30)**.7)
        hot.default_value=14*(1 if on else math.exp(-(t-TB_)*2));go.hide_render=not on and t>TB_+1.5
        a=t-bt;ok=(a>0)&(a<.55);A=a[ok][:,None];p=bp_[ok]+v[ok]*A*.75;p[:,2]-=1.5*A[:,0]**2;w=v[ok]*.75-np.array([0,0,3.])*A;f=1-A[:,0]/.55;ps=[p];rs=[.0016*f+.0004];vs=[w]
        if t>=TB_:
            u=slowmo(t,TB_,.16,.09,.08);p=np.array([0,-.12,.05])+ev*u*1.5;p[:,2]=np.maximum(p[:,2]-1.8*u*u,.002);g=max(.12,math.exp(-(t-TB_)*1.1));ps.append(p);rs.append(np.full(900,.0016*g));vs.append(ev)
        p=np.concatenate(ps);drops(sk,p,np.concatenate(rs),SM,np.concatenate(vs),2.6);drops(core,np.array([[x,y,zz]]) if on else np.zeros((0,3)),np.array([.011+.005*k]),SM,None,2.2,2)
        h=t-TB_;b=0 if h<0 else 1+3.2*math.exp(-h*7)-.35*math.exp(-h*2)*abs(math.sin(h*30));fe.default_value=70*b;lp_.data.energy=13*b
        z=ss((t-.1)/2.7);look((mix(x*.75,0,z),mix(y,-.10,z),mix(.02,.088,z)),mix(.52,.36,z)+.10*out((t-TB_)/2.5),1.5,mix(-14,5,z)+3*seg(t,3,7),mix(30,11,z),2.2)
    return pose

# ---------------------------------------------------------------- Plumbing: coins into a glass that is already full
def coins():
    TD=[.30,.74,1.14,1.50,1.82,2.10,2.34,2.55,2.72,2.88];HIT=TD[-1]+.02;env('apartment',90,-2,60,.75,.8,rot=70,exp=.2,area=(20,(-1.0,-1.1,1.3),(0,0,.1),.6));table(wood_mat('wood',.8));G=juice('glass','#ffffff',1.);G.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.10;WM=juice('water','#eaf6ff',1.);WM.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.17;SM_=juice('splash','#fbfdff',1.);SM_.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.20;SM_.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(.95,.98,1,1);SM_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.0;go=metal('gold','#d9a441',.16);co=metal('copper','#c8703a',.2)
    R,H=.052,.150;g=lathe([(0,R-.002),(.002,R),(H,R+.004),(H+.0015,R+.0032),(H,R+.0022),(.010,R-.0022),(.0095,.001)],96,G,'glass');g.rotation_euler=(0,-pi/2,0)
    r=np.random.default_rng(6);wat=empty('w');wat.visible_shadow=False;nr=40;rs=np.linspace(0,1,nr)
    def cn(m):o=lathe([(-.0013,.0115),(-.0012,.0124),(-.0009,.0128),(.0009,.0128),(.0012,.0124),(.0013,.0115)],48,m,'coin');o.data.transform(Matrix.Rotation(-pi/2,4,'Y'));q=box(.007,.0012,.0030,(0,0,0),m,.0004);q.parent=o;return o
    pile=[]
    for i in range(64):
        a=r.uniform(0,2*pi);q=(R-.018)*math.sqrt(r.random());o=cn(go if r.random()<.7 else co);o.location=(q*math.cos(a),q*math.sin(a),.0125+i*.00078+r.uniform(0,.002));o.rotation_euler=(r.normal(0,.22),r.normal(0,.22),a);pile.append(o)
    fl=[(cn(go if i%3 else co),r.uniform(-.012,.012),r.uniform(-.012,.012),r.uniform(4,9),r.uniform(0,6)) for i in range(len(TD))]
    sp=empty('sp');v=r.normal(size=(len(TD),260,3));v/=np.linalg.norm(v,axis=2,keepdims=True);v[...,2]=abs(v[...,2])*1.5+.3;v*=r.gamma(2.,.13,(len(TD),260,1));v[-1]*=2.1;sr=r.gamma(1.6,.0006,260)+.0004
    SH=juice('sheet','#ffffff',1.);SH.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.13;shm_=empty('sheet');shm_.visible_shadow=False;pv=r.uniform(0,6,12);n=260;a=r.uniform(0,2*pi,n);t0=HIT+r.gamma(1.6,.35,n);vz=r.uniform(.10,.34,n);sz=r.gamma(2.,.0007,n)+.0007;run=empty('run');pud=empty('pud');pn=r.uniform(0,6,8);thr=empty('thr');nt=2600;ta=r.uniform(0,2*pi,nt);tv=np.stack([np.cos(ta),np.sin(ta),r.uniform(.3,1.5,nt)],1)*r.gamma(2.,.16,nt)[:,None];tr_=r.gamma(1.7,.0009,nt)+.0006
    def pose(t):
        S.cycles.transmission_bounces=24;S.cycles.max_bounces=28;S.cycles.transparent_max_bounces=24;full=ss(t/HIT);dome=.0028+.0052*full if t<HIT else mix(.008,.0004,out((t-HIT)/.35));rp=np.zeros(nr)
        for h in TD:
            u=t-h-.02
            if 0<u<.9:rp+=.0030*np.exp(-u*5)*np.sin((rs*5-u*16))*np.exp(-((rs*1.0-u*1.8)/.45)**2)
        wr=(R-.0016);top=H-.0002;prof=[(.0085,.002),(.0085,wr-.001),(.0112,wr)]+[(z,wr+(z/H)*.0044) for z in np.linspace(.03,top-.002,8)]+[(top+dome*(1-(q**2.6))+f,(wr+.0044)*q+.0002) for q,f in zip(rs[::-1],rp[::-1])]
        k=72;vs=[(x*math.cos(2*pi*j/k),x*math.sin(2*pi*j/k),z) for z,x in prof for j in range(k)];me=bpy.data.meshes.new('w');me.from_pydata(vs,[],[(i*k+j,i*k+(j+1)%k,i*k+k+(j+1)%k,i*k+k+j) for i in range(len(prof)-1) for j in range(k)]+[tuple(range(k))[::-1],tuple(range(len(vs)-k,len(vs)))]);me.update();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.materials.append(WM);old=wat.data;wat.data=me;bpy.data.meshes.remove(old)
        P=[];Q=[];Vv=[]
        for i,(o,x,y,w,f) in enumerate(fl):
            u=t-TD[i];z=H+.006+2.0*(-u)+1.2*u*u if u<0 else mix(H+.004,.055+.003*i,1-math.exp(-u*3.2));o.hide_render=bool(u<-.30);o.location=(x+.010*math.sin(f+max(0,u)*5)*(u>0),y,z);o.rotation_euler=(f+w*(u if u<0 else (1-math.exp(-u*3))/3),.3*math.sin(f+u*3),f)
            s=slowmo(t,TD[i]+.02,.14,.25,.05)
            if s>0:p=np.array([x,y,H+.006])+v[i]*s;p[:,2]-=2.6*s*s;ok=(p[:,2]>.002)&~((np.hypot(p[:,0],p[:,1])<R+.003)&(p[:,2]<H));P.append(p[ok]);Q.append(sr[ok]);Vv.append(v[i][ok])
        drops(sp,np.concatenate(P) if P else np.zeros((0,3)),np.concatenate(Q) if Q else None,SM_,np.concatenate(Vv) if Vv else None,1.2)
        u=t-t0;ok=u>0;zz=H-.001-vz*np.minimum(u,4)*(.35+.65*np.minimum(1,u*2));ok&=zz>.0005;rr_=R+.0046*(zz/H)+.0010;aa=a+.05*np.sin(zz*90+a*7);drops(run,np.stack([rr_*np.cos(aa),rr_*np.sin(aa),zz],1)[ok],sz[ok],SM_,np.tile([0,0,-1.],(ok.sum(),1)),2.6)
        old=shm_.data;me=bpy.data.meshes.new('sh');u=t-HIT
        if u>.01:                                        # one sheet of water sliding down the glass
            k=140;th=np.linspace(0,2*pi,k,endpoint=False);vf=.62+.20*np.sin(th*3+pv[0])+.13*np.sin(th*7+pv[1])+.09*np.sin(th*13+pv[2]);lo=np.maximum(.0006,H-.16*vf*(1-np.exp(-u*1.9))*1.35-.012*u);hi=np.maximum(lo+.0004,H+.001-.17*np.maximum(0,u-.55)*(.8+.35*np.sin(th*5+pv[3])));vs=[]
            for q in np.linspace(0,1,16):z=hi*(1-q)+lo*q;w=.0009*np.sin(th*9+z*160+u*7+pv[4])+.0007*np.sin(th*17-z*240+u*11+pv[5]);rd=R+.0045*(z/H)+.0012+(.0022+w)*math.sin(pi*min(1,.12+q*.88))**.5+.0022*math.exp(-((q-.93)/.06)**2);vs+=np.stack([rd*np.cos(th),rd*np.sin(th),z],1).tolist()
            me.from_pydata(vs,[],[(i*k+j,i*k+(j+1)%k,i*k+k+(j+1)%k,i*k+k+j) for i in range(15) for j in range(k)]);me.update();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.materials.append(SH)
        shm_.data=me;bpy.data.meshes.remove(old)
        s=slowmo(t,HIT,.20,.13,.10)
        if s>0:p=np.stack([(R+.002)*np.cos(ta),(R+.002)*np.sin(ta),np.full(nt,H)],1)+tv*s;p[:,2]-=2.4*s*s;ok=p[:,2]>.002;drops(thr,p[ok],tr_[ok],SM_,tv[ok],1.6)
        else:drops(thr,np.zeros((0,3)),None,WM)
        g=out((t-HIT-.25)/3.5)
        if t>HIT+.3:
            k=120;th=np.linspace(0,2*pi,k,endpoint=False);rad=(R+.004+.085*g)*(1+.10*np.sin(th*3+pn[0])+.07*np.sin(th*5+pn[1])+.04*np.sin(th*9+pn[2]));vs=[(q*rr*math.cos(b),q*rr*math.sin(b),z) for q,z in((1,.0002),(.985,.0016),(.95,.0026),(.6,.0028),(.05,.0028)) for b,rr in zip(th,rad)];me=bpy.data.meshes.new('p');me.from_pydata(vs,[],[(i*k+j,i*k+(j+1)%k,i*k+k+(j+1)%k,i*k+k+j) for i in range(4) for j in range(k)]+[tuple(range(4*k,5*k))]);me.update();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.materials.append(WM);old=pud.data;pud.data=me;bpy.data.meshes.remove(old)
        z=ss(t/2.8);look((0,0,mix(.055,.085,z)-.025*out((t-HIT-.2)/2)),mix(.25,.19,z)+.10*out((t-HIT-.1)/2),1.1,mix(-16,10,seg(t,0,7)),mix(9,13,z),2.4)
    return pose
# ---------------------------------------------------------------- Cleaning: squeegee, sponge and brush race down a filthy wall
def race():
    import inspect,hooks;src=inspect.getsource(hooks.wipe);src=src[src.index('\n')+1:src.index("    st=metal('steel'")];src=src.replace("wd=.232;K=[(-.222,.35),(0,1.30),(.222,2.25)]","wd=.205;K=[(-.225,0),(0,0),(.225,0)]");import textwrap
    g=dict(vars(hooks));exec(textwrap.dedent(src),g);ZV=g['ZV'];X=[-.225,0,.225];Z0,ZF=1.02,.36;r=np.random.default_rng(6);wd=.205
    F=[pch([0,.22,.8,1.4,2.0,2.5,3.1,7.4],y) for y in([0,0,.30,.44,.62,.74,.90,.98],[0,0,.18,.50,.66,.78,.92,1.0],[0,0,.22,.36,.56,.82,1.06,1.16])]
    st=metal('steel','#dfe3e8',.14);rb=plain('rubber','#17181b',.5);bl=plain('blue','#2B3BE5',.28,coat=.8);ye=plain('sponge','#ffce2e',.9,bump=1.,sc=140,var=.25);gn=plain('pad','#2f9e57',.95,bump=1.,sc=200);wo=wood_mat('handle',1.15,2);bris=plain('bristle','#f1e6cf',.7);E=[]
    def grp(*o):
        e=bpy.data.objects.new('g',None);C.objects.link(e)
        for q in o:q.parent=e
        E.append(e)
    grp(box(wd,.006,.020,(0,-.010,.0),rb,.0015),box(wd-.004,.014,.016,(0,-.018,.014),st,.004),box(.05,.022,.028,(0,-.028,.018),bl,.006),cyl(.0125,.20,(0,-.085,.080),bl,48,.005,(math.radians(40),0,0)))
    grp(box(wd-.02,.030,.085,(0,-.030,.042),ye,.010),box(wd-.02,.012,.085,(0,-.008,.042),gn,.005))
    bs=[cyl(.0042,.034,(x,-.018,z),bris,10,.0008,(pi/2,0,0)) for x in np.arange(-.088,.09,.0125) for z in np.arange(.006,.075,.0115)];grp(box(wd-.01,.026,.088,(0,-.046,.040),wo,.010),cyl(.013,.17,(0,-.11,.105),wo,48,.005,(math.radians(40),0,0)),*bs)
    ln=plain('line','#ff3b30',.4,em=.7);[box(.030,.0016,.013,(-.36+k*.050,-.0088,ZF),ln,.0003) for k in range(15)];fo=plain('foam','#f4f8fb',.25,coat=.5);nf=1300;P=[];wa=juice('water','#e8f5ff',.8);sp=empty('sp');bub=plain('conf','#ffd23a',.4)
    for i in range(3):P.append((empty(f'f{i}'),r.uniform(-.5,.5,nf),r.gamma(1.6,.010,nf),r.uniform(0,.020,nf),r.gamma(2.,.0019,nf)+.001))
    a=r.uniform(0,2*pi,(3,900));q=r.gamma(2.2,.28,(3,900));sv=np.stack([np.cos(a)*q,-abs(r.normal(.1,.5,(3,900))),np.sin(a)*q],2);sr=r.gamma(1.5,.0012,900)+.0007
    def pose(t):
        PP=[];QQ=[];V_=[]
        for i in range(3):
            L=F[i](t);z=Z0-(Z0-ZF)*L;hit=t>=.16
            for k,v in ZV:
                if k==i:v.default_value=z if hit else 9
            wob=.010*math.sin(t*(17,13,21)[i]+i)*(t<3.6);E[i].location=(X[i]+(wob if i else 0),-.16*(1-out((t-.0)/.16)) if t<.16 else 0,z+(.012*math.sin(t*30) if i==2 and t<3.5 else 0));E[i].rotation_euler=(0,wob*(2 if i else .6),0)
            o,fx,fz,fy,fs=P[i];dens=min(1,L*3+.25)*hit*(.55 if i==0 else 1);zz=z-.010-fz*(1.0 if i==0 else 1.5);sl=np.minimum(1,.3+L*2);drops(o,np.stack([X[i]+fx*wd,-.004-fy,zz],1) if dens else np.zeros((0,3)),fs*dens*sl+.0002,fo,None,1,1)
            for h,zc,g,m in((.16,Z0,1.0,1),(2.86,ZF,1.9,i==2)):
                u=slowmo(t,h,.16,.16,.10)
                if m and u>0:p=np.array([X[i],-.02,zc])+sv[i]*u*g;p[:,2]-=2.4*u*u;PP.append(p);QQ.append(sr);V_.append(sv[i])
        drops(sp,np.concatenate(PP) if PP else np.zeros((0,3)),np.concatenate(QQ) if QQ else None,fo,np.concatenate(V_) if V_ else None,.8)
        z=ss(t/2.8);look((mix(0,.03,z),0,mix(.86,.56,z)),mix(.80,.68,z)+.06*out((t-2.9)/2),1.7,mix(-11,8,seg(t,0,7)),2,4.0)
    return pose
# ---------------------------------------------------------------- HVAC: a torch against a block of ice
def ice():
    HIT=2.86;C1=[.42,1.25,2.05];env('hall',300,4,60,.10,.10,rot=30,exp=.3,area=(9,(1.0,.9,1.2),(0,0,.15),.6));table(plain('slab','#23262e',.3,bump=.2,sc=14,var=.4),0,-1.2,.9);lamp('AREA',16,(.35,.85,.75),(0,0,.14),(.55,.75,1),size=.5);lamp('AREA',9,(-.3,-1.3,.9),(0,0,.12),(.65,.8,1),size=.5)
    I=juice('ice','#dff1ff',.94);b=I.node_tree.nodes['Principled BSDF'];n=N(I.node_tree);o=n('ShaderNodeTexCoord').outputs['Object'];b.inputs['IOR'].default_value=1.31;I.node_tree.links.new(n('ShaderNodeBump',{'Height':n.noise(o,16,5),'Strength':.35,'Distance':.004}).outputs[0],b.inputs['Normal']);I.node_tree.links.new(n.m('ADD',.02,n.m('MULTIPLY',n.ramp(n.noise(o,7,6,.7),[(.5,(0,0,0)),(.75,(1,1,1))]),.35)),b.inputs['Roughness']);CR=plain('chip','#f4fbff',.35,tr=.6);CK=plain('crack','#000000',.4);cb=CK.node_tree.nodes['Principled BSDF'];cb.inputs['Alpha'].default_value=.17;cb.inputs['Emission Color'].default_value=(.72,.88,1,1);cb.inputs['Emission Strength'].default_value=1.1;cb.inputs['Specular IOR Level'].default_value=0
    W,Hh=.21,.27;bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=27,use_grid_fill=True)
    for v in bm.verts:
        p=V((v.co.x*W,v.co.y*W*.9,v.co.z*Hh));q=V([max(-h+.030,min(h-.030,c)) for c,h in zip(p,(W/2,W*.45,Hh/2))]);v.co=q+((p-q).normalized()*.030 if (p-q).length>1e-6 else V())
    bf=bm.copy();me=bpy.data.meshes.new('ice');bm.to_mesh(me);blk=sm(obj('ice',me,I));blk.location=(0,0,Hh/2);v0=np.array([v.co for v in me.vertices]);v0=v0+np.array([list(noise.noise_vector(V(q)*11)) for q in v0])*.007;v0[:,2]=np.maximum(v0[:,2],-Hh/2+.001);r=np.random.default_rng(5)
    sd=r.uniform(-.48,.48,(70,3))*np.array([W,W*.9,Hh]);sd[:30]=sd[:30]*.45+np.array([-.05,0,0]);ps=fracture(bf,sd,I,I,near=24);H0=Matrix.Translation((0,0,Hh/2));kk=[(V((c.x*11+.35+q.normal(0,.2),c.y*12-.25*q.random(),abs(c.z)*3+q.uniform(0,.6))),V(q.normal(size=3)).normalized(),q.uniform(3,14)) for q in(np.random.default_rng(3),) for _,c in ps]
    cks=[]
    for i,h in enumerate(C1):
        for j in range(9+5*i):
            m_=13;R0=r.uniform(.018,.050+.012*i);vs=[(0,0,0)]+[(q*math.cos(a),q*math.sin(a),r.normal(0,.004)) for a,q in zip(np.sort(r.uniform(0,2*pi,m_)),R0*r.uniform(.72,1.,m_))];me=bpy.data.meshes.new('c');me.from_pydata(vs,[],[(0,k,k%m_+1) for k in range(1,m_+1)]);q=obj('c',me,CK);q.location=(r.uniform(-.075,.05),r.uniform(-.05,.05),Hh/2+.03+r.uniform(-.075,.075));q.rotation_euler=tuple(r.uniform(0,3,3));cks.append((q,h+.02*j))
    def fl(nm,c1,c2,stg,pw):
        m=bpy.data.materials.new(nm);m.use_nodes=True;t=m.node_tree;t.nodes.clear();n=N(t);o=n('ShaderNodeTexCoord').outputs['Object'];x=n('ShaderNodeSeparateXYZ',{0:o}).outputs[0];w=n('ShaderNodeValue');fc=n('ShaderNodeLayerWeight',{0:.35}).outputs[1];ns=n('ShaderNodeTexNoise',{'Vector':n('ShaderNodeMapping',{0:n('ShaderNodeVectorMath',{0:o,1:n('ShaderNodeCombineXYZ',{0:w.outputs[0]}).outputs[0]},operation='SUBTRACT').outputs[0],'Scale':(9,40,40)}).outputs[0],'Scale':1.,'Detail':4}).outputs[0]
        al=n.m('MULTIPLY',n.m('POWER',n.m('SUBTRACT',1,fc),pw),n.ramp(ns,[(.32,(.25,)*3),(.62,(1,1,1))]));gr=n.ramp(n.m('DIVIDE',x,.26),[(0,lin(c1)),(.55,lin(c1)),(1,lin(c2))]);mx=n('ShaderNodeMixShader',{0:al,1:n('ShaderNodeBsdfTransparent').outputs[0],2:n('ShaderNodeEmission',{0:gr,1:stg}).outputs[0]});t.links.new(mx.outputs[0],n('ShaderNodeOutputMaterial').inputs[0]);return m,w.outputs[0]
    F1,w1=fl('fl1','#2a5bff','#ff8a2a',14,1.5);F2,w2=fl('fl2','#bfe0ff','#8fc4ff',38,1.2);A=(-.41,-.01,.165);fo=[]
    for m,rr,L in((F1,.026,.32),(F2,.011,.17)):q=lathe([(x*L,rr*(.35+1.5*x**.6)*(1-x**3)+.0006) for x in np.linspace(0,1,28)],40,m,'fl');q.location=A;q.visible_shadow=False;fo.append(q)
    br=metal('brass','#c99a4a',.16);st=metal('steel','#c9ccd2',.2);cyl(.016,.07,(A[0]-.030,A[1],A[2]),br,48,.003,(0,pi/2,0));cyl(.0095,.30,(A[0]-.20,A[1],A[2]),st,48,.002,(0,pi/2,0));fli=lamp('POINT',3,(-.16,-.05,.17),(0,0,0),(.45,.6,1),shadow_soft_size=.03);fl2=lamp('POINT',2,(-.10,-.10,.18),(0,0,0),(1,.55,.2),shadow_soft_size=.03);fli.visible_transmission=fl2.visible_transmission=fli.visible_glossy=fl2.visible_glossy=False
    WM=juice('water','#dff0ff',.8);dp=empty('dp');nd=2200;bt=r.uniform(.2,HIT+2,nd);dv=np.stack([r.normal(-.35,.35,nd),r.normal(-.15,.3,nd),r.uniform(0,.7,nd)],1);dr_=r.gamma(1.6,.0008,nd)+.0005;ex=empty('ex');ne=4200;ev=r.normal(size=(ne,3));ev/=np.linalg.norm(ev,axis=1)[:,None];ev[:,2]=abs(ev[:,2])*.8;ev*=r.gamma(2.2,.42,(ne,1));er=r.gamma(1.5,.0011,ne)+.0006;pu=lathe([(0,.18),(.0016,.176),(.0022,.16),(.0023,.002)],96,WM,'pud');pu.rotation_euler=(0,-pi/2,0)
    def pose(t):
        S.cycles.transparent_max_bounces=24;hit=t>=HIT;s=slowmo(t,HIT,.16,.12,.12);d=.145*ss(t/HIT);k=np.exp(-(((v0[:,1]-A[1])/.036)**2+((v0[:,2]+Hh/2-A[2])/.040)**2));vv=v0.copy();fr=np.clip((-v0[:,0]+W/2)/W,0,1);vv[:,0]+=k*d*fr;vv[:,1]*=1-.05*ss(t/HIT)*(1-v0[:,2]/Hh);blk.data.vertices.foreach_set('co',vv.astype('f').ravel());blk.data.update()
        show([blk],not hit);show([o for o,_ in ps]+[ex],hit)
        for q,h in cks:g=out((t-h)/.10);q.hide_render=bool(t<h or hit);q.scale=(g,g,g)
        if hit:
            for (o,c),(v,ax,w) in zip(ps,kk):fly(o,H0,c,v*1.1,ax,w,s,2.4,-Hh/2+.015)
            p=np.array([0,0,Hh/2])+ev*s*1.3;p[:,2]-=2.4*s*s;ok=p[:,2]>.002;drops(ex,p[ok],er[ok],CR,ev[ok],1.2)
        w1.default_value=t*1.6;w2.default_value=t*2.3;fk=1+.12*math.sin(t*57)+.10*math.sin(t*91);L=(.82+.40*ss(t/HIT))*fk if not hit else 1.15*fk
        for q,g in zip(fo,(1,1)):q.scale=(L,1+.05*math.sin(t*77),1+.05*math.cos(t*63))
        fli.data.energy=3.2*fk;fl2.data.energy=2.6*fk;fl2.location=(-.12+d*.7,-.09,.17);u=t-bt;ok=(u>0)&(u<.7)&(bt<HIT);p=np.stack([np.full(nd,-W/2)+np.minimum(bt/HIT,1)*.05,np.full(nd,A[1]-.01),np.full(nd,A[2])],1)[ok]+dv[ok]*u[ok][:,None];p[:,2]-=2.6*u[ok]**2;k=p[:,2]>.003;drops(dp,p[k],dr_[ok][k],WM,dv[ok][k],1.4);g=.25+.75*out((t-.3)/5);pu.scale=(1,g,g)
        j=sum(.006*math.exp(-(t-h)*9)*math.sin((t-h)*95)*(3 if h==HIT else 1) for h in C1+[HIT] if t>=h);z=ss(t/2.7);look((mix(-.13,-.02,z),0,mix(.165,.150,z)+j),mix(.42,.34,z)+.18*out((t-HIT)/1.8),1.4,mix(-20,8,seg(t,0,6)),mix(4,7,z),2.2)
    return pose

def bake2(name,dyn,still,balls,T,FPS=240):               # like bake, several moving bodies: [(object, f(t)->position, shape)]
    S.render.fps=FPS;S.frame_start=1;S.frame_end=int(T*FPS)+1;bpy.ops.rigidbody.world_add();w=S.rigidbody_world;w.substeps_per_frame=5;w.solver_iterations=20;w.point_cache.frame_end=S.frame_end;act=lambda o:setattr(bpy.context.view_layer.objects,'active',o)
    for o,m in dyn:act(o);bpy.ops.rigidbody.object_add(type='ACTIVE');r=o.rigid_body;r.mass=m;r.collision_shape='CONVEX_HULL';r.use_margin=True;r.collision_margin=.0006;r.friction=.6;r.restitution=.12;r.use_deactivation=True;r.use_start_deactivated=True;r.angular_damping=.12
    for o in still:act(o);bpy.ops.rigidbody.object_add(type='PASSIVE');o.rigid_body.collision_shape='CONVEX_HULL'
    for b,f,sh in balls:
        act(b);bpy.ops.rigidbody.object_add(type='PASSIVE');b.rigid_body.kinematic=True;b.rigid_body.collision_shape=sh;b.rigid_body.friction=.4
        for k in range(S.frame_end):b.location=f(k/FPS);b.keyframe_insert('location',frame=k+1)
    R=[]
    for k in range(S.frame_end):
        S.frame_set(k+1)
        if k%2==0:g=bpy.context.evaluated_depsgraph_get();R.append([[*(q:=o.evaluated_get(g).matrix_world).translation,*q.to_quaternion()] for o,_ in dyn])
    R=np.array(R,'f');np.savez_compressed(f'{D}/sim_{name}.npz',R=R,n=len(dyn));print('baked',R.shape,'moved',int((np.linalg.norm(R[-1,:,:3]-R[0,:,:3],axis=1)>.05).sum()));sys.exit()
def play(name,dyn,own,hitS):                             # returns f(sim time): places every piece; group w stays put until its own hit
    from mathutils import Quaternion
    Z=np.load(f'{D}/sim_{name}.npz');A=Z['R'];assert Z['n']==len(dyn),(Z['n'],len(dyn));own=np.array(own)
    for o,_ in dyn:o.rotation_mode='QUATERNION'
    def f(s):
        x=min(len(A)-1.001,max(0,s*120));i=int(x);k=x-i;P=A[i,:,:3]*(1-k)+A[i+1,:,:3]*k;a,b=A[i,:,3:],A[i+1,:,3:];b=np.where((a*b).sum(1,keepdims=True)<0,-b,b);Q=a*(1-k)+b*k
        for w,h in enumerate(hitS):
            g=own==w;b=int(max(0,h-.004)*120);e=cl((s-h+.004)/.035)
            if e<=0:P[g]=A[0,g,:3];Q[g]=A[0,g,3:]
            else:P[g]-=A[b,g,:3]-A[0,g,:3];qa=A[0,g,3:];qb=Q[g];qb=np.where((qa*qb).sum(1,keepdims=True)<0,-qb,qb);Q[g]=qa*(1-e)+qb*e
        for (o,_),p,q in zip(dyn,P,Q):o.location=p;o.rotation_quaternion=Quaternion(q).normalized()
    return f
def cube(sx,sy,sz,bev=0):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
    if bev:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=2,affect='EDGES')
    return bm
def puff(k,c,a0,at_,sz=(.5,1.1),sp=1.3,seed=0):          # soft dust cards: returns f(u, camera quaternion)
    from mathutils import Quaternion
    r=np.random.default_rng(seed+77);L=[]
    for j in range(k):
        m,t,_=mat(f'd{seed}{j}');t.nodes.clear();n=N(t);uv=n('ShaderNodeTexCoord').outputs['Object'];l=n('ShaderNodeVectorMath',{0:uv},operation='LENGTH').outputs[1];ns=n.noise(n('ShaderNodeVectorMath',{0:uv,1:(j*3.1,seed*7.,j*1.7)},operation='ADD').outputs[0],2.6,7,.62);al=n.m('MULTIPLY',n.ramp(l,[(.0,(1,1,1)),(.5,(0,0,0))]),n.ramp(ns,[(.40,(0,0,0)),(.72,(1,1,1))]));val=n('ShaderNodeValue');val.outputs[0].default_value=0
        sh=n('ShaderNodeMixShader',{0:n.m('MULTIPLY',al,val.outputs[0]),1:n('ShaderNodeBsdfTransparent').outputs[0],2:n('ShaderNodeAddShader',{0:n('ShaderNodeBsdfDiffuse',{0:(*lin(c),1)}).outputs[0],1:n('ShaderNodeEmission',{0:(*lin(c),1),1:.16}).outputs[0]}).outputs[0]});t.links.new(sh.outputs[0],n('ShaderNodeOutputMaterial').inputs[0])
        bpy.ops.mesh.primitive_plane_add(size=1);o=bpy.context.object;o.data.materials.append(m);o.visible_shadow=False;d=V(r.normal(size=3)).normalized();L.append((o,val.outputs[0],V(at_)+d*sz[0]*.3,d*r.uniform(.3,1)*sp,r.uniform(*sz),r.uniform(0,6)))
    def f(u):
        cq=cam.rotation_euler.to_quaternion()
        for o,vl,p,v,z,ph in L:
            o.hide_render=bool(u<=0)
            if u>0:g=1-math.exp(-u*4);o.location=p+v*g*.6;o.scale=(z*(.35+1.7*g),)*3;o.rotation_euler=(cq@Quaternion((0,0,1),ph+u*.4)).to_euler();vl.default_value=a0*cl(u/.03)*(1-.5*cl(u/.8))
    return f
# ---------------------------------------------------------------- Roofing: golf ball, bowling ball, wrecking ball
def roof2():
    HF=[.36,1.55,2.88];hs=[.35,1.05,1.75];X=[-2.0,0,2.0];Rb=[.05,.17,.34];TI=math.radians(20);Zt=1.25;ct,st_=math.cos(TI),math.sin(TI)
    env('sky',120,6,80,.95,.8,rot=30,exp=.1,dist=14,z=3,sun=(4.6,(-1.6,-1.4,2.2),(1,.92,.78)));r=np.random.default_rng(12)
    m,t,b=mat('clay');n=N(t);tc=n('ShaderNodeTexCoord').outputs['Object'];oi=n('ShaderNodeObjectInfo').outputs['Random'];f=n.noise(n('ShaderNodeVectorMath',{0:tc,1:n('ShaderNodeCombineXYZ',{0:n.m('MULTIPLY',oi,9.)}).outputs[0]},operation='ADD').outputs[0],18,8,.68);t.links.new(n.mix(n.ramp(f,[(.36,(.7,)*3),(.62,(0,0,0))]),n.ramp(oi,[(0,lin('#a8492c')),(.4,lin('#c05f3a')),(.75,lin('#cf7447')),(1,lin('#8e3c26'))]),lin('#5e2d20')),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.8;t.links.new(n('ShaderNodeBump',{'Height':f,'Strength':.6,'Distance':.003}).outputs[0],b.inputs['Normal']);inn=plain('clay in','#d98257',.95,bump=.8,sc=40,var=.3);wd=wood_mat('batten',1.1,.8);wn=plain('wood in','#dcb07a',.8,bump=.6,sc=50)
    M=lambda x,u,h:V((x,u*ct-h*st_,Zt+u*st_+h*ct));Rt=Matrix.Rotation(TI,4,'X');dyn=[];own=[];still=[]     # u runs up the slope, h off it
    W=1.9;tw,tl=.19,.30
    for g in range(3):
        for j in range(8):                               # battens
            u=-.95+j*.27
            if g==2 and abs(u)<.45:
                bm=cube(W,.05,.036,.002);bm.transform(Rt);sd=np.stack([np.sort(r.uniform(-.8,.8,9)),r.uniform(-.01,.01,9),r.uniform(-.01,.01,9)],1)
                for o,c in fracture(bm,sd,wd,wn,near=9):o.location=c+M(X[g],u,-.020);dyn.append((o,.5));own.append(g)
            else:q=box(W,.05,.036,M(X[g],u,-.020),wd,.003);q.rotation_euler.x=TI;still.append(q)
        for j in range(8):
            for i in range(10):
                x=X[g]-W/2+tw/2+i*tw;u=-.90+j*.255;h=.014+.0;d=math.hypot(x-X[g],u);bm=cube(tw-.006,tl,.016,.003);tilt=Matrix.Rotation(TI-.055,4,'X');bm.transform(tilt);p=M(x,u,.012+.010)
                k=0 if g==0 else (r.integers(4,8) if d<(.26 if g==1 else .62) else 0)
                if k:
                    for o,c in fracture(bm,r.uniform(-.5,.5,(int(k),3))*np.array([tw,tl,.01]),m,inn):o.location=p+c;dyn.append((o,.25));own.append(g)
                else:me=bpy.data.meshes.new('t');bm.to_mesh(me);bm.free();o=obj('t',me,m);o.location=p;dyn.append((o,1.4));own.append(g)
        for x in(-W/2+.05,W/2-.05):q=box(.07,2.3,.14,M(X[g]+x,0,-.11),wd,.004);q.rotation_euler.x=TI;still.append(q)
    wh=plain('golf','#f7f7f4',.35,coat=.4);bm_=wh.node_tree;nn=N(bm_);v=nn('ShaderNodeTexVoronoi',{'Scale':26.});bm_.links.new(nn('ShaderNodeTexCoord').outputs['Object'],v.inputs['Vector']);bm_.links.new(nn('ShaderNodeBump',{'Height':v.outputs[0],'Strength':.9,'Distance':.004}).outputs[0],bm_.nodes['Principled BSDF'].inputs['Normal'])
    bw=plain('bowl','#1b2fd6',.08,coat=1,var=.5,sc=7);ir=metal('iron','#7b7d82',.35);B=[]
    for rr,mm in zip(Rb,(wh,bw,ir)):bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=rr);o=sm(bpy.context.object);o.data.materials.append(mm);B.append(o)
    for a in(0,.9,1.8):c=cyl(.020,.03,(0,0,0),plain('hole','#05060c',.9),24,.002);c.parent=B[1];c.location=(.055*math.cos(a+3.6),-.150+.02*math.sin(a),.045*math.sin(a+3.6)+.05);c.rotation_euler=(pi/2,0,0)
    zc=[Zt+(.03+q)/ct for q in Rb]
    def path(i):
        def f(s):
            u=s-hs[i]
            if u<0:return V((X[i],0,zc[i]-6.*u))
            if i==0:return V((X[i]+.5*u,-.5*u,zc[i]+3.4*u-4.9*u*u*.9))
            return V((X[i],-.15*u*(i==1),zc[i]-(1.6*u+1.2*u*u if i==1 else 6.5*u)))
        return f
    fs=[path(i) for i in range(3)];print('pieces',len(dyn))
    if sys.argv[2]=='bake':bake2('roof2',dyn,still,[(o,f,'SPHERE') for o,f in zip(B,fs)],hs[2]+.8)
    go=play('roof2',dyn,own,[99]+hs[1:]);warp=pch([0,HF[0],.85,HF[1],2.1,HF[2],3.5,5,7.5],[hs[0]-.10,hs[0]+.004,hs[0]+.20,hs[1]+.004,hs[1]+.13,hs[2]+.004,hs[2]+.12,hs[2]+.30,hs[2]+.55])
    cp=[empty(f'c{i}') for i in range(3)];cm=plain('chip','#b9603c',.95);cs=[]
    for i,k in enumerate((160,1600,5200)):a=r.uniform(0,2*pi,k);q=r.gamma(2.,(.25,.45,.85)[i],k);cs.append((np.stack([np.cos(a)*r.uniform(0,Rb[i],k),np.sin(a)*r.uniform(0,Rb[i],k)*ct,np.zeros(k)],1),np.stack([np.cos(a)*q,np.sin(a)*q-.4*(i>0),r.uniform(.6,2.6,k)*(.6,.9,1.3)[i]],1),r.gamma(1.4,.0026,k)+.0010))
    du=[puff(8,'#d8b49c',.30,(X[1],-.1,Zt+.1),(.3,.6),.7,1),puff(20,'#d8b49c',.55,(X[2],-.1,Zt+.15),(.5,1.0),1.3,2)]
    def pose(t):
        S.cycles.transparent_max_bounces=40;s=warp(t);go(s)
        for o,f in zip(B,fs):o.location=f(s);o.rotation_euler=(s*2.2,.3,0)
        for i,(p0,v,q) in enumerate(cs):
            u=s-hs[i];p=p0[:0] if u<=0 else np.array([X[i],0,Zt+.05])+p0+v*(1-math.exp(-u*2.5))/2.5*1.3-np.array([0,0,1])*4.9*u*u;drops(cp[i],p,q if u>0 else q[:0],cm,v if u>0 else None,.15);cp[i].data.polygons.foreach_set('use_smooth',[False]*len(cp[i].data.polygons))
        cx=pch([0,.75,1.45,2.05,2.7,7.5],[X[0],X[0]+.15,X[1]-.05,X[1]+.1,X[2],X[2]])(t);j=sum((.006,.02,.045)[i]*math.exp(-(t-h)*8)*math.sin((t-h)*95) for i,h in enumerate(HF) if t>=h);k=out((t-HF[2])/2.4);w=pch([0,.8,1.6,2.1,2.8,3.4,7.5],[1.0,1.05,1.35,1.4,1.9,2.2,2.5])(t)
        look((cx,-.05,Zt+.02+j),w,5.0,mix(-16,12,seg(t,0,7)),mix(24,30,seg(t,0,3)),2.0)
        for f,h in zip(du,hs[1:]):f(s-h)
    return pose
# ---------------------------------------------------------------- Auto repair: a tall truck and a low bridge (told in the truck's own frame)
def truck():
    HIT=2.84;Vf=lambda t:pch([0,HIT,3.3,4.6,7.5],[0,1,1.055,1.12,1.17])(t);r=np.random.default_rng(21);L0=17.5   # bridge distance in metres
    env('park',150,3,80,.9,.8,rot=40,exp=.1,dist=40,z=6,sun=(5.2,(1.5,1.9,2.3),(1,.93,.80)))
    wt=plain('white','#f3f2ee',.35,coat=.4);bl=plain('blue','#2338d8',.25,coat=.8);bk=plain('blk','#14151b',.55);gl=plain('gl','#0c1220',.05,coat=1);ch=metal('chrome','#d6d9de',.12);inn=plain('in','#d9dde2',.6);ta=plain('tail','#ff2b1a',.3,em=2.2);hd=plain('head','#fff6dd',.3,em=6)
    WX,HX,LX=2.2,2.35,4.6;zb=1.0;dyn=[];own=[];K=[]
    # cargo box: front, roof and sides from pieces that can tear, rest solid. +y is forward
    def panel(sx,sy,sz,loc,k,wts):
        sd=np.stack([r.uniform(-.5,.5,k)*sx,(r.beta(3,1.2,k)-.5)*sy if sy>1 else r.uniform(-.5,.5,k)*sy,(r.beta(3,1.2,k)-.5)*sz if sz>1 else r.uniform(-.5,.5,k)*sz],1)
        for o,c in fracture(cube(sx,sy,sz),sd,wt,inn,near=200):o.location=c+V(loc);dyn.append((o,1.2));own.append(0)
    panel(WX,.04,HX,(0,LX/2,zb+HX/2),70,1);panel(WX,LX,.04,(0,0,zb+HX+.02),110,1);panel(.04,LX,HX,(-WX/2,0,zb+HX/2),90,1);panel(.04,LX,HX,(WX/2,0,zb+HX/2),60,1)
    fl_=box(WX+.06,LX+.1,.14,(0,0,zb-.09),bk,.02);bx=[plain(f'b{i}',c,.8,var=.2) for i,c in enumerate(('#c99a63','#b9854f','#d8ae78','#2B3BE5'))];tp=plain('tape','#efe2c4',.5)
    for k in range(5):
        for i in range(4):
            for j in range(7):
                if r.random()<.88:o=box(.46,.52,.40,(-.78+i*.52,-1.9+j*.60+.0,zb+.215+k*.42),bx[int(r.integers(4)) if r.random()<.5 else 0],.012);q=box(.06,.524,.404,(0,0,0),tp,.004);q.parent=o;o.data.polygons.foreach_set('use_smooth',[False]*len(o.data.polygons));dyn.append((o,2.5));own.append(0)
    cab=[box(2.05,1.5,1.0,(0,3.35,1.15),bl,.12),box(1.95,1.15,.95,(0,3.05,2.0),bl,.16),box(1.72,.06,.66,(0,3.63,2.05),gl,.03),box(2.0,.80,.58,(0,3.12,2.08),gl,.05),box(2.1,.16,.28,(0,4.12,.70),ch,.05),box(1.1,.05,.42,(0,4.11,1.15),bk,.03),box(1.0,7.2,.22,(0,.9,.72),bk,.02)]
    for x in(-.80,.80):cab.append(box(.30,.06,.20,(x,4.12,1.12),hd,.03))
    wheels=[]
    for y in(3.25,-1.35):
        for x in(-.98,.98):q=cyl(.50,.30,(x,y,.50),bk,64,.05,(0,pi/2,0));h2=cyl(.27,.32,(x,y,.50),ch,32,.03,(0,pi/2,0));wheels+=[q,h2]
    sig=[plain('conc','#a9a69f',.9,bump=.7,sc=3,var=.45)];BR=bpy.data.objects.new('br',None);C.objects.link(BR);zl=3.12;BH=[]
    beam=box(20,1.5,1.3,(2,0,zl+.65),metal('girder','#66717a',.5),.03);BH.append(beam);[BH.append(box(1.2,2.0,5,(x,0,2.4),sig[0],.05)) for x in(-4.4,10.5)];ye=plain('ye','#ffcf1f',.45);[BH.append(q) for q in(box(2.7,.03,.62,(0,.78,zl+.52),ye,.02),box(2.6,.032,.52,(0,.785,zl+.52),bk,.02),box(2.54,.034,.46,(0,.79,zl+.52),ye,.02),text('CLEARANCE 10 FT',.25,(0,.812,zl+.52),bk,(pi/2,0,pi)))]
    [BH.append(box(.45,.02,.16,(-3.6+i*.9,.77,zl+.09),ye if i%2 else bk,.004)) for i in range(10)]
    for o in BH:
        if o is not beam:o.parent=BR
    yb=lambda s:V((2,LX/2+.80+7.5*(.25-s),zl+.65))          # beam meets the box front at sim .25
    if sys.argv[2]=='bake':bake2('truck',dyn,[fl_],[(beam,lambda s:yb(s) if s<.62 else yb(.62)+V((0,-1.6*(1-math.exp(-(s-.62)*3)),0)),'BOX')],1.5)
    go=play('truck',dyn,own,[.25]);ys=lambda s:(yb(s) if s<.62 else yb(.62)+V((0,-1.6*(1-math.exp(-(s-.62)*3)),0))).y
    ws=pch([0,HIT-.03,HIT,3.25,4.6,6.2,7.5],[0,.249,.253,.56,.88,1.14,1.3])
    m,t_,b=mat('road');n=N(t_);v=n('ShaderNodeValue');P=n('ShaderNodeVectorMath',{0:n('ShaderNodeNewGeometry').outputs['Position'],1:n('ShaderNodeCombineXYZ',{1:v.outputs[0]}).outputs[0]},operation='ADD').outputs[0];x,y,_=n('ShaderNodeSeparateXYZ',{0:P}).outputs;g=n.noise(P,28,6,.7);big=n.noise(P,.7,5,.6);t_.links.new(n.ramp(n.m('ADD',n.m('MULTIPLY',g,.5),n.m('MULTIPLY',big,.5)),[(.3,lin('#3c3d41')),(.7,lin('#6d6e72'))]),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.85;t_.links.new(n('ShaderNodeBump',{'Height':g,'Strength':.5,'Distance':.01}).outputs[0],b.inputs['Normal']);box(9,90,.1,(0,12,-.05),m,.001);off=v.outputs[0]
    gm,t_,b=mat('verge');n=N(t_);P=n('ShaderNodeNewGeometry').outputs['Position'];t_.links.new(n.ramp(n.noise(P,9,8,.7),[(.35,lin('#3c5a22')),(.65,lin('#86a04a'))]),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.95;[box(60,90,.1,(sx*34.5,12,-.04),gm,.001) for sx in(-1,1)]
    dash=[box(.14,1.6,.02,(0,0,.004),plain('ln','#f1efe6',.7),.002) for _ in range(14)];post=[[box(.10,.10,.9,(sx*4.8,0,.45),wt,.02) for sx in(-1,1)] for _ in range(12)]
    cn=2600;a=r.uniform(0,2*pi,cn);cv=np.stack([r.normal(0,1.6,cn),r.uniform(-4.,1.5,cn),r.uniform(0,3.4,cn)],1);cp=empty('cp');cq=np.stack([r.uniform(-1.1,1.1,cn),np.full(cn,LX/2),r.uniform(zl-.1,zl+.3,cn)],1);cr=r.gamma(1.5,.007,cn)+.004;cm=plain('bits','#e9ebee',.5);du=puff(14,'#dcd6cb',.40,(0,LX/2-.6,zl+.1),(1.2,2.4),2.4,3)
    def pose(t):
        S.cycles.transparent_max_bounces=40;pre=t<HIT;s=ws(t);dist=L0*(1-t/HIT)**1.15 if pre else 0;go(s);y0=LX/2+.80+dist if pre else ys(s);beam.location=(2,y0,zl+.65);BR.location=(0,y0,0);run=-(y0)
        off.default_value=run*1.0
        for i,q in enumerate(dash):q.location.y=(run*-1+i*4.2)%58.8-18
        for i,p in enumerate(post):
            for q in p:q.location.y=(-run+i*5.)%60-18
        for q in wheels:q.rotation_euler=(run/.5*-1,pi/2,0)
        bump=.012*math.sin(t*23)*(pre)
        for q in cab:pass
        u=max(0,s-.25);p=cq+cv*(1-math.exp(-u*2))/2*1.6-np.array([0,0,1])*4.9*u*u;ok=(p[:,2]>.02)&(u>0);drops(cp,p[ok],cr[ok],cm,cv[ok],.10);cp.data.polygons.foreach_set('use_smooth',[False]*len(cp.data.polygons))
        z=ss(t/2.7);j=sum(.07*math.exp(-(t-h)*8)*math.sin((t-h)*95) for h in(HIT,) if t>=h)+.010*math.sin(t*31)*pre;k=out((t-HIT)/2.2)
        look((mix(.2,0,z),mix(1.0,1.9,z)-1.5*k,mix(1.7,2.05,z)+j),mix(6.2,4.7,z)+1.3*k,mix(9.5,8.2,z),mix(146,122,z)+8*k,mix(7,6,z)+4*k,5.6);du(u)
    return pose
# ---------------------------------------------------------------- Landscaping: which way will the tree fall
def tree():
    HIT=2.86;CH=[.34,.95,1.50];r=np.random.default_rng(31);env('park',130,2,80,.9,.8,rot=0,exp=.15,dist=30,z=5,sun=(4.8,(-1.4,-1.5,2.2),(1,.92,.76)))
    gm,t_,b=mat('grass');n=N(t_);P=n('ShaderNodeNewGeometry').outputs['Position'];t_.links.new(n.ramp(n.m('ADD',n.m('MULTIPLY',n.noise(P,3,8,.7),.6),n.m('MULTIPLY',n.noise(P,60,4,.7),.4)),[(.3,lin('#3d6a1f')),(.55,lin('#6d9a34')),(.75,lin('#a3bf55'))]),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.9;t_.links.new(n('ShaderNodeBump',{'Height':n.noise(P,70,5,.7),'Strength':1.,'Distance':.03}).outputs[0],b.inputs['Normal']);box(80,80,.2,(0,20,-.1),gm,.01)
    nb=90000;bx=r.normal(0,2.6,nb);by=r.uniform(-4.5,4,nb);bh=r.uniform(.05,.13,nb);ba=r.uniform(0,pi,nb);w=.006;vs=np.stack([np.stack([bx-np.cos(ba)*w,by-np.sin(ba)*w,np.zeros(nb)],1),np.stack([bx+np.cos(ba)*w,by+np.sin(ba)*w,np.zeros(nb)],1),np.stack([bx+r.normal(0,.03,nb),by+r.normal(0,.03,nb),bh],1)],1).reshape(-1,3);me=bpy.data.meshes.new('bl');me.vertices.add(nb*3);me.vertices.foreach_set('co',vs.astype('f').ravel());me.loops.add(nb*3);me.loops.foreach_set('vertex_index',np.arange(nb*3,dtype='i'));me.polygons.add(nb);me.polygons.foreach_set('loop_start',np.arange(0,nb*3,3,dtype='i'));me.update(calc_edges=True);obj('bl',me,plain('blade','#79a63a',.6))
    m,t_,b=mat('bark');n=N(t_);o=n('ShaderNodeTexCoord').outputs['Object'];f=n.noise(n('ShaderNodeMapping',{0:o,'Scale':(2.2,16,16)}).outputs[0],1.4,8,.7);t_.links.new(n.ramp(f,[(.3,lin('#2e2119')),(.55,lin('#6b5140')),(.75,lin('#9b8068'))]),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.95;t_.links.new(n('ShaderNodeBump',{'Height':f,'Strength':1.,'Distance':.03}).outputs[0],b.inputs['Normal']);cut_=plain('cut','#e6bf86',.8,bump=.5,sc=30,var=.2)
    zc=.62;st=lathe([(0,.36),(.06,.29),(.2,.235),(zc-.05,.215),(zc-.03,.205),(zc-.028,.01)],40,m,'stump');st.rotation_euler=(0,-pi/2,0);dk=cyl(.203,.012,(0,0,zc-.026),cut_,64,.002);T=bpy.data.objects.new('T',None);C.objects.link(T);T.location=(0,0,zc)
    tr=lathe([(0,.01),(.002,.20),(.05,.212),(1.2,.185),(2.6,.15),(4.2,.10),(5.4,.05)],40,m,'trunk');tr.rotation_euler=(0,-pi/2,0);tr.parent=T;d2=cyl(.198,.01,(0,0,.0),cut_,64,.002);d2.parent=T;lm=[plain(f'lf{i}',c,.55) for i,c in enumerate(('#3f7a2a','#5b9a35','#86b944'))]
    for i,g in enumerate(lm):
        k=15000;ce=[(0,0,3.6,1.25),(-.75,.1,2.9,.85),(.8,-.1,3.0,.9),(.1,-.65,2.8,.8),(0,.6,3.1,.9),(.1,0,4.7,.95),(-.4,.2,4.1,.9),(.45,-.2,4.2,.9)];ci=r.integers(0,len(ce),k);c=np.array(ce)[ci];d=r.normal(size=(k,3));d/=np.linalg.norm(d,axis=1)[:,None];p=c[:,:3]+d*(c[:,3]*r.uniform(.45,1.,k)**.5)[:,None]*np.array([1,1,.85]);a=r.normal(size=(k,3));a/=np.linalg.norm(a,axis=1)[:,None];bb=np.cross(a,r.normal(size=(k,3)));bb/=np.linalg.norm(bb,axis=1)[:,None];s=r.uniform(.035,.07,k)[:,None];vs=np.stack([p-a*s,p+bb*s*.45,p+a*s,p-bb*s*.45],1).reshape(-1,3);me=bpy.data.meshes.new('lv');me.vertices.add(k*4);me.vertices.foreach_set('co',vs.astype('f').ravel());me.loops.add(k*4);me.loops.foreach_set('vertex_index',np.arange(k*4,dtype='i'));me.polygons.add(k);me.polygons.foreach_set('loop_start',np.arange(0,k*4,4,dtype='i'));me.update(calc_edges=True);o=obj('lv',me,g);o.parent=T
    for a,z,l in((.3,2.2,1.0),(2.4,2.4,.9),(4.1,2.0,.8),(5.2,2.7,.9)):q=lathe([(0,.07),(l,.02)],16,m,'br');q.parent=T;q.location=(0,0,z);q.rotation_euler=(0,-math.radians(48),a)
    # left: a swing. right: the shed it lands on
    pk=plain('fence','#f4f1ea',.6,bump=.3,sc=12);[box(.11,.03,1.05,(-4.6+i*.17,2.6,.52),pk,.02) for i in range(56)];[box(9.6,.04,.10,(0,2.63,z),pk,.01) for z in(.35,.80)]
    rd=plain('shed','#b3302a',.6,bump=.3,sc=10,var=.25);ro=plain('roof','#3a3f4c',.7,var=.3);wi=plain('w in','#d9b583',.8);PS=[];q0=np.random.default_rng(5);SX=2.75
    for sx,sy,sz,loc,rot,mm,k in((1.5,.05,1.35,(SX,-.55,.68),0,rd,46),(1.5,.05,1.35,(SX,.75,.68),0,rd,26),(.05,1.3,1.35,(SX-.75,.1,.68),0,rd,34),(.05,1.3,1.35,(SX+.75,.1,.68),0,rd,20),(1.75,.95,.06,(SX,-.36,1.62),.62,ro,44),(1.75,.95,.06,(SX,.56,1.62),-.62,ro,34)):
        bm=cube(sx,sy,sz);bm.transform(Matrix.Rotation(rot,4,'X'));sd=q0.uniform(-.5,.5,(k,3))*np.array([sx,sy,sz]);sd=sd@np.array(Matrix.Rotation(-rot,3,'X'))
        for o,c in fracture(bm,sd,mm,wi,near=20):H=Matrix.Translation(loc);v=V((c.x*1.2+q0.normal(0,.5)+.4,(loc[1]+c.y-.1)*1.6+q0.normal(0,.5)-.3,q0.uniform(.2,2.6)*(1 if loc[2]>1 else .55)));PS.append((o,H,c,v,V(q0.normal(size=3)).normalized(),q0.uniform(1,7),loc[2]))
    door=[box(.62,.03,1.0,(SX-.1,-.585,.52),pk,.01)]
    ax=bpy.data.objects.new('ax',None);C.objects.link(ax);hn=cyl(.017,.75,(0,0,0),wood_mat('handle',1.2,2),32,.005,(0,pi/2,0));hn.location=(-.36,0,0);hd=box(.10,.045,.20,(.02,0,0),metal('steel','#cfd3d9',.15),.006);hd2=box(.05,.05,.21,(-.03,0,0),plain('axred','#2B3BE5',.4),.006)
    for o in(hn,hd,hd2):o.parent=ax
    cp=empty('cp');k=700;cv=[np.stack([-abs(r.normal(.6,.5,k)),r.normal(-.5,.6,k),r.uniform(.2,1.8,k)],1) for _ in CH];cr=r.gamma(1.6,.0055,k)+.003;lf=empty('lf');nl=5200;lp0=np.stack([r.uniform(1.6,4.6,nl),r.normal(0,1.0,nl),r.uniform(.8,2.6,nl)],1);lv=np.stack([r.normal(.4,1.2,nl),r.normal(-.5,1.2,nl),r.uniform(.2,2.4,nl)],1);du=puff(16,'#d9cfb6',.42,(SX,-.4,.7),(1.0,2.0),2.0,4)
    ang=pch([0,.34,.95,1.2,1.5,1.9,2.3,2.6,HIT,2.95,3.3,7.5],[0,0,.012,-.030,-.045,.05,.22,.62,1.30,1.335,1.32,1.33])
    def pose(t):
        S.cycles.transparent_max_bounces=40;a=(-.030*ss((t-.34)/.3) if t<.95 else 0);A_=ang(t) if t>.95 else a;T.rotation_euler=(0,A_,0);T.location=(.10*ss((t-1.9)/.9),0,zc+.03*ss((t-1.9)/.9)*(t<HIT))
        i=max([q for q,h in enumerate(CH) if t>=h-.40],default=0);u=t-CH[i];sw=1-ss((u+.26)/.26) if u<0 else .0;bkw=ss((u-.22)/.25)*(i<2 or 1);ax.location=(-.24-.55*max(sw,bkw),-.10-.35*max(sw,bkw),zc+.02+.42*max(sw,bkw));ax.rotation_euler=(0,-.9*max(sw,bkw),.35);[setattr(o,'hide_render',bool(t>2.1)) for o in(hn,hd,hd2)]
        P=[];Q=[]
        for h,v in zip(CH,cv):
            s=slowmo(t,h,.3,.4,.05)
            if 0<s:p=np.array([-.20,-.08,zc])+v*s*1.1;p[:,2]-=3.6*s*s;ok=p[:,2]>.01;P.append(p[ok]);Q.append(cr[ok])
        drops(cp,np.concatenate(P) if P else np.zeros((0,3)),np.concatenate(Q) if Q else None,cut_);cp.data.polygons.foreach_set('use_smooth',[False]*len(cp.data.polygons))
        s=slowmo(t,HIT-.03,.17,.12,.14)
        for o,H,c,v,x,w,z in PS:
            fly(o,H,c,v*1.5,x,w*(s>0),s,3.6,-z+.03) if s>0 else setattr(o,'matrix_world',H@Matrix.Translation(c))
        for d in door:d.location=(SX-.1,-.585-1.4*s,.52-min(.45,.6*s));d.rotation_euler=(1.3*min(1,s*2.2),0,.3*s)
        p=lp0+lv*s*1.6;p[:,2]-=1.2*s*s;p[:,2]=np.maximum(p[:,2],.02);drops(lf,p if s>0 else p[:0],np.full(nl,.022) if s>0 else None,lm[1],lv,.9,0)
        z=ss((t-1.6)/1.2);j=sum((.012,.012,.014,.07)[i]*math.exp(-(t-h)*8)*math.sin((t-h)*95) for i,h in enumerate(CH+[HIT]) if t>=h);k=out((t-HIT)/2.2)
        look((mix(-.05,1.55,z),-.1,mix(.95,1.35,z)+j-.2*k),mix(1.9,4.3,z)+.4*k,mix(5.5,8,z),mix(-24,-8,z)+4*seg(t,3,7),mix(6,9,z),2.6);du(s)
    return pose
HOOKS.update(press=press,drip=drip,spark=spark,coins=coins,race=race,ice=ice,roof2=roof2,truck=truck,tree=tree)
if __name__=='__main__':render(HOOKS[sys.argv[1]]())
