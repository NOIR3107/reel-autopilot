import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../kit/kit.py')).read())
# ================= small tools
TAU=2*math.pi
class Spr: # a small flat drawing: fish, crab, gull, hat
    def __init__(s,names,w,h,k=1.,rz=0.): s.c=Cut(names,w,h,k); s.o=s.c.o; s.rz=rz; s.n=names; s.o.location=OFF
    def at(s,p,name=None,ry=0.,flip=1,k=1.):
        if name: s.c.show(name)
        s.o.location=p; s.o.rotation_euler=(0,ry,s.rz); s.o.scale=(flip*k,1,k)
def tumble(a,t,name,c,ang,hc=.66,sq=0.): # a character turning in the air round the middle of the body, at c
    if name: a.c.show(name)
    a.o.location=V(c)-V((math.sin(ang)*hc,0,math.cos(ang)*hc)); a.o.rotation_euler=(0,ang,a.rz); a.o.scale=(1-sq,1,1+sq)
arc=lambda k,a,b,h:V(a)+(V(b)-V(a))*k+V((0,0,4*h*k*(1-k)))
_ic=bmesh.new(); bmesh.ops.create_icosphere(_ic,subdivisions=2,radius=1); ICV=np.array([v.co[:] for v in _ic.verts]); ICF=np.array([[v.index for v in q.verts] for q in _ic.faces]); _ic.free()
def blobs(P,s,mat,name='blobs'): P=np.asarray(P,float); n=len(P); return mesh((P[:,None]+np.asarray(s)[:,None,None]*ICV[None]).reshape(-1,3),(ICF[None]+np.arange(n)[:,None,None]*len(ICV)).reshape(-1,3),mat,name)
def coins(P,Nn,r,mat): # flat discs at P facing Nn
    P=np.asarray(P,float); Nn=np.asarray(Nn,float); Nn=Nn/np.linalg.norm(Nn,axis=1,keepdims=True); a=np.cross(Nn,[.31,.2,.93]); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(Nn,a); k=12; q=np.arange(k)/k*TAU; ring=(np.cos(q)[None,:,None]*a[:,None]+np.sin(q)[None,:,None]*b[:,None])*r; h=Nn[:,None]*r*.13; n=len(P)
    v=np.concatenate([P[:,None]+ring+h,P[:,None]+ring-h,(P+h[:,0])[:,None],(P-h[:,0])[:,None]],1); i=np.arange(k); j=(i+1)%k; f=np.concatenate([np.stack([i,j,j*0+2*k],1),np.stack([j+k,i+k,i*0+2*k+1],1),np.stack([i+k,j+k,j],1),np.stack([i+k,j,i],1)]); return mesh(v.reshape(-1,3),(f[None]+np.arange(n)[:,None,None]*(2*k+2)).reshape(-1,3),mat,'coins',smooth=False)
m=N('gold'); m.b.inputs['Base Color'].default_value=hexc('#ffc02e'); m.b.inputs['Metallic'].default_value=.85; m.b.inputs['Roughness'].default_value=.22; m.b.inputs['Emission Color'].default_value=hexc('#ffae1a'); m.b.inputs['Emission Strength'].default_value=.35; GOLD=m.m
class Chest: # the treasure chest on one handle, lid open by `lid`, heaped with coins
    def __init__(s,k=1.,lid=.0,heap=170):
        s.p=Prop('treasure_chest',None,k); s.k=k; s.l=next(o for o in s.p.p if 'lid' in o.name); s.m0=s.l.matrix_basis.copy(); s.lid(lid); g=np.random.default_rng(5); x=g.uniform(-.4,.4,heap); y=g.uniform(-.19,.19,heap); z=.33+.2*(1-(x/.46)**2)*(1-(y/.27)**2)-.05*g.random(heap); o=coins(np.stack([x,y,z],1),np.stack([g.normal(0,.5,heap),g.normal(0,.5,heap)-.3,np.ones(heap)],1),.045,GOLD); o.parent=s.p.e; s.heap=o
    def lid(s,a): h=Matrix.Translation((0,.25,.42)); s.l.matrix_basis=h@Matrix.Rotation(-a,4,'X')@h.inverted()@s.m0
    def at(s,p,r=(0,0,0)): s.p.at(p,r)
class Loose: # broken wood and coins that fly, land on the deck or go down the hole
    def __init__(s,P,Vv,t0): s.P,s.V,s.t0=np.array(P,float),np.array(Vv,float),np.asarray(t0,float)
    def at(s,t,gz=9.8):
        u=np.maximum(0,t-s.t0)[:,None]; z0=s.P[:,2:]; vz=s.V[:,2:]; land=(vz+np.sqrt(np.maximum(0,vz**2+2*gz*(z0+.0))))/gz; q=s.P+s.V*land; inh=((np.abs(q[:,0])<.55)&(np.abs(q[:,1])<.45))[:,None]; k=np.where(inh,u,np.minimum(u,land)); out=s.P+s.V*k; out[:,2:]=z0+vz*k-.5*gz*k*k; b=np.maximum(0,u-land)*(~inh); out[:,2:]+=np.where(b>0,.12*np.abs(np.sin(b*13))*np.exp(-b*6),0); return out,k,(t>=s.t0)
# ================= the boat on the open sea
SZ=-.62; HX,HY=.54,.43
hw=lambda y:1.66*(1-np.clip((np.asarray(y,float)-.6)/8.2,0,1)**2.1)+.05
def sweep(ys,xs,zs,w,h,mat): # a long bent board along the boat, grain along its length
    v=[]; n=len(ys)
    for x,y,z in zip(xs,ys,zs): v+=[(y,-(x-w/2),z-h/2),(y,-(x+w/2),z-h/2),(y,-(x+w/2),z+h/2),(y,-(x-w/2),z+h/2)]
    f=[(4*i+a,4*i+(a+1)%4,4*i+4+(a+1)%4,4*i+4+a) for i in range(n-1) for a in range(4)]+[(3,2,1,0),(4*n-4,4*n-3,4*n-2,4*n-1)]; o=mesh(np.array(v,float),np.array(f),mat,'board',smooth=False); o.rotation_euler=(0,0,math.pi/2); return o
DECK=wood('deck','#5a3d24','#a87c4c','#d9b27a',.55,.5); NEWW=wood('new','#a8783f','#e0b873','#f6dca0',.55,.15)
def seamat():
    M_=water(False)
    for n in M_.node_tree.nodes:
        if n.type=='VALTORGB' and len(n.color_ramp.elements)==2 and n.color_ramp.elements[0].color[2]<.05 and n.color_ramp.elements[1].color[0]<.2 and n.color_ramp.elements[1].color[0]>.005: n.color_ramp.elements[0].color=hexc('#07333f'); n.color_ramp.elements[1].color=hexc('#1f7f8c')
    return M_
class Sea:
    def __init__(s): ys=np.concatenate([np.linspace(-9,12,190)[:-1],np.linspace(12,70,90)[:-1],np.linspace(70,520,50)]); U,s.Y=np.meshgrid(np.linspace(-1,1,210),ys); s.X=U*(9+(s.Y+9)*.75); s.m=seamat(); s.e=bpy.data.objects.new('world',None); COL.objects.link(s.e); s.o=grid(s.X,s.Y,s.X*0,s.m,'sea',foam=s.X*0); s.o.parent=s.e; s.co=np.stack([s.X,s.Y,s.X*0],-1).reshape(-1,3).astype(np.float32); s.far=ss(s.Y,8,60); s.hull=np.abs(s.X)-hw(s.Y); s.maps=[(n,n.inputs['Scale'].default_value[1]) for n in s.m.node_tree.nodes if n.type=='MAPPING']
    def at(s,t,churn=0.):
        X,Y=s.X,s.Y; a=fbm(X*.3+t*.25,Y*.42+t*.55,3,4)-.5; b=fbm(X*1.2-t*.3,Y*1.5+t*.8,9,4)-.5; inb=ss(-s.hull,-.3,.1)*(Y<9)*(Y>-6); Z=SZ+(a*(.75+1.6*s.far)+b*.2)*(1-.8*inb)+.36*inb; foam=.62*ss(a+.35*b,.13,.27)+.55*np.exp(-((s.hull-.12)/.2)**2)*(Y<9)*(.6+b*1.6)
        r=np.hypot(X,Y); Z=Z+churn*inb*(.16*np.sin(r*13-t*16)*np.exp(-r*1.2)+b*.3); foam=foam+churn*np.exp(-(r/.6)**2)*.9; s.co[:,2]=Z.ravel(); me=s.o.data; me.vertices.foreach_set('co',s.co.ravel()); me.attributes['foam'].data.foreach_set('value',foam.ravel().astype(np.float32)); me.update(); [setattr(n.inputs['Location'],'default_value',(0,k*.35*t,0)) for n,k in s.maps]
        s.e.rotation_euler=(.012*math.sin(t*1.3+1),.034*math.sin(t*1.75),0); s.e.location.z=.07*math.sin(t*1.5)
def sailmat():
    m=N('sail'); c=m.n('NewGeometry'); x=m.n('SeparateXYZ'); m.l(c.outputs['Position'],x.inputs[0]); w=m.math('GREATER_THAN',m.math('SINE',m.math('MULTIPLY',x.outputs[0],7.2),0),.1); n=m.noise(c.outputs['Position'],1.8,8,.7); k=m.mixc(w,hexc('#f0e4c8'),hexc('#c4533a')); m.l(m.mixc(.5,k,m.ramp(n,[(.3,'#9a8a70'),(.62,'#ffffff')]),'MULTIPLY'),m.b.inputs['Base Color']); m.b.inputs['Roughness'].default_value=.9; m.bump(m.noise(c.outputs['Position'],90,3,.7),.3,.004); return m.m
