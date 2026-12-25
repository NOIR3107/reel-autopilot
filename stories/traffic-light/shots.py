import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../kit/kit.py')).read())
"""The lamp that blew up. The big road runs along x (y -9..5.4), a side street goes away from the camera to the clock tower. Cabs face -x when d=-1."""
PI=math.pi
def empty(loc=(0,0,0),par=None): e=bpy.data.objects.new('e',None); COL.objects.link(e); e.parent=par; e.location=loc; return e
def cp(o,loc,rz=0.,s=1.): c=o.copy(); COL.objects.link(c); c.location=loc; c.rotation_euler=(0,0,rz); c.scale=(s,)*3; return c
def fuse(L,par=None): # many parts -> one mesh, so that a whole street stays light
    bm=bmesh.new(); me=bpy.data.meshes.new('fuse'); idx={}
    for o in L:
        nv,nf=len(bm.verts),len(bm.faces); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bmesh.ops.transform(bm,matrix=o.matrix_basis,verts=bm.verts[nv:]); m=o.data.materials[0]; k=idx.setdefault(m.name,(len(idx),m))[0]
        for f in bm.faces[nf:]: f.material_index=k
        bpy.data.objects.remove(o)
    bm.to_mesh(me); bm.free(); [me.materials.append(m) for _,m in idx.values()]; o=obj('fuse',me,None); o.parent=par; q=o.modifiers.new('e','EDGE_SPLIT'); q.split_angle=math.radians(38); return o
def lens(name,col): m=glow(name,col,1.); return m,m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
TRIM=paintmat('trim','#b8a27c',.6,0,.1,.35); BLK=paintmat('blk','#1b1c21',.25,0,.7,.15); IGR=paintmat('igr','#12442b',.35,.1,.5,.25); RED=paintmat('red','#8e0c08',.45,0,.2,.2); WHT=paintmat('wht','#efe9da',.5,0,.2,.25); YEL=paintmat('yel','#d9a22a',.4,0,.4,.3); NAVY=paintmat('navy','#23406e',.35,0,.5,.2); MAR=paintmat('mar','#6d1f2a',.35,0,.5,.2); TEAL=paintmat('teal','#1f6a68',.4,0,.4,.25); RUB=paintmat('rub','#24211f',.7,0,0,.2); LEA=paintmat('lea','#5a3320',.6,0,.1,.2)
# ---- the town
def house(k,br,wood_,shop,lit,us=False): # front at y=0 looking to -y, x -2.3..2.3
    L=[]; b=lambda s,m,l,r=(0,0,0),bv=.012:L.append(box(s,m,l,r,bv)); rr=random.Random(k); GL,LT=WIN; top_=8.6 if us else 9.2; b((4.6,5,top_),br,(0,2.5,top_/2),bv=0)
    for z in(4.55,7.25):
        for x in(-1.45,0,1.45):
            g=LT if rr.random()<lit else GL; b((.9,.05,1.6),g,(x,-.02,z),bv=0); b((1.2,.26,.11),TRIM,(x,-.08,z-.86)); b((1.2,.16,.26),TRIM,(x,-.05,z+.92)); [b((.09,.12,1.6),TRIM,(x+q,-.05,z)) for q in(-.45,.45)]; b((.9,.1,.06),TRIM,(x,-.05,z)); b((.035,.09,1.6),TRIM,(x,-.045,z)); [b((.17,.02,1.5),CURT,(x+q,-.055,z),bv=0) for q in(-.32,.32)]
    b((4.7,.24,.18),TRIM,(0,-.05,3.3)); b((4.8,.5,.26),TRIM,(0,-.1,top_-.15)); [b((.16,.3,.2),TRIM,(-2.2+i*.4,-.2,top_-.38)) for i in range(12)]; b((4.6,.3,.55),br,(0,.12,top_+.25)); b((4.7,.42,.1),TRIM,(0,.1,top_+.55))
    if not us: b((4.6,3.6,.1),SLATE,(0,1.7,top_+1.0),(.62,0,0)); 
    b((1.,.8,2.6),br,(1.5,2.4,top_+1.6)); b((1.12,.92,.16),TRIM,(1.5,2.4,top_+2.85)); [L.append(lathe([(.13,0),(.11,.5),(.14,.52),(.14,.6),(.08,.6)],POT,(1.5+q,2.4,top_+2.9),seg=12)) for q in(-.3,0,.3)]
    if shop:
        b((4.5,.16,.55),wood_,(0,-.06,.28)); [b((.2,.24,2.75),wood_,(x,-.1,1.4)) for x in(-2.15,-.56,.56,2.15)]; b((4.6,.34,.5),wood_,(0,-.14,2.95)); b((4.2,.04,.26),YEL,(0,-.33,2.95)); b((4.7,.46,.08),TRIM,(0,-.16,3.22))
        for x in(-1.35,1.35): b((1.4,.05,2.1),LT if lit else GL,(x,-.02,1.65),bv=0); [b((.04,.08,2.1),wood_,(x+q,-.05,1.65)) for q in(-.35,0,.35)]; b((1.4,.08,.05),wood_,(x,-.05,2.2)); [b((rr.uniform(.12,.22),.14,rr.uniform(.18,.42)),rr.choice([RED,YEL,TEAL,WHT,LEA]),(x-.5+i*.2,-.07,.78)) for i in range(6)]
        b((.95,.08,2.5),wood_,(0,-.02,1.3)); b((.65,.05,1.2),GL,(0,-.06,1.7),bv=0); [b((.5,1.25,.035),RED if (i+k)%2 else WHT,(-2.05+i*.51,-.72,2.52),(.42,0,0)) for i in range(9)]
    else:
        b((4.64,.1,3.2),TRIM,(0,-.01,1.6)); b((1.05,.1,2.4),wood_,(-1.3,-.06,1.5)); [b((.34,.03,.8),wood_,(-1.3+q,-.12,z)) for q in(-.22,.22) for z in(1.,2.)]; b((1.05,.1,.4),LT if lit else GL,(-1.3,-.06,2.95)); b((.07,.07,.07),BRASS,(-.95,-.15,1.4)); b((1.7,.7,.18),TRIM,(-1.3,-.35,.09)); b((1.4,.4,.18),TRIM,(-1.3,-.2,.27)); [b((1.0,.06,1.7),LT if lit and x>1 else GL,(x,-.06,1.75),bv=0) for x in(.35,1.55)]; [b((.05,.1,1.7),wood_,(x,-.08,1.75)) for x in(.35,1.55)]; [b((1.0,.1,.05),wood_,(x,-.08,1.75)) for x in(.35,1.55)]
        [b((.035,.035,1.05),BLK,(-.5+i*.17,-.75,.55),bv=0) for i in range(17)]; b((2.8,.05,.05),BLK,(.87,-.75,1.05))
    return fuse(L)
def lamppost(on):
    L=[lathe([(.22,0),(.22,.12),(.16,.2),(.13,.7),(.09,.8),(.06,.95),(.05,2.9),(.09,2.95),(.05,3.02)],IGR,seg=16),beam((-.32,0,2.8),(.32,0,2.8),.035,.035,IGR),lathe([(.13,0),(.22,.42),(.24,.42)],LAMPG,(0,0,3.04),seg=6),lathe([(.27,0),(.16,.16),(.06,.2),(.05,.3),(0,.33)],IGR,(0,0,3.46),seg=6)]+[beam((.13*math.cos(a),.13*math.sin(a),3.04),(.23*math.cos(a),.23*math.sin(a),3.47),.025,.025,IGR) for a in np.arange(6)*PI/3]; return fuse(L)
