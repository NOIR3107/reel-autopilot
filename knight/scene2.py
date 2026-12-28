"""Knight series, episode 2: The Belly. python scene2.py <width> <samples> <out folder> <a-b | a,b,c>"""
import sys,os; __file__=os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),'scene.py'); _s=open(__file__).read().replace("tl.json","tl2.json"); exec(_s[:_s.index("if __name__=='__main__'")])
BT=TL['mus']['beat']
def beat(m,n=0): return TL['mus'][m]+n*BT-OFF # shot time of beat n after a drop
def snap(m,t): return beat(m,math.ceil((t-beat(m))/BT-.05)) # next beat at or after t
def fly2(p,t,u,P0,V0,rz,spin=250,face_=None,land=.42,far=1.,**k):
    """knocked off his feet u seconds ago: a ballistic flight, then he lies where he lands"""
    far_=(1-math.exp(-u*1.9))*far; hz=max(0,V0[2]*u-4.6*u*u); p.pos=(P0[0]+V0[0]*far_,P0[1]+V0[1]*far_,0); p.rz=rz; a=min(86,spin*u); T0=p.dim[0]+p.dim[1]
    p.pose(t,**{**dict(plant=False,hipz=max(land,T0-2.4*u) if hz<=.02 else T0-.6*min(1,u*3),hop=hz/p.dim[8],wind=.8,root=(-a,0,rz),shR=(-120-30*math.sin(u*9),-46,0),shL=(-110+30*math.sin(u*8),50,0),elR=-24,elL=-30,hiR=(-46,10,0),hiL=(-74,-10,0),knR=46,knL=64),**k})
def debris(n,m,size=(.5,.10,.05),seed=1):
    r=np.random.default_rng(seed); O=[prop(box('db',(size[0]*r.uniform(.4,1.1),size[1]*r.uniform(.7,1.4),size[2]),m,None,(0,0,-9),bev=.012)) for _ in range(n)]; V=[(r.normal(0,1.5),r.normal(0,1.0),r.uniform(1.4,4.2),r.uniform(-500,500),r.uniform(-400,400)) for _ in range(n)]
    def upd(u,c,push=(0,0)):
        for o,v in zip(O,V):
            if u<=0: o.location=(0,0,-9); continue
            z=c[2]+v[2]*u-4.9*u*u; g=u if z>.05 else (v[2]+math.sqrt(v[2]**2+19.6*c[2]))/9.8; o.location=(c[0]+(v[0]+push[0])*g,c[1]+(v[1]+push[1])*g,max(.05,z)); o.rotation_euler=(D(v[3]*g),D(v[4]*g),D(v[3]*.5*g))
    return upd
def room(tab=None): camset('tavern'); lights('tavern'); tab and table(*tab)
def crowd2(sd=0,n=2): # regulars watching from the back
    o=[]
    for i,(x,y,rz) in enumerate(((-1.55,1.55,30),(1.70,1.75,-34))[:n]): p=cast(folk(2+2*i+sd)); p.put(x,y,rz); o.append(p)
    return o
def watch(o,t,mood='see',hop=0):
    for i,p in enumerate(o): p.pose(t,seed=i*3,hop=hop*abs(math.sin(t*10+i)),shR=(-30-40*bool(hop)*abs(math.sin(t*10+i)),8,0),shL=(-26,-8,0),elR=-60,elL=-60); face(p,t,mood,seed=4+i)
FIST=lambda u,sd=1: dict(shR=tr(u,[(-.40,(20,-30,0)),(-.13,(52,-54,0)),(0,(-86,4,22*sd)),(.12,(-88,8,34*sd)),(.50,(-10,-14,0))]),elR=tr(u,[(-.40,-60),(-.13,-104),(0,-6),(.12,-10),(.50,-50)]),T=tr(u,[(-.40,(0,0,14)),(-.13,(-8,0,34)),(0,(16,0,-34)),(.14,(14,0,-38)),(.50,(2,0,0))]),hiR=tr(u,[(-.4,(-6,4,0)),(0,(24,4,0)),(.5,(4,4,0))]),hiL=tr(u,[(-.4,(-8,-4,0)),(0,(-30,-4,0)),(.5,(-8,-4,0))]),knL=tr(u,[(-.4,10),(0,30),(.5,10)]),shL=tr(u,[(-.40,(-50,-14,-14)),(0,(20,-26,0)),(.5,(-40,-14,0))]),elL=-80)
# ------------------------------------------------------------------ tavern
def s_punch():
    room(((-1.15,1.25),14,1.3,.7)); r=cast(rook('fat')); g=cast(grub()); w=crowd2(0,1) if False else []; H=9/30; db=debris(16,tex('old_planks_02',1.,(.62,.44,.30)),(.62,.13,.05)); mg=[prop(mug((0,0,-9),1.)) for _ in range(3)]
    def tick(t):
        u=t-H; us=u if u<0 else (u*.30 if u<.40 else .12+(u-.40)*1.1); g.put(.62-.16*ss(t,H-.15,H),.25,-56); g.pose(t,wind=.1,**FIST(us if u>0 else u)); face(g,t,'grit' if u<.6 else 'laugh',seed=3)
        P0=(-.42,.10)
        if u<0: r.put(*P0,52); r.pose(t,shR=(-60,-20,0),elR=-90,shL=(-70,14,0),elL=-90,T=(-6,0,0),hiR=(10,6,0),hiL=(-12,-6,0),knL=12)
        else: fly2(r,t,us,P0,(-1.05,.62,2.4),52,spin=210,T=(-24*math.exp(-us*3),0,0),N=(-20,0,0))
        face(r,t,'shock' if t<H-.05 else 'hurt',seed=9); c=max(0,us-.42); db(c,(-1.0,.9,.8),(.1,-.5)); [m.__setattr__('location',(-1.2+.3*i+(.6*i-.4)*c,1.25-.9*c,.95+(2.2+.5*i)*c-4.9*c*c) if c>0 else (-1.2+.3*i,1.3,.80)) for i,m in enumerate(mg)]
        a=win((-.02,.1,1.28),1.16,.5,.47); b=win((-.30,.4,1.05),1.06,.5,.50); return dict(win=mixw(a,b,ss(t,H,H+.7)),shake=[(H,44),(H+.12,20),(H+.80,26)],bloom=.34,fx=[('flash',H,.38),('zoomb',H,(-.35,.05,1.25),.16),('split',H,20),('burst',H,(-.30,-.15,1.15),.7),('stars',H,(-.38,-.1,1.85),1.0) if False else ('motes',10),('splash',H+.78,(-1.1,.8,.9),26),('dust',H+.78,(-1.1,.6,.2),1.6,12),('embers',18),('flick',)])
    return tick
