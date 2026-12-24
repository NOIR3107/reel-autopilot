"""The river that eats bridges: flat ink characters in a photo-real valley. python world.py <w> <samples> <out.png> <scene>"""
import sys,os,glob,json
OUTP,SCN=sys.argv[3],sys.argv[4]; sys.argv=[sys.argv[0],sys.argv[1],sys.argv[2],os.path.dirname(OUTP) or '.','0']
B=os.path.dirname(os.path.abspath(__file__)); __file__=B+'/../../otis/scene.py'
exec(open(__file__).read().split('# ================= the hall')[0]); HERE=B
import numpy as np, shapely, shapely.geometry as G, shapely.affinity as A, shapely.ops
TEX=os.environ.get('TEX',B+'/../../tex'); COL=bpy.data.collections.new('w'); sc.collection.children.link(COL)
FLOOD=SCN in('flood','hook'); rng=np.random.default_rng(4)
# ---- noise, in numpy
def vn(x,y,s):
    xi,yi=np.floor(x).astype(np.int64),np.floor(y).astype(np.int64); u,v=x-xi,y-yi; u,v=u*u*(3-2*u),v*v*(3-2*v)
    def h(a,b): n=(a*374761393+b*668265263+s*1442695)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&0xffff)/65535.
    return (h(xi,yi)*(1-u)+h(xi+1,yi)*u)*(1-v)+(h(xi,yi+1)*(1-u)+h(xi+1,yi+1)*u)*v
def fbm(x,y,s=0,o=5,g=.5):
    a,t,n=1.,0.,0.
    for i in range(o): t=t+a*vn(x*2**i+i*17.3,y*2**i-i*9.1,s+i); n+=a; a*=g
    return t/n
ss=lambda x,a,b: (lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1))
def grid(X,Y,Z,mat,name='grid',**at):
    ny,nx=X.shape; me=bpy.data.meshes.new(name); i=np.arange(nx*ny).reshape(ny,nx); q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    return mesh(np.stack([X,Y,Z],-1).reshape(-1,3),q,mat,name,**{k:v.reshape(-1) for k,v in at.items()})
def mesh(v,q,mat,name='m',smooth=True,**at):
    me=bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype(np.float32).ravel()); k=q.shape[1]; me.loops.add(q.size); me.loops.foreach_set('vertex_index',q.astype(np.int32).ravel()); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start',np.arange(0,q.size,k,dtype=np.int32)); me.polygons.foreach_set('use_smooth',np.full(len(q),smooth))
    for n,a in at.items(): x=me.attributes.new(n,'FLOAT','POINT'); x.data.foreach_set('value',a.astype(np.float32))
    me.update(calc_edges=True); return obj(name,me,mat)
# ---- scanned materials
def tex(name,kind):
    f=glob.glob(f'{TEX}/polyhaven-textures-*/{name}/2k/{name}_{kind}_2k.jpg') or glob.glob(f'{TEX}/polyhaven-textures-*/{name}/1k/{name}_{kind}_1k.jpg')
    if not f: raise SystemExit(f'no texture {name} {kind}')
    im=bpy.data.images.load(f[0],check_existing=True); im.colorspace_settings.name='sRGB' if kind=='diff' else 'Non-Color'; return im
def scan(m,name,vec,box=.3):
    out={}
    for k in('diff','rough','disp'):
        x=m.n('TexImage'); x.image=tex(name,k); x.projection='BOX' if box else 'FLAT'; x.projection_blend=box or 0; m.l(vec,x.inputs[0]); out[k]=x.outputs[0]
    return out
def flat(m,name,scale,rot=0):
    c=m.n('NewGeometry'); mp=m.n('Mapping'); mp.inputs['Scale'].default_value=(scale,)*3; mp.inputs['Rotation'].default_value=(0,0,rot); m.l(c.outputs['Position'],mp.inputs[0]); return scan(m,name,mp.outputs[0],.25)