def street(mode='day',back=True):
    global EXP,WIN,CURT,SLATE,POT,LAMPG,B1,B2; us=mode=='us'; dark=mode in('dusk','night'); g=N('win'); g.b.inputs['Base Color'].default_value=hexc('#1b2026'); g.b.inputs['Roughness'].default_value=.08; WIN=(g.m,glow('lit','#ffb35a',{'night':2.4,'dusk':2.2}.get(mode,.6))); CURT=paintmat('curt','#d8c8a8',.9,0,0,.1); SLATE=scanned('slate','roof_slates_02',.45,'#aab0ba'); POT=paintmat('pot','#b4643c',.7,0,0,.4); LAMPG=glow('lampg','#ffd08a',9. if dark else .25)
    if mode in('day','later'): EXP=.35; sky('kloofendal_48d_partly_cloudy_puresky',.85,.6,((-.6,-.6,.55),4.2,'#ffe0b0' if mode=='day' else '#ffc98a',.012))
    elif us: EXP=.3; sky('kloofendal_48d_partly_cloudy_puresky',.9,2.4,((.6,-.6,.6),4.8,'#ffe6b8',.012))
    elif mode=='dusk': EXP=.6; sky('belfast_sunset_puresky',.5,1.2,((-.75,-.6,.3),2.3,'#ff8f4a',.03))
    else: EXP=.7; sky('qwantani_night_puresky',.16,1.,((-.5,-.7,.7),.38,'#7f9cff',.03))
    B1=scanned('b1','red_brick_03',1.15,'#d08a70' if not us else '#e09a78',.7); B2=scanned('b2','brick_wall_006',.42,'#d8a878',.8); P_=scanned('pav','pavement_02',.5,'#a7a49c',.85,1.,0,True)
    road=scanned('road','dry_ground_01',.4,'#e8c79a',.8,1.2,0,True) if us else scanned('road','cobblestone_floor_08',.36,'#c9bfb2',.75,1.6,.35 if dark else .1,True); plane(-34,34,-14,95,0,road,160,.05)
    pr=[house(1,B1,TEAL,True,.6*dark,us),house(2,B2,NAVY,False,.5*dark,us),house(3,B1,MAR,False,.5*dark,us),house(4,B2,MAR,True,.6*dark,us)]; [setattr(o,'location',(0,0,-90)) for o in pr]
    for s in(-1,1):
        [cp(pr[(i+(s>0))%4],(s*(7.92+4.6*i),7.6,.14)) for i in range(5)]; [cp(pr[(i+2*(s>0)+1)%4],(s*5.58,9.92+4.6*i,.14),-s*PI/2) for i in range(12)]
        box((30,2.3,.16),P_,(s*19,6.5,.07),bev=0); box((1.6,60,.16),P_,(s*4.8,37.6,.07),bev=0); k=box((.86,.26,.2),TRIM,(0,0,-90),bev=.03); [cp(k,(s*(4.4+i*.9),5.3,.08)) for i in range(16)]; [cp(k,(s*3.98,6.2+i*.9,.08),PI/2) for i in range(26)]
    if not us:
        q=lamppost(dark); q.location=(0,0,-90); W_=[(s*4.45,y,.14) for y in(5.9,17,28,39) for s in(-1,1)]; [cp(q,p) for p in W_]
        if dark: [bulb((x*.94,y-.2,3.4),90,'#ffbf78',.15) for x,y,_ in W_[:4]]
        # the clock tower at the end of the street
        TS=scanned('ts','rock_boulder_dry',.12,'#d9bf8e',.7); L=[box((8,8,44),TS,(0,0,22),bev=0),box((9.4,9.4,1.2),TS,(0,0,31)),box((9.4,9.4,1.2),TS,(0,0,42)),lathe([(6.4,0),(5.2,3),(3.4,5),(3.4,8),(2.6,9),(.3,18),(0,19)],SLATE,(0,0,44),(0,0,PI/4),4)]+[box((.7,.5,29),TS,(x,-4.2,15.5),bev=0) for x in(-3.6,-1.8,0,1.8,3.6)]+[lathe([(.5,0),(.5,3),(0,6)],TS,(x,y,42),seg=6) for x in(-4.4,4.4) for y in(-4.4,4.4)]; t=fuse(L); t.location=(.6,92,0); F=glow('face','#ffe9b8',2.2 if dark else .5); lathe([(0,.0),(3.5,.0)],F,(.6,87.3,36.6),(PI/2,0,0),40); lathe([(3.4,0),(3.9,.3),(3.9,-.3)],BRASS,(.6,87.3,36.6),(PI/2,0,0),40); beam((.6,87,36.6),(1.9,87,38.5),.25,.4,BLK); beam((.6,87,36.6),(.6,87,39.5),.18,.3,BLK)
        L=[box((20,6,15),TS,(x,0,7.5),bev=0) for x in(-14.5,15.5)]+[lathe([(.7,0),(.7,2),(0,5)],TS,(x,-3,15),seg=6) for x in range(-24,28,4) if abs(x-.6)>5]; fuse(L).location=(0,94,0)
    else:
        for x in(-4.5,4.5): L=[beam((0,0,0),(0,0,7.2),.2,.2,OLD),beam((-1,0,6.7),(1,0,6.7),.1,.12,OLD),beam((-.8,0,6.1),(.8,0,6.1),.1,.12,OLD)]; f=fuse(L); f.location=(0,0,-90); [cp(f,(x,y,.1)) for y in(6,18,30,42)]; [curve([[(x+q,6+i*1.2,6.8-.35*math.sin((i%10)/10*PI)) for i in range(32)]],.012,BLK,1) for q in(-.9,.9)]
        L=[lathe([(0,0),(3,0),(3,5),(3.2,5),(0,7.4)],wood('tank','#5a3a24','#94663c','#b98a56'),(0,0,11),seg=20)]+[beam((x,y,0),(x*.8,y*.8,11),.4,.4,OLD) for x in(-2.4,2.4) for y in(-2.4,2.4)]; fuse(L).location=(-.8,62,0); rr=random.Random(4); [put('island_tree_02',(rr.uniform(-14,14),rr.uniform(66,80),0),rr.uniform(1.6,2.4),rr=rr,k=0) for _ in range(12)]
    hz=mistmat({'day':'#dfe6ea','later':'#f0dcc0','dusk':'#a86a58','night':'#1c2742','us':'#e0d2b4'}[mode],.5 if mode=='night' else .3 if mode=='dusk' else .17,.5); [card((x,y,z),w,h,hz) for x,y,z,w,h in[(-6,26,4,40,14),(5,44,8,60,24),(0,66,12,90,40)]]; rr=random.Random(6)
    for n,x,y,s in(('wine_barrel_01',4.75,7.1,1.),('wine_barrel_01',5.35,6.9,1.),('wooden_crate_01',-4.8,7.0,1.),('wooden_crate_01',-5.4,6.7,1.),('wicker_basket_01',-4.75,6.2,1.)): put(n,(x,y,.15),s,rr=rr,k=0)
    return us
# ---- the signals
class Signal: # iron column, two railway arms, a gas lantern. at(): lift the arms 0..1, wobble; lamp(red,green)
    def __init__(s,x=0.,y=1.6,lantern=True,arms=True):
        s.p=V((x,y,0)); s.e=empty((x,y,0)); C=[(.42,0),(.42,.16),(.34,.2),(.3,.55),(.2,.66),(.15,.8),(.13,1.6),(.17,1.64),(.17,1.72),(.12,1.76),(.1,3.0),(.16,3.05),(.2,3.4),(.12,3.5),(.12,3.62)]; lathe(C,IGR,seg=20,parent=s.e); [lathe([(r,-.03),(r+.03,0),(r,.03)],BRASS,(0,0,z),seg=24,parent=s.e) for r,z in((.15,.8),(.17,1.68),(.18,3.2))]
        s.a=[]
        if arms:
            for q in(-1,1): e=empty((q*.1,-.24,3.2),s.e); box((1.35,.05,.34),RED,(q*.78,0,0),parent=e); box((.17,.06,.345),WHT,(q*1.12,0,0),parent=e); lathe([(0,-.05),(.13,-.05),(.13,.05),(0,.05)],BRASS,(0,-.02,0),(PI/2,0,0),20,e); s.a.append((q,e))
            s.w=empty((.0,-.3,1.12),s.e); lathe([(.16+.02*math.cos(a),.02*math.sin(a)) for a in np.linspace(0,2*PI,9)],BRASS,(0,0,0),(PI/2,0,0),24,s.w); [box((.3,.025,.025),BRASS,(0,0,0),(0,a,0),parent=s.w) for a in(0,PI/2)]; box((.05,.14,.05),RED,(.16,-.07,0),parent=s.w)
        s.l=empty((0,0,3.6),s.e); s.m=[]
        if lantern:
            B_=lambda *a,**k:box(*a,parent=s.l,**k); lathe([(.1,0),(.3,.06),(.5,.1),(.5,.14)],BRASS,seg=24,parent=s.l); B_((1.06,.62,.72),IGR,(0,0,.5)); [B_((.06,.06,.8),BRASS,(x,y,.5)) for x in(-.53,.53) for y in(-.31,.31)]; lathe([(.8,0),(.5,.2),(.2,.36),(.12,.36),(.12,.52),(.17,.54),(0,.7)],IGR,(0,0,.86),(0,0,PI/4),4,s.l); lathe([(0,-.07),(.07,0),(0,.07)],BRASS,(0,0,1.58),seg=16,parent=s.l)
            for q,c in((-1,'#ff1d10'),(1,'#16e05a')): m,i=lens(f'lens{q}',c); lathe([(0,.05),(.1,.04),(.19,0)],m,(q*.26,-.33,.5),(PI/2,0,0),28,s.l); lathe([(.19,0),(.2,.07),(.235,.07),(.235,-.02)],BRASS,(q*.26,-.32,.5),(PI/2,0,0),28,s.l); b=bulb((0,0,0),0,c,.1); b.parent=s.l; b.location=(q*.26,-.62,.5); s.m.append((i,b))
        s.fr=[]
    def at(s,k=(1,1),wob=0.,z=0.,wh=0.):
        s.e.location=s.p+V((0,0,z)); s.e.rotation_euler=(0,wob,0)
        for (q,e),v in zip(s.a,k): e.rotation_euler.y=q*(1-v)*1.38
        if s.a: s.w.rotation_euler.y=wh
    def lamp(s,r,g,e=45): 
        for (i,b),v in zip(s.m,(r,g)): i.default_value=.1+2.4*v; b.data.energy=e*v
    def frag(s): # the pieces of the lantern
        rr=random.Random(3); C=s.p+V((0,0,4.1)); M=[IGR,BRASS,IGR,RED,TEAL]
        for i in range(30): o=box((rr.uniform(.08,.34),rr.uniform(.02,.05),rr.uniform(.08,.3)),M[i%5],OFF); s.fr.append((o,C,V((rr.uniform(-4,4),rr.uniform(-5,2.),rr.uniform(-1,5.5))),V((rr.uniform(-9,9),rr.uniform(-9,9),rr.uniform(-9,9)))))
        s.j=[box((.05,.04,rr.uniform(.12,.34)),IGR,OFF,parent=None) for _ in range(9)]
    def burst(s,t,t0):
        u=t-t0
        if u<0: return
        s.l.location=OFF; [setattr(b.data,'energy',0) for i,b in s.m]; top_=s.p+V((0,0,3.66))
        for i,j in enumerate(s.j): a=i/9*2*PI; j.location=top_+V((math.cos(a)*.14,math.sin(a)*.14,.05)); j.rotation_euler=(-math.sin(a)*.5,math.cos(a)*.5,a)
        for o,c,v,w in s.fr:
            p=c+v*u+V((0,0,-4.9*u*u)); T=(v.z+math.sqrt(v.z**2+4*4.9*(c.z-.04)))/9.8
            if u>T: p=c+v*T+V((v.x,v.y,0))*.12*(1-math.exp(-(u-T)*5)); p.z=.04+.18*abs(math.sin((u-T)*11))*math.exp(-(u-T)*5)
            o.location=p; o.rotation_euler=w*min(u,T)
