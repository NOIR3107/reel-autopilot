"""Clay-toy people for the story reels. person(cfg) builds one; pose with hands, elbows, head turn, eyes."""
from kit import *
import mathutils
def sm(o):o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));return o
def cloth(nm,c,sc=1.,rib=0):
    m,t,b=mat(nm);n=N(t);o=n('ShaderNodeTexCoord').outputs['Object'];w=n.noise(o,300*sc,3,.6);f=n.noise(o,9,5,.6);t.links.new(n.mix(n.ramp(f,[(.35,(0,0,0)),(.7,(1,1,1))]),tuple(q*.72 for q in lin(c)),lin(c)),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.92;b.inputs['Sheen Weight'].default_value=.35;b.inputs['Sheen Roughness'].default_value=.4
    h=n.m('ADD',n.m('MULTIPLY',w,.25),n.m('MULTIPLY',f,1.1))
    if rib:x=n('ShaderNodeSeparateXYZ',{0:o}).outputs;a=n.m('ARCTAN2',x[1],x[0]);h=n.m('ADD',h,n.m('MULTIPLY',n.m('SINE',n.m('MULTIPLY',a,rib)),.8))
    t.links.new(n('ShaderNodeBump',{'Height':h,'Strength':.55,'Distance':.004}).outputs[0],b.inputs['Normal']);return m
def skin(nm,c):
    m,t,b=mat(nm);n=N(t);o=n('ShaderNodeTexCoord').outputs['Object'];f=n.noise(o,14,4,.6);t.links.new(n.mix(n.ramp(f,[(.4,(0,0,0)),(.75,(1,1,1))]),lin(c),tuple(min(1,q*k) for q,k in zip(lin(c),(1.08,.80,.76)))),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.48;b.inputs['Subsurface Weight'].default_value=.22;b.inputs['Subsurface Radius'].default_value=(.05,.018,.010);b.inputs['Subsurface Scale'].default_value=.35;t.links.new(n('ShaderNodeBump',{'Height':n.noise(o,190,3),'Strength':.10,'Distance':.002}).outputs[0],b.inputs['Normal']);return m
def pl(nm,c,r=.4,coat=0,em=0):
    m,t,b=mat(nm);b.inputs['Base Color'].default_value=(*lin(c),1);b.inputs['Roughness'].default_value=r;b.inputs['Coat Weight'].default_value=coat
    if em:b.inputs['Emission Color'].default_value=(*lin(c),1);b.inputs['Emission Strength'].default_value=em
    return m
def ball(r,loc,m,sc=(1,1,1),seg=48,par=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=r,location=loc);o=sm(bpy.context.object);o.scale=sc;o.data.materials.append(m)
    if par:o.parent=par
    return o
def tube(pts,rad,m,par=None,res=10,name='tube'):                 # smooth tube through points with a radius at each
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=1;c.bevel_resolution=res;c.use_fill_caps=True;c.resolution_u=14;s=c.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
    for p,q,r in zip(s.bezier_points,pts,rad):p.co=q;p.radius=r;p.handle_left_type=p.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,c);C.objects.link(o);c.materials.append(m)
    if par:o.parent=par
    return o
def blend(objs,m,vox=.006,it=6,par=None):                        # melts several shapes into one soft clay form
    dg=bpy.context.evaluated_depsgraph_get();bm=bmesh.new()
    for o in objs:me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.transform(o.matrix_world);bm.from_mesh(me);bpy.data.objects.remove(o)
    me=bpy.data.meshes.new('blend');bm.to_mesh(me);bm.free();o=obj('blend',me);a=o.modifiers.new('r','REMESH');a.mode='VOXEL';a.voxel_size=vox;a.use_smooth_shade=True;s=o.modifiers.new('s','SMOOTH');s.iterations=it;s.factor=.6
    o.data.materials.clear();dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o);me.materials.clear();o=sm(obj('blend',me,m))
    if par:o.parent=par
    return o
