"""New York, 1854: flat 2D characters in an almost-real 3D exhibition hall. python scene.py <w> <samples> <outdir> <a-b|t,t,..>"""
import bpy, bmesh, sys, math, json, random, os
from mathutils import Vector as V, Matrix, Euler
HERE=os.path.dirname(os.path.abspath(__file__)); W,SPP,OUT,WHAT=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]; os.makedirs(OUT,exist_ok=True)
CUT,CATCH,ZOOM,NEXT=.82,4.22,5.15,6.95; PX=.00175; R=random.Random(5)
cl=lambda x:max(0,min(1,x)); sg=lambda t,a,b:cl((t-a)/(b-a)); sm=lambda x:cl(x)**2*(3-2*cl(x)); mx=lambda a,b,k:a+(b-a)*k
def simT(t): return 0 if t<CUT else t-CUT if t<CUT+.2 else .2+(min(t,CATCH)-CUT-.2)*.03+max(0,min(t,CATCH+.1)-CATCH)
def jolt(t): return 0 if t<CATCH+.1 else math.exp(-(t-CATCH-.1)*7)*math.sin((t-CATCH-.1)*34)
bpy.ops.wm.read_factory_settings(use_empty=True)
def hexc(h): h=h.lstrip('#'); f=lambda c:c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4; return tuple(f(int(h[i:i+2],16)/255) for i in(0,2,4))+(1,)
# ---- materials
class N:
    def __init__(s,name): s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.b=s.t.nodes['Principled BSDF']
    def n(s,k,**p):
        x=s.t.nodes.new('ShaderNode'+k)
        for a,v in p.items():
            if hasattr(x,a): setattr(x,a,v)
        return x
    def l(s,a,b): s.t.links.new(a,b)
    def noise(s,vec,scale,detail=8,rough=.6,dist=0):
        x=s.n('TexNoise'); x.inputs['Scale'].default_value=scale; x.inputs['Detail'].default_value=detail; x.inputs['Roughness'].default_value=rough; x.inputs['Distortion'].default_value=dist; s.l(vec,x.inputs['Vector']); return x.outputs[0]
    def ramp(s,fac,stops):
        x=s.n('ValToRGB'); e=x.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for q,(p,c) in zip(e,stops): q.position=p; q.color=c if isinstance(c,tuple) else hexc(c)
        s.l(fac,x.inputs[0]); return x.outputs[0]
    def math(s,op,a,b):
        x=s.n('Math',operation=op)
        for i,v in enumerate((a,b)): x.inputs.__getitem__(i).default_value=v if isinstance(v,(int,float)) else 0; (not isinstance(v,(int,float))) and s.l(v,x.inputs[i])
        return x.outputs[0]
    def mixc(s,f,a,b,mode='MIX'):
        x=s.n('MixRGB',blend_type=mode)
        for i,v in((0,f),(1,a),(2,b)): isinstance(v,(int,float,tuple)) and setattr(x.inputs[i],'default_value',v); (not isinstance(v,(int,float,tuple))) and s.l(v,x.inputs[i])
        return x.outputs[0]
    def bump(s,h,strength=.3,dist=.01):
        x=s.n('Bump'); x.inputs['Strength'].default_value=strength; x.inputs['Distance'].default_value=dist; s.l(h,x.inputs['Height']); s.l(x.outputs[0],s.b.inputs['Normal'])
    def coord(s,scale=(1,1,1),rnd=True):
        c=s.n('TexCoord'); m=s.n('Mapping'); m.inputs['Scale'].default_value=scale; s.l(c.outputs['Object'],m.inputs[0])
        if rnd: o=s.n('ObjectInfo'); k=s.n('CombineXYZ'); r=s.math('MULTIPLY',o.outputs['Random'],37.); s.l(r,k.inputs[0]); s.l(r,k.inputs[1]); s.l(r,k.inputs[2]); s.l(k.outputs[0],m.inputs['Location'])
        return m.outputs[0]
def wood(name,dark,mid,light,rough=.55,wear=.5): # the grain runs along each piece's own X
    m=N(name); big=m.coord((.35,4.5,4.5)); fine=m.coord((2.2,60,60)); a=m.noise(big,2.2,10,.62,1.4); c=m.ramp(a,[(.28,dark),(.5,mid),(.72,light)]); f=m.noise(fine,3,6,.7,.2); c=m.mixc(.55,c,m.ramp(f,[(.3,'#5a4632'),(.62,'#ffffff')]),'MULTIPLY')
    o=m.n('ObjectInfo'); hs=m.n('HueSaturation'); m.l(m.math('ADD',m.math('MULTIPLY',o.outputs['Random'],.5),.75),hs.inputs['Value']); m.l(c,hs.inputs['Color']); d=m.noise(m.coord((1,1,1)),1.7,8,.7); c=m.mixc(m.math('MULTIPLY',m.ramp(d,[(.45,(0,0,0,1)),(.7,(1,1,1,1))]),wear*.6),hs.outputs[0],hexc('#3a2a1c')); m.l(c,m.b.inputs['Base Color'])
    m.l(m.ramp(f,[(.2,(rough+.25,)*3+(1,)),(.8,(rough-.1,)*3+(1,))]),m.b.inputs['Roughness']); m.bump(m.math('ADD',m.math('MULTIPLY',f,.6),m.math('MULTIPLY',a,.6)),.55,.006); return m.m