class Smoke: # puffs that rise from a point
    def __init__(s,src,kind='dustk',n=12,rate=7.,size=1.3,v=(.3,0,1.6),spread=.3): s.src,s.n,s.rate,s.k,s.v,s.sp=V(src),n,rate,size,V(v),spread; s.o=[Cut([f'{kind}{i%3}'],560,560,1.).o for i in range(n)]
    def at(s,t,t0=-99.,t1=99.):
        b=math.floor(t*s.rate)
        for i,o in enumerate(s.o):
            k=b-((b-i)%s.n); q=k/s.rate; u=(t-q)*s.rate/s.n; r=random.Random(k)
            if not t0<=q<=t1: o.location=OFF; continue
            o.location=s.src+s.v*(t-q)+V((r.uniform(-1,1),r.uniform(-.3,.3)+.3,r.uniform(-.5,.5)))*s.sp*(.3+u); z=s.k*r.uniform(.6,1.1)*(.3+u**.6)*(1 if u<.7 else (1-u)/.3); o.scale=(max(z,1e-3),)*3
class Boom:
    def __init__(s,sig,t0): p=sig.p+V((0,-.5,4.1)); sig.frag(); s.t0=t0; s.s=sig; s.f=Flash(p,t0,3000,1.5); s.p=[Puffs(p+V((0,-.2,0)),t0,12,'f',1.5,2.0,1.4,.6),Puffs(p,t0+.12,12,'k',1.7,2.3,1.5,1.5)]; s.k=Smoke(sig.p+V((0,-.1,3.8)),n=14,rate=8,size=1.3); s.h=Smoke(sig.p+V((0,-.2,3.75)),'dustf',5,9,.5,(0,0,1.1),.12)
    def at(s,t): s.f.at(t); [p.at(t) for p in s.p]; s.k.at(t,s.t0+.2); s.h.at(t,s.t0+.05); s.s.burst(t,s.t0)
# ---- cabs, built from parts; the horse and the driver are drawn
def wheel(par,loc,r,mat,n=12,w=.07,tyre=None): # rolls about y
    e=empty(loc,par); L=[lathe([(r*.88,-w/2),(r,-w/2),(r,w/2),(r*.88,w/2),(r*.88,-w/2)],mat,rot=(PI/2,0,0),seg=40),lathe([(r,-w/2),(r+.02,-w/2),(r+.02,w/2),(r,w/2)],tyre or IRON,rot=(PI/2,0,0),seg=40),lathe([(0,-w*1.3),(r*.13,-w*1.3),(r*.17,0),(r*.13,w*1.3),(0,w*1.3)],mat,rot=(PI/2,0,0),seg=16)]+[box((r*.8,w*.45,.035),mat,(math.cos(a)*r*.5,0,-math.sin(a)*r*.5),(0,a,0),.006) for a in np.arange(n)*2*PI/n]; fuse(L,e); return e
class Cab:
    def __init__(s,horse,driver,col=None,wc=None,hk=1.2,dk=.95):
        s.e=E=empty(); col=col or MAR; wc=wc or YEL; L=[]; b=lambda sz,m,l,r=(0,0,0),bv=.02:L.append(box(sz,m,l,r,bv)); s.w=[wheel(E,(.1,y,.66),.66,wc) for y in(-.74,.74)]
        b((1.5,1.05,.12),BLK,(0,0,.82)); b((1.1,1.1,1.15),BLK,(.2,0,1.45)); [b((.95,.03,.5),col,(.2,y,1.18)) for y in(-.56,.56)]; [b((.5,.03,.46),YEL,(.2,y,1.72)) for y in(-.555,.555)]; [b((.43,.04,.39),GLS,(.2,y,1.72)) for y in(-.56,.56)]; b((.06,1.0,.6),col,(-.62,0,1.15),(0,-.15,0)); [L.append(beam((-.6,y,.85),(-.42,y,2.05),.05,.05,BLK)) for y in(-.52,.52)]
        [b((.36,1.2,.05),BLK,(-.52+i*.29,0,2.05+.12*math.sin((i+.5)/5*PI)),(0,.35*(i-2)/2*1,0)) for i in range(5)]
        [b((.62,.05,.78),col,(1.1,y,1.62)) for y in(-.42,.42)]; b((.05,.85,.78),BLK,(1.4,0,1.62)); [b((.66,.03,.05),YEL,(1.1,y,2.0)) for y in(-.45,.45)]; b((.62,.85,.06),BLK,(1.1,0,1.24)); L.append(beam((.8,0,.8),(1.2,0,1.25),.3,.08,IRON))
        for y in(-.6,.6): L.append(lathe([(0,-.12),(.09,-.12),(.09,.1),(.05,.17),(0,.2)],BRASS,(-.42,y,1.5),seg=12)); L.append(lathe([(0,.0),(.065,.0)],glow('cl','#ffd890',4.),(-.42,y*1.16 if y<0 else y*1.16,1.5),(PI/2,0,0),14))
        fuse(L,E); [curve([[(-.4,y,.85),(-1.,y,.95),(-1.7,y,1.05),(-3.0,y*.8,1.1)]],.035,wc,parent=E) for y in(-.42,.42)]
        s.h=Act(horse,(0,0,0),hk); s.d=Act(driver,(0,0,0),dk)
    def at(s,t,X,y,d,hn,dn,dist=None,by=0.,bz=0.,hd=(0,0),dd=(0,0,0),bump=1.,reins=True):
        dist=X*d if dist is None else dist; j=.02*bump*math.sin(t*23+s.h.sd); s.e.location=(X,y,j+bz); s.e.rotation_euler=(0,by+.012*bump*math.sin(t*17),0 if d<0 else PI); [setattr(w.rotation_euler,'y',-dist/.66) for w in s.w]; f=-1 if d>0 else 1; s.X=X
        s.h.p=V((X-2.2*f+hd[0]*f,y,hd[1])); s.h.at(t,hn,(0,0,.05*bump*abs(math.sin(t*13)))); s.h.o.scale.x*=f; s.d.p=V((X+1.1*f+dd[0]*f,y+dd[1],1.27+bz+j*1.5+dd[2])); s.d.at(t,dn,(0,0,0),0,.05*bump,.03,11); s.d.o.scale.x*=f
        if reins: TMPC.append(curve([[(X+.75*f,y-.12,2.0+bz),(X-.6*f,y-.15,2.2+bz),(X-1.7*f,y-.1,1.5),(X-2.75*f+hd[0]*f,y-.08,1.62+hd[1])]],.014,LEA,1))
GLS=N('gls'); GLS.b.inputs['Base Color'].default_value=hexc('#26323c'); GLS.b.inputs['Roughness'].default_value=.05; GLS=GLS.m
gal=lambda c,t,r=13:f'h{c}_run{int(t*r)%6}'; go=lambda w,t:fl(t,[f'{w}_go0',f'{w}_go1'],4); HS=lambda c:[f'h{c}_run{i}' for i in range(6)]+[f'h{c}_{n}' for n in('rear0','rear1','st0','st1','st2','st3','skid','shock')]; DS=lambda w:[f'{w}_{n}' for n in('go0','go1','shock','shout','tip0','tip1')]
class Item:
    def __init__(s,n,k=1.,w=560,h=560): s.c=Cut(n if isinstance(n,list) else [n],w,h,k); s.o=s.c.o
    def at(s,p,a=0.,k=1.,n=None,kz=1.): n and s.c.show(n); s.o.location=p; s.o.rotation_euler=(0,a,0); s.o.scale=(k,1,abs(k)*kz)
def bez(a,b,h,k): return V(a).lerp(V(b),k)+V((0,0,4*h*k*(1-k)))
class Walkers: # people far away on the pavements
    def __init__(s,L=(('lady',-4.7,11,.5),('gent',4.7,15,-.45),('lady',4.6,24,.4),('gent',-4.8,20,-.5))): s.a=[(Act([f'{w}_run{i}' for i in range(6)],(x,y,.15),.92),v) for w,x,y,v in L]
    def at(s,t):
        for i,(a,v) in enumerate(s.a): a.at(t,a.c.n[int(t*5+i*2)%6],(.25*math.sin(t*1.3+i),v*t*1.5,0),0,.03,.02,9)