def mask(m,v,a,b): return m.ramp(v,[(a,(0,0,0,1)),(b,(1,1,1,1))])
def sep(m): g=m.n('NewGeometry'); a=m.n('SeparateXYZ'); m.l(g.outputs['Position'],a.inputs[0]); b=m.n('SeparateXYZ'); m.l(g.outputs['Normal'],b.inputs[0]); return a.outputs,b.outputs,g
def rng01(m,v,a,b): x=m.n('MapRange'); x.interpolation_type='SMOOTHSTEP'; m.l(v,x.inputs[0]); x.inputs[1].default_value=a; x.inputs[2].default_value=b; return x.outputs[0]
def stone(name,t,tint,wl,moss=.6,scale=.55):
    m=N(name); s=scan(m,t,m.coord((scale,)*3)); p,nn,g=sep(m); o=m.n('ObjectInfo'); hs=m.n('HueSaturation'); hs.inputs['Saturation'].default_value=.85; m.l(m.math('ADD',m.math('MULTIPLY',o.outputs['Random'],.55),.72),hs.inputs['Value']); m.l(m.mixc(.75,s['diff'],hexc(tint),'MULTIPLY'),hs.inputs['Color'])
    n=m.noise(g.outputs['Position'],1.3,8,.7); grime=m.mixc(m.math('MULTIPLY',mask(m,n,.42,.68),.6),hs.outputs[0],hexc('#4a4234'),'MULTIPLY')
    mo=m.math('MULTIPLY',m.math('MULTIPLY',rng01(m,nn[2],.15,.8),mask(m,m.noise(g.outputs['Position'],3.,8,.72),.42,.56)),moss); c=m.mixc(mo,grime,m.ramp(m.noise(g.outputs['Position'],26,4,.7),[(.3,'#2c3a14'),(.7,'#6f8232')]))
    wet=m.math('SUBTRACT',1.,rng01(m,m.math('ADD',p[2],m.math('MULTIPLY',n,1.6)),wl+.5,wl+2.)); c=m.mixc(m.math('MULTIPLY',wet,.62),c,hexc('#3b3328'),'MULTIPLY'); m.l(c,m.b.inputs['Base Color']); r=m.mixc(m.math('MULTIPLY',wet,.85),s['rough'],(.16,.16,.16,1)); m.l(r,m.b.inputs['Roughness']); m.bump(m.math('ADD',s['disp'],m.math('MULTIPLY',mo,.4)),.9,.05); return m.m
def ground(wl):
    m=N('ground'); p,nn,g=sep(m); a=flat(m,'leafy_grass',.36); b=flat(m,'brown_mud_rocks_01',.3); r=flat(m,'rocky_terrain_02',.16); n=m.noise(g.outputs['Position'],.55,8,.65); n2=m.noise(g.outputs['Position'],.07,6,.6)
    gc=m.mixc(mask(m,n2,.35,.65),m.mixc(.9,a['diff'],hexc('#8fb544'),'MULTIPLY'),m.mixc(.9,a['diff'],hexc('#5f8a36'),'MULTIPLY')); steep=m.math('SUBTRACT',1.,rng01(m,m.math('ADD',nn[2],m.math('MULTIPLY',n,.16)),.84,.97)); low=m.math('SUBTRACT',1.,rng01(m,m.math('SUBTRACT',p[2],m.math('MULTIPLY',n,1.5)),wl-.2,wl+.7)); k=m.math('MAXIMUM',steep,low)
    c=m.mixc(k,gc,m.mixc(mask(m,n,.45,.58),b['diff'],r['diff'])); wet=m.math('SUBTRACT',1.,rng01(m,p[2],wl+.2,wl+1.3)); c=m.mixc(m.math('MULTIPLY',wet,.6),c,hexc('#4a3c2a'),'MULTIPLY'); m.l(c,m.b.inputs['Base Color']); m.l(m.mixc(m.math('MULTIPLY',wet,.8),b['rough'],(.2,.2,.2,1)),m.b.inputs['Roughness']); m.bump(m.mixc(k,a['disp'],b['disp']),1.,.09); return m.m
def water(muddy):
    m=N('water'); g=m.n('NewGeometry'); f=m.n('Attribute',attribute_name='foam'); mp=m.n('Mapping'); mp.inputs['Scale'].default_value=(1.5,.3,1.); m.l(g.outputs['Position'],mp.inputs[0]); lo=m.noise(mp.outputs[0],1.1,8,.62,1.4); mi=m.noise(mp.outputs[0],5,10,.7,1.); q=m.n('Mapping'); q.inputs['Scale'].default_value=(1.,.55,1.); m.l(g.outputs['Position'],q.inputs[0]); fi=m.noise(q.outputs[0],16,8,.7,.4)
    v=m.n('TexVoronoi',feature='DISTANCE_TO_EDGE'); v.inputs['Scale'].default_value=5.; w=m.n('VectorMath',operation='ADD'); cn=m.n('TexNoise'); cn.inputs['Scale'].default_value=2.5; cn.inputs['Detail'].default_value=6; m.l(q.outputs[0],cn.inputs['Vector']); m.l(q.outputs[0],w.inputs[0]); m.l(cn.outputs[1],w.inputs[1]); m.l(w.outputs[0],v.inputs['Vector']); lace=m.math('SUBTRACT',1.,rng01(m,v.outputs['Distance'],0.,.13))
    a=f.outputs['Fac']; body=m.math('ADD',m.math('MULTIPLY',mi,.55),m.math('MULTIPLY',fi,.45)); solid=rng01(m,m.math('ADD',body,m.math('MULTIPLY',a,.5)),.78,.98); thin=m.math('MULTIPLY',m.math('MULTIPLY',lace,rng01(m,m.math('ADD',lo,m.math('MULTIPLY',a,.5)),.55,.85)),.75); k=m.math('MAXIMUM',solid,thin)
    base=m.ramp(lo,[(.3,'#2a1d0e'),(.55,'#5a4224'),(.75,'#8a6c42')] if muddy else [(.3,'#101c16'),(.7,'#2a4034')]); m.l(m.mixc(k,base,m.ramp(fi,[(.25,'#9c8866'),(.5,'#d9ccb0'),(.7,'#f7f2e6')] if muddy else [(.3,'#c8d2cc'),(.6,'#ffffff')])),m.b.inputs['Base Color']); m.l(m.mixc(k,(.045,.045,.045,1),(.5,.5,.5,1)),m.b.inputs['Roughness']); m.b.inputs['IOR'].default_value=1.33
    m.bump(m.math('ADD',m.math('ADD',m.math('MULTIPLY',mi,.55),m.math('MULTIPLY',fi,.3)),m.math('MULTIPLY',k,.12)),.8,.16); return m.m