def s_floor():
    """he sits in the wreck; a mug, a second mug and then a very big mug find his head"""
    room(); r=cast(rook('fat')); r.put(-.05,1.35,6); [box('pl',(1.0,.16,.05),tex('old_planks_02',1.,(.62,.44,.30)),None,l,rt,bev=.012) for l,rt in(((-.85,1.0,.30),(10,58,20)),((.80,1.1,.34),(-8,-52,-14)),((-.40,.55,.05),(0,4,40)),((.55,.50,.05),(0,-3,-24)),((.10,.35,.06),(0,2,78)))]
    F=[.78,Lw('n1','i')-.16,Le('n1')+.02]; SZ=(.95,1.0,2.7); V=((.75,-.5,1.5),(-.8,-.45,1.5),(.5,-.9,1.1)); m=[prop(mug((0,0,-9),z)) for z in SZ]
    def tick(t):
        k=sum(spring(t-f-.02,3,6)*(.8+.7*(i==2)) for i,f in enumerate(F)); hit=any(0<t-f<.42 for f in F); r.pose(t,**{**SIT,'plant':False,'hipz':.72,'T':(-13+3*k,0,3),'N':(tr(t,[(0,-12),(.5,4)])+11*k,4*math.sin(t*2.1),8+5*math.sin(t*1.7)),'shR':(-6-10*abs(k),34,0),'elR':-14,'shL':(-4-10*abs(k),-36,0),'elL':-12,'wind':.05}); face(r,t,'hurt' if t<.3 or hit else 'sober',seed=9); top=(-.05,1.22,1.88)
        for o,f,z,v in zip(m,F,SZ,V):
            u=t-f; o.location=((top[0],top[1],top[2]+3.2*-u+4.9*u*u) if u<0 else (top[0]+v[0]*u,top[1]+v[1]*u,max(.08*z,top[2]+v[2]*u-4.9*u*u))) if u>-.5 else (0,0,-9); o.rotation_euler=(D(120*u),D(240*max(0,u)*(1 if v[0]>0 else -1)),0)
        return dict(win=mixw(win((0,1.2,1.0),1.50,.5,.52),win((0,1.2,1.14),1.85,.5,.50),ss(t,0,DUR)),shake=[(0,18),(F[0],10),(F[1],12),(F[2],34)],bloom=.28,fx=[('dust',0,(0,1.0,.1),1.4,10),*[('burst',f,(top[0],top[1]-.4,top[2]),.22) for f in F],*[('stars',f,r) for f in F[1:]],('splash',F[0],(top[0],top[1]-.3,top[2]),10),('splash',F[2],(top[0],top[1]-.3,top[2]),30),('motes',24),('flick',)])
    return tick
def s_grubup():
    room(); g=cast(grub()); g.put(.05,-.55,-8)
    def tick(t):
        a=L('gr0'); g.pose(t,wind=.1,hop=.02*abs(math.sin(t*9)),shR=tr(t,[(0,(-10,20,0)),(a+.2,(-104,16,10)),(a+1.0,(-80,2,6)),(Le('gr0'),(-84,6,6))]),elR=tr(t,[(0,-40),(a+.2,-70),(a+.8,-34)])+26*math.sin(t*9)*(t>a+.6),shL=(-14,-34,0),elL=-74,T=(tr(t,[(0,-6),(a+.3,10),(DUR,14)]),0,4*math.sin(t*6)),N=(8,0,3*math.sin(t*8))); face(g,t,'grit' if t<Le('gr0')-.4 else 'stern','gr0',seed=3); g.want=f"gr_{'grit' if mouth_at(t,'gr0')==0 else 'laugh' if False else 'grit'}_{mouth_at(t,'gr0')}"
        return dict(win=mixw(win(headpos(g,-.9),1.50,.5,.44),win(headpos(g,-.55),1.95,.5,.44),ss(t,0,DUR)),shake=[(L('gr0')+.05,16),(Lw('gr0','drinks'),12)],bloom=.28,fx=[('embers',22),('motes',18),('flick',)])
    return tick
def s_charge():
    room(); r=wield(cast(rook('fat')),'wood',1.7,rib=True); g=cast(grub()); g.put(.86,.75,-50); H=Le('rf0')+.22
    def tick(t):
        u=t-H; g.pose(t,shR=(-52,24,46),elR=-96,shL=(-52,-24,-46),elL=-96,T=(tr(u,[(-.3,0),(0,-20),(.5,-4)]),0,tr(u,[(-.3,0),(0,-16),(.5,0)]))); face(g,t,'grin' if u<.4 else 'laugh',seed=3)
        if u<.10: q=slash(u,k=1.2); q={**q,'shR':q['shR'] if u>-.62 else (-150,-10,0)} if u>-.62 else dict(shR=(-84+9*math.sin(t*7),6,14+8*math.sin(t*4.3)),elR=-10,shL=(-30-14*math.sin(t*5),-34,0),elL=-50,hop=.03*abs(math.sin(t*7)),N=(6*math.sin(t*7),0,0),T=(6,0,8*math.sin(t*3.6)),hiR=(6,8,0),hiL=(-10,-8,0),knL=8); r.put(-.80+.34*ss(u,-.2,.05),.05,46); r.pose(t,wind=.3,**q); sw(r,tr(u,[(-.75,112),(-.45,78)]))
        else:
            k=ss(u,.10,.62); d=ss(u,.50,.86); r.put(-.46+.46*k,.05-.35*k,46+330*k); r.pose(t,wind=.6,plant=False,hipz=(r.dim[0]+r.dim[1])*(1-d)+.62*d,root=(84*d*d,0,46+330*k),shR=(-80-70*d,-30,0),elR=-10,shL=(-70-70*d,40,0),elL=-14,T=(10,0,0),hiR=(20*(1-d),6,0),hiL=(-30*(1-d)+10*d,-6,0),knL=20*(1-d)+30*d,knR=10); sw(r,90)
        face(r,t,'grit' if u<.05 else 'shock' if u<.8 else 'hurt','rf0',seed=9); a=win((.02,.2,1.35),1.16,.5,.47); b=win((.12,.2,1.05),1.10,.5,.48); return dict(win=mixw(a,b,ss(t,H-.3,H+.3)),shake=[(H+.86,30)],bloom=.28,fx=[('slash',H,(-.05,-.2,1.1),1.),('dust',H+.84,(0,-.5,.05),1.7,14),('motes',18),('flick',)])
    return tick
def s_mock():
    room(); g=cast(grub()); g.put(.05,-.35,-6); w=crowd2(1)
    def tick(t):
        e=Le('gr1'); la=ss(t,e-.25,e); g.pose(t,hop=.05*abs(math.sin(t*10))*la,shR=tr(t,[(0,(-60,10,20)),(e-.2,(-66,4,30)),(e+.1,(-40,16,40))]),elR=tr(t,[(0,-50),(e,-90)]),shL=(-40,-16,-34),elL=-92,T=(tr(t,[(0,12),(e-.2,16),(e+.15,-14)]),0,0),N=(tr(t,[(0,14),(e,-12)]),0,0)); face(g,t,'grin' if t<e-.2 else 'laugh','gr1',seed=3); watch(w,t,'laugh',.05); [setattr(p,'want',f'{p.who}_laugh_{1+int(t*8+i)%2}') for i,p in enumerate(w)]
        return dict(win=win(headpos(g,-.7),1.62+.05*t,.5,.45),bloom=.28,fx=[('motes',18),('flick',)])
    return tick
def s_hand():
    room(); r=cast(rook('fat')); r.put(-.62,-.15,62); m=cast(tam()); w=lamp('AREA',(1.6,-2.6,2.4),(.5,.3,1.3),60,'#cfe0ff',1.4)
    def tick(t):
        k=ss(t,.05,.55); m.put(.86-.16*k,.42,-54); r.pose(t,**{**SIT,'plant':False,'hipz':.72,'T':(tr(t,[(0,26),(L('tm0')+.6,4)]),0,0),'N':(tr(t,[(0,24),(L('tm0')+.6,-22)]),0,0),'shR':(-20,16,0),'elR':-10,'shL':(6,-26,0),'elL':-8}); face(r,t,'hurt' if t<L('tm0')+.4 else 'sober',seed=9)
        m.pose(t,wind=.14,T=(26*k,0,0),N=(-6*k,0,0),shR=tr(t,[(0,(-6,8,0)),(.55,(-74,-6,6)),(DUR,(-70,-6,6))]),elR=tr(t,[(0,-20),(.55,-10)]),shL=(18,-14,0),elL=-46,hiR=(-14,3,0),knR=10,hiL=(12,-3,0)); face(m,t,'smile','tm0',seed=6)
        return dict(win=mixw(win((.05,.1,1.05),1.30,.5,.48),win((.15,.15,1.18),1.55,.5,.47),ss(t,.1,DUR)),bloom=.32,fx=[('motes',30),('embers',10),('flick',)])
    return tick
