"""Bullet + watermelon, Cycles. python3 scene.py <bullet|slice> <WxH> <spp> <outdir> t1 t2 ...   (t = seconds in the film)
phases: 0-.2 bullet nears apple, .2 apple bursts, .4 time slows, 6 bullet almost touches, 19.35 melon bursts"""
import bpy,bmesh,sys,math,os,random,numpy as np
MODE=sys.argv[1] if len(sys.argv)>1 else 'bullet'                 # bullet | slice
from mathutils import Vector,Matrix,noise
D=os.path.dirname(os.path.abspath(__file__));V=Vector
GL,FZ,W0,HIT=.2,.4,6,19.35
AX,MX,ZB=-.335,.075,.112                      # apple x, melon x, bullet height
MR=(.122,.168,.120);YAW=math.radians(-28)      # melon radii (long axis = y), turn
rng=np.random.default_rng(5);random.seed(5)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection
def obj(n,me,mat=None):
    o=bpy.data.objects.new(n,me);C.objects.link(o)
    if mat:me.materials.append(mat)
    return o
def mat(n):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;return m,t,t.nodes['Principled BSDF']
class N:                                        # tiny node helper
    def __init__(s,t):s.t=t
    def __call__(s,typ,ins={},**kw):
        n=s.t.nodes.new(typ)
        for k,v in kw.items():setattr(n,k,v)
        for k,v in ins.items():
            if hasattr(v,'bl_rna') and isinstance(v,bpy.types.NodeSocket):s.t.links.new(v,n.inputs[k])
            else:n.inputs[k].default_value=v
        return n
    def m(s,op,a,b=0.,c=0.):return s('ShaderNodeMath',{0:a,1:b,2:c},operation=op).outputs[0]
    def noise(s,v,sc,det=4,r=.55):return s('ShaderNodeTexNoise',{'Vector':v,'Scale':sc,'Detail':det,'Roughness':r}).outputs[0]
    def ramp(s,f,stops):
        n=s('ShaderNodeValToRGB',{0:f});e=n.color_ramp.elements
        while len(e)<len(stops):e.new(.5)
        for q,(p,c) in zip(e,stops):q.position=p;q.color=(*c,1)
        return n.outputs[0]
    def mix(s,f,a,b):
        n=s.t.nodes.new('ShaderNodeMix');n.data_type='RGBA'
        for k,v in((0,f),(6,a),(7,b)):
            if isinstance(v,bpy.types.NodeSocket):s.t.links.new(v,n.inputs[k])
            else:n.inputs[k].default_value=v if k==0 else (*v,1)
        return n.outputs[2]
def lin(h):h=h.lstrip('#');return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/3294 for i in(0,2,4))
# ---------- materials
def melon_mat():
    m,t,b=mat('melon');n=N(t);r=n('ShaderNodeAttribute',attribute_name='rest').outputs['Vector']   # position inside the whole fruit, unit sphere
    x,y,z=n('ShaderNodeSeparateXYZ',{0:r}).outputs;rad=n('ShaderNodeVectorMath',{0:r},operation='LENGTH').outputs['Value']
    th=n.m('DIVIDE',n.m('ARCTAN2',z,x),2*math.pi)
    w=n.m('MULTIPLY',n.m('SUBTRACT',n.noise(r,7,6,.7),.5),.085);w2=n.m('MULTIPLY',n.m('SUBTRACT',n.noise(r,28,3),.5),.03)
    fr=n.m('PINGPONG',n.m('MULTIPLY',n.m('ADD',n.m('ADD',th,w),w2),11),.5)
    veins=n.m('MULTIPLY',n.m('SUBTRACT',n.noise(r,42,4),.5),.16)
    skin=n.ramp(n.m('ADD',n.m('MULTIPLY',fr,2),veins),[(0,lin('#0d2410')),(.36,lin('#17381a')),(.5,lin('#3d6a2b')),(.62,lin('#74983f')),(1,lin('#8fae56'))])
    skin=n.mix(n.m('MULTIPLY',n.ramp(n.noise(r,3,3),[(.45,(0,0,0)),(.75,(1,1,1))]),.22),skin,lin('#c9cf8a'))
    # flesh with seeds
    fl=n.ramp(n.noise(r,16,5,.6),[(.3,lin('#b3131a')),(.55,lin('#e02a2c')),(.8,lin('#ff6a58'))])
    vo=n('ShaderNodeTexVoronoi',{'Vector':r,'Scale':5.2});sd=n.m('LESS_THAN',vo.outputs['Distance'],.085);band=n.m('MULTIPLY',n.m('GREATER_THAN',rad,.42),n.m('LESS_THAN',rad,.78))
    fl=n.mix(n.m('MULTIPLY',sd,band),fl,lin('#160c08'))
    rind=n.ramp(rad,[(.84,(0,0,0)),(.90,(1,1,1))]);fl=n.mix(rind,fl,lin('#eef0cf'));fl=n.mix(n.ramp(rad,[(.945,(0,0,0)),(.975,(1,1,1))]),fl,lin('#a9c87a'))
    s=n.ramp(rad,[(.986,(0,0,0)),(.99,(1,1,1))]);col=n.mix(s,fl,skin)
    t.links.new(col,b.inputs['Base Color']);rg=n.m('ADD',.24,n.m('MULTIPLY',n.noise(r,20,4),.2));t.links.new(rg,b.inputs['Roughness'])
    b.inputs['Coat Weight'].default_value=.35;b.inputs['Coat Roughness'].default_value=.12
    b.inputs['Subsurface Weight'].default_value=.08;b.inputs['Subsurface Radius'].default_value=(1,.3,.2);b.inputs['Subsurface Scale'].default_value=.012
    h=n.m('ADD',n.m('MULTIPLY',n.noise(r,60,4),n.m('SUBTRACT',1,s)),n.m('MULTIPLY',n.noise(r,130,2),.04))
    t.links.new(n('ShaderNodeBump',{'Height':h,'Strength':.55,'Distance':.0025}).outputs[0],b.inputs['Normal']);return m
