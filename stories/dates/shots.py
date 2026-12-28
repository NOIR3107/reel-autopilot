import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../kit/kit.py')).read())
"""366 birthdays: every date of the year is a tear-off calendar page with legs, running across a desk from a paper shredder. They run towards -y, 1 page = 1 unit wide, 28 units = 1 metre."""
PI=math.pi; K=28.
def emp(p=None,loc=(0,0,0),rot=(0,0,0),s=1.): e=bpy.data.objects.new('e',None); COL.objects.link(e); e.parent=p; e.location=loc; e.rotation_euler=rot; e.scale=(s,)*3; return e
def img(name,f,rough=.6,alpha=False,rep=None,coat=0.): # a drawn picture on a surface, by its uv
    m=N(name); x=m.n('TexImage'); x.image=bpy.data.images.load(f'{B}/art/{f}',check_existing=True); m.l(x.outputs[0],m.b.inputs['Base Color']); m.b.inputs['Roughness'].default_value=rough; m.b.inputs['Coat Weight'].default_value=coat
    if alpha: m.l(x.outputs[1],m.b.inputs['Alpha'])
    return m.m
def quad(P,mat,uv=((0,0),(1,0),(1,1),(0,1)),parent=None): me=bpy.data.meshes.new('q'); me.from_pydata(P,[],[(0,1,2,3)]); u=me.uv_layers.new(); [setattr(u.data[i],'uv',uv[i]) for i in range(4)]; o=obj('q',me,mat); o.parent=parent; return o
def loft(S,mat,parent,seg=30): # S: (y, centre x, half width, bottom, top, squareness)
    V_=[];Q=[]
    for y,cx_,w,z0,z1,p in S:
        for k in range(seg): a=2*PI*k/seg; c,s_=math.cos(a),math.sin(a); V_.append((cx_+w*math.copysign(abs(c)**(2/p),c),y,(z0+z1)/2+(z1-z0)/2*math.copysign(abs(s_)**(2/p),s_)))
    for i in range(len(S)-1):
        for k in range(seg): a,b=i*seg+k,i*seg+(k+1)%seg; Q.append((a,b,b+seg,a+seg))
    Q+=[tuple(range(seg))[::-1],tuple(range((len(S)-1)*seg,len(S)*seg))]; me=bpy.data.meshes.new('loft'); me.from_pydata(V_,[],Q); me.polygons.foreach_set('use_smooth',[len(p.vertices)==4 for p in me.polygons]); o=obj('loft',me,mat); o.parent=parent; return o

MON=[('JAN',31),('FEB',29),('MAR',31),('APR',30),('MAY',31),('JUN',30),('JUL',31),('AUG',31),('SEP',30),('OCT',31),('NOV',30),('DEC',31)]; NX,NY=21,18
def D(m,d): i=[a for a,_ in MON].index(m); return sum(n for _,n in MON[:i])+d-1
def cell(i): x,y=i%NX,i//NX; e=.004; return x/NX+e/NX,(x+1)/NX-e/NX,1-(y+1)/NY+e/NY,1-y/NY-e/NY
def pymesh(name,V_,Q,mats,mi,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V_],[],Q); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index',mi); me.polygons.foreach_set('use_smooth',[smooth]*len(Q)); return me
def ball(c,r,s=(1,1,1),n=10): # vertices and faces of a small ball
    V_=[];Q=[]; m=n+4
    for a in range(n+1):
        for b in range(m): t,p=PI*a/n,2*PI*b/m; V_.append(V(c)+V((r*s[0]*math.sin(t)*math.cos(p),r*s[1]*math.sin(t)*math.sin(p),r*s[2]*math.cos(t))))
    for a in range(n):
        for b in range(m): Q.append((a*m+b,(a+1)*m+b,(a+1)*m+(b+1)%m,a*m+(b+1)%m))
    return V_,Q