def boat(state='open',near=True): # state: whole (breaks in the shot), open, patched (breaks in the shot)
    B_={}; rr=random.Random(12); HP=[]; SP=[]; n=0
    def board(x,a,b,z=-.03,mat=DECK,w=.193,rz=0.): return box((b-a,w,.06),mat,(x,(a+b)/2,z),(0,0,math.pi/2+rz),bev=.008)
    for i in range(-8,9):
        x=i*.2; ye=.6+8.2*max(0,1-(abs(x)+.08)/1.66)**(1/2.1); y=-7-rr.random()*2; inh=abs(x)<HX-.04
        while y<ye:
            L=rr.uniform(1.9,2.9); a,b=y,y+L; b=HY+.9 if inh and -HY-.3<b<HY+.3 else b; b=min(ye,b-.012); y=b+.012
            if b-a<.05: continue
            if inh and a<HY and b>-HY:
                lo,hi=-HY-rr.uniform(0,.13),HY+rr.uniform(0,.13); board(x,a,lo); board(x,hi,b)
                if state=='whole' and not any(abs(h['x']-x)<.01 for h in HP):
                    q=rr.uniform(-.1,.1); HP+=[dict(o=board(x,lo+.004,q),x=x,y=(lo+q)/2),dict(o=board(x,q+.004,hi),x=x,y=(hi+q)/2)]
                for e,s_ in((lo,1),(hi,-1)): SP+=[beam((x+d,e,-.03),(x+d*.8+rr.uniform(-.02,.02),e+s_*rr.uniform(.05,.17),-.03-rr.uniform(-.03,.07)),.035,.03,NEWW,.004) for d in(-.06,0,.06)]
            else: board(x,a,b)
    if state=='patched':
        for x,rz in((-.42,.06),(-.2,-.05),(.03,.03),(.25,-.08),(.45,.05)): HP.append(dict(o=board(x,-.62,.6,.03,NEWW,.215,rz),x=x,y=0)); [blobs([(x+rz*0+dx,e,.066)],[.014],IRON) for e in(-.55,.53) for dx in(-.05,.05)]
    hide(SP,state!='open'); B_['spl']=SP; g=R
    for h in HP: h.update(h=h['o'].location.copy(),re=h['o'].rotation_euler.copy(),v=V((h['x']*3.4+g.uniform(-.9,.9),h['y']*2.6-g.uniform(.4,2.4),g.uniform(2.6,5.6))),s=V((g.uniform(-9,9),g.uniform(-9,9),g.uniform(-5,5))))
    if state=='patched': [setattr(h['v'],'y',-g.uniform(1.7,3.4)) for h in HP]
    B_['hp']=HP
    for a,b in(((-.75,-HY-.17),(.75,-HY-.17)),((-.75,HY+.17),(.75,HY+.17)),((-HX-.13,-.6),(-HX-.13,.6)),((HX+.13,-.6),(HX+.13,.6))): beam((*a,-.42),(*b,-.42),.05,.7,OLD)
    bulb((0,-.35,-.08),7,'#a8f4ee',.12); ys=np.linspace(-7.5,8.7,46)
    for sd in(-1,1):
        for z,w in((.1,.05),(.3,.05),(-.12,.06),(-.34,.06)): sweep(ys,sd*(hw(ys)+.06+.06*z),ys*0+z+.1*ss(ys,3,9),w,.19,OAK if z>.2 else paint_)
        sweep(ys,sd*(hw(ys)+.07),ys*0+.45+.1*ss(ys,3,9),.17,.06,DECK); [box((.08,.09,.46),OLD,(sd*(float(hw(y))-.0),y,.21)) for y in np.arange(-6.4,7.6,1.05)]
        for k in range(3): rod((sd*float(hw(2.8+k*.4)),2.8+k*.4,.45),(0,3.5,6.9),.013,ROPE)
        curve([[V((sd*float(hw(2.8+k*.4)),2.8+k*.4,.45)).lerp(V((0,3.5,6.9)),q) for k in range(3)] for q in np.linspace(.06,.8,17)],.008,ROPE)
    lathe([(.14,-.1),(.13,2),(.1,7.4),(0,7.42)],PINE,(0,3.5,0),seg=20); [lathe([(.147,0),(.15,.03),(.147,.06)],IRON,(0,3.5,z),seg=20) for z in(.5,1.6,2.25)]; beam((-1.62,3.38,5.15),(1.62,3.38,5.15),.1,.1,PINE); beam((-1.5,3.38,2.35),(1.5,3.38,2.35),.09,.09,PINE); rod((0,8.4,.5),(0,3.5,6.9),.012,ROPE); beam((0,7.6,.45),(0,10.4,1.15),.12,.12,PINE); SM=sailmat()
    lan=Prop('Lantern_01',None,1.5)
    if near: # things that live on the deck
        c=Prop('wooden_crate_01',None,CK); c.at((1.16,1.75,0),(0,0,.12)); c=Prop('wooden_crate_01',None,CK); c.at((1.2,1.72,CK*CH),(0,0,-.16)); w=Prop('wine_barrel_01',None,.82); w.at((-1.17,2.15,0),(0,0,.6)); w=Prop('wine_barrel_01',None,.72); w.at((-.72,2.75,0),(0,0,2)); [curve([[(-1.12+(.22-.012*i)*math.cos(q),1.38+(.22-.012*i)*math.sin(q),.03+.045*i) for q in np.linspace(0,TAU,30)]],.024,ROPE) for i in range(5)]
    SEA=Sea(); U,V2=np.meshgrid(np.linspace(-1,1,40),np.linspace(0,1,30)); SV=[Spr(['gull0','gull1','gull2'],600,440,.9) for _ in range(4)]
    B_.update(sea=SEA)
    def amb(t,churn=0.,scare=None):
        SEA.at(t,churn); bl=.5+.1*math.sin(t*1.9); cloth_grid(U*(1.52-.12*np.sin(V2*np.pi)),3.33-bl*np.sin(V2*np.pi)*(1-U**2*.7)-.05*np.sin(U*9+t*7)*V2,2.4+V2*2.72+.05*np.sin(U*5+t*5)*(1-V2),SM); q=.22*math.sin(t*1.75+.6); lan.at((-.62+.3*math.sin(q),3.3,1.78+.3*(1-math.cos(q))),(0,-q,0)); TMPC.append(curve([[(-.62,3.38,2.33),(-.62+.3*math.sin(q),3.3,2.2)]],.007,ROPE))
        for i,g_ in enumerate(SV): a=t*(1.4 if scare is None or t<scare else 4)+i*1.9; u=0 if scare is None else max(0,t-scare); g_.at((-2.6+i*1.75+.35*math.sin(t*.9+i)+u*(i-1.4)*1.6,7+i*1.6-u,2.9+.45*i%1.3+.15*math.sin(t*2+i)+u*1.9),f'gull{int(a*3)%3}',.1*math.sin(t+i))
    B_['amb']=amb; global EXP; EXP=.32; sky('kloofendal_48d_partly_cloudy_puresky',.8,.6,((-.62,-.62,.62),4.2,'#ffe2b4',.012)); far=SEA.e
    s_=Prop('dutch_ship_large_01',None,.8); s_.at((-13.5,92,SZ-.2),(0,0,.35)); s_.e.parent=far; CL=scanned('cliff','rocky_terrain_02',.045,'#d8c8a4',.55,1.,0.,True); X,Y=np.meshgrid(np.linspace(-150,150,240),np.linspace(125,260,80)); Zz=-6+62*ss(fbm(X*.022+4.3,Y*.02,5,6),.42,.86)*ss(Y,125,150)+(fbm(X*.11,Y*.11,8,5)-.5)*9; L=grid(X,Y,Zz,CL,'island'); L.parent=far; hz=mistmat('#dcebf0',.26,.5); [setattr(card((x,y,z),w,h,hz),'parent',far) for x,y,z,w,h in((-30,118,14.5,150,26),(50,121,18.5,170,34))]
    return B_
paint_=paintmat('hullpaint','#1f8a80',.45,0,.2,.5); CK,CH=1.3,.34
def smash(B_,t,t0): # the hole opens at t0
    hide(B_['spl'],t<t0)
    for h in B_['hp']:
        u=t-t0; o=h['o']
        if u<=0: o.location=h['h']; o.rotation_euler=h['re']; continue
        vz=h['v'].z; land=(vz+math.sqrt(vz*vz))/9.8; q=h['h']+h['v']*land; inh=abs(q.x)<HX and abs(q.y)<HY; k=u if inh else min(u,land); fx,fy=(h['s'].x,h['s'].y) if inh else [round(q_*land/math.pi)*math.pi/land for q_ in(h['s'].x,h['s'].y)]; p=h['h']+h['v']*k; p.z+=-4.9*k*k; b=max(0,u-land)*(not inh); p.z+=.1*abs(math.sin(b*12))*math.exp(-b*6)+(.05 if b else 0); o.location=OFF if p.z<-1. else p; o.rotation_euler=(h['re'].x+fx*k,h['re'].y+fy*k,h['re'].z+h['s'].z*k)
def seaspray(): # clean white water in place of the river's mud
    b=SPM.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=hexc('#e9f8fb'); b.inputs['Emission Color'].default_value=hexc('#c6e4ec')
seaspray()
def chair(p,k=1.): # a striped deck chair on one handle
    e=bpy.data.objects.new('chair',None); COL.objects.link(e); e.location=p
    for s in(-1,1): beam((s*.36,-.42,0),(s*.36,.38,.98),.05,.06,PINE,parent=e); beam((s*.31,.42,0),(s*.31,-.4,.5),.05,.06,PINE,parent=e); beam((s*.41,-.34,.52),(s*.41,.2,.6),.07,.04,PINE,parent=e)
    for a in((-.42,.03),(.38,.98)): beam((-.38,*a),(.38,*a),.05,.05,PINE,parent=e)
    U,V_=np.meshgrid(np.linspace(-1,1,12),np.linspace(0,1,24)); o=grid(U*.31,-.38+.74*V_,.36+.62*V_-.2*np.sin(V_*np.pi),SCL,'seat'); o.parent=e; return e
SCL=sailmat()
def cap_fly(o,t,t0,p,v): u=t-t0; o.at(V(p)+V(v)*u+V((0,0,-3.2*u*u)) if u>=0 else OFF,None,u*4)
# ================= the bottom of the sea: a dry set in blue haze, the haze and light shafts are mixed in by distance
BUB=[]
def bubmat():
    m=N('bub'); w=m.n('LayerWeight'); w.inputs[0].default_value=.38; e=m.n('Emission'); e.inputs[0].default_value=hexc('#d8fbff'); e.inputs[1].default_value=1.5; t=m.n('BsdfTransparent'); t.inputs[0].default_value=(.86,.97,1,1); x=m.n('MixShader'); m.l(m.math('MULTIPLY',w.outputs[1],.85),x.inputs[0]); m.l(t.outputs[0],x.inputs[1]); m.l(e.outputs[0],x.inputs[2]); m.l(x.outputs[0],m.t.nodes['Material Output'].inputs[0]); return m.m