def metal(name,col,rough=.4,met=1.,rust=0.,bump=.12):
    m=N(name); v=m.coord(); a=m.noise(v,9,10,.65); c=m.mixc(m.ramp(a,[(.35,(0,0,0,1)),(.75,(1,1,1,1))]),hexc(col),tuple(x*.55 for x in hexc(col)[:3])+(1,))
    if rust: r=m.ramp(m.noise(v,4,12,.7),[(.62-rust*.2,(0,0,0,1)),(.72-rust*.2,(1,1,1,1))]); c=m.mixc(r,c,hexc('#7a3d1e')); m.l(m.math('SUBTRACT',met,m.math('MULTIPLY',r,met)),m.b.inputs['Metallic'])
    else: m.b.inputs['Metallic'].default_value=met
    m.l(c,m.b.inputs['Base Color']); m.l(m.ramp(a,[(.2,(max(.05,rough-.12),)*3+(1,)),(.8,(rough+.18,)*3+(1,))]),m.b.inputs['Roughness']); m.bump(m.noise(v,55,5,.7),bump,.004); return m.m
def cloth(name,col):
    m=N(name); v=m.coord(); w=m.noise(v,140,3,.7); m.l(m.mixc(.35,hexc(col),m.ramp(w,[(.3,'#777777'),(.7,'#ffffff')]),'MULTIPLY'),m.b.inputs['Base Color']); m.b.inputs['Roughness'].default_value=.92; m.bump(w,.3,.004); return m.m
OAK=wood('oak','#4a2c17','#8a5a31','#b98350'); PINE=wood('pine','#7a5230','#b98a56','#dcb582',.5,.35); OLD=wood('old','#2f1f14','#5b3d25','#86603c',.62,.8); HAND=wood('handle','#6b4526','#a87443','#c99a63',.4,.2)
IRON=metal('iron','#3c4146',.42,.9,.25,.25); STEEL=metal('steel','#c9ced2',.2,1.,.0,.06); GREEN=metal('green','#1f5f58',.38,.0,.12,.12); REDI=metal('pawl','#b8321f',.35,.0,.1,.1); BRASS=metal('brass','#c08a35',.28,1.,0,.08); CREAM=metal('cream','#e8dcc0',.5,0,.05,.1); ZINC=metal('zinc','#aab2b6',.34,1.,.12,.2)
def ropemat():
    m=N('rope'); v=m.coord((1,1,1)); f=m.noise(v,130,6,.75); m.l(m.ramp(f,[(.25,'#6d4f2c'),(.5,'#b8935c'),(.8,'#e2c795')]),m.b.inputs['Base Color']); m.b.inputs['Roughness'].default_value=.9; m.bump(f,.7,.004); return m.m
ROPE=ropemat(); FIB=N('fib'); FIB.b.inputs['Base Color'].default_value=hexc('#e6cf9e'); FIB.b.inputs['Roughness'].default_value=.8; FIB=FIB.m
SPARK=N('spark'); SPARK.b.inputs['Emission Color'].default_value=hexc('#ff9a2e'); SPARK.b.inputs['Emission Strength'].default_value=25; SPARK=SPARK.m
def floormat():
    m=N('floor'); c=m.n('TexCoord'); mp=m.n('Mapping'); mp.inputs['Rotation'].default_value=(0,0,math.pi/2); m.l(c.outputs['Object'],mp.inputs[0]); b=m.n('TexBrick'); b.inputs['Scale'].default_value=1; b.inputs['Brick Width'].default_value=3.2; b.inputs['Row Height'].default_value=.19; b.inputs['Mortar Size'].default_value=.004; b.inputs['Color1'].default_value=hexc('#9a6c40'); b.inputs['Color2'].default_value=hexc('#c39460'); b.inputs['Mortar'].default_value=hexc('#1f130a'); m.l(mp.outputs[0],b.inputs['Vector'])
    g=m.n('Mapping'); g.inputs['Scale'].default_value=(22,.7,1); m.l(c.outputs['Object'],g.inputs[0]); n=m.noise(g.outputs[0],1.4,10,.65,1.); k=m.mixc(.7,b.outputs[0],m.ramp(n,[(.3,'#6b4c30'),(.65,'#ffffff')]),'MULTIPLY'); m.l(k,m.b.inputs['Base Color']); m.l(m.ramp(n,[(.2,(.5,.5,.5,1)),(.8,(.22,.22,.22,1))]),m.b.inputs['Roughness']); m.bump(m.math('ADD',m.math('MULTIPLY',n,.25),m.math('MULTIPLY',b.outputs[1],-1.)),.5,.006); return m.m
# ---- shapes
def obj(name,me,mat,col=None):
    o=bpy.data.objects.new(name,me); (col or COL).objects.link(o); mat and o.data.materials.append(mat); return o
def box(size,mat,loc=(0,0,0),rot=(0,0,0),bev=.012,parent=None):
    me=bpy.data.meshes.new('b'); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=size,verts=bm.verts)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,min(size)*.3),segments=2,affect='EDGES',profile=.6)
    bm.to_mesh(me); bm.free(); o=obj('box',me,mat); o.location=loc; o.rotation_euler=rot; o.parent=parent; [setattr(p,'use_smooth',False) for p in me.polygons]; return o
def beam(a,b,w,h,mat,bev=.012,parent=None): # grain follows the length
    a,b=V(a),V(b); d=b-a; o=box((d.length,w,h),mat,(a+b)/2,bev=bev,parent=parent); o.rotation_euler=d.to_track_quat('X','Z').to_euler(); return o