def s_squint():
    room(); r=cast(rook('fat')); r.put(0,-.1,14)
    def tick(t): r.pose(t,**{**SIT,'plant':False,'hipz':.72,'T':(0,0,0),'N':(-12,tr(t,[(0,0),(.5,12)]),tr(t,[(0,-6),(.5,-14)])),'shR':(-14,16,0),'shL':(-10,-20,0)}); face(r,t,'drunk' if t<.25 else 'sober','rf1',seed=5); return dict(win=win(headpos(r,-1.35-.25),2.35+.1*t,.5,.46),bloom=.28,fx=[('motes',20),('flick',)])
    return tick
def s_forget():
    room(); m=cast(tam()); m.put(0,-.2,-8)
    def tick(t):
        a=Lw('tm1','everybody'); k=ss(t,a-.1,Le('tm1')); m.pose(t,wind=.12,T=(20-6*k,0,0),N=(-14+4*k,0,tr(t,[(0,10),(a,-4)])),shR=(-58,-6,10),elR=-14,shL=(10,-14,0),elL=-30); face(m,t,'smile','tm1',seed=8); t>Le('tm1')-.05 and setattr(m,'want','tm_dark_0') # the smile stops a moment too early
        return dict(win=mixw(win(headpos(m,-.35),2.15,.5,.45),win(headpos(m,-.20),2.95,.5,.44),ss(t,0,DUR)),bloom=.28,fx=[('motes',12),('flick',),('dim',a,.40)])
    return tick
def s_round2():
    room(); r=cast(rook('fat')); g=cast(grub()); w=crowd2(0); P_=[beat('round',i) for i in range(1,24)]; P_=[h for h in P_ if h<DUR+.3]
    def tick(t):
        i=min(range(len(P_)),key=lambda i:abs(t-P_[i]-.06)); u=t-P_[i]; q=FIST(max(-.23,min(.23,u))*1.0); 
        if i%2: q={**q,'shR':q['shL'],'elR':q['elL'],'shL':(q['shR'][0],-q['shR'][1],-q['shR'][2]),'elL':q['elR'],'T':(q['T'][0],0,-q['T'][2])}
        g.put(.60,.12,-58); g.pose(t,**q); face(g,t,'grit' if t<DUR*.62 else 'shock',seed=3); jl=sum(math.exp(-(t-h)*9)*math.sin((t-h)*34) for h in P_ if t>h); k=ss(t,DUR*.45,DUR*.75); r.put(-.50,.02,54); r.pose(t,wind=.12,T=(-5*jl-3,0,3*jl),N=(-4*jl+4,0,0),hop=.025*abs(jl),shR=(10+8*k,40-24*k,0),elR=-20-60*k,shL=(8,-44+26*k,0),elL=-20-60*k,hiR=(6,9,0),hiL=(-6,-9,0)); face(r,t,'hurt' if u<.16 and k<.5 else 'grit' if k<.5 else 'proud',seed=9); watch(w,t,'cheer',.04)
        fx=[('motes',14),('flick',)]+[('burst',h,(-.12+.03*(j%2),-.28,1.02+.10*(j%2)),.26) for j,h in enumerate(P_)]; return dict(win=mixw(win((.02,.1,1.32),1.12,.5,.47),win((-.05,.1,1.38),1.42,.5,.47),ss(t,0,DUR)),shake=[(h,15) for h in P_],bloom=.32,fx=fx)
    return tick
def s_bump():
    room(); r=cast(rook('fat')); g=cast(grub()); w=crowd2(0); H=snap('round',Le('n4')+.10); db=debris(20,tex('old_planks_02',1.,(.62,.44,.30)),(.7,.15,.05),5)
    J=snap('round',L('n4')+.25)
    def tick(t):
        jg=(spring(t-J,2.2,6)+.5*math.sin(t*15)*ss(t,J+.75,J+.95))*(t<H-.5)
        u=t-H; us=u if u<0 else(u*.28 if u<.35 else .098+(u-.35)*1.15); wu=ss(u,-.55,-.14)*(1-ss(u,-.10,0)); go=ss(u,-.12,.02)*(1-ss(u,.6,1.0)); r.put(-.62-.16*wu+.42*ss(u,-.12,.02),.02,56); r.pose(t,wind=.3,T=(20*wu-24*go-6*jg,0,5*jg),N=(-6*wu+10*go-3*jg,0,0),shR=(-30*wu+46*go,20+20*go,0),elR=-60*wu-20,shL=(-30*wu+46*go,-20-20*go,0),elL=-60*wu-20,hiR=(-16*wu+14*go,8,0),hiL=(12*wu-22*go,-8,0),knR=20*wu+4,knL=16*go+8,hop=.10*go*math.exp(-max(0,u)*4)+.03*abs(jg)); face(r,t,'proud' if u<-.4 else 'grit' if u<.25 else 'laugh','x' if False else 'n4',seed=9); r.want=r.want[:-1]+('2' if u>.5 else '0')
        if u<0: g.put(.62+.05*max(0,spring(t-J,3,4)),.12,-58); g.pose(t,**(FIST(t-J) if t<J+.12 else dict(shR=tr(t,[(J+.12,(-88,8,34)),(J+.40,(-150,30,0)),(J+.9,(-60,10,20))]),elR=tr(t,[(J+.12,-10),(J+.40,-60),(J+.9,-70)]),shL=(-50,-10,-20),elL=-70,T=(tr(t,[(J+.12,14),(J+.36,-16),(J+1.,0)])-6*ss(u,-.4,0),0,0)))); face(g,t,'grit' if t<J else 'shock',seed=3)
        else: fly2(g,t,us,(.62,.12),(.80,1.9,3.1),-58,spin=240,T=(26*math.exp(-us*4),0,0)); face(g,t,'hurt',seed=3)
        c=max(0,us-.34); db(c,(1.15,1.6,1.2),(.0,-.6)); watch(w,t,'see' if u<0 else 'cheer',.0 if u<0 else .06)
        return dict(win=mixw(mixw(win((-.05,.1,1.34),1.36,.5,.47),win((-.12,.1,1.22),1.60,.5,.47),ss(t,J,H-.15)),win((.10,.2,1.30),1.02,.5,.47),ss(u,-.05,.35)),shake=[(J,16),(H,48),(H+.12,28),(H+.62,24)],bloom=.36,fx=[('flash',H,.45),('zoomb',H,(.1,0,1.15),.20),('split',H,22),('burst',J,(-.10,-.28,1.05),.30),('burst',H,(.12,-.25,1.1),1.0),('shock',H,(.1,0,0),2.6) if False else ('motes',12),('dust',H+.62,(1.1,1.4,.2),2.0,16),('flick',)])
    return tick
def s_disgust():
    room(); m=cast(tam()); m.put(.34,-.1,-22); r=cast(rook('fat')); r.put(-.62,.55,26)
    def tick(t): a=L('tm2'); e=Le('tm2'); m.pose(t,wind=.1,hop=.02*abs(math.sin(t*11))*(t<a+.9),T=(tr(t,[(0,12),(a+.9,-4)]),0,0),N=(tr(t,[(0,10),(a+.9,-2)]),0,8),shR=tr(t,[(0,(-70,6,24)),(a+.8,(-64,4,20)),(a+1.3,(-20,8,0))]),elR=tr(t,[(0,-120),(a+.8,-116),(a+1.3,-30)]),shL=(-34,-10,-20),elL=-80); face(m,t,'laugh' if t<a+.7 else 'grin','tm2',seed=6); r.pose(t,T=(-8,0,0),shR=(-18,14,34),elR=-86,shL=(-18,-14,-34),elL=-86); face(r,t,'proud',seed=9); return dict(win=win(headpos(m,-.75),1.75+.06*t,.56,.45),bloom=.28,fx=[('motes',20),('flick',)])
    return tick
