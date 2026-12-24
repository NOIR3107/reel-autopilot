"""The rest of the elevator reel. python scene2.py <w> <samples> <outdir> <a-b | shot:t,shot:t,...>   (tl2.json: shots with frame counts and cues)"""
import sys, os, json, math
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=open(HERE+'/scene.py').read(); H0,H1,H2=SRC.index('# ================= the hall'),SRC.index('# ================= the bucket'),SRC.index('# ================= camera and render settings'); H3=SRC.index("def look("); H4=SRC.index("def frame(t):"); ARG=sys.argv[4]
exec(SRC[:H0].replace("bpy.context.scene","bpy.context.scene"))
TL=json.load(open(HERE+'/tl2.json')) if os.path.exists(HERE+'/tl2.json') else None
if ':' in ARG: JOBS=[(x.split(':')[0],float(x.split(':')[1]),n) for n,x in enumerate(ARG.split(','))]
else:
    a,b=map(int,ARG.split('-')); JOBS=[]; f0=0
    for s in TL: JOBS+=[(s['id'],(f-f0)/30,f) for f in range(max(a,f0),min(b,f0+s['frames']))]; f0+=s['frames']
CUE={s['id']:s['cue'] for s in TL} if TL else {}
sc=bpy.context.scene; NOW=None
def brickwall(name,c1,c2,mortar,sx=.23,sy=.075):
    m=N(name); c=m.n('TexCoord'); sp=m.n('SeparateXYZ'); m.l(c.outputs['Object'],sp.inputs[0]); cb=m.n('CombineXYZ'); m.l(m.math('ADD',sp.outputs[0],sp.outputs[1]),cb.inputs[0]); m.l(sp.outputs[2],cb.inputs[1]); b=m.n('TexBrick'); b.inputs['Scale'].default_value=1; b.inputs['Brick Width'].default_value=sx; b.inputs['Row Height'].default_value=sy; b.inputs['Mortar Size'].default_value=.006; b.inputs['Mortar Smooth'].default_value=.3; b.inputs['Color1'].default_value=hexc(c1); b.inputs['Color2'].default_value=hexc(c2); b.inputs['Mortar'].default_value=hexc(mortar); m.l(cb.outputs[0],b.inputs['Vector'])
    n=m.noise(c.outputs['Object'],2.2,10,.7); f=m.noise(c.outputs['Object'],45,6,.7); k=m.mixc(.55,b.outputs[0],m.ramp(n,[(.3,'#6a5a50'),(.65,'#ffffff')]),'MULTIPLY'); m.l(k,m.b.inputs['Base Color']); m.b.inputs['Roughness'].default_value=.9; m.bump(m.math('ADD',m.math('MULTIPLY',f,.35),m.math('MULTIPLY',b.outputs[1],-1.)),.8,.012); return m.m
def plaster(name,col,wearc='#8f7d66'):
    m=N(name); v=m.coord(); n=m.noise(v,1.6,10,.68); m.l(m.mixc(m.math('MULTIPLY',m.ramp(n,[(.5,(0,0,0,1)),(.8,(1,1,1,1))]),.45),hexc(col),hexc(wearc)),m.b.inputs['Base Color']); m.b.inputs['Roughness'].default_value=.85; m.bump(m.noise(v,30,8,.7),.25,.006); return m.m
def plain(name,col,rough=.5,met=0.,emit=0): m=N(name); m.b.inputs['Base Color'].default_value=hexc(col); m.b.inputs['Roughness'].default_value=rough; m.b.inputs['Metallic'].default_value=met; emit and (setattr(m.b.inputs['Emission Color'],'default_value',hexc(col)),setattr(m.b.inputs['Emission Strength'],'default_value',emit)); return m.m
RED=brickwall('redbrick','#8c4230','#a9563d','#b9ab98'); STONE=plaster('stone','#b9b1a3'); CUTM=plaster('cutface','#e6dfd0','#b8ab95'); GREY=brickwall('greybrick','#8b857b','#a59e92','#6d675e'); COB=brickwall('cobble','#6f6a63','#8d867c','#3c3833',.24,.17)
WALLP=[plaster('w0','#7fa3a0','#5f7f7c'),plaster('w1','#d9b27a','#b98f58'),plaster('w2','#b9756a','#935548'),plaster('w3','#8d9cc0','#6c7a9f')]; CARPET=cloth('carpet','#8c2430'); LAMP=plain('lamp','#ffe2b0',.3,0,9); COPPER=metal('copper','#c4693a',.3,1.,0,.3); BLACK=metal('black','#23262a',.4,.6,.1,.2); HOT=plain('hot','#ff5a1e',.4,0,3.5); GLASS=plain('glass','#a9d4ea',.12,0,.55); LEAF=plain('leaf','#3f7a3c',.7); TERRA=plaster('terra','#b5633c')
def world(strength,low='#f4e6cd',mid='#cfe2ee',top='#6fa6d6'):
    wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; n=wd.node_tree; bg=n.nodes['Background']; tc=n.nodes.new('ShaderNodeTexCoord'); se=n.nodes.new('ShaderNodeSeparateXYZ'); cr=n.nodes.new('ShaderNodeValToRGB'); n.links.new(tc.outputs['Generated'],se.inputs[0]); n.links.new(se.outputs[2],cr.inputs[0]); n.links.new(cr.outputs[0],bg.inputs[0]); e=cr.color_ramp.elements; e[0].position=0; e[0].color=hexc(low); e[1].position=.75; e[1].color=hexc(top); e.new(.25).color=hexc(mid); bg.inputs[1].default_value=strength