def lathe(prof,mat,loc=(0,0,0),rot=(0,0,0),seg=48,parent=None):
    me=bpy.data.meshes.new('l'); n=len(prof); vs=[(r*math.cos(2*math.pi*j/seg),r*math.sin(2*math.pi*j/seg),z) for j in range(seg) for r,z in prof]; fs=[(j*n+i,((j+1)%seg)*n+i,((j+1)%seg)*n+i+1,j*n+i+1) for j in range(seg) for i in range(n-1)]; me.from_pydata(vs,[],fs); me.update(); [setattr(p,'use_smooth',True) for p in me.polygons]; o=obj('lathe',me,mat); o.location=loc; o.rotation_euler=rot; o.parent=parent; m=o.modifiers.new('e','EDGE_SPLIT'); m.split_angle=math.radians(38); return o
def curve(pts_list,r,mat,res=4,smooth=False,parent=None,name='c'):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=res; cu.use_fill_caps=True
    for pts in pts_list:
        s=cu.splines.new('POLY'); s.points.add(len(pts)-1)
        for q,p in zip(s.points,pts): q.co=(*p,1)
        s.use_smooth=True
    o=bpy.data.objects.new(name,cu); COL.objects.link(o); cu.materials.append(mat); o.parent=parent; return o
rod=lambda a,b,r,mat,parent=None: curve([[a,b]],r,mat,parent=parent)
def catmull(P,n=120):
    P=[V(p) for p in P]; P=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; out=[]; S=len(P)-3
    for i in range(n+1):
        u=i/n*S; k=min(S-1,int(u)); u-=k; a,b,c,d=P[k:k+4]; out.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return out
def strands(P,r=.026,off=.028,twist=9.,fray=0): # a laid rope: three strands twisted together, with loose hairs
    L=[0]
    for a,b in zip(P,P[1:]): L.append(L[-1]+(b-a).length)
    out=[[],[],[]]; hairs=[]; up=V((0,1,.01)); rr=random.Random(3)
    for i,p in enumerate(P):
        t=(P[min(len(P)-1,i+1)]-P[max(0,i-1)]).normalized(); u=t.cross(up).normalized(); w=t.cross(u); e=1 if not fray else 1+2.6*max(0,(L[i]-(L[-1]-.28))/.28)**2
        for k in range(3): q=L[i]*twist+k*2.094; out[k].append(p+(u*math.cos(q)+w*math.sin(q))*off*e)
        if i%2==0:
            for _ in range(3): q=rr.random()*6.28; d=(u*math.cos(q)+w*math.sin(q)); hairs.append([p+d*off*1.7,p+d*(off*1.7+.02)+t*rr.uniform(-.03,.03),p+d*(off*1.7+.03)+t*rr.uniform(-.06,.06)])
    return out,hairs
class Rope:
    def __init__(s): s.o=[]
    def set(s,P,fray=0,n=130,k=1.):
        for o in s.o: d=o.data; bpy.data.objects.remove(o); bpy.data.curves.remove(d)
        a,h=strands(catmull(P,n),.026*k,.028*k,9/k,fray); s.o=[curve(a,.026*k,ROPE,5,name='rope'),curve(h,.0011*k,FIB,0,name='hair')]
def cut_mat(png):
    m=N('s_'+png); t=m.t; i=m.n('TexImage'); i.image=bpy.data.images.load(f'{HERE}/spr/{png}.png'); i.extension='CLIP'; d=m.n('BsdfDiffuse'); e=m.n('Emission'); e.inputs[1].default_value=.42; a=m.n('AddShader'); tr=m.n('BsdfTransparent'); x=m.n('MixShader'); dk=m.mixc(1.,i.outputs[0],(.72,.72,.72,1),'MULTIPLY')
    m.l(dk,d.inputs[0]); m.l(i.outputs[0],e.inputs[0]); m.l(d.outputs[0],a.inputs[0]); m.l(e.outputs[0],a.inputs[1]); m.l(i.outputs[1],x.inputs[0]); m.l(tr.outputs[0],x.inputs[1]); m.l(a.outputs[0],x.inputs[2]); m.l(x.outputs[0],t.nodes['Material Output'].inputs[0]); return m.m
class Cut: # a paper-flat character; .show(name) swaps the drawing
    def __init__(s,names,w,h,scale=1.,parent=None):
        me=bpy.data.meshes.new('cut'); W2,H2=w*PX*scale/2,h*PX*scale; f=60*PX*scale; me.from_pydata([(-W2,0,-f),(W2,0,-f),(W2,0,H2-f),(-W2,0,H2-f)],[],[(0,1,2,3)]); uv=me.uv_layers.new(); [setattr(uv.data[i],'uv',q) for i,q in enumerate([(0,0),(1,0),(1,1),(0,1)])]
        s.m={n:MATS.setdefault(n,None) or MATS.__setitem__(n,cut_mat(n)) or MATS[n] for n in names}; s.o=obj('cut',me,s.m[names[0]]); s.o.parent=parent; s.n=names
    def show(s,n): s.o.data.materials[0]=s.m[n]
MATS={}
sc=bpy.context.scene
# ================= the hall
HALLC=bpy.data.collections.new('hall'); sc.collection.children.link(HALLC); BUCK=bpy.data.collections.new('bucket'); sc.collection.children.link(BUCK); COL=HALLC
fl=box((60,90,.1),floormat(),(0,25,-.05),bev=0)
def column(x,y,h=9.):
    lathe([(.42,0),(.42,.12),(.36,.16),(.36,.32),(.24,.42),(.2,.6),(.17,h-.9),(.19,h-.8),(.27,h-.7),(.22,h-.6),(.3,h-.25),(.42,h-.1),(.42,h)],CREAM,(x,y,0),seg=28)
    for z in(.36,h-.68): lathe([(.0,0),(.31,0),(.33,.03),(.31,.06),(0,.06)],BRASS,(x,y,z),seg=28)