def spraymat():
    m=N('spray'); m.b.inputs['Base Color'].default_value=hexc('#efe6d2'); m.b.inputs['Roughness'].default_value=.12; m.b.inputs['IOR'].default_value=1.33; m.b.inputs['Transmission Weight'].default_value=.45; m.b.inputs['Emission Color'].default_value=hexc('#cfc6b2'); m.b.inputs['Emission Strength'].default_value=.12; return m.m
def mistmat(col,k,sc_=1.6):
    m=N('mist'); c=m.n('TexCoord'); mp=m.n('Mapping'); o=m.n('ObjectInfo'); x=m.n('CombineXYZ'); r=m.math('MULTIPLY',o.outputs['Random'],50.); m.l(r,x.inputs[0]); m.l(r,x.inputs[1]); m.l(c.outputs['UV'],mp.inputs[0]); m.l(x.outputs[0],mp.inputs['Location']); n=m.noise(mp.outputs[0],sc_*2,10,.66,.5); gr=m.n('TexGradient',gradient_type='SPHERICAL'); q=m.n('Mapping'); q.inputs['Location'].default_value=(-1,-1,0); q.inputs['Scale'].default_value=(2,2,1); m.l(c.outputs['UV'],q.inputs[0]); m.l(q.outputs[0],gr.inputs[0]); al=m.math('MULTIPLY',m.math('MULTIPLY',mask(m,gr.outputs[1],0.,.75),mask(m,n,.32,.72)),k)
    d=m.n('BsdfDiffuse'); d.inputs[0].default_value=hexc(col); e=m.n('Emission'); e.inputs[0].default_value=hexc(col); e.inputs[1].default_value=.35; a=m.n('AddShader'); m.l(d.outputs[0],a.inputs[0]); m.l(e.outputs[0],a.inputs[1]); t=m.n('BsdfTransparent'); mx_=m.n('MixShader'); m.l(al,mx_.inputs[0]); m.l(t.outputs[0],mx_.inputs[1]); m.l(a.outputs[0],mx_.inputs[2]); m.l(mx_.outputs[0],m.t.nodes['Material Output'].inputs[0]); return m.m
def card(p,w,h,mat,rx=math.pi/2,rz=0):
    me=bpy.data.meshes.new('card'); me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)]); u=me.uv_layers.new(); [setattr(u.data[i],'uv',q) for i,q in enumerate([(0,0),(1,0),(1,1),(0,1)])]; o=obj('card',me,mat); o.location=p; o.rotation_euler=(rx,0,rz); o.visible_shadow=False; return o
# ---- scanned things
import addon_utils; addon_utils.enable('io_scene_gltf2')
LIB={}
def lib(name):
    if name not in LIB:
        f=glob.glob(f'{TEX}/polyhaven-models-*/{name}/1k/{name}_1k.gltf')[0]; old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); new=[o for o in bpy.data.objects if o not in old]; LIB[name]=[o for o in new if o.type=='MESH']
        for o in new: [c.objects.unlink(o) for c in list(o.users_collection)]
    return LIB[name]
def put(name,loc,s=1,rz=None,tilt=(0,0),k=None,rr=R):
    L=lib(name); src=L[rr.randrange(len(L)) if k is None else k]; o=src.copy(); COL.objects.link(o); o.parent=None; o.matrix_world=Matrix.Translation(V(loc))@Euler((tilt[0],tilt[1],rr.random()*6.28 if rz is None else rz)).to_matrix().to_4x4()@Matrix.Scale(s,4)@Matrix.Rotation(math.pi/2,4,'X').inverted().normalized()@Matrix.Rotation(math.pi/2,4,'X'); return o
# ---- the valley
cx=lambda y: 5.5*np.sin(np.clip((y-16)/30,0,9))*ss(y,16,34)
def land(x,y):
    r=np.abs(x-cx(y)); n=fbm(x*.35,y*.35,1); z=-2.4+6.*ss(r+1.3*(n-.5),6.3,8.9); z=z+(r>8)*0+ss(r,9,60)*(26*fbm(x*.022+3,y*.022,2,5)+3)*(.55+.45*ss(y,-10,80))+ss(y,60,150)*(30*fbm(x*.02,y*.012+5,8,5)); return z+(n-.5)*.7*ss(r,8.5,14)+(fbm(x*1.6,y*1.6,5,4)-.5)*.32