# ---- a motor car with a bonnet that folds like an accordion; faces -x
class Motor:
    def __init__(s,driver,col,dk=.95):
        s.e=E=empty(); s.w=[wheel(E,(x,y,.42),.42,WHT,10,.09,RUB) for x in(-1.2,1.15) for y in(-.66,.66)]; s.fw=s.w[:2]; L=[]; b=lambda sz,m,l,r=(0,0,0),bv=.03:L.append(box(sz,m,l,r,bv)); b((2.0,.9,.12),BLK,(.55,0,.56)); [b((1.3,.07,.62),col,(.62,y,.95)) for y in(-.56,.56)]; [b((1.32,.03,.05),BRASS,(.62,y,1.24)) for y in(-.6,.6)]; b((.09,1.1,.62),col,(-.05,0,.95)); b((.14,1.15,1.0),LEA,(1.2,0,1.1),(0,.15,0)); [b((.6,.3,.05),BLK,(x,y,.92),(0,0,0)) for x in(1.15,) for y in(-.68,.68)]; [L.append(beam((-.05,y,1.2),(.05,y,1.85),.04,.04,BRASS)) for y in(-.5,.5)]; L.append(beam((.05,-.52,1.85),(.05,.52,1.85),.04,.04,BRASS)); L.append(lathe([(.2,-.015),(.22,0),(.2,.015)],BLK,(.24,0,1.5),(0,-.9,0),20)); fuse(L,E)
        s.s=[box((.125,.86-.04*(i>5),.52-.02*i),col if i%2 else BLK,(0,0,0),bev=.02,parent=E) for i in range(8)]; s.n=empty((0,0,0),E); q=[box((.1,.8,.62),BRASS,(0,0,.86)),box((.03,.66,.48),BLK,(-.05,0,.86)),box((.09,1.4,.09),BRASS,(-.2,0,.5))]+[lathe([(0,.12),(.1,.1),(.15,0),(.15,-.03),(0,-.03)],BRASS,(-.12,y,1.0),(0,-PI/2,0),20) for y in(-.52,.52)]+[lathe([(0,0),(.13,0)],glow('hl','#fff0c0',3.),(-.1,y,1.0),(0,-PI/2,0),20) for y in(-.52,.52)]; fuse(q,s.n); s.d=Act(driver,(0,0,0),dk)
    def at(s,t,X,y,d,dn,k=1.,dist=None,by=0.,dz=0.,bz=0.,shk=1.):
        f=-1 if d>0 else 1; dist=X*d if dist is None else dist; j=.018*shk*math.sin(t*41); s.e.location=(X,y,j+bz); s.e.rotation_euler=(0,by*1.,0 if d<0 else PI); [setattr(w.rotation_euler,'y',-dist/.42) for w in s.w]; g=1.02*k
        for i,o in enumerate(s.s): o.location=(-.14-(i+.5)*g/8*1.12,0,.86+(1-k)*.05*(-1)**i); o.rotation_euler=(0,(1-k)*.75*(-1)**i,0); o.scale=(1,1,1+(1-k)*.35)
        s.n.location=(-.14-g*1.12-.04,0,0); [setattr(w.location,'x',-1.2+(1-k)*.75) for w in s.fw]; s.d.p=V((X+.42*f,y,.62+j*2+dz+bz)); s.d.at(t,dn,(0,0,0),0,.04*shk,.03,12); s.d.o.scale.x*=f
def ctrack(L,t): # camera keys [(time,(pos),(target),fov)]
    for a,b in zip(L,L[1:]):
        if t<=b[0] or b is L[-1]: k=sm(sg(t,a[0],b[0])); return V(a[1]).lerp(V(b[1]),k),V(a[2]).lerp(V(b[2]),k),mix(a[3],b[3],k)
HAND=lambda t,a=.012:V((a*math.sin(t*2.3),0,a*math.sin(t*3.1+1)))
# ================= the shots
def s_hook():
    street('dusk'); S=Signal(0,2.4); B0=CUE[0]; BM=Boom(S,B0); C=Act(['c_stand']+[f'cs_{n}' for n in('fly0','fly1','sit0','sit1','sit2','cough')],(0,0,0),1.08); K=Act(['k_shock','k_laugh0','k_laugh1','k_laugh2'],(1.08,.5,0),1.05); C1=Cab(HS('a')+['ha_hel0','ha_hel1','ha_hel2'],['dra_go0','dra_shock','dra_shout'],MAR); C2=Cab(HS('b'),['drb_go0','drb_shock','drb_shout'],TEAL,RED); HE=Item('helmet',.78); LAND=B0+1.0; HL=B0+2.15; PF=Puffs((-.2,-1.45,.1),LAND,9,'g',1.,1.7,.7,.8); WK=Walkers()
    def tick(t):
        S.at((1,.35+.1*math.sin(t*9)),.1*math.sin((t-B0)*22)*math.exp(-(t-B0)*3) if t>B0 else 0); S.lamp(t<B0,0,60); BM.at(t); WK.at(t); u=sg(t,B0,LAND); a,b=V((.75,1.7,0)),V((-.2,-1.45,0))
        if t<B0: C.p=a; C.at(t,'c_stand')
        elif t<LAND: C.p=bez(a,b,1.55,u); C.at(t,fl(t,['cs_fly0','cs_fly1'],10)); q=-2*PI*sm(u); C.o.rotation_euler.y=q; r=V((math.sin(q)*.95,0,math.cos(q)*.95)); C.o.location=C.p+V((0,0,.95))-r
        else: v=t-LAND; C.p=b; C.at(t,'cs_sit0' if v<.45 else fl(v,['cs_sit1','cs_sit0','cs_sit2','cs_cough','cs_cough','cs_sit1'],4),(0,0,-.22+.35*abs(math.sin(v*9))*math.exp(-v*6)),0,0,.03,6); C.o.scale.z*=1-.3*math.exp(-v*9)
        PF.at(t); re=t<1.75; hx=-.05*math.sin(t*3); C1.at(t,2.05+.25*sg(t,B0,.8),4.0,-1,('ha_st0' if t<B0 else fl(t,['ha_rear0','ha_rear1'],7)) if re else fl(t,['ha_st3','ha_st0'],3) if t<HL else fl(t-HL,['ha_hel0','ha_hel0','ha_hel1','ha_hel2','ha_hel2'],4),'dra_shock' if t<2 else 'dra_shout',0,-.12*re*(t>B0),0,hd=(0,.12*math.sin(t*8)**2*re),bump=.5)
        C2.at(t,-4.6,5.0,1,fl(t+.1,['hb_rear1','hb_rear0'],6) if t<2.6 else fl(t,['hb_shock','hb_st0'],3),fl(t,['drb_shock','drb_shout'],3),0,bump=.4)
        K.at(t,'k_shock' if t<LAND+.25 else fl(t,['k_laugh0','k_laugh1','k_laugh0','k_laugh2'],5),(.25*(1-E3((t-.3)/.8)),0,0),0,.1*(t>LAND),.04,15)
        hh=C1.h.o.location+V((-.80,-.06,1.80)); s0=V((.75,1.6,1.6)); k=sg(t,B0,HL); HE.at(OFF if t<B0 or t>=HL else bez(s0,hh,2.0,k),k*15,1)
        p,q,f=ctrack([(0,(.3,-4.9,.95),(.1,2.2,2.7),60),(B0+.5,(.2,-5.3,1.0),(0,1.5,2.35),58),(LAND+.35,(.15,-5.8,1.3),(.18,-.5,1.45),48),(DUR,(.12,-5.35,1.35),(.18,-.5,1.5),47)],t); look(p,q,f,(0,0 if t<LAND else -1.2,1.2),9.); cam.location+=shake(t,[(B0,.16),(LAND,.08),(HL,.03)])+HAND(t)
    return tick
def s_traffic():
    street('day'); C=Act([f'c_spin{i}' for i in range(4)]+['c_shock'],(0,1.85,0),1.08); near=[Cab(HS('c'),DS('dra'),TEAL,RED),Cab(HS('a'),DS('drb'),MAR)]; far=[Cab(HS('b'),DS('drc'),NAVY,YEL),Cab(HS('a'),['k_drive0','k_drive1'],MAR,RED),Cab(HS('c'),DS('drb'),IGR)]; A_,NB=CUE; G_=Act([f'gent_run{i}' for i in range(6)]+['gent_leap','gentb_leap']+[f'gentb_run{i}' for i in range(6)],(0,0,0),1.05); LD=Act([f'lady_run{i}' for i in range(6)]+['lady_leap'],(0,0,0),1.0); T=Item(['topper','topperf'],.8,560,640); PP=[Item(f'paper{i%3}',.42) for i in range(7)]; JP=max(1.0,A_-.1); V0=6.6; TF=JP+.52; HX=-.15; PF=[Puffs((.6,-1.6,0),JP+.62,8,'d',.8,1.4,.5,.7),Puffs((HX,-.6,0),TF,6,'d',.5,.9,.3,.5)]; WK=Walkers()
    def tick(t):
        WK.at(t); X=HX-.1+V0*(t-TF); near[0].at(t,X,.15,1,gal('c',t),fl(t,['dra_shout','dra_go1'],3)); near[1].at(t,X-V0*1.55-3.2,.15,1,gal('a',t+.1),go('drb',t))
        for i,c in enumerate(far): c.at(t,4.2+6.4*i-6.4*t,3.75,-1,gal('bac'[i],t+.13*i),fl(t,['k_drive0','k_drive1'],4) if i==1 else go(['drc','','drb'][i],t))
        a=t*11; C.at(t,fl(t,[f'c_spin{i}' for i in range(4)],9),(.42*math.sin(t*2.6),.1*math.cos(t*2.6),0),0,.12,.03,14); C.o.scale.x*=math.cos(a) if abs(math.cos(a))>.12 else .12
        if t<JP: G_.p=V((mix(-2.3,-.1,t/JP),-1.0,0)); G_.at(t,G_.c.n[int(t*15)%6],(0,0,0),.05,.08)
        elif t<JP+.62: k=(t-JP)/.62; G_.p=bez((-.1,-1.0,0),(.6,-1.7,-.05),.75,k); G_.at(t,'gentb_leap',(0,0,0),.5*k)
        else: v=t-JP-.62; G_.p=V((.68+.03*math.sin(v*9),-1.7,0)); G_.at(t,G_.c.n[8+int(t*12)%6],(0,0,0),.6*math.exp(-v*4),.06,.05); G_.o.scale.z*=1-.35*math.exp(-v*7)
        k=sg(t,JP,JP+.4); fz=t>=TF; T.at(OFF if t<JP else bez((-.1,-.9,1.35),(HX,-.66,.0),.35,k)+(V((0,0,.25*abs(math.sin((t-TF)*10))*math.exp(-(t-TF)*5))) if fz else V((0,0,0))),0 if fz else 2*PI*k,1.15 if fz else 1,'topperf' if fz else 'topper'); [p.at(t) for p in PF]
        LD.p=V((2.6-1.5*t,2.9,0)); LD.at(t,'lady_leap' if .8<t%1.6<1.25 else fl(t,[f'lady_run{i}' for i in range(6)],14),(0,0,.5*max(0,math.sin((t%1.6-.8)/.45*PI)) if .8<t%1.6<1.25 else 0),0,.05); LD.o.scale.x*=-1
        for i,p in enumerate(PP): u=t+i*.7; p.at((-2.4+((i*1.37+u*1.5)%4.8),-.8+.5*(i%4),1.6+.9*math.sin(u*1.7+i)+.25*(i%3)),.9*math.sin(u*3+i),math.cos(u*4+i)*.8+.25)
        x=mix(-.45,.45,sm(t/DUR)); look((x,-7.1+.25*t,1.75),(x*.7,1.2,1.62),44,(0,1,1.2),9.); cam.location+=HAND(t,.02)+shake(t,[(JP+.62,.04),(TF,.03)])
    return tick