def sun(e,ang,col,size=1.2): l=bpy.data.lights.new('sun','SUN'); l.energy=e; l.angle=math.radians(size); l.color=hexc(col)[:3]; o=bpy.data.objects.new('sun',l); o.rotation_euler=[math.radians(a) for a in ang]; COL.objects.link(o); return o
def area(loc,to,size,e,col,parent=None): l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=e; l.color=hexc(col)[:3]; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); COL.objects.link(o); o.parent=parent; return o
def empty(p=None): o=bpy.data.objects.new('e',None); COL.objects.link(o); o.parent=p; return o
# ---- the room (cab), the weight, the motor
CW2,CH2,CD=2.3,2.45,1.7
class Cab:
    def __init__(s,n=4,mode=0):
        s.e=E=empty(); W2,H2,D=CW2,CH2,CD
        box((W2,D,.1),BLACK,(0,0,-.05),parent=E); box((W2-.1,D-.1,.02),CARPET,(0,0,.012),bev=.004,parent=E); box((W2,D,.09),OAK,(0,0,H2),parent=E)
        for i in range(8): box((W2/8-.01,.05,H2),OAK if i%2 else PINE,(-W2/2+W2/16+i*W2/8,D/2-.03,H2/2),bev=.01,parent=E)
        for q in(-1,1):
            for i in range(5): box((.05,D/5-.01,H2),OAK if i%2 else PINE,(q*(W2/2-.03),-D/2+D/10+i*D/5,H2/2),bev=.01,parent=E)
            box((.1,.12,H2+.35),BLACK,(q*(W2/2+.06),0,H2/2),bev=.01,parent=E); box((.05,.05,H2),BRASS,(q*(W2/2-.03),-D/2+.01,H2/2),bev=.012,parent=E)
        box((W2+.3,.14,.14),BLACK,(0,0,H2+.16),parent=E); box((W2+.3,.14,.12),BLACK,(0,0,-.17),parent=E); box((W2,.05,.12),BRASS,(0,-D/2+.01,H2-.02),bev=.012,parent=E); box((W2,.05,.07),BRASS,(0,-D/2+.01,-.02),bev=.012,parent=E)
        curve([[(-W2/2+.15,D/2-.12,1.0),(W2/2-.15,D/2-.12,1.0)]],.022,BRASS,parent=E); lathe([(0,-.05),(.16,-.04),(.2,0),(.2,.03),(0,.03)],LAMP,(0,0,H2-.08),seg=32,parent=E); area((0,0,H2-.16),(0,0,0),.7,38,'#ffd9a0',E)
        s.p=[]; s.dx=0; s.sq=0
        for i in range(n): c=Cut([f'p{i}_{k}' for k in CYC],1300,1500,.98+.05*i,E); c.x=[-.62,.6,-.12,.28][i]; c.y=[-.3,-.35,-.05,.25][i]; c.o.location=(c.x,c.y,.03); s.p.append(c)
    def at(s,x,z,roll=0): s.e.location=(x,0,z); s.e.rotation_euler=(0,roll,0)
    def mood(s,m,lift=0,t=0,slide=0,sq=0):                                       # 0 idle, 1 scared, 2 floating, 3 cheering, 4 landing, 5 stunned
        for i,c in enumerate(s.p):
            d=int(max(0,t)*15+i*3+.001); a=t*2.4+i*1.9; z=.03; rot=0; sx=sz=1.; x=c.x+slide*(1+.25*math.sin(i*2.3))
            if m==0: k=(d+i*11)%46; n='idle1' if k in(0,1) else 'idle%d'%[0,2,0,3,4,0][(d+i*17)//22%6]; sz=1+.012*math.sin(a*1.6); rot=.018*math.sin(a)
            elif m==1: n=f'scare{d%8}'; rot=.05*math.sin(a*2.2)-slide*.35; z+=.03*abs(math.sin(t*13+i))
            elif m==2: x*=.8; n=f'fly{d%8}'; z+=lift*(1+.4*math.sin(i*2.1+t*3)); rot=min(1,lift*2.5)*.45*math.sin(i*1.7+t*3.1); sz=1.05; sx=.97
            elif m==3: j=abs(math.sin(t*7.2+i*.8)); n=f'cheer{d%8}'; z+=.2*j; sz=.9+.13*min(1,j*2.2); sx=2-sz
            elif m==4: n='land0'
            else: n='stun%d'%[0,1,1,0,2,2,3,0][(d+i*2)//4%8]; sz=1+.01*math.sin(t*30+i)
            sz*=1-.3*sq; sx*=1+.2*sq; c.show(f'p{i}_{n}'); c.o.location=(x,c.y,z); c.o.rotation_euler=(0,rot,0); c.o.scale=(sx,1,sz)
CYC=[f'idle{k}' for k in range(5)]+[f'{a}{k}' for a in('scare','fly','cheer') for k in range(8)]+['land0']+[f'stun{k}' for k in range(4)]
kick=lambda t,t0,a=.08,f=52,d=8: a*math.exp(-(t-t0)*d)*math.sin((t-t0)*f) if t>t0 else 0.
eo=lambda x: 1-(1-cl(x))**3
back=lambda x: 1+2.7*(cl(x)-1)**3+1.7*(cl(x)-1)**2                                # arrives with a small overshoot
class Puffs:                                                                      # round cartoon dust: grows fast, drifts, shrinks away
    def __init__(s,n,mat='#d9cdb8'): s.m=plain('puff'+mat,mat,1.); s.o=[lathe([(0,-1),(.5,-.87),(.87,-.5),(1,0),(.87,.5),(.5,.87),(0,1)],s.m,(0,0,-50),seg=20) for _ in range(n)]; q=random.Random(n*7+3); s.r=[(q.uniform(-1,1),q.uniform(-1,.3),q.uniform(0,1),q.uniform(.6,1.2),q.uniform(0,.12)) for _ in s.o]
    def burst(s,u,c,spread=(1.2,.8,.4),size=.16,life=.8,rise=.3):                 # u seconds after the hit
        for o,(a,b,h,k,d) in zip(s.o,s.r):
            v=(u-d)/(life*k); on=0<v<1; o.location=(c[0]+a*spread[0]*eo(v),c[1]+b*spread[1]*eo(v),c[2]+h*spread[2]*eo(v)+rise*max(0,v)**1.3) if on else (0,0,-50); q=size*k*(eo(v*3.5) if v<.3 else 1)*(1-max(0,(v-.35)/.65)**1.4) if on else .001; o.scale=(q,q,q)
    def steam(s,t,c,rate=.55,size=.2,rise=1.7):                                  # keeps coming
        for i,(o,(a,b,h,k,d)) in enumerate(zip(s.o,s.r)):
            v=((t/(rate*2)+(i*.618)%1)%1); o.location=(c[0]+a*.6*v+.12*a+.3*v,c[1]+b*.2*v,c[2]+rise*v); q=size*k*eo(v*3)*(1-v**2.2)+.001; o.scale=(q,q,q)
def weight():
    E=empty()
    for q in(-1,1): box((.1,.2,2.3),BLACK,(q*.44,0,0),bev=.01,parent=E)
    for z in(-1.15,1.15): box((1.,.26,.14),BLACK,(0,0,z),parent=E)
    for i in range(10): box((.78,.42,.175),IRON,(R.uniform(-.008,.008),0,-.95+i*.188),(0,0,R.uniform(-.01,.01)),.02,E)
    return E
def motor(hot=False,x=0,z=0,y=0):
    E=empty(); E.location=(x,y,z); wh=empty(E); r=.95; p=[(.13,-.34),(r-.16,-.34),(r+.05,-.36)]
    for i in range(6): c=-.27+i*.108; p+=[(r+.05,c-.04),(r-.02,c-.022),(r-.03,c),(r-.02,c+.022),(r+.05,c+.04)]
    p+=[(r+.05,.36),(r-.16,.34),(r-.16,.3),(r-.1,.28),(r-.1,-.28),(r-.16,-.3)]; lathe(p,IRON,rot=(math.pi/2,0,0),seg=72,parent=wh)
    for i in range(6): a=i*math.pi/3; o=beam((math.cos(a)*.12,0,math.sin(a)*.12),(math.cos(a)*.86,0,math.sin(a)*.86),.12,.16,GREEN,.02,wh)
    lathe([(.0,-.42),(.16,-.42),(.18,-.38),(.18,.38),(.16,.42),(0,.42)],GREEN,rot=(math.pi/2,0,0),parent=wh); lathe([(0,-.7),(.075,-.7),(.075,1.4),(0,1.4)],STEEL,rot=(math.pi/2,0,0),parent=wh)
    for q in(-.56,.56): box((.5,.13,1.15),GREEN,(0,q,-.62),bev=.03,parent=E); lathe([(.09,-.09),(.2,-.09),(.2,.09),(.09,.09)],BRASS,(0,q,0),(math.pi/2,0,0),parent=E)
    for q in(-.45,.45): box((4.4,.24,.3),BLACK,(0,q,-1.34),bev=.02,parent=E)
    M=empty(E); M.location=(0,1.55,0); lathe([(0,-.62),(.4,-.62),(.62,-.5),(.62,.5),(.4,.62),(0,.62)],GREEN,rot=(math.pi/2,0,0),seg=56,parent=M)
    for i in range(22): a=i/22*6.283; box((.035,.9,.13),GREEN,(math.cos(a)*.66,0,math.sin(a)*.66),(0,-a+math.pi/2,0),.006,M)
    for i in range(20): a=i/20*6.283; lathe([(.03,-.05),(.075,-.05),(.075,.05),(.03,.05)],HOT if hot else COPPER,(math.cos(a)*.45,-.62,math.sin(a)*.45),(math.pi/2,0,0),14,M)
    box((.9,1.2,.5),GREEN,(0,0,-.9),bev=.03,parent=M); box((.34,.03,.2),BRASS,(0,-.5,.75) if False else (.0,-.64,-.05),bev=.004,parent=M); return E,wh
def wires(top,lines): # steel ropes hanging from the wheel: list of (x,z_end)
    out=[]
    for x,z in lines:
        for i in range(NR): out.append([(x,-.27+i*.108,top),(x,-.27+i*.108,z)])
    return out
def wirerope():                                                                  # twisted steel rope whose strands travel: go(distance, x of the wheel): left of the wheel runs up, right runs down
    m=N('wire'); c=m.n('TexCoord'); sp=m.n('SeparateXYZ'); m.l(c.outputs['Object'],sp.inputs[0]); a,b=m.n('Value'),m.n('Value'); x,y,z=sp.outputs
    side=m.math('SIGN',m.math('SUBTRACT',x,b.outputs[0]),0.); run=m.math('ADD',z,m.math('MULTIPLY',side,a.outputs[0])); w=m.math('SINE',m.math('ADD',m.math('MULTIPLY',run,42.),m.math('MULTIPLY',m.math('ADD',x,y),70.)),0.); h=m.math('ADD',m.math('MULTIPLY',w,.5),.5)
    m.l(m.ramp(h,[(.1,'#596066'),(.7,'#a0a7ac')]),m.b.inputs['Base Color']); m.b.inputs['Metallic'].default_value=.9; m.b.inputs['Roughness'].default_value=.38; return m.m,a.outputs[0],b.outputs[0]
WM,_ph,_cx=wirerope(); FRAY=metal('fray','#8d949a',.35,1.,.05,.1)
def go(d,cx=99.): _ph.default_value=d; _cx.default_value=cx
class Lines:
    def __init__(s): s.o=[]
    def set(s,P,r=.024,mat=None):
        for o in s.o: d=o.data; bpy.data.objects.remove(o); bpy.data.curves.remove(d)
        s.o=[curve(P,r,mat or WM,3,name='wire')] if P else []
def over(cx,cz,r=.95,n=16): return [[(cx-math.cos(math.pi*i/n)*r,-.27+k*.108,cz+math.sin(math.pi*i/n)*r) for i in range(n+1)] for k in range(NR)]
class Spring:
    def __init__(s,parent,z,L0=1.42,w=.3): s.o=[]; s.p=parent; s.z=z; s.L=L0; s.w=w
    def set(s,b):
        for o in s.o: bpy.data.objects.remove(o)
        s.o=[]; half=s.L-.2*(b/.42)**2
        for k in range(6):
            h=half*(1-k*.13); me=bpy.data.meshes.new('leaf'); vs=[];fs=[]
            for i in range(33):
                x=(i/16-1)*h; z=s.z+b*(1-(x/half)**2)-k*.03
                for dy,dz in((-s.w/2,0),(s.w/2,0),(s.w/2,.025),(-s.w/2,.025)): vs.append((x,dy,z+dz))
                if i: q=i*4; fs+=[(q-4+j,q-4+(j+1)%4,q+(j+1)%4,q+j) for j in range(4)]
            me.from_pydata(vs,[],fs); o=obj('leaf',me,STEEL if k%2==0 else IRON); o.parent=s.p; s.o.append(o)
        for q in(-1,1): s.o.append(box((.2,s.w+.04,.1),REDI,(q*(half-.03),0,s.z+.01),bev=.01,parent=s.p))
        s.o.append(box((.26,s.w+.08,.24),BLACK,(0,0,s.z+b-.06),bev=.015,parent=s.p))
def rack(x,q,z0,z1,y=0):
    me=bpy.data.meshes.new('rack'); vs=[];fs=[]; n=int((z1-z0)/.2)
    for i in range(n):
        z=z0+i*.2
        for yy in(y-.17,y+.17): vs+=[(0,yy,z),(-q*.14,yy,z+.15),(0,yy,z+.175)]
        b=i*6; fs+=[(b,b+1,b+2),(b+3,b+5,b+4),(b,b+3,b+4,b+1),(b+1,b+4,b+5,b+2),(b,b+2,b+5,b+3)]
    me.from_pydata(vs,[],fs); o=obj('rack',me,IRON); o.location=(x,0,0); box((.07,.42,z1-z0),IRON,(x+q*.03,y,(z0+z1)/2),bev=.006); [lathe([(0,.03),(.035,.03),(.045,0)],BRASS,(x+q*.0,y-.215,z0+.5+i*1.1),(math.pi/2,0,0),6) for i in range(int((z1-z0)/1.1))]
def rails(x0,x1,z0,z1,e=None):
    for x,q in((x0,-1),(x1,1)): box((.09,.03,z1-z0),STEEL,(x-q*.03,0,(z0+z1)/2),bev=.004,parent=e); box((.03,.2,z1-z0),STEEL,(x+q*.02,0,(z0+z1)/2),bev=.004,parent=e); [box((.08,.3,.16),BLACK,(x+q*.07,0,z0+.6+i*1.65),bev=.01,parent=e) for i in range(int((z1-z0)/1.65))]
def shaft(n,F=3.3,xl=-1.75,xr=2.55,L=3.2,Rr=3.0,rooms=True,people=True,y1=1.35): # a building cut open down the middle
    H=n*F; box((xr-xl+.5,.25,H),GREY,((xl+xr)/2,y1+.12,H/2),bev=0); zf=-1.0
    for x in(xl-.14,xr+.14): box((.28,y1-zf,H),RED,(x,(y1+zf)/2,H/2),bev=0); box((.28,.03,H),CUTM,(x,zf-.015,H/2),bev=0)
    if not rooms: return H
    for i in range(n+1):
        for a,b,q in((xl-.28-L,xl-.28,-1),(xr+.28,xr+.28+Rr,1)):
            z=i*F; box((b-a,2.9,.26),OLD,((a+b)/2,.45,z-.13),bev=0); box((b-a,.03,.26),CUTM,((a+b)/2,-1.015,z-.13),bev=0)
            if i==n: continue
            w=WALLP[(i*2+(q>0))%4]; box((b-a,.1,F-.26),w,((a+b)/2,1.9,z+(F-.26)/2),bev=0); ex=a if q<0 else b; box((.24,2.9,F-.26),RED,(ex,.45,z+(F-.26)/2),bev=0); box((.24,.03,F-.26),CUTM,(ex,-1.015,z+(F-.26)/2),bev=0); mx_=(a+b)/2
            box((b-a,.04,.16),OAK,(mx_,1.83,z+.08),bev=.006); box((1.1,.09,1.35),PINE,(mx_-q*.2,1.82,z+1.75),bev=.01); box((.94,.1,1.18),GLASS,(mx_-q*.2,1.8,z+1.75),bev=0); box((.05,.12,1.2),PINE,(mx_-q*.2,1.79,z+1.75),bev=.004); box((.96,.12,.05),PINE,(mx_-q*.2,1.79,z+1.75),bev=.004)
            sf=(i+(q>0))%2; X=mx_+q*.65
            if sf: box((1.5,.75,.42),[CARPET,BC[2]][i%2],(X,1.2,z+.3),bev=.08); box((1.5,.25,.6),[CARPET,BC[2]][i%2],(X,1.6,z+.7),bev=.08); [box((.24,.8,.6),[CARPET,BC[2]][i%2],(X+s*.75,1.2,z+.4),bev=.08) for s in(-1,1)]
            else: lathe([(0,0),(.17,0),(.24,.34),(.27,.36),(.27,.42),(.22,.42),(0,.4)],TERRA,(X,1.2,z),seg=32); [curve([[(X,1.2,z+.4),(X+math.cos(k*2.4)*.12,1.2+math.sin(k*2.4)*.1,z+.9),(X+math.cos(k*2.4)*(.3+.05*(k%3)),1.2+math.sin(k*2.4)*.22,z+1.15+.12*(k%4))]],.035,LEAF,2) for k in range(9)]
            lathe([(0,0),(.05,0),(.17,-.2),(.18,-.2),(.05,.03),(0,.03)],BRASS,(mx_,.4,z+F-.75),seg=28); curve([[(mx_,.4,z+F-.72),(mx_,.4,z+F-.26)]],.01,BLACK); l=bpy.data.lights.new('p','POINT'); l.energy=55; l.color=(1,.8,.55); l.shadow_soft_size=.1; o=bpy.data.objects.new('p',l); o.location=(mx_,.3,z+F-1.0); COL.objects.link(o)
            if people and (i*2+(q>0))%3!=1: c=Cut([f'f{(i*3+(q>0)*4)%9}_{0}'],760,1200); c.o.location=(mx_-q*.55,.1,z+.01)
    return H
def smoke(x,y,z,t,n=6):
    L=[]
    return L
BC=[cloth('red','#b3271e'),cloth('ivory','#eadfc6'),cloth('blue','#234a80')]; REDI=metal('pawl','#b8321f',.35,.0,.1,.1)
SETS={}; FXO=[]
def bits(L,r,mat): FXO.append(curve(L,r,mat,1,name='bits')) if L else None
def city(y=60): [box((R.uniform(5,9),6,h),plaster(f'c{i%4}',['#aebdc9','#bcc8d0','#a3b4c2','#c6cfd4'][i%4]),(-60+i*6,y+R.uniform(0,20),h/2),bev=0) for i in range(21) for h in[R.uniform(8,34)]]
q_=lambda k,d: CUE.get(k,d)
KEEP=dict(area=area,sun=sun,world=world,shaft=shaft)
NR=6
def mk(name):
    global COL,NR; NR=1 if name in('motor','strain','balance','swing','rails') else 6   # one rope until the narrator says "use six"
    globals().update(KEEP); R.seed(name); COL=bpy.data.collections.new(name); sc.collection.children.link(COL); k=SETS_DEF[name]()
    for i,o in enumerate(list(COL.objects)): o.name=f'{name}-{i}'                    # wood grain and shading follow the object's name: keep names the same on every machine
    return k
def s_pull():                                                                     # four heaves, hand over hand
    exec(SRC[H1:H2].replace("COL=BUCK; ","").replace("BUCK.objects","COL.objects"),globals()); man=Cut([f'pull{i}' for i in range(8)],1300,1500,1.12); rp=Rope(); world(.6); area((-1,-6,3),(.6,0,0),3,160,'#ffe2b8'); hv=[.12,.67,1.22,1.77]; pf=Puffs(7,'#cbb594')
    def tick(t):
        g=[eo((t-h)/.34)-.10*sm((t-h-.34)/.16) for h in hv]; G=sum(g)/.9; u=[cl((t-h)/.34) for h in hv]; effort=max(math.sin(math.pi*x) for x in u); z=-.2+.225*G; lift=z+.2; jerk=sum(kick(t,h+.3,.05,24,6) for h in hv)
        man.show(f'pull{int(sum(eo(x) for x in u)*4+.001)%8}'); man.o.location=(1.32+.05*effort,-.35,-2.0); man.o.rotation_euler=(0,.05+.10*effort,.05); man.o.scale=(1+.05*effort,1,1-.07*effort); BK.location=(-.31,0,z+jerk*.4); BK.rotation_euler=(jerk*1.4,.07*math.sin(t*5.2)+jerk,.2); BP.rotation_euler=(math.pi/2,lift/.31,0); arc=[(math.cos(math.pi-math.pi*i/10)*.31,0,1.75+math.sin(math.pi*i/10)*.31) for i in range(11)]; pf.burst(t-.45,(.95,-.6,-1.98),(.9,.4,.15),.1,.9)
        rp.set([(-.31,0,z+.72),(-.31,0,(z+2.47)/2)]+arc+[(.36,-.05,1.4),(1.12,-.38,-.45),(1.13,-.4,-.95),(1.05,-.45,-1.7),(.8,-.6,-1.98),(.4,-.7,-1.98)],n=260,k=.72); look((mx(.95,.68,sm(t)),mx(-5.2,-7.5,sm(t*1.4)),mx(1.1,.7,sm(t))),(mx(.05,.66,sm(t*1.4)),0,mx(.78,.35,sm(t*1.4))),36,(.2,-.2,0),2.6); return {}
    return tick
def yard():
    box((60,40,.1),COB,(0,8,-.05),bev=0) if False else None; g=box((60,.1,40),COB,(0,0,0),bev=0); g.rotation_euler=(-math.pi/2,0,0); g.location=(0,8,-.05); box((60,.4,5.2),RED,(0,7,2.6),bev=0); box((60,.6,.25),STONE,(0,7,5.3)); city(50); world(1.); sun(4.4,(50,6,-36),'#ffe0b4')
def s_heavy():
    yard(); [beam((q,.9,0),(q,.9,7.2),.36,.36,OAK,.025) for q in(-2.1,3.35)]; beam((-2.7,.9,7.35),(4.0,.9,7.35),.42,.42,OAK,.025); beam((-2.1,.9,5.9),(-.9,.9,7.15),.18,.2,OAK); beam((3.35,.9,5.9),(2.2,.9,7.15),.18,.2,OAK)
    pu=lathe([(.05,-.08),(.12,-.1),(.5,-.09),(.54,-.07),(.44,-.02),(.44,.02),(.54,.07),(.5,.09),(.12,.1),(.05,.08)],OLD,(.45,.1,6.45),(math.pi/2,0,0),seg=64); [box((.76,.07,.02),OAK,(0,0,.105),(0,0,a*math.pi/4),.005,pu) for a in range(4)]; [box((.09,.03,1.1),IRON,(.45,.1+s*.16,6.75),bev=.005) for s in(-1,1)]; rod((.45,-.1,6.45),(.45,.3,6.45),.05,STEEL)
    c=Cab(4); man=Cut([f'hang{k}' for k in range(8)]+['yank0','yank1'],1300,1500,1.12); r1=Rope(); pf=Puffs(16); D=[V((R.uniform(-1,1),R.uniform(-1.4,.3),R.uniform(.3,1.6))) for _ in range(60)]; DM=plaster('chips','#8d867c'); crate=[box((.5,.5,.5),PINE,(3.4,1.6,.25),(0,0,.3)),box((.6,.6,.6),PINE,(-3.6,1.8,.3),(0,0,-.2))]
    def tick(t):
        k=q_('heavy',[1.7])[0]; u=max(0,t-.62); st=sm(t/.45)*(u<=0); f=.75+.10*st+.012*math.sin(t*46)*st-3.4*u*u if u<.5 else .13*math.exp(-(u-.5)*4.5)*abs(math.sin((u-.5)*10)); hit=1.12; dz=max(-.02,f)+.012*math.sin(t*13)*(u>.8); pu.rotation_euler=(math.pi/2,dz/.47,0); sq=math.exp(-(t-hit)*9)*(t>hit); c.at(0,.35+dz,.006*math.sin(t*6)+kick(t,hit,.03,30,6)); c.mood(0 if u<=0 else 2 if t<hit else 4 if t<hit+.22 else 5 if t<2.1 else 0,.22*sm(u/.3),t,0,sq); man.show(('yank1' if t>.16 else 'yank0') if u<=0 else f'hang{int(t*14)%8}'); man.o.scale=(1+.06*st-.1*(0<u<.5),1,1-.08*st+.12*(0<u<.5)); pf.burst(t-hit,(0,-1.2,.1),(2.6,1.2,.5),.24,1.); bits([[V((v.x*(1.2+q*2.2),-.9+v.y*q,.05+v.z*q*2.6-4.9*q*q))+V((0,0,.03*j)) for j in(0,1)] for v in D for q in[t-hit]],.02,DM) if hit<t<hit+.55 else None; kk=kick(t,hit,.16); sw=.16*math.sin(t*3.6); sw*=min(1,u*2); man.o.location=(2.02+sw*.6,-.7,.77-dz); man.o.rotation_euler=(0,sw*.5,0); arc=[(.45-math.cos(math.pi*i/10)*.47,.1,6.45+math.sin(math.pi*i/10)*.47) for i in range(11)]; h=0
        r1.set([(-.02,0,3.0+dz),(-.02,.1,4.5)]+arc+[(1.2,-.1,5.),(2.02+sw*.3,-.62,2.72-dz),(2.04+sw*.6,-.6,2.2-dz),(2.1+sw*2,-.58,1.2-dz*.9),(2.05+sw*3,-.55,.3-dz*.25)],n=300,k=1.25); look((mx(2.6,1.4,sm(t/5)),mx(-15.4,-13.6,sm(t/5)),2.6+kk),(.62,0,3.45+kk*1.3),37,(.6,-.4,1.8),2.2); return {'w':V((0,-.8,3.05))}
    return tick
def roof(H): box((9,7,.3),STONE,(0,1.5,H-.15),bev=0); [box((9,.35,.8),RED,(0,4.8,H+.4),bev=0),box((9.1,.45,.12),STONE,(0,4.8,H+.86)),box((.35,6.6,.8),RED,(4.6,1.6,H+.4),bev=0),box((.35,6.6,.8),RED,(-4.6,1.6,H+.4),bev=0)]
def s_motor():
    H=0; roof(H); city(40); world(1.); sun(4.4,(48,10,-32),'#ffe0b4'); E,wh=motor(True,0,1.5); man=Cut([f'fan{k}' for k in range(8)],1300,1500,1.05); man.o.location=(1.86,-.75,.02); pf=Puffs(12,'#c9c6c0'); ln=Lines(); hole=box((2.3,1.2,.02),plain('hole','#0c0a09',.9),(0,0,.012),bev=0); a=area((0,.2,1.6),(0,-3,1.5),.6,60,'#ff6a2a'); PF=[plain(f'puff{i}','#d8d4cc',1.) for i in(0,)]
    def tick(t):
        j=.014*math.sin(t*70); dr=1-back(t/.34); E.location=(j,0,1.5+j*.7+2.6*dr); g=1.9*max(0,t-.3)**1.25; wh.rotation_euler=(0,g+.02*math.sin(t*30),0); go(g*.95,0); man.show(f'fan{int(t*15)%8}'); man.o.scale=(1,1,1+.02*math.sin(t*11)); pf.steam(t,(.1,.9,2.5)) if t>.55 else pf.burst(t-.24,(0,-.6,.15),(2.2,.8,.3),.2,.5); kk=kick(t,.22,.12); ln.set([[(x,y,z+2.6*dr) for x,y,z in q] for q in over(0,1.5)]+wires(1.5+2.6*dr,[(-.95,-.5),(.95,-.5)]),.03); a.data.energy=60+30*math.sin(t*20); look((mx(2.9,2.0,sm(t/3)),mx(-8.6,-7.2,sm(t/3)),mx(3.5,3.0,sm(t/3))+kk),(.62,.2,1.3+kk),40,(0,-.4,1.5),2.4); return {'m':V((0,1.2,2.4))}
    return tick
def s_strain(): return s_balance(False)
def s_balance(bal=True):
    H=shaft(3); world(1.); city(50); sun(3.6,(46,12,-30),'#ffe4bd'); E,wh=motor(not bal,.42,H+1.65); c=Cab(4); w=weight() if bal else empty(); ln=Lines(); nap=Cut([f'nap{k}' for k in range(4)] if bal else [f'fan{k}' for k in range(8)],1300,1500,1.0); pf=Puffs(12,'#c9c6c0'); hot=None if bal else area((.42,.2,H+1.7),(.42,-3,H+1.6),.6,70,'#ff6a2a'); nap.o.location=(2.9,-.5,H+.1); box((2.2,1.6,.1),STONE,(2.9,0,H+.02)); area((.4,-6,H+2),(.4,0,H-3),4,380,'#fff0d8')
    def strain(t):
        hv=[.1,.95,1.8]; z=4.3+sum(.42*eo((t-h)/.4)-.07*sm((t-h-.4)/.25) for h in hv)+.012*math.sin(t*42); j=.018*math.sin(t*70); pf.steam(t+2,(.6,.9,H+2.7)); E.location=(.42+j,0,H+1.65+j*.7); nap.show(f'fan{int(t*15)%8}'); c.at(-.32,z,.012*math.sin(t*9)); c.e.scale=(.92,.92,.92); c.mood(1,0,t); wh.rotation_euler=(0,z*1.05,0); go(z,.42); hot.data.energy=70+35*math.sin(t*20)
        ln.set(over(.42,H+1.65)+wires(H+1.65,[(-.53,z+2.45),(1.37,H-7)])); look((mx(-1.9,-1.2,sm(t/3)),-12.2,8.6),(.8,0,mx(7.7,8.,sm(t/3))),40,(0,-.8,7),4); return {}
    if not bal: return strain
    def tick(t):
        k=sm((t-q_('balance',[0,2.9])[1]+.2)/3.) if t>0 else 0; z=1.2+.82*t; wz=8.2-(z-1.2); app=back((t-.75)/.55); hk=1.18; pf.burst(t-hk,(1.42,-.3,wz+1.2),(.7,.4,.3),.12,.6); c.at(-.32,z+kick(t,hk,.05,26,5)); c.e.scale=(.92,.92,.92); c.mood(1 if t<hk+.1 else 0 if t<3. else 3,0,t); nap.show(f'nap{int(t*5)%4}'); nap.o.scale=(1,1,1+.03*math.sin(t*3.4)); w.location=(1.42+(1-app)*3,.2,wz+kick(t,hk,.05,26,5)); w.rotation_euler=(0,.12*(1-app)+kick(t,hk,.05,16,3),0); wh.rotation_euler=(0,z*1.05,0); go(z,.42); ln.set(over(.42,H+1.65)+wires(H+1.65,[(-.53,z+2.45)])+(wires(H+1.65,[(1.37,wz+1.2)]) if t>hk-.05 else [])); look((.8,mx(-15.5,-17,sm(t/6)),6.4),(.5,0,mx(5.6,6.6,sm(t/6))),40,(0,-.8,5),4); return {'w':V((1.4,-.2,wz)),'c':V((-.3,-.8,z+1))}
    return tick
def s_swing():                                                                    # everyone slides across the floor and piles up at the wall
    H=shaft(4,rooms=True,people=False); world(1.); sun(3.,(40,14,-28),'#ffe4bd'); piv=empty(); piv.location=(.4,0,14.5); c=Cab(4); c.e.parent=piv; ln=Lines(); area((.4,-7,7),(.4,0,6),4,420,'#fff0d8'); D=[V((R.uniform(0,1),R.uniform(-1.4,.3),R.uniform(-.3,1.6))) for _ in range(110)]; DM=plaster('chips','#a59e92'); pf=Puffs(14); HIT=[(.33,-1),(1.27,1),(2.2,-1)]; W=3.36; A=.105
    def tick(t):
        up=.5*t-.7; go(up); x=math.cos(W*(t-1.27))*1.25; a=A*max(-1,min(1,x)); near=[(t-h,s) for h,s in HIT if t>=h]; u,sd=near[-1] if near else (9,1); a-=sd*.016*math.sin(min(u,.35)*18)*math.exp(-u*7)
        piv.rotation_euler=(0,-a if False else a,0); c.e.location=(0,0,-9.5+up); c.e.rotation_euler=(0,-a*.35+kick(t,HIT[0][0]+0,0),0); px=-math.sin(a); L=6.9-up; ln.set([[(.4,-.27+i*.108,14.5),(.4-math.sin(a)*L,-.27+i*.108,14.5-math.cos(a)*L)] for i in range(NR)]); c.mood(1,0,t,slide=-.34*max(-1,min(1,math.cos(W*(t-1.27)-.55)*1.3)))
        side=-1 if a>0 else 1; hx=.4+side*2.02
        if u<.75: bits([[V((.4-sd*(2.05-v.x*u*1.8),-.7+v.y*u*1.7,6.2+up+v.z*u*2.2-3.6*u*u+v.x*1.1))+V((0,0,.025*j)) for j in(0,1)] for v in D],.024*(1-u*.7),DM)
        pf.burst(u,(.4-sd*2.12,-.95,6.9+up),(.22,.3,1.3),.17,.6); kk=.13*math.exp(-u*8)*math.sin(u*50)
        look((.4+.3*math.sin(t)+kk*sd,mx(-9.6,-8.6,sm(t/3)),6.4+up),(.4+kk*sd,0,6.25+up+kk*.4),44,(.4,-.8,6+up),3); return {}
    return tick
def s_rails():
    H=shaft(4,people=False); world(1.); sun(3.,(40,14,-28),'#ffe4bd'); e=empty(); rails(-1.05,1.85,0,H,e); c=Cab(4); ln=Lines(); area((.4,-7,7),(.4,0,6),4,420,'#fff0d8'); sh=[]; pf=Puffs(12)
    for q in(-1,1):
        for z in(-.12,2.6): sh.append(box((.16,.3,.14),BRASS,(q*1.27,0,z),bev=.02,parent=c.e)); [lathe([(0,-.03),(.07,-.03),(.07,.03),(0,.03)],BLACK,(q*1.33,yy,z),(0,0,0),24,c.e) for yy in(-.11,.11)]
    def tick(t):
        d=1-min(1,(t/.42))**2 if t<.42 else .0+.0*t; e.location=(0,0,d*9+(.05*math.exp(-(t-.42)*9)*math.cos((t-.42)*50) if t>.42 else 0)); z=4.6+.3*t+1.6*sm((t-.7)/2.5); go(z); sw=.09*math.cos(t*9)*(t<.42); c.at(.4,z,sw+kick(t,.42,.02,60,9)); c.mood(1 if t<.55 else 5 if t<1. else 0,0,t); ln.set(wires(16,[(.4,z+2.6)])); pf.burst(t-.42,(.4,1.05,z+1.2),(2.1,.2,1.6),.22,.6); kk=kick(t,.42,.14); k=sm((t-.9)/1.2); look((mx(.4,-.6,k)+kk,mx(-8.8,-5.2,k),mx(z+1.4,z+2.6,k)+kk),(mx(.4,-.45,k),0,mx(z+1.25,z+1.9,k)),44,(mx(.4,-.9,k),-.4,6),3); return {'r':V((-1.05,-.1,z+2.9))}
    return tick
def s_six():
    roof(0); city(40); world(1.); sun(4.4,(48,10,-32),'#ffe0b4'); E,wh=motor(False,0,1.5); ln=Lines(); br=Lines(); box((2.3,1.2,.02),plain('hole','#0c0a09',.9),(0,0,.012),bev=0); RP=Rope()
    def tick(t):
        S=q_('six',[1.35,2.2])[0]; U=q_('six',[1.35,2.2])[1]; g=t if t<S else S+2.6*(1-math.exp(-(t-S)*1.6)) if t<U else S+2.6*(1-math.exp(-(U-S)*1.6))+(t-U); wh.rotation_euler=(0,g*.9,0); go(g*.855,0); sn=S<t<U; n=0 if sn else 1 if t<U else min(6,1+int((t-U)/.07)); A=over(0,1.5)[:n]; B=wires(1.5,[(-.95,-.5)])[:n]+wires(1.5,[(.95,-.5)])[:n]; pre=sm((t-S+.6)/.6)*(t<S); vb=.014*pre*math.sin(t*95); B=[[(x+(vb if x>0 else 0)*(1-abs(z-.5)),y,z) for z in(1.5,1.1,.7,.3,-.1,-.5)] for q in B for x,y,_ in[q[0]]]; ln.set(A+B,.034)
        if .1<pre<1: FQ=random.Random(9); bits([[(.95+vb+math.cos(g)*.036,-.27+math.sin(g)*.036,.45+h),(.95+vb+math.cos(g)*(.05+.11*w),-.27+math.sin(g)*(.05+.11*w),.45+h+.05),(.95+vb+math.cos(g)*(.05+.2*w),-.27+math.sin(g)*(.05+.2*w),.45+h+.02)] for i in range(12) for g,h,w in[(FQ.uniform(2.6,6.6),FQ.uniform(-.09,.09),cl(pre*14-i))] if w>0],.0075,FRAY)
        if sn:
            u=min(1.,(t-S)*4); w=.05*math.sin(t*22)*math.exp(-(t-S)*2.5); FR=random.Random(4); tp=[(.95,-.27,1.5),(.96+w*.4,-.3,1.28),(1.0+w,-.36,1.1)]; bt=[(.95,-.27,-.5),(.95,-.28,.1),(.98-w*.4,-.33,.42)]; br.set([over(0,1.5)[0]+[tuple(p) for p in catmull(tp,14)],[tuple(p) for p in catmull(bt,14)],[(-.95,-.27,1.5),(-.95,-.27,-.5)]],.034)
            def fan(p,up):                                                       # a cut wire rope opens into curling strands
                L=[]
                for j in range(9):
                    g=j*.7+FR.uniform(-.2,.2); q=FR.uniform(.7,1.1)*u; ln_=FR.uniform(.34,.5); L.append([(p[0]+math.cos(g)*.02+(math.cos(g)*.26+.10)*q*(k/12)**1.7+w*k/12,p[1]+math.sin(g)*.02+(math.sin(g)*.2-.14)*q*(k/12)**1.7,p[2]+up*(ln_*k/12-.2*q*(k/12)**2.4)) for k in range(13)])
                return L
            bits([[V(f[k]),V(f[k+1])] for p,up in((tp[-1],-1),(bt[-1],1)) for f in fan(p,up) for k in range(12)],.0115,FRAY)
            if t-S<.5: v=t-S; bits([[V((1.0,-.36,.8))+d*(v+.012+.035*j)*2.2+V((0,0,-2.5*v*v)) for j in(0,1)] for _ in range(60) for d in[V((FR.uniform(-1,1.2),FR.uniform(-1.4,.2),FR.uniform(-1.,1.3)))]],.004*(1-1.6*v),SPARK)
        else: br.set([])
        kk=kick(t,S,.13)+sum(kick(t,U+i*.07,.018,60,14) for i in range(6)); cz=sm(t/S)*(t<S)*.9+(.9*(1-sm((t-U)/.4)) if t>=S else 0); look((mx(3.0,2.3,sm(t/4))-cz*.55+kk,mx(-5.6,-5.0,sm(t/4))+cz*1.1,mx(2.2,1.7,sm(t/4))-cz*.35+kk),(.55+cz*.22,-.1,1.15-cz*.25+kk),40,(.95,-.35,1.0),2.); return {'s':V((.95,-.3,1.0))}
    return tick
def s_fall():
    H=shaft(6,people=False); world(1.); sun(3.,(40,14,-28),'#ffe4bd'); rails(-1.05,1.85,0,H); c=Cab(4); ln=Lines(); area((.4,-6,1),(.4,0,9),4,500,'#fff0d8',c.e); RR_=[(R.uniform(-.5,.5),R.uniform(-.6,.3),R.uniform(.8,1.7)) for _ in range(6)]
    def tick(t):
        S=q_('fall',[.75])[0]; u=max(0,t-S); z=15-(.2*u+2.4*u*u if u else .7*(S-t)); go(z); c.at(.4,z,(.05*math.sin(t*17)+.02*math.sin(t*41))*sm(u/.3)); c.mood(2 if u>.05 else 0,.62*sm(u/.4),t); y0=z+2.6
        if not u: ln.set(wires(24,[(.4,y0)]))
        else: ln.set([[tuple(p) for p in catmull([(.4,-.27+i*.108,y0),(.4+a*.3*(1+math.sin(t*9+i)*.4),-.27+i*.108+b*.3,y0+h*.5),(.4+a*(1+math.sin(t*7+i)*.3),b*.8,y0+h)],14)] for i,(a,b,h) in enumerate(RR_)]+[[tuple(p) for p in catmull([(.4,-.27+i*.108,24),(.4+a*.2,-.27+i*.108,20),(.4+a*.7+.1*math.sin(t*8+i),b*.5,18.4+h)],14)] for i,(a,b,h) in enumerate(RR_)],.024,FRAY)
        zc=z-.35*sm(u/1.5)*0; rs=random.Random(3); sp_=min(1,u*1.4); bits([[(sx,-.12-.3*rs.random(),z+zz-.1),(sx+sg_*.12*rs.random(),-.35-.5*rs.random(),z+zz+.25+.9*sp_*rs.random())] for sx,sg_ in((-1.0,1),(1.8,-1)) for zz in(-.1,2.6) for _ in range(int(9*sp_)) if (rs.random()+t*7)%1<.7],.012,SPARK) if u>.25 else None; kk=.05*math.sin(t*50)*sm(u/.3); look((1.0+.35*math.sin(t*1.3)+kk*.6,-7.6+.9*sm(u/1.5),zc-2.6+kk),(.4+kk*.5,0,zc+1.7),50+6*sm(u/1.4),(.4,-.8,zc+1),3); return {}
    return tick
def springset():
    global SPX; H=shaft(5,xl=-1.62+.4,xr=1.62+.4,people=False); world(1.); sun(3.2,(38,16,-26),'#ffe4bd'); rack(.4-1.56,-1,0,H); rack(.4+1.56,1,0,H); c=Cab(4); c.e.scale=(.96,1,1); sp=Spring(c.e,CH2+.34); ln=Lines(); area((.4,-5,2.5),(.4,0,2.8),3,240,'#fff0d8',c.e); return c,sp,ln
def s_spring():
    c,sp,ln=springset(); pf=Puffs(12)
    def tick(t):
        P=q_('spring',[.9,2.4]); z=6.6-.55*(3.5-t); go(z); k=sm((t-.15)/.45); drop=(1-k)*1.6; b=mx(.0,.42,sm((t-P[1]+.1)/.35)); dip=.10*math.exp(-max(0,t-.6)*5)*math.sin(max(0,t-.6)*17); gd=.16*math.exp(-max(0,t-P[1]-.12)*4)*math.sin(max(0,t-P[1]-.12)*13); z=z-dip+gd*.6; c.at(.4,z); c.mood(0 if t<.6 or t>1.05 else 5,0,t,0,max(0,math.exp(-(t-.6)*9)*(t>.6))*.6); pf.burst(t-.6,(.4,-.4,z+2.75),(1.9,.5,.4),.15,.6); kk=kick(t,.6,.12)+kick(t,P[1]+.12,.04); sp.z=CH2+.34+drop; sp.set(b+.02*math.exp(-max(0,t-P[1]-.3)*6)*math.sin(t*40)*(t>P[1])); ln.set([[(.4+(i-2.5)*.03,-.1+i*.04,z+sp.z+b+.02),(.4+(i-2.5)*.03,-.1+i*.04,z+9)] for i in range(6)],.02); look((mx(1.5,.8,sm(t/4)),mx(-7.4,-6.5,sm(t/4)),z+3.7+kk),(.4,0,z+2.35+kk),42,(.4,-.2,z+2.9),2.6); return {'s':V((.4,-.2,z+sp.z+b))}
    return tick
def s_snap():                                                                     # the rope lets go, the spring starts to open
    c,sp,ln=springset()
    def tick(t):
        C=q_('snap',[.35])[0]; f=max(0,t-C); z=6.6+.55*min(t,C)-1.1*f*f; go(z); b=.42-.36*sm((t-C-.3)/.45)+.03*math.sin(f*38)*math.exp(-f*5)*(f>0); c.at(.4,z,.03*math.sin(t*19)*sm(f/.3)); c.mood(0 if t<C else 2,.45*sm(f/.35),t); sp.set(b); y0=z+sp.z+b+.02
        if t<C: vb=.02*math.sin(t*90)*sm(t/C); ln.set([[(.4+(i-2.5)*.03,-.1+i*.04,y0),(.4+(i-2.5)*.03+vb,-.1+i*.04,y0+1.2),(.4+(i-2.5)*.03,-.1+i*.04,z+9)] for i in range(6)],.02)
        else: k=min(1,f*4); wv=.12*math.sin(f*24)*math.exp(-f*3); ln.set([[tuple(p) for p in catmull([(.4+(i-2.5)*.03,-.1+i*.04,y0),(.4+(i-2.5)*.09+wv*.5,-.12+i*.03,y0+.45),(.4+(i-2.5)*(.04+.24*k)+wv,-.2+i*.02,y0+.85-.35*k+.03*i)],14)] for i in range(6)],.02,FRAY); ln2.set([[tuple(p) for p in catmull([(.4+(i-2.5)*.03,-.1+i*.04,z+9+6*f),(.4+wv*3,-.1+i*.04,z+5+7*f),(.4+(i-2.5)*.16-wv*4,-.1+i*.04,z+3.6+9*f+.05*i)],14)] for i in range(6)],.02,FRAY)
        kk=kick(t,C,.12); look((mx(1.0,.7,sm(t))+kk,-6.7+.5*sm(f/.8),z+3.5+.2*f+kk),(.4,0,z+2.45),42,(.4,-.3,z+2.6),2.6); return {}
    ln2=Lines(); return tick
def s_teeth():                                                                    # slow motion, close: the end slides out and bites
    c,sp,ln=springset(); D=[V((R.uniform(.2,1.3),R.uniform(-1.6,.3),R.uniform(-.9,1.6))) for _ in range(170)]; pf=Puffs(8,'#b9a890'); area((1.2,-2.2,3.4),(1.8,0,2.8),.8,70,'#ffe9c8',c.e)
    def tick(t):
        K=q_('teeth',[1.08])[0]; f=t-K; dn=.75*(min(0,f)); z=6.02-dn if f<0 else 6.02+.045*math.exp(-f*9)*math.sin(f*46); b=.42*(1-sm(t/(K*.55)))*0+(.30*(1-sm(t/K)) if f<0 else 0); c.at(.4,z,kick(t,K,.012,60,8)); c.mood(2 if f<0 else 4,.4,t); sp.set(b); go(z)
        if f>=0:
            v=f; bits([[V((1.86-p.x*(v+j*.03)*2.2,-.16+p.y*(v+j*.018)*1.6,z+sp.z+p.z*(v+j*.018)*1.9-2.6*(v+j*.018)**2)) for j in(0,1)] for p in D],.0042*max(0,1-v/.8)+.0004,SPARK) if v<.8 else None
        pf.burst(f,(1.9,.1,z+sp.z-.1),(.3,.2,.4),.055,.6); kk=kick(t,K,.055,70,7); k=sm(t/K); y=z+sp.z if f<0 else 6.02+sp.z
        look((mx(1.05,1.22,k)+kk,mx(-3.0,-2.35,k),y+mx(.62,.42,k)+kk),(1.52+kk*.6,0,y+.02+kk),36,(1.75,-.18,y),1.6); return {'e':V((1.8,-.2,y))}
    return tick
def s_caught():                                                                   # stopped: a thump, a silence, then everyone cheers
    c,sp,ln=springset(); D=[V((R.uniform(-1,1),R.uniform(-1.6,.2),R.uniform(-.1,1.8))) for _ in range(80)]; pf=Puffs(16)
    def tick(t):
        S=q_('caught',[.9])[0]; z=6.0+.05*math.exp(-t*8)*math.sin(t*42); c.at(.4,z,.02*math.exp(-t*6)*math.sin(t*31)); c.mood(4 if t<.3 else 5 if t<S else 3,0,t,0,math.exp(-t*7)); sp.set(0); y0=z+sp.z+.02; wv=.05*math.sin(t*9)*math.exp(-t*2)
        ln.set([[tuple(p) for p in catmull([(.4+(i-2.5)*.03,-.1+i*.04,y0),(.4+(i-2.5)*.09,-.12+i*.03,y0+.4),(.4+(i-2.5)*.26+wv,-.2+i*.02,y0+.5+.03*i)],14)] for i in range(6)],.02,FRAY)
        if t<.45: bits([[V((.4+s*(1.45-abs(p.x)*(v+j*.02)*1.3),-.2+p.y*(v+j*.02)*1.2,z+sp.z+p.z*(v+j*.02)*1.3-3*(v+j*.02)**2)) for j in(0,1)] for v in[t+.12] for i,p in enumerate(D) for s in[1 if i%2 else -1]],.009*(1-t/.45)+.001,SPARK)
        pf.burst(t,(.4,1.0,z-.1),(2.0,.2,.5),.2,.9); kk=.09*math.exp(-t*7)*math.sin(t*60); k=sm(t/2.2); look((mx(1.0,.6,k)+kk,mx(-9.0,-8.0,k),z+2.7+kk),(.4,0,z+1.6+kk*.6),42,(.4,-.3,z+2.),2.6); return {}
    return tick
def s_safe():
    a=SRC.index('AX=Cut('); src=SRC[H0:H1]; exec(src.replace("sc=bpy.context.scene",""),globals()); A,B,Cx=globals()['AX'],globals()['AF'],globals()['AXE']; AXK=json.load(open(f'{HERE}/axe.json')); q=AXK[6]; AX.show('x6'); AF.show('x6f'); AXE.location=(q[0],.01,q[1]-.05); AXE.rotation_euler=(0,-q[2],0); R1.set([(0,.6,9.05),(.2,.5,9.5),(-.3,.32,9.8),(-.9,.1,9.6)],1,90)
    OW=Cut([f'ow{k}' for k in range(8)]+['owink'],1300,1500,1.12,LIFT); O.o.hide_render=True; WK=3.45; CX=[(c,rn,Cut([f'f{q}_2',f'f{q}_3'],760,1200,1.+.12*rn)) for c,q,rn,_,_ in CR]
    for c,rn,n in CX: n.o.location=c.o.location; c.o.hide_render=True
    def tick(t):
        y=5.85; LIFT.location=(0,0,y); spring(.02,y) if not SPR else None; ca=.42-t*.06; wk=WK<t<WK+.55; OW.show('owink' if wk else f'ow{int(t*12)%8}')
        for c,rn,n in CX: j=abs(math.sin(t*7.5+rn*9)); n.show(n.n[int(t*7+rn*9)%2]); n.o.rotation_euler=(-.16,.08*math.sin(t*5+rn*20),ca*.8); n.o.location[2]=.3*j; q=.92+.1*min(1,j*2.2); n.o.scale=(2-q,1,q)
        h=abs(math.sin(t*5.2)); OW.o.rotation_euler=(0,.05*math.sin(t*5.2),ca*.8); OW.o.location=(-.05,-.3,.05*h); OW.o.scale=(1.02-.03*h,1,.98+.04*h); k=sm((t-1.6)/1.); rr=mx(8.4,4.7,k); look((math.sin(ca)*rr,-math.cos(ca)*rr,y+mx(3.2,1.75,k)),(mx(.35,.0,k),0,y+mx(1.5,1.2,k)),43,(0,-.3,y+1.2),2.2); return {}
    return tick
def s_final():
    H=shaft(4,L=3.6,Rr=3.4); world(1.); city(55); sun(4.2,(50,8,-34),'#ffe0b4'); g=box((80,.1,60),COB,bev=0); g.rotation_euler=(-math.pi/2,0,0); g.location=(0,8,-.32); E,wh=motor(False,.42,H+1.65); c=Cab(4); w=weight(); rails(-1.55,.92,0,H); ln=Lines(); roofb=[box((3.6,3,.3),STONE,(-3.9,.5,H+.1),bev=0),box((3.4,3,.3),STONE,(4.6,.5,H+.1),bev=0)]; area((.4,-9,H),(.4,0,H-6),6,900,'#fff0d8')
    def tick(t):
        z=mx(1.2,8.4,.55*sm(t/5.2)+.45*t/5.2); wz=11.-(z-1.2); go(z,.42); c.at(-.32,z); c.e.scale=(.92,.92,.92); c.mood(3,0,t); w.location=(1.42,.2,wz); wh.rotation_euler=(0,z*1.05,0); ln.set(over(.42,H+1.65)+wires(H+1.65,[(-.53,z+2.45),(1.37,wz+1.2)])); k=sm(t/4.5); look((mx(1.0,2.8,k),mx(-15,-27,k),mx(6,8.6,k)),(.45,0,mx(4.6,7.9,k)),42,(0,-.8,6),5); return {'t':V((.45,0,H+4.4))}
    return tick
SETS_DEF=dict(strain=s_strain,pull=s_pull,heavy=s_heavy,motor=s_motor,balance=s_balance,swing=s_swing,rails=s_rails,six=s_six,fall=s_fall,spring=s_spring,snap=s_snap,teeth=s_teeth,caught=s_caught,safe=s_safe,final=s_final)
exec(SRC[H2:H4]); import time
from bpy_extras.object_utils import world_to_camera_view as wcv
def run():
    global NOW
    for name,t,i in JOBS:
        f=f'{OUT}/{i:04d}.jpg'
        if os.path.exists(f): continue
        a=time.time()
        if NOW is None or NOW[0]!=name:
            if NOW: bpy.data.collections.remove(NOW[2]); bpy.data.orphans_purge(do_recursive=True) if False else None; FXO.clear(); MATS.clear()
            tk=mk(name); NOW=(name,tk,COL)
        for o in FXO: d=o.data; bpy.data.objects.remove(o); bpy.data.curves.remove(d)
        FXO.clear(); wipe=lambda: ([(lambda d:(bpy.data.objects.remove(o),bpy.data.curves.remove(d)))(o.data) for o in FXO],FXO.clear())
        dt=1/30; K=[]
        for q in(max(0,t-dt),t+dt,t):
            wipe(); P=NOW[1](q); K.append({o.name:(tuple(o.location),tuple(o.rotation_euler),tuple(o.scale)) for o in [*COL.objects,CAM]})
        far=lambda a,b: math.dist(a,b)>4                                          # parked objects jump far away: never smear those
        for o in [*COL.objects,CAM]:
            A,B,C_=(k.get(o.name) for k in K)
            if A is None or B is None or (A==C_ and B==C_) or far(A[0],C_[0]) or far(B[0],C_[0]): continue
            for fr,v in((9,A),(11,B),(10,C_)): o.location,o.rotation_euler,o.scale=v; [o.keyframe_insert(p,frame=fr) for p in('location','rotation_euler','scale')]
        sc.frame_set(10); bpy.context.view_layer.update(); json.dump({k:(lambda q:[q.x,1-q.y])(wcv(sc,CAM,v)) for k,v in P.items()},open(f'{OUT}/{i:04d}.json','w')); sc.render.filepath=f; bpy.ops.render.render(write_still=True); [o.animation_data_clear() for o in [*COL.objects,CAM] if o.animation_data]; print('FRAME',i,name,round(time.time()-a,1),'s',flush=True)
sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.55; run()