class Bub: # bubbles: n of them from c(t) between on and off
    def __init__(s,c,n,on=-9,off=99,sz=(.012,.05),sp=.12,up=1.5,once=None,life=2.6): g=rng; s.c=c if callable(c) else (lambda t,c=c:c); s.b=g.random(n); s.n,s.on,s.off,s.once,s.life,s.up=n,on,off,once,life,up; s.p=g.normal(size=(n,3))*sp; s.s=sz[0]+(sz[1]-sz[0])*g.random(n)**2.5; s.f=g.random(n)*6; BUB.append(s)
    def at(s,t):
        if s.once is not None: bt=np.full(s.n,s.once)+s.b*.12
        else: bt=t-((t-s.b*s.life)%s.life)
        a=t-bt; ok=(a>=0)&(a<s.life)&(bt>=s.on)&(bt<s.off); c=np.array([s.c(float(q)) for q in bt]); v=s.up*(.6+9*s.s); z=v*a if s.once is None else v*a+s.p[:,2]*3*(1-np.exp(-a*4)); sc=(1-np.exp(-a*6)) if s.once is not None else .4+.6*np.minimum(1,a*3); return np.stack([c[:,0]+s.p[:,0]*(1+3*sc)+.05*np.sin(a*5+s.f),c[:,1]+s.p[:,1],c[:,2]+z],1)[ok],(s.s*np.minimum(1,.4+a*4))[ok]
def sandmat():
    m=N('sand'); q=flat(m,'coast_sand_01',.42); g=m.n('NewGeometry'); mp=m.n('Mapping'); m.l(g.outputs['Position'],mp.inputs[0]); w=m.noise(mp.outputs[0],1.1,3,.5); d=m.n('VectorMath',operation='ADD'); cn=m.n('TexNoise'); cn.inputs['Scale'].default_value=.9; m.l(mp.outputs[0],cn.inputs['Vector']); m.l(mp.outputs[0],d.inputs[0]); m.l(cn.outputs[1],d.inputs[1]); v=m.n('TexVoronoi',feature='DISTANCE_TO_EDGE'); v.inputs['Scale'].default_value=2.7; m.l(d.outputs[0],v.inputs['Vector']); c=m.math('POWER',m.math('SUBTRACT',1.,rng01(m,v.outputs['Distance'],0.,.17)),2.); base=m.mixc(.6,q['diff'],hexc('#ffecc8'),'MULTIPLY'); m.l(m.mixc(1.,base,m.mixc(c,(.85,.88,.88,1),(1.9,2.,1.85,1)),'MULTIPLY'),m.b.inputs['Base Color']); m.b.inputs['Roughness'].default_value=.95; m.l(m.math('MULTIPLY',c,.16),m.b.inputs['Emission Strength']); m.b.inputs['Emission Color'].default_value=hexc('#d9fff0'); m.bump(q['disp'],1.,.05); return m.m,mp
SANDZ=lambda x,y:(fbm(x*.3+2,y*.3,4,4)-.5)*.5*ss(np.hypot(x,y),1.4,5)+.018*np.sin(y*11+3*fbm(x*.9,y*.9,7,3)*3+x*.8)+2.6*ss(np.abs(x),5,16)*fbm(x*.13,y*.13,9,4)
sz1=lambda x,y:float(SANDZ(np.array([x*1.]),np.array([y*1.]))[0])
def floor(kelp=True):
    global EXP; EXP=.55; F_={}; wd=bpy.data.worlds.new('sea'); sc.world=wd; wd.use_nodes=True; b=wd.node_tree.nodes['Background']; b.inputs[0].default_value=(.2,.52,.62,1); b.inputs[1].default_value=.75; l=bpy.data.lights.new('sun','SUN'); l.energy=3.4; l.color=(.86,1.,.95); l.angle=.12; o=bpy.data.objects.new('sun',l); COL.objects.link(o); o.rotation_euler=(-V((-.35,-.62,.9))).to_track_quat('-Z','Y').to_euler()
    f=lambda a,b,n:np.linspace(a,b,n); X,Y=np.meshgrid(np.concatenate([f(-24,-4,60)[:-1],f(-4,4,150),f(4,24,60)[1:]]),np.concatenate([f(-7,5,220)[:-1],f(5,60,120)])); SM,mp=sandmat(); grid(X,Y,SANDZ(X,Y),SM,'sand'); rr=random.Random(21); Bo=lambda x,y,k,rz,z=-.12:Prop('namaqualand_boulder_02',None,k).at((x,y,sz1(x,y)+z),(0,0,rz))
    for x,y,k,rz in((-2.7,3.1,1.15,.4),(3.1,4.4,1.5,2.),(-4.6,8.2,2.2,1.1),(5.2,9.5,2.4,.3),(-1.6,12.5,1.6,2.6)): Bo(x,y,k,rz)
    for i in range(46):
        y=rr.uniform(-1.5,17); x=rr.choice([-1,1])*rr.uniform(1.75+max(0,y)*.05,3+y*.35+1.5); put('rock_moss_set_02',(x,y,sz1(x,y)-.05),rr.uniform(.12,.5),rr=rr)
    wk=Prop('ship_pinnace',None,.62); wk.at((5.4,27,-1.9),(.12,.5,2.5)); cols=[paintmat(f'spo{i}',c,.75,0,0,.2) for i,c in enumerate(('#ff7a3c','#e4508a','#8a5ad0','#ffc23a'))]
    for cx_,cy,n,c in((-1.75,1.9,7,0),(1.95,2.5,8,1),(-2.3,.7,5,2),(2.2,.9,5,3),(-2.9,4.6,9,1),(3.2,3.2,7,0),(1.5,5.6,8,2),(-1.2,6.4,8,3)): # tube sponges
        for i in range(n): r=rr.uniform(.05,.1); h=rr.uniform(.25,.75); a=rr.random()*TAU; d=rr.uniform(.05,.3); x,y=cx_+d*math.cos(a),cy+d*math.sin(a); lathe([(r*.8,-.1),(r,.0),(r*1.05,h*.6),(r*1.35,h),(r*1.2,h+.02),(r*.85,h-.03),(r*.7,h*.5),(0,h*.45)],cols[c],(x,y,sz1(x,y)),(rr.uniform(-.25,.25),rr.uniform(-.25,.25),0),16)
    KM=N('kelp'); u=KM.n('Attribute',attribute_name='h'); KM.l(KM.ramp(u.outputs['Fac'],[(0,'#2f4a1c'),(.6,'#6f8f2c'),(1,'#c0c84a')]),KM.b.inputs['Base Color']); KM.b.inputs['Roughness'].default_value=.5; KM=KM.m; g=np.random.default_rng(3); K=[]
    for cx_,cy,n,h in((-1.95,2.6,9,2.6),(2.25,1.9,8,2.2),(-3.1,1.6,8,3.2),(2.9,5.2,12,3.6),(-3.4,6.4,14,4.2),(.6,9.5,10,3.4),(-6,12,16,5),(6.5,13,16,5.5)): K+=[(cx_+g.normal()*.28,cy+g.normal()*.28,h*g.uniform(.55,1.1),g.random()*6,g.uniform(.04,.085)) for _ in range(n)]
    K=np.array(K); s8=np.linspace(0,1,15); base=np.array([sz1(x,y) for x,y in K[:,:2]]); q=np.concatenate([np.arange(len(K))[:,None]*30+np.array([[2*i,2*i+1,2*i+3,2*i+2]]) for i in range(14)])
    def kelps(t): h=K[:,2:3]*s8; w=K[:,4:5]*np.sin(np.pi*(.12+.88*s8))*(1+.35*np.sin(s8*30+K[:,3:4])); dx=.16*h*np.sin(t*1.1+K[:,3:4]*.4+h*1.3)+.05*h*np.sin(t*2.3+h*3); x=K[:,0:1]+dx; y=K[:,1:2]+.1*h*np.cos(t*.9+h*1.7+K[:,3:4]); tw=np.sin(h*2+K[:,3:4])*.7; v=np.stack([np.stack([x+e*w*np.cos(tw),y+e*w*np.sin(tw),base[:,None]+h*(1-.05*np.abs(np.sin(h)))],-1) for e in(-1,1)],2).reshape(-1,3); TMP.append(mesh(v,q,KM,'kelp',h=np.tile(np.repeat(s8,2),len(K))))
    FS=[Spr([f'fish_{c}{i}' for i in range(3)],440,340,k) for c,k in zip('oypbbyob',(.62,.5,.55,.6,.42,.42,.4,.5))]; BM=bubmat(); SK=N('speck'); SK.b.inputs['Emission Color'].default_value=hexc('#dffaf2'); SK.b.inputs['Emission Strength'].default_value=.9; SK=SK.m; SPK=rng.random((150,3))*[7,8,4.6]+[-3.5,-4,0]; SPS=.003+.007*rng.random(150)**3
    for x,y in((-1.7,2.6),(2.3,3.4),(-.6,6.5)): Bub((x,y,.1),16,sz=(.01,.035),sp=.06,life=3.4)
    # post: haze by distance, light shafts inside the haze
    H_=W*16//9; IM=bpy.data.images.new('haze',W,H_,float_buffer=True,alpha=False); IM.colorspace_settings.name='Non-Color'; vv,uu=np.meshgrid(np.linspace(0,1,H_),np.linspace(0,1,W),indexing='ij'); an=np.arctan2((uu-.72)*.5625,1.28-vv); fall=np.clip((vv-.12)/.9,0,1)**1.2
    vl=sc.view_layers[0]; vl.use_pass_mist=True; ms=wd.mist_settings; ms.start=0; ms.depth=60; ms.falloff='LINEAR'; ng=bpy.data.node_groups.new('post','CompositorNodeTree'); ng.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor'); nn=ng.nodes; lk=ng.links.new; rl=nn.new('CompositorNodeRLayers'); im=nn.new('CompositorNodeImage'); im.image=IM; go=nn.new('NodeGroupOutput')
    def mth(op,a,b): x=nn.new('ShaderNodeMath'); x.operation=op; [lk(v,x.inputs[i]) if hasattr(v,'links') else setattr(x.inputs[i],'default_value',v) for i,v in((0,a),(1,b))]; return x.outputs[0]
    def mixn(f,a,b,mode): x=nn.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=mode; I=[s for s in x.inputs if s.type=='RGBA']; fs=[s for s in x.inputs if s.type=='VALUE'][0]; lk(f,fs) if hasattr(f,'links') else setattr(fs,'default_value',f); [lk(v,s) if hasattr(v,'links') else setattr(s,'default_value',v) for v,s in((a,I[0]),(b,I[1]))]; return [s for s in x.outputs if s.type=='RGBA'][0]
    d=mth('MAXIMUM',mth('SUBTRACT',mth('MULTIPLY',rl.outputs['Mist'],60.),FOG0),0.); fg=mth('SUBTRACT',1.,mth('POWER',2.718,mth('MULTIPLY',d,-.075))); tc=mixn(1.,rl.outputs['Image'],(.78,1.,1.02,1),'MULTIPLY'); lk(mixn(fg,tc,im.outputs[0],'MIX'),go.inputs[0]); sc.compositing_node_group=ng; sc.render.use_compositing=True
    F_['fish']=FS
    def amb(t,scare=None):
        kelps(t); mp.inputs['Location'].default_value=(.16*math.sin(t*.7)+t*.1,t*.16,t*.0)
        for i,fs in enumerate(FS): sd=1 if i%2 else -1; sp=.45+.12*i%.5; x=(( i*1.37+sp*t+4)%8-4)*sd; u=max(0,t-scare) if scare is not None else 0; fs.at((x+sd*u*3.2,2.2+(i*1.3)%5.5,1.1+(i*.83)%2.6+.09*math.sin(t*2+i)+u*.5),f'{fs.n[0][:-1]}{int(t*(9+6*(u>0))+i)%3}',.08*math.sin(t*3+i),sd)
        p=[(b.at(t)) for b in BUB]; P=np.concatenate([a for a,_ in p]); S_=np.concatenate([b for _,b in p])
        if len(P): o=blobs(P,S_,BM); o.visible_shadow=False; TMP.append(o)
        q=SPK.copy(); q[:,0]+=.12*np.sin(t*.8+q[:,2]*3); q[:,2]=(q[:,2]-t*.07)%4.6; o=blobs(q,SPS,SK); o.visible_shadow=False; TMP.append(o)
        x=np.linspace(-1.6,1.6,500); tb=ss(fbm(x*11+t*.16,x*0+t*.22,3,4),.46,.78)*.75+ss(fbm(x*27-t*.1,x*0+t*.3,8,3),.5,.8)*.35; s=np.interp(an,x,tb)*fall; c=np.stack([.012+.085*vv**1.5,.105+.40*vv**1.35,.17+.44*vv**1.2,vv*0+1],-1); c[...,:3]+=s[...,None]*np.array([.20,.42,.40]); IM.pixels.foreach_set(c.astype(np.float32).ravel()); IM.update()
    F_['amb']=amb; return F_
