"""Small Cycles kit shared by the trade openings (hooks.py)."""
import bpy,bmesh,sys,math,os,random,numpy as np
from mathutils import Vector,Matrix,Euler,noise
D=os.path.dirname(os.path.abspath(__file__));V=Vector;pi=math.pi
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
def box(sx,sy,sz,loc,mt,bev=.003,rz=0):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:v.co=V((v.co.x*sx,v.co.y*sy,v.co.z*sz))
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=3,affect='EDGES');me=bpy.data.meshes.new('b');bm.to_mesh(me);bm.free();o=obj('b',me,mt);o.location=loc;o.rotation_euler.z=rz
    for f in me.polygons:f.use_smooth=True
    return o
def blobs(P,Rd,name,mt,sub=1,st=None,dirs=None):   # many small droplets as one mesh
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1);U=np.array([v.co for v in bm.verts]);F=np.array([[v.index for v in f.verts] for f in bm.faces]);bm.free();n=len(P)
    A=U[None]*Rd[:,None,None]
    if dirs is not None:A=A+dirs[:,None,:]*((U[None]*dirs[:,None,:]).sum(2,keepdims=True))*Rd[:,None,None]*(st[:,None,None]-1)
    vs=(A+P[:,None,:]).reshape(-1,3);fs=(F[None]+np.arange(n)[:,None,None]*len(U)).reshape(-1,3)
    me=bpy.data.meshes.new(name);me.vertices.add(len(vs));me.vertices.foreach_set('co',vs.astype('f').ravel());me.loops.add(fs.size);me.loops.foreach_set('vertex_index',fs.astype('i').ravel());me.polygons.add(len(fs));me.polygons.foreach_set('loop_start',np.arange(0,fs.size,3,dtype='i'));me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',np.ones(len(fs),bool));me.materials.append(mt);return me
def lamp(typ,e,loc,to,c,**k):
    l=bpy.data.lights.new('l',typ);l.energy=e;l.color=c
    for a,b in k.items():setattr(l,a,b)
    o=bpy.data.objects.new('l',l);C.objects.link(o);o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler();return o
lamp('SUN',3.6,(-1.6,-1.0,2.4),(0,0,0),(1,.90,.76),angle=.02);lamp('AREA',9,(1.2,1.1,.9),(0,0,.12),(1,.93,.8),size=.7)

cl=lambda x,a=0.,b=1.:min(b,max(a,x));seg=lambda t,a,b:cl((t-a)/(b-a));out=lambda x:1-(1-cl(x))**4;io=lambda x:(lambda x:4*x**3 if x<.5 else 1-(-2*x+2)**3/2)(cl(x));mix=lambda a,b,k:a+(b-a)*k
def plain(name,c,r=.4,metal=0,coat=0,bump=0,sc=40,var=0,em=0,tr=0,ior=1.45):   # simple surface: colour, roughness, optional grain
    m,t,b=mat(name);n=N(t);b.inputs['Base Color'].default_value=(*lin(c),1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.06;b.inputs['Transmission Weight'].default_value=tr;b.inputs['IOR'].default_value=ior
    if em:b.inputs['Emission Color'].default_value=(*lin(c),1);b.inputs['Emission Strength'].default_value=em
    if bump or var:
        o=n('ShaderNodeTexCoord').outputs['Object'];f=n.noise(o,sc,7,.62)
        if bump:t.links.new(n('ShaderNodeBump',{'Height':f,'Strength':bump,'Distance':.002}).outputs[0],b.inputs['Normal'])
        if var:t.links.new(n.mix(n.m('MULTIPLY',n.ramp(f,[(.35,(0,0,0)),(.7,(1,1,1))]),var),lin(c),tuple(q*.35 for q in lin(c))),b.inputs['Base Color']);t.links.new(n.m('ADD',r-.08,n.m('MULTIPLY',f,.25)),b.inputs['Roughness'])
    return m
def cyl(r,h,loc,mt,seg=64,bev=.002,rot=(0,0,0)):   # upright cylinder with soft edges, origin at its centre
    o=lathe([(-h/2,r-bev),(-h/2+bev*.3,r-bev*.3),(-h/2+bev,r),(h/2-bev,r),(h/2-bev*.3,r-bev*.3),(h/2,r-bev)],seg,mt,'cyl');o.data.transform(Matrix.Rotation(-pi/2,4,'Y'));o.location=loc;o.rotation_euler=rot;return o
def text(s,size,loc,mt,rot=(pi/2,0,0),al='CENTER',ex=.0006):
    c=bpy.data.curves.new('t','FONT');c.body=s;c.size=size;c.align_x=al;c.align_y='CENTER';c.extrude=ex;c.font=bpy.data.fonts.load(D+'/lf.ttf',check_existing=True);o=bpy.data.objects.new('t',c);C.objects.link(o);c.materials.append(mt);o.location=loc;o.rotation_euler=rot;return o
def fracture(bm0,seeds,mo,mi,amp=0,cuts=0,EL=.008,near=20,gap=0):   # solid Voronoi pieces; cut faces get material mi. returns [(object, centre)]
    res=[]
    for i,s in enumerate(seeds):
        bm=bm0.copy()
        for f in bm.faces:f.material_index=0
        for j in np.argsort(((seeds-s)**2).sum(1))[1:near]:
            a,b=V(s),V(seeds[j]);nn=(b-a).normalized();r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(a+b)/2-nn*gap,plane_no=nn,clear_outer=True)
            e=[g for g in r['geom_cut'] if isinstance(g,bmesh.types.BMEdge)]
            if e:
                for f in bmesh.ops.holes_fill(bm,edges=e,sides=0)['faces']:f.material_index=1;f.smooth=False
            if not bm.verts:break
        if len(bm.verts)<4:bm.free();continue
        for _ in range(cuts):
            ed=[e for e in bm.edges if e.calc_length()>EL and any(f.material_index for f in e.link_faces)]
            if ed:bmesh.ops.subdivide_edges(bm,edges=ed,cuts=1);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4 or f.material_index])
        if amp:
            for v in bm.verts:
                if all(f.material_index for f in v.link_faces):v.co+=noise.noise_vector(v.co*60)*amp
        c=sum((v.co for v in bm.verts),V())/len(bm.verts)
        for v in bm.verts:v.co-=c
        me=bpy.data.meshes.new('f');bm.to_mesh(me);bm.free();o=obj('f',me,mo);me.materials.append(mi);res.append((o,c))
    return res