def fur(P,D,L,w,m,par=None,curl=.25,seed=1):                     # hair as thin bent blades: roots P, directions D, lengths L
    r=np.random.default_rng(seed);n=len(P);D=D/np.linalg.norm(D,axis=1)[:,None];s=np.cross(D,r.normal(size=(n,3)));s/=np.linalg.norm(s,axis=1)[:,None];b=np.cross(D,s)*r.normal(0,curl,(n,1));L=L[:,None];a=P-s*w;c=P+s*w;d=P+D*L*.55+b*L*.25-s*w*.8;e=P+D*L*.55+b*L*.25+s*w*.8;f=P+D*L+b*L*.9
    vs=np.stack([a,c,e,f,d],1).reshape(-1,3);k=np.arange(n)*5;me=bpy.data.meshes.new('fur');me.vertices.add(n*5);me.vertices.foreach_set('co',vs.astype('f').ravel());me.loops.add(n*5);me.loops.foreach_set('vertex_index',(k[:,None]+np.arange(5)).astype('i').ravel());me.polygons.add(n);me.polygons.foreach_set('loop_start',(np.arange(n)*5).astype('i'));me.update(calc_edges=True);o=obj('fur',me,m)
    if par:o.parent=par
    return o
def hairm(nm,c):m,t,b=mat(nm);n=N(t);b.inputs['Roughness'].default_value=.5;t.links.new(n.ramp(n.noise(n('ShaderNodeTexCoord').outputs['Object'],60,3),[(.35,tuple(q*.78 for q in lin(c))),(.65,lin(c))]),b.inputs['Base Color']);b.inputs['Sheen Weight'].default_value=.2;return m
def hand(m,grip=.35,side=1,par=None):                            # palm faces -z, fingers along +x; grip 0 open .. 1 fist
    P=[];P.append(ball(.043,(.035,0,0),m,(1.05,1.0,.62),24))
    for i,y in enumerate((-.031,-.011,.010,.030)):
        L=(.060,.068,.066,.054)[i];a=grip*1.5;p=V((.066,y,.002));q=[p]
        for j in range(3):an=-a*(j+.4);p=p+V((math.cos(an)*L*.42,0,math.sin(an)*L*.42));q.append(p)
        P.append(tube(q,[.0135,.0135,.0125,.0105],m,None,6))
    P.append(tube([(.012,-.030*side,-.004),(.040,-.056*side,-.012),(.068,-.058*side*(1-grip*.45),-.022-.02*grip)],[.0155,.0145,.0115],m,None,6));bpy.context.view_layer.update();return blend(P,m,.0045,5,par)