def stick(P,r,n=8): # vertices and faces of a bent tube
    V_=[];Q=[]; P=[V(p) for p in P]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); a=d.cross(V((1,0,.01))).normalized(); b=d.cross(a)
        V_+=[p+(a*math.cos(2*PI*k/n)+b*math.sin(2*PI*k/n))*r for k in range(n)]
    for i in range(len(P)-1):
        for k in range(n): Q.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    return V_,Q
PH=16; HIP=.46
class Pages:
    """The crowd. put(i,p,...) places date i for this frame; dates that are not placed are hidden."""
    def __init__(s,ids):
        P=N('page'); x=P.n('TexImage'); x.image=bpy.data.images.load(B+'/art/pages.png',check_existing=True); P.l(x.outputs[0],P.b.inputs['Base Color']); P.b.inputs['Roughness'].default_value=.55; P.b.inputs['Coat Weight'].default_value=.12; s.mat=P.m
        s.edge=paintmat('edge','#efeadf',.7,0,0,.1); s.blk=paintmat('limb','#17151b',.45,0,.3,0); s.wht=paintmat('shoe','#f6f3ec',.35,0,.4,.05); s.eyeW=paintmat('eyew','#ffffff',.15,0,1.,0); s.steel=paintmat('ring','#c9ccd4',.2,1.,0,.05)
        s.run=[s.legs(2*PI*k/PH) for k in range(PH)]; s.hang=[s.legs(2*PI*k/PH,True) for k in range(PH)]; s.eyes={m:s.face(m) for m in('calm','fear','mad')}; s.o={}
        for i in ids: e=emp(); b=obj('pg',s.body(i),s.mat); b.data.materials.append(s.edge); b.data.materials.append(s.steel); b.parent=e; l=obj('lg',s.run[0],s.blk); l.parent=e; f=obj('fc',s.eyes['calm'],s.eyeW); f.parent=b; s.o[i]=(e,b,l,f)
    def body(s,i,nx=8,nz=10,w=.98,h=1.15,th=.07): # a slightly curled pad of paper with two binder rings
        u0,u1,v0,v1=cell(i); V_=[];Q=[];mi=[];uv=[]; cv=lambda a,b:.05*(2*a-1)**2-.07*max(0,.35-b)**2*8
        for side in(0,1):
            for b in range(nz+1):
                for a in range(nx+1): A_,B_=a/nx,b/nz; V_.append((w*(A_-.5),-th/2+side*th+cv(A_,B_),h*B_)); uv.append((u0+(u1-u0)*A_,v0+(v1-v0)*B_))
        n=(nx+1)*(nz+1); q=lambda a,b,o:o+b*(nx+1)+a
        for b in range(nz):
            for a in range(nx): Q.append((q(a,b,0),q(a+1,b,0),q(a+1,b+1,0),q(a,b+1,0))); mi.append(0); Q.append((q(a,b,n),q(a,b+1,n),q(a+1,b+1,n),q(a+1,b,n))); mi.append(1)
        for a in range(nx): Q+=[(q(a,0,0),q(a,0,n),q(a+1,0,n),q(a+1,0,0)),(q(a,nz,0),q(a+1,nz,0),q(a+1,nz,n),q(a,nz,n))]; mi+=[1,1]
        for b in range(nz): Q+=[(q(0,b,0),q(0,b+1,0),q(0,b+1,n),q(0,b,n)),(q(nx,b,0),q(nx,b,n),q(nx,b+1,n),q(nx,b+1,0))]; mi+=[1,1]
        for x in(-.27,.27):
            o=len(V_); v,f=stick([(x,.12*math.cos(t),h+.0+.12*math.sin(t)) for t in np.linspace(0,2*PI,15)],.022,6); V_+=v; uv+=[(0,0)]*len(v); Q+=[tuple(o+k for k in z) for z in f]; mi+=[2]*len(f)
        me=pymesh('pg',V_,Q,[],mi); u=me.uv_layers.new(); [setattr(u.data[li],'uv',uv[me.loops[li].vertex_index]) for li in range(len(me.loops))]; return me
    def legs(s,p,hang=False): # one step of the run: black legs and arms, white shoes
        V_=[];Q=[];mi=[]
        def add(z,m): o=len(V_); V_.extend(z[0]); Q.extend(tuple(o+k for k in f) for f in z[1]); mi.extend([m]*len(z[1]))
        for q in(-1,1):
            a=p+(0 if q<0 else PI); f=math.sin(a); L=.25
            if hang: th=.35*math.sin(a); kn=.25+.2*math.sin(a+1)
            else: th=.95*f+.15; kn=.35+1.15*max(0,math.cos(a+.5))
            h=V((q*.2,0,.03)); k=h+V((0,-math.sin(th)*L,-math.cos(th)*L)); t=k+V((0,math.sin(kn-th)*L,-math.cos(kn-th)*L)); add(stick([h,h.lerp(k,.5),k+V((0,-.02,0)),k.lerp(t,.5),t],.042),0); add(ball(t+V((0,-.06,-.03)),.1,(.85,1.45,.72)),1)
            g=-f if not hang else .3*math.sin(a+2); sh=V((q*.47,.0,.62)); el=sh+V((q*.13,g*.17,-.17 if not hang else .16)); ha=el+(V((-q*.02,-.2+.1*g,.12)) if not hang else V((q*.04,-.04,.22))); add(stick([sh,sh.lerp(el,.6),el,el.lerp(ha,.6),ha],.034),0); add(ball(ha,.075),1)
        return pymesh('lg',V_,Q,[s.blk,s.wht],mi)
    def face(s,m): # two eyes and lids on the coloured band
        V_=[];Q=[];mi=[]; up={'calm':1.,'fear':1.25,'mad':1.}[m]
        def add(z,k): o=len(V_); V_.extend(z[0]); Q.extend(tuple(o+a for a in f) for f in z[1]); mi.extend([k]*len(z[1]))
        for q in(-1,1):
            c=V((q*.17,-.05,.98)); add(ball(c,.135*up,(1,.45,1.08)),0); add(ball(c+V((-q*.03,-.055*up,-.01 if m!='fear' else 0)),.06 if m!='fear' else .042,(1,.4,1.2)),1)
            r={'calm':.06,'fear':.38,'mad':-.4}[m]; z=.17 if m!='mad' else .115; y=-.085; a=V((q*.05,y,.98+z*up-q*0+r*-.12*-1)); 
            add(stick([V((q*.03,y,.98+z*up+(.05 if m=='fear' else -.05 if m=='mad' else 0))),V((q*.17,y-.02,.98+z*up+.03)),V((q*.32,y,.98+z*up+(-.06 if m=='fear' else .06 if m=='mad' else 0)))],.028),1)
        if m=='fear': add(ball((0,-.045,.80),.07,(1.2,.4,1.)),1)
        return pymesh('fc',V_,Q,[s.eyeW,s.blk],mi)
    def put(s,i,p,yaw=0.,ph=0.,mood='calm',lean=.16,roll=0.,k=1.,hang=False,spin=(0,0,0)):
        e,b,l,f=s.o[i]; ph%=2*PI; j=int(ph/(2*PI)*PH)%PH; bob=0 if hang else .07*abs(math.cos(ph)); e.location=(p[0],p[1],p[2]+(HIP+bob)*k); e.rotation_euler=(spin[0],spin[1],yaw+spin[2]); e.scale=(k,k,k); b.rotation_euler=(lean,roll+(0 if hang else .07*math.sin(ph)),0); l.data=(s.hang if hang else s.run)[j]; f.data=s.eyes[mood]
    def hide(s,i): s.o[i][0].location=OFF