FOG0=3.2
BRZ=metal('bronze','#b07a3c',.36,.9,.1,.2); CUTM=paintmat('cut','#ffd27a',.45,0,.1,.05)
def bell(): # a church bell with the front cut open, so we see the air inside
    o_=[(1.24,0),(1.27,.07),(1.2,.17),(1.06,.5),(.97,1.),(.91,1.55),(.82,1.9),(.6,2.12),(.28,2.22),(.02,2.24)]; i_=[(r-.1 if r>.3 else r*.6,max(0,z-.1 if z>1.5 else z)) for r,z in o_]; pr=o_+i_[::-1]; n=len(pr); an=np.linspace(math.radians(-90+52),math.radians(270-52),60); v=[(r*math.cos(a),r*math.sin(a),z) for a in an for r,z in pr]; f=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(59) for i in range(n-1)]+[(j*n+n-1,j*n,(j+1)*n,(j+1)*n+n-1) for j in range(59)]
    me=bpy.data.meshes.new('bell'); me.from_pydata(v,[],f+[tuple(range(n)),tuple(range(59*n,60*n))[::-1]]); me.update(); o=obj('bell',me,BRZ); me.materials.append(CUTM); [setattr(p,'use_smooth',True) for p in me.polygons]; [(setattr(p,'material_index',1),setattr(p,'use_smooth',False)) for p in me.polygons[-2:]]; m=o.modifiers.new('e','EDGE_SPLIT'); m.split_angle=math.radians(40); lathe([(.12,0),(.16,.05),(.1,.12)],BRZ,(0,0,2.2),parent=o,seg=24); curve([[(.16*math.cos(q),0,2.42+.16*math.sin(q)) for q in np.linspace(-.6,3.74,20)]],.045,BRZ,parent=o)
    for z in(.3,1.62): curve([[((r_:=float(np.interp(z,[p[1] for p in o_],[p[0] for p in o_])))*math.cos(a),r_*math.sin(a),z) for a in an]],.02,BRZ,parent=o)
    return o
def chain(top_,bot,n=26): # links between two points, once per frame
    a,b=V(top_),V(bot); P=[]; L=(b-a).length; k=max(2,int(L/.13)); d=(b-a)/k; up=V((1,0,0)) if abs(d.x)<.9*d.length else V((0,1,0)); s1=d.cross(up).normalized(); s2=d.cross(s1).normalized()
    for i in range(k): c=a+d*(i+.5); s_=s1 if i%2 else s2; P.append([c+d*.72*math.sin(q)+s_*.034*math.cos(q) for q in np.linspace(0,TAU,13)])
    TMPC.append(curve(P,.012,IRON,2)); return
def helmhose(t,a,b,sag=.3,n=26,r=.03,w=.06): # the air hose from a to b with a pulse of air running along it
    a,b=V(a),V(b); TMPC.append(curve([[a.lerp(b,k)+V((w*math.sin(k*9+t*5)*math.sin(k*math.pi),0,-sag*math.sin(k*math.pi))) for k in np.linspace(0,1,n)]],r,HOSE))