def valley(wl):
    f=lambda a,b,n:np.linspace(a,b,n); xs=np.concatenate([f(-75,-16,70)[:-1],f(-16,16,300),f(16,75,70)[1:]]); ys=np.concatenate([f(-26,10,260)[:-1],f(10,45,150)[:-1],f(45,170,120)]); X,Y=np.meshgrid(xs,ys); return grid(X,Y,land(X,Y),ground(wl),'land')
H=lambda x,y: float(land(np.array([x*1.]),np.array([y*1.]))[0])
# ---- a bridge, stone by stone
def block(poly,y0,y1,mat,gap=.011,jit=.02,bev=.028,parent=None):
    p=poly.buffer(-gap,join_style='mitre')
    if p.is_empty: return
    for g in(p.geoms if p.geom_type=='MultiPolygon' else [p]):
        if g.geom_type!='Polygon' or g.area<.012: continue
        g=g.simplify(.012); c=g.centroid; pts=list(shapely.segmentize(g,.22).exterior.coords)[:-1]; pts=pts if G.LinearRing(pts).is_ccw else pts[::-1]; pts=[(x-c.x+R.uniform(-1,1)*.007,z-c.y+R.uniform(-1,1)*.007) for x,z in pts]; n=len(pts); a,b=y0+R.uniform(-jit,jit),y1+R.uniform(-jit,jit); m0=(a+b)/2
        me=bpy.data.meshes.new('stone'); bm=bmesh.new(); f=[bm.verts.new((x,a-m0,z)) for x,z in pts]; k=[bm.verts.new((x,b-m0,z)) for x,z in pts]; bm.faces.new(f); bm.faces.new(k[::-1]); [bm.faces.new((f[(i+1)%n],f[i],k[i],k[(i+1)%n])) for i in range(n)]; bm.normal_update()
        rim=[e for e in bm.edges if (e.verts[0] in f and e.verts[1] in f) or (e.verts[0] in k and e.verts[1] in k)]; bmesh.ops.bevel(bm,geom=rim,offset=bev*R.uniform(.7,1.5),segments=3,affect='EDGES',profile=.6,clamp_overlap=True); bm.to_mesh(me); bm.free(); o=obj('stone',me,mat); o.location=(c.x,m0,c.y); STONES.append(o)
STONES=[]; RI=5.217; CZ=-1.017; HOLES=[(6.0,2.7,.95),(4.55,3.72,.58),(3.35,4.32,.3)]
top=lambda x: 4.1+1.25*math.cos(min(abs(x)/8.5,1)*math.pi/2)**1.5
def bridge(wl,holes=True,w=1.6,skip=None):
    ST=stone('st_face','medieval_blocks_05','#d8c39a',wl,.5,.4) if 0 else stone('st_face','rock_boulder_dry','#e0c9a2',wl,.55); RG=stone('st_ring','rock_face_03','#ead9b8',wl,.3,.5); MO=stone('st_mortar','rock_pitted_mossy','#8d7c60',wl,.4,.8)
    disc=lambda r,x=0,z=CZ:G.Point(x,z).buffer(r,64); hs=[(s*x,z,r) for x,z,r in HOLES for s in(-1,1)] if holes else []; cutl=shapely.union_all([disc(RI)]+[disc(r,x,z) for x,z,r in hs]); body=G.Polygon([(-9.6,-2.6)]+[(x,top(x)) for x in np.linspace(-9.6,9.6,80)]+[(9.6,-2.6)])
    def ring(cx_,cz_,r0,r1,a0,a1,n,mat,y):
        for i in range(n):
            a,b=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n; P=[(cx_+r*math.cos(q),cz_+r*math.sin(q)) for r,q in[(r0,a),(r0,(a+b)/2),(r0,b),(r1,b),(r1,(a+b)/2),(r1,a)]]; [block(G.Polygon(P),*yy,mat,jit=.035) for yy in y]
    ys=[(-w-.07,-w+.55),(w-.55,w+.07)]; mids=[(-w+.55,-.35),(-.35,.35),(.35,w-.55)]
    ring(0,CZ,RI,RI+.62,-.12,math.pi+.12,31,RG,ys+mids); [ring(x,z,r,r+(.32 if r>.4 else .22),0,2*math.pi,max(9,int(r*20)),RG,ys) for x,z,r in hs]
    solid=body.difference(cutl); rings=shapely.union_all([disc(RI+.62)]+[disc(r+(.32 if r>.4 else .22),x,z) for x,z,r in hs]); face=body.difference(rings); z=-2.6; row=0
    while z<5.4: # courses of stone, cut to fit round the ring and the holes
        h=R.uniform(.3,.44); x=-9.6-R.random()*.6
        while x<9.6:
            l=R.uniform(.42,1.); q=G.box(x,z,x+l,z+h).intersection(face); x+=l
            if not q.is_empty: [block(q,*yy,ST) for yy in ys]
        z+=h; row+=1
    for q in(solid.geoms if solid.geom_type=='MultiPolygon' else [solid]): # the mortar behind the faces
        v,e=[],[]; tri=[t for t in shapely.constrained_delaunay_triangles(shapely.segmentize(q.simplify(.01),.5)).geoms]; idx={}
        me=bpy.data.meshes.new('core'); bm=bmesh.new(); f=[bm.verts.new((*c,0)) for c in list(q.exterior.coords)[:-1]]; bm.free(); V_,F_=[],[]
        for t in tri:
            c=list(t.exterior.coords)[:3]; k=[]
            for p in c: idx.setdefault((round(p[0],4),round(p[1],4)),len(idx)); k.append(idx[(round(p[0],4),round(p[1],4))])
            F_.append(k)
        P=np.array(list(idx)); n=len(P); vs=[(x,-w+.02,z) for x,z in P]+[(x,w-.02,z) for x,z in P]; fs=[tuple(k) for k in F_]+[tuple(i+n for i in k[::-1]) for k in F_]
        for r in[q.exterior,*q.interiors]:
            L=[idx.get((round(a,4),round(b,4))) for a,b in shapely.segmentize(q.simplify(.01),.5).exterior.coords] if r is q.exterior else [idx.get((round(a,4),round(b,4))) for a,b in r.coords]; fs+=[(a,b,b+n,a+n) for a,b in zip(L,L[1:]) if a is not None and b is not None and a!=b]
        me.from_pydata(vs,[],fs); me.update(); obj('core',me,MO)
    x=-9.6
    while x<9.6: # parapet and its cap stones
        l=R.uniform(.5,.95); a,b=x,x+l; P=[(a,top(a)),(b,top(b)),(b,top(b)+.5),(a,top(a)+.5)]; C=[(a,top(a)+.5),(b,top(b)+.5),(b,top(b)+.68),(a,top(a)+.68)]; x+=l
        for y in(-w,w-.34): block(G.Polygon(P),y-.02,y+.36,ST); block(G.Polygon(C),y-.1,y+.44,RG,jit=.02)
    X,Y=np.meshgrid(np.linspace(-9.6,9.6,120),np.linspace(-w+.3,w-.3,24)); grid(X,Y,np.vectorize(top)(X)+.02+(fbm(X*2,Y*2,3)-.5)*.1,DIRT,'road')
