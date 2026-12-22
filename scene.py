import bpy, math, sys, random
from mathutils import Vector
R=math.radians
import os
D=os.path.dirname(os.path.abspath(__file__))+'/'
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
M={};MOV={}
def mat(name,col='#888888',metal=0,rough=.4,emit=None,es=0,trans=0,coat=0,bump=0,bscale=60,ior=1.45):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(col);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough
    b.inputs['Transmission Weight'].default_value=trans;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.03;b.inputs['IOR'].default_value=ior
    if emit: b.inputs['Emission Color'].default_value=lin(emit);b.inputs['Emission Strength'].default_value=es
    if bump:
        n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=bscale;n.inputs['Detail'].default_value=8
        u=nt.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.01
        nt.links.new(n.outputs['Fac'] if 'Fac' in n.outputs else n.outputs[0],u.inputs['Height']);nt.links.new(u.outputs['Normal'],b.inputs['Normal'])
    return m
def link(o,m=None,parent=None):
    bpy.context.scene.collection.objects.link(o)
    if m:o.data.materials.append(m)
    if parent:o.parent=parent
    return o
def mesh(name,v,f,m,parent=None,smooth=False):
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
    if smooth:
        for p in me.polygons:p.use_smooth=True
    return link(bpy.data.objects.new(name,me),m,parent)
def box(c,s,m,bev=0,parent=None,rot=(0,0,0)):
    x,y,z=[a/2 for a in s]
    v=[(i*x,j*y,k*z) for i in(-1,1) for j in(-1,1) for k in(-1,1)]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=mesh('box',v,f,m,parent);o.location=c;o.rotation_euler=rot
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=4
        for p in o.data.polygons:p.use_smooth=True
    return o
def lathe(prof,m,parent=None,loc=(0,0,0),rot=(0,0,0),n=64):
    v=[];f=[]
    for r,z in prof:
        for i in range(n):
            a=2*math.pi*i/n;v.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(n):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    o=mesh('lathe',v,f,m,parent,True);o.location=loc;o.rotation_euler=rot
    return o
def cyl(r,h,m,parent=None,loc=(0,0,0),rot=(0,0,0),e=.004,n=64):
    e=min(e,r*.4,h*.4)
    return lathe([(0,0),(r-e,0),(r-e*.3,e*.3),(r,e),(r,h-e),(r-e*.3,h-e*.3),(r-e,h),(0,h)],m,parent,loc,rot,n)
def tube(pts,r,m,parent=None,cyc=False,loc=(0,0,0),rot=(0,0,0)):
    c=bpy.data.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=6;c.use_fill_caps=True
    s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts):p.co=(*q,1)
    s.use_cyclic_u=cyc;s.use_smooth=True
    o=link(bpy.data.objects.new('t',c),m,parent);o.location=loc;o.rotation_euler=rot
    return o
def ring(R0,r,m,parent=None,loc=(0,0,0),rot=(0,0,0),n=72):
    return tube([(R0*math.cos(2*math.pi*i/n),R0*math.sin(2*math.pi*i/n),0) for i in range(n)],r,m,parent,True,loc,rot)
def path(pts,rad,steps=10):  # polyline with rounded corners
    out=[Vector(pts[0])]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        a,b,c=map(Vector,(a,b,c));p=b+(a-b).normalized()*rad;q=b+(c-b).normalized()*rad
        out+=[p.lerp(b,t).lerp(b.lerp(q,t),t) for t in [i/steps for i in range(steps+1)]]
    return [tuple(v) for v in out+[Vector(pts[-1])]]
def empty(loc=(0,0,0),rot=(0,0,0),s=1):
    o=bpy.data.objects.new('e',None);link(o);o.location=loc;o.rotation_euler=rot;o.scale=(s,)*3;return o
def rrect(w,h,r,n=12):
    p=[]
    for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1):
            a=R(a0+90*i/n);p.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return p
def slab(w,h,r,d,m,parent=None,loc=(0,0,0),bev=.006): # upright rounded slab, front at y=-d/2
    p=rrect(w,h,r);n=len(p)
    v=[(x,-d/2,z) for x,z in p]+[(x,d/2,z) for x,z in p]
    f=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    o=mesh('slab',v,f,m,parent);o.location=loc
    b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=4;b.limit_method='ANGLE'
    for q in o.data.polygons:q.use_smooth=True
    return o