# ------------------------------------------------------------------ meadow
def s_walk():
    meadow('morning',((4.6,-1.7,1.7),)); r=wield(cast(rook('fat')),'wood',1.7,rib=True); m=cast(tam())
    def tick(t):
        d=7.6-.42*t; r.put(*at(d,-.55),10); m.put(*at(d+.25,.62),-6); g=walk(t*6.2,22,16); r.pose(t,wind=.22,sway=.05*math.sin(t*6),**{**g,'T':(3,3*math.sin(t*6.2),0),'N':(8,0,tr(t,[(0,0),(1.2,-24),(2.6,-24),(3.2,0)])),'shR':(-34,14,0),'elR':-60}); sw(r,150); face(r,t,'sober' if t<2 else 'talk',seed=9); h=walk(t*6.8+1.6,26,26); m.pose(t,wind=.35,**{**h,'N':(0,0,tr(t,[(0,24),(1.6,24),(2.4,0)]))}); face(m,t,'smile' if t<2.2 else 'soft',seed=6)
        return dict(win=mixw(win((*at(d,0.),1.42),1.12,.5,.5),win((*at(d,.12),1.55),1.38,.5,.5),ss(t,0,DUR)),fx=[('motes',30),('petals',12,'#ffffff')])
    return tick
def s_day1():
    meadow('day',((4.92,-1.5,1.5),)); r=wield(cast(rook('fat')),'wood',1.7,rib=True); d=dmy(5.6,.42,1); m=cast(tam()); m.put(*at(7.6,1.15),-30); H=Lw('n6','lost')-.15; B2=H+.42
    def tick(t):
        wk=1-ss(t,1.15,1.45); r.put(*at(5.6,-2.05+1.33*min(1,t/1.35)),50+34*wk); u=t-H; f=t-B2; d['spin'].rotation_euler=(0,0,D(-560*(1-math.exp(-max(0,u)*2.2)))); d['top'].rotation_euler=(D(6*spring(u,3,3)),0,0)
        if f<0: r.pose(t,wind=.2,**(slash(u,k=1.2) if u>-.62 else ({**walk(t*7.6,26*wk,20*wk),'shR':REST,'elR':-22} if t<1.45 else dict(shR=(REST[0]-8*math.sin(t*6),REST[1],REST[2]),elR=-22,shL=(8,-14,0),hop=.02*abs(math.sin(t*8)),T=(4+3*math.sin(t*6),0,0)))))
        else: k=min(1,f/.45); r.pose(t,**{**SIT,'plant':False,'hipz':(r.dim[0]+r.dim[1])*(1-k)+.72*k,'hiR':(-84*k,12,0),'hiL':(-80*k,-14,0),'knR':16,'knL':30,'T':(-16*(1-k)+6*k,0,0),'N':(-20*math.exp(-f*4),0,0),'shR':(-20,30,0),'shL':(-20,-34,0),'hop':.10*math.sin(min(1,f/.3)*math.pi)}); sw(r,100)
        face(r,t,'grit' if f<0 else 'hurt' if f<.7 else 'sad',seed=9); m.pose(t,shR=(-30,8,30),elR=-90,shL=(-30,-8,-30),elL=-90,T=(-4,0,0)); face(m,t,'smile' if f<.1 else 'laugh',seed=6); c=at(5.6,-.12); return dict(win=mixw(win((c[0],c[1],1.25),1.05,.5,.48),win((c[0],c[1],1.18),1.42,.5,.48),ss(t,0,DUR)),shake=[(H,12),(B2,26),(B2+.45,20)],fx=[('slash',H,(*at(5.2,.2),1.2),.9),('straw',H,(*at(5.3,.4),1.2),16),('stars',B2,r),('burst',B2,(*at(5.2,-.45),1.7),.4),('dust',B2+.45,(*at(5.3,-.72),.05),1.6,12),('petals',10,'#ffffff')])
    return tick
def s_day30():
    """same dummy, same bonk, slower"""
    meadow('sunset',((4.92,-1.5,1.5),)); r=wield(cast(rook_mid()),'wood',1.75,rib=True); d=dmy(5.6,.42,1); m=cast(tam()); m.put(*at(7.6,1.15),-30); B2=.62
    def tick(t):
        f=t-B2; v=f if f<0 else f*.42; d['spin'].rotation_euler=(0,0,D(-70*t-(200*(1-math.exp(-max(0,t-.2)*1.6))))); r.put(*at(5.6,-.66-.10*ss(v,0,.8)),50); k=ss(v,.0,.95)
        if f<0: r.pose(t,wind=.2,shR=REST,elR=-22,shL=(-50,-20,20),elL=-90,T=(6,0,0),hiR=(10,6,0),hiL=(-16,-6,0),knL=14)
        else: r.pose(t,wind=.5,sway=.2*math.sin(t*2),plant=False,hipz=(r.dim[0]+r.dim[1])*(1-.16*k),root=(-20*k,0,50),T=(-16*k,0,-10*k),N=(-34*ss(v,0,.18),0,22*ss(v,0,.2)),shR=(-90-70*k,-30*k,0),elR=-16,shL=(-70-70*k,40*k,0),elL=-20,hiR=(-16*k,8,0),hiL=(-46*k,-8,0),knR=26*k,knL=40*k)
        sw(r,100); face(r,t,'grit' if f<0 else 'shock' if f<.35 else 'hurt',seed=9); m.pose(t,shR=(-30,8,30),elR=-90,shL=(-30,-8,-30),elL=-90,T=(-4,0,0)); face(m,t,'grin' if f>.2 else 'smile',seed=6); c=at(5.6,-.14)
        e=at(5.6,-.86); return dict(win=mixw(win((c[0],c[1],1.22),1.34,.5,.48),win((e[0],e[1],1.12),1.12,.5,.48),ss(t,B2,B2+1.3)),shake=[(B2,18)],fx=[('stars',B2,r),('burst',B2,(*at(5.2,-.40),1.85),.18),('petals',14,'#ffe0b0'),('motes',18)])
    return tick
def s_day90():
    meadow('morning',((4.92,-1.5,1.5),)); r=wield(cast(rook_ep(2)),'wood',1.75,rib=True); d=dmy(5.6,.46,2); T0=beat('turn'); HS=[T0,T0+2*BT,T0+4*BT]; H=HS[-1]; top0=d['top'].location.copy(); db=debris(14,tex('old_planks_02',1.,(.75,.62,.45)),(.42,.12,.06),9)
    def tick(t):
        r.put(*at(5.6,-.74+.14*ss(t,HS[0]-.2,HS[0])),48); q=slashes(t,HS,k=1.3) if t>HS[0]-.62 else dict(shR=tr(t,[(0,(10,16,0)),(HS[0]-.62,REST)]),elR=-22,shL=(8,-14,0),T=(4,0,0),N=(10,0,0)); r.pose(t,wind=.45,**q); face(r,t,'focus' if t<HS[0]-.2 else 'grit',seed=9); u=t-H; hit=sum(spring(t-h,3,5) for h in HS[:-1])
        d['spin'].rotation_euler=(0,0,D(-30*hit)); s=max(0,u); d['top'].location=(top0[0]+2.6*s,top0[1]+.6*s,top0[2]+3.4*s-4.6*s*s) if u>0 else top0; d['top'].rotation_euler=(D(-200*s),D(420*s),0); db(s,(*at(5.6,.46),1.1),(1.2,0)); c=at(5.6,-.08); a=win((c[0],c[1],1.25),1.16,.5,.48); b=win((c[0],c[1],1.22),1.42,.5,.48)
        return dict(win=mixw(a,b,ss(t,0,H)) if u<0 else mixw(b,win((c[0]+.2,c[1],1.4),1.08,.5,.48),ss(u,0,.35)),shake=[(HS[0],22),(HS[1],26),(H,46),(H+.12,24)],bloom=.34,fx=[*[('slash',h,(*at(5.25,.28),1.2),1.2) for h in HS],*[('straw',h,(*at(5.3,.44),1.15),26+30*(h==H)) for h in HS],('burst',H,(*at(5.3,.40),1.2),.8),('flash',H,.4),('zoomb',H,(*at(5.4,.4),1.2),.20),('split',H,16),('dust',H,(*at(5.3,.46),.05),1.8,14),('petals',12,'#ffffff')])
    return tick