def apple_mat():
    m,t,b=mat('apple');n=N(t);r=n('ShaderNodeAttribute',attribute_name='rest').outputs['Vector'];rad=n('ShaderNodeVectorMath',{0:r},operation='LENGTH').outputs['Value']
    st=n('ShaderNodeMapping',{0:r,'Scale':(9,9,1.2)}).outputs[0]
    skin=n.ramp(n.noise(st,1.3,5,.65),[(.3,lin('#7d0a10')),(.52,lin('#b5141a')),(.7,lin('#d9452a')),(.82,lin('#e6a13c'))])
    fl=n.ramp(n.noise(r,12,5),[(.3,lin('#efe1ad')),(.7,lin('#fbf5d8'))]);t.links.new(n.mix(n.ramp(rad,[(.972,(0,0,0)),(.98,(1,1,1))]),fl,skin),b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=.28;b.inputs['Coat Weight'].default_value=.4;b.inputs['Coat Roughness'].default_value=.08;b.inputs['Subsurface Weight'].default_value=.1;b.inputs['Subsurface Scale'].default_value=.006
    t.links.new(n('ShaderNodeBump',{'Height':n.noise(r,30,4),'Strength':.35,'Distance':.0015}).outputs[0],b.inputs['Normal']);return m
def wood_mat(name,dark=1.,sc=1.):
    m,t,b=mat(name);n=N(t);c=n('ShaderNodeTexCoord').outputs['Object'];oi=n('ShaderNodeObjectInfo').outputs['Random']
    p=n('ShaderNodeVectorMath',{0:c,1:n('ShaderNodeCombineXYZ',{0:n.m('MULTIPLY',oi,31.),1:n.m('MULTIPLY',oi,17.),2:0.}).outputs[0]},operation='ADD').outputs[0]
    g=n('ShaderNodeMapping',{0:p,'Scale':(2.2*sc,46*sc,46*sc)}).outputs[0];big=n.noise(n('ShaderNodeMapping',{0:p,'Scale':(1.1*sc,9*sc,9*sc)}).outputs[0],2,3)
    rings=n.m('PINGPONG',n.m('MULTIPLY',big,9),1);f=n.noise(g,1.4,8,.7);v=n.m('ADD',n.m('MULTIPLY',f,.62),n.m('MULTIPLY',rings,.34))
    col=n.ramp(v,[(.22,tuple(q*dark for q in lin('#3b2415'))),(.42,tuple(q*dark for q in lin('#7a4e2c'))),(.62,tuple(q*dark for q in lin('#a87545'))),(.85,tuple(q*dark for q in lin('#c79a68')))])
    hv=n('ShaderNodeHueSaturation',{'Color':col,'Value':n.m('ADD',.72,n.m('MULTIPLY',oi,.5)),'Saturation':.85}).outputs[0]
    grime=n.ramp(n.noise(p,6,6,.7),[(.35,(.5,.45,.4)),(.6,(1,1,1))]);mm=t.nodes.new('ShaderNodeMix');mm.data_type='RGBA';mm.blend_type='MULTIPLY';mm.inputs[0].default_value=.8;t.links.new(hv,mm.inputs[6]);t.links.new(grime,mm.inputs[7])
    t.links.new(mm.outputs[2],b.inputs['Base Color']);t.links.new(n.m('ADD',.38,n.m('MULTIPLY',f,.35)),b.inputs['Roughness']);t.links.new(n('ShaderNodeBump',{'Height':v,'Strength':.6,'Distance':.0016}).outputs[0],b.inputs['Normal']);return m
def metal(name,c,r):
    m,t,b=mat(name);n=N(t);b.inputs['Metallic'].default_value=1;o=n('ShaderNodeTexCoord').outputs['Object'];sm=n.noise(n('ShaderNodeMapping',{0:o,'Scale':(60,500,500)}).outputs[0],1,4)
    t.links.new(n.mix(n.ramp(n.noise(o,70,5),[(.35,(0,0,0)),(.75,(1,1,1))]),lin(c),tuple(q*.55 for q in lin(c))),b.inputs['Base Color']);t.links.new(n.m('ADD',r,n.m('MULTIPLY',sm,.16)),b.inputs['Roughness'])
    t.links.new(n('ShaderNodeBump',{'Height':sm,'Strength':.12,'Distance':.0004}).outputs[0],b.inputs['Normal']);return m
def juice(name,c,tr):
    m,t,b=mat(name);b.inputs['Base Color'].default_value=(*lin(c),1);b.inputs['Roughness'].default_value=.04;b.inputs['Transmission Weight'].default_value=tr;b.inputs['IOR'].default_value=1.34;return m
# ---------- geometry
def ell(R,su,sv,shape=lambda p:p):              # fruit body; 'rest' = unit-sphere position
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=su,v_segments=sv,radius=1);L=bm.verts.layers.float_vector.new('rest')
    for v in bm.verts:
        p=v.co.copy()
        if R is MR:p=V((p.x,p.z,-p.y))                                       # poles on the long axis
        v[L]=p;q=shape(p);v.co=V((q.x*R[0],q.y*R[1],q.z*R[2]))
    for f in bm.faces:f.smooth=True
    return bm,L
