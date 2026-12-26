"""Second batch of openings (contests). Same call as hooks.py. Physics is baked once into sim_<name>.npz by: python3 hooks2.py <name> bake"""
from kit import *
def pch(xs,ys):                                          # smooth monotone curve through points
    xs,ys=np.array(xs,float),np.array(ys,float);h=np.diff(xs);d=np.diff(ys)/h;m=np.r_[d[0],[0 if a*b<=0 else 3*(p+q)/((2*q+p)/a+(q+2*p)/b) for a,b,p,q in zip(d,d[1:],h,h[1:])],d[-1]]
    def f(t):
        i=int(np.clip(np.searchsorted(xs,t)-1,0,len(h)-1));s=cl((t-xs[i])/h[i]);return (2*s**3-3*s*s+1)*ys[i]+(s**3-2*s*s+s)*h[i]*m[i]+(3*s*s-2*s**3)*ys[i+1]+(s**3-s*s)*h[i]*m[i+1]
    return f
def bake(name,dyn,still,ball,T,FPS=240):                 # dyn: [(object, mass)], ball: (object, t -> position)
    S.render.fps=FPS;S.frame_start=1;S.frame_end=int(T*FPS)+1;bpy.ops.rigidbody.world_add();w=S.rigidbody_world;w.substeps_per_frame=5;w.solver_iterations=20;w.point_cache.frame_end=S.frame_end;act=lambda o:setattr(bpy.context.view_layer.objects,'active',o)
    for o,m in dyn:
        act(o);bpy.ops.rigidbody.object_add(type='ACTIVE');r=o.rigid_body;r.mass=m;r.collision_shape='CONVEX_HULL';r.use_margin=True;r.collision_margin=.0006;r.friction=.55;r.restitution=.12;r.use_deactivation=True;r.use_start_deactivated=True;r.angular_damping=.12
    for o in still:act(o);bpy.ops.rigidbody.object_add(type='PASSIVE');o.rigid_body.collision_shape='BOX' if o!=ball[0] else 'SPHERE'
    b,f=ball;act(b);bpy.ops.rigidbody.object_add(type='PASSIVE');b.rigid_body.kinematic=True;b.rigid_body.collision_shape='SPHERE';b.rigid_body.friction=.3
    for k in range(S.frame_end):b.location=f(k/FPS);b.keyframe_insert('location',frame=k+1)
    R=[]
    for k in range(S.frame_end):
        S.frame_set(k+1)
        if k%2==0:g=bpy.context.evaluated_depsgraph_get();R.append([[*(q:=o.evaluated_get(g).matrix_world).translation,*q.to_quaternion()] for o,_ in dyn])
    R=np.array(R,'f');np.savez_compressed(f'{D}/sim_{name}.npz',R=R,n=len(dyn));print('baked',R.shape,'moved',int((np.linalg.norm(R[-1,:,:3]-R[0,:,:3],axis=1)>.05).sum()))