HW=7.6; SP=9.
for y in range(6,47,5):
    for s in(-1,1): column(s*HW,y); 
    arc=lambda r:[(math.cos(math.pi*k/40)*r,y,SP+math.sin(math.pi*k/40)*r) for k in range(41)]
    curve([arc(HW)],.11,GREEN); curve([arc(HW+.75)],.08,GREEN); curve([[arc(HW)[k],arc(HW+.75)[min(40,k+1)],arc(HW)[min(40,k+2)]] for k in range(0,39,2)],.035,GREEN,2)
for k in range(1,16): a=math.pi*k/16; curve([[(math.cos(a)*(HW+.75),2,SP+math.sin(a)*(HW+.75)),(math.cos(a)*(HW+.75),46,SP+math.sin(a)*(HW+.75))]],.04,GREEN,2)
for s in(-1,1): # galleries down both sides
    box((3.4,42,.28),OLD,(s*(HW+1.5),26,5.4)); box((.14,42,.42),GREEN,(s*(HW-.2),26,5.4)); curve([[(s*(HW-.2),5,6.62),(s*(HW-.2),47,6.62)]],.045,BRASS); curve([[(s*(HW-.2),5+i*.3,5.6),(s*(HW-.2),5+i*.3,6.6)] for i in range(140)],.014,GREEN,1)
    curve([[(s*(HW+3.2),5+i*1.6,0),(s*(HW+3.2),5+i*1.6,14)] for i in range(27)],.05,GREEN,1); curve([[(s*(HW+3.2),4,z),(s*(HW+3.2),47,z)] for z in range(1,14)],.04,GREEN,1)
YE=46; curve([[(x*.95,YE,0),(x*.95,YE,SP+math.sqrt(max(0,(HW+.7)**2-(x*.95)**2)))] for x in range(-8,9)],.05,GREEN,1); curve([[(-math.sqrt((HW+.7)**2-max(0,z-SP)**2),YE,z),(math.sqrt((HW+.7)**2-max(0,z-SP)**2),YE,z)] for z in range(1,17)],.045,GREEN,1)
BC=[cloth('red','#b3271e'),cloth('ivory','#eadfc6'),cloth('blue','#234a80')]
def banner(x,y,z,w,h,m,seed):
    me=bpy.data.meshes.new('ban'); nx,nz=14,18; vs=[]; 
    for j in range(nz+1):
        for i in range(nx+1): u,v=i/nx,j/nz; zz=-v*h*(1+(.0 if v<1 else -.16*(1-abs(u-.5)*2))); vs.append(((u-.5)*w,.07*math.sin(u*11+seed)*(.35+v)+.03*math.sin(v*7+seed*2),zz))
    me.from_pydata(vs,[],[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)]); [setattr(p,'use_smooth',True) for p in me.polygons]; o=obj('banner',me,m); o.location=(x,y,z); curve([[(x-w/2-.08,y,z+.02),(x+w/2+.08,y,z+.02)]],.025,BRASS)
for i,(x,y) in enumerate([(-5.4,11),(-3.2,16),(3.4,16),(5.4,11),(-1.2,21),(1.3,21),(-5.6,21),(5.6,21)]): banner(x,y,12.6-(i%3)*.4,1.25,2.6,BC[i%3],i)
# ================= the hoist
PXX=1.78
for s in(-1,1):
    beam((s*PXX,.6,0),(s*PXX,.6,12.2),.34,.34,OAK,.02); box((.05,.2,11.8),IRON,(s*(PXX-.195),.6,5.95),bev=.004)
    me=bpy.data.meshes.new('rack'); vs=[];fs=[]
    for i in range(78):
        z=.3+i*.15
        for y in(.52,.68): vs+= [(0,y,z),(-s*.1,y,z+.115),(0,y,z+.13)]
        b=i*6; fs+=[(b,b+1,b+2),(b+3,b+5,b+4),(b,b+3,b+4,b+1),(b+1,b+4,b+5,b+2),(b,b+2,b+5,b+3)]
    me.from_pydata(vs,[],fs); obj('rack',me,IRON).location=(s*(PXX-.22),0,0)
    for i in range(12): lathe([(0,.03),(.03,.03),(.035,0)],IRON,(s*(PXX-.05),.42,.6+i*1.02),(math.pi/2,0,0),seg=6)
    beam((s*PXX,.6,1.6),(s*(PXX+.0),2.4,.05),.2,.2,OAK)