def melon_shape(p):return p*(1+.016*noise.noise(p*1.6)+.004*math.cos(11*math.atan2(p.z,p.x)))
def apple_shape(p):
    d=math.hypot(p.x,p.y);k=1-.30*math.exp(-(d/.30)**2)*(1 if p.z>0 else .55);return V((p.x*(1+.05*p.z)*1.0,p.y*(1+.05*p.z),p.z*k*.93))
EL=.0062
def fracture(bm0,L,R,seeds,amp,cuts):           # solid Voronoi pieces, rough inside faces
    out=[]
    for i,s in enumerate(seeds):
        bm=bm0.copy();l=bm.verts.layers.float_vector['rest']
        for j in np.argsort(((seeds-s)**2).sum(1))[1:22]:
            a,b=V(s),V(seeds[j]);r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(a+b)/2,plane_no=(b-a).normalized(),clear_outer=True)
            e=[g for g in r['geom_cut'] if isinstance(g,bmesh.types.BMEdge)]
            if e:
                for f in bmesh.ops.holes_fill(bm,edges=e,sides=0)['faces']:f.smooth=False;f.tag=True
            if not bm.verts:break
        if len(bm.verts)<8:bm.free();continue
        inn=[f for f in bm.faces if not f.smooth];r=bmesh.ops.triangulate(bm,faces=inn)
        for _ in range(cuts):
            ed=[e for e in bm.edges if e.calc_length()>EL and any(not f.smooth for f in e.link_faces)]
            if ed:bmesh.ops.subdivide_edges(bm,edges=ed,cuts=1);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4 or not f.smooth])
        for v in bm.verts:                                                    # rest from position: exact enough for colour
            rr=V((v.co.x/R[0],v.co.y/R[1],v.co.z/R[2]))
            if any(not f.smooth for f in v.link_faces):
                k=rr.length;q=rr if k<.985 else rr.normalized()*k;v[l]=q
                if k<.95:v.co+=noise.noise_vector(rr*4.5)*amp+noise.noise_vector(rr*15)*amp*.4
        for f in bm.faces:f.smooth=True
        for e in bm.edges:
            if len(e.link_faces)==2 and e.calc_face_angle(0)>.9:e.smooth=False
        c=sum((v.co for v in bm.verts),V())/len(bm.verts)
        for v in bm.verts:v.co-=c
        me=bpy.data.meshes.new(f'f{i}');bm.to_mesh(me);bm.free();out.append((me,c))
    return out