class Shredder: # wider than the road, two steel rollers for a mouth
    W,H,L=13.6,9.4,8.
    def __init__(s):
        s.e=emp(); W,H,L=s.W,s.H,s.L; P=paintmat('plast','#1b1d24',.28,0,.8,.12); G=paintmat('grey','#5a606e',.4,0,.3,.15); st=paintmat('steel','#c4c9d2',.22,1.,0,.12); rd=glow('eye','#d00400',1.7); dk=paintmat('throat','#090507',.8,0,0,0)
        def rbox(w,l,z0,z1,y,m,p=9.): loft([(y-l/2,0,w/2*.955,z0+.18,z1-.25,p),(y-l/2+.12,0,w/2*.99,z0+.05,z1-.07,p),(y-l/2+.4,0,w/2,z0,z1,p),(y+l/2-.4,0,w/2,z0,z1,p),(y+l/2,0,w/2*.96,z0+.2,z1-.2,p)],m,s.e,64)
        rbox(W,L,4.1,H,L/2,P); rbox(W*.93,L*.9,H-.15,H+.75,L/2+.2,G); [box((1.25,L,4.4),P,(q*(W/2-.62),L/2,2.2),bev=.18,parent=s.e) for q in(-1,1)]; box((W-2.,.3,4.4),dk,(0,L*.55,2.2),parent=s.e); box((W-2.,3.2,.22),G,(0,.3,.11),bev=.06,parent=s.e)
        s.r=[]; prof=[]; nT=22 # rollers: rows of toothed discs
        for z,y,dr in((3.15,1.5,1),(1.15,1.7,-1)):
            h=emp(s.e,(0,y,z)); V_=[];Q=[]; x=-(W/2-1.4); j=0
            while x<W/2-1.4:
                tw=.34; r1=1.12 if j%2 else .8; o=len(V_)
                for xx in(x,x+tw):
                    for a in range(nT*2): r=r1 if a%2==0 else r1*.8; t=PI*a/nT+j*.13; V_.append((xx,r*math.cos(t),r*math.sin(t)))
                m=nT*2; Q+=[(o+a,o+(a+1)%m,o+m+(a+1)%m,o+m+a) for a in range(m)]; Q+=[tuple(o+a for a in range(m))[::-1],tuple(o+m+a for a in range(m))]; x+=tw+.06; j+=1
            q=obj('roll',pymesh('roll',V_,Q,[],[0]*len(Q),False),st); q.parent=h; s.r.append((h,dr))
        s.eye=[]
        for q in(-1,1): # glowing slanted eyes behind smoked glass
            f=emp(s.e,(q*2.75,-.06,6.75)); V_=[(-q*2.2,0,-.95),(q*2.2,0,-.2),(q*2.4,0,1.5),(-q*1.7,0,.2)]; me=bpy.data.meshes.new('ey'); me.from_pydata(V_,[],[(0,1,2,3) if q>0 else (3,2,1,0)]); o=obj('ey',me,rd); o.parent=f; pu=lathe([(0,-.03),(.36,-.03),(.36,.03),(0,.03)],dk,(q*.15,-.03,.12),(PI/2,0,0),26,f); s.eye.append((f,pu,q)); tube_=curve([[V(v)+V((0,-.02,0)) for v in V_+V_[:1]]],.09,dk); tube_.parent=f
        [box((.42,.12,1.),st,(x,-.02,4.35),(0,PI/4,0),parent=s.e) for x in ()]
        lb=quad([(-2.6,-.05,4.55),(2.6,-.05,4.55),(2.6,-.05,5.8),(-2.6,-.05,5.8)],img('label','label.png',.5),parent=s.e); s.lamps=[]
        for q in(-1,1): l=bulb((0,0,0),420,'#ff1408',.6); l.parent=s.e; l.location=(q*2.75,-1.6,6.6); s.lamps.append(l)
    def at(s,p,r=(0,0,0),t=0.,see=(0,0)):
        s.e.location=p; s.e.rotation_euler=r; [setattr(h,'rotation_euler',(d*t*9,0,0)) for h,d in s.r]
        for f,pu,q in s.eye: pu.location=(q*.15+see[0]*.7,-.03,.12+see[1]*.25)