HOSE=paintmat('hose','#d8602c',.5,0,.2,.2)
MOUTH=lambda p,k=.94:V(p)+V((.03,-.03,.575*k*1.75))  # a standing Gus's mouth; the top of his helmet is .955*k*1.75
def candle(p): lathe([(.09,0),(.1,.01),(.03,.03)],BRASS,p,seg=20); w=lathe([(.042,0),(.045,.02),(.04,1.),(0,1.)],WAX,V(p)+V((0,0,.02)),seg=18); f=lathe([(0,0),(.03,.035),(.034,.06),(.018,.12),(0,.17)],glow('flame','#ffb43a',14),p,seg=14); return w,f
WAX=paintmat('wax','#f7ecd2',.5,0,.2,.05)
# ================= the shots
def s_hook(): # the chest goes through the deck
    HIT,SN=CUE; look((.25,-5.1,2.75),(0,.35,.72),45,(0,.3,.7),5.); B_=boat('whole'); C=Chest(1.02,.5); G_=Act(['g_shock0','g_shock1','g_dive0','g_dive1','g_han0','g_han1','g_han2'],(-.66,.85,.0),1.08); D=Act(['d_shock'],(.82,1.15,0),1.05); CP=Spr(['cap'],500,480,.94*1.08); g=rng; n=80; CO=Loose(np.stack([g.uniform(-.4,.4,n),g.uniform(-.2,.2,n),np.full(n,.12)],1),np.stack([g.normal(0,1.25,n),g.normal(-.5,1.1,n),g.uniform(2.6,6.6,n)],1),HIT+g.uniform(0,.12,n)); cs=g.normal(size=(n,3)); cw=g.uniform(6,16,n); PF=Puffs((0,-.1,.1),HIT,9,'b',.8,1.3,.9)
    Spray((0,0,-.3),5200,.75,-.4,6.6,(.3,.24,.2),.75,once=HIT+.08,size=1.25); Spray((0,0,-.35),1300,.95,-.5,3.4,(.3,.24,.1),.6,once=.98,size=1.); Spray((0,.1,-.3),1500,.5,-.2,2.2,(.3,.24,.1),.5,on=.35,off=.95)
    def tick(t):
        B_['amb'](t,.6*sg(t,HIT,HIT+.1)*(1-.6*sg(t,2,3)),HIT); smash(B_,t,HIT); z=mix(1.32,0,(t/HIT)**1.4) if t<HIT else -4.6*(t-HIT); C.at((0,0,z) if z>-1.6 else OFF,(.28,-.34+1.2*max(0,t-HIT),.2)); P,k,on=CO.at(t)
        if t>HIT: q=cs+0; a=(k[:,0]*cw)[:,None]; nn_=np.stack([np.sin(a[:,0]+cs[:,0]*3),cs[:,1]*.4,np.cos(a[:,0]+cs[:,0]*3)],1); rest=(t-CO.t0>k[:,0]+.02); nn_[rest]=[.08,-.1,1]; keep=on&(P[:,2]>-.8); P[:,2]+=.012; TMP.append(coins(P[keep],nn_[keep],.05,GOLD))
        PF.at(t); cap_fly(CP,t,HIT,(-.72,.84,1.2),(-.35,-.5,3.6)); D.at(t,'d_shock',(0,0,.25*math.sin(math.pi*sg(t,HIT,HIT+.35))),0,.05*(t<1),.03,13)
        if t<.52: G_.at(t,fl(t,['g_shock0','g_shock1'],7),(0,0,.32*math.sin(math.pi*sg(t,HIT,HIT+.3))),-.12*sg(t,HIT,.35),0,.04,12)
        elif t<SN: k=sg(t,.52,.95); tumble(G_,t,'g_dive0' if k<.35 else 'g_dive1',arc(k,(-.72,.6,.68),(-.02,-.02,-.02),.95)+V((.03*math.sin(t*30),0,0))*(k==1),sm(k)*2.9+.12*math.sin(t*26)*(k==1))
        else: k=sg(t,SN,SN+.36); w=t>SN+.36; G_.at(t,'g_han0' if t<2.15 else 'g_han1' if t<2.62 else 'g_han2',arc(k,(.62,-.75,-.75),(.44,-.22,0),.75)-V((0,0,0)),(1-k)*-.5+(.05*math.sin(t*7) if w else 0),.05*(w and t<2.1),.035,10)
        cam.location=V((.25-.05*t,-5.1+.62*sm(sg(t,.2,3.2)),2.75-.12*t))+shake(t,[(HIT,.26),(.98,.08)]); a=(V((.02,.35,.72+.1*sg(t,1.2,1.8)))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.rotation_euler=a
    return tick
def s_sink(): # it lands where nobody can breathe
    LA=CUE[0]; look((-.05,-4.9,1.25),(0,0,.98),43,(0,0,.6),5.); F_=floor(); C=Chest(1.02,.95); PF=Puffs((.05,-.1,.0),LA,12,'d',.62,1.7,.45,1.2); P2=Puffs((.05,-.4,.0),LA+.05,6,'d',.45,2.1,.2,1.1); Z0=lambda t:max(0.,1.95*(1-(max(0,t)/LA)**1.25))
    Bub(lambda t:(.1*math.sin(t*9),0,.5+Z0(t)),160,-1,LA,(.012,.06),.2,1.7); Bub((0,-.05,.4),130,once=LA,sz=(.015,.075),sp=.3,up=1.9); G_=Act(['g_peek0','g_peek1'],(0,0,0),1.05); Bub(lambda t:(-.5,-.3,2.2),60,1.05,1.9,(.012,.05),.06,1.7); CR=Spr(['crab0','crab1','crab_look'],560,460,.55); g=rng; n=46; cx0=np.stack([g.normal(0,.55,n),g.normal(-.35,.4,n)],1); zz=.025+np.array([sz1(*p) for p in cx0]); cd=g.uniform(-.35,.75,n); cs=g.random(n)*6
    def tick(t):
        F_['amb'](t+1,LA+1);
        z=Z0(t); C.at((.05,0,z+.07*math.sin(sg(t,LA,LA+.3)*math.pi)),(.05+.12*(z>0)*math.sin(t*6),.34*(z>0)*math.cos(t*5)-.07,.22)); PF.at(t); P2.at(t); zc=np.maximum(zz,3.4-(t-cd)*2.3); dn=zc<=zz+1e-6; q=t*5+cs; TMP.append(coins(np.stack([cx0[:,0]+.1*np.sin(q)*~dn,cx0[:,1],zc],1),np.stack([np.where(dn,.1,np.sin(q)),np.where(dn,-.15,.4),np.where(dn,1.,np.cos(q))],1),.05,GOLD))
        k=E3(sg(t,.85,1.3))-.5*sm(sg(t,DUR-.4,DUR+.2)); tumble(G_,t,'g_peek0' if t<1.5 else fl(t,['g_peek1','g_peek0','g_peek1'],3),(-.3+.05*math.sin(t*4),-.35,4.3-2.05*k),math.pi+.16*math.sin(t*7),.66,.03*math.sin(t*11)); x=.86-.1*t; CR.at((x+.0,-.5,sz1(x,-.5)+.04+.35*math.sin(math.pi*sg(t,LA,LA+.4))),'crab_look' if t>1.2 else f'crab{int(t*9)%2}',.06*math.sin(t*9))
        cam.location=V((-.05+.03*t,-4.9+.22*t,1.25))+shake(t,[(LA,.13)])
    return tick
def s_crane(): # wet Gus, dry Crane
    look((.1,-4.6,1.85),(.1,.6,1.04),44,(0,.6,1.2),4.); B_=boat('open'); G_=Act(['g_wet0','g_wet1','g_wet2'],(-.62,.66,0),1.08,-.05); CR=Act(['c_wlk0','c_wlk1','c_tap0','c_tap1','c_tap2'],(.5,.9,0),.95); a=.45; e=.45+(DUR-.8); Spray(lambda t:(-.62,.6,.9),260,.5,-.2,.8,(.22,.1,.25),.6,on=-1,off=1.6)
    def tick(t):
        B_['amb'](t+3,.35); k=sm(sg(t,0,.42)); CR.at(t,fl(t,['c_wlk0','c_wlk1'],8) if t<.42 else 'c_tap0' if t<a+.05 else fl(t,['c_tap1','c_tap2','c_tap0','c_tap2','c_tap1'],6.5) if t<e else 'c_tap0',(1.05*(1-k)+(.05*math.sin(t*13) if .42<t<e else 0)-.03,0,.05*abs(math.sin(t*12))*(t<.42)),.05*math.sin(t*4.5)-.02,0,.02,8); tp=max(math.sin((t-.45)*8),0)*(.45<t<e)
        G_.at(t,'g_wet2' if t<.35 else fl(t,['g_wet0','g_wet1','g_wet0'],2.2),(-.03*tp,0,0),-.1*tp+.03*math.sin(t*3),.0,.03,9); cam.location=V((.1-.03*t,-4.6+.2*t,1.85+.02*math.sin(t*2)))
    return tick
def s_bucket(): # it holds air, air floats, so does Gus
    ON,J,PO,LD=CUE; look((-.1,-5.5,2.35),(.02,.4,1.12),45,(0,.4,1),5.); B_=boat('open'); CHP=(.68,1.0,0); CHR=chair(CHP); CR=Act(['c_sit0','c_sit1','c_oof'],(.68,.72,-.03),.92); G_=Act(['g_rdy0','g_rdy1','g_bon0','g_bon1','g_bon2','g_bju0','g_pop0','g_pop1','g_sit0','g_sit1'],(-.6,.5,0),1.08); PF=Puffs((.68,.6,.1),LD,10,'d',.75,1.6,1.,.8)
    Spray((0,0,-.35),3600,.8,-.4,4.6,(.3,.24,.1),.6,once=J+.42,size=1.2); Spray((0,0,-.35),2600,.7,-.5,6.4,(.28,.22,.1),.7,once=PO,size=1.15); Spray(lambda t:(0,0,-.42),900,.35,-.1,1.5,(.26,.2,.05),.3,on=J+.5,off=PO); BM=Spr(['bucket'],620,560,.94*1.08)
    def tick(t):
        B_['amb'](t+6,.3+1.*(J+.4<t<PO+.4)); u=max(0,t-LD); sq=.16*math.exp(-u*7)*math.cos(u*22)*(t>LD); CHR.scale=(1+.1*(t>LD),1,1-.32*sg(t,LD,LD+.08)); CR.at(t,'c_oof' if t>=LD else fl(t,['c_sit0','c_sit0','c_sit1','c_sit1'],1.6),(0,.0,-.12*sg(t,LD,LD+.08)),.03*math.sin(t*2.3),0,.02+.06*(t>LD),6+10*(t>LD)); PF.at(t); BM.at(OFF)
        if t<ON: BM.at((-.6,.48,mix(2.2,1.06,(t/ON)**2)),None,.5*(1-t/ON)); G_.at(t,'g_rdy0' if t<.16 else 'g_rdy1',(0,0,0),0,0,.03)
        elif t<J: q=t-ON; G_.at(t,'g_bon0' if q<.4 else fl(t,['g_bon2','g_bon1'],4),(0,0,-.0),.06*math.sin(t*8),.1*(q>.4),.03+.12*math.exp(-q*8)*math.cos(q*30),11)
        elif t<J+.5: k=sg(t,J,J+.46); tumble(G_,t,'g_bju0',arc(k,(-.6,.45,.68),(0,-.02,-1.0),1.15),.5*k)
        elif t<PO: G_.at(t,'g_pop0',OFF)
        elif t<LD: q=(t-PO)/(LD-PO); tumble(G_,t,fl(t,['g_pop0','g_pop1'],8),arc(q,(0,0,-.7),(.68,.5,2.02),1.5),.0+q*TAU*(1 if q>.0 else 0))
        else: G_.at(t,fl(t,['g_sit1','g_sit0','g_sit0'],3),(1.28,.02,1.27+.12*math.exp(-u*5)*abs(math.sin(u*14))-.05*sg(t,LD,LD+.08)),.08*math.sin(t*5),0,.03+abs(sq),10)
        up=sm(sg(t,PO,PO+.35)); cam.location=V((-.1+.03*t,-5.5+.1*t,2.35))+shake(t,[(ON,.06),(J+.42,.05),(PO,.12),(LD,.2)]); cam.rotation_euler=(V((.02+.18*sm(sg(t,PO,LD)),.4,1.12+.5*up))-cam.location).to_track_quat('-Z','Y').to_euler()
    return tick
def rocks_on(P,t,sw): # two rocks tied to his belt
    for i,(r,s) in enumerate(P): a=.18*math.sin(t*4+i*2)+sw; b=V(s)+V((math.sin(a)*.34,-.12,-.34*math.cos(a))); r.at(b-V((0,0,.1)),(.3+i,.4,t*.0+i)); TMPC.append(curve([[V(s)+V((0,-.06,0)),b]],.014,ROPE))
def garden(t,m_,top_=5.4,w=.22): TMPC.append(curve([[V(m_)]+[V((m_[0]+.44*math.sin(min(1,k*7)*math.pi/2)+w*math.sin(k*8+t*2.6)*max(0,min(1,k*3-.35)),m_[1]-.02,m_[2]-.12*math.sin(min(1,k*7)*math.pi)+(top_-m_[2])*k)) for k in np.linspace(.02,1,50)]],.034,HOSE))
def s_pipe(): # rocks down, pipe up, chest squeezed
    LA,SQ=CUE; look((.1,-5.2,1.35),(.12,0,1.06),43,(0,0,.8),5.); F_=floor(); C=Chest(.95,.9); C.at((1.08,.75,-.02),(0,0,-.35)); G_=Act(['g_float0','g_float1','g_pipe0','g_pipe1','g_suck0','g_suck1','g_suck2'],(-.22,0,0),1.12); RK=[Prop('namaqualand_boulder_02',None,k) for k in(.17,.15)]; PF=Puffs((-.2,-.1,.02),LA,11,'d',.8,1.7,.6,1.3); CR=Spr(['crab_look','crab0','crab1'],560,460,.6); HR=[Prop('namaqualand_boulder_02',None,.2)]; HR[0].at(OFF); Bub(lambda t:(-.16,-.1,1.05),46,LA+.1,SQ,(.012,.045),.05,1.6); Bub((-.2,-.1,.1),70,once=LA,sz=(.012,.05),sp=.25); Bub((-.16,-.12,1.02),70,once=SQ,sz=(.02,.07),sp=.12,up=2.)
    def tick(t):
        F_['amb'](t+4); PF.at(t); z=1.75*(1-t/LA) if t<LA else 0; k=sm(sg(t,SQ-.05,SQ+.2)); th=.05*math.sin(t*22)*k; G_.at(t,fl(t,['g_float0','g_float1'],6) if t<LA else fl(t,['g_pipe0','g_pipe1','g_pipe0'],2.4) if t<SQ else fl(t,['g_suck0','g_suck1','g_suck2','g_suck1'],7),(0,0,z),.04*math.sin(t*3),0,.03+.1*math.exp(-max(0,t-LA)*8)*(t>LA),8); G_.o.scale.x*=1-.13*k+th; G_.o.scale.z*=1+.07*k
        b=G_.o.location; [None]; rocks_on([(RK[0],b+V((-.36,-.1,.62))),(RK[1],b+V((.32,-.1,.6)))],t,.25*(z>0)); garden(t,MOUTH(b)+V((.06,0,.08)),4.2); x=.6+.04*math.sin(t*2); CR.at((x,.1,sz1(x,.1)+.03),'crab_look' if t<LA+.7 else f'crab{int(t*8)%2}',.05*math.sin(t*7)); cam.location=V((.12-.05*t,-5.2+.25*t,1.35))+shake(t,[(LA,.1),(SQ,.09)])
    return tick
def s_suck(): # he cannot, so he leaves
    UP=CUE[0]; look((-.1,-3.7,1.5),(.0,0,1.16),43,(0,0,1.1),4.); F_=floor(); G_=Act(['g_suck0','g_suck1','g_suck2','g_up0','g_up1'],(-.2,0,0),1.12); RK=[Prop('namaqualand_boulder_02',None,k) for k in(.17,.15)]; CR=Spr(['crab_look','crab_th0','crab_th1'],560,460,.72); PF=Puffs((-.2,-.1,.0),UP+.1,12,'d',.42,1.2,.6,.7); Bub((-.2,-.1,.5),150,once=UP+.03,sz=(.015,.07),sp=.28,up=2.6); Bub(lambda t:(-.2,-.05,.4+9*max(0,t-UP)),120,UP,UP+.7,(.02,.07),.16,1.2); TB=Spr(['crab0'],560,460,.01)
    def tick(t):
        F_['amb'](t+9,UP); u=max(0,t-UP); k=sg(t,0,UP); PF.at(t); shk=.03*k*math.sin(t*43); z=3.2*u+14*u*u-.13*math.sin(math.pi*sg(t,UP-.22,UP))
        G_.at(t,fl(t,['g_suck1','g_suck2','g_suck1','g_suck0'],6) if t<UP else fl(t,['g_up0','g_up1'],10),(shk,0,z),.05*math.sin(t*9),0,.05,11+8*k); pul=.06*math.sin(t*16); G_.o.scale.x*=1-.1*k+pul*k; G_.o.scale.z*=1+.12*sg(t,UP,UP+.2)
        b=G_.o.location if t<UP else V((-.2,0,0)); q=1 if t<UP-.1 else 0
        if q: rocks_on([(RK[0],b+V((-.36,-.1,.62))),(RK[1],b+V((.32,-.1,.6)))],t,.05)
        else: f=min(1,(t-UP+.1)/.22); [r.at((x*(1+.25*f),-.26,mix(.2,.0,f*f)),(.3+i+f,.4,i)) for i,(r,x) in enumerate(((RK[0],-.62),(RK[1],.2)))]
        garden(t,MOUTH(b)+V((.06,0,.08)) if t<UP+.12 else V((.1+.1*math.sin(t*12),0,1.15-.6*sg(t,UP,UP+.8))),4.4,.22+.12*math.sin(t*10)*(t<UP)); x=.4-.3*sm(sg(t,UP+.25,DUR)); CR.at((x,-.5,sz1(x,-.5)+.03+.12*abs(math.sin(t*8))*(t>UP+.25)),'crab_look' if t<.75 else f'crab_th{int(t*7)%2}',.07*math.sin(t*6)); cam.location=V((-.1+.05*t,-3.7+.3*k,1.5))+shake(t,[(UP,.12)])
    return tick
def bellset(cam_,to,fov=43,bx=0.,lit=1.): look(cam_,to,fov,(bx,-.6,1),5.); F_=floor(); b=bell(); st=Prop('wooden_stool_01',None,1.); st.at((bx,.05,0)); return F_,b
def s_bell(): # down comes the bell
    LA=CUE[0]; F_,BL=bellset((.0,-5.75,1.5),(0,0,1.12)); G_=Act(['g_bel0','g_bel1','g_bels'],(0,-.18,.04),1.08); PF=Puffs((-.7,-.9,.0),LA,9,'d',.5,1.3,.3,1.1); P2=Puffs((.7,-.9,.0),LA,9,'d',.5,1.3,.3,1.1); LI=bulb((0,-.7,1.75),0,'#ffd08a',.25); WC,FL=candle((.62,-.42,.0)); WC.scale.z=.42; WC2=1; Bub((-1.2,-.3,.1),110,once=LA,sz=(.015,.07),sp=.3,up=2.); Bub((1.2,-.3,.1),110,once=LA,sz=(.015,.07),sp=.3,up=2.); C=Chest(.8,.9); C.at((1.42,-.95,-.02),(0,0,-.5)); CR=Spr(['crab_th0','crab_th1'],560,460,.5)
    def tick(t):
        F_['amb'](t+12,LA-.1); u=max(0,t-LA); z=3.4*(1-(t/LA)**1.5) if t<LA else .1*abs(math.sin(u*12))*math.exp(-u*6); sw=.05*math.sin(t*6)*(t<LA)+.035*math.exp(-u*2)*math.sin(u*14)*(t>LA); BL.location=(0,0,z); BL.rotation_euler=(0,sw,0); chain((0,0,z+2.6),(.04*math.sin(t*3),0,7.),); PF.at(t); P2.at(t); G_.at(t,'g_bels' if .25<t<LA+.35 else 'g_bel0' if t<.25 or t<LA+.7 else fl(t,['g_bel1','g_bel0','g_bel1'],2.5),(0,0,.2*math.sin(math.pi*sg(t,LA,LA+.25))),.03*math.sin(t*4),0,.025+.08*math.exp(-u*7)*(t>LA),8)
        LI.data.energy=130*sg(t,LA,LA+.3); FL.location=(.62,-.42,.45); FL.scale=(1+.15*math.sin(t*23),1,1.1+.2*math.sin(t*17)); x=-.62+.05*t; CR.at((x,-1.3,sz1(x,-1.3)+.05+.3*math.sin(math.pi*sg(t,LA,LA+.35))),f'crab_th{int(t*8)%2}'); cam.location=V((0,-5.75+.3*sm(sg(t,LA,DUR+.5)),1.5))+shake(t,[(LA,.2)])
    return tick
def s_stale(): # the air goes bad
    HC=CUE[0]; F_,BL=bellset((.05,-4.05,1.45),(.06,-.1,1.08)); G_=Act(['g_bad0','g_bad1','g_bad2','g_bad3','g_hic'],(-.1,-.18,.04),1.08); WC,FL=candle((.6,-.5,.55)); box((.42,.4,.55),OAK,(.6,-.45,.275)); LI=bulb((.6,-.75,1.1),50,'#ffcf7a',.12); LG=bulb((-.4,-.8,1.6),0,'#b6ff5a',.3); SK=[Spr([f'stink{j}' for j in range(4)],420,400,.8) for i in range(3)]; Bub((-1.2,-.7,.1),14,sp=.08); PF=Puffs((.6,-.5,.95),DUR-.75,3,'g',.32,.25,.7,.7)
    def tick(t):
        F_['amb'](t+16); d=sm(sg(t,0,DUR-.8)); h=mix(.5,.1,d); WC.scale.z=h; lit=t<DUR-.75; FL.location=(.6,-.5,.57+h) if lit else OFF; q=mix(1.25,.35,d); FL.scale=(q*(1+.2*math.sin(t*25)),q,q*(1+.25*math.sin(t*19))); LI.data.energy=(48*(1-.7*d)+4*math.sin(t*21)) if lit else 3; LG.data.energy=34*d; PF.at(t); u=t-HC; hi=0<=u<.28
        BL.rotation_euler=(0,.05*math.exp(-max(0,u)*2.2)*math.sin(u*19)*(u>0),0); G_.at(t,'g_hic' if hi else 'g_bad0' if t<.45 else fl(t,['g_bad1','g_bad1','g_bad3','g_bad2'],2.6) if t<HC else fl(t,['g_bad3','g_bad2'],2),(0,0,.17*math.sin(math.pi*sg(u,0,.28))),.09*math.sin(t*2.6)*sg(t,.4,1)+.12*sg(t,DUR-.7,DUR),0,.03,4.5)
        for i,s in enumerate(SK): a=(t*.55+i*.34)%1; s.at((-.62+.55*i+.06*math.sin(t*3+i),-.55-.1*i,1.05+.85*a) if d>.12 else OFF,f'stink{int(t*7+i)%4}',0,1,(.4+.6*math.sin(a*math.pi))*min(1,d*2));
        cam.location=V((.05-.02*t,-4.05+.3*t,1.45))+shake(t,[(HC,.05)])
    return tick
def s_barrels(): # fresh air by rope
    L1,L2,GO=CUE; F_,BL=bellset((.0,-6.4,1.62),(0,0,1.22)); G_=Act(['g_bad3','g_air0','g_air1','g_bels'],(0,-.18,.04),1.08); LI=bulb((0,-.7,1.75),70,'#ffd08a',.25); BA=[Prop('wine_barrel_01',None,k) for k in(.8,.8,.74)]; X=[(-.76,-1.2,L1),(.76,-1.25,L2),(.05,-1.75,99)]; PF=[Puffs((x,y-.1,.02),q,8,'d',.42,1.,.3,.9) for x,y,q in X[:2]]; [Bub((x,y,.2),60,once=q,sz=(.012,.05),sp=.25) for x,y,q in X[:2]]; Bub(lambda t:(-.76,-1.25,.75),90,L1+.15,99,(.015,.07),.05,1.3); TP=lambda t:(.05+.5*max(0,t-GO)**2,-1.1,3.6-1.85*sm(sg(t,.2,1.1))+.05*math.sin(t*9)+9*max(0,t-GO)**2); Bub(lambda t:TP(t),170,GO,99,(.02,.075),.1,.6); Bub(lambda t:(.76,-1.3,.75),70,L2+.15,99,(.015,.07),.05,1.3)
    def tick(t):
        F_['amb'](t+20,GO); [p.at(t) for p in PF]
        for i,(b,(x,y,q)) in enumerate(zip(BA[:2],X)): u=max(0,t-q); z=max(0,2.7*(1-t/q)) if t<q else .08*abs(math.sin(u*13))*math.exp(-u*7); xx=x+.32*math.sin(t*4.5+i*2)*min(1,z); r=.2*math.sin(t*5+i)*min(1,z); b.at((xx,y,z),(0,r,.4+i)); TMPC.append(curve([[(xx,y,z+.7),(xx+.12*math.sin(t*3+i),y,z+2.4),(x*.8,y,7)]],.02,ROPE)); TMPC.append(curve([[(xx-.3,y-.1,z+.35),(xx-.12,y-.1,z+.75),(xx,y,z+.95),(xx+.12,y-.1,z+.75),(xx+.3,y-.1,z+.35)]],.016,ROPE))
        p=V(TP(t)); u=max(0,t-GO); BA[2].at(p if p.z<7 else OFF,(u*2.2,.25*math.sin(t*6)+u*3,.3)); s=min(1,u*4); TMPC.append(curve([[(p.x,p.y,p.z+.72),(p.x+.1,p.y,p.z+2),(.1,p.y,7)] if u==0 else [(.05+.4*math.sin(u*7+k*4)*k,-1.1,7-(4.4-2*s)*k) for k in np.linspace(0,1,18)]],.02,ROPE))
        LI.data.energy=mix(70,170,sg(t,L1,L1+.5)); G_.at(t,'g_bad3' if t<L1 else 'g_bels' if GO<t<GO+.45 else fl(t,['g_air1','g_air0'],4),(0,0,.12*math.sin(math.pi*sg(t,L1,L1+.3))),.04*math.sin(t*5),.05*(t>L1),.03,9); cam.location=V((.0,-6.4+.12*t,1.62))+shake(t,[(L1,.08),(L2,.08),(GO,.07)])
    return tick
def s_reach(): # so near
    F_,BL=bellset((.16,-5.8,1.4),(.16,-.4,1.0),43,-1.25); BL.location=(-1.3,.25,0); st=0; LI=bulb((-1.2,-.4,1.7),60,'#ffd08a',.25); C=Chest(.98,1.); C.at((1.0,-.62,-.02),(0,0,-.3)); G_=Act(['g_rea0','g_rea1','g_peek1','g_pipe1'],(-.24,-.95,0),1.08); Bub(lambda t:(-.1,-1.1,1.05),70,.5,99,(.012,.05),.05,1.7); GL=[Spr(['stink0'],420,400,.01)]; SG=glow('glint','#fff2b0',9); CR=Spr(['crab_th0','crab_th1'],560,460,.55); PF=Puffs((-.4,-1.,.0),DUR-.55,7,'d',.38,1.,.4,.7)
    def tick(t):
        F_['amb'](t+24); k=sm(sg(t,.15,.7)); e=.055*math.sin(t*9)*k+.1*max(0,math.sin(t*4.2))*k; fall=sg(t,DUR-.55,DUR-.2); G_.at(t,fl(t,['g_rea0','g_rea1'],4.5) if t<DUR-.55 else 'g_peek1',(-.14*(1-k)+e-.02*fall,0,.03*k+.25*math.sin(math.pi*fall)),.05*math.sin(t*9)*k-.3*fall,0,.04,15); PF.at(t); s=1+.6*math.sin(t*6)
        for q,(x,z) in enumerate(((.8,.62),(1.17,.58),(.95,.68))): a=max(0,math.sin(t*4+q*2.1))*.11; TMPC.append(curve([[(x-a,-.95,z),(x+a,-.95,z)],[(x,-.95,z-a*1.3),(x,-.95,z+a*1.3)]],.007,SG)) if a>.01 else 0
        x=.5+.1*math.sin(t*1.5); CR.at((x,-1.25,sz1(x,-1.25)+.04),f'crab_th{int(t*8)%2}'); cam.location=V((.16-.02*t,-5.8+.25*t,1.4))
    return tick
def pump(p): # wooden box, brass cylinder, a wheel and a long handle
    e=bpy.data.objects.new('pump',None); COL.objects.link(e); e.location=p; box((.62,.46,.34),OAK,(0,0,.17),parent=e); [box((.66,.06,.06),IRON,(0,-.23,z),parent=e) for z in(.05,.3)]; lathe([(.13,0),(.13,.04),(.105,.05),(.105,.34),(.13,.36),(.13,.4),(.03,.42),(0,.42)],BRASS,(-.12,0,.34),seg=28,parent=e); w=bpy.data.objects.new('w',None); COL.objects.link(w); w.parent=e; w.location=(.2,-.28,.62); curve([[(.27*math.cos(a),0,.27*math.sin(a)) for a in np.linspace(0,TAU,40)]],.024,REDI,parent=w); [curve([[(0,0,0),(.27*math.cos(a),0,.27*math.sin(a))]],.014,IRON,parent=w) for a in np.arange(5)*TAU/5]; curve([[(.2,0,0),(.2,-.13,0)]],.02,OAK,parent=w); beam((.2,-.2,.3),(.2,-.2,.64),.05,.05,IRON,parent=e); return e,w
def sparks(t,H,c): # hot beads from every blow
    for i,h in enumerate(H):
        u=t-h
        if 0<u<.35: g=np.random.default_rng(40+i); v=g.normal(size=(26,3))*[1.7,.8,1.6]+[0,-.6,1.2]; TMP.append(blobs(np.array(c)+v*u+[0,0,-4.9*u*u],(.006+.012*g.random(26))*(1-u/.36),SPARK))
def s_helmet(): # the tea urn becomes a helmet
    H=CUE; look((-.08,-5.75,1.95),(-.06,.7,1.08),43,(0,.7,1.1),5.); B_=boat('patched'); G_=Act(['g_hel0','g_hel1','g_hel2','g_hel3'],(.08,.55,0),1.12); D=Act(['d_ham0','d_ham1','d_ham2','d_calm'],(.8,.85,.46),1.08); b=Prop('wine_barrel_01',None,.54); b.at((.8,.9,0),(0,0,1)); PU,WH=pump((-.98,.5,-.1)); CR=Act(['c_pump0','c_pump1'],(-.76,.98,0),.9)
    def tick(t):
        B_['amb'](t+10); near_=min([abs(t-h) for h in H]); pre=any(-.2<t-h<0 for h in H); post=any(0<=t-h<.16 for h in H); D.at(t,'d_ham1' if post else 'd_ham0' if pre or t<H[-1] else 'd_calm',(-.1*post,0,.12*pre),-.12*post,0,.03,9); q=sum(math.exp(-(t-h)*9)*math.cos((t-h)*34) for h in H if t>=h); G_.at(t,'g_hel1' if post else 'g_hel0' if t<H[-1]+.35 else 'g_hel2' if t<H[-1]+1.1 else 'g_hel3',(0,0,-.03*abs(q)),.07*q+.05*math.sin(t*4)*(t>1.6),.0,.02+.05*abs(q),7); sparks(t,H,(.36,.35,1.62)); ph=math.sin(t*8); CR.at(t,'c_pump0' if ph>0 else 'c_pump1',(0,0,-.03*(ph<0)),.03*ph,0,.03,8); WH.rotation_euler=(0,t*8,0)
        a=G_.o.location+V((.02,-.02,1.84*1.0)); a=G_.o.location+V((0,.05,1.12*.94*.965*1.75)); helmhose(t,(-1.1,.5,.68),a+V((-.04,.02,.0)),-.42,30,.03,.05); TMP.append(blobs([(-1.1,.5,.68)],[.05],BRASS)); k=[1-((t*1.6+i*.5)%1) for i in range(2)]
        u=(t*1.7)%1; TMP.append(blobs([(-.36+.02*q,.35,1.0-1.0*u*u)],[.02],DROPM)); cam.location=V((-.08+.06*math.sin(t*.8),-5.75+.2*t,1.95))+shake(t,[(h,.05) for h in H])
    return tick
DROPM=glow('drop','#c98a3a',.6)
def s_rule(): # one rule
    BE=CUE[0]; look((-.06,-4.4,1.6),(-.04,.6,1.02),43,(0,.6,1.1),4.); B_=boat('patched'); G_=Act(['g_hel3','g_hel4','g_hel2'],(-.5,.72,0),1.12); D=Act(['d_wag0','d_wag1','d_wag2','d_no0','d_no1'],(.46,.62,.0),1.2); PU,WH=pump((1.42,1.0,0))
    def tick(t):
        B_['amb'](t+14); w=BE+.28; b=sm(sg(t,w,w+.25))*(1-sm(sg(t,w+.5,w+.72))); no=t>w+.72; D.at(t,fl(t,['d_wag0','d_wag1','d_wag2','d_wag1'],7) if not no else fl(t,['d_no0','d_no1'],4),(.2*b,0,0),-.5*b,.05*(t<BE),.035,10); D.o.scale.x*=1; G_.at(t,'g_hel3' if t<BE else fl(t,['g_hel4','g_hel3'],2.5),(0,0,0),.05*math.sin(t*3.2),0,.022,5); h=G_.o.location+V((0,.05,1.78)); helmhose(t,h,(-1.7,1.6,2.6),.25,24,.03,.08); u=(t*1.7)%1; TMP.append(blobs([(-.94,.5,1.0-u*u)],[.02],DROPM)); cam.location=V((-.06+.02*t,-4.4+.22*t,1.6))
    return tick
def s_bend(): # he bends over
    K,U=CUE; look((.06,-4.7,1.35),(.06,0,.98),43,(0,0,1),4.); F_=floor(); C=Chest(.95,.95); C.at((.86,.62,-.02),(0,0,-.3)); G_=Act(['g_walk0','g_walk1','g_hel3']+[f'g_bend{i}' for i in range(4)]+['g_fsh0','g_fsh1','g_hel0'],(-.42,0,0),1.16); FI=Spr(['fish_o0','fish_o1','fish_o2'],440,340,.42); Bub(lambda t:(.42,-.15,.5),170,K+.25,U,(.015,.075),.1,1.9); Bub((-.4,-.1,1.),90,once=U+.05,sz=(.015,.06),sp=.2,up=2.); Bub(lambda t:(-.42,-.1,1.05),30,-1,K,(.01,.035),.1,1.5)
    def tick(t):
        F_['amb'](t+30,K+.4); u=t-K; n='g_walk0' if t<K and int(t*7)%2 else 'g_walk1' if t<K else 'g_bend0' if u<.1 else 'g_bend1' if u<.22 else fl(t,['g_bend2','g_bend3'],8) if t<U else 'g_bend1' if t<U+.07 else 'g_bend0' if t<U+.13 else fl(t,['g_fsh0','g_fsh1','g_fsh1'],2.4); wb=.12*math.exp(-max(0,t-U-.1)*4)*math.sin((t-U)*17)*(t>U+.1); fr=(t>K+.25)*(t<U); G_.at(t,n,(-.12*(1-sg(t,0,K))+.02*math.sin(t*40)*fr,0,.05*abs(math.sin(t*22))*fr),wb+.03*math.sin(t*2.5),.05*(t<K),.02+.02*fr,9+8*fr)
        h=G_.o.location; top_=crown(G_) if t<K or t>U+.13 else h+V((1.33,.05,.76)) if .22<u and t<U else h+V((1.07,.05,1.3)) if .1<u<U-K+.07 else h+V((.55,.05,1.72)); helmhose(t,top_,(-.75+.1*math.sin(t*2),.4,4.2),.1,30,.032,.14); f=sg(t,K+.2,K+.95); FI.at((mix(1.5,.42,sm(f)),-.3,mix(.95,.52,f)) if 0<f<1 else OFF,f'fish_o{int(t*14)%3}',0,-1); cam.location=V((.06,-4.7+.12*t,1.35))+shake(t,[(K+.2,.06),(U+.08,.08)])
    return tick
def crown(a,h=.98): r=a.o.rotation_euler.y; q=h*.94*1.75*a.c.o.dimensions.z/2.625; return a.o.location+V((math.sin(r)*q,.04,math.cos(r)*q))
def hook_at(p): TMPC.append(curve([[V(p)+V((0,0,.34)),V(p)+V((0,0,.2))]+[V(p)+V((.075*math.sin(a),0,.11+.09*math.cos(a))) for a in np.linspace(0,4.4,16)]],.02,IRON))
def s_polite(): # very politely
    HK,UP=CUE; look((.06,-4.9,1.3),(.1,0,1.0),43,(0,0,.9),4.5); F_=floor(); C=Chest(.95,.75); G_=Act(['g_pol0','g_pol1','g_squ0','g_squ1','g_yay0','g_yay1'],(-.4,0,0),1.14); CR=Spr(['crab_th0','crab_th1','crab_sal0','crab_sal1'],560,460,.62); PF=Puffs((.82,-.1,.0),UP+.05,9,'d',.7,1.2,.6,1.); Bub(lambda t:(.82,-.1,.1+Z(t)),90,UP,99,(.015,.06),.25,.9); Bub(lambda t:(-.4,-.1,1.05),40,-1,99,(.01,.035),.1,1.5); Z=lambda t:.5*max(0,t-UP)**2*2.6+.0
    def tick(t):
        F_['amb'](t+34); k=sm(sg(t,.15,1.05)); up=sm(sg(t,HK+.12,HK+.5)); d=k*(1-up); n=fl(t,['g_pol0','g_pol1'],2) if d<.45 else fl(t,['g_squ0','g_squ1'],3); G_.at(t,n if t<UP+.35 else fl(t,['g_yay0','g_yay1'],5),(0,0,-.13*(d/.45 if d<.45 else 1-(d-.45)*.2-.0)*1. if d<.45 else -.155),.012*math.sin(t*3),.12*(t>UP+.35),.018,5); z=Z(t); sw=.1*math.sin(t*4)*sg(t,UP,UP+.4); C.at((.84+sw*.6,.02,z),(0,sw,-.2+.25*z)); hz=mix(2.7,.82,sm(sg(t,.1,HK)))+(z if t>UP else 0); hx=.84+sw*.5+.07*math.sin(t*5)*(1-sg(t,HK-.4,HK)); hook_at((hx,-.02,hz)); TMPC.append(curve([[(hx,-.02,hz+.33),(.86,-.02,6.5)]],.022,ROPE));
        TMPC.append(curve([[(.84+sw*.6+dx*(.5),-.05,z+.26),(.84+sw*.5+dx*.18,-.05,z+.72),(hx,-.02,hz+.03)] for dx in(-1,1)],.017,ROPE)) if t>HK-.03 else 0; PF.at(t); helmhose(t,crown(G_),(-.95+.1*math.sin(t*2),.4,4.2),.1,30,.032,.12); x=.32; CR.at((x,-1.35,sz1(x,-1.35)+.05),f'crab_sal{int(t*4)%2}' if t>.7 else f'crab_th{int(t*8)%2}',.04*math.sin(t*4)); cam.location=V((.06,-4.9+.15*t,1.3))
    return tick
def s_mine(): # Crane takes a seat
    LA,ST,BR=CUE; look((.1,-5.3,2.45),(.0,.3,1.1),45,(0,.2,1),5.); B_=boat('patched'); C=Chest(1.02,.0); CR=Act([f'c_run{i}' for i in range(6)]+['c_mine0','c_mine1','c_mine2','c_fall0','c_fall1'],(0,-.32,0),.92); G_=Act(['g_yay0','g_yay1','g_hel0','g_hel4'],(-.86,1.05,0),1.06); D=Act(['d_cheer','d_shock','d_laugh'],(.84,1.2,0),1.08); HT=Spr(['hat'],560,560,1.2*.88*.92); PF=Puffs((0,-.1,.03),LA,8,'d',.7,1.7,.4,.7); P2=Puffs((0,-.1,.1),BR,8,'b',.75,1.4,.9,.8)
    Spray((0,0,-.3),2600,.8,-.4,5.4,(.32,.25,.2),.7,once=BR+.32,size=1.15); g=rng; n=60; CO=Loose(np.stack([g.uniform(-.4,.4,n),g.uniform(-.2,.2,n),np.full(n,.2)],1),np.stack([g.normal(0,1.2,n),g.normal(-.4,1.,n),g.uniform(3,6.4,n)],1),BR+.05+g.uniform(0,.12,n)); cs=g.normal(size=(n,3)); BM=REDI
    def tick(t):
        B_['amb'](t+18,.9*(t>BR+.2),BR); smash(B_,t,BR); PF.at(t); P2.at(t); sag=.05*sg(t,ST,BR); q=max(0,t-BR); C.lid(.75*(1-sg(t,LA,LA+.12)))
        z=2.6*(1-(t/LA)**1.6) if t<LA else .07*abs(math.sin((t-LA)*13))*math.exp(-(t-LA)*7)-sag; sw=.22*math.cos(t*5)*(t<LA); jit=.012*math.sin(t*55)*sg(t,ST+.3,BR)*(t<BR); zc=z+.03-(5.2*q+3*q*q if q else 0); C.at((sw*.6+jit,.05,zc) if zc>-1.6 else OFF,(.0,sw*.5+.25*min(q*5,1),.0))
        if t<LA+.35: u=max(0,t-LA); TMPC.append(curve([[(sw*.6,.05,z+.55+u*5),(sw*.2,.05,z+3+u*5),(0,.05,8)]],.022,ROPE))
        sit=V((jit,0,.12+z+.03)); k=sg(t,.28,ST)
        if t<ST: r=sm(sg(t,ST-.2,ST)); CR.at(t,f'c_run{int(t*15)%6}',(mix(2.3,.0,k)+0,mix(.1,0,k),mix(0,.13,r)+.45*math.sin(math.pi*r)),0,0,.03,10)
        elif t<BR: CR.at(t,fl(t,['c_mine0','c_mine1','c_mine0','c_mine2','c_mine1'],5),sit,.05*math.sin(t*9),0,.035,11)
        elif q<.7: CR.at(t,fl(t,['c_fall0','c_fall1'],9),(0,.12,max(.13-.2*q-0*q-4.9*q*q*1.2,-3.5)),.1*math.sin(t*14),0,.05,12)
        else: CR.at(t,'c_fall0',OFF)
        hz=1.42+.13; a=.62; HT.at(OFF if t<BR else (0+.02*math.sin(t*20),-.22,hz+.14*math.sin(min(q,.35)*9)-(4.9*max(0,q-a)**2*1.4)) if q<1.4 else OFF,None,.35*math.sin(q*6));
        w=t>BR; G_.at(t,'g_hel0' if w else fl(t,['g_yay0','g_yay1'],4) if t<ST else 'g_hel4',(0,0,.22*math.sin(math.pi*sg(t,BR,BR+.3))),.03*math.sin(t*4),.09*(t<ST),.03,9); D.at(t,'d_shock' if BR<t<BR+.85 else 'd_laugh' if w else 'd_cheer' if t<ST else 'd_shock',(0,0,.2*math.sin(math.pi*sg(t,BR,BR+.3))),0,.1*(t<ST)+.06*(t>BR+.85),.035,11)
        if q>.05: P,kk,on=CO.at(t); an=kk[:,0]*12+cs[:,0]*3; nn_=np.stack([np.sin(an),cs[:,1]*.4,np.cos(an)],1); rest=(t-CO.t0>kk[:,0]+.02); nn_[rest]=[.08,-.1,1]; keep=on&(P[:,2]>-.8); P[:,2]+=.012; TMP.append(coins(P[keep],nn_[keep],.05,GOLD)) if keep.any() else 0
        z_=sm(sg(t,ST-.1,BR)); cam.location=V((.1,-5.3+.55*z_-.1*q,2.45-.25*z_))+shake(t,[(LA,.12),(BR,.26),(BR+.26,.1)]); cam.rotation_euler=(V((0,.3,1.1+.06*z_))-cam.location).to_track_quat('-Z','Y').to_euler()
    return tick
def s_end(): # your turn, bucket head
    DR,TP=CUE; look((.25,-4.9,2.6),(-.02,.35,.86),45,(0,.2,.8),5.); B_=boat('open'); G_=Act(['g_buc0','g_buc1','g_buc2','g_buc3','g_wlk0','g_wlk1'],(-.72,.42,0),1.1); CR=Act(['c_bob0','c_bob1','c_buk0','c_buk1'],(.1,.0,-.72),.9); BK=Spr(['bucket'],620,560,.94*1.1*.72); C=Chest(1.02,.5); D=Act(['d_laugh','d_shock'],(.42,1.75,0),1.0); X0=V((1.12,1.6,2*CK*CH)); PF=Puffs((.1,-.1,1.05),DR+.14,4,'g',.3,.7,.5,.5); HEADZ=.72
    Spray((.05,0,-.4),900,.8,-.3,1.6,(.3,.2,.05),.45,on=-1,off=99); n=30; g=np.random.default_rng(2); px=np.stack([g.uniform(-1,1,n),g.uniform(-1.6,-.5,n),np.full(n,.012)],1); np_=np.tile([.08,-.1,1.],(n,1)); coins(px,np_,.05,GOLD)
    def tick(t):
        B_['amb'](t+22,.55); bk=DR+.14; bob=.06*math.sin(t*4.2)-.14*math.exp(-max(0,t-bk)*6)*(t>bk); CR.at(t,(fl(t,['c_bob0','c_bob1'],3) if t<bk else fl(t,['c_buk1','c_buk0'],4)),(0,0,bob),.06*math.sin(t*2.6),0,.03+.08*math.exp(-max(0,t-bk)*7)*(t>bk),8); k=sg(t,DR,bk); BK.at((mix(-.02,.1,k),-.1,mix(1.75,1.2,k*k)) if DR<=t<bk else OFF,None,.3*(1-k)); PF.at(t)
        G_.at(t,'g_buc0' if t<DR-.18 else 'g_buc1' if t<DR else 'g_buc2' if t<DR+.45 else 'g_buc3' if t<TP-.2 else fl(t,['g_wlk0','g_wlk1'],8),(-.0-.55*sm(sg(t,TP-.2,TP+.7))*1,0,0),.05*math.sin(t*3.5),.05*(t>TP-.2),.03,7); D.at(t,'d_laugh' if t<TP+.1 else 'd_shock',(0,0,0),0,.07,.035,11)
        a=sg(t,TP,TP+.42); f=sg(t,TP+.42,DUR); w=.03*math.sin(t*20)*sg(t,TP-.7,TP)*(a<=0); p=X0.lerp(V((.62,.55,2*CK*CH+.42)),sm(a)); p=arc(f,p,(0,0,1.32),.12) if f>0 else p; C.at(p,(.28*sm(f)+.1*a,-.34*max(sm(a)*.7,sm(f))+w,mix(-.3,.2,max(a*.5,f)))); hide(C.p.p+[C.heap],False)
        cam.location=V((.25,-4.9+.1*t-.2*sg(t,TP,DUR),2.6+.15*sg(t,TP,DUR)))+shake(t,[(bk,.06)])
    return tick
run()