MM,AM=melon_mat(),apple_mat()
bmM,LM=ell(MR,*((44,26) if os.environ.get('WIRE') else (160,96)),melon_shape);me=bpy.data.meshes.new('melon');bmM.to_mesh(me);melon=obj('melon',me,MM)
if MODE=='slice':melon_shape=lambda p:p;bmM,LM=ell(MR,*((40,24) if os.environ.get('WIRE') else (200,120)));me=bpy.data.meshes.new('melon2');bmM.to_mesh(me);me.materials.append(MM);melon.data=me
AR=(.040,.040,.040);bmA,LA=ell(AR,96,64,apple_shape);me=bpy.data.meshes.new('apple');bmA.to_mesh(me);apple=obj('apple',me,AM)
MC=V((MX,0,MR[2]-.004));AC=V((AX,0,.112));BASE=Matrix.Translation(MC)@Matrix.Rotation(YAW,4,'Z')@Matrix.Rotation(math.radians(9),4,'X')
melon.matrix_world=BASE;apple.location=AC
def ball(n,R):p=rng.normal(size=(n,3));p/=np.linalg.norm(p,axis=1,keepdims=True);return p*rng.uniform(.05,1,(n,1))**.5*np.array(R)*.97
# lathe helper along +x
def lathe(prof,seg,mt,name,groove=0):
    vs=[];fs=[]
    for i,(x,r) in enumerate(prof):
        for k in range(seg):
            a=2*math.pi*k/seg;g=1-(.035 if groove and .30<(i/len(prof))<.62 and ((k+i*.9)%(seg/6))<seg/22 else 0);vs.append((x,r*g*math.cos(a),r*g*math.sin(a)))
    for i in range(len(prof)-1):
        for k in range(seg):a,b=i*seg+k,i*seg+(k+1)%seg;fs.append((a,b,b+seg,a+seg))
    fs+=[tuple(range(seg))[::-1],tuple(range((len(prof)-1)*seg,len(prof)*seg))];me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();o=obj(name,me,mt)
    for f in me.polygons:f.use_smooth=len(f.vertices)==4
    return o
BL,BR=.088,.0118                              # bullet: tip at x=0, body back along -x
pr=[(-BL,BR*.80),(-BL+.001,BR*.86),(-BL+.012,BR)]+[(-BL+.012+.030*i/24,BR*(.93 if 13<=i<=15 else 1)) for i in range(1,25)]
for i in range(1,41):u=i/40;pr.append((-.046+.046*u,max(.0012,BR*(1-u**2.1)**.86)))
bullet=lathe(pr[::6]+[pr[-1]] if os.environ.get('WIRE') else pr,24 if os.environ.get('WIRE') else 132,metal('copper','#d98a4e',.10),'bullet',1)
# table: weathered planks running left-right, plus a block under the apple
W1,W2=wood_mat('wood'),wood_mat('block',.8,2.2)
def box(sx,sy,sz,loc,mt,bev=.003,rz=0):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:v.co=V((v.co.x*sx,v.co.y*sy,v.co.z*sz))
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=3,affect='EDGES');me=bpy.data.meshes.new('b');bm.to_mesh(me);bm.free();o=obj('b',me,mt);o.location=loc;o.rotation_euler.z=rz
    for f in me.polygons:f.use_smooth=True
    return o
y=-1.32
while y<.42:
    w=random.uniform(.118,.132);box(2.6,w,.034,(random.uniform(-.1,.1),y+w/2,-.017+random.uniform(-.0012,.0012)),W1,.0035,random.uniform(-.002,.002));y+=w+.005
block=box(.074,.074,.0735,(AX,0,.0367),W2,.003,.22)
# stem + dew on the melon
sm=wood_mat('stem',.7,3);cu=bpy.data.curves.new('s','CURVE');cu.dimensions='3D';cu.bevel_depth=.0034;cu.bevel_resolution=4;sp=cu.splines.new('BEZIER');sp.bezier_points.add(3)
for p,(a,b,c) in zip(sp.bezier_points,((0,-.158,.0),(.004,-.178,.010),(.018,-.186,.024),(.026,-.176,.034))):p.co=(a,b,c);p.handle_left_type=p.handle_right_type='AUTO'
stem=bpy.data.objects.new('stem',cu);C.objects.link(stem);cu.materials.append(sm);stem.matrix_world=BASE
def blobs(P,Rd,name,mt,sub=1,st=None,dirs=None):   # many small droplets as one mesh
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1);U=np.array([v.co for v in bm.verts]);F=np.array([[v.index for v in f.verts] for f in bm.faces]);bm.free();n=len(P)
    A=U[None]*Rd[:,None,None]
    if dirs is not None:A=A+dirs[:,None,:]*((U[None]*dirs[:,None,:]).sum(2,keepdims=True))*Rd[:,None,None]*(st[:,None,None]-1)
    vs=(A+P[:,None,:]).reshape(-1,3);fs=(F[None]+np.arange(n)[:,None,None]*len(U)).reshape(-1,3)
    me=bpy.data.meshes.new(name);me.vertices.add(len(vs));me.vertices.foreach_set('co',vs.astype('f').ravel());me.loops.add(fs.size);me.loops.foreach_set('vertex_index',fs.astype('i').ravel());me.polygons.add(len(fs));me.polygons.foreach_set('loop_start',np.arange(0,fs.size,3,dtype='i'));me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',np.ones(len(fs),bool));me.materials.append(mt);return me