# ---- water
def river(wl,flood):
    f=lambda a,b,n:np.linspace(a,b,n); ys=np.concatenate([f(-26,-3,360)[:-1],f(-3,8,130)[:-1],f(8,110,260)]); u=f(-1,1,330); U,Y=np.meshgrid(u,ys); X=U*10.5+cx(Y); foam=np.zeros_like(X)
    if not flood: Z=wl+(fbm(X*1.1,Y*.8,3,5)-.5)*.1; foam=.0*X+.45*ss(np.abs(X-cx(Y)),5.6,7.2)
    else:
        up=ss(Y,-1.2,1.); chute=np.exp(-(X/4.3)**4)*ss(Y,-8,-.6); w=fbm(X*.4,Y*.2,3,4)-.5; big=fbm(X*.42+w,Y*.2,11,4,.45)-.5; rid=(1-np.abs(2*fbm(X*.75+w*3,Y*.24,9,4,.5)-1))**2; Z=wl*(1-up)+(wl+2.4)*up+chute*2.0*(1-up)+big*(2.6-1.6*up)+(rid-.5)*(.75-.45*up)+(fbm(X*2.6,Y*.9,6,4)-.5)*.2
        hyd=np.exp(-((Y+8.5+X*X*.05)/1.5)**2)*(1-up); Z=Z+hyd*(.5+.9*(fbm(X*1.2,Y*1.2,21,5)-.4)); foam=.12+.55*ss(rid,.72,.98)+.3*chute+.62*hyd+.5*np.exp(-((np.abs(X)-6)/1.2)**2)*ss(Y,-11,-3)*(1-up)+.6*np.exp(-((Y-1.8)/.4)**2)-.12*up
    return grid(X,Y,Z,water(flood),'river',foam=foam)
def drops(P,D,s,mat): # P points, D direction with length, s sizes: little stretched beads of water
    t=bpy.data.meshes.new('t'); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); bv=np.array([v.co[:] for v in bm.verts]); bf=np.array([[v.index for v in q.verts] for q in bm.faces]); bm.free(); n=len(P); L=np.linalg.norm(D,axis=1,keepdims=True)+1e-6; d=D/L; a=np.cross(d,[.1,.2,1.]); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(d,a); st=1.5+np.minimum(L,14)*.75
    v=P[:,None]+s[:,None,None]*(bv[None,:,0:1]*a[:,None]+bv[None,:,1:2]*b[:,None]+bv[None,:,2:3]*d[:,None]*st[:,None]); q=(bf[None]+np.arange(n)[:,None,None]*len(bv)).reshape(-1,3); return mesh(v.reshape(-1,3),q,mat,'drops')
