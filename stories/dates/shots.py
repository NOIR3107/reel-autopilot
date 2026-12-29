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
    def body(s,i,nx=8,nz=10,w=.98,h=1.15,th=.07,lo=0.,hi=1.): # a slightly curled pad of paper with two binder rings
        u0,u1,v0,v1=cell(i); V_=[];Q=[];mi=[];uv=[]; cv=lambda a,b:.05*(2*a-1)**2-.07*max(0,.35-b)**2*8
        for side in(0,1):
            for b in range(nz+1):
                for a in range(nx+1): A_,B_=a/nx,lo+(hi-lo)*b/nz; V_.append((w*(A_-.5),-th/2+side*th+cv(A_,B_),h*B_)); uv.append((u0+(u1-u0)*A_,v0+(v1-v0)*B_))
        n=(nx+1)*(nz+1); q=lambda a,b,o:o+b*(nx+1)+a
        for b in range(nz):
            for a in range(nx): Q.append((q(a,b,0),q(a+1,b,0),q(a+1,b+1,0),q(a,b+1,0))); mi.append(0); Q.append((q(a,b,n),q(a,b+1,n),q(a+1,b+1,n),q(a+1,b,n))); mi.append(1)
        for a in range(nx): Q+=[(q(a,0,0),q(a,0,n),q(a+1,0,n),q(a+1,0,0)),(q(a,nz,0),q(a+1,nz,0),q(a+1,nz,n),q(a,nz,n))]; mi+=[1,1]
        for b in range(nz): Q+=[(q(0,b,0),q(0,b+1,0),q(0,b+1,n),q(0,b,n)),(q(nx,b,0),q(nx,b,n),q(nx,b+1,n),q(nx,b+1,0))]; mi+=[1,1]
        for x in(-.27,.27) if hi==1 else ():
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
        e,b,l,f=s.o[i][:4]; ph%=2*PI; j=int(ph/(2*PI)*PH)%PH; bob=0 if hang else .07*abs(math.cos(ph)); e.location=(p[0],p[1],p[2]+(HIP+bob)*k); e.rotation_euler=(spin[0],spin[1],yaw+spin[2]); e.scale=(k,k,k); b.rotation_euler=(lean,roll+(0 if hang else .07*math.sin(ph)),0); l.data=(s.hang if hang else s.run)[j]; f.data=s.eyes[mood]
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
    Prop('stationery_supplies',8,K*1.6).at((-17,y+22,.0),(0,0,.4)); Prop('vintage_stapler',None,K*1.7).at((15.5,y+5,.47),(0,0,1.3)); Prop('stationery_supplies',4,K*1.7).at((-14.,y+4,-.2),(0,0,1.75)); Prop('book_encyclopedia_set_01',None,K*1.5).at((-46,y+66,0)); Prop('pot_enamel_01',None,K*1.6).at((20,y+36,0),(0,0,.5))