class Strips: # what is left: paper ribbons in every month's colour
    def __init__(s,n,seed=3):
        rr=random.Random(seed); s.o=[]; cs=['#1f6fe0','#e8336d','#17a05a','#f2a900','#ff6a13','#0fb2c4','#d81220','#6d3fd0']+['#f7f4ec']*7; mt=[paintmat(f'st{i}',c,.6,0,0,.05) for i,c in enumerate(cs)]
        for i in range(n):
            L=rr.uniform(.35,1.3); w=rr.uniform(.035,.07); c=rr.uniform(-2.2,2.2); k=np.linspace(0,1,9); X=np.stack([k*0-w,k*0+w],1); Y=np.stack([np.sin(k*c)*L/max(abs(c),.2)]*2,1); Z=np.stack([(1-np.cos(k*c))*L/max(abs(c),.2)*np.sign(c)]*2,1); s.o.append(grid(X,Y,Z,mt[rr.randrange(len(mt))],'strip'))
    def strew(s,a,c,sp,air=0.,seed=1): # lie around c, or hang in the air
        rr=random.Random(seed)
        for o in s.o[a]: o.location=(c[0]+rr.gauss(0,1)*sp[0],c[1]+rr.gauss(0,1)*sp[1],c[2]+(abs(rr.gauss(0,1))*sp[2] if air else rr.uniform(.02,.12))); o.rotation_euler=(rr.uniform(0,6.3)*air,rr.uniform(0,6.3)*air+(PI/2 if not air else 0)*0,rr.uniform(0,6.3))