def walls():
    """a wrecking ball against glass, wood and brick"""
    from mathutils import Quaternion
    VB,RB,ZB=9.,.36,1.22;X=[0,3.,6.];hitS=[(x-RB-.05+2.)/VB for x in X];pos=lambda s:V((-2.+VB*s,0,ZB+.012*(-2.+VB*s-3)**2-.05));HF=[.32,1.6,2.9]
    warp=pch([0,HF[0],.9,HF[1],2.15,HF[2],3.5,5,7.5],[hitS[0]-.062,hitS[0]+.012,hitS[0]+.085,hitS[1]+.012,hitS[1]+.085,hitS[2]+.012,hitS[2]+.12,hitS[2]+.30,hitS[2]+.52])
    env('warehouse',60,0,75,0.,.85,rot=200,exp=.25);[bpy.data.objects.remove(o) for o in list(C.objects) if o.get('bg') or (o.type=='LIGHT' and o.data.type=='AREA')]
    # ---- the hall
    m,t,b=mat('floor');n=N(t);o=n('ShaderNodeTexCoord').outputs['Object'];f=n.noise(o,1.3,8,.65);g=n.noise(o,22,6,.7);t.links.new(n.ramp(n.m('ADD',n.m('MULTIPLY',f,.7),n.m('MULTIPLY',g,.3)),[(.3,lin('#55524d')),(.55,lin('#8b867d')),(.75,lin('#a9a398'))]),b.inputs['Base Color']);t.links.new(n.m('ADD',.25,n.m('MULTIPLY',f,.7)),b.inputs['Roughness']);t.links.new(n('ShaderNodeBump',{'Height':g,'Strength':.35,'Distance':.004}).outputs[0],b.inputs['Normal'])
    fl=box(60,40,.2,(4,8,-.1),m,.001);wl=plain('back','#8d8f92',.8,bump=.6,sc=5,var=.45);box(60,.3,9,(4,9.2,4.5),wl,.01);box(60,14,.2,(4,4,7.6),plain('roof','#1b1c22',.8),.01);wi=plain('win','#dfeaff',.5,em=5.5);st=plain('steel','#2b3a55',.45,.6,var=.5,sc=8)
    for i in range(-7,11):
        x=i*2.4
        for z in(2.2,3.7,5.2):box(1.7,.05,1.2,(x,9.02,z),wi,.002)
        if i%2==0:box(.30,.30,9,(x+1.2,6.4,4.5),st,.02);box(.55,.55,.5,(x+1.2,6.4,.25),wl,.02)
    lamp('SUN',4.2,(2.6,-2.2,3.6),(0,0,0),(1,.93,.82),angle=.02);lamp('AREA',260,(9.5,1.5,4.2),(3,0,1),(.80,.88,1),size=3).visible_glossy=False
    # ---- ball and chain
    m,t,b=mat('paint');n=N(t);o=n('ShaderNodeTexCoord').outputs['Object'];q=n.ramp(n.noise(o,5,9,.75),[(.50,(0,0,0)),(.56,(1,1,1))]);t.links.new(n.mix(q,lin('#1f2fd0'),lin('#6e6a66')),b.inputs['Base Color']);t.links.new(q,b.inputs['Metallic']);t.links.new(n.mix(q,(.28,)*3,(.42,)*3),b.inputs['Roughness']);b.inputs['Coat Weight'].default_value=.3;t.links.new(n('ShaderNodeBump',{'Height':n.noise(o,9,6,.6),'Strength':.35,'Distance':.01}).outputs[0],b.inputs['Normal'])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=RB);ball=bpy.context.object;ball.data.materials.append(m);ball.data.polygons.foreach_set('use_smooth',[True]*len(ball.data.polygons));ch=metal('chain','#8b8d92',.3);kids=[]
    k=cyl(.11,.16,(0,0,RB+.04),ch,48,.02);kids.append(k)
    for i in range(24):
        bpy.ops.mesh.primitive_torus_add(major_radius=.075,minor_radius=.021,major_segments=32,minor_segments=12,rotation=(pi/2,0,i%2*pi/2));c=bpy.context.object;c.data.transform(Matrix.Scale(1.5,4,(0,1,0)));c.location=(0,0,RB+.20+i*.165);c.data.polygons.foreach_set('use_smooth',[True]*len(c.data.polygons));c.data.materials.append(ch);kids.append(c)
    for c in kids:c.parent=ball
    r=np.random.default_rng(11);dyn=[];still=[fl]
    def cube(sx,sy,sz,bev=0):
        bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
        for v in bm.verts:v.co=V((v.co.x*sx,v.co.y*sy,v.co.z*sz))
        if bev:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=1,affect='EDGES')
        return bm
    # glass
    G=juice('glass','#d9f2ea',1.);G.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.45;Ge=plain('edge','#7fd0b4',.15,tr=.6);W_,H_=2.3,2.5
    a,q=r.uniform(0,2*pi,210),np.r_[r.uniform(.02,.5,120),r.uniform(.4,1.7,90)];sd=np.stack([a*0,q*np.cos(a),q*np.sin(a)-.03],1);sd=sd[(abs(sd[:,1])<W_/2)&(abs(sd[:,2])<H_/2)]
    for o,c in fracture(cube(.012,W_,H_),sd,G,Ge,near=26):o.location=c+V((X[0],0,H_/2+.02));dyn.append((o,.35))
    fr=plain('frame','#22242c',.4,.7)
    for y in(-W_/2-.03,W_/2+.03):still.append(box(.09,.055,H_+.08,(X[0],y,H_/2+.04),fr,.006))
    box(.09,W_+.11,.055,(X[0],0,H_+.05),fr,.006)
    me=bpy.data.meshes.new('pane');cube(.012,W_,H_).to_mesh(me);pane=[obj('pane',me,G)];pane[0].location=(X[0],0,H_/2+.02);boards=[]
    # wood
    
    def plank(nm,k):
        m,t,b=mat(nm);n=N(t);o=n('ShaderNodeTexCoord').outputs['Object'];oi=n('ShaderNodeObjectInfo').outputs['Random'];p=n('ShaderNodeVectorMath',{0:o,1:n('ShaderNodeCombineXYZ',{0:n.m('MULTIPLY',oi,7.),1:n.m('MULTIPLY',oi,5.)}).outputs[0]},operation='ADD').outputs[0]
        a=n.noise(n('ShaderNodeMapping',{0:p,'Scale':(9,9,.45)}).outputs[0],1.6,5,.6);f=n.noise(n('ShaderNodeMapping',{0:p,'Scale':(120,120,2.2)}).outputs[0],1.,6,.7);v=n.m('ADD',n.m('MULTIPLY',n.m('PINGPONG',n.m('MULTIPLY',a,11),1),.45),n.m('MULTIPLY',f,.55))
        t.links.new(n.ramp(v,[(.2,tuple(q*k for q in lin('#8a5a2e'))),(.5,tuple(q*k for q in lin('#c08a52'))),(.8,tuple(q*k for q in lin('#dcb07a')))]),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.62;t.links.new(n('ShaderNodeBump',{'Height':v,'Strength':.5,'Distance':.002}).outputs[0],b.inputs['Normal']);return m
    wd=plank('planks',.85);wi2=plank('split',1.35)
    for i in range(12):
        y=-1.1+i*.2;near=abs(y)<.6;zz=np.sort(np.r_[r.uniform(-.75,.75,9 if near else 3),-1.1,1.1]);sd=np.stack([r.uniform(-.004,.004,len(zz)),r.uniform(-.085,.085,len(zz)),zz],1)
        bm=cube(2.5,.19,.032,.003);bm.transform(Matrix.Rotation(pi/2,4,'Y'));me=bpy.data.meshes.new('bd');bm.to_mesh(me);boards.append(obj('bd',me,wd));boards[-1].location=(X[1],y,1.27)
        for o,c in fracture(bm,sd,wd,wi2,near=12):o.location=c+V((X[1],y,1.27));dyn.append((o,1.2))
    # brick
    m,t,b=mat('brick');n=N(t);tc=n('ShaderNodeTexCoord').outputs['Object'];oi=n('ShaderNodeObjectInfo').outputs['Random'];f=n.noise(n('ShaderNodeVectorMath',{0:tc,1:n('ShaderNodeCombineXYZ',{0:n.m('MULTIPLY',oi,9.)}).outputs[0]},operation='ADD').outputs[0],26,8,.7)
    cr=n.ramp(oi,[(0,lin('#8c3f2b')),(.35,lin('#a85238')),(.7,lin('#b9674a')),(1,lin('#74382b'))]);t.links.new(n.mix(n.ramp(f,[(.38,(.75,)*3),(.62,(0,0,0))]),cr,lin('#4d2a22')),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.88;t.links.new(n('ShaderNodeBump',{'Height':f,'Strength':.8,'Distance':.003}).outputs[0],b.inputs['Normal']);mo=plain('mortar','#b8b0a3',.95,bump=.8,sc=30,var=.3);inn=plain('brick in','#c4694a',.95,bump=.9,sc=34,var=.35)
    bl,bt,bh=.215,.105,.065
    for j in range(33):
        for i in range(-6,7):
            y0=i*(bl+.010)+(j%2)*(bl+.01)/2;lo,hi=max(-1.15,y0-bl/2),min(1.15,y0+bl/2)
            if hi-lo<.05:continue
            p=V((X[2],(lo+hi)/2,.034+j*(bh+.0105)));bm=cube(bt,hi-lo,bh,.004);d=math.hypot(p.y,p.z-ZB)
            if d<.55 and r.random()<.6:
                for o,c in fracture(bm,r.uniform(-.5,.5,(int(r.integers(2,5)),3))*np.array([bt,hi-lo,bh])*.8,m,inn):o.location=p+c;dyn.append((o,.7))
            else:me=bpy.data.meshes.new('b');bm.to_mesh(me);bm.free();o=obj('b',me,m);o.location=p;dyn.append((o,2.6))
            q=box(bt-.016,hi-lo+.006,.0102,(p.x,p.y,p.z+bh/2+.0052),mo,.0005);dyn.append((q,.12)) if d<1.5 else dyn.append((q,.12))
    print('pieces',len(dyn))
    if sys.argv[2]=='bake':[bpy.data.objects.remove(o) for o in pane+boards];bake('walls',dyn,still,(ball,pos),hitS[2]+.75);sys.exit()
    Z=np.load(f'{D}/sim_walls.npz');A=Z['R'].astype('f');assert Z['n']==len(dyn),(Z['n'],len(dyn));own=np.abs(A[0,:,0][:,None]-np.array(X)).argmin(1)
    # chips and dust
    dm=[plain('gl chip','#d8efe8',.1,tr=.7),plain('w chip','#d9a86a',.8),plain('b chip','#a85a40',.95)];em=[empty(f'c{i}') for i in range(3)];nn=[2600,2600,7000];cs=[]
    for i,k in enumerate(nn):a=r.uniform(0,2*pi,k);q=np.abs(r.normal(0,.30,k));sp=r.gamma(2.,1.5,k);v=np.stack([VB*r.uniform(.25,1.25,k),np.cos(a)*sp*.8,np.sin(a)*sp*.8+.4],1);cs.append((np.stack([np.full(k,X[i]+.03),np.cos(a)*q,ZB+np.sin(a)*q],1),v,r.gamma(1.4,(.0034,.0024,.0030)[i],k)+.0012))
    puffs=[]
    for i,(k,c,a0) in enumerate(((7,'#dfe8e6',.10),(12,'#d8bf98',.22),(26,'#c9a08a',.42))):
        for j in range(k):
            m,t,_=mat(f'd{i}{j}');t.nodes.clear();n=N(t);uv=n('ShaderNodeTexCoord').outputs['Object'];l=n('ShaderNodeVectorMath',{0:uv},operation='LENGTH').outputs[1];ns=n.noise(n('ShaderNodeVectorMath',{0:uv,1:(j*3.1,i*7.,j*1.7)},operation='ADD').outputs[0],2.6,7,.62);al=n.m('MULTIPLY',n.ramp(l,[(.0,(1,1,1)),(.5,(0,0,0))]),n.ramp(ns,[(.40,(0,0,0)),(.72,(1,1,1))]));val=n('ShaderNodeValue');val.outputs[0].default_value=0
            sh=n('ShaderNodeMixShader',{0:n.m('MULTIPLY',al,val.outputs[0]),1:n('ShaderNodeBsdfTransparent').outputs[0],2:n('ShaderNodeAddShader',{0:n('ShaderNodeBsdfDiffuse',{0:(*lin(c),1)}).outputs[0],1:n('ShaderNodeEmission',{0:(*lin(c),1),1:.16}).outputs[0]}).outputs[0]});t.links.new(sh.outputs[0],n('ShaderNodeOutputMaterial').inputs[0])
            bpy.ops.mesh.primitive_plane_add(size=1);o=bpy.context.object;o.data.materials.append(m);o.visible_shadow=False;a=r.uniform(0,2*pi);q=r.uniform(0,.8);puffs.append((o,val.outputs[0],i,V((X[i]+.05,q*math.cos(a),ZB+q*math.sin(a))),V((r.uniform(.4,3.4),math.cos(a)*1.3,math.sin(a)*1.0)),r.uniform(.5,1.1),a0,r.uniform(0,6)))
    def pose(t):
        S.cycles.transparent_max_bounces=48;s=warp(t);f=min(len(A)-1.001,s*120);i=int(f);k=f-i;P=A[i,:,:3]*(1-k)+A[i+1,:,:3]*k;q0,q1=A[i,:,3:],A[i+1,:,3:];q1=np.where((q0*q1).sum(1,keepdims=True)<0,-q1,q1);Qr=q0*(1-k)+q1*k
        P=P.copy();Qr=Qr.copy()
        for w in range(3):                               # each wall stands still until its own hit
            g=own==w;b=int((hitS[w]-.004)*120);e=cl((s-hitS[w]+.004)/.035)
            if e<=0:P[g]=A[0,g,:3];Qr[g]=A[0,g,3:]
            else:
                P[g]-=(A[b,g,:3]-A[0,g,:3]);qa=A[0,g,3:];qb=Qr[g];qb=np.where((qa*qb).sum(1,keepdims=True)<0,-qb,qb);Qr[g]=qa*(1-e)+qb*e
        for (o,_),p,q in zip(dyn,P,Qr):o.rotation_mode='QUATERNION';o.location=p;o.rotation_quaternion=Quaternion(q).normalized()
        for w,wh in((0,pane),(1,boards)):on=bool(s>hitS[w]-.002);show(wh,not on);show([d[0] for d,g in zip(dyn,own==w) if g],on)
        ball.location=pos(s);ball.rotation_euler=(0,.10*math.sin(s*5),.4)
        for i,(p0,v,rr) in enumerate(cs):
            u=s-hitS[i]-.008
            if u<=0:drops(em[i],p0[:0],rr[:0],dm[i]);continue
            dr=(1-math.exp(-u*3))/3;P=p0+v*dr;P[:,2]-=4.9*u*u;P[:,2]=np.maximum(P[:,2],.004);drops(em[i],P,rr,dm[i],v*math.exp(-u*3),.10);em[i].data.polygons.foreach_set('use_smooth',[False]*len(em[i].data.polygons))
        cx=min(pos(s).x,X[2]+.95-.9*math.exp(-max(0,pos(s).x-X[2]-.05)*1.0)) if pos(s).x>X[2]+.05 else pos(s).x
        sk=sum(.030*math.exp(-(t-h)*8)*math.sin((t-h)*95) for h in HF if t>=h);fin=out((t-HF[2])/2.4);look((cx+.12,0,ZB-.13+sk+.02*fin),mix(1.95,2.75,fin),4.7,mix(41,30,fin)+3*math.sin(t*.5),mix(3,5,fin),2.2,-.2)
        cq=cam.rotation_euler.to_quaternion()
        for o,vl,i,p,v,sz,a0,ph in puffs:
            u=s-hitS[i]-.01;o.hide_render=bool(u<=0)
            if u>0:g=1-math.exp(-u*4);o.location=p+v*g*.55+V((0,0,.12*g));o.scale=(sz*(.35+1.9*g),)*3;o.rotation_euler=(cq@Quaternion((0,0,1),ph+u*.5)).to_euler();vl.default_value=a0*cl(u/.03)*(1-.45*cl(u/.6))*2.4
    return pose
HOOKS={'walls':walls}
if __name__=='__main__':
    h=HOOKS[sys.argv[1]]();render(h)