def shell(prof,segs,n,mt,th=.0008,seed=1):   # thin glass broken into n curved pieces: profile [(z,r)]
    r=np.random.default_rng(seed);P=[[(q*math.cos(2*pi*k/segs),q*math.sin(2*pi*k/segs),z) for k in range(segs)] for z,q in prof];qs=[(i,k) for i in range(len(prof)-1) for k in range(segs)];ce=np.array([np.mean([P[i][k],P[i][(k+1)%segs],P[i+1][k]],0) for i,k in qs]);sd=ce[r.choice(len(ce),n,replace=False)];own=((ce[:,None]-sd[None])**2).sum(2).argmin(1);res=[]
    for a in range(n):
        vs,fs,ix=[],[],{}
        for (i,k),w in zip(qs,own):
            if w!=a:continue
            f=[]
            for q in((i,k),(i,(k+1)%segs),(i+1,(k+1)%segs),(i+1,k)):
                if q not in ix:ix[q]=len(vs);vs.append(P[q[0]][q[1]])
                f.append(ix[q])
            fs.append(f)
        if not fs:continue
        c=np.mean(vs,0);me=bpy.data.meshes.new('g');me.from_pydata([tuple(np.array(v)-c) for v in vs],[],fs);me.update();me.polygons.foreach_set('use_smooth',[True]*len(fs));o=obj('g',me,mt);o.modifiers.new('s','SOLIDIFY').thickness=th;res.append((o,V(c)))
    return res
def drops(o,P,R,mt,vel=None,st=2.2,sub=1):            # replace o's mesh by droplets, stretched along their speed
    old=o.data
    if len(P)==0:o.data=bpy.data.meshes.new('e')
    elif vel is None:o.data=blobs(P,R,'d',mt,sub)
    else:L=np.linalg.norm(vel,axis=1)+1e-9;o.data=blobs(P,R,'d',mt,sub,1+np.minimum(4,L*st),vel/L[:,None])
    bpy.data.meshes.remove(old)
def empty(n):return obj(n,bpy.data.meshes.new(n))
def show(os_,on):
    for o in os_:o.hide_render=not on