def day(k=.6,rot=1.2,ex=-.35): # a sunny morning on a big oak desk
    global EXP,RIG; EXP=ex; sky('lythwood_room',k,rot); wd=scanned('oak','oak_veneer_01',.05,'#f0cf9c',.35,.35,.1,world=True); plane(-70,70,-60,110,0.,wd,30); RIG=emp()
    L=[lamp((-13,-9,20),(0,3,0),1.6,9500,'#ffe9c4'),lamp((14,-12,14),(0,2,0),8.,2600,'#bcd6ff')]; [setattr(o,'parent',RIG) for o in L]
def things(y=0.):
    Prop('stationery_supplies',8,K*1.6).at((-17,y+22,.0),(0,0,.4)); Prop('vintage_stapler',None,K*1.7).at((15.5,y+5,.47),(0,0,1.3)); Prop('stationery_supplies',4,K*1.7).at((-14.,y+4,-.2),(0,0,1.75)); Prop('book_encyclopedia_set_01',None,K*1.5).at((-22,y+52,0)); Prop('pot_enamel_01',None,K*1.6).at((20,y+36,0),(0,0,.5))
rnd=random.Random(12); ALL=list(range(366)); SHUF=ALL[:]; rnd.shuffle(SHUF)
def view(p,to,fov,focus,f,g=0.,sh=(0,0,0)): RIG.location=(0,g,0); look((p[0]+sh[0],p[1]+g+sh[1],p[2]+sh[2]),(to[0],to[1]+g,to[2]),fov,(focus[0],focus[1]+g,focus[2]),f)
def s_a(): # the hook: the year runs for its life
    day(); things(); front=[D('JAN',1),D('MAY',18),D('OCT',31),D('DEC',25),D('AUG',7),D('FEB',14),D('NOV',22),D('JUL',4),D('MAR',9),D('JUN',30),D('SEP',12),D('APR',1),D('FEB',29)]; rest=[i for i in SHUF if i not in front][:125]; C=Pages(front+rest); S=Shredder(); ST=Strips(420); ST.strew(slice(0,230),(0,8.5,0),(4.6,1.1,.1)); ST.strew(slice(230,420),(0,9.2,1.6),(4.6,.9,1.5),1.)
    spots=[(-.95,-4.9),(.62,-4.5),(-1.95,-3.1),(1.85,-3.0),(-.1,-2.8),(-1.05,-1.5),(1.05,-1.2),(2.75,-1.1),(-2.85,-1.0),(-.05,.2),(-1.95,.5),(1.95,.8),(.85,1.6)]
    def tick(t):
        for n,(i,(x,y)) in enumerate(zip(front,spots)): C.put(i,(x,y,0),.08*math.sin(n*2.3),n*1.7+t*14,'fear' if n%3 else 'mad',.16)
        rr=random.Random(5); n=0
        for i in rest:
            if n<104: r=n//13; q=n%13; x=(q-6)*1.02+rr.uniform(-.22,.22); y=1.9+r*.98+rr.uniform(-.25,.25); C.put(i,(x,y,0),rr.uniform(-.2,.2),rr.uniform(0,6.3),'fear' if rr.random()<.8 else 'calm',.18)
            else: x=rr.uniform(-6,6); C.put(i,(x,8.6+rr.uniform(-.5,.8),1.+rr.uniform(0,2.6)),0,rr.uniform(0,6.3),'fear',-.5+rr.uniform(-.5,.3),rr.uniform(-.8,.8),spin=(rr.uniform(-1.5,.2),rr.uniform(-.9,.9),0))
            n+=1
        S.at((0,9.6,0),(.0,0,0),t+.3,(0,-1)); view((-.15,-10.6,3.15),(.05,3.2,3.1),50,(-.3,-3.6,.8),5.6)
    return tick