PL=json.load(open(B+'/plan.json')); NAME=PL['names']
def view(p,to,fov,focus,f,g=0.,sh=(0,0,0)): RIG.location=(0,g,0); look((p[0]+sh[0],p[1]+g+sh[1],p[2]+sh[2]),(to[0],to[1]+g,to[2]),fov,(focus[0],focus[1]+g,focus[2]),f)
def rn(i,k): return math.modf(math.sin(i*127.1+k*311.7)*43758.5453)[0]%1.
ENV=SH.get('env',[]); talk=lambda t: ENV[min(len(ENV)-1,max(0,int(t*30)))] if ENV else 0.
V_=6.2; CAD=15. # their speed and their step
def rows(ids,y0,cols=11,dx=1.02,dy=1.02): return {i:((n%cols-(cols-1)/2)*dx+.34*(rn(n,1)-.5),y0+n//cols*dy+.5*(rn(n,2)-.5)) for n,i in enumerate(ids)}
def trot(C,i,p,t,g=0.,mood=None,**k): n=i*.77; C.put(i,(p[0]+.07*math.sin(t*3+n),p[1]+g+.12*math.sin(t*2.1+n*1.3),0),.12*math.sin(t*2.7+n),t*CAD+n*2.1,mood or('mad' if i%5==0 else 'fear'),.17,**k)
def fling(C,i,p,v,u,k=1.,mood='fear',gr=11.,floor=0.): # thrown at p with speed v, u seconds ago; ends lying on the desk
    T=(v[2]+math.sqrt(max(0,v[2]**2+4*gr*max(p[2]-floor,0))))/(2*gr); w=min(u,T); a=min(1,u/max(T,.05)); z=p[2]+v[2]*w-gr*w*w; e=1.55 if u>=T else 0
    C.put(i,(p[0]+v[0]*w,p[1]+v[1]*w,z-(.34 if u>=T else .34*a)),0,u*22,mood,0,0,k,True,(e if u>=T else -5.*w-1.*a,(rn(i,5)-.5)*9*w*(u<T),(rn(i,6)-.5)*6*w))
class Jet: # ribbons that keep pouring out of the rollers
    def __init__(s,n): s.S=Strips(n); s.n=n
    def at(s,t,g,k=1.,vy=-3.4,z=2.2,w=5.2):
        for i,o in enumerate(s.S.o):
            P=.75+.5*rn(i,1); u=((t+rn(i,2)*P)%P); b=t-u; o.location=OFF if rn(i,9)>k else ((rn(i,3)-.5)*2*w,g(b)+8.3+vy*rn(i,4)*u*1.6-.4,z+(rn(i,5)-.3)*1.6+(2.+5.5*rn(i,6))*u-8.5*u*u); o.rotation_euler=(t*(4+6*rn(i,7))+i,t*5*rn(i,8)+i,i)
class Bits: # small flat things thrown up at (time, place), landing on the desk
    def __init__(s,make,T,n,sp=(2.6,2.6,5.),seed=2):
        rr=random.Random(seed); s.o=[(make(j),t0,V(p),V((rr.gauss(0,1)*sp[0],rr.gauss(-.6,1)*sp[1],rr.uniform(.35,1)*sp[2])),V([rr.uniform(-14,14) for _ in range(3)])) for t0,p in T for j in range(n)]
    def at(s,t):
        for o,t0,p,v,w in s.o: u=t-t0; T=(v.z+math.sqrt(v.z**2+36*max(p.z-.03,0)))/18.; q=min(u,T); o.location=OFF if u<0 else p+v*q+V((0,0,-9*q*q)); o.rotation_euler=w*q*(u<T)
def smack(t,L,a=.3): return shake(t,[(q,a) for q in L])
def eat(C,S_,i,p,t0,t,g): # pulled off its feet and into the rollers
    u=(t-t0)/.95
    if u>=1: C.hide(i); return
    e=u*u; y=mix(p[1]+g(t0),8.7+g(t),e); C.put(i,(p[0],y,3.6*math.sin(min(1,u*1.05)*PI*.62)-.0),0,t*26,'fear',-.2-1.1*u,.5*math.sin(t*20+i),1-.25*max(0,u-.6)/.4,True,(-.9*u,0,(rn(i,7)-.5)*2.4*u))
RUN=[i for i in PL['punch']+PL['coffee']+PL['scissors']+PL['leap']+PL['twelve']+PL['fan']]
FR=['JAN 1','MAY 18','OCT 31','DEC 25','AUG 7','FEB 14','NOV 22','JUL 4','MAR 9','JUN 30','SEP 12','APR 1','FEB 29']; SPOT=[(-.95,-4.9),(.62,-4.5),(-1.95,-3.1),(1.85,-3.0),(-.1,-2.8),(-1.05,-1.5),(1.05,-1.2),(2.75,-1.1),(-2.85,-1.0),(-.05,.2),(-1.95,.5),(1.95,.8),(.85,1.6)]
def s_hook(): # the year runs for its life
    day(); [things(y) for y in(0,-40)]; F=[NAME.index(n) for n in FR]; rest=[i for i in RUN if i not in F][:118]; C=Pages(F+rest); S=Shredder(); J=Jet(170); G=lambda t:-V_*t; P=rows(rest[:88],2.3); food=rest[88:]; c=CUE[0]
    def tick(t):
        g=G(t); [trot(C,i,p,t,g) for i,p in zip(F,SPOT)]; [trot(C,i,P[i],t,g) for i in P]
        for n,i in enumerate(food): t0=-.8+n*(DUR+.7)/len(food); x=(rn(n,3)-.5)*9; eat(C,S,i,(x,6.4),t0,t,G) if t>t0 else C.hide(i)
        l=.45*math.sin(min(1,sg(t,c-.2,c+.25))*PI/2); S.at((.12*math.sin(t*31),9.6+g-1.0*l,.05*abs(math.sin(t*23))),(.06*l,0,.012*math.sin(t*9)),t+.3,(.55*math.sin(t*2.2),-1.)); J.at(t,G); k=sm(sg(t,0,DUR)); z=E3(sg(t,c-.12,c+.3)); view((-.15+.5*k,-10.7+.2*k+2.*z,3.15+.2*k+1.2*z),(.05,3.2,3.05+.05*k+2.3*z),50-3*z,(-.3,-3.4,.8),5.6,g,shake(t,[(.05,.22),(1.5,.1),(c,.16)]))
    return tick
HX=['JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC']; DX,DZ,X0=1.07,1.42,-7.2
def spot(i): # a date's own place on the wall
    n=0
    for m,(_,k) in enumerate(MON):
        if i<n+k: d=i-n; return V((X0+d%16*DX,0,(23-2*m-d//16)*DZ))
        n+=k
def wallset(ex):
    global EXP,RIG; EXP=ex; sky('lythwood_room',.5,1.2); wall=scanned('wall','oak_veneer_01',.05,'#c9a878',.35,.3,0.); X,Z=np.meshgrid(np.linspace(-30,30,6),np.linspace(-20,60,6)); grid(X,X*0+.35,Z,wall,'wall'); RIG=emp(); lamp((-9,-16,34),(0,0,14),2.,15000,'#ffe6bd'); lamp((12,-18,8),(0,0,12),8.,3200,'#bcd6ff'); ct=paintmat('txt','#17151b',.4,0,.2,0)
    for m,nm in enumerate(HX): u=bpy.data.curves.new('m','FONT'); u.body=nm; u.font=bpy.data.fonts.load(B+'/font.ttf',check_existing=True); u.size=1.32; u.extrude=.05; u.align_x='CENTER'; u.align_y='CENTER'; o=bpy.data.objects.new('m',u); COL.objects.link(o); u.materials.append(ct); o.location=(X0-1.95,.2,(23-2*m-.5)*DZ+.62); o.rotation_euler=(PI/2,0,0)
def nails(): m=paintmat('nail','#c01f28',.25,0,.8,0); [lathe([(0,-.09),(.12,-.09),(.15,-.03),(.12,.02),(.04,.03),(.04,.4),(0,.4)],m,tuple(spot(i)+V((0,-.12,1.2))),(-PI/2,0,0),14) for i in range(366)]
def s_wall(): # find yours; then everybody drops
    wallset(-.75); nails(); C=Pages(list(range(366))); c=CUE[3]; Q=CUE[:3]
    def tick(t):
        for i in range(366):
            p=spot(i); h=.12+max([math.exp(-(t-q)*7) for q in Q if t>=q],default=0)*.35; u=t-c-.16*rn(i,1); z=p.z-HIP-(16*u*u if u>0 else 0); fly=max(0,u)
            C.put(i,(p.x+(rn(i,2)-.5)*3*fly,-4*fly*rn(i,3)-.02,z),0,i*1.3+t*(6 if u<0 else 24),'fear' if t>Q[0] and(i%3 or u>0) else 'calm',0,h*math.sin(i*2.1+t*(5 if t<Q[0] else 15)),1.,True,(-2.5*fly*rn(i,4),0,(rn(i,5)-.5)*4*fly))
        cz=11.5*DZ+1.9; k=sm(sg(t,0,DUR)); view((-.55,-46+1.4*k,cz),(-.55,0,cz),47.4,(0,0,cz),9.,0,smack(t,Q+[c],.12))
    return tick
def slot(t,c): return 0 if t<c-.13 else (sg(t,c-.13,c) if t<c else 1-sm(sg(t,c+.12,c+.42)))
def s_punch(): # two steel pins, coming down in turn on whoever is there
    day(); things(-3); things(-34); st=paintmat('pin','#cfd4dc',.14,1.,0,.08); bk=paintmat('pb','#c81e24',.25,0,.9,.1); v=5.; T=[]; q=CUE[0]
    while q<DUR+.3: T.append(q); q+=.52
    hero=NAME.index('AUG 19') if NAME.index('AUG 19') in PL['punch'] else PL['punch'][3]; ids=[i for i in PL['punch'] if i!=hero]+[i for i in PL['coffee']+PL['leap']+PL['scissors']][:92]; random.Random(4).shuffle(ids); C=Pages(ids+[hero]); P=rows(ids,-5.5,9,1.03,1.0); pins=[]
    for x in(-1.75,1.75): e=emp(loc=(x,0,0)); lathe([(0,0),(.98,0),(1.,.04),(1.,9.),(0,9.)],st,(0,0,0),(0,0,0),64,e); lathe([(1.35,0),(1.6,0),(1.6,1.2),(1.35,1.2),(1.35,0)],bk,(x,0,6.1),(0,0,0),64); pins.append(e)
    box((9.4,3.6,1.6),bk,(0,.3,7.9),bev=.3); [box((.9,2.2,8.),bk,(q*4.9,.6,4.),bev=.25) for q in(-1,1)]; box((9.6,2.4,.05),paintmat('base','#8d929c',.3,1.,0,.15),(0,0,.025),bev=.02)
    dead={} # who stands under a pin when it lands
    for n,q in enumerate(T):
        for i,(x,y) in P.items():
            if i not in dead and abs(x-(-1.75,1.75)[n%2])<1.12 and abs(y-v*q)<1.0: dead[i]=(q,x,y-v*q)
    s_punch.dead=dead; disc=lambda j: lathe([(0,-.012),(.3,-.012),(.3,.012),(0,.012)],(C.edge,C.wht,C.edge)[j%3],(0,0,-60),(0,0,0),26); D_=Bits(disc,[(q,((-1.75,1.75)[n%2],-.9,.3)) for n,q in enumerate(T)],9,(1.8,1.7,5.5))
    me=bpy.data.meshes.new('holed'); u0,u1,v0,v1=cell(hero); nx,nz=130,150; A=[(.98*(a/nx-.5),-.035+.05*(2*a/nx-1)**2,1.15*b/nz) for b in range(nz+1) for a in range(nx+1)]; me.from_pydata(A,[],[(b*(nx+1)+a,b*(nx+1)+a+1,(b+1)*(nx+1)+a+1,(b+1)*(nx+1)+a) for b in range(nz) for a in range(nx) if (.98*((a+.5)/nx-.5))**2+(1.15*(b+.5)/nz-.42)**2>.33**2]); ul=me.uv_layers.new(); [setattr(ul.data[k],'uv',(u0+(u1-u0)*(l.vertex_index%(nx+1))/nx,v0+(v1-v0)*(l.vertex_index//(nx+1))/nz)) for k,l in enumerate(me.loops)]; me.materials.append(C.mat); C.o[hero][1].data=me; h0=DUR-1.75
    def tick(t):
        for n,e in enumerate(pins): e.location.z=3.6-3.52*max([slot(t,q) for m,q in enumerate(T) if m%2==n],default=0)
        for i,(x,y) in P.items():
            if i in dead and t>=dead[i][0]-.03: q,x,yy=dead[i]; C.put(i,(x,yy,-.36),(rn(i,3)-.5)*1.2,2.,'fear',0,0,1.,True,(PI/2*.98,0,(rn(i,4)-.5)*.8))
            elif y-v*t<-9: C.hide(i)
            else: trot(C,i,(x,y-v*t),t)
        u=t-h0; C.put(hero,(-.1+.1*math.sin(t*5),-1.1-1.75*max(0,u),0) if u>0 else (0,0,-90),.12*math.sin(t*9),t*CAD,'fear',.12+.35*sg(t,h0+.9,h0+1.2)); D_.at(t); k=sm(sg(t,0,DUR)); view((-1.9+1.3*k,-10.4+.5*k,3.7-.5*k),(.1,.8,2.75-.35*k),50,(0,-2.4,.8),6.3,0,smack(t,T,.2))
    return tick
def s_coffee(): # a wave of coffee; goodbye, February 14
    day(); [things(y) for y in(0,-44)]; m=N('coffee'); g_=m.n('Attribute',attribute_name='foam'); m.l(m.mixc(g_.outputs['Fac'],hexc('#1d0b03'),hexc('#c98d4e')),m.b.inputs['Base Color']); m.b.inputs['Roughness'].default_value=.06; m.b.inputs['Coat Weight'].default_value=1.; mm=paintmat('mug','#f3efe6',.18,0,1.,.03); hero=NAME.index('FEB 14'); ids=[i for i in PL['coffee'] if i!=hero]+(PL['scissors']+PL['leap'])[:44]; C=Pages([hero]+ids); P=rows(ids,-3.6,10); HE=(.15,-2.6); G=lambda t:-V_*t; c0,c1,c2=CUE; mug=emp(); lathe([(0,.2),(4.2,.2),(4.7,.8),(4.9,10.),(4.6,10.),(4.4,1.),(0,.9)],mm,(0,0,0),(0,0,0),72,mug); h=curve([[(4.6,0,8.2),(7.,0,8.),(7.6,0,5.3),(6.8,0,3.),(4.6,0,2.4)]],.55,mm); h.parent=mug
    late=min(P[i][1] for i in PL['coffee'] if i in P)
    def front(t): return mix(16.,HE[1]+.5,sm(sg(t,c0-.55,c1))) if t<c1 else mix(HE[1]+.5,-3.9,sm(sg(t,c1,c2+.9)))
    def surf(x,y,t): # height of the coffee at a place, seen from the crowd
        d=y-front(t)-.7*np.sin(x*.7+t*2)-.35*np.sin(x*1.9-t*3); return np.where(d<0,0,(1-np.exp(-np.maximum(d,0)*2.6))*(1.25+1.15*np.exp(-((d-1.1)/1.0)**2)+.10*np.sin(x*1.3+t*4+y*.6)*np.exp(-np.maximum(d,0)/4)+.35*(fbm(x*.45+t*.6,y*.45-t*1.1,6,3)-.5)))-.04,d
    def tick(t):
        g=G(t); fr=float(front(t)); X,Y=np.meshgrid(np.linspace(-13,13,240),np.concatenate([np.linspace(fr-1.3,fr+2.6,190)[:-1],np.linspace(fr+2.6,fr+24,70)])); Z,d=surf(X,Y,t); fo=np.clip(1.1*np.exp(-((d-.95-.5*(fbm(X*1.3,Y*0+t*1.5,8)-.5))/.2)**2)+np.clip((fbm(X*1.4,Y*1.4-t*2.5,3)-.56)*9,0,1)*.8*np.exp(-np.maximum(d-.7,0)/3.5)*(d>.6),0,1); o=grid(X,Y+g,Z,m.m,'cof',foam=fo); TMP.append(o)
        def ride(i,p,k=1.):
            z,dd=surf(np.array([p[0]]),np.array([p[1]]),t); dd=float(dd[0]); z=float(z[0])
            if dd<.1: trot(C,i,p,t,g,None if i!=hero else 'fear'); return
            s_=sg(dd,.1,.9); sink=sg(dd,3.2,5.5) if i!=hero else sg(t,c2+.25,c2+1.2); C.put(i,(p[0]+.3*math.sin(t*3+i),p[1]+g+.5*s_,z-.75+.12*math.sin(t*6+i)-1.6*sink),.5*math.sin(t*2+i),t*16,'fear',0,.35*math.sin(t*4+i*2),k,True,(-.35*s_+.3*math.sin(t*3+i),0,0))
        for i,p in P.items(): ride(i,(p[0]+(1.3 if p[0]>0 else -1.3)*(1 if abs(p[0])<1.4 and p[1]<0 else 0),p[1]))
        ride(hero,HE); a=E3(sg(t,.0,c0+.35)); mug.location=(-7.5,20.5+g,.2+3.2*a); mug.rotation_euler=(1.45*a,0,.35); q=sm(sg(t,c0,c1+.3)); view((-.6+.7*q,-10.6+1.7*q,3.6+1.5*q),(.1,3.-3.6*q,2.6-1.3*q),50,(.1,-2.4,.8),6.3,g,shake(t,[(c0+.3,.18)]))
    return tick
def s_scissors(): # one snip
    day(); things(-3); things(-34); st=paintmat('bl','#c9cfd8',.16,1.,0,.1); hd=paintmat('hd','#ff7a12',.25,0,.9,.08); v=5.2; T=[CUE[0],CUE[1],CUE[1]+.95]; hero=NAME.index('JAN 1'); ids=[i for i in PL['scissors'] if i!=hero]+(PL['leap']+PL['twelve'])[:56]; random.Random(2).shuffle(ids); C=Pages(ids+[hero]); P=rows(ids,-6.2,9,1.05,1.02); P[hero]=(-.35,v*T[1]-.05); 
    for i in list(P): # nobody stands on New Year's Day
        if i!=hero and abs(P[i][0]-P[hero][0])<.95 and abs(P[i][1]-P[hero][1])<1.5: P[i]=(P[i][0]+(1.15 if P[i][0]>P[hero][0] else -1.15),P[i][1])
    dead={}
    for q in T:
        for i,(x,y) in P.items():
            if i not in dead and abs(y-v*q)<(.62 if i!=hero else 9): 
                if i==hero and q!=T[1]: continue
                if i!=hero and abs(x)>5: continue
                dead[i]=(q,x,y-v*q)
    s_scissors.dead=dead; cut=.52; top={}
    for i in dead: e=emp(); b=obj('tp',C.body(i,8,5,lo=cut),C.mat); b.data.materials.append(C.edge); b.data.materials.append(C.steel); b.parent=e; f=obj('tf',C.eyes['fear'],C.eyeW); f.parent=e; top[i]=e; lowb=C.body(i,8,5,hi=cut); lowb.materials.append(C.mat); lowb.materials.append(C.edge); lowb.materials.append(C.steel); C.o[i]+=(lowb,)
    def blade(sgn): # a long tapered blade with its finger loop, drawn in the x-z plane, hinged at the origin
        e=emp(loc=(6.6,0,.95)); O=[(1.2,.55),(-1.,.62),(-13.2,.16),(-13.6,.0),(-1.,-.12),(1.2,-.45)]; V2=[(x,y,z*sgn) for y in(-.09,.09) for x,z in O]; n=len(O); q=[tuple(range(n)),tuple(range(n,2*n))[::-1]]+[(a,(a+1)%n,n+(a+1)%n,n+a) for a in range(n)]; o=obj('bl',pymesh('bl',V2,q,[],[0]*len(q),False),st); o.parent=e; o.location=(0,.1*sgn,0); hs=curve([[(1.,0,.0),(3.5,0,-.7*sgn),(5.,0,-2.2*sgn),(7.6,0,-2.6*sgn),(8.6,0,-1.3*sgn),(7.6,0,-.2*sgn),(5.2,0,-.5*sgn),(3.5,0,-.7*sgn)]],.42,hd); hs.parent=e; return e
    up,lo=blade(1),blade(-1); lathe([(0,-.3),(.42,-.3),(.5,-.2),(.5,.2),(.42,.3),(0,.3)],st,(6.6,0,.95),(PI/2,0,0),30); sn=Bits(lambda j: Strips(1,j).o[0],[(q,(x,0,1.)) for q in T for x in(-3,-1,1,3)],6,(1.4,1.6,5.))
    def tick(t):
        a=.62
        for q in T:
            if q-.17<=t<=q+.1: a=.62*(1-sg(t,q-.17,q)**1.6)
            elif q+.1<t<q+.45: a=min(a,.62*sm(sg(t,q+.1,q+.42)))
        up.rotation_euler=(0,a,0); lo.rotation_euler=(0,-.045-a*.02,0)
        for i,(x,y) in P.items():
            if i in dead and t>=dead[i][0]:
                q,x,yy=dead[i]; u=t-q; L=1.1 if i==hero else .25+.7*rn(i,2); w=min(u,L); C.o[i][1].data=C.o[i][4]; C.o[i][3].location=(0,0,-90); f=sg(u,L,L+.25); C.put(i,(x+.25*math.sin(u*9)*(i==hero),yy-v*.8*w,0),.3*math.sin(u*8),t*CAD,'fear',.17+1.35*f*f,0); C.o[i][3].location=(0,0,-90)
                z0=HIP; vz=(5.2 if i==hero else 3.+2.5*rn(i,3)); T_=(vz+math.sqrt(vz*vz+36*z0))/18; uu=min(u,T_); top[i].location=(x+(rn(i,4)-.5)*2.4*uu*(i!=hero),yy-(2.6 if i==hero else 1.5)*uu,z0+vz*uu-9*uu*uu-.35*(u>=T_)); top[i].rotation_euler=((1.55 if u>=T_ else 1.55*uu/T_-.0),0,(rn(i,5)-.5)*(3*uu if i!=hero else 0))
            else:
                if i in dead: top[i].location=OFF
                h=.55*max(0,1-abs(y-v*t)/.9); (C.put(i,(x,y-v*t,h),0,t*CAD+i,'fear' if i%4 or i==hero else 'mad',.17) if y-v*t>-9 else C.hide(i))
        sn.at(t); k=sm(sg(t,T[0]+.3,T[1])); view((-2.4+1.7*k,-10.2+2.*k,3.5-.7*k),(-.1,1.2,2.2-.6*k),50,(-.3,-1.2,.9),6.3,0,smack(t,T,.2))
    return tick
def s_fan(): # there goes June
    day(); [things(y) for y in(0,-40)]; jun=PL['fan']; oth=(PL['leap']+PL['twelve'])[:62]; al=jun+oth; random.Random(6).shuffle(al); C=Pages(al); P=rows(al,-4.4,8,1.06,1.03); G=lambda t:-V_*.55*t; c=CUE[0]; wh=paintmat('fw','#e9edf2',.25,0,.8,.06); cg=paintmat('cage','#aeb6c2',.2,1.,0,.05); F=emp(); H=emp(F,(0,0,6.2)); 
    for r_,y in((4.2,-.7),(4.2,.7),(3.2,-1.05),(2.1,-1.2),(1.0,-1.25)): q=curve([[(r_*math.cos(a),y,r_*math.sin(a)) for a in np.linspace(0,2*PI,49)]],.07,cg); q.parent=H
    for k in range(20): a=2*PI*k/20; q=curve([[(1.*math.cos(a),-1.25,1.*math.sin(a)),(3.2*math.cos(a),-1.05,3.2*math.sin(a)),(4.2*math.cos(a),-.7,4.2*math.sin(a)),(4.2*math.cos(a),.7,4.2*math.sin(a))]],.035,cg); q.parent=H
    sp=emp(H); lathe([(0,-1.),(.6,-.95),(.8,-.5),(.8,.6),(0,.6)],wh,(0,0,0),(PI/2,0,0),32,sp)
    for k in range(4): U,W2=np.meshgrid(np.linspace(0,1,12),np.linspace(-1,1,9)); r_=.6+3.2*U; w=W2*(.5+.95*np.sin(U*PI*.85)); an=k*PI/2; q=grid(r_*np.cos(an)-w*np.sin(an),-.3+.45*W2,r_*np.sin(an)+w*np.cos(an),paintmat('vane','#2fb7d8',.2,0,.9,0),'vane'); q.parent=sp
    lathe([(0,0),(2.8,0),(2.9,.3),(.7,.6),(.45,1.2),(.45,6.),(0,6.)],wh,(0,1.2,0),(0,0,0),40,F); SW=Strips(90,5)
    def tick(t):
        g=G(t); F.location=(-4.6,7.2+g,0); F.rotation_euler=(0,0,.78+.1*math.sin(t)); sp.rotation_euler=(0,t*(9+16*sg(t,c-.6,c)),0); w=sm(sg(t,c-.35,c+.1))
        for i,(x,y) in P.items():
            t0=c+.02+.55*rn(i,8)+(x+4)*.05; u=t-t0
            if i in jun and u>0: C.put(i,(x+3*u+13*u*u,y+g-3.6*u*rn(i,1),.3+3.4*u+2.5*u*rn(i,2)-1.2*u*u),u*3,t*22,'fear',0,-.9*min(1,u*3)+math.sin(t*9+i)*.3,1.,True,(math.sin(t*7+i)*.8,2.5*u*rn(i,3),u*5*(rn(i,4)-.5)))
            else: C.put(i,(x+.12*math.sin(t*3+i)+.2*w,y+g+.1*math.sin(t*2+i),0),.35*w,t*CAD+i*1.7,'mad' if i%5==0 and w<.5 else 'fear',.17,-.42*w+.05*math.sin(t*13+i)*w)
        for n,o in enumerate(SW.o): q=.6; u=(t+rn(n,1)*q)%q; o.location=(-6+17*u*(1.2+rn(n,2)),g-5+10*rn(n,3)+u*2*(rn(n,4)-.5),.3+5*rn(n,5)) if t-u>c-.4 else OFF; o.rotation_euler=(0,PI/2+.2*math.sin(n+t*9),PI/2); o.scale=(.5,2.2,1)
        k=sm(sg(t,0,DUR)); view((1.2-.6*k,-10.6,3.6+.2*k),(-.9+.8*k,2.2,3.1),52,(0,-2.4,.8),6.3,g,V((.03,0,.03))*w*math.sin(t*60))
    return tick
def s_leap(): # she waited four years for this
    day(); [things(y) for y in(0,-40)]; hero=NAME.index('FEB 29'); ids=[i for i in PL['leap'] if i!=hero][:84]; C=Pages([hero]+ids); S=Shredder(); J=Jet(170); c0,c1=CUE[:2]; v=V_*.7; G=lambda t:-v*t; P=rows(ids,1.2,10); HS=(.0,-3.5); T0={i:-.3+(DUR-1.4)*(1-(p[1]-1.2)/9.)*.85+.4*rn(i,4) for i,p in P.items()}; T0={i:min(v_,c0-.75-.5*rn(i,8)) if P[i][1]<5 else v_ for i,v_ in T0.items()}; hx=(HS[0],HS[1]); RS=paintmat('red','#e8336d',.55,0,0,.05); own=[]
    for q in range(46): rr=random.Random(q); k=np.linspace(0,1,9); L=rr.uniform(.7,1.4); cv=rr.uniform(-2,2); w=.045; own.append(grid(np.stack([k*0-w,k*0+w],1),np.stack([np.sin(k*cv)*L/max(abs(cv),.2)]*2,1),np.stack([(1-np.cos(k*cv))*L/max(abs(cv),.2)]*2,1),RS if q%3 else C.edge,'own'))
    def tick(t):
        g=G(t); a=sm(sg(t,.6,c0)); cre=2.9*sm(sg(t,0,c0))+2.4*sm(sg(t,c0-.3,c0+.1)); S.at((.1*math.sin(t*29),9.6+g-cre-.0,.04*abs(math.sin(t*21))),(.0,0,.01*math.sin(t*8)),t+.3,((0,-1.) if t<c1 else (.5*math.sin((t-c1)*3.2),-.3))); E=lambda b:G(b)-2.9*sm(sg(b,0,c0))-2.4*sm(sg(b,c0-.3,c0+.1)); J.at(t,E,1.)
        for i,p in P.items():
            t0=T0[i]
            if t<t0: trot(C,i,(p[0]+(1.5 if p[0]>0 else -1.5)*(abs(p[0])<1.6 and p[1]<3)*sg(p[1],4,2),p[1]-.2*cre),t,g)
            else: eat(C,S,i,(p[0],p[1]-.2*cre),t0,t,E)
        if t<c0: j=.5*abs(math.sin(t*5.5)); C.put(hero,(HS[0]+.25*math.sin(t*2.7),HS[1]+g+1.2*a,j),.25*math.sin(t*5.5),t*11,'calm',.02,.12*math.sin(t*5.5),1.,True)
        else:
            u=sg(t,c0,c0+.85); C.put(hero,(.15*math.sin(t*9),mix(HS[1]+1.2+G(c0),8.8+E(t),u**1.7),2.5*math.sin(min(1,u*1.3)*PI/2)),0,t*30,'fear',-.3-.9*u,.4*math.sin(t*30),1.,True) if u<1 else C.hide(hero)
        for n,o in enumerate(own): b=c0+.8+.3*rn(n,1); u=t-b; T_=.95; w=min(u,T_); o.location=OFF if u<0 else ((rn(n,2)-.5)*2.+(rn(n,3)-.5)*3*w,E(b)+7.9-(4.+3*rn(n,4))*w,max(.05,2.3+(2.+3*rn(n,5))*w-5.4*w*w)); o.rotation_euler=(w*7+n,w*5*rn(n,6),n)
        k=sm(sg(t,0,c0)); q=sm(sg(t,c0+.2,c1+.4)); z=E3(sg(t,c1-.1,c1+.35)); view((.25-.3*k,-9.4+1.*k-.6*q+1.1*z,2.5-.3*k+.5*q+1.*z),(0,1.5+1.5*q,1.75+.6*k+.9*q+2.1*z),50-2*z,(0,HS[1]+1.*k+3*q,.9),5.6,g-1.*q,shake(t,[(c0,.14),(c0+.8,.22)]))
    return tick
def s_twelve(): # twelve; then a ruler comes down on nine
    day(); [things(y) for y in(0,-40)]; tw=PL['twelve']; C=Pages(tw); S=Shredder(); J=Jet(90); G=lambda t:-V_*t; c=CUE[0]; SP=[(-1.35,-2.9),(.05,-3.5),(1.4,-2.8)]+[(-2.6,.0),(-1.3,-.35),(0,.1),(1.3,-.35),(2.6,.0),(-2.,1.5),(-.65,1.7),(.7,1.5),(2.05,1.7)]; wd=scanned('rul','oak_veneer_01',.2,'#ffd98a',.5,.3,.2); R_=emp(); box((17.,2.9,.22),wd,(-8.5,0,0),bev=.04,parent=R_); tk=paintmat('tick','#17151b',.5,0,.2,0); [box((.05,(.9 if n%5 else 1.5),.02),tk,(-.6-n*.56,-1.44+(.45 if n%5 else .75),.12),bev=.001,parent=R_) for n in range(29)]
    def tick(t):
        g=G(t); yR=.75
        for n,(i,p) in enumerate(zip(tw,SP)):
            if n>2 and t>=c: C.put(i,(p[0],p[1]+G(c),-.38),0,2.,'fear',0,0,1.,True,(PI/2*.985,0,(rn(i,4)-.5)))
            else: trot(C,i,p,t,g,'mad' if n<3 else None)
        f=sg(t,c-.3,c)**2.2; R_.location=(8.2,yR+G(min(t,c)),.24+.18*math.exp(-max(0,t-c)*9)*abs(math.sin((t-c)*40))*(t>c)); R_.rotation_euler=(0,(1-f)*1.25,0); S.at((0,15.5+g,0),(0,0,0),t,(.5*math.sin(t*2),-.8)); J.at(t,lambda b:G(b)+5.9,.8); k=sm(sg(t,0,DUR)); view((1.6-1.6*k,-11.4+.4*k,3.8-.3*k),(0,1.2,2.1),50,(0,-2.9,.8),6.3,g,shake(t,[(c,.32)]))
    return tick
def s_three(): # the three of them, one at a time
    day(); [things(y) for y in(0,-40)]; W_=[PL['winner'],PL['trips'],PL['stapler']]; C=Pages(W_); S=Shredder(); J=Jet(90); G=lambda t:-V_*t; X=[-1.55,0,1.55]; Q=CUE
    def tick(t):
        g=G(t); [C.put(i,(X[n],-3.+.35*math.sin(t*2+n*2)+g,0),.1*math.sin(t*4+n),t*CAD+n*2,'mad',.17,k=1.+.13*math.exp(-abs(t-Q[n]-.35)*3)*(t>Q[n]-.2)) for n,i in enumerate(W_)]; S.at((.1*math.sin(t*30),12.8+g-1.2*sg(t,0,DUR),0),(0,0,0),t,(.6*math.sin(t*3),-1.)); J.at(t,lambda b:G(b)+3.2,.8); n=0 if t<Q[1]-.1 else 1 if t<Q[2]-.1 else 2; x=X[0]*(1-sm(sg(t,Q[1]-.2,Q[1]+.15)))+X[2]*sm(sg(t,Q[2]-.2,Q[2]+.15)); z=sm(sg(t,Q[0]-.25,Q[0]+.2)); out=0; view((x*.9*z,-10.9+3.6*z,2.8-.9*z),(x*z,.5-1.5*z,1.9-.55*z),46,(x*z,-3.,.9),5.6,g)
    return tick
def s_stapler(): # out of the sky
    day(); [things(y) for y in(0,-40)]; W_=[PL['winner'],PL['trips'],PL['stapler']]; C=Pages(W_); G=lambda t:-V_*t; X=[-1.35,-.05,1.5]; ST=Prop('vintage_stapler',None,K*1.75); c=CUE[0]; Sh=Shredder(); J=Jet(90); dk=Balls(40,paintmat('dust','#e9dcc3',1.,0,0,0),10)
    def tick(t):
        g=G(t); [trot(C,i,(X[n],-3.2+.2*n),t,g,'fear' if t>c-.5 else 'mad') for n,i in enumerate(W_[:2])]
        if t<c: trot(C,W_[2],(X[2],-2.8),t,g,'fear' if t>c-.6 else 'mad')
        else: C.put(W_[2],(X[2],-2.8+G(c),-.38),0,2,'fear',0,0,1.,True,(PI/2*.985,0,.2))
        f=sg(t,c-.32,c); ST.at((X[2]+.55,-1.7+G(c),1.0+13*(1-f**1.8)+.35*math.exp(-max(0,t-c)*8)*abs(math.sin((t-c)*22))*(t>c)),(.12*(1-f),0,PI/2+.25)); Sh.at((.1*math.sin(t*30),11.6+g,0),(0,0,0),t,(0,-1)); J.at(t,lambda b:G(b)+2.,.8); 
        def pf(i,t):
            u=(t-c)/.55
            if not 0<u<1: return None
            a=rn(i,1)*6.28; e=1-(1-u)**2; return V((X[2]+(1.+2.6*e*rn(i,2))*math.cos(a),-1.6+G(c)+(1.6+2.4*e*rn(i,2))*math.sin(a),.2+.7*e*rn(i,3))),.34*rn(i,4)*(1-u*u)
        dk.at(t,pf); b=sg(t,c,c+.9); view((.2,-10.9+.6*b,3.2),(.1,.6,2.2),50,(0,-2.9,.8),6.3,g,shake(t,[(c,.35)]))
    return tick
class Balls: # pooled small balls. f(i,t) -> (place, size) or None
    def __init__(s,n,mat,seg=10): s.o=[lathe([(math.sin(a),-math.cos(a)) for a in np.linspace(0,PI,seg)],mat,(0,0,-60),(0,0,0),seg+4) for _ in range(n)]
    def at(s,t,f):
        for i,o in enumerate(s.o): q=f(i,t); o.location=OFF if q is None else q[0]; o.scale=(1,1,1) if q is None else (max(q[1],1e-3),)*3
def s_trips(): # a paper clip, of all things
    day(); [things(y) for y in(0,-40)]; W_=[PL['winner'],PL['trips']]; C=Pages(W_); S=Shredder(); J=Jet(150); G=lambda t:-V_*t; c0,c1=CUE; cl=paintmat('clip','#d9dee6',.15,1.,0,.03); pc=curve([[(-.9,.0,.0),(.9,0,0),(1.1,.22,.02),(.9,.44,0),(-1.,.44,0),(-1.25,.1,.02),(-1.,-.25,0),(1.2,-.25,0),(1.5,.1,.02),(1.2,.6,0),(-.7,.6,0)]],.05,cl); pc.location=(.55,-3.5+G(c0),.09); pc.rotation_euler=(0,0,.25)
    def tick(t):
        g=G(t); trot(C,W_[0],(-1.45,-3.7-1.2*sg(t,c0,DUR)),t,g,'fear'); u=t-c0
        if u<0: trot(C,W_[1],(.55,-3.),t,g,'mad')
        else:
            y=-3.+G(c0)-V_*.55*(1-math.exp(-u*2.6)); E=lambda b:G(b)-2.2*sg(b,0,c1); w=t-c1; f=min(1,u/.3)
            if w<0: C.put(W_[1],(.55,y,.75*math.sin(f*PI)*(f<1)-.36*f),.15*math.sin(t*20)*(f>=1),t*22,'fear',0,0,1.,True,(1.5*f*f,0,0))
            else: k=min(1,w/.5); C.put(W_[1],(.55*(1-k),mix(y,8.8+E(t),k**1.5),1.9*math.sin(k*PI/2)-.36*(1-k)),0,t*30,'fear',0,.4*math.sin(t*30),1.,True,(1.5-2.4*k,0,0)) if k<1 else C.hide(W_[1])
        S.at((.12*math.sin(t*31),9.8+g-2.2*sg(t,0,c1)*1.,.05*abs(math.sin(t*22))),(0,0,.01*math.sin(t*9)),t,(.15,-1.)); J.at(t,lambda b:G(b)-2.2*sg(b,0,c1)+.2,1.); q=sm(sg(t,c0,c1)); view((-.4+.9*q,-9.9+1.4*q,3.-.5*q),(.0+.3*q,1.6,2.4-.1*q),50,(.4,-2.6+3*q,.7),5.6,g+2.2*sg(t,c0,c1)*.0,shake(t,[(c0,.08),(c1+.45,.25)]))
    return tick
def confetti(n=150): s_=Strips(n,9); return s_
def s_wins(): # home: its own nail on the empty wall
    wallset(-.7); nails(); w=PL['winner']; C=Pages([w]); p=spot(w); CF=confetti(); c=CUE[0]
    def tick(t):
        k=sg(t,0,c); st=V((1.2,-37.5,11.5*DZ-2.6)); e=k; q=st.lerp(p,e)+V((-1.5*math.sin(e*PI),0,3.2*math.sin(e*PI))); u=t-c; sw=.55*math.exp(-max(0,u)*1.5)*math.sin(max(0,u)*9)
        C.put(w,(q.x,q.y-.02,q.z-HIP),0,t*(24 if u<0 else 13),'mad' if u<0 else 'calm',0,sw+(.12*math.sin(t*5) if u>.6 else 0),1.,True,(-6.2832*k if u<0 else 0,0,0))
        for n,o in enumerate(CF.o): b=c+.02+.12*rn(n,1); u2=t-b; a=rn(n,2)*6.28; s1=3+9*rn(n,3); o.location=OFF if u2<0 or(u2>.5 and abs(math.cos(a)*(1.1+s1)*.75)<1.) else (p.x+math.cos(a)*(1.1+s1)*(1-math.exp(-u2*2.4))*.75,p.y-.3-1.2*rn(n,4)*(1-math.exp(-u2*2)),p.z+.6+math.sin(a)*s1*(1-math.exp(-u2*2.4))*.75-1.7*u2*u2*.8); o.rotation_euler=(t*6*rn(n,5)+n,t*5*rn(n,6)+n,n); o.scale=(1.7,1.7,1.7)
        z=sm(sg(t,c-.45,c+.75)); D0=V((-.55,-40.,11.5*DZ+1.9)); D1=V((p.x,-7.6,p.z+.55)); q=D0.lerp(D1,z); to=V((-.55,0,11.5*DZ+1.9)).lerp(V((p.x,0,p.z+.85)),z); view(tuple(q),tuple(to),50-4*z,tuple(p),9.-3*z,0,shake(t,[(c,.25)]))
    return tick
def s_vote(): # the rule, pinned under it
    wallset(-.7); nails(); w=PL['winner']; C=Pages([w]); p=spot(w); CF=confetti(110); c=CUE[0]; nt=emp(); quad([(-1.5,0,-1.05),(1.5,0,-1.05),(1.5,0,1.05),(-1.5,0,1.05)],img('note','note.jpg',.75),parent=nt)
    def tick(t):
        C.put(w,(p.x,-.02,p.z-HIP),0,t*11,'calm',0,.16*math.sin(t*5.2),1.,True); k=sg(t,c-.22,c); nt.location=(p.x+.0,-.55-3.6*(1-k**1.5),p.z-1.55+3*(1-k)) if k>0 else OFF; nt.rotation_euler=(-.04+1.1*(1-k),.05+.02*math.sin(t*2.3)+.5*(1-k)+.12*math.exp(-max(0,t-c)*6)*math.sin((t-c)*30)*(t>c),0)
        for n,o in enumerate(CF.o): h=5.6; dx=(rn(n,1)-.5)*7.5; o.location=(p.x+dx+.2*math.sin(t*2+n),.13 if abs(dx)<2. else -.4-3.4*rn(n,2),p.z+3.4-((rn(n,3)*h+t*(.9+.7*rn(n,4)))%h)); o.rotation_euler=(t*3*rn(n,5)+n,t*3*rn(n,6)+n,n); o.scale=(.9,.9,.9)
        q=sm(sg(t,c-.4,c+.3)); m=sg(t,0,DUR); view((p.x+.3*math.sin(t*.7),-7.6-.5*q+.35*m,p.z+.55-.55*q),(p.x,0,p.z+.85-.75*q),46,(p.x,0,p.z),6.,0,shake(t,[(c,.1)]))
    return tick
run()