beam((-2.35,.6,12.35),(2.35,.6,12.35),.42,.42,OAK,.02); box((.12,.5,.5),IRON,(-PXX,.6,12.35)); box((.12,.5,.5),IRON,(PXX,.6,12.35))
PZ=11.55; pul=lathe([(.05,-.075),(.1,-.09),(.36,-.075),(.39,-.06),(.32,-.02),(.32,.02),(.39,.06),(.36,.075),(.1,.09),(.05,.075)],OLD,(.33,.3,PZ),(math.pi/2,0,0),seg=56); rod((.33,.12,PZ),(.33,.5,PZ),.045,STEEL)
for y in(.17,.43): box((.09,.02,.95),IRON,(.33,y,11.85),bev=.004)
# scaffold on the right
for i in range(5): beam((PXX-.42,-.55+i*.27,8.6),(PXX+1.75,-.55+i*.27,8.6+R.uniform(-.006,.006)),.255,.07,PINE,.008)
for y in(-.5,.5): beam((PXX+1.4,y,0),(PXX+1.4,y,8.55),.17,.17,OLD); beam((PXX+.2,y,8.47),(PXX+1.7,y,8.47),.12,.14,OLD); beam((PXX+.3,y,7.3),(PXX+1.35,y,8.4),.08,.1,OLD)
# the lift: one parent, everything on it moves together
LIFT=bpy.data.objects.new('lift',None); HALLC.objects.link(LIFT)
for i in range(8): beam((-1.42,-1.02+i*.262,-.04),(1.42,-1.02+i*.262,-.04+R.uniform(-.004,.004)),.25,.075,PINE,.008,LIFT)
for x in(-1.2,0,1.2): beam((x,-1.12,-.16),(x,.95,-.16),.13,.16,OAK,parent=LIFT)
beam((-1.45,-1.14,-.13),(1.45,-1.14,-.13),.07,.22,OAK,parent=LIFT)
for s in(-1,1):
    beam((s*1.33,.6,-.2),(s*1.33,.6,3.05),.18,.2,OAK,parent=LIFT); beam((s*1.27,.6,2.15),(s*.5,.6,2.95),.09,.11,OAK,parent=LIFT); box((.24,.03,.34),IRON,(s*1.33,.485,2.95),bev=.004,parent=LIFT)
    for z in(2.86,3.04): lathe([(0,.03),(.024,.03),(.03,0)],BRASS,(s*1.33,.47,z),(math.pi/2,0,0),seg=6,parent=LIFT)
    beam((s*1.33,.5,.1),(s*1.33,-.6,.02),.07,.07,OAK,parent=LIFT)
beam((-1.5,.6,3.13),(1.5,.6,3.13),.24,.22,OAK,.016,LIFT)
def crate(x,y,z,s,a):
    e=bpy.data.objects.new('crate',None); HALLC.objects.link(e); e.parent=LIFT; e.location=(x,y,z); e.rotation_euler=(0,0,a)
    for f in range(4):
        for i in range(4): q=box((s,.03,s/4-.008),PINE,(0,0,0),bev=.004,parent=e); an=f*math.pi/2; q.location=(math.sin(an)*s/2,-math.cos(an)*s/2,s*(i+.5)/4); q.rotation_euler=(0,0,an)
        for sx in(-1,1): q=box((s,.022,.07),OLD,bev=.004,parent=e); an=f*math.pi/2; o=s/2+.02; q.location=(math.sin(an)*o+math.cos(an)*sx*(s/2-.04),-math.cos(an)*o+math.sin(an)*sx*(s/2-.04),s/2); q.rotation_euler=(0,math.pi/2,an)
    for i in range(4): box((s,s/4-.006,.03),PINE,(0,-s/2+s*(i+.5)/4,s),bev=.004,parent=e)
crate(-.95,.12,0,.6,.12); crate(1.0,.15,0,.66,-.1)
bar=lathe([(0,0),(.2,0),(.215,.02),(.265,.3),(.215,.58),(.2,.6),(.2,.57),(0,.57)],OAK,(1.0,.15,.7),seg=40,parent=LIFT); [lathe([(r+.001,z-.022),(r+.008,z-.022),(r+.008,z+.022),(r+.001,z+.022)],IRON,(1.0,.15,.7),seg=40,parent=LIFT) for r,z in((.222,.06),(.255,.2),(.255,.4),(.222,.54))]
# the safety spring on top: bowed while the rope pulls, flat (and into the teeth) once it is cut
SPR=[]
def spring(b,y0): # b: how far the middle is pulled up
    global SPR
    for o in SPR: bpy.data.objects.remove(o)
    SPR=[]; L0=1.62; half=L0-.16*(b/.3)**2
    for k in range(4):
        h=half*(1-k*.2); pts=[(x*h,.6,3.32+b*(1-(x*h/half)**2)-k*.03) for x in[i/14-1 for i in range(29)]]; me=bpy.data.meshes.new('leaf'); vs=[];fs=[]
        for i,p in enumerate(pts):
            for dy,dz in((-.06,0),(.06,0),(.06,.024),(-.06,.024)): vs.append((p[0],p[1]+dy,p[2]+dz))
            if i: q=i*4; fs+=[(q-4+j,q-4+(j+1)%4,q+(j+1)%4,q+j) for j in range(4)]
        me.from_pydata(vs,[],fs); o=obj('leaf',me,STEEL if k==0 else IRON); o.parent=LIFT; SPR.append(o)
    for s in(-1,1): o=box((.2,.12,.075),REDI,(s*(half-.02),.6,3.33),bev=.008,parent=LIFT); SPR.append(o)
    o=box((.17,.2,.2),IRON,(0,.6,3.3+b),bev=.01,parent=LIFT); SPR.append(o)