def jet(x,z,r,v0,wl,mat,seed):
    T=np.linspace(0,1.35,90); a=np.linspace(0,2*np.pi,64); TT,AA=np.meshgrid(T,a,indexing='ij'); y=-1.55-v0*TT; zz=z+.4*TT-4.9*TT**2; rad=r*(.93+.35*TT+1.1*ss(TT,.5,1.35)); n=fbm(np.cos(AA)*2.2+seed,np.sin(AA)*2.2+TT*2.-seed,seed,5,.55)-.5; n2=fbm(np.cos(AA)*5+seed,np.sin(AA)*5+TT*5,seed+3,5,.6)-.5; rad=rad*(1+n*(.3+.8*TT)+n2*(.16+.5*TT))
    X=x+np.cos(AA)*rad; Z=zz+np.sin(AA)*rad*(1-.1*TT); Y=y+n*.8*TT; grid(X,Y,Z,mat,'jet',foam=.1+.75*TT+n2*1.1)
    k=int(2200*r+300); t=rng.random(k)**.7*1.35; q=rng.random(k)*6.283; rr=r*(1+1.6*t)*(.85+rng.random(k)*.55); P=np.stack([x+np.cos(q)*rr,-1.55-v0*t*(.85+.3*rng.random(k)),z+.4*t-4.9*t*t+np.sin(q)*rr],1); D=np.stack([np.cos(q)*1.5,np.full(k,-v0),.4-9.8*t+np.sin(q)*1.5],1); return P,D
def burst(c,n,sp,vy=0,up=5,spread=(.8,.8,.3)):
    P0=np.array(c)+rng.normal(size=(n,3))*spread; v=rng.normal(size=(n,3))*[sp,sp,sp*.6]+[0,vy,up]; t=rng.random((n,1))*.8; return P0+v*t+[0,0,-4.9]*t*t, v+[0,0,-9.8]*t