def screen(w,h,r,img,parent=None,loc=(0,0,0),es=1.0):
    p=rrect(w,h,r);o=mesh('scr',[(x,0,z) for x,z in p],[tuple(range(len(p)))],None,parent);o.location=loc
    uv=o.data.uv_layers.new(name='uv')
    for l in o.data.loops:
        x,_,z=o.data.vertices[l.vertex_index].co;uv.data[l.index].uv=(x/w+.5,z/h+.5)
    m=mat('scr','#000000',rough=.12);nt=m.node_tree;t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(img);t.interpolation='Cubic'
    b=nt.nodes['Principled BSDF'];nt.links.new(t.outputs['Color'],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=es
    b.inputs['Specular IOR Level'].default_value=0
    o.data.materials.append(m);return o
def area(loc,to,size,col,e,sy=None):
    l=bpy.data.lights.new('a','AREA');l.energy=e;l.color=lin(col)[:3];l.size=size
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=bpy.data.objects.new('a',l);link(o);o.location=loc
    o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;return o

# ---------- props (about .42 tall, stand on z=0) ----------
def mats():
    M.update(steel=mat('steel','#B9BDC9',1,.22),dark=mat('dark','#14151d',.6,.35),copper=mat('copper','#D9825B',1,.2),brass=mat('brass','#D8A657',1,.22),
      red=mat('red','#D5342A',0,.3,coat=.6),white=mat('white','#F2F0EA',0,.45),blade=mat('blade','#6FC3FF',0,.18,coat=1),
      glass=mat('glass','#FFF6E6',0,.0,trans=1,ior=1.12),fil=mat('fil','#000000',emit='#FFB04A',es=9),coil=mat('coil','#200500',emit='#FF3D0A',es=3.2),
      black=mat('black','#0A0B10',0,.25,coat=.8),water=mat('water','#BFF5EA',0,0,trans=1,ior=1.33))
def fan(e):
    cyl(.1,.018,M['steel'],e);cyl(.011,.2,M['steel'],e,(0,.03,.015))
    h=empty((0,.03,.27),(R(84),0,0));h.parent=e           # local +z -> toward camera
    cyl(.045,.075,M['dark'],h,(0,0,-.075),e=.015)
    for z,k in((.045,1),(-.02,1)):
        for r in (.035,.06,.085,.11,.135,.158):
            ring(r,.0016,M['steel'],h,(0,0,z-.25*r*r*(4 if z>0 else -4)))
        for i in range(24):
            a=2*math.pi*i/24
            tube([(r*math.cos(a),r*math.sin(a),z-.25*r*r*(4 if z>0 else -4)) for r in (.03,.06,.09,.12,.145,.158)],.0011,M['steel'],h)
    ring(.16,.0065,M['steel'],h,(0,0,.012));cyl(.032,.006,M['steel'],h,(0,0,.045))
    sp=empty();sp.parent=h;e['spin']=1;MOV['fan']=sp
    for i in range(4):
        n=14;v=[];f=[]
        for a in range(n+1):
            t=a/n;r=.022+.12*t;w=.62*math.sin(math.pi*min(1,.18+.72*t))**.6
            for b in range(9):
                s=b/8-.5;ang=s*w*1.5+.35*t;v.append((r*math.cos(ang),r*math.sin(ang),.012+s*.045*(1-.35*t)))
        for a in range(n):
            for b in range(8):f.append((a*9+b,a*9+b+1,(a+1)*9+b+1,(a+1)*9+b))
        o=mesh('bl',v,f,M['blade'],sp,True);o.rotation_euler=(0,0,i*math.pi/2+.3);s=o.modifiers.new('s','SOLIDIFY');s.thickness=.003
def pipe(e):
    cu=M['copper'];cyl(.085,.016,M['steel'],e);cyl(.034,.022,cu,e,(-.05,0,.012))
    tube(path([(-.05,0,.02),(-.05,0,.33),(.085,0,.33),(.085,0,.215)],.045),.0195,cu,e)
    for z in(.09,.235):cyl(.026,.034,cu,e,(-.05,0,z))
    for x in(-.012,.02):cyl(.026,.026,cu,e,(x,0,.33),(0,R(90),0))
    cyl(.027,.034,M['brass'],e,(.085,0,.2));cyl(.02,.02,M['brass'],e,(.085,0,.185))
    cyl(.03,.06,M['brass'],e,(-.05,0,.135),e=.012);cyl(.009,.07,M['steel'],e,(-.05,-.02,.165),(R(90),0,0))
    w=empty((-.05,-.092,.165),(R(90),0,0));w.parent=e
    ring(.047,.0085,M['red'],w);cyl(.014,.014,M['red'],w,(0,0,-.007))
    for i in range(5):
        a=2*math.pi*i/5+.3;tube([(0,0,0),(.047*math.cos(a),.047*math.sin(a),0)],.0052,M['red'],w)
    cyl(.012,.03,M['brass'],e,(.012,0,.345));cyl(.036,.022,M['steel'],e,(.012,.011,.4),(R(90),0,0));cyl(.031,.003,M['white'],e,(.012,-.0105,.4),(R(90),0,0))
    tube([(.012,-.015,.4),(.03,-.015,.417)],.0018,M['red'],e)
    lathe([(0,.0),(.007,.002),(.0105,.009),(.009,.018),(.004,.03),(0,.038)],M['water'],e,(.085,0,.13));MOV['drop']=e.children[-1]
def smooth(P,k=8):
    o=[];Q=[P[0]]+P+[P[-1]]
    for a,b,c,d in zip(Q,Q[1:],Q[2:],Q[3:]):
        for i in range(k):
            t=i/k;o.append(tuple(max(0,.5*((2*q)+(-p+r)*t+(2*p-5*q+4*r-w)*t*t+(-p+3*q-3*r+w)*t**3)) for p,q,r,w in zip(a,b,c,d)))
    return o+[P[-1]]
def bulb(e):
    cyl(.075,.05,M['black'],e,e=.01);cyl(.034,.02,M['brass'],e,(0,0,.05));
    lathe([(0,.07)]+[(.03+.0022*math.sin(i*1.57),.07+i*.0032) for i in range(17)]+[(.024,.126),(0,.128)],M['brass'],e)
    P=[(.024,.122),(.027,.14),(.04,.17),(.062,.21),(.078,.25),(.084,.285),(.079,.325),(.062,.36),(.036,.383),(.012,.392),(0,.393)]
    P=smooth(P)
    lathe(P,M['glass'],e);lathe([(max(0,r-.0016),z-.0012) for r,z in P][::-1],M['glass'],e)
    cyl(.007,.09,M['glass'],e,(0,0,.128))
    pts=[]
    for i in range(121):
        t=i/120;a=2*math.pi*t*1.0;u=(i%20)/20;z=.2+.13*(1-abs(2*u-1));pts.append((.036*math.cos(a),.036*math.sin(a),z))
    tube(pts,.0016,M['fil'],e)
    l=bpy.data.lights.new('p','POINT');l.energy=5;l.color=lin('#FFB45A')[:3];l.shadow_soft_size=.04;o=link(bpy.data.objects.new('p',l),None,e);MOV['bulb']=l;o.location=(0,0,.27);o.visible_camera=False;o.visible_transmission=False;o.visible_glossy=False
def heater(e):
    for x in(-.12,.12):box((x,0,.19),(.022,.1,.36),M['dark'],.008,e)
    box((0,0,.375),(.27,.11,.022),M['steel'],.008,e);box((0,0,.02),(.27,.11,.022),M['steel'],.008,e)
    n=16;v=[];f=[]
    for i in range(n+1):
        a=R(-70+140*i/n);v+=[(-.11,.05*math.cos(a)-.005,.195+.15*math.sin(a)),(.11,.05*math.cos(a)-.005,.195+.15*math.sin(a))]
    for i in range(n):f.append((2*i,2*i+1,2*i+3,2*i+2))
    mesh('ref',v,f,M['brass'],e,True)
    for z in(.085,.14,.195,.25,.305):
        tube([(-.108+.216*i/360,-.012+.0125*math.cos(i*.42),z+.0125*math.sin(i*.42)) for i in range(361)],.0032,M['coil'],e)
    for i in range(9):x=-.1+.025*i;tube([(x,-.045,.03),(x,-.045,.365)],.0016,M['steel'],e)
PROPS=dict(fan=fan,pipe=pipe,bulb=bulb,heater=heater)

def cycles(w,h,spp,transparent=False):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=spp;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.02
    s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=8;s.cycles.transmission_bounces=8;s.cycles.glossy_bounces=4;s.cycles.diffuse_bounces=3
    s.cycles.sample_clamp_indirect=4;s.cycles.caustics_refractive=False;s.cycles.caustics_reflective=False
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.film_transparent=transparent;s.view_settings.view_transform='Standard'
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA' if transparent else 'RGB';s.render.threads_mode='AUTO';return s
def world(col,e):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=lin(col);b.inputs[1].default_value=e
def camera(loc,to,lens,f=None,focus=None):
    c=bpy.data.cameras.new('c');c.lens=lens;c.sensor_fit='VERTICAL';c.sensor_height=36;o=bpy.data.objects.new('c',c);link(o);o.location=loc
    o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();bpy.context.scene.camera=o
    if f:c.dof.use_dof=True;c.dof.aperture_fstop=f;c.dof.focus_distance=(Vector(focus)-Vector(loc)).dot((Vector(to)-Vector(loc)).normalized())

# ---------- service props ----------
def bell(e):
    e2=empty((0,0,0));e2.parent=e;e2.scale=(1.45,)*3
    cyl(.115,.03,M['black'],e2,e=.01);cyl(.02,.05,M['steel'],e2,(0,0,.03))
    P=[(.112,.05),(.114,.056),(.109,.066),(.104,.09),(.092,.118),(.07,.143),(.04,.158),(.012,.163)]
    lathe(smooth(P),M['brass'],e2);lathe([(max(0,r-.004),z-.003) for r,z in smooth(P)][::-1],M['brass'],e2)
    cyl(.014,.022,M['steel'],e2,(0,0,.16));MOV.setdefault('btn',[]).append(cyl(.023,.014,M['steel'],e2,(0,0,.18),e=.006))
def watch(e):
    cyl(.09,.016,M['steel'],e);cyl(.009,.09,M['steel'],e,(0,.02,.01))
    h=empty((0,.03,.235),(R(84),0,0));h.parent=e
    cyl(.15,.045,M['steel'],h,(0,0,-.02),e=.014);ring(.147,.009,M['brass'],h,(0,0,.024));cyl(.139,.004,M['white'],h,(0,0,.022),e=.001)
    for i in range(60):
        a=2*math.pi*i/60;L=.022 if i%5==0 else .010
        tube([((.128-L)*math.cos(a),(.128-L)*math.sin(a),.0268),(.128*math.cos(a),.128*math.sin(a),.0268)],.0022 if i%5==0 else .0011,M['black'],h)
    hd=empty();hd.parent=h;MOV.setdefault('hand',[]).append(hd)
    a=R(90);tube([(-.03*math.cos(a),-.03*math.sin(a),.031),(.112*math.cos(a),.112*math.sin(a),.031)],.0036,M['red'],hd);cyl(.012,.008,M['red'],h,(0,0,.027))
    cyl(.016,.03,M['steel'],h,(0,.148,.002),(R(-90),0,0));cyl(.026,.026,M['brass'],h,(0,.176,.002),(R(-90),0,0),e=.006)
    for s in(-1,1):cyl(.013,.03,M['steel'],h,(s*.098,.115,.002),(R(-90),0,R(-s*40)),e=.004)
def star(e,s=1):
    cyl(.09,.016,M['black'],e);cyl(.008,.2,M['brass'],e,(0,.012,.01))
    p=[]
    for i in range(10):
        r=.165 if i%2==0 else .082;a=R(90+36*i);p.append((r*math.cos(a),r*math.sin(a)))
    n=10;d=.032
    v=[(x,-d,z) for x,z in p]+[(x,d,z) for x,z in p]+[(0,-d-.022,0),(0,d+.022,0)]
    f=[(i,(i+1)%n,20) for i in range(n)]+[((i+1)%n+n,i+n,21) for i in range(n)]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    o=mesh('star',v,f,mat('gold','#FFC23A',1,.2),e);o.location=(0,0,.245);b=o.modifiers.new('b','BEVEL');b.width=.012;b.segments=5;b.limit_method='ANGLE'
def cubes(e):
    a=mat('ca','#F2F0EA',0,.3,coat=.8);b=mat('cb','#7A4DFF',0,.22,coat=1);c=mat('cc','#15161f',0,.25,coat=1);s=.118;g=.123
    e2=empty((0,0,0),(0,0,R(24)));e2.parent=e
    for x,y,z,m in((0,0,0,c),(1,0,0,a),(0,1,0,a),(1,1,0,b),(0,0,1,b),(1,1,1,a),(0,1,1,c)):box(((x-.5)*g,(y-.5)*g,(z+.5)*g),(s,)*3,m,.011,e2)
    MOV.setdefault('cube',[]).append(box((.5*g+.012,-.5*g-.012,1.5*g+.105),(s,)*3,mat('cd','#FFB020',0,.22,coat=1),.011,e2,(R(10),R(-14),R(12))))
PROPS.update(bell=bell,watch=watch,star=star,cubes=cubes)