def s_ignore():
    street('day'); Hx,NC=CUE; V0=3.5; C=Act([f'c_mill{i}' for i in range(6)]+['c_shock','c_oh','c_stand','c_blink'],(0,1.7,0),1.12); K=Cab([f'ha_wh{i}' for i in range(6)]+HS('a'),['k_drive0','k_drive1','k_laugh0','k_laugh1'],MAR); F=[Cab(HS('b'),DS('dra'),TEAL,RED),Cab(HS('c'),DS('drc'),NAVY)]; Wh=Item('whistle',.62); TS=Hx+.12; WK=Walkers(); PP=[Item(f'paper{i}',.4) for i in range(3)]; PF=Puffs((0,.9,0),TS+.35,8,'d',.8,1.8,.6,.8)
    def tick(t):
        WK.at(t); st=t>=TS; X=3.05-V0*(t-TS); K.at(t,X,.75,-1,(f'ha_wh{int(t*13)%6}' if st else gal('a',t)),fl(t,['k_drive0','k_drive1','k_laugh1'],4)); F[0].at(t,-2.2+5.5*t,4.2,1,gal('b',t),go('dra',t)); F[1].at(t,-13.5+5.5*t,4.2,1,gal('c',t),go('drc',t))
        away=t>TS+1.3; C.at(t,fl(t,[f'c_mill{i}' for i in range(6)],11) if not st else fl(t,['c_shock','c_oh'],6) if not away else fl(t,['c_oh','c_blink','c_stand','c_blink'],3.2),(.05*math.sin(t*7),0,0),0,.06*(not away),.03,12); m=V((-.2+.03*math.sin(t*20),1.5,.96)); Wh.at(m if not st else OFF,.12*math.sin(t*25),1); PF.at(t)
        for i,p in enumerate(PP): u=max(0,t-TS)+i*.5; p.at((1.2-u*1.6+i*.6,.4,.9+.6*math.sin(u*2+i)) if t>TS else OFF,2*u,math.cos(u*4))
        a=mix(-.33,.26,sm(t/DUR)); D=6.2-.5*sm(t/DUR); cx_=D*math.sin(a); C.o.rotation_euler.z=a*.8; look((cx_,1.7-D*math.cos(a),1.65),(0,1.5,1.6),46,(0,1.5,1.3),8.); cam.location+=HAND(t,.02)+shake(t,[(TS+.2,.03),(TS+.5,.04)])
    return tick
def s_pole():
    street('day'); UP,AR,LN,EN=CUE; S=Signal(0,1.75,False); C=Act(['c_crank0','c_crank1','c_point0','c_point1','c_shock','c_proud','c_proud1'],(.92,1.55,0),1.08); K=Cab(HS('a')+[],['k_talk0','k_talk1','k_talk2','k_talk3','k_grab','k_shock','k_lookup','k_drive0'],MAR); F=[Cab(HS('b'),DS('drb'),NAVY),Cab(HS('c'),DS('dra'),TEAL,RED)]; PF=[Puffs((0,1.4,0),q,9,'d',.9,1.5,.7,.8) for q in(.12,.72)]; HT=Item('cabhat',.95,700,800); t0,t1=.12,max(.62,min(UP+.35,.9)); WK=Walkers()
    x_end=-1.98
    def KX(t): a=sg(t,LN-1.2,LN+.15); return mix(6.5,-.35,E3(a)) if t<LN+.15 else mix(-.35,x_end,sg(t,LN+.15,EN+.1)) if t<EN+.1 else x_end-.35*sm(sg(t,EN+.1,EN+.9))
    def tick(t):
        WK.at(t); k=sg(t,t0,t1); z=-3.75*(1-E3(k))+(.22*math.sin((t-t1)*22)*math.exp(-(t-t1)*7) if t>t1 else 0); r=lambda q:(E3((t-q)/.16)*1.0+.16*math.sin((t-q)*24)*math.exp(-(t-q)*6)) if t>q else 0; dn=sg(t,LN+.4,EN-.3); up=E3((t-EN+.02)/.22) if t>EN else 0; L_=r(AR)*(1-.92*sm(dn))+.92*up+(.14*math.sin((t-EN)*20)*math.exp(-(t-EN)*4) if t>EN else 0); S.at((L_,r(AR+.14)+.08*math.sin(t*5)*(t>AR+.6)),.03*math.sin(t*17)*math.exp(-max(0,t-t1)*2),z,t*7); [p.at(t) for p in PF]
        C.at(t,'c_shock' if t<t1-.1 else fl(t,['c_crank0','c_crank1'],7) if t<AR+.5 or LN+.2<t<EN+.2 else fl(t,['c_point0','c_point1'],5) if t<LN+.2 else fl(t,['c_proud1','c_proud'],4),(0,0,.5*math.sin(sg(t,.12,.55)*PI)),0,.03,.03,12)
        X=KX(t); mv=LN-1.2<t<EN; K.at(t,X,.75,-1,gal('a',t,9 if t<LN else 6) if mv else fl(t,['ha_st0','ha_st3','ha_st1'],3),(fl(t,['k_talk1','k_talk0','k_talk2','k_talk3','k_talk1','k_talk2'],6.5) if LN-.1<t<EN-.02 else 'k_drive0' if t<EN else 'k_grab' if t<EN+.45 else fl(t,['k_lookup','k_shock'],3.5)),bump=.7)
        tip=S.e.location+V((-(.1+1.3*math.cos((1-L_)*1.38)),-.3,3.2-1.3*math.sin((1-L_)*1.38)+.14)); HT.at(OFF if t<EN+.03 else V((X+1.1,.7,2.36)).lerp(tip,E3((t-EN)/.2))+V((0,0,.12*abs(math.sin((t-EN)*12))*math.exp(-(t-EN)*3))),.25*math.sin((t-EN)*11)*math.exp(-(t-EN)*2.)) 
        F[0].at(t,-1.+6*t,4.3,1,gal('b',t),go('drb',t)); F[1].at(t,3+-6*t+9*(t>2.4)*2,5.0,-1,gal('c',t),go('dra',t))
        p,q,f=ctrack([(0,(.35,-4.7,1.1),(.35,1.6,1.3),46),(t1+.1,(.3,-5.1,1.2),(.25,1.6,2.25),50),(LN-.35,(.3,-5.3,1.5),(.25,1.6,2.35),50),(LN+.25,(.2,-4.9,2.35),(.15,.8,2.2),41),(DUR,(-.35,-4.9,2.4),(-.45,.8,2.35),42)],t); look(p,q,f,(0,1.,2),8.); cam.location+=HAND(t)+shake(t,[(t0,.05),(t1,.08),(AR+.12,.04),(AR+.26,.04),(EN+.1,.04)])
    return tick