# ---- light and camera
def sky(h,k,rot,sun=None):
    wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; t=wd.node_tree; e=t.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(glob.glob(f'{TEX}/polyhaven-hdris-*/{h}/{h}_2k.hdr')[0]); c=t.nodes.new('ShaderNodeTexCoord'); m=t.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value=(0,0,rot); t.links.new(c.outputs['Generated'],m.inputs[0]); t.links.new(m.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value=k
    if sun: d,en,col,ang=sun; l=bpy.data.lights.new('sun','SUN'); l.energy=en; l.color=hexc(col)[:3]; l.angle=ang; o=bpy.data.objects.new('sun',l); COL.objects.link(o); o.rotation_euler=(-V(d)).to_track_quat('-Z','Y').to_euler()
CAM=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',CAM); COL.objects.link(cam); sc.camera=cam
def look(p,to,fov,focus,f=2.8): cam.location=p; cam.rotation_euler=(V(to)-V(p)).to_track_quat('-Z','Y').to_euler(); CAM.sensor_fit='VERTICAL'; CAM.sensor_height=24; CAM.angle=math.radians(fov); CAM.dof.use_dof=True; CAM.dof.focus_distance=(V(focus)-V(p)).length; CAM.dof.aperture_fstop=f; CAM.clip_end=600
def who(n,p,s=1.,rz=0): c=Cut([n],1500,1500,s); c.o.location=p; c.o.rotation_euler=(0,0,rz); return c
m=N('dirt'); q=flat(m,'brown_mud_leaves_01',.5); m.l(q['diff'],m.b.inputs['Base Color']); m.l(q['rough'],m.b.inputs['Roughness']); m.bump(q['disp'],.8,.05); DIRT=m.m
def leaf():
    m=N('blade'); u=m.n('Attribute',attribute_name='h'); k=m.n('Attribute',attribute_name='k'); g=m.n('NewGeometry'); n=m.noise(g.outputs['Position'],.45,5,.6); lo=m.mixc(mask(m,n,.35,.65),hexc('#26401a'),hexc('#3c5220')); hi=m.mixc(mask(m,n,.35,.65),hexc('#65862f'),hexc('#93964a')); c=m.mixc(u.outputs['Fac'],lo,hi); c=m.mixc(rng01(m,k.outputs['Fac'],.86,.95),c,hexc('#c9b36a')); m.l(c,m.b.inputs['Base Color']); m.b.inputs['Roughness'].default_value=.42; m.b.inputs['Specular IOR Level'].default_value=.35
    t=m.n('BsdfTranslucent'); m.l(c,t.inputs[0]); x=m.n('MixShader'); x.inputs[0].default_value=.38; m.l(m.b.outputs[0],x.inputs[1]); m.l(t.outputs[0],x.inputs[2]); m.l(x.outputs[0],m.t.nodes['Material Output'].inputs[0]); return m.m
def patch(seed,n=1100,rad=.75,h0=.3): # a tuft of real blades, reused all over the bank
    q=np.random.default_rng(seed); a=q.random(n)*6.283; d=np.sqrt(q.random(n))*rad; h=h0*(.45+q.random(n)**1.6)*(1.1-.4*d/rad); f=q.random(n)*6.283; ln=h*(.25+.75*q.random(n)); w=.0045+.004*q.random(n); s4=np.array([0,.35,.7,1.]); V_=[]
    for sg_ in(-1,1):
        x=(d*np.cos(a))[:,None]+np.cos(f)[:,None]*ln[:,None]*s4**2-np.sin(f)[:,None]*sg_*w[:,None]*(1-s4**1.5*.95); y=(d*np.sin(a))[:,None]+np.sin(f)[:,None]*ln[:,None]*s4**2+np.cos(f)[:,None]*sg_*w[:,None]*(1-s4**1.5*.95); V_.append(np.stack([x,y,h[:,None]*(s4-.18*s4**3)],-1))
    v=np.stack(V_,2).reshape(-1,3); o=np.arange(n)[:,None]*8; Q=np.concatenate([o+np.array([[2*i,2*i+1,2*i+3,2*i+2]]) for i in range(3)]); return mesh(v,Q,BLADE,'patch',h=np.tile(np.repeat(s4,2),n),k=np.repeat(q.random(n),8))
BLADE=leaf()
CLEAR=-1
def dress(wl,near=1500,trees=60): # grass, bushes, rocks and trees, thickest near the camera
    rr=random.Random(8); P=[patch(i,h0=.15+.055*i) for i in range(5)]; n=0; c=cam.location
    for p in P: p.location=(0,0,-80)
    while n<near:
        y=-25+rr.random()**1.4*62; x=rr.uniform(-19,19); z=H(x,y)
        if z<wl+1. or (abs(y)<2. and abs(x)<9.9) or H(x+.4,y)-H(x-.4,y)>.9: continue
        o=P[min(4,int(rr.random()**1.5*5))].copy(); COL.objects.link(o); o.location=(x,y,z-.02); o.rotation_euler=((H(x,y+.3)-H(x,y-.3))/.6,-(H(x+.3,y)-H(x-.3,y))/.6,rr.random()*6.28); o.scale=(rr.uniform(.9,1.4),)*3; n+=1
        if n%5==0: put('grass_medium_01',(x+.3,y,H(x+.3,y)-.02),rr.uniform(1.6,3),rr=rr,k=rr.randrange(6))
    for i in range(60):
        y=rr.uniform(-20,30); s=rr.choice([-1,1]); x=s*rr.uniform(8.6,18); z=H(x,y)
        if abs(y)>2.8 and z>wl+.6 and (V((x,y,z))-c).length>8: put(rr.choice(['shrub_02','fern_02','fern_02']),(x,y,z-.05),rr.uniform(.9,1.8),rr=rr)
    for i in range(80):
        y=rr.uniform(-22,34); s=rr.choice([-1,1]); x=float(cx(np.array([y]))[0])+s*rr.uniform(6.6,9.)
        if abs(y)>2.2 and (V((x,y,2))-c).length>7 and not(s==CLEAR and y<-3 and abs(x)>7.2): put(rr.choice(['rock_moss_set_01','rock_moss_set_02','rock_moss_set_02','rock_07']),(x,y,H(x,y)-.1),rr.uniform(.6,1.7),rr=rr)
    n=0
    while n<trees:
        y=7+rr.random()**1.3*120; x=rr.uniform(-62,62); d=abs(x-float(cx(np.array([y]))[0]))
        if d<10.5 or d>13+y*.7 or any(abs(x-hx)<5.5 and -4<hy-y<22 for hx,hy,*_ in VILLAGE): continue
        put(rr.choice(['island_tree_02','island_tree_01','fir_sapling_medium','fir_sapling_medium','fir_sapling_medium']),(x,y,H(x,y)-.2),rr.uniform(.8,1.25),rr=rr); n+=1
VILLAGE=[(-13.5,17,.35,1.),(-19.5,24,-.3,1.15),(-14.,31,.15,.95),(-24,34,.5,1.2),(15.5,22,-.4,1.05),(21,31,.3,1.2),(-19,43,0,1.1)]
def walls(name,t,sc_,tint):
    m=N(name); q=scan(m,t,m.coord((sc_,)*3)); m.l(m.mixc(.6,q['diff'],hexc(tint),'MULTIPLY'),m.b.inputs['Base Color']); m.l(q['rough'],m.b.inputs['Roughness']); m.bump(q['disp'],1.,.06); return m.m
def village():
    WA=walls('wall','stone_wall',.42,'#efe0c4'); RO=walls('roof','roof_slates_02',.4,'#b9bfc6'); GL=N('win'); GL.b.inputs['Base Color'].default_value=hexc('#1a1712'); GL.b.inputs['Roughness'].default_value=.1; GL.b.inputs['Emission Color'].default_value=hexc('#ffb45a'); GL.b.inputs['Emission Strength'].default_value=1.6 if SCN!='calm' else .15; GL=GL.m
    for x,y,rz,s in VILLAGE:
        e=bpy.data.objects.new('h',None); COL.objects.link(e); e.location=(x,y,H(x,y)-.5); e.rotation_euler=(0,0,rz); e.scale=(s,)*3; w,d,h,g=5.2,4.,3.1,2.1
        me=bpy.data.meshes.new('house'); a,b=w/2,d/2; me.from_pydata([(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0),(-a,-b,h),(a,-b,h),(a,b,h),(-a,b,h),(-a,0,h+g),(a,0,h+g)],[],[(0,1,5,4),(2,3,7,6),(1,2,6,9,5),(3,0,4,8,7)]); obj('house',me,WA).parent=e; ln=math.hypot(b,g); an=math.atan2(g,b)
        for q in(-1,1): box((w+.5,ln+.45,.16),RO,(0,q*(b/2+.1),h+g/2+.02),(-q*an,0,0),parent=e)
        box((.75,.75,1.7),WA,(a-.7,0,h+g+.1),parent=e); box((.95,2.,.12),OLD,(-.2,-b-.03,1.),(math.pi/2,0,0),parent=e)
        for wx in(-1.7,1.5): box((.72,.05,.85),GL,(wx,-b-.02,1.75),parent=e); [box((.1,.1,1.05),OAK,(wx+k,-b-.06,1.75),parent=e) for k in(-.4,0,.4)]; [box((.95,.1,.1),OAK,(wx,-b-.06,1.75+k),parent=e) for k in(-.47,.47)]
# ================= scenes
if __name__=='__main__' and SCN!='lib':
    if SCN=='flood': # the payoff: the river goes through the holes
        WL=.2; look((-3.4,-23.,4.4),(.1,0,3.35),50,(-2,-3,4),4.); sky('overcast_soil_puresky',.62,2.4,((-.8,-.3,.36),5.,'#ffc98a',.03)); valley(WL); village(); bridge(WL); river(WL,True); JM=water(True)
        for i,(x,z,r) in enumerate(HOLES[:2]):
            for s in(-1,1):
                P,D=jet(s*x,z-.05,r*.95,6.4 if i==0 else 5.4,WL,JM,7*i+s+3); drops(P,D*.35,rng.random(len(P))**5*.014+.003,spraymat())
        for c,n,sp,vy,up in[((0,-8.5,WL+.7),16000,2.1,-2,3.8),((6,-6.6,WL+.4),7000,1.5,-2,3.4),((-6,-6.6,WL+.4),9000,1.5,-2,3.6),((4.6,-5.4,WL+.5),3000,1.1,-1.5,2.7),((-4.6,-5.4,WL+.5),3000,1.1,-1.5,2.7)]: P,D=burst(c,n,sp,vy,up,(1.8 if n>9500 else .7,.7,.3)); drops(P,D*.4,rng.random(n)**7*.022+.003,spraymat())
        MI=mistmat('#efe8da',.5); [card((x,y,z),w,w*.6,MI) for x,y,z,w in[(0,-9.3,1.5,7.5),(6,-7.6,1.3,5),(-6,-7.6,1.3,5),(2.6,-12,.9,5),(-2.6,-12,.9,5)]]; HZ=mistmat('#a9b0b2',.42,.5); [card((x,y,z),w,h,HZ) for x,y,z,w,h in[(-14,50,10,90,20),(18,72,14,130,30),(0,110,20,200,50)]]
        dress(WL,1500,150); g=lambda x,y:(x,y,H(x,y)); who('nell_calm',(1.3,-.9,top(1.3)+.32),1.25); who('mayor_calm',(-.9,-.9,top(.9)+.25),1.25); b=who('bruno_barrel',(-2.9,-8.6,2.35),1.05); b.o.rotation_euler=(0,-.4,0); q=V((-2.9,-8.6,2.08))+V((math.sin(-.4),0,math.cos(-.4)))*.02; M=Matrix.Translation(q)@Euler((.12,-.4,.5)).to_matrix().to_4x4()@Matrix.Scale(1.3,4)
        for o in lib('wine_barrel_01'):
            if 'Lid' in o.name: continue
            k=o.copy(); COL.objects.link(k); k.parent=None; k.matrix_world=M@o.matrix_world
    if SCN=='calm':
        WL=-1.1; look((-12.6,-18.,H(-12.6,-18.)+1.75),(-4.4,0,4.5),50,(-10.1,-13.,5),2.); sky('kloofendal_48d_partly_cloudy_puresky',.8,.6,((-.7,-.45,.5),4.4,'#ffd9a0',.012)); valley(WL); village(); bridge(WL); river(WL,False); HZ=mistmat('#dfe6ea',.3,.5); [card((x,y,z),w,h,HZ) for x,y,z,w,h in[(-14,52,10,90,20),(18,72,14,130,30),(0,110,20,200,50)]]
        dress(WL,1700,150); g=lambda x,y:(x,y,H(x,y)-.04); who('nell_calm',g(-9.32,-13.1),.8,-.45); who('mayor_gold',g(-10.15,-12.85),.86,-.45); who('bruno_proud',g(-10.98,-12.4),.86,-.45)
    r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.samples=SPP; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=6; c.transparent_max_bounces=24; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=4; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=4
    r.resolution_x=W; r.resolution_y=W*16//9; r.resolution_percentage=100; r.image_settings.file_format='PNG'; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.45 if SCN=='flood' else .3; r.filepath=OUTP; bpy.ops.render.render(write_still=True); print('objects',len(bpy.data.objects))