WAT=juice('water','#ffffff',1.);q=rng.normal(size=(900,3));q/=np.linalg.norm(q,axis=1,keepdims=True);q=q[(q[:,2]>-.35)];P=np.array([list(BASE@V((p[0]*MR[0]*1.0,p[1]*MR[1]*1.0,p[2]*MR[2]*1.0))) for p in(melon_shape(V(a)) for a in q)])
dew=obj('dew',blobs(P,rng.gamma(2.0,.00055,len(P))+.0005,'dew',WAT,2))
# ---------- bursts
apf,mef=(fracture(bmA,LA,AR,ball(34,AR),.0026,4),fracture(bmM,LM,MR,ball(120,MR),.0065,4)) if MODE=='bullet' else ([],[])
APO=[obj('ap',m,AM) for m,_ in apf];MEO=[obj('me',m,MM) for m,_ in mef]
def kick(cs,ctr,hit,seed,sx):                   # outward from the shot line, stronger on the exit side
    r=np.random.default_rng(seed);o=[]
    for c in cs:
        d=np.array(c-ctr);rad=np.array([d[0]*.6,d[1],d[2]]);L=np.linalg.norm(rad)+1e-6;ax=np.linalg.norm(d[1:]);v=rad/L*(.55+.75*math.exp(-ax/sx)+.3*r.random());v[0]+=.55*math.exp(-ax/sx)*(1 if d[0]>-sx*.4 else -.75)+.12;v[2]+=.12;o.append((v,V(r.normal(size=3)).normalized(),r.uniform(1,5)))
    return o
wM=[BASE@c for _,c in mef];kM=kick(wM,MC,None,2,.07);wA=[AC+c for _,c in apf];kA=kick(wA,AC,None,3,.022)
def spray(n,ctr,R,sp,seed,x0):                   # juice: a cone out of each side plus an all-round mist
    r=np.random.default_rng(seed);a=r.uniform(0,2*math.pi,n);kind=r.random(n);cone=np.where(kind<.42,r.normal(0,.20,n),np.where(kind<.66,r.normal(0,.45,n),r.normal(0,1.4,n)));s=np.where((kind<.42),1.,np.where(kind<.66,-.75,r.choice([-1,1],n)*.5))
    v=np.stack([np.cos(cone)*s,np.sin(cone)*np.cos(a),np.sin(cone)*np.sin(a)],1)*(sp*(.15+r.gamma(2.,.35,n)))[:,None];P0=ctr+np.stack([s*R*.8*(kind<.66),r.normal(0,R*.16,n),r.normal(0,R*.16,n)],1)*1.0+np.where((kind>=.66)[:,None],v/np.linalg.norm(v,axis=1,keepdims=True)*R*.8,0);return P0,v,r
AJ=spray(1500,np.array([AX,0,ZB]),.038,.42,7,0);ajr=AJ[2].gamma(1.6,.00042,1500)+.00025
MJ=spray(9000,np.array(MC),.13,.85,8,0);mjr=MJ[2].gamma(1.5,.0008,9000)+.0004
JA,JM=juice('ja','#f6e7b0',.8),juice('jm','#e3262e',.55);aj,mj,mp=[obj(k,bpy.data.meshes.new(k)) for k in('aj','mj','mp')]
PU=spray(2200,np.array(MC),.13,.62,11,0);pur=PU[2].gamma(2.2,.0011,2200)+.0009;PM,_,pb=mat('pulp');pb.inputs['Base Color'].default_value=(*lin('#dd2a2b'),1);pb.inputs['Roughness'].default_value=.22;pb.inputs['Subsurface Weight'].default_value=.2;pb.inputs['Subsurface Scale'].default_value=.004
def burst(objs,w0,ks,base,s,R0):
    for o,w,(v,ax,sp) in zip(objs,w0,ks):
        p=w+V(v)*s;p.z=max(p.z-.35*s*s,R0);o.matrix_world=Matrix.Translation(p)@Matrix.Rotation(sp*s*3.2,4,ax)@base
def jet(o,J,rr,mt,s):
    P0,v,_=J;P=P0+v*s;P[:,2]-=.35*s*s;ok=P[:,2]>.002;L=np.linalg.norm(v,axis=1);old=o.data;o.data=blobs(P[ok],rr[ok],o.name,mt,1,1+np.minimum(4,L[ok]*2.2),(v/L[:,None])[ok]);bpy.data.meshes.remove(old)