def s_scarf():
    meadow('sunset',((4.4,-1.4,1.4),)); r=wield(cast(rook_ep(2)),'wood',1.75,rib=True); m=cast(tam()); r.put(*at(5.5,-.50),42); m.put(*at(5.6,.70),-50)
    def tick(t):
        a,b,c=L('tm3'),L('ra0'),L('tm4'); up=ss(t,0,.35)*(1-ss(t,b+.25,b+.6)); m.pose(t,wind=.16,T=(10*up,0,0),N=(tr(t,[(0,6),(b,4),(c-.4,-4)]),0,tr(t,[(b,0),(c-.35,30),(c+.1,4)])),shR=(-80*up-4+4*math.sin(t*9)*up,2,-8*up),elR=-20-2*up,shL=(-76*up-4+4*math.sin(t*9+2)*up,-2,-14*up),elL=-20-4*up); face(m,t,'soft' if t<b+.2 else 'focus' if t<c-.08 else 'smile','tm3','tm4',seed=4)
        r.pose(t,wind=.16,T=(2,0,0),N=(tr(t,[(0,-6),(b,10)]),0,tr(t,[(0,0),(b-.05,-18)])),shR=(6,14,0),shL=(4,-14,0)); sw(r,140); face(r,t,'smileR' if t<b-.05 else 'talk','ra0',seed=9); w0=win((*at(5.5,.08),1.78),1.52,.5,.46); w1=win(headpos(m,-.25),2.5,.5,.45); w2=win(headpos(r,-.25),2.3,.5,.45)
        return dict(win=w0 if t<b-.12 else mixw(w2,w2,0) if t<Le('ra0')+.06 else mixw(w1,(w1[0],w1[1],w1[2]*1.12),ss(t,Le('ra0'),DUR)),fx=[('motes',26),('petals',8,'#ffffff')])
    return tick
# ------------------------------------------------------------------ the road, at night
def cart(d,x):
    px,py=at(d,x); wd=tex('old_planks_02',1.,(.34,.24,.18)); box('ct',(1.7,.9,.12),wd,None,(px,py,.72),(0,8,12),bev=.02); [box('cs',(1.7,.06,.42),wd,None,(px+.0,py+s_*.44,.95),(0,8,12),bev=.02) for s_ in(-1,1)]
    for s_ in(-1,1): w=cyl(.44,.10,(px-.55,py-.55*s_,.44),wd); w.rotation_euler=(D(90),0,D(12))
    w=cyl(.44,.10,(px+1.0,py-.75,.07),wd); return px,py
FIRE_L=None
def road(): # campfire light on everybody
    meadow('night',((4.9,-1.9,1.9),)); cx_,cy_=cart(8.8,.15); a=lamp('POINT',(cx_-.2,cy_-1.0,1.3),0,0,'#ff7a2a',.5); b=lamp('POINT',(*at(6.2,1.9),.9),0,0,'#ff8a3a',.5); return a,b,(cx_,cy_)
def blaze(t,c,k=1.): return [('fire',(c[0]-.5,c[1]-.2,.75),1.9*k,1.2,0,1,1.,-9,99,True),('fire',(c[0]+.4,c[1]-.2,.80),2.4*k,1.3,0,2,1.,-9,99,True),('fire',(c[0]+1.0,c[1]-.7,.10),1.0*k,.7,0,3,1.,-9,99,True)]
def flick(t,s=0): return .82+.18*math.sin(t*23+s)*math.sin(t*13+2*s)
def s_road():
    a,b,c=road(); s=cast(sable()); r=wield(cast(rook_ep(2)),'wood',1.75,rib=True); m=cast(tam()); r.put(*at(4.9,-1.0),152); m.put(*at(5.3,1.12),-160)
    def tick(t):
        a.energy=260*flick(t); b.energy=90*flick(t,3); s.put(*at(7.0,.10),-14); th=math.sin(t*3.2); s.pose(t,wind=.35,shR=(-70+34*th,10,0),elR=-50-30*th,shL=(-46,-10,-20),elL=-84,T=(4,0,6*th),N=(8,0,10*th)); face(s,t,'grin',seed=3); k=walk(t*4.6,14*(1-ss(t,1.0,1.5)),8*(1-ss(t,1.0,1.5))); r.put(*at(4.5+.4*ss(t,0,1.4),-.98),152); r.pose(t,wind=.3,**k); sw(r,140); face(r,t,'focus'); m.pose(t,wind=.3,shR=(4,8,0),elR=-14); face(m,t,'line')
        return dict(win=mixw(win((*at(6.4,0.),1.5),1.0,.5,.5),win((*at(7.0,.08),1.40),1.62,.5,.48),ss(t,.1,DUR)),bloom=.42,fx=[*blaze(t,c),('letters',(*at(7.9,.1),1.5),9,1.3),('embers',60),('motes',8)])
    return tick
def letter_img():
    import cairocffi as C; W_,H_=1100,760; S=C.ImageSurface(C.FORMAT_ARGB32,W_,H_); c=C.Context(S); c.set_source_rgb(.86,.76,.56); c.paint(); R=np.random.default_rng(4); c.set_source_rgba(.55,.40,.22,.10); [(c.arc(R.uniform(0,W_),R.uniform(0,H_),R.uniform(20,140),0,7),c.fill()) for _ in range(40)]; c.set_source_rgba(.45,.30,.18,.5); c.set_line_width(4); c.move_to(0,0); c.line_to(W_/2,H_*.52); c.line_to(W_,0); c.stroke(); c.select_font_face('serif',C.FONT_SLANT_ITALIC,C.FONT_WEIGHT_BOLD); c.set_source_rgb(.18,.10,.10); c.set_font_size(170); c.move_to(230,H_*.80); c.show_text('To Rook'); c.arc(W_/2,H_*.50,74,0,7); c.set_source_rgb(.42,.20,.66); c.fill(); c.set_source_rgb(.62,.42,.86); c.set_line_width(9); [(c.arc(W_/2+d_*26,H_*.50-6,20,0,7),c.stroke()) for d_ in(-1,1)]; f='/tmp/let%d.png'%os.getpid(); S.write_to_png(f); return f
def s_letter():
    a,b,c=road(); s=cast(sable()); m=bpy.data.materials.new('let'); m.use_nodes=True; T_=m.node_tree; i_=T_.nodes.new('ShaderNodeTexImage'); i_.image=bpy.data.images.load(letter_img()); T_.links.new(i_.outputs[0],T_.nodes['Principled BSDF'].inputs['Base Color']); T_.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9; px,py=at(4.6,.0); o=obj('let',[(-.55,0,-.38),(.55,0,-.38),(.55,0,.38),(-.55,0,.38)],[(0,1,2,3)],m); u_=o.data.uv_layers.new(); [setattr(u_.data[i],'uv',uv_) for i,uv_ in enumerate(((0,0),(1,0),(1,1),(0,1)))]; prop(o); lk=lamp('AREA',(px+.6,py-1.6,2.6),(px,py,1.6),46,'#ffd9b0',.8)
    def tick(t):
        a.energy=260*flick(t); s.put(*at(7.4,.6),-20); s.pose(t,wind=.3,shR=(-90,10,0),elR=-20); face(s,t,'grin'); o.location=(px,py,1.62-.06*t); o.rotation_euler=(D(-8+5*math.sin(t*2)),D(6*math.sin(t*1.7)),D(8+6*math.sin(t*1.3))); q=ss(t,.7,DUR+.5); f=[('fire',(px-.45+.18*i,py-.05,1.18+.02*(i%2)-.06*t),(.14+.62*q)*(1+.2*(i%3)),.20,0,20+i,min(1,.3+q),-9,99) for i in range(6)]
        return dict(win=win((px,py,1.60),2.25+.12*t,.5,.47),bloom=.4,fx=[*blaze(t,c),*f,('embers',50)])
    return tick