# people
O=Cut([f'o{i}' for i in range(7)]+[f'ow{i}' for i in range(8)],1300,1500,1.12,LIFT); O.o.location=(-.05,-.3,0)
AX=Cut([f'x{i}' for i in range(7)],1300,1500); AX.o.location=(PXX,.08,8.64); AF=Cut([f'x{i}f' for i in range(7)],1300,1500); AF.o.location=(PXX,-.06,8.64)
AXE=bpy.data.objects.new('axe',None); HALLC.objects.link(AXE)
hd=catmull([(-.16,0,-.02),(.1,0,.012),(.6,0,-.008),(1.15,0,.0),(1.48,0,.0)],40); curve([[tuple(p) for p in hd]],.019,HAND,6,parent=AXE)
def axehead():
    P=[(-.055,.10),(.055,.10),(.075,-.02),(.16,-.2),(.0,-.265),(-.16,-.2),(-.075,-.02)]; T=[.03,.03,.022,.003,.002,.003,.022]; bm=bmesh.new(); a=[bm.verts.new((x,-t,z)) for(x,z),t in zip(P,T)]; b=[bm.verts.new((x,t,z)) for(x,z),t in zip(P,T)]; bm.faces.new(a); bm.faces.new(b[::-1]); n=len(P)
    for i in range(n): bm.faces.new((a[i],b[i],b[(i+1)%n],a[(i+1)%n]))
    me=bpy.data.meshes.new('head'); bm.normal_update(); bm.to_mesh(me); bm.free(); o=obj('head',me,STEEL); o.parent=AXE; o.location=(1.42,0,0); m=o.modifiers.new('b','BEVEL'); m.width=.006; m.segments=2; return o
HEAD=axehead(); AXK=json.load(open(f'{HERE}/axe.json'))
CR=[]; WHO=[q for k in range(4) for q in R.sample(range(9),9)]
for r in range(4):
    for i in range(9):
        q=WHO[r*9+i]; c=Cut([f'f{q}_{m}' for m in range(4)],760,1200,1.0+R.random()*.14); x=-6.4+i*1.6+(r%2)*.8+R.uniform(-.2,.2); y=2.6+r*1.6+R.uniform(-.25,.25); c.o.location=(x,y,0); CR.append((c,q,R.random(),x,y))
R1,R2=Rope(),Rope(); FV=[(V((R.uniform(-1,1),R.uniform(-1.2,.6),R.uniform(-.5,1.2)))*R.uniform(.8,4.5),R.uniform(0,6),R.uniform(-9,9)) for _ in range(170)]; FX=[]; DV=[V((R.uniform(-2,2),R.uniform(-2.4,.2),R.uniform(-.2,2))) for _ in range(90)]
def bits(L,r,mat):
    global FX; 
    if L: FX.append(curve(L,r,mat,1,name='bits'))
HIT=9.98
# light: warm sun through the glass roof, soft sky all round
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; wn=wd.node_tree; bg=wn.nodes['Background']; tc=wn.nodes.new('ShaderNodeTexCoord'); se=wn.nodes.new('ShaderNodeSeparateXYZ'); cr=wn.nodes.new('ShaderNodeValToRGB'); wn.links.new(tc.outputs['Generated'],se.inputs[0]); wn.links.new(se.outputs[2],cr.inputs[0]); wn.links.new(cr.outputs[0],bg.inputs[0])
e=cr.color_ramp.elements; e[0].position=0; e[0].color=hexc('#f4e6cd'); e[1].position=.75; e[1].color=hexc('#6fa6d6'); q=e.new(.25); q.color=hexc('#cfe2ee'); bg.inputs[1].default_value=.95
def sun(e,ang,col,size=1.2): l=bpy.data.lights.new('sun','SUN'); l.energy=e; l.angle=math.radians(size); l.color=hexc(col)[:3]; o=bpy.data.objects.new('sun',l); o.rotation_euler=[math.radians(a) for a in ang]; COL.objects.link(o); return o
sun(4.6,(48,8,-34),'#ffdcae')
def area(loc,to,size,e,col): l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=e; l.color=hexc(col)[:3]; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); COL.objects.link(o); return o
area((-5,-9,13),(0,0,8),6,520,'#fff1dc')
# ================= the bucket
COL=BUCK; plank=wood('barn','#3a2415','#6b4426','#94683f',.7,.7)
for i in range(16): beam((-3.4+i*.44,2.3,-3),(-3.4+i*.44,2.3+R.uniform(-.015,.015),6),.43,.06,plank,.01)
beam((-2.6,0,2.55),(2.6,0,2.55),.36,.36,OAK,.025); beam((-1.75,.4,-3),(-1.75,.4,3),.34,.34,OLD,.02); box((9,9,.1),floormat(),(0,0,-2.05),bev=0)
BP=lathe([(.05,-.075),(.1,-.09),(.33,-.08),(.36,-.06),(.29,-.02),(.29,.02),(.36,.06),(.33,.08),(.1,.09),(.05,.075)],OAK,(0,0,1.75),(math.pi/2,0,0),seg=64); [box((.05,.05,.07),IRON,(math.cos(a)*.2,-.1,math.sin(a)*.2),(0,0,0),.006,BP) for a in()]
for a in range(4): q=box((.5,.05,.016),OLD,(0,0,.088),(0,0,a*math.pi/4),.004,BP)
rod((0,-.16,1.75),(0,.16,1.75),.035,STEEL)
for y in(-.135,.135): box((.07,.022,1.0),IRON,(0,y,2.03),bev=.005); lathe([(0,.03),(.026,.03),(.032,0)],BRASS,(0,y*1.09,1.75),(math.pi/2 if y<0 else -math.pi/2,0,0),seg=6)
curve([[(0,-.135,2.5),(0,-.135,2.56),(0,.135,2.56),(0,.135,2.5)]],.02,IRON)
BK=bpy.data.objects.new('bk',None); BUCK.objects.link(BK); lathe([(0,-.44),(.3,-.44),(.31,-.42),(.3,-.4),(.4,.26),(.425,.28),(.43,.3),(.42,.32),(.395,.31),(.385,.27),(.285,-.39),(0,-.39)],ZINC,seg=72,parent=BK)
for z,r in((.1,.379),(-.24,.327)): lathe([(r-.004,z-.016),(r+.012,z-.012),(r+.012,z+.012),(r-.004,z+.016)],ZINC,seg=72,parent=BK)
curve([[(math.cos(math.pi*k/24)*.42,0,.24+math.sin(math.pi*k/24)*.5) for k in range(25)]],.014,IRON,6,parent=BK); [box((.05,.06,.1),IRON,(s*.415,0,.24),bev=.008,parent=BK) for s in(-1,1)]
def brick():
    m=N('brick'); v=m.coord(); a=m.noise(v,5,10,.7); c=m.ramp(a,[(.25,'#6e2a1c'),(.5,'#a5452f'),(.8,'#cc6d4e')]); o=m.n('ObjectInfo'); h=m.n('HueSaturation'); m.l(m.math('ADD',m.math('MULTIPLY',o.outputs['Random'],.5),.7),h.inputs['Value']); m.l(c,h.inputs['Color']); m.l(h.outputs[0],m.b.inputs['Base Color']); m.b.inputs['Roughness'].default_value=.93; m.bump(m.noise(v,34,8,.75),.8,.012); return m.m