# ---------- light, background
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;n=N(W.node_tree);img=bpy.data.images.load(D+'/whipple_creek_regional_park_04_1k.hdr')
W.node_tree.links.new(n('ShaderNodeTexEnvironment',{0:n('ShaderNodeMapping',{0:n('ShaderNodeTexCoord').outputs['Generated'],'Rotation':(0,0,2.2)}).outputs[0]},image=img).outputs[0],W.node_tree.nodes['Background'].inputs[0]);W.node_tree.nodes['Background'].inputs[1].default_value=.9
def lamp(typ,e,loc,to,c,**k):
    l=bpy.data.lights.new('l',typ);l.energy=e;l.color=c
    for a,b in k.items():setattr(l,a,b)
    o=bpy.data.objects.new('l',l);C.objects.link(o);o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler();return o
lamp('SUN',3.6,(-1.6,-1.0,2.4),(0,0,0),(1,.90,.76),angle=.02);lamp('AREA',9,(1.2,1.1,.9),(0,0,.12),(1,.93,.8),size=.7)
bgm=bpy.data.materials.new('bg');bgm.use_nodes=True;t=bgm.node_tree;t.nodes.clear();n=N(t);bi=bpy.data.images.load(D+'/bg.hdr');bi.colorspace_settings.name='Linear Rec.709'
e=n('ShaderNodeEmission',{0:n('ShaderNodeTexImage',{0:n('ShaderNodeTexCoord').outputs['UV']},image=bi).outputs[0],1:.62});t.links.new(e.outputs[0],n('ShaderNodeOutputMaterial').inputs[0])
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,5.2,.55),rotation=(math.pi/2,0,0));bg=bpy.context.object;bg.scale=(3.6*1.35,4.6*1.35,1);bg.data.materials.append(bgm);bg.visible_diffuse=bg.visible_glossy=bg.visible_shadow=False
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);C.objects.link(cam);S.camera=cam;cd.sensor_fit='HORIZONTAL';cd.sensor_width=36;cd.dof.use_dof=True;cd.dof.aperture_fstop=2.0;cd.clip_end=50
cl=lambda x:min(1,max(0,x));out=lambda x:1-(1-cl(x))**4
def slow(t,t0,k):return min(t,FZ)-t0+(.05*(1-math.exp(-(t-FZ)*3))+(t-FZ)*k if t>FZ else 0) if t>t0 else 0
def tip(t):                                     # bullet tip x: fast, then crawling to a hair before the skin
    end=MX-MR[0]*1.035-.013
    return AX-.10+(.10+.075)*t/FZ*1.28 if t<FZ else end-(end-(AX+.124))*(1-cl((t-FZ)/(W0+.2-FZ)))**1.9