def scl(mood,key,z0,z1,dim=0,moodb=None):
    a,b,c=road(); s=cast(sable()); p=at(6.0,.05); s.put(*p,-10); k_=lamp('POINT',(p[0]-.7,p[1]-1.1,1.3),0,0,'#ff8a3a',.3)
    def tick(t):
        k_.energy=26*flick(t,1); a.energy=240*flick(t); e=Le(key); s.pose(t,wind=.35,shR=(-74,14,16),elR=-96,shL=(-16,-12,0),elL=-40,T=(4,0,0),N=(4,tr(t,[(0,0),(DUR,7)]),tr(t,[(0,-8),(DUR,6)]))); face(s,t,mood if not moodb or t<e else moodb,key,seed=3); bpy.context.view_layer.update(); h=s.b['handR'].matrix_world.translation
        return dict(win=mixw(win(headpos(s,-.35),z0,.5,.45),win(headpos(s,-.2),z1,.5,.45),ss(t,0,DUR)),bloom=.4,fx=[*blaze(t,c),('fire',(h.x,h.y-.05,h.z+.05),.42,.24,0,30,1.,-9,99),('embers',40)]+([('dim',0,dim)] if dim else []))
    return tick
def s_sacl(): return scl('tease','sa0',2.0,2.45)
def s_iknow(): return scl('smirk' if False else 'grin','sa1',2.9,3.3,.35,'dark')
def s_hurt():
    a,b,c=road(); r=cast(rook_ep(2)); p=at(5.8,0.); r.put(*p,12); k_=lamp('POINT',(p[0]+1.0,p[1]-1.0,1.5),0,0,'#ff8a3a',.3)
    def tick(t): k_.energy=34*flick(t,1); a.energy=200*flick(t); r.pose(t,wind=.3,T=(4,0,0),N=(tr(t,[(0,12),(DUR,2)]),0,tr(t,[(0,-6),(DUR,4)])),shR=(4,10,0),elR=-20); face(r,t,'sad' if t<Le('ra1')-.05 else 'grit','ra1',seed=9); return dict(win=win(headpos(r,-.25),2.35+.25*t,.5,.45),bloom=.36,fx=[('embers',40),('letters',(*at(7.0,.5),.8),8,1.2)])
    return tick
def duel(): a,b,c=road(); r=wield(cast(rook_ep(2)),'wood',1.75,rib=True); s=cast(sable()); s.put(*at(7.6,1.12),-38); f=lamp('POINT',(*at(5.9,-.2),1.5),0,0,'#ff7a2a',.4); return a,b,c,r,s,f
def throw(u,sd=1): # a fire throw, u = seconds after the ball leaves
    q=dict(shR=tr(u,[(-.36,(-40,20,0)),(-.12,(-150,34,0)),(.02,(-88,0,10)),(.35,(-60,10,0))]),elR=tr(u,[(-.36,-80),(-.12,-60),(.02,-4),(.35,-50)]),shL=(-34,-26,0),elL=-60,T=tr(u,[(-.36,(0,0,10)),(-.12,(-10,0,26)),(.02,(14,0,-22)),(.35,(4,0,0))]))
    return q if sd>0 else {**q,'shR':(q['shL'][0],-q['shL'][1],0),'elR':q['elL'],'shL':(q['shR'][0],-q['shR'][1],-q['shR'][2]),'elL':q['elR'],'T':(q['T'][0],0,-q['T'][2])}
def s_burn1():
    a,b,c,r,s,f=duel(); LA=[beat('fight',i) for i in(1,2,3,4,5,6,7,8) if beat('fight',i)<DUR+.4]; X=[-.95,-.30,-1.05,-.35]
    def tick(t):
        a.energy=260*flick(t); i=min(range(len(LA)),key=lambda i:abs(t-(LA[i]-.30)-.02)); s.pose(t,wind=.4,**throw(t-(LA[i]-.30),1 if i%2 else -1)); face(s,t,'grin',seed=3); x=tr(t,[(0,-.62)]+[(h-.02,X[j%4]) for j,h in enumerate(LA)]); vx=(tr(t+.05,[(0,-.62)]+[(h-.02,X[j%4]) for j,h in enumerate(LA)])-x)*20; r.put(*at(5.9,x),44); u=min((t-h for h in LA),key=abs); dk=math.exp(-(u/.16)**2); r.pose(t,wind=.4,plant=False,hipz=(r.dim[0]+r.dim[1])*(1-.10*dk),T=(8+10*dk,-9*vx*.5,0),shR=(-50,-10,0),elR=-50,shL=(-60,-24,-20),elL=-70,hiR=(-10-14*dk,8,0),knR=22+26*dk,hiL=(8+4*dk,-8,0),knL=10+30*dk); sw(r,40); face(r,t,'shock' if dk>.4 else 'grit',seed=9); f.energy=60*sum(math.exp(-abs(t-h)*7) for h in LA)
        hs=at(7.5,.85); B_=[('ball',(hs[0],hs[1],1.45),(*at(5.75,X[(j+1)%4]*.9-.05 if j%4<9 else 0),1.0+.35*(j%2)),h-.30,h,0,.95) for j,h in enumerate(LA)]
        return dict(win=mixw(win((*at(6.4,.05),1.30),1.12,.5,.48),win((*at(6.2,-.05),1.30),1.30,.5,.48),ss(t,0,DUR)),shake=[(h,20) for h in LA],bloom=.42,fx=[*blaze(t,c),*B_,('embers',60)])
    return tick
def s_burn2():
    a,b,c,r,s,f=duel(); H=snap('fight',.35); K=H+2*BT; r.put(*at(5.7,-.55),44)
    def tick(t):
        a.energy=280*flick(t); u=t-K; s.pose(t,wind=.6,shR=tr(u,[(-1.0,(-60,20,0)),(-.30,(-172,20,0)),(-.02,(-80,0,10)),(.5,(-70,6,10))]),elR=-14,shL=tr(u,[(-1.0,(-60,-20,0)),(-.30,(-172,-20,0)),(-.02,(-80,0,-10)),(.5,(-70,-6,-10))]),elL=-14,T=tr(u,[(-1.0,(0,0,0)),(-.30,(-16,0,0)),(-.02,(18,0,0)),(.5,(10,0,0))])); face(s,t,'laugh' if u>-.2 else 'grit',seed=3); f.energy=70+330*math.exp(-abs(u)*4)
        if u<.03: r.pose(t,wind=.5,T=(14,0,-8),shR=(-86,-12,30),elR=-40,shL=(-84,12,-20),elL=-46,hiR=(16,6,0),hiL=(-26,-6,0),knL=30,N=(8,0,0)); sw(r,14,0,34)
        else: fly2(r,t,u*.8,at(5.7,-.55),(-.55,-.35,1.7),44,spin=190); sw(r,40)
        face(r,t,'focus' if t<H else 'shock' if t<H+.4 else 'grit' if u<0 else 'hurt',seed=9); w0=at(7.4,.8); w1=at(5.4,-.6); W_=[('fire',(w0[0]+(w1[0]-w0[0])*k_,w0[1]+(w1[1]-w0[1])*k_,0),2.2,1.3,0,70+i,1.,K-.42+.42*k_,K-.05+.42*k_+.30) for i,k_ in enumerate((0,.18,.36,.54,.72,.9))]
        return dict(win=mixw(win((*at(5.9,-.2),1.42),1.45,.5,.47),win((*at(5.9,-.22),1.15),1.10,.5,.50),ss(t,K-.45,K+.1)),shake=[(H,24),(K,50),(K+.12,30)],bloom=.44,fx=[*blaze(t,c),('ball',(*at(7.5,.85),1.45),(*at(5.45,-.30),1.35),H-.30,H,0,1.),('blade',r.S,H,K+.3,0,1.1),*W_,('flash',K,.45),('zoomb',K,(*at(5.7,-.5),1.3),.22),('split',K,20),('dust',K+.4,(*at(5.2,-.9),.05),1.6,12),('embers',70)])
    return tick