def env(name,yaw,pitch=0,wid=70,bgk=.7,light=.9,rot=0,dist=5.2,z=.5,sun=None,exp=0.,area=None,flat=None):
    """light and blurred backdrop from a CC0 panorama: backdrop looks at yaw/pitch (deg), wid deg wide"""
    W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;n=N(W.node_tree);img=bpy.data.images.load(f'{D}/hdri/{name}.exr')
    W.node_tree.links.new(n('ShaderNodeTexEnvironment',{0:n('ShaderNodeMapping',{0:n('ShaderNodeTexCoord').outputs['Generated'],'Rotation':(0,0,math.radians(rot))}).outputs[0]},image=img).outputs[0],W.node_tree.nodes['Background'].inputs[0]);W.node_tree.nodes['Background'].inputs[1].default_value=light
    w,h=img.size;a=np.array(img.pixels[:],dtype='f').reshape(h,w,4)[...,:3];wid*=1.75;X=np.linspace(-.5,.5,360)*wid/360+yaw/360;Y=np.linspace(-.5,.5,520)*wid*1.45/180+.5+pitch/180;px,py=np.meshgrid((X%1)*w-.5,np.clip(Y,0,1)*(h-1));x0=np.floor(px).astype(int);y0=np.floor(py).astype(int);fx=(px-x0)[...,None];fy=(py-y0)[...,None];g=lambda yy,xx:a[np.clip(yy,0,h-1),xx%w];c=(g(y0,x0)*(1-fx)+g(y0,x0+1)*fx)*(1-fy)+(g(y0+1,x0)*(1-fx)+g(y0+1,x0+1)*fx)*fy;c=np.minimum(c/np.percentile(c,90),6)
    if flat:c=c*0+np.array(lin(flat))
    bi=bpy.data.images.new('bg',360,520,float_buffer=True);bi.pixels.foreach_set(np.concatenate([c,np.ones((520,360,1),'f')],2).astype('f').ravel());bi.pack()
    m=bpy.data.materials.new('bg');m.use_nodes=True;t=m.node_tree;t.nodes.clear();n=N(t);e=n('ShaderNodeEmission',{0:n('ShaderNodeTexImage',{0:n('ShaderNodeTexCoord').outputs['UV']},image=bi).outputs[0],1:bgk});t.links.new(e.outputs[0],n('ShaderNodeOutputMaterial').inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,dist,z),rotation=(pi/2,0,0));o=bpy.context.object;o.scale=(9.8,14.2,1);o.data.materials.append(m);o.visible_diffuse=o.visible_glossy=o.visible_shadow=False;o['bg']=1
    if sun:lamp('SUN',sun[0],sun[1],(0,0,0),sun[2],angle=.03)
    if area:lamp('AREA',area[0],area[1],area[2],(1,.96,.9),size=area[3])
    S.view_settings.exposure=exp;return o
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);C.objects.link(cam);S.camera=cam;cd.sensor_fit='HORIZONTAL';cd.sensor_width=36;cd.dof.use_dof=True;cd.clip_end=50
def look(to,width,dist=1.5,az=0,el=9,f=2.,foc=0):       # camera orbiting a point; width = metres across the picture
    a,e=math.radians(az),math.radians(el);to=V(to);cam.location=to+V((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*dist;cam.rotation_euler=(to-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=36*dist/width;cd.dof.focus_distance=dist+foc;cd.dof.aperture_fstop=f
def table(mt,z=0,y0=-1.3,y1=.42,w=2.6):
    y=y0
    while y<y1:q=random.uniform(.118,.132);box(w,q,.034,(random.uniform(-.1,.1),y+q/2,z-.017+random.uniform(-.001,.001)),mt,.0035);y+=q+.005
def slowmo(t,hit,fast=.16,k=.035,ease=.07):             # film time -> time inside the burst: quick at first, then crawling
    u=t-hit;return 0 if u<=0 else min(u,fast)+(ease*(1-math.exp(-(u-fast)*3.5))+(u-fast)*k if u>fast else 0)
def fly(o,home,c,v,ax,sp,s,g=1.2,floor=None,rot0=Matrix()):
    p=c+V(v)*s;p.z-=g*s*s
    if floor is not None:p.z=max(p.z,floor)
    o.matrix_world=home@Matrix.Translation(p)@Matrix.Rotation(sp*s,4,ax)@rot0
def render(pose):
    w,h=map(int,sys.argv[2].split('x'));os.makedirs(sys.argv[4],exist_ok=True);S.render.engine='CYCLES';y=S.cycles;y.device='CPU';y.samples=int(sys.argv[3]);y.use_adaptive_sampling=True;y.adaptive_threshold=.03;y.use_denoising=True;y.denoiser='OPENIMAGEDENOISE';y.max_bounces=8;y.transmission_bounces=8;y.transparent_max_bounces=12;y.sample_clamp_indirect=5;y.caustics_reflective=y.caustics_refractive=False
    S.render.resolution_x,S.render.resolution_y=w,h;S.render.use_persistent_data=True;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Punchy';S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=95
    for a in sys.argv[5:]:t=float(a);pose(t);S.render.filepath=f'{sys.argv[4]}/{round(t*30):04d}.jpg';bpy.ops.render.render(write_still=True)