def s_night():
    street('night'); HIT,SC=CUE; S=Signal(0,1.9,False); C=Act(['c_crank0','c_crank1','c_shock','c_cling0','c_cling1'],(0,0,0),1.08); K=Cab(HS('a'),['k_drive0','k_drive1','k_grab','k_nos0','k_nos1','k_talk1'],MAR); F=Cab(HS('b'),DS('dra'),TEAL,RED); SF=Item(['scarf0','scarf1'],.95); PF=[Puffs((.35,1.0,.3),HIT,10,'g',1.0,1.9,1.,.9)]; fog=mistmat('#44557e',.5,.7); FG=[card((x,y,z),7,3.2,fog) for x,y,z in((-2,-.8,.5),(2,.0,.8),(0,4.,1.3),(-3,5,2.),(3,6,2.2))]; f0=[o.location.x for o in FG]; bl=bulb((0,0,0),60,'#ffc070',.1); lamp((-3,-5,5),(0,1.2,1.4),2.5,120,'#b9ccff'); XH=.95
    def tick(t):
        u=t-HIT; X=XH+7.2*max(0,-u)+(.28*E3(u/.35) if u>0 else 0); w=-.2*math.sin(u*13)*math.exp(-u*1.5) if u>0 else 0; S.at((.55+.45*math.sin(t*7),.55-.45*math.sin(t*7)) if u<0 else (1+.1*math.sin(t*15),.9),w,0,t*8); [p.at(t) for p in PF]
        K.at(t,X,1.05,-1,gal('a',t) if u<0 else fl(u,['ha_shock','ha_skid','ha_shock'],5) if u<.8 else fl(t,['ha_st0','ha_st3','ha_st1'],3),fl(t,['k_drive0','k_drive1'],4) if u<0 else 'k_grab' if u<.6 else fl(t,['k_nos0','k_nos1'],4) if t>SC else 'k_talk1',by=(-.22*math.exp(-u*3.5)*abs(math.cos(u*9)) if u>0 else 0),bz=.0)
        c=math.sin(w); 
        if u<-.18: C.p=V((-.82,1.7,0)); C.at(t,fl(t,['c_crank0','c_crank1'],7) if u<-.6 else 'c_shock',(0,0,.0),0,.04)
        else: k=sg(t,HIT-.18,HIT+.12); h=1.3*k; C.p=V((mix(-.82,-.36,k)+w*(h+1),1.62,h-.25*sg(t,HIT+.5,DUR))); C.at(t,fl(t,['c_cling0','c_cling1'],6 if u<1 else 3),(0,0,.0),w*1.,0,.03,16)
        k=sg(t,SC-.1,SC+.35); a=V((X+1.1,.9,2.0)); tp=S.p+V((.8+w*3.2,-.33,2.36)); SF.at(OFF if t<SC-.1 else bez(a,tp+V((0,0,0)),1.0,k),2*PI*k if k<1 else .12*math.sin(t*5),1,'scarf0' if int(t*5)%2 else 'scarf1')
        F.at(t,-1.4-5.5*t,5.0,-1,gal('b',t),go('dra',t)); [setattr(o.location,'x',x+(.5 if i%2 else -.45)*t) for i,(o,x) in enumerate(zip(FG,f0))]; bl.location=(X-.7,.2,1.5)
        p,q,f=ctrack([(0,(-.7,-5.4,1.6),(-.25,1.7,1.9),44),(HIT-.1,(.1,-5.6,1.7),(.35,1.7,1.95),46),(HIT+.35,(1.0,-6.0,1.8),(.98,1.5,1.98),50),(DUR,(.95,-5.7,1.85),(.98,1.5,2.0),49)],t); look(p,q,f,(0,1.3,1.5),9.); cam.location+=HAND(t)+shake(t,[(HIT,.14)])
    return tick
def s_lamp():
    street('night'); L0,RD,GR,GO=CUE; S=Signal(0,1.7); C=Act(['c_point0','c_point1','c_shock','c_proud','c_proud1','c_bow0','c_bow1','c_happy'],(-.95,1.2,0),1.08); K=Cab(HS('a'),['k_drive0','k_drive1','k_slide0','k_slide1','k_grind0','k_grind1'],MAR); F=Cab(HS('c'),DS('drc'),TEAL,RED); lamp((-3,-5,5),(0,1.2,1.4),2.5,120,'#b9ccff'); DP=min(L0+.1,RD-.3); PF=[Puffs((0,1.3,3.7),DP,7,'g',.6,1.2,.5,.6),Puffs((.4,3.0,0),RD+.25,9,'d',.9,1.5,.5,.9)]; LG=V((0,0,3.6)); XS=3.15; bl=bulb((0,0,0),60,'#ffc070',.1)
    def tick(t):
        u=t-DP; S.l.location=LG+V((0,0,4.2*(1-min(1,t/DP))**1.0 if u<0 else .12*abs(math.sin(u*14))*math.exp(-u*6))); S.l.rotation_euler.y=.5*(1-min(1,t/DP))*math.sin(t*9); red=RD<=t<GR; S.lamp(1.*red,1.*(t>=GR),75); S.at((1.,1.) if t<GR else (mix(1,.5,E3((t-GR)/.3)),mix(1,.86,E3((t-GR-.1)/.3))),.05*math.sin(u*18)*math.exp(-u*4) if u>0 else 0,0,t*3); [p.at(t) for p in PF]
        s0=RD-.25; sk=sg(t,s0,s0+.8); X=XS+6.5*(s0-t)+2.4 if t<s0 else XS+2.4*(1-E3(sk)) if t<GR+.15 else XS-1.35*(t-GR-.15); st=s0<t<GR+.15; sl=E3((t-s0-.35)/.35) if t<GR+.1 else 1-.0; 
        K.at(t,X,3.3,-1,gal('a',t) if t<s0 or t>GR+.15 else 'ha_skid' if sk<.95 else fl(t,['ha_shock','ha_st0','ha_st1'],3),fl(t,['k_drive0','k_drive1'],4) if sl<.05 else fl(t,['k_slide0','k_slide1'],8) if t<s0+1.0 else fl(t,['k_grind0','k_grind1'],7),dd=(-2.95*sl if sl>0 else 0,-.02,-.25*sl+.7*math.sin(max(0,min(1,sl))*PI)),bump=.3 if st else 1.,by=-.1*math.sin(sk*PI))
        C.at(t,fl(t,['c_point0','c_point1'],5) if t<DP else fl(t,['c_happy','c_point0'],6) if t<RD+.3 else fl(t,['c_proud','c_proud1'],3) if t<GO else 'c_bow0' if (t-GO)%1.1<.3 else 'c_bow1',(0,0,0),0,.05,.03,10); F.at(t,-3.+6*t,5.2,1,gal('c',t),go('drc',t)); bl.location=(X-.7,2.4,1.5)
        p,q,f=ctrack([(0,(.1,-5.3,2.1),(-.05,1.7,2.65),51),(RD-.15,(.1,-5.5,2.1),(0,1.7,2.7),50),(RD+.45,(.45,-6.3,1.85),(.35,1.9,2.15),44),(DUR,(.3,-6.0,1.8),(.25,1.9,2.2),43)],t); look(p,q,f,(0,1.6,2),9.); cam.location+=HAND(t)+shake(t,[(DP,.07),(s0+.6,.04)])
    return tick
def s_leak():
    street('night'); TH,B0=CUE; S=Signal(.62,1.9); BM=Boom(S,B0); C=Act(['c_happy','c_proud1','c_sniff0','c_sniff1','c_sniff2','c_oh','cs_fly0','cs_st0','cs_st1','cs_st2'],(-.42,1.1,0),1.1); GA=[Item(['gas0','gas1'],.5+.12*(i%3),560,760) for i in range(9)]; lamp((-3,-5,5),(0,1.2,1.4),2.5,120,'#b9ccff'); PF=Puffs((-.42,.6,.9),B0+.02,14,'k',1.5,1.5,1.2,1.05); SS=Smoke((-.42,.95,1.95),'dustk',7,5,.4,(.1,0,.7),.12); K=Act(['k_laugh0','k_laugh1','k_laugh2'],(.92,.6,0),1.02); WK=Walkers()
    def tick(t):
        WK.at(t); g=sg(t,TH-.2,B0); S.lamp(0,1-.75*g*(.5+.5*math.sin(t*(20+30*g))),60); s=1+.42*g**2+.05*g*math.sin(t*38); S.l.scale=(s,s,mix(1,s,.7)); S.at((.3,.3),.02*g*math.sin(t*45),0,t); BM.at(t); PF.at(t); SS.at(t,B0+.4)
        for i,q in enumerate(GA): u=(t*.75+i*.37)%1.; on=TH-.35<t<B0; q.at((.62+.8*math.sin(i*2.4)+.12*math.sin(t*4+i),.9+.2*(i%3),-.1+2.3*u) if on else OFF,.15*math.sin(t*5+i),(.35+.75*u)*(1-u**5)*sg(t,TH-.35,TH+.3)+1e-3,'gas0' if int(t*4+i)%2 else 'gas1')
        v=t-B0; C.at(t,fl(t,['c_happy','c_proud1'],5) if t<TH-.1 else fl(t,['c_sniff0','c_sniff1','c_sniff2','c_sniff1'],4) if t<B0-.35 else 'c_oh' if v<0 else 'cs_st0' if v<.75 else fl(v,['cs_st1','cs_st0','cs_st2','cs_st0','cs_st1','cs_st0'],4),(0,0,.5*math.sin(min(1,max(0,v)/.4)*PI) if v>0 else 0),0,.08*(t<TH-.1),.03,9)
        K.at(t,fl(t,['k_laugh0','k_laugh1','k_laugh2'],5),(1.6*(1-E3((v-.75)/.35)),0,0) if v>.75 else (0,0,-90),0,.08,.04,14)
        p,q,f=ctrack([(0,(.1,-4.9,1.7),(.12,1.5,2.05),51),(B0-.04,(.05,-3.7,1.6),(.12,1.3,2.05),53)],t) if v<0 else ctrack([(B0,(.1,-4.9,1.4),(.15,1.5,2.1),52),(B0+.7,(.1,-4.6,1.4),(.12,1.3,1.75),47),(DUR,(.1,-4.0,1.4),(.12,1.3,1.6),44)],t); look(p,q,f,(0,1.1,1.4),8.); cam.location+=HAND(t)+shake(t,[(B0,.17)])
    return tick