def ring_fire(c,t,k=1.,t1=99,n=8): return [('fire',(c[0]+math.cos(i/n*6.283+.3)*1.75,c[1]+math.sin(i/n*6.283+.3)*1.3+.2,0),(1.25+.4*(i%3))*k,.95,0,50+i,1.,-9,t1,math.sin(i/n*6.283+.3)>-.15) for i in range(n)]
KN=lambda up=0.: dict(plant=False,hipz=1.18+.92*up,hiR=(20*(1-up)+4*up,5,0),knR=90*(1-up)+4,hiL=(-84*(1-up)-6*up,-6,0),knL=88*(1-up)+8*up)
def s_down():
    a,b,c=road(); r=wield(cast(rook_ep(2)),'wood',1.75,rib=True); p=at(5.7,0.); r.put(*p,16); f=lamp('POINT',(p[0]+.5,p[1]-1.3,1.0),0,0,'#ff7a2a',.4); g=lamp('POINT',(p[0]-.5,p[1]-.9,.9),0,0,'#8a55ff',.2)
    def tick(t):
        f.energy=70*flick(t,1); a.energy=220*flick(t); gl=ss(t,Le('ra2')-.2,DUR); g.energy=50*gl; r.pose(t,wind=.35,**{**KN(),'T':(26+2*math.sin(t*3),0,0),'N':(tr(t,[(0,30),(L('ra2'),22),(DUR,10)]),0,0),'shR':(-62,6,10),'elR':-12,'shL':(-30,-16,0),'elL':-20}); sw(r,146); face(r,t,'hurt' if t<L('ra2')-.15 else 'down','ra2',seed=9)
        return dict(win=mixw(win((*p,1.05),1.45,.5,.47),win(headpos(r,-1.7),2.15,.5,.45),ss(t,.05,DUR)),shake=[(0,20)],bloom=.44,fx=[*ring_fire(p,t),('embers',70),('ribglow',Le('ra2')-.2,r.rib),('glow',Le('ra2')-.2,r.rib,'#9a62ff',.8),('dim',.2,.25)])
    return tick
def s_wake():
    a,b,c=road(); r=wield(cast(rook_ep(2)),'wood',1.75,rib=True); p=at(5.9,0.); r.put(*p,10); f=lamp('POINT',(p[0]+.5,p[1]-1.3,1.0),0,0,'#ff7a2a',.4); g=lamp('POINT',(p[0]-.6,p[1]-1.0,1.7),0,0,'#a06aff',.3)
    def tick(t):
        k=ss(t,.10,1.40); f.energy=80*flick(t)*(1-k); a.energy=200*flick(t)*(1-.7*k); g.energy=(30+140*k)*flick(t,2); up=ss(t,.45,1.38); r.pose(t,wind=.35+.55*k,sway=.2*math.sin(t*6),**{**KN(up),'T':(20*(1-up)-6*up,0,0),'N':(14*(1-up)-4*up,0,0),'shR':tr(t,[(0,(-62,6,10)),(.60,(-70,0,10)),(1.38,(-158,-14,0))]),'elR':-12,'shL':(-20,-20-16*up,0),'elL':-30}); sw(r,tr(t,[(0,146),(.65,130),(1.38,172)])); face(r,t,'down' if t<.8 else 'dark',seed=9); src=[q[1] for q in ring_fire(p,t)]
        return dict(win=mixw(win((*p,1.2),1.35,.5,.48),win((*p,1.62),1.18,.5,.50),ss(t,.1,1.5)),shake=[(1.40,30)],bloom=.5,fx=[*ring_fire(p,t,1-.85*k,1.55),('suck',.12,r.S,src,1.55),('blade',r.S,1.20,99,1,1.35),('aura',1.38,r,.7),('ribglow',0,r.rib),('shock',1.40,(*p,0),3.6),('split',1.40,14),('flash',1.40,.4),('embers',40)])
    return tick
def s_myturn():
    a,b,c=road(); r=wield(cast(rook_ep(2)),'wood',1.75,rib=True); p=at(5.6,0.); r.put(*p,6); g=lamp('POINT',(p[0]-.7,p[1]-1.0,2.0),0,0,'#a06aff',.3)
    def tick(t): G=L('ra3')-.10; g.energy=95*flick(t,2); r.pose(t,wind=.85,sway=.2*math.sin(t*6),T=(2,0,0),N=(tr(t,[(0,14),(G,2)]),0,0),shR=(-78,20,26),elR=-70,shL=(6,-20,0),elL=-20); sw(r,96,0,0); face(r,t,'dark' if t<G else 'glow','ra3',seed=9); r.want=('ra_dark_0' if t<G else f'ra_glow_{min(1,mouth_at(t,"ra3"))}'); return dict(win=mixw(win(headpos(r,-.25),2.5,.5,.45),win(headpos(r,-.12),3.3,.5,.45),ss(t,0,DUR)),shake=[(G,16)],bloom=.6,fx=[('blade',r.S,-1,99,1,1.2),('aura',-1,r,.8),('eyes',G,r),('split',G,12),('flash',G,.35),('embers',30)])
    return tick
def s_cuts():
    a,b,c,r,s,f=duel(); g=lamp('POINT',(*at(5.8,-.3),1.6),0,0,'#a06aff',.4); C1,C2,C3=BT,3*BT,6*BT; S0=at(7.6,1.12); RX=[(0,-.80),(C1,-.55),(C2,-.20),(C3-.5,-.20),(C3,.02),(DUR,.02)]; RD=[(0,5.6),(C1,5.7),(C2,6.0),(C3-.5,6.0),(C3,6.5),(DUR,6.5)]; db=debris(22,tex('old_planks_02',1.,(.34,.24,.18)),(.7,.14,.06),3)
    def tick(t):
        a.energy=240*flick(t)*(1 if t<C3 else .3); q=slashes(min(t,C3+.30),[C1,C2,C3],k=1.35); hp=.95*math.sin(min(1,max(0,(t-C3+.52)/.52))*math.pi) if t<C3 else 0; r.put(*at(tr(t,RD),tr(t,RX)),46); cr=ss(t,C3-.06,C3)*(1-ss(t,C3+1.1,C3+1.7)); air=1 if hp>.05 else 0
        if air: q.update(hiR=(-40,6,0),knR=80,hiL=(10,-6,0),knL=60)
        r.pose(t,wind=tr(t,[(0,.6),(C3-.4,.9),(C3,.98),(DUR,.6)]),sway=.2*math.sin(t*8),hop=hp/r.dim[8],**{**q,**(dict(plant=False,hipz=(r.dim[0]+r.dim[1])-.55*cr,hiL=(-52*cr-6,-6,0),knL=60*cr+8,hiR=(28*cr+4,5,0),knR=46*cr+4) if cr>0 else {})}); face(r,t,'glow',seed=9); r.want='ra_glow_0'; g.energy=60*flick(t,2)+260*sum(math.exp(-abs(t-h)*6) for h in(C1,C2,C3)); f.energy=0
        u=t-C3-.10
        if u<0: j=0 if t<C1+.35 else 1; h=[C1,C2][j]; s.put(*S0,-38); s.pose(t,wind=.5,**(throw(t-(h-.34),1 if j else -1) if t<C2+.3 else dict(shR=(-80,30,0),elR=-90,shL=(-80,-30,0),elL=-90,T=(-14,0,0),hiR=(16,4,0)))); face(s,t,'grit' if t<C1 else 'shock',seed=3)
        else: fly2(s,t,u*.85,S0,(1.0,1.6,2.8),-38,spin=230,far=1.1); face(s,t,'hurt',seed=3)
        db(max(0,t-C3-.22),(c[0],c[1],.9),(0,.3)); me=lambda h:(*at(tr(h,RD)-.25,tr(h,RX)+.30),1.35); sa_=(S0[0],S0[1]-.1,1.3); B_=[('ball',(*at(7.5,.85),1.45),me(h),h-.34,h,0,1.0) for h in(C1,C2)]
        a0=win((*at(6.4,.05),1.35),1.16,.5,.48); a1=win((*at(6.5,.05),1.5),1.04,.5,.48); a2=win((*at(6.5,.15),1.35),1.30,.5,.48); W_=mixw(a0,a1,ss(t,C2,C3-.3)) if t<C3 else mixw(a1,a2,ss(t,C3+.2,DUR))
        return dict(win=W_,shake=[(C1,26),(C2,28),(C3,58),(C3+.12,38),(C3+.28,22)],bloom=.46,fx=[*blaze(t,c,1 if t<C3+.2 else max(.05,1-(t-C3-.2)*2)),*B_,('blade',r.S,-1,99,1,1.35),('aura',-1,r,.7),('cut',C1,me(C1),(*at(6.6,.35),1.4),.75,1,0.),('cut',C2,me(C2),(*at(6.9,.55),1.4),.85,1,.4),('cut',C3,me(C3),(S0[0]+.3,S0[1]+1.0,1.5),1.5,1,.15),('cut',C3+.06,me(C3),(S0[0]+.6,S0[1]+1.6,1.7),1.1,1,-.35),('bolt',C3,(*at(6.6,.4),.1),.45,.05),('bolt',C3+.10,(S0[0],S0[1],.1),.40,.16),('cracks',C3,(*at(6.4,.2),.02),2.8),('shock',C3,(*at(6.4,.2),0),5.0),('burst',C3,(*at(6.5,.5),1.0),.6),('dust',C3+.6,(S0[0]+.6,S0[1]+1.,.1),2.2,16),('flash',C1,.35),('flash',C2,.4),('flash',C3,.55),('zoomb',C3,(*at(6.6,.5),1.2),.26),('split',C1,10),('split',C2,12),('split',C3,26),('eyes',-1,r),('lines',C3-.5,C3-.05,-20),('embers',50)])
    return tick