def person(c):
    """c: skin,top,legs,hat,hair colours; build w (width), h (height); pose: lh,rh (hand spots), le,re (elbows), head (rx,ry,rz), look (x,z), lid, mouth"""
    R=bpy.data.objects.new('person',None);C.objects.link(R);W=c.get('w',1.);H=c.get('h',1.);sk=skin('sk'+c['n'],c['skin']);tp=cloth('tp'+c['n'],c['top']);lg=cloth('lg'+c['n'],c['legs']);r=np.random.default_rng(c.get('seed',3))
    sh=.74*H;hp=.0                                              # shoulders and hips, hips at the origin
    # torso
    b=c.get('belly',.5);prof=[(-.050,.001),(-.050,.170*W),(-.044,.184*W),(-.02,.187*W),(.12,(.185+.045*b)*W),(.28,(.18+.035*b)*W),(.46,.175*W),(.60,.158*W),(.69,.115*W),(.735,.062),(.75,.002)];t=lathe([(z*H,q) for z,q in prof],64,tp,'torso');t.data.transform(Matrix.Rotation(-pi/2,4,'Y'));t.data.transform(Matrix.Diagonal((1,.80,1,1)))
    s=t.modifiers.new('s','SUBSURF');s.levels=s.render_levels=2;sm(t);t.parent=R;pv=lathe([(z,q) for z,q in ((-.175,.002),(-.165,.09*W),(-.12,.155*W),(-.06,.176*W),(-.01,.170*W),(.0,.002))],64,lg,'pelvis');pv.data.transform(Matrix.Rotation(-pi/2,4,'Y'));pv.data.transform(Matrix.Diagonal((1,.80,1,1)));pv.parent=R;cr=lathe([(0,.058),(-.004,.072),(.010,.080),(.024,.074),(.026,.060)],48,tp,'collar');cr.data.transform(Matrix.Rotation(-pi/2,4,'Y'));cr.location=(0,-.004,.722*H);cr.parent=R
    # legs
    kn=c.get('knees',[(-.11,-.02,-.42),(.11,-.02,-.42)]);ft=c.get('feet',[(-.12,.0,-.82),(.12,.0,-.82)]);bt=pl('boot'+c['n'],c.get('boots','#5a3d28'),.5,.2);so=pl('sole'+c['n'],'#22201f',.8)
    for x,k,f in zip((-.085*W,.085*W),kn,ft):
        k,f=V(k),V(f);tube([(x,0,.0),((V((x,0,0))+k)/2),k,(k+f)/2,f],[.105*W,.098*W,.084*W,.080,.082],lg,R);d=(f-k).normalized();fw=V(c.get('toe',(0,-1,0)));q=[ball(.058,f+d*.035,bt,(1,1,1),24),ball(.060,f+d*.055+fw*.075,bt,(.95,1.25,.80),24),ball(.052,f+d*.050+fw*.03,bt,(1,1.2,.9),24)];bpy.context.view_layer.update();blend(q,bt,.007,5,R)
    if c.get('bib'):                                            # overalls: bib, straps, buttons
        bm_=lg;v=[];f=[]
        for i in range(17):
            for j in range(15):
                a=-pi/2+(i/16-.5)*1.75*(1-.28*j/14);z=(.02+.44*j/14)*H;q=np.interp(z/H,[p[0] for p in prof],[p[1] for p in prof])+.010;v.append((q*math.cos(a),q*.80*math.sin(a)-.002,z))
        for i in range(16):
            for j in range(14):f.append((i*15+j,i*15+15+j,i*15+16+j,i*15+1+j))
        me=bpy.data.meshes.new('bib');me.from_pydata(v,[],f);o=sm(obj('bib',me,bm_));o.modifiers.new('s','SOLIDIFY').thickness=.008;o.parent=R;br=metal('btn','#d8b25a',.25)
        for x in(-1,1):
            tube([(x*.085*W,-.146*W,.44*H),(x*.105*W,-.125*W,.60*H),(x*.10*W,-.03,.735*H),(x*.09*W,.10,.62*H)],[.017]*4,bm_,R,4).scale=(1,1,1);ball(.017,(x*.088*W,-.158*W,.43*H),br,(1,.5,1),20,R)
        box(.12*W,.012,.09,(0,-.176*W,.27*H),bm_,.006).parent=R
    if c.get('skirt'):q=lathe([(-.40,.27*W),(-.395,.275*W),(-.25,.235*W),(-.10,.205*W),(.02,.190*W),(.10,.180*W)],72,tp,'skirt');q.data.transform(Matrix.Rotation(-pi/2,4,'Y'));q.data.transform(Matrix.Diagonal((1,.85,1,1)));q.modifiers.new('s','SOLIDIFY').thickness=.008;q.parent=R
    # arms
    for sd,hk,ek in((-1,'lh','le'),(1,'rh','re')):
        S0=V((sd*.150*W,.0,.655*H));hd_=V(c[hk]);el=V(c[ek]);wr=hd_;d=(wr-el).normalized();slv=c.get('sleeve',1.)
        tube([S0-V((sd*.05,0,-.01)),S0,(S0+el)/2+V((sd*.012,0,.0)),el,el+(wr-el)*(.86 if slv>.6 else .25)],[.070,.074*W**.5,.064,.058,.054],tp,R)
        if slv<=.6:tube([el,(el+wr)/2,wr],[.044,.042,.036],sk,R)
        else:q=el+(wr-el)*.86;tube([q-d*.012,q+d*.022],[.058,.056],tp,R);tube([q,wr],[.036,.034],sk,R)
        h=hand(sk,c.get(hk[0]+'g',.35),sd,R);z=V(c.get(hk[0]+'p',(0,0,-1)));z=(z-d*z.dot(d));z=z.normalized() if z.length>.01 else V((0,-1,0));y=(-z).cross(d);M=Matrix((d,y,-z)).transposed().to_4x4();h.matrix_local=Matrix.Translation(wr-d*.008)@M
        h.scale=(1.12,)*3
    # head
    HD=bpy.data.objects.new('head',None);C.objects.link(HD);HD.parent=R;HD.location=(0,-.01,.735*H);HD.rotation_euler=c.get('head',(0,0,0));tube([(0,.0,-.05),(0,0,.06)],[.060,.056],sk,HD)
    j=c.get('jaw',1.);bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=1);o=bpy.context.object
    for v in o.data.vertices:
        x,y,z=v.co;k=(1+(-.10 if z<0 else .0)*(-z)*(2-j));v.co=V((x*.150*k*(1.04 if z<0 else 1)*c.get('hw',1.),y*.150,z*.178+.0))
    q=[o]+[ball(.036,(s_*.148*c.get('hw',1.),.012,-.005),sk,(.45,1,1.25),24) for s_ in(-1,1)]
    for o_ in q:o_.location.z+=.215
    bpy.context.view_layer.update();h=blend(q,sk,.0065,4,HD);n=c.get('nose',(1,1,1));ball(.030,(0,-.160,.195),sk,(n[0],1.15*n[1],n[2]),32,HD);HC=V((0,0,.215));wh=pl('eye','#fbfaf6',.12,1);ir=pl('iris'+c['n'],c.get('iris','#4b6f8f'),.2,1);bl=pl('pupil','#07070a',.05,1);lx,lz=c.get('look',(0,0));lid=c.get('lid',.25);hr=hairm('hair'+c['n'],c['hair']);er=c.get('eye',.036)
    for s_ in(-1,1):
        e=V((s_*.056,-.124,.238));ball(er,e,wh,(1,.8,1.08),40,HD);g=V((lx*.6-s_*.06,-1,lz*.6)).normalized();p=e+V((g.x*er,g.y*er*.80,g.z*er*1.08));Q=g.to_track_quat('-Y','Z').to_euler()
        for rr,mm,dy in((.0175,ir,.0002),(.0098,bl,.0018)):q=ball(rr,p+g*dy,mm,(1,.28,1),32,HD);q.rotation_euler=Q
        ball(.0042,p+g*.0062+V((-.006,0,.007)),pl('hl','#ffffff',.2,0,3),(1,1,1),12,HD)
        for up,am in((1,lid),(-1,c.get('lid2',.10))):              # lids: skin caps closing over the eye
            bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=24,radius=er*1.10);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<0],context='VERTS');me=bpy.data.meshes.new('lid');bm.to_mesh(me);bm.free();L=sm(obj('lid',me,sk));L.modifiers.new('s','SOLIDIFY').thickness=.003;L.parent=HD;L.location=e;L.scale=(1,.84,1.08);L.rotation_euler=((-pi/2*(1-am)*1.0+.05) if up>0 else (pi+pi/2*(1-am)*1.0),0,0)
        bw=c.get('brow',(0,0));y0=-.146;q=[(s_*.022,y0-.004,.286+bw[0]*.012-bw[1]*.014),(s_*.056,y0-.006,.297+bw[0]*.016),(s_*.092,y0+.018,.288+bw[0]*.012+bw[1]*.010)];tube(q,[.0085,.0105,.006],hr,HD,6)
    m_=c.get('mouth')
    if m_:                                                       # simple mouth: 'smile', 'open', 'flat', 'sad'
        dk=pl('mouth','#5a1a1c',.5);te=pl('teeth','#fbf8ef',.25,.6);x=np.linspace(-1,1,9);w=.050;cv={'smile':-.020,'open':-.022,'flat':0,'sad':.016}[m_]
        surf=lambda a,z:(a,-math.sqrt(max(.0001,1-(a/.150)**2-((z-.215)/.178)**2))*.150-.002,z)
        up=[surf(a*w,.128+cv*(1-a*a)*-.35*(-1 if m_=='sad' else 1)+(0 if m_=='flat' else (a*a)*.010*(1 if m_!='sad' else -1))) for a in x]
        if m_ in('open','smile'):
            lo=[surf(a*w,.128+(a*a)*.010-(1-a*a)*(.044 if m_=='open' else .024)) for a in x];v=[V(p)+V((0,-.002,0)) for p in up+lo];me=bpy.data.meshes.new('mo');me.from_pydata(v,[],[(i,i+1,i+10,i+9) for i in range(8)]);q=sm(obj('mo',me,dk));q.parent=HD;tv=[V(p)+V((0,-.0035,-.001)) for p in up[1:-1]]+[V(p)+V((0,-.0035,-.012)) for p in up[1:-1]];me=bpy.data.meshes.new('te');me.from_pydata(tv,[],[(i,i+1,i+8,i+7) for i in range(6)]);sm(obj('te',me,te)).parent=HD;tube(lo,[.003]*9,sk,HD,4)
        tube(up,[.0030]*9,pl('lip',c['lips'],.4,.4) if c.get('lips') else dk if m_ in('flat','sad') else sk,HD,4)
    U=r.normal(size=(60000,3));U/=np.linalg.norm(U,axis=1)[:,None];E_=np.array([.150*c.get('hw',1.),.150,.178])
    def grow(mask,L,w,seed,dirf=lambda u:u,m=hr):
        u=U[mask];P=u*E_+np.array(HC);return fur(P,dirf(u)+0,L*np.random.default_rng(seed).uniform(.6,1.15,len(u)),w,m,HD,.35,seed)
    x,y,z=U.T
    if c.get('beard'):
        L=c['beard'];mk=(y<.30)&(z<-.16+.30*np.abs(x)**2+.0)&~((np.abs(x)<.30)&(z>-.42)&(z<-.30)&(y<0)&(c.get('mouth') is not None));mk|=(y<-.3)&(np.abs(x)<.50)&(z<-.20)&(z>-.34);grow(mk&(np.random.default_rng(1).random(len(U))<.95),L,.0016,2,lambda u:u*np.array([1,1.1,.5])+np.array([0,-.15,-.85]))
    k=c.get('hairdo')
    if k=='sides':grow((np.abs(z)<.45)&(y>-.15)&(np.abs(x)>.25),.030,.0016,3,lambda u:u*np.array([1,1,.4])+np.array([0,.3,-.7]))
    if k=='quiff':mk=(z>.30+.0*y)&((y>-.55)|(z>.62))|((z>-.05)&(y>.05));grow(mk,.045,.0018,3,lambda u:u*.8+np.array([0,.5,.35]));grow((z>.62)&(y<.15),.085,.0019,4,lambda u:u*.4+np.array([.15,-.25,1.]))
    if k=='curly':
        rr=np.random.default_rng(6);u=np.vstack([U[((z>.28)|((y>-.12)&(z>-.62)))][:230],U[(y>-.05)&(z<-.2)&(np.abs(x)>.25)][:110]*np.array([1.25,1.2,1.35])]);[tube([V((s_*.166+.030*math.sin(a),-.035,.150+.030*math.cos(a))) for a in np.linspace(0,6.1,9)],[.005]*9,metal('ear','#f0b83a',.2),HD,5) for s_ in(-1,1)]
        for q in u:ball(.030*rr.uniform(.8,1.35),V(q*E_*1.10)+HC,hr,(1,1,1),14,HD)
    if c.get('hat')=='beanie':
        kn_=cloth('bn'+c['n'],c['hatc'],.6,46);o=lathe([(z_,q_) for z_,q_ in((.0,.160),(.03,.166),(.075,.160),(.12,.138),(.155,.095),(.172,.04),(.176,.002))],96,kn_,'bn');o.data.transform(Matrix.Rotation(-pi/2,4,'Y'));o.parent=HD;o.location=(0,.012,.278);o.rotation_euler=(-.20,0,0);u=lathe([(0,.155),(.0,.170),(.012,.176),(.040,.176),(.052,.170),(.052,.155)],96,cloth('bn2'+c['n'],c['hatc'],.6,60),'cuff');u.data.transform(Matrix.Rotation(-pi/2,4,'Y'));u.parent=HD;u.location=(0,.012,.262);u.rotation_euler=(-.20,0,0)
    if c.get('hat')=='cap':
        cc=cloth('cp'+c['n'],c['hatc'],1.);o=lathe([(0,.160),(.05,.160),(.10,.138),(.135,.085),(.148,.002)],72,cc,'cap');o.data.transform(Matrix.Rotation(-pi/2,4,'Y'));o.parent=HD;o.location=(0,.008,.292);o.rotation_euler=(-.10,0,0);p=ball(.105,(0,-.190,.300),cc,(1.0,.85,.09),48,HD);p.rotation_euler=(.12,0,0)
    R['parts']=1;return R,HD
WALT=dict(n='walt',skin='#e0a07c',top='#c98a2c',legs='#2c3f73',hat='beanie',hatc='#2B3BE5',hair='#f0e9de',hairdo='sides',beard=.055,w=1.12,h=.98,belly=1.,bib=1,nose=(1.35,1.2,1.15),hw=1.03,iris='#3f7a55',lid=.74)
DALE=dict(n='dale',skin='#f0b996',top='#17a39a',legs='#b9a078',hair='#d2752e',hairdo='quiff',w=.82,h=1.06,belly=-.2,nose=(.85,1.7,.9),hw=.90,iris='#5b8fd0',lid=.50,mouth='open',sleeve=.4,boots='#f4f1ea')