class Post: # electric signals. kind 'box': a wooden box with a pitched roof; 'tri': three lamps in an iron case
    def __init__(s,x,y,kind='box',green=False):
        s.p=V((x,y,0)); s.e=empty((x,y,0)); s.m=[]; pole=IGR if green else OLD if kind=='box' else BLK
        if kind=='box':
            beam((0,0,0),(0,0,2.75),.15,.15,pole,parent=s.e); s.b=empty((0,0,2.75),s.e); BB=lambda *a,**k:box(*a,parent=s.b,**k); BB((.78,.56,1.05),YEL,(0,0,.52)); [BB((.64,.86,.06),RED,(q*.235,0,1.22),(0,q*.75,0)) for q in(-1,1)]; me=bpy.data.meshes.new('g'); me.from_pydata([(-.38,-.27,1.04),(.38,-.27,1.04),(0,-.27,1.4)],[],[(0,1,2)]); obj('g',me,YEL).parent=s.b; lathe([(0,0),(.075,0)],RUB,(0,-.285,1.15),(PI/2,0,0),20,s.b); Z_=[('#ff1d10',.74),('#16e05a',.3)]; r=.17; yy=-.3
            s.sw=empty((.0,-.12,1.45),s.e); box((.2,.05,.3),WHT,(0,.02,0),parent=s.sw); s.lv=empty((0,-.03,-.06),s.sw); beam((0,0,0),(0,-.05,.24),.035,.035,BRASS,parent=s.lv); lathe([(0,-.05),(.05,0),(0,.05)],RED,(0,-.05,.26),seg=12,parent=s.lv); curve([[(.07,-.06,1.6),(.1,-.09,2.2),(.06,-.1,2.75)]],.014,BLK,parent=s.e)
        else:
            lathe([(.3,0),(.3,.14),(.14,.3),(.085,.4),(.075,2.35),(.12,2.4)],pole,seg=20,parent=s.e); s.b=empty((0,0,2.4),s.e); BB=lambda *a,**k:box(*a,parent=s.b,**k); BB((.62,.5,1.72),BLK if not green else IGR,(0,0,.9)); lathe([(.5,0),(.12,.2),(0,.34)],BRASS,(0,0,1.76),(0,0,PI/4),4,s.b); Z_=[('#ff1d10',1.45),('#ffb400',.9),('#16e05a',.35)]; r=.2; yy=-.27; [BB((.5,.22,.03),BLK,(0,-.36,z+.25)) for _,z in Z_]
        for c,z in Z_: m,i=lens('l'+c,c); lathe([(0,.05),(r*.6,.035),(r,0)],m,(0,yy,z),(PI/2,0,0),28,s.b); lathe([(r,0),(r+.01,.05),(r+.04,.05),(r+.04,-.02)],BRASS,(0,yy,z),(PI/2,0,0),28,s.b); b=bulb((0,yy-.35,z),0,c,.1); b.parent=s.b; s.m.append((i,b))
    def lamp(s,*v,e=12): 
        for (i,b),k in zip(s.m,v): i.default_value=.08+2.2*k; b.data.energy=e*k
def zaps(t,p,n=40,sp=1.4,seed=2): # electric sparks
    g=np.random.default_rng(seed+int(t*30)); a=g.random(n)[:,None]*.25; u=g.normal(size=(n,3))*sp+[0,-.6,.8]; TMP.append(drops(np.array(p)+u*a+[0,0,-4.9]*a*a,u*.35+1e-3,.005+.01*g.random(n)**2,SPARK))
def s_box():
    street('us'); AM,EL,PK=CUE; X0=-80. # first a corner of London far away: the lamp is swept up
    pr=[house(11,B1,NAVY,False,0),house(12,B2,MAR,True,0)]; [setattr(o,'location',(X0-2.3+4.6*i,4.6,.1)) for i,o in enumerate(pr)]; plane(X0-9,X0+9,-9,12,.02,scanned('road2','cobblestone_floor_08',.36,'#c9bfb2',.75,1.6,.1,True),60,.04); box((16,2.2,.16),TRIM,(X0,3.6,.08)); S0=Signal(X0+.55,1.6,False,False); S0.frag(); S0.burst(9,0); [setattr(o,'location',(X0+rngx,rngy,.05)) for (o,*_),rngx,rngy in zip(S0.fr,np.random.default_rng(1).uniform(-1.6,1.6,30),np.random.default_rng(2).uniform(-.6,1.6,30))]; C0=Act(['cs_st0','cs_st1','cs_st2'],(X0-.35,.9,0),1.1); SM=Smoke((X0+.55,1.5,3.75),n=9,rate=6,size=.8)
    P=Post(.3,1.7); T=Act(['t_ham0','t_ham1','t_proud0','t_proud1','t_flip','t_shock','t_wince'],(-.72,1.25,0),1.1); CR=Motor(DS('drb'),NAVY); C2=Motor(DS('drc'),MAR); BD=Item(['b_idle','b_peck','b_fly0','b_fly1'],.52,640,640); PF=[Puffs((2.4,3.6,.4),PK+.05,8,'g',.7,1.2,.6,.8)]
    def tick(t):
        if t<AM: k=sg(t,.45,1.); C0.at(t,'cs_st1' if t<.2 else 'cs_st2' if t<.55 else fl(t,['cs_st0','cs_st1','cs_st0'],6),(-.12*k,0,.4*math.sin(sg(t,.98,1.3)*PI)),0,.0,.04,9); S0.at((),.04*math.sin(t*24)*(t<.5)+1.5*k*k-.12*abs(math.sin((t-1.)*13))*math.exp(-(t-1.)*5)*(t>1.)); SM.at(t,-99,.45); look((X0-.05+.1*t,-3.9,1.45),(X0+.08,1.3,1.75),46,(X0,1,1.3),7.); cam.location+=HAND(t,.02)+shake(t,[(1.,.09)]); return
        SM.at(t,0,-1); u=t-AM; on=t>=EL; pk=t>=PK; P.lamp(1.*(on and (not pk or int(t*8)%2)),1.*(pk and int(t*8)%2==0)); P.b.rotation_euler.y=.05*math.sin(t*22)*(t<EL)+.08*math.sin((t-EL)*30)*math.exp(-max(0,t-EL)*4)*on; P.lv.rotation_euler.x=0 if not on else .9 if not pk else .9*(int(t*8)%2)
        T.at(t,fl(t,['t_ham0','t_ham1'],8) if t<EL-.28 else 't_flip' if t<EL+.15 else fl(t,['t_proud0','t_proud1'],4) if t<PK+.1 else fl(t,['t_shock','t_wince'],4),(0,0,.25*math.sin(sg(t,EL+.05,EL+.4)*PI)+.3*math.sin(sg(t,PK+.08,PK+.45)*PI)),0,.04,.03,11)
        if EL<=t<EL+.3 or (pk and t<PK+.7): zaps(t,(.3,1.5,1.55))
        sp=V((.62,1.3,1.42)); top_=V((.3,1.36,4.2)); a=sg(t,EL-.2,EL+.35); b=sg(t,PK-.6,PK-.25)
        BD.at(V((2.6,1.4,4.8)).lerp(top_,sm(a)) if b<=0 else top_.lerp(sp,sm(b)) if t<PK+.35 else sp+V((.9*(t-PK-.35),-.2,1.6*(t-PK-.35))),.0,1,(fl(t,['b_fly0','b_fly1'],14) if a<1 or 0<b<1 or t>PK+.35 else fl(t,['b_idle','b_idle','b_peck'],5) if b<=0 else fl(t,['b_peck','b_idle'],9)))
        jk=E3((t-PK-.05)/.22) if pk else 0; X=4.6-2.6*E3((t-AM-.2)/1.2)-1.75*jk+.1*math.sin((t-PK)*18)*math.exp(-max(0,t-PK)*4)*pk; CR.at(t,X,3.5,-1,go('drb',t) if not pk else fl(t,['drb_shock','drb_shout'],5),1-.0*jk,by=-.16*math.sin(sg(t,PK+.02,PK+.5)*PI)); C2.at(t,-6+4.5*u,5.0,1,go('drc',t)); [p.at(t) for p in PF]
        w=1-E3(u/.32); look((mix(.1,.2,u/3)-2.*w,-4.9+.12*u,1.75),(.05-9*w,1.6,2.05),45,(0,1.5,1.6),8.); cam.location+=HAND(t)+shake(t,[(EL,.03),(PK+.05,.06)])
    return tick
def s_crunch():
    street('us'); GR,CR=CUE; P=Post(0,4.6); P.e.scale=(1.05,)*3; A_=Motor(DS('drb'),NAVY); D_=Motor(DS('dra'),MAR); BD=Item(['b_idle','b_peck','b_bag0','b_bag1','b_fly0','b_fly1'],.62,640,640); N0=1.42; go_=min(GR,CR-.5); PF=[Puffs((0,1.6,.7),CR,12,'g',1.3,2.2,1.4,1.0),Puffs((0,1.7,.6),CR+.05,8,'k',.9,1.4,1.6,1.4)]; BT=[(lathe([(0,-.03),(.06,-.03),(.06,.03),(0,.03)],[BRASS,IRON,RED][i%3],OFF,seg=6),V((R.uniform(-2.6,2.6),R.uniform(-3,-.5),R.uniform(2,5)))) for i in range(14)]; WK=Walkers()
    def tick(t):
        WK.at(t); g=t>=go_; P.lamp(1.*(not g),1.*g,e=14); u=t-CR
        if u<0: k=1.; x=mix(2.35,N0,sg(t,go_,CR)**1.6) if g else 2.35+.5*(1-E3(t/.5)); rev=.02*math.sin(t*50)+.2*math.sin(t*8.5)*(not g)
        else: k=mix(1,.22,E3(u/.09)) if u<.55 else .22+.45*(1-math.exp(-(u-.55)*7)*math.cos((u-.55)*24)); x=N0-(1-k)*1.14+.0; rev=0
        hop=.35*math.sin(sg(t,CR+.0,CR+.38)*PI)+.12*math.sin(sg(t,CR+.38,CR+.6)*PI); by=.2*math.sin(sg(t,CR,CR+.4)*PI); dz=.55*math.sin(sg(t,CR+.03,CR+.5)*PI)
        A_.at(t,-x+rev*.4,2.1,1,fl(t,['drb_go0','drb_go1'],5) if u<-.12 else 'drb_shock' if u<.6 else fl(t,['drb_shout','drb_shock'],4),k,by=by,dz=dz,bz=hop*.5); D_.at(t,x+rev*.4,2.1,-1,fl(t,['dra_go1','dra_go0'],5) if u<-.12 else 'dra_shock' if u<.6 else fl(t+.12,['dra_shout','dra_shock'],4),k,by=by,dz=dz,bz=hop*.5)
        [p.at(t) for p in PF]; 
        for o,v in BT: o.location=V((0,1.4,.9))+v*u+V((0,0,-4.9*u*u)) if u>0 else OFF; o.rotation_euler=(u*9,u*7,0); o.location.z=max(o.location.z,.05) if u>0 else o.location.z
        if 0<u<.12: zaps(t,(0,1.4,.9),60,2.5)
        tp=P.p+V((.0,-.3,4.36)); f=sg(t,CR+.35,DUR+.2); BD.at(tp+V((1.0*f,-1.5*f,.25*f+.1*math.sin(t*9)*(f>0))) if f>0 else tp,0,-1 if f>0 else 1,fl(t,['b_bag0','b_bag1'],11) if f>0 else fl(t,['b_idle','b_idle','b_peck'],4))
        p,q,fv=ctrack([(0,(.35,-6.2,3.2),(0,2.6,2.0),55),(CR,(.1,-5.8,2.9),(0,2.5,1.95),53),(DUR,(-.1,-5.3,2.6),(0,2.5,1.95),51)],t); look(p,q,fv,(0,2,1.4),9.); cam.location+=HAND(t)+shake(t,[(CR,.15),(CR+.55,.04)])
    return tick