def s_b(): # find yours: the whole year on the wall, legs dangling
    global EXP,RIG; EXP=-.75; sky('lythwood_room',.5,1.2); wall=scanned('wall','oak_veneer_01',.05,'#c9a878',.35,.3,0.,world=False); X,Z=np.meshgrid(np.linspace(-30,30,6),np.linspace(-20,50,6)); grid(X,X*0+.35,Z,wall,'wall'); RIG=emp(); lamp((-9,-16,34),(0,0,14),2.,15000,'#ffe6bd'); lamp((12,-18,8),(0,0,12),8.,3200,'#bcd6ff'); C=Pages(ALL); n=16; dx,dz=1.07,1.5; nail=paintmat('nail','#d6262b',.25,0,.8,0)
    dz=1.42; X0=-7.2; ct=paintmat('txt','#17151b',.4,0,.2,0); hue=['#1f6fe0','#e8336d','#17a05a','#f2a900','#ff6a13','#0fb2c4','#d81220','#9a5b1e','#6d3fd0','#e2571c','#4a5568','#0c7d3a']
    for m,(nm,k) in enumerate(MON): u=bpy.data.curves.new('m','FONT'); u.body=nm; u.font=bpy.data.fonts.load(B+'/font.ttf',check_existing=True); u.size=1.32; u.extrude=.05; u.align_x='CENTER'; u.align_y='CENTER'; o=bpy.data.objects.new('m',u); COL.objects.link(o); u.materials.append(ct); o.location=(X0-1.95,.2,(23-2*m-.5)*dz+.62); o.rotation_euler=(PI/2,0,0)
    def tick(t):
        i=0
        for m,(nm,k) in enumerate(MON):
            for d in range(k): r_,q=2*m+d//16,d%16; C.put(i,(X0+q*dx,0,(23-r_)*dz-HIP),0,i*1.3+t*5,'calm' if i%7 else 'fear',.0,.05*math.sin(i*2.1+t*3),hang=True); i+=1
        c=11.5*dz+1.9; view((-.55,-46,c),(-.55,0,c),47.4,(0,0,c),9.)
    return tick