def s_ask():
    a,b,c=road(); r=wield(cast(rook_ep(2)),'wood',1.75,rib=True); s=cast(sable()); r.put(*at(5.9,-.52),40); s.put(*at(6.3,.80),-40); g=lamp('POINT',(*at(5.6,.1),1.3),0,0,'#a06aff',.3)
    def tick(t): a.energy=120*flick(t); g.energy=70*flick(t,2); r.pose(t,wind=.4,T=(4,0,-6),N=(12,0,0),shR=(-58,-2,28),elR=-4,shL=(8,-16,0),elL=-24); sw(r,138); face(r,t,'dark','ra4',seed=9); r.want=f'ra_dark_{mouth_at(t,"ra4")}'; s.pose(t,**{**SIT,'plant':False,'hipz':.5,'T':(-22,0,0),'N':(-6,0,10),'shR':(44,26,0),'elR':-10,'shL':(40,-30,0),'elL':-14}); face(s,t,'shock' if t<.9 else 'whisper',seed=3); return dict(win=mixw(win((*at(6.0,.05),1.25),1.30,.5,.48),win((*at(6.0,.0),1.35),1.48,.5,.47),ss(t,0,DUR)),bloom=.42,fx=[*blaze(t,c,.35),('blade',r.S,-1,99,1,.8),('embers',40),('motes',10)])
    return tick
def s_fear(z0=2.15,z1=2.35):
    a,b,c=road(); s=cast(sable()); p=at(5.9,0.); s.put(*p,-6); g=lamp('POINT',(p[0]-.8,p[1]-1.0,1.1),0,0,'#a06aff',.3)
    def tick(t):
        k=Lw('sa2','he'); q=Lw('sa2','awake')-.4; g.energy=30*flick(t); a.energy=110*flick(t); s.pose(t,**{**SIT,'plant':False,'hipz':.5,'T':(-10+8*ss(t,k,q),0,0),'N':(4,tr(t,[(0,0),(1.4,8),(2.6,-6)]),tr(t,[(0,-14),(1.2,16),(k,-10),(q,0)])),'shR':(30,22,0),'shL':(26,-24,0)}); face(s,t,'whisper' if t<k else 'sad' if t<q else 'shock','sa2',seed=3); return dict(win=mixw(win(headpos(s,-1.55),z0,.5,.45),win(headpos(s,-1.42),z1,.5,.44),ss(t,.2,DUR)),bloom=.36,fx=[*blaze(t,c,.3),('embers',30),('dim',k,.38)])
    return tick
def s_fear2(): return s_fear(2.35,3.2)
def s_darkman():
    """who paid her: a hood, and nothing she can remember inside it"""
    camset('meadow'); lights('meadow','night'); K=plain('#07070b',.95); p=at(6.3,0.); e=prop(E(None,(*p,0))); c=cyl(.62,1.75,(0,0,0),K,.40,parent=e); box('sh',(1.02,.62,.46),K,e,(0,0,1.72),bev=.20); box('hd',(.70,.70,.80),K,e,(0,-.02,2.22),(8,0,0),bev=.30); [box('ar',(.26,.30,.95),K,e,(sx*.52,-.02,1.35),(0,-7*sx,0),bev=.12) for sx in(-1,1)]
    [lamp('AREA',(p[0]+sx*1.5,p[1]+1.5,2.9),(p[0],p[1],1.8),150,c_,.8) for sx,c_ in((-1,'#7f9dff'),(1,'#a070ff'))]
    def tick(t):
        e.location=(p[0],p[1]-.45*ss(t,0,DUR),0); e.rotation_euler=(0,0,D(4*math.sin(t*1.2))); q=(p[0],p[1]-.45*ss(t,0,DUR)-.36,2.22); return dict(win=mixw(win((q[0],q[1],1.55),1.35,.5,.50),win((q[0],q[1],2.05),2.2,.5,.46),ss(t,0,DUR)),bloom=.3,fx=[('dim',-1,.55),('scrib',q,.30),('motes',16),('lines',DUR-.35,DUR,-20)] if t>.55 else [('dim',-1,.55),('motes',16)])
    return tick
def s_thief():
    """Tam pockets the last letter. Nobody sees it but the viewer."""
    a,b,c=road(); m=cast(tam()); p=at(5.9,.1); m.put(*p,-18); o=prop(box('lt',(.36,.012,.25),plain('#d9c48f',.9),None,(0,0,-9),bev=.004)); box('sl',(.07,.02,.07),plain('#6b33a8',.4),o,(0,-.012,0),bev=.02); r=cast(rook_ep(2)); r.put(*at(9.2,-1.2),150); k_=lamp('AREA',(p[0]+1.4,p[1]-1.8,2.2),(p[0],p[1],1.6),26,'#9fb4ff',.8)
    def tick(t):
        a.energy=120*flick(t); r.pose(t,wind=.3); face(r,t,'dark'); g=ss(t,.55,1.05); m.pose(t,wind=.25,T=(6*(1-g),0,8*(1-g)),N=(tr(t,[(0,26),(.55,24),(1.1,4)]),0,tr(t,[(0,-6),(1.05,-4),(1.35,8)])),shR=tr(t,[(0,(-72,2,12)),(.55,(-72,2,12)),(1.0,(-46,6,38))]),elR=tr(t,[(0,-70),(.55,-72),(1.0,-104)]),shL=(-8,-10,0),elL=-24); face(m,t,'line' if t<1.30 else 'focus' if t<1.5 else 'dark',seed=2); m.want='tm_line_0' if t<1.30 else 'tm_dark_0'; bpy.context.view_layer.update(); h=m.b['handR'].matrix_world.translation; o.location=(h.x+.02,h.y-.16,h.z+.16) if t<.98 else (0,0,-9); o.rotation_euler=(D(-20),D(4),D(-14))
        return dict(win=mixw(win(headpos(m,-.75),1.95,.5,.46),win(headpos(m,-.25),2.75,.5,.45),ss(t,.7,1.8)),bloom=.3,fx=[('embers',26),('motes',10),('dim',.8,.40)])
    return tick
if __name__=='__main__': W,S_,O,ab=sys.argv[1:5]; run(int(W),int(S_),O,[int(x) for x in ab.split(',')] if ',' in ab or '-' not in ab else range(*map(int,ab.split('-'))))