def s_yellow():
    street('us'); PO,YL,RD=CUE; P=Post(.42,1.7,'tri'); C=Act(['u_screw0','u_screw1','u_paint0','u_paint1','u_bite','u_bite1','u_ok0','u_ok1'],(-.52,1.25,1.35),1.08); [beam((-.78+q,1.45,0),(-.78+q,1.62,3.4),.06,.05,OAK) for q in(0,.52)]; [beam((-.78,1.46+.05*i*.3,.3+.35*i),(-.26,1.46+.05*i*.3,.3+.35*i),.05,.05,OAK) for i in range(9)]; box((.7,.45,.05),OAK,(-.52,1.3,1.33)); A_=Motor(DS('drb'),NAVY); D_=Motor(DS('drc'),MAR); BD=Item(['b_idle','b_peck'],.5,640,640); PF=[Puffs((x,2.9,.1),RD+.35,6,'d',.6,.9,.3,.6) for x in(-1.,1.4)]; WK=Walkers()
    def tick(t):
        WK.at(t); y=t>=YL; fk=1 if t>YL+.18 else int(t*24)%2; P.lamp(1.*(not y),1.*y*fk,0,e=14); pa=YL-.75
        C.at(t,fl(t,['u_screw0','u_screw1'],8) if t<pa else fl(t,['u_paint0','u_paint1'],9) if t<YL+.1 else fl(t,['u_ok0','u_ok1'],5) if t<YL+.75 else fl(t,['u_bite','u_bite','u_bite1'],4),(.04*math.sin(t*6),0,.12*abs(math.sin(sg(t,YL,YL+.5)*2*PI))),0,0,.03,11)
        s=E3((t-YL+.5)/1.5); A_.at(t,-7.+5.4*s,3.7,1,go('drb',t) if s<.97 else fl(t,['drb_tip0','drb_tip1'],4),1,by=.05*math.sin(sg(s,.8,1)*PI)); D_.at(t,8.2-6.45*s,3.7,-1,go('drc',t) if s<.97 else fl(t+.1,['drc_tip0','drc_tip1'],4),1,by=.05*math.sin(sg(s,.8,1)*PI)); [p.at(t) for p in PF]; BD.at(P.p+V((.0,-.1,4.42)),0,1,fl(t,['b_idle','b_idle','b_peck'],3.5))
        p,q,f=ctrack([(0,(.3,-4.0,3.4),(.05,1.6,3.05),48),(max(.5,YL-.8),(.2,-4.3,2.9),(.0,1.6,2.7),46),(YL+.4,(.0,-4.8,2.5),(.0,1.6,2.55),47),(DUR,(.05,-5.7,2.2),(.05,1.7,2.2),50)],t); look(p,q,f,(0,1.4,2.6),9.); cam.location+=HAND(t)+shake(t,[(YL,.02)])
    return tick
OLDC=['o_wait0','o_wait1','o_wait2','o_wait3','o_shock']
def s_wait():
    street('later'); GR,LN,EN=CUE; P=Post(-2.05,2.6,'tri',True); K=Cab(['hc_hel0','hc_hel1','hc_hel2'],OLDC,MAR); C=Act(['co_wave0','co_wave1','co_wave2','co_tap0','co_tap1'],(-.95,-.75,0),1.05); M=[Motor(DS('drb'),NAVY),Motor(DS('dra'),IGR),Motor(DS('drc'),MAR),Motor(DS('drb'),YEL)]; WK=Walkers(); PF=[Smoke((0,4.2,.5),'dustg',8,6,.5,(.6,0,.4),.3)]
    def tick(t):
        WK.at(t); g=t>=GR; P.lamp(1.*(not g),0,1.*g,e=30)
        for i,m in enumerate(M): q=4.8*max(0,t-GR+.5)+.4*t; m.at(t,-4.6-3.9*i+q*1.5 if i<4 else 0,4.3,1,fl(t+i*.2,[f"{['drb','dra','drc','drb'][i]}_{n}" for n in('go0','shout')],3),1.)
        K.at(t,.05,.95,-1,fl(t,['hc_hel0','hc_hel1','hc_hel2','hc_hel0'],2.6),fl(t,['o_wait1','o_wait0','o_wait1','o_wait2'],6) if LN<t<EN else fl(t,['o_wait2','o_wait0','o_wait3'],2.5),0,bump=.18)
        C.at(t,fl(t,['co_tap0','co_tap1'],3) if t<GR else fl(t,['co_wave0','co_wave1','co_wave2','co_wave1'],7),(0,0,0),0,.04,.03,10); PF[0].at(t)
        p,q,f=ctrack([(0,(-.95,-8.8,1.9),(-.85,1.2,2.1),51),(LN-.35,(-.9,-8.3,1.9),(-.8,1.2,2.1),51),(LN+.15,(.75,-4.0,2.5),(.95,.95,2.05),40),(EN+.1,(.8,-3.8,2.5),(1.0,.95,2.05),39),(DUR,(.6,-4.5,2.4),(.8,.95,2.05),41)],t); look(p,q,f,(0,.9,1.8),8.); cam.location+=HAND(t)
    return tick
def s_end():
    street('dusk'); SP,FX=CUE; P=Post(0,2.4,'tri',True); K=Act(OLDC+['o_duck0','o_duck1'],(.5,.5,0),1.12); H_=Act(['hc_hel0','hc_hel1','hc_hel2','hc_duck0','hc_duck1'],(-.3,1.5,0),1.25); F=Motor(DS('drb'),NAVY); FL=Flash((0,1.8,3.9),FX+.3,2500,2.2); SK=Smoke((0,2.0,4.3),'dustg',6,8,.4,(.2,0,1.),.15); UM=Item('umb',.9,1000,700); C=Act(['co_wave0','co_wave1','co_tap0'],(-1.35,3.0,0),1.0); WK=Walkers(); PF=Puffs((0,1.7,3.9),FX+.3,10,'f',1.5,1.6,1.2,.5)
    def tick(t):
        WK.at(t); d=t>=SP; fk=(int(t*22)%3>0) if d else (int(t*9)%7>0); P.lamp(0,0,1.*fk,e=30); FL.at(t); PF.at(t); SK.at(t,SP); P.b.rotation_euler.y=.03*math.sin(t*50)*d; P.b.scale=(1+.12*sg(t,SP,FX+.3),)*3
        if d: zaps(t,(0,2.0,2.8+.35),30+int(60*sg(t,SP,FX+.3)),1.2+1.2*sg(t,SP,FX+.3))
        k=E3((t-SP)/.22) if d else 0; K.at(t,fl(t,['o_wait2','o_wait0','o_wait3'],3) if not d else 'o_shock' if t<SP+.18 else fl(t,['o_duck0','o_duck1'],9),(.0,0,-.12*k),0,0,.03,8 if not d else 26); H_.p=V((-.35+.55*k,1.5,-.0)); H_.at(t,fl(t,['hc_hel0','hc_hel1','hc_hel2'],3) if not d else fl(t,['hc_duck0','hc_duck1'],9),(0,0,0),0,.0,.02,6 if not d else 24); u=t-SP-.18; UM.at(OFF if u<0 else (.9+1.3*u,.4,1.6+2.4*u-2.*u*u),3*u,1)
        F.at(t,-6.+4.*t,4.6,1,go('drb',t)); C.at(t,fl(t,['co_wave0','co_wave1'],5) if not d else 'co_tap0',(0,0,0),0,.03)
        p,q,f=ctrack([(0,(.3,-4.7,1.2),(.1,1.6,2.0),50),(SP,(.25,-4.6,1.1),(.08,1.7,2.15),51),(DUR,(.3,-4.9,.95),(.1,2.2,2.55),57)],t); look(p,q,f,(0,1.,1.8),9.); cam.location+=HAND(t)+shake(t,[(SP,.03),(FX+.3,.1)])
    return tick
run()