BR=brick(); [box((.24,.115,.075),BR,(R.uniform(-.17,.17),R.uniform(-.17,.17),.16+i*.03),(R.uniform(-.35,.35),R.uniform(-.35,.35),R.uniform(0,3)),.008,BK) for i in range(9)]
sun(3.2,(46,0,-38),'#ffcf96',2.); area((-3,-4,3.2),(0,0,.6),2.5,150,'#ffe2b8'); area((3.5,-2.5,1),(0,0,.6),2,45,'#a9c8e6')
BR1=Rope()
# ================= camera and render settings
cd=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',cd); sc.collection.objects.link(CAM); sc.camera=CAM; cd.sensor_fit='VERTICAL'; cd.dof.use_dof=True
r=sc.render; r.engine='CYCLES'; r.resolution_x=W; r.resolution_y=round(W*16/9); r.image_settings.file_format='JPEG'; r.image_settings.quality=97; r.use_persistent_data=True; c=sc.cycles; c.device='CPU'; c.samples=SPP; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transparent_max_bounces=24; c.sample_clamp_indirect=4; c.caustics_reflective=c.caustics_refractive=False
for v in('Khronos PBR Neutral','AgX','Standard'):
    try: sc.view_settings.view_transform=v; break
    except Exception: pass
print('view',sc.view_settings.view_transform,flush=True)
def look(p,to,fov,focus,f): CAM.location=p; CAM.rotation_euler=(V(to)-V(p)).to_track_quat('-Z','Y').to_euler(); cd.angle=math.radians(fov); cd.dof.focus_distance=(V(focus)-V(p)).length; cd.dof.aperture_fstop=f
def frame(t):
    global FX,COL
    COL=HALLC if t<NEXT else BUCK
    for o in FX: d=o.data; bpy.data.objects.remove(o); bpy.data.curves.remove(d)
    FX=[]; hall=t<NEXT; HALLC.hide_render=not hall; BUCK.hide_render=hall; bg.inputs[1].default_value=.95 if hall else .55
    if not hall:
        u=t-NEXT; k=sm(sg(t,NEXT-.1,NEXT+.35)); z=.72-.52*u; lift=z-.72; BK.location=(-.31,0,z); BK.rotation_euler=(0,.03*math.sin(t*2.2),.2); BP.rotation_euler=(math.pi/2,lift/.31+.3,0); arc=[(math.cos(math.pi-math.pi*i/10)*.31,0,1.75+math.sin(math.pi*i/10)*.31) for i in range(11)]
        BR1.set([(-.31,0,z+.72),(-.31,0,(z+2.47)/2)]+arc+[(.32,0,1.1),(.37,-.06,.3),(.46,-.2,-.6),(.62,-.45,-1.9)],n=260,k=.72); look((mx(-.5,.95,k)-u*.05,-5.4+u*.16,mx(3.4,1.15,k)),(.05,0,mx(3.0,.78,k)),36,(-.2,-.2,.3),2.2); return {}
    s=simT(t); d=2.9*s*s; y=6.05-d+jolt(t)*.08; aft=t>=CUT; held=sm(sg(t,CATCH,CATCH+.1)); LIFT.location=(0,0,y); LIFT.rotation_euler=(0,(.03*sm(s/.3)*(1-held)-jolt(t)*.02) if aft else -.005*math.sin(t*9),0)
    pull=.3 if not aft else .3*(1-held*.92)-.02*sm(s/.2); spring(pull+jolt(t)*.03,y); tw=int(t*15)/15; k=min(6,round(sg(t,CUT-.2,CUT)**1.5*6)); AX.show(f'x{k}'); AF.show(f'x{k}f'); q=AXK[k]; AXE.location=(q[0],.01,q[1]-.05); AXE.rotation_euler=(0,-q[2],0); HEAD.rotation_euler=(0,0 if k<3 else math.pi,0) if False else (0,math.pi*0,0)
    O.show(f'o{min(6,round(sg(tw,CUT+.1,CUT+.75)*6))}'); m=0 if not aft else 1 if t<CATCH+.4 else 2
    if m==2 or CUT+1<t<CATCH: O.show(f'ow{int(t*(12 if m==2 else 5))%8}')
    ca=mx(-.16+t*.05,.55,sm(sg(t,CUT+.1,ZOOM+.6))); yaw=ca*.8
    for c,q,rn,x,yy in CR: c.show(f'f{q}_{3 if m==2 and int(t*7+rn*9)%2 else m}'); j=abs(math.sin((t+rn)*8)) if m==2 else 0; w_=(.93+.1*min(1,j*2)) if m==2 else 1+.012*math.sin(t*4+rn*9); c.o.scale=(2-w_,1,w_); c.o.rotation_euler=(-.16,0,yaw); c.o.location[2]=(.25*rn*math.sin(math.pi*cl(s/.35)) if m==1 else abs(math.sin((t+rn)*8))*.18 if m==2 else 0)
    O.o.rotation_euler=(0,0,yaw); AX.o.rotation_euler=AF.o.rotation_euler=(0,0,yaw*.25)
    b=y+3.45+pull
    if not aft: R1.set([(0,.6,b-.05),(0,.55,(b+11)/2),(.0,.34,11.1),(0,.3,PZ)]+[(.33-math.cos(math.pi*i/6)*.33,.3,PZ+math.sin(math.pi*i/6)*.33) for i in range(1,7)]+[(.67,.3,PZ-.8),(.9,1.2,9)]); 
    else:
        w=s*2.4; R1.set([(0,.6,b-.05),(.05+w*.1,.5,b+.5),(-.05-w*.35,.32,b+.95-w*.12),(-.14-w*.8,.1,b+1.2-w*.28)],1,90); R2.set([(.03+w*.32,.1,HIT+.1+w*.45),(.04+w*.36,.2,10.4+w*.2),(.02+w*.1,.28,10.85),(0,.3,11.2),(0,.3,PZ)]+[(.33-math.cos(math.pi*i/6)*.33,.3,PZ+math.sin(math.pi*i/6)*.33) for i in range(1,7)]+[(.67,.3,PZ-.8),(.9,1.2,9)],0,190)
        w2=max(0,t-CATCH); s2=s+w2*.25; F=[]
        for v,a,q in FV: p=V((0,.2,HIT))+V((v.x*s2*1.3,v.y*s2*1.3,v.z*s*1.3-2*s*s-4.9*w2*w2)); dr=Euler((a+q*s2,a*2,q*s2)).to_matrix()@V((.045+.02*math.sin(a*5),0,0)); F.append([p-dr,p+V((0,0,.012*math.sin(a))),p+dr])
        bits(F,.0032,FIB)
        if CATCH+.08<t<CATCH+1.1: u=t-CATCH-.08; bits([[V((sd*(1.55-abs(v.x)*(u+j*.02)*.8),.55+v.y*(u+j*.02),y+3.35+v.z*(u+j*.02)-2.4*(u+j*.02)**2)) for j in(0,1)] for i,v in enumerate(DV) for sd in[1 if i%2 else -1]],.0065*(1-u/1.1)+.001,SPARK)
    if hasattr(R2,'o') and not aft: pass
    zk=sm(sg(t,ZOOM,ZOOM+.7)); k=sm(sg(t,CUT+.1,ZOOM+.6)); kick=(math.exp(-(t-CUT)*7)*.1+(math.exp(-(t-CATCH-.1)*6)*.13 if t>CATCH+.1 else 0)) if aft else 0; rr=mx(12.4,9.0,sm(sg(t,0,CUT+.5))*.45+k*.55); cz=V((-1.5,.5,y+3.36)); z2=max(0,t-ZOOM-.6)
    p=V((math.sin(ca)*rr+.25,-math.cos(ca)*rr,mx(10.4,9.3,k)+math.cos(t*61)*kick)).lerp(V((-.55-z2*.1,-3.0+z2*.3,y+3.75)),zk); to=V((mx(.66,.52,k),.1,mx(8.15,8.35,k)+math.sin(t*70)*kick)).lerp(V((-1.25,.55,y+3.2)),zk); look(p,to,43,V((0,-.3,y+1.4)).lerp(cz,zk),mx(2.0,1.4,zk)); return {'q':cz}