def pose(t):
    hit=t>=HIT;k=out((min(t,W0)-FZ)/(W0-FZ)*.8)/out(.8) if t>FZ else 0;u=max(0,t-HIT)
    wd=.66-.16*k-.02*cl((t-W0)/13)+(.42*out(u/1.1) if hit else 0);x=-.118+.085*k+(.05*out(u) if hit else 0);z=.105+.012*k
    dist=1.55;cam.location=(x-.10+.05*k,-dist,z+.235);cam.rotation_euler=(V((x,0,z-.012))-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=36/(wd/dist);cd.dof.focus_distance=dist+.0
    sh=math.exp(-u*7)*.006*math.sin(u*90) if hit else 0;cam.location.z+=sh
    bullet.location=(tip(min(t,HIT-.02)) if not hit else .1,0,ZB);bullet.rotation_euler.x=t*(14 if t<FZ else 0)+(5.6+(t-FZ)*.9 if t>=FZ else 0);bullet.hide_render=hit
    sa=slow(t,GL,.012)*.95;a=t>GL and t<HIT;apple.hide_render=a or hit
    for o in APO:o.hide_render=not a
    aj.hide_render=not a
    if a:burst(APO,wA,kA,Matrix(),sa*.62,.006);jet(aj,AJ,ajr,JA,sa*.8)
    for o in(melon,stem,dew):o.hide_render=hit
    for o in MEO:o.hide_render=not hit
    mj.hide_render=mp.hide_render=not hit
    if hit:s=.018+.34*(1-math.exp(-u*3.4))+.045*u;burst(MEO,wM,kM,BASE.to_3x3().to_4x4(),s,.012);jet(mj,MJ,mjr,JM,s*1.25);jet(mp,PU,pur,PM,s*1.1)
# ---------- slice mode: every cut splits every piece in two, 10 cuts = 1024 real pieces
KT=[.30,1.05,1.70,2.30,2.85,3.35,3.80,4.20,4.55,4.85];AXS=[1,0,2,1,0,2,1,0,2,1];GAP={1:[.075,.036,.020,.0125],0:[.055,.026,.0135],2:[.040,.022,.0115]};BLOOM=.55   # after the last cut the cubes drift apart so the red shows   # fruit axes: y is the long one
if MODE=='slice':
    for o in(apple,bullet,block,aj,mj,mp):o.hide_render=True
    def half(bm,ax,cut,side):
        b=bm.copy();no=V([0,0,0]);no[ax]=side;co=V([0,0,0]);co[ax]=cut;r=bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=co,plane_no=no,clear_outer=True)
        e=[g for g in r['geom_cut'] if isinstance(g,bmesh.types.BMEdge)]
        for g in e:g.smooth=False
        for f in bmesh.ops.holes_fill(b,edges=e,sides=0)['faces']:f.smooth=False
        return b
    def middle(bm,ax):                              # plane that halves the piece's volume
        v=np.array([v.co for v in bm.verts]);lo,hi=v[:,ax].min(),v[:,ax].max();tot=bm.calc_volume()
        for _ in range(7):
            m=(lo+hi)/2;h=half(bm,ax,m,1);q=h.calc_volume();h.free()
            if q<tot/2:lo=m
            else:hi=m
        return (lo+hi)/2
    import pickle;LV=[[]];cache=D+('/cutsw.pkl' if os.environ.get('WIRE') else '/cuts.pkl');cuts=pickle.load(open(cache,'rb')) if os.path.exists(cache) else {}
    cur=[(bmM,())]
    for lv,ax in enumerate(AXS):
        nx=[]
        for bm,bits in cur:
            c=cuts.get(bits);c=cuts[bits]=middle(bm,ax) if c is None else c
            for sd in(1,-1):nx.append((half(bm,ax,c,sd),bits+(-sd,)))
            if lv:bm.free()
        cur=nx;L=[]
        for bm,bits in cur:me=bpy.data.meshes.new('p');bm.to_mesh(me);L.append((obj('p',me,MM),bits))
        LV.append(L);print('level',lv+1,len(L),flush=True)
    pickle.dump(cuts,open(cache,'wb'));assert len(LV[10])==1024
    RND=np.random.default_rng(9).normal(size=(1024,4))
    # chef's knife: edge at z=0 facing down, blade along x
    kb=bmesh.new();pf=[(-.02,.0),(.10,-.002),(.17,.006),(.215,.034),(.20,.052),(-.02,.060)];a=[kb.verts.new((x,-.0009 if z>.012 else -.0002,z)) for x,z in pf];b=[kb.verts.new((x,.0009 if z>.012 else .0002,z)) for x,z in pf];kb.faces.new(a);kb.faces.new(b[::-1])
    for i in range(6):kb.faces.new((a[i],b[i],b[(i+1)%6],a[(i+1)%6]))
    me=bpy.data.meshes.new('k');kb.to_mesh(me);knife=obj('knife',me,metal('steel','#f2f4f8',.26))
    hd=box(.115,.019,.030,(-.075,0,.040),wood_mat('handle',.35,3),.007);hd.parent=knife
S.render.use_motion_blur=MODE=='slice';S.render.motion_blur_shutter=.3
def knife_at(t):                                    # matrix of the blade for the cut nearest to t
    i=min(range(10),key=lambda i:abs(KT[i]+.02-t));u=(t-KT[i])/max(.10,.25-.022*i);ax=AXS[i]
    if abs(u)>1.25:return None
    if ax==2:return SB@Matrix.Translation((.34*-u*1.25-.02,-.10,.118))@Matrix.Rotation(math.radians(90),4,'Z')@Matrix.Rotation(math.radians(90),4,'X')
    q=Matrix.Translation((0,-.13,.118-u*.24)) if ax==0 else Matrix.Translation((-.13,0,.118-u*.24))
    return SB@q@(Matrix.Rotation(math.radians(90),4,'Z') if ax==0 else Matrix())@Matrix.Rotation(math.radians(-9),4,'Y')
