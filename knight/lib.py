import bpy, math, os, sys, time, glob, json, numpy as np
from mathutils import Vector, Matrix
R=np.random.default_rng(7)
def fresh():
    global sc,col
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    import addon_utils; addon_utils.enable('cycles'); sc.render.engine='CYCLES'; col=sc.collection; MATS.clear(); IM.clear(); TEXN.clear()
MATS={}; IM={}; TEXN={}
def rgb(h):
    h=h.lstrip('#'); v=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v]+[1]
# ---------- materials
def mat(name,color,rough=.6,metal=0,bump=0,bscale=30,sheen=0,sss=0,trans=0,noise=.0,nscale=3,coat=0,stretch=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; p=n['Principled BSDF']
    c=rgb(color) if isinstance(color,str) else color
    p.inputs['Base Color'].default_value=c; p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    p.inputs['Sheen Weight'].default_value=sheen; p.inputs['Coat Weight'].default_value=coat
    if sss: p.inputs['Subsurface Weight'].default_value=sss; p.inputs['Subsurface Radius'].default_value=(.3,.12,.06); p.inputs['Subsurface Scale'].default_value=.12
    tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); l.new(tc.outputs['Object'],mp.inputs[0])
    if stretch: mp.inputs['Scale'].default_value=stretch
    if noise:
        t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=nscale; t.inputs['Detail'].default_value=6; l.new(mp.outputs[0],t.inputs['Vector'])
        r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.72
        r.color_ramp.elements[0].color=[v*(1-noise) for v in c[:3]]+[1]; r.color_ramp.elements[1].color=[min(1,v*(1+noise)) for v in c[:3]]+[1]
        l.new(t.outputs[0],r.inputs[0]); l.new(r.outputs[0],p.inputs['Base Color'])
    if bump:
        t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=bscale; t.inputs['Detail'].default_value=5; l.new(mp.outputs[0],t.inputs['Vector'])
        b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.05; l.new(t.outputs[0],b.inputs['Height']); l.new(b.outputs[0],p.inputs['Normal'])
    return m
# ---------- geometry
def obj(name,v,f,m,smooth=True,parent=None,loc=None,link=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v],[],[tuple(int(i) for i in x) for x in f]); me.update()
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    for mm in (m if isinstance(m,list) else [m]): me.materials.append(mm)
    o=bpy.data.objects.new(name,me)
    if link: col.objects.link(o)
    if parent: o.parent=parent
    if loc is not None: o.location=loc
    return o
def box(name,size,m,parent=None,loc=(0,0,0),rot=(0,0,0),bev=.09,taper=1,seg=4):
    x,y,z=[s/2 for s in size]; v=[(sx*x*(taper if sz<0 else 1),sy*y*(taper if sz<0 else 1),sz*z) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=obj(name,v,f,m,parent=parent,loc=loc); o.rotation_euler=[math.radians(a) for a in rot]
    b=o.modifiers.new('b','BEVEL'); b.width=min(bev,min(size)*.48); b.segments=seg; b.limit_method='NONE'
    w=o.modifiers.new('w','WEIGHTED_NORMAL'); return o
def empty(name,parent=None,loc=(0,0,0),rot=(0,0,0)):
    o=bpy.data.objects.new(name,None); col.objects.link(o); o.parent=parent; o.location=loc; o.rotation_euler=[math.radians(a) for a in rot]; return o
def sell(d,ax,n=4.2):
    d=np.asarray(d,float); return d/ (np.sum(np.abs(d/np.array(ax))**n,-1,keepdims=True)**(1/n))
def head(ax,skin,parent):
    N,M=72,48; v=[];f=[]
    for j in range(M+1):
        for i in range(N): th=math.pi*j/M; ph=2*math.pi*i/N; v.append((math.sin(th)*math.cos(ph),math.sin(th)*math.sin(ph),math.cos(th)))
    v=sell(v,ax)
    for j in range(M):
        for i in range(N): f.append((j*N+i,(j+1)*N+i,(j+1)*N+(i+1)%N,j*N+(i+1)%N))
    m=mat('face',skin,rough=.55); n=m.node_tree.nodes; l=m.node_tree.links; p=n['Principled BSDF']; im=n.new('ShaderNodeTexImage'); im.extension='CLIP'; mx=n.new('ShaderNodeMixRGB'); mx.inputs[1].default_value=rgb(skin); l.new(im.outputs[0],mx.inputs[2]); l.new(im.outputs[1],mx.inputs[0]); l.new(mx.outputs[0],p.inputs['Base Color'])
    o=obj('head',v,f,m,parent=parent); uv=o.data.uv_layers.new(name='u')
    for lp in o.data.loops: q=v[lp.vertex_index]; uv.data[lp.index].uv=(q[0]/(2*ax[0]*.98)+.5,q[2]/(2*ax[2]*.98)+.5) if q[1]<-ax[1]*.35 else (-3,-3)
    return im
def lock(V,F,path,nrm,wid,thk,ring=8):
    path=np.array(path);k=len(path);b=len(V)
    for i in range(k):
        t=path[min(i+1,k-1)]-path[max(i-1,0)]; t=t/np.linalg.norm(t); nn=nrm[i]-t*np.dot(nrm[i],t); nn/=np.linalg.norm(nn)+1e-9; s=np.cross(t,nn); u=i/(k-1)
        w=wid*(min(1,.45+u*1.6))*(1-u**3.2)+.004; h=thk*(1-u**3)+.003
        for r in range(ring):
            a=2*math.pi*r/ring; V.append(path[i]+s*math.cos(a)*w+nn*(math.sin(a)*h - .35*w*math.cos(a)**2))
    for i in range(k-1):
        for r in range(ring): F.append((b+i*ring+r,b+i*ring+(r+1)%ring,b+(i+1)*ring+(r+1)%ring,b+(i+1)*ring+r))
def cap(name,ax,endf,m,parent):
    v=[];f=[];N,M=72,18
    for j in range(M+1):
        for i in range(N):
            ph=2*math.pi*i/N; th=endf(ph)*j/M+.001; v.append((math.sin(th)*math.cos(ph),math.sin(th)*math.sin(ph),math.cos(th)))
    v=sell(v,ax)
    for j in range(M):
        for i in range(N): f.append((j*N+i,(j+1)*N+i,(j+1)*N+(i+1)%N,j*N+(i+1)%N))
    return obj(name,v,f,m,parent=parent)
def angd(a,b): return abs((a-b+math.pi)%(2*math.pi)-math.pi)
FR=-math.pi/2