def s_c(): # the hole punch
    day(); things(-3); st=paintmat('pin','#cfd4dc',.14,1.,0,.08); bk=paintmat('pb','#c81e24',.25,0,.9,.1); ids=[D('AUG',19),D('MAR',3),D('SEP',9),D('JUN',14),D('DEC',31),D('JAN',21),D('MAY',2),D('OCT',10),D('APR',23),D('JUL',27),D('NOV',5),D('FEB',11)]; rest=[i for i in SHUF if i not in ids][:46]; C=Pages(ids+rest)
    for x in(-1.75,1.75): lathe([(0,0),(.98,0),(1.,.04),(1.,9.),(0,9.)],st,(x,1.6,.95 if x<0 else 3.4),(0,0,0),64); lathe([(1.35,0),(1.6,0),(1.6,1.2),(1.35,1.2),(1.35,0)],bk,(x,1.6,6.1),(0,0,0),64)
    box((8.4,3.6,1.6),bk,(0,1.9,7.9),bev=.3); box((8.,3.4,.12),paintmat('base','#8d929c',.3,1.,0,.15),(0,1.6,.06),bev=.05)
    # a page with a hole where its number was
    hol=C.o[ids[0]][1]; me=hol.data; bad=[p for p in me.polygons if (p.center.x**2+(p.center.z-.42)**2)<.3**2]
    b2=bpy.data.meshes.new('holed'); u0,u1,v0,v1=cell(ids[0]); nx,nz=150,176; P_=[];Q=[];uv=[]
    for b in range(nz+1):
        for a in range(nx+1): P_.append((.98*(a/nx-.5),-.035+.05*(2*a/nx-1)**2,1.15*b/nz)); uv.append((u0+(u1-u0)*a/nx,v0+(v1-v0)*b/nz))
    Q=[(b*(nx+1)+a,b*(nx+1)+a+1,(b+1)*(nx+1)+a+1,(b+1)*(nx+1)+a) for b in range(nz) for a in range(nx) if (.98*((a+.5)/nx-.5))**2+(1.15*(b+.5)/nz-.42)**2>.33**2]; b2.from_pydata(P_,[],Q); ul=b2.uv_layers.new(); [setattr(ul.data[k],'uv',uv[b2.loops[k].vertex_index]) for k in range(len(b2.loops))]; b2.materials.append(C.mat); hol.data=b2
    for k in range(26): rr=random.Random(k); lathe([(0,-.012),(.3,-.012),(.3,.012),(0,.012)],C.edge if k%3 else C.wht,(rr.uniform(-3.4,3.4),rr.uniform(-1.6,1.),.03+(.0 if k<18 else rr.uniform(.4,2.2))),(0 if k<18 else rr.uniform(0,3),0 if k<18 else rr.uniform(0,3),0),30)
    def tick(t):
        spots=[(-.65,-3.6),(1.05,-2.9),(-2.1,-2.2),(2.5,-1.5),(.3,-1.6),(-3.1,-.4),(3.5,.2),(-.2,.3),(1.75,1.3)]
        for n,(i,(x,y)) in enumerate(zip(ids,spots)): C.put(i,(x,y,.12 if y>-.1 else 0),.1*math.sin(n*2.3),n*1.9+t*14,'fear',.16 if n!=8 else .0)
        for n,i in enumerate(ids[9:]): C.put(i,((-1.75,-1.3,-2.2)[n],(1.2,1.9,1.7)[n],.1),(.6,-.8,.2)[n],1.+n,'fear',1.35,k=.98) # flattened under the pin
        rr=random.Random(8)
        for n,i in enumerate(rest): q=n%12; C.put(i,((q-5.5)*1.05+rr.uniform(-.2,.2),4.6+(n//12)*1.05+rr.uniform(-.2,.2),0),rr.uniform(-.2,.2),rr.uniform(0,6.3),'fear')
        view((-1.7,-10.2,3.6),(.1,1.6,2.75),50,(-.4,-3.,.8),6.3)
    return tick
run()