SB=Matrix()
def pose_slice(t):
    global SB
    hit=max(0,t-HIT);n=sum(t>=k for k in KT);g={}
    for ax in(0,1,2):
        ls=[i for i in range(n) if AXS[i]==ax];m=len(ls);G=GAP[ax]
        if not m:g[ax]=[];continue
        e=out((t-KT[ls[-1]])/.30);bl=1+BLOOM*(1-(1-cl((t-4.95)/1.1))**3);new=[(.5*G[m-1]*2**(m-1-j)) for j in range(m)];old=[(.5*G[m-2]*2**(m-2-j)) for j in range(m-1)]+[0] if m>1 else [0];g[ax]=[(i,bl*(a*(1-e)+b*e)) for i,a,b in zip(ls,old,new)]
    lift=sum(v for _,v in g[2]);SB=Matrix.Rotation(math.radians(38+3.2*min(t,12)),4,'Z');base=SB@Matrix.Translation((0,0,MR[2]-.002+lift))
    for i,L in enumerate(LV):
        for k,(o,bits) in enumerate(L):
            o.hide_render=i!=n
            if i==n:
                p=V([0,0,0])
                for ax in g:
                    for j,v in g[ax]:p[ax]+=v*bits[j]
                M=base@Matrix.Translation(p)
                if hit:
                    s=1-math.exp(-hit*3.2)+.15*hit;d=V(o.data.vertices[0].co)+p;w=RND[k];q=SB.to_3x3()@(d*(3.2+w[0]*.5)+V(w[1:])*.05);M=Matrix.Translation(q*s+V((0,-.35*s,.10*s-.25*s*s)))@M@Matrix.Translation(o.data.vertices[0].co)@Matrix.Rotation(s*w[0]*3,4,V(w[1:]).normalized())@Matrix.Translation(-V(o.data.vertices[0].co))
                o.matrix_world=M
    melon.hide_render=stem.hide_render=dew.hide_render=n>0;melon.matrix_world=stem.matrix_world=base
    f=S.frame_current;knife.animation_data_clear();ks=[knife_at(t+d/30) for d in(-1,0,1)];knife.hide_render=hd.hide_render=ks[1] is None or hit>0
    if ks[1]:
        for d,k in zip((-1,0,1),ks):
            knife.matrix_world=k or ks[1];knife.keyframe_insert('location',frame=f+d);knife.rotation_mode='XYZ'
        S.frame_set(f);knife.rotation_euler=ks[1].to_euler()
    k=cl(t/5.2);wd=.50+.20*k+.13*out((t-4.95)/1.2)-.06*cl((t-6)/8)+.25*out(hit/1.1);dist=1.5;el=math.radians(24);S.view_settings.exposure=.12;z=.112+.028*k+.03*out((t-4.95)/1.2)
    cam.location=(0,-dist*math.cos(el),z+dist*math.sin(el));cam.rotation_euler=(V((0,0,z-.016))-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=36/(wd/dist);cd.dof.focus_distance=dist-.09;cd.dof.aperture_fstop=2.8
if MODE=='slice':
    pose=pose_slice;dew.hide_render=True
    for m in(dew,):m.matrix_world=Matrix.Translation((0,0,-9))
def wire():
    m=bpy.data.materials.new('wire');m.use_nodes=True;t=m.node_tree;t.nodes.clear();n=N(t);w=n('ShaderNodeWireframe',{0:1.5},use_pixel_size=True)
    e=n('ShaderNodeEmission',{0:n.mix(w.outputs[0],lin('#F2F0EA'),lin('#0B0C1A'))});t.links.new(e.outputs[0],n('ShaderNodeOutputMaterial').inputs[0])
    for o in list(C.objects):
        if o.type=='MESH' and o is not bg:o.data.materials.clear();o.data.materials.append(m)
    bg.hide_render=dew.hide_render=stem.hide_render=True;aj.hide_render=True;
    for o in APO:o.hide_render=True
    b=S.world.node_tree;b.nodes['Background'].inputs[1].default_value=1;[b.links.remove(l) for l in list(b.links) if l.to_node.name=='Background'];b.nodes['Background'].inputs[0].default_value=(*lin('#F2F0EA'),1)
    S.view_settings.view_transform='Standard';S.view_settings.look='None';S.view_settings.exposure=0;cd.dof.use_dof=False;S.render.use_motion_blur=False
WIRE=bool(os.environ.get('WIRE'))
if __name__=='__main__':
    w,h=map(int,sys.argv[2].split('x'));os.makedirs(sys.argv[4],exist_ok=True)
    S.render.engine='CYCLES';y=S.cycles;y.device='CPU';y.samples=int(sys.argv[3]);y.use_adaptive_sampling=True;y.adaptive_threshold=.02;y.use_denoising=True;y.denoiser='OPENIMAGEDENOISE';y.max_bounces=8;y.transmission_bounces=6;y.sample_clamp_indirect=6;y.caustics_reflective=y.caustics_refractive=False
    S.render.resolution_x,S.render.resolution_y=w,h;S.render.use_persistent_data=True;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Punchy';S.view_settings.exposure=-.12
    S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=97
    for a in sys.argv[5:]:
        t=float(a);pose(t);WIRE and wire();S.render.filepath=f'{sys.argv[4]}/{round(t*30):04d}.jpg';bpy.ops.render.render(write_still=True)