fr=[(i,i/30) for i in range(*map(int,WHAT.split('-')))] if '-' in WHAT else [(round(float(x)*30),float(x)) for x in WHAT.split(',')]
import time
from bpy_extras.object_utils import world_to_camera_view as wcv
for i,t in fr:
    f=f'{OUT}/{i:04d}.jpg'
    if os.path.exists(f): continue
    a=time.time(); K=[]; side=lambda q: max(q,NEXT) if t>=NEXT else min(q,NEXT-1e-4)
    for q in(side(max(0,t-1/30)),side(t+1/30),t): P=frame(q); K.append({o.name:(tuple(o.location),tuple(o.rotation_euler),tuple(o.scale)) for o in sc.objects})
    for o in sc.objects:                                                          # motion blur: key every moving object one frame either side
        A,B,C=(k.get(o.name) for k in K)
        if A is None or B is None or (A==C and B==C) or math.dist(A[0],C[0])>4 or math.dist(B[0],C[0])>4: continue
        for fr_,v in((9,A),(11,B),(10,C)): o.location,o.rotation_euler,o.scale=v; [o.keyframe_insert(p,frame=fr_) for p in('location','rotation_euler','scale')]
    r.use_motion_blur=True; r.motion_blur_shutter=.55; sc.frame_set(10); bpy.context.view_layer.update(); json.dump({k:[(lambda q:[q.x,1-q.y])(wcv(sc,CAM,v))][0] for k,v in P.items()},open(f'{OUT}/{i:04d}.json','w')); r.filepath=f; bpy.ops.render.render(write_still=True); [o.animation_data_clear() for o in sc.objects if o.animation_data]; print('FRAME',i,round(time.time()-a,1),'s',flush=True)
