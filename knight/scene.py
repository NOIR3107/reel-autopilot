"""Knight series, episode 1. python scene.py <width> <samples> <out folder> <a-b | a,b,c>  -> clean frames 0000.jpg (captions come later in join.py)
People are path-traced over a still background; close-ups are lens zooms into the same staging, so they stay sharp."""
import os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); TEX=os.environ.get('TEX','/home/claude/tex')
for f in('lib.py','cast.py','sets.py','fx.py'): exec(open(os.path.join(HERE,f)).read())
TL=json.load(open(HERE+'/tl.json')); FPS=TL['fps']; LN=TL['lines']; OFF=0.; DUR=1.; MOV=[]; WHO=[]
def tr(t,ks):
    """keys -> value on a monotone curve: speed carries through the in-between keys, no stop at each one, no overshoot"""
    if t<=ks[0][0]: return ks[0][1]
    i=next((i for i in range(1,len(ks)) if t<=ks[i][0]),None)
    if i is None: return ks[-1][1]
    P_=[ks[q] if 0<=q<len(ks) else None for q in(i-2,i-1,i,i+1)]; h=max(1e-6,P_[2][0]-P_[1][0]); u=(t-P_[1][0])/h; hs=[max(1e-6,b[0]-a[0]) if a and b else 0 for a,b in zip(P_,P_[1:])]
    def one(v):
        d=[(v[q+1]-v[q])/hs[q] if hs[q] else 0 for q in range(3)]; m=[0 if d[q]*d[q+1]<=0 else 2*d[q]*d[q+1]/(d[q]+d[q+1]) for q in(0,1)]
        return v[1]*(1+2*u)*(1-u)**2+v[2]*u*u*(3-2*u)+h*(m[0]*u*(1-u)**2-m[1]*u*u*(1-u))
    V=[p[1] if p else None for p in P_]
    return tuple(one([v[c] if v else 0 for v in V]) for c in range(len(V[1]))) if isinstance(V[1],tuple) else one([v if v is not None else 0 for v in V])
ss=lambda t,a,b: tr(t,[(a,0.),(b,1.)])
spring=lambda u,f=2.2,d=3.: 0. if u<0 else math.sin(u*f*2*math.pi)*math.exp(-u*d)
def L(k): return LN[k]['t']-OFF
def Le(k): return L(k)+LN[k]['sec']
def Lw(k,x,n=0): return [t for a,t in LN[k]['words'] if ''.join(c for c in a.lower() if c.isalnum())==x][n]-OFF
def mouth_at(t,*keys):
    for k in keys:
        i=int((t-L(k))*24); E_=LN[k]['env']
        if 0<=i<len(E_): return E_[i]
    return 0
def blinks(t,seed,mood):
    u=(t+OFF+seed*1.37)%(2.7+seed*.31); return 'blink' if u<.11 and mood not in('laugh','cheer','hurt','grit','cry','glow','focus','love','shock') else mood
def cast(*ps):
    for p in ps: WHO.append(p); MOV.extend(p.bones())
    return ps if len(ps)>1 else ps[0]
def face(p,t,mood,*keys,seed=1): m=blinks(t,seed,mood); p.want=f'{p.who}_{m}_{mouth_at(t,*keys)}'
def wield(p,kind='wood',L_=1.9,rib=False,hand='R'):
    S=E(p.b['hand'+hand]); (sword_wood(S,L_) if kind=='wood' else sword_steel(S,L_)); p.S=S; S.rotation_euler=(D(78),0,0); MOV.append(S); p.rib=ribbon_on(S) if rib else None; return p
def sw(p,a=78,y=0,z=0): p.S.rotation_euler=(D(a),D(y),D(z))
def prop(e): MOV.append(e); return e
def uv(P_):
    v=Vector(P_)-CP; d=v.dot(FWD); h=2*math.tan(D(FV)/2); return .5+v.dot(RT)/(d*h)*16/9, .5-v.dot(UP)/(d*h), d
def win(P_,z,sx=.5,sy=.46):
    u,v,_=uv(P_); return (u-(sx-.5)/z, v-(sy-.5)/z, z)
def mixw(a,b,k): z=a[2]*(b[2]/a[2])**k; return (a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,z)
def headpos(p,up=.0): lu,ll,lw,tor,au,al,aw,hd,s=p.dim; return (p.pos[0],p.pos[1],(lu+ll+tor[2]+hd[2]+up)*s)
REST=(-52,0,-22)
def slash(u,rest=REST,el0=-22,k=1.):
    """one overhead cut: u = seconds after the hit"""
    return dict(shR=tr(u,[(-.62,rest),(-.20,(-172,-18,0)),(-.11,(-168,-18,0)),(.0,(-66,0,14)),(.13,(-42,-8,38)),(.36,(-44,-8,34)),(.62,rest)]),elR=tr(u,[(-.62,el0),(-.18,-72),(.0,-6),(.3,-12),(.62,el0)]),
     shL=tr(u,[(-.62,(8,-14,0)),(-.18,(-58,-26,0)),(.02,(38,-34,0)),(.62,(8,-14,0))]),elL=tr(u,[(-.62,-26),(-.18,-60),(.02,-24),(.62,-26)]),T=tr(u,[(-.62,(2,0,0)),(-.18,(-9*k,0,24)),(.02,(18*k,0,-26)),(.3,(12*k,0,-20)),(.62,(2,0,0))]),
     hiR=tr(u,[(-.62,(4,3,0)),(-.1,(12,3,0)),(.03,(26,3,0)),(.4,(18,3,0)),(.62,(4,3,0))]),knR=tr(u,[(-.62,4),(.03,16),(.62,4)]),hiL=tr(u,[(-.62,(-6,-3,0)),(-.14,(-26,-3,0)),(.03,(-32,-3,0)),(.4,(-24,-3,0)),(.62,(-6,-3,0))]),knL=tr(u,[(-.62,8),(-.14,34),(.03,26),(.62,8)]))
def slashes(t,H,**k):
    """several cuts in a row: the end of one swing flows into the wind-up of the next"""
    i=max([0]+[j for j in range(1,len(H)) if t>H[j]-.52]); a=slash(t-H[i],**k)
    if i==0: return a
    w=ss(t,H[i]-.52,H[i]-.20); b=slash(t-H[i-1],**k); return {n:tuple(x+(y-x)*w for x,y in zip(b[n],a[n])) if isinstance(a[n],tuple) else b[n]+(a[n]-b[n])*w for n in a}
def near(t,H): return t-min(H,key=lambda h:abs(t-h-.05))
SIT=dict(hiR=(-84,12,0),hiL=(-80,-14,0),knR=16,knL=30)
def meadow(mood='day',t_=((5.05,-1.3,1.3),)): camset('meadow'); lights('meadow',mood); [tufts(d,a,b_,1.0) for d,a,b_ in t_]
def dmy(d,x,wear=0): m=dummy(wear); px,py=at(d,x); m['root'].location=(px,py,0); MOV.extend([m['spin'],m['top'],m['head']]); m['at']=(px,py); return m
# ------------------------------------------------------------------ arena
def s_clash():
    camset('arena'); lights('arena'); r=wield(cast(rook('knight')),'steel',2.4); f=wield(cast(P('ra','man',SKIN['a'],'foe')),'steel',2.5); fly=prop(E()); sword_steel(fly,2.5); fly.scale=(.42,)*3; HIT=.92; LAND=1.72
    def tick(t):
        k=min(1,t/HIT); ph=t*15; g=walk(ph,40,10); xr=tr(t,[(0,-1.25),(HIT,-.42),(1.35,.02),(DUR,.10)]); r.put(*at(6.4,xr),58); 
        if t<HIT-.32: q={**g,'shR':(-92,0,-60),'elR':-40,'T':(16,0,10)}; ho=.06*abs(math.sin(ph))
        else: q=slash(t-HIT,rest=(-70,0,30),el0=-10,k=1.3); ho=0
        if t>1.5: q.update(shR=tr(t,[(1.5,(-44,-8,34)),(2.3,(12,14,0)),(DUR,(12,14,0))]),elR=tr(t,[(1.5,-14),(2.3,-16)]),T=(4+2*math.sin(t*6),0,tr(t,[(1.5,-20),(2.3,0)])),N=(-4,0,tr(t,[(1.6,0),(2.3,-34)])),shL=(10,-14,0),hiR=(10,6,0),hiL=(-12,-6,0),knR=10,knL=14)
        r.pose(t,hop=ho,wind=.75-.45*ss(t,HIT,1.8),sway=-.5*(1-ss(t,HIT,1.6)),**q); sw(r,tr(t,[(1.5,78),(2.3,142)])); face(r,t,'grit' if t<1.75 else 'focus')
        xf=tr(t,[(0,1.35),(HIT,.40)]); f.b['root'].scale=(.45,)*3
        if t<HIT: f.put(*at(6.4,xf),-58); f.pose(t,hop=.06*abs(math.sin(ph+1)),wind=.7,**{**walk(ph+1,40,10),'shR':tr(t,[(0,(-150,-16,0)),(HIT-.1,(-160,-10,0)),(HIT,(-120,0,20))]),'elR':-40,'T':(18,0,0)}); sw(f,78)
        else:
            u=t-HIT; w=min(1,u/(LAND-HIT)); x=.40+.62*w+.18*ss(t,LAND,LAND+.5); z=1.15*4*w*(1-w)*.75; rot=-88*ss(t,HIT,LAND-.1); f.put(*at(6.4+1.3*w,x),-58); a=f.rz; f.pose(t,plant=False,hipz=2.05-1.55*w,hop=z/.45,root=(rot,0,a),wind=.6*(1-w),shR=(-120-40*w,-40,0),shL=(-120-50*w,50,0),elR=-20,elL=-30,hiR=(-30+20*w,10,0),hiL=(-60+40*w,-10,0),knR=30,knL=50); f.S.scale=(.001,)*3
        if t<HIT: fly.location=(0,0,-5)
        else: u=t-HIT; T2=1.35; w=min(1,u/T2); px,py=at(6.4+.9*w,.42-1.35*w); fly.location=(px,py,1.6+5.6*u-4.9*u*u*1.0 if w<1 else .74); fly.location.z=max(.74,1.5+5.2*w-5.96*w*w); fly.rotation_euler=(0,D(-(200+360*2.0)*w+(200+720) -180+8+6*spring(u-T2,5,5)),0)
        c=at(6.4,.05); a=mixw(win((c[0],c[1],1.25),1.12+.10*ss(t,0,HIT)+.08*ss(t,HIT-.02,HIT+.1),.5,.47),win((*at(6.4,.55),1.25),1.12,.5,.47),ss(t,HIT+.05,HIT+.45)); b=win(headpos(r,-.6),1.75,.45,.44); 
        return dict(win=mixw(a,b,ss(t,1.5,2.4)),shake=[(HIT,26),(LAND,20),(HIT+1.35,8)],fx=[('burst',HIT,(*at(6.3,.12),1.55),1.1),('dust',HIT-.05,(*at(6.2,0),.1),1.0,7),('dust',LAND,(*at(7.5,1.05),.1),1.6,12),('dust',HIT+1.35,(*at(7.3,-.93),.05),.5,5)]+[('dust',.12+.21*i,(*at(6.35,s*(1.7-.34*i)),.05),.55,4) for i in range(4) for s in(-1,1)]+[('confetti',1.9,40)],crowd=8)
    return tick
def s_look1():
    camset('arena'); lights('arena'); r=wield(cast(rook('knight')),'steel',2.4); r.put(*at(6.4,.10),34)
    def tick(t):
        r.pose(t,wind=.35,T=(4+3*math.sin(t*7),0,0),N=(tr(t,[(0,2),(.7,-14)]),0,tr(t,[(0,-30),(.7,-2)])),shR=(12,14,0),elR=-16,shL=(10,-14,0),hiR=(8,5,0),hiL=(-10,-6,0),knL=12); sw(r,142); face(r,t,'focus' if t<.35 else 'love'); return dict(win=win(headpos(r,-.15),3.0+.25*t,.47,.40),fx=[('confetti',-2,46)],crowd=8)
    return tick
def s_box():
    camset('box'); lights('box'); rail(); a=cast(wren('adult')); a.put(0,.05,0); kg=cast(king()); kg.put(.86,1.05,-14)
    def tick(t):
        c=ss(t,1.0,1.7); a.pose(t,wind=.2,sway=.15*math.sin(t*1.3),T=(tr(t,[(0,0),(.9,7),(DUR,9)]),0,0),N=(-4,tr(t,[(0,0),(1.6,7)]),0),shR=tr(t,[(0,(-46,-6,20)),(1.5,(-46,-6,20)),(2.0,(-150,-22,0)),(DUR,(-150,-22,0))]),elR=tr(t,[(0,-84),(1.5,-84),(2.0,-30+0)]) if t<2.0 else -30+16*math.sin((t-2)*11),shL=(-46,6,-20),elL=-84); face(a,t,'awe' if t<1.6 else 'soft'); kg.pose(t,shR=(-26,8,0),shL=(-26,-8,0),elR=-70,elL=-70,N=(4,0,0)); face(kg,t,'stern',seed=3)
        return dict(win=mixw(win((0,.05,1.80),1.30,.5,.45),win(headpos(a,-.3),1.95,.55,.44),ss(t,.1,DUR)),fx=[('petals',26,'#f7c6d0')],bloom=.5)
    return tick
# ------------------------------------------------------------------ childhood
KD=5.3
def kid_pair(rx,rrz,wx=None,wrz=0,sword=True):
    r=cast(rook('kid')); r.put(*at(KD,rx),rrz); sword and wield(r,'wood',1.30); 
    if wx is None: return r,None
    w=cast(wren('kid')); w.put(*at(KD+.05,wx),wrz); return r,w
def s_meet0():
    meadow('morning',((4.92,-1.4,1.3),)); r,_=kid_pair(-.62,48); d=dmy(5.45,.22,0); H=[.62,1.55,Lw('n2','losing')+.12]; B=Lw('n2','bag')-.05
    def tick(t):
        q=slashes(t,H); sp=-14*spring(t-H[0],2,3)-26*spring(t-H[1],1.7,2.4); 
        if t>H[2]: sp=-tr(t,[(H[2],0.),(B,176.),(B+.10,196.),(B+1.4,420.)])
        d['spin'].rotation_euler=(0,0,D(sp)); d['head'].rotation_euler=(D(9*spring(t-H[0],3,3)),D(8*spring(t-H[1],3,3)+14*spring(t-B,3,2)),0); st=ss(t,B,B+.16)
        if t>B: q=dict(shR=tr(t,[(B,(-44,-8,34)),(B+.3,(-20,40,0)),(DUR,(6,12,0))]),elR=-20,shL=tr(t,[(B,(38,-34,0)),(B+.25,(-60,-60,0)),(DUR,(-10,-16,0))]),elL=-40,T=(tr(t,[(B,(12)),(B+.14,34),(B+.6,12),(DUR,8)]),10*math.sin((t-B)*6)*st,0),N=(tr(t,[(B,0),(B+.1,30),(B+.5,4)]),14*math.sin((t-B)*7+1)*st,0),hiR=(-18,6,0),hiL=(14,-6,0),knR=16,knL=10)
        r.put(*at(KD,-.62+.10*tr(t,[(B,0.),(B+.2,1.),(B+.9,.4)])),48); r.pose(t,wind=.45,hop=.12*max(0,math.sin(min(1,max(0,(t-B)/.22))*math.pi)),**q); face(r,t,'focus' if t<H[2]-.6 else 'grit' if t<B else 'hurt',seed=2)
        c=at(KD,-.18); a=win((c[0],c[1],.95),1.18,.5,.50); b=win((c[0],c[1],.98),1.62,.5,.50); return dict(win=mixw(a,b,ss(t,.2,2.6)),shake=[(H[0],5),(H[1],8),(H[2],12),(B,20)],fx=[('straw',H[0],(*at(5.2,-.05),1.0),7),('straw',H[1],(*at(5.2,-.05),1.0),12),('straw',H[2],(*at(5.2,-.05),1.0),18),('stars',B,r,1.6),('petals',16,'#ffffff')])
    return tick
def s_peek():
    meadow('morning',()); w=cast(wren('kid')); w.put(*at(4.6,.10),-20); e=bale((*at(4.05,.15),0),6,.95); 
    def tick(t): w.pose(t,wind=.2,hop=tr(t,[(0,-1.5),(.24,.12),(.36,0)]),T=(10,0,0),N=(-4,tr(t,[(0,0),(.5,11),(DUR,13)]),0),shR=(-62,-4,14),elR=-54,shL=(-62,4,-14),elL=-54); face(w,t,'talkL','kw0',seed=2); return dict(win=win(headpos(w,-.35),2.25+.12*t,.5,.44),fx=[('petals',14,'#ffffff'),('straw',.06,(*at(4.0,.1),.65),16)])
    return tick
def s_battle():
    meadow('morning',((4.92,-1.5,1.5),(4.42,-1.6,.2))); r,w=kid_pair(-.78,40,.98,-52); d=dmy(5.65,.12,0); k1=L('kw1'); H=Le('kw1')+.42; B=H+.30; A=L('kr1')
    def tick(t):
        up=ss(t,0,.22)*(1-ss(t,k1+.35,k1+.7)); sp=-tr(t,[(H,0.),(B,178.),(B+.1,200.),(B+2.2,760.)]); d['spin'].rotation_euler=(0,0,D(sp)); d['head'].rotation_euler=(0,D(12*spring(t-H,3,2)),0)
        if t<H-.6: q=dict(shR=tuple(a+(b-a)*up for a,b in zip(REST,(-162,-14,0))),elR=-20,shL=(-8,-22,0) if up<.5 else (-30,-40,0),elL=-90*up-10,T=(-6*up,0,0),N=(-6*up,0,tr(t,[(k1,10),(k1+.3,26),(H-.7,0)]))); hop=.10*abs(math.sin(t*9))*ss(t,.1,.2)*(1-ss(t,.75,.9))
        else: q=slash(t-H,k=1.4); hop=0
        fa=ss(t,B,B+.42)
        if t>B: u=min(1,(t-B)/.42); hop=.55*math.sin(u*math.pi)+.10*max(0,math.sin(min(1,max(0,(t-B-.42)/.2))*math.pi)); q=dict(plant=False,hipz=1.34-.98*fa,T=(tr(t,[(B,-6),(B+.25,-34),(B+.6,-16),(DUR,-18)]),0,0),N=(tr(t,[(B,20),(B+.5,-8),(A,4)]),12*math.sin((t-B)*5)*(1-ss(t,B+.6,B+2)),tr(t,[(A-.2,0),(A+.1,26)])),shR=tr(t,[(B,(-120,-40,0)),(B+.5,(36,26,0))]),elR=-10,shL=tr(t,[(B,(-120,50,0)),(B+.5,(34,-26,0)),(A+.9,(34,-26,0)),(A+1.2,(-150,-20,0))]),elL=tr(t,[(A+.9,-8),(A+1.2,-110)]),hiR=(-84*fa,12,0),hiL=(-80*fa,-14,0),knR=16+30*(1-fa),knL=30)
        rz=tr(t,[(0,40),(k1,40),(H-.7,40),(H-.35,64)]) if t<B else tr(t,[(B,64),(B+.4,36)]); r.put(*at(KD-.18*fa,-.78-.10*fa),rz); r.pose(t,wind=.4,hop=hop,**q); face(r,t,'see' if t<.02 else 'talk' if t<k1 else 'proud' if t<H-.5 else 'grit' if t<B else 'hurt' if t<A-.1 else 'shy','kr0','kr1',seed=2)
        gig=ss(t,B+.25,B+.5); w.pose(t,wind=.2,hop=.03*gig*math.sin(t*22),T=(4+8*gig,0,0),N=(0,tr(t,[(k1-.2,0),(k1+.2,10),(H,4)]),0),shR=tr(t,[(k1,(8,8,0)),(k1+.2,(-40,16,0)),(H-.2,(-40,16,0)),(B+.1,(-70,20,0)),(B+.6,(-66,-20,10))]),elR=tr(t,[(k1,-12),(k1+.2,-80),(B+.6,-112)]),shL=(8,-10,0),elL=-30); face(w,t,'smile' if t<k1 else 'talkL' if t<H-.3 else 'shock' if t<B+.45 else 'laugh','kw1',seed=4)
        c=at(KD,.08); full=win((*at(KD,.02),1.0),1.10,.5,.52); hero=win(headpos(r,-.2),2.1,.45,.44); wr_=win(headpos(w,-.3),2.3,.52,.44); end=win((*at(KD,-.55),.62),2.05,.46,.50)
        W_=hero if t<k1-.10 else wr_ if t<Le('kw1')+.06 else full if t<A-.12 else end; t0=max([0]+[x for x in(k1-.10,Le('kw1')+.06,A-.12) if x<=t]); return dict(win=(W_[0],W_[1],W_[2]*(1+.03*(t-t0))),shake=[(H,12),(B,24),(B+.42,16)],fx=[('straw',H,(*at(5.4,-.12),1.0),22),('stars',B,r,2.6),('dust',B+.42,(*at(5.0,-.85),.05),.7,6),('petals',16,'#ffffff')])
    return tick
def s_laugh():
    meadow('morning',()); r,w=kid_pair(-.9,40,.98,-46)
    def tick(t): r.pose(t); w.pose(t,wind=.25,hop=.04*math.sin(t*24),T=(tr(t,[(0,8),(.5,-8),(1.1,6)]),0,0),N=(tr(t,[(0,0),(.5,-14),(1.1,4)]),6*math.sin(t*6),0),shR=(-58,-16,16),elR=-108,shL=(-40,8,-20),elL=-96); face(w,t,'laugh'); w.want='wk_laugh_%d'%(2 if (t*7)%1<.6 else 1); face(r,t,'shy'); return dict(win=win(headpos(w,-.3),2.55+.2*t,.5,.44),fx=[('petals',22,'#f7c6d0'),('sun',)],bloom=.5)
    return tick
def s_stare():
    meadow('morning',()); r,_=kid_pair(-.55,30)
    def tick(t): r.pose(t,plant=False,hipz=.36,wind=.2,T=(-16,0,0),N=(6,tr(t,[(0,0),(DUR,-9)]),10),shR=(36,26,0),shL=(34,-26,0),**SIT); face(r,t,'love',seed=5); return dict(win=win(headpos(r,-1.55),2.7+.35*t,.5,.45),fx=[('petals',34,'#f7c6d0'),('sun',),('hearts',.5,r)],bloom=.55)
    return tick
def s_vow():
    meadow('morning',((4.92,-1.5,1.5),)); r,w=kid_pair(-.52,56,.55,-50); d=dmy(6.3,1.28,1); d['spin'].rotation_euler=(0,0,D(20)); a=L('kr2'); m=Lw('kr2','marry'); b=L('kw2'); c=L('kr3')
    def tick(t):
        j=ss(t,.02,.34); r.put(*at(KD,-.52),tr(t,[(c-.1,56),(c+.35,44)])); q=dict(shR=tr(t,[(0,(20,20,0)),(.4,(-44,0,-46)),(a+.35,(-44,0,-46)),(a+.6,(-164,-16,0)),(m-.25,(-164,-16,0)),(m,(-86,0,16)),(b,(-50,0,-40)),(c+.15,(-46,0,-46)),(c+.5,(-72,0,-34))]),elR=tr(t,[(a+.35,-30),(a+.6,-10),(m,-8),(c+.5,-6)]),shL=tr(t,[(a,(6,-10,0)),(a+.4,(-30,-36,0)),(m-.2,(-30,-36,0)),(m,(-64,-10,-16)),(b,(8,-12,0))]),elL=tr(t,[(a,-10),(a+.4,-96),(m,-100),(b,-20)]),T=(tr(t,[(a,0),(a+.6,-8),(m,8),(b,0),(c,4)]),0,0),N=(-4,tr(t,[(b,0),(b+.4,-6)]),tr(t,[(c-.1,0),(c+.4,-6)])))
        lo=dict(SIT,plant=False,hipz=.36+.98*j) if j<.98 else dict(hiR=(6,4,0),hiL=(-10,-4,0),knL=12)
        if j<.98: lo.update({k_:(tuple(v*(1-j) for v in lo[k_]) if isinstance(lo[k_],tuple) else lo[k_]*(1-j)) for k_ in('hiR','hiL','knR','knL')})
        r.pose(t,wind=.4,hop=.22*max(0,math.sin(min(1,t/.36)*math.pi))+.10*abs(math.sin((t-a)*8))*ss(t,m-.1,m)*(1-ss(t,m+.8,m+1)),**{**lo,**q}); face(r,t,'talk' if t<b else 'shy' if t<c else 'focus','kr2','kr3',seed=2)
        w.pose(t,wind=.2,hop=.03*math.sin(t*20)*ss(t,b-.1,b)*(1-ss(t,c-.2,c)),T=(5,0,tr(t,[(b-.2,0),(b+.2,18),(c,0)])),N=(0,tr(t,[(a,0),(m,8),(b,-6)]),tr(t,[(b-.2,0),(b+.15,40),(b+.9,40),(c,0)])),shR=tr(t,[(m,(8,8,0)),(m+.2,(-52,-10,14)),(b-.1,(-52,-10,14)),(b+.2,(10,8,0))]),elR=tr(t,[(m,-14),(m+.2,-100),(b+.2,-14)]),shL=tr(t,[(b-.15,(8,-10,0)),(b+.15,(-86,0,62)),(c-.2,(-86,0,62)),(c,(8,-10,0))]),elL=tr(t,[(b-.15,-20),(b+.15,-4),(c,-20)])); face(w,t,'smile' if t<m else 'shock' if t<m+.6 else 'love' if t<b-.1 else 'tease' if t<c else 'soft','kw2',seed=4); d['head'].rotation_euler=(0,D(4*math.sin(t*2)),0)
        p=at(KD,0.02); two=win((p[0],p[1],.98),1.62,.5,.49); A_=win(headpos(r,-.2),2.35,.46,.44); B_=win(headpos(w,-.25),2.35,.52,.44); w0=two if t<a+.05 else mixw(A_,two,0) if t<m-.05 else two if t<b-.12 else B_ if t<c-.14 else A_; t0=max([0]+[x for x in(a+.05,m-.05,b-.12,c-.14) if x<=t]); return dict(win=(w0[0],w0[1],w0[2]*(1+.045*(t-t0))),fx=[('petals',18,'#ffffff')])
    return tick
def s_ribbon():
    meadow('morning',((4.92,-1.5,1.5),)); r,w=kid_pair(-.42,46,.42,-46); rb=ribbon_on(r.S); G=L('kw3')+.95; hb=prop(E()); hb.scale=(.40,)*3; bow(hb,None,cloth('#6a3fb5',90),(0,0,0),1.2); w.bow.scale=(.001,)*3; MOV.append(rb)
    def tick(t):
        r.pose(t,wind=.3,T=(4,0,0),N=(8,0,0),shR=(-62,0,22),elR=-12,shL=(-52,0,-10),elL=-30,hiR=(4,3,0),hiL=(-4,-3,0)); sw(r,78+14,0,34); face(r,t,'see' if t<G else 'love',seed=2); k=ss(t,.0,.55); g=ss(t,.62,G)
        w.pose(t,wind=.2,T=(3+7*g,0,0),N=(6*g,tr(t,[(0,-10),(.6,0)]),0),shR=(-66-6*g,0,20),elR=-26,shL=tr(t,[(0,(-168,14,0)),(.35,(-168,14,0)),(.75,(-66,0,-22)),(DUR,(-72,0,-22))]),elL=tr(t,[(0,-62),(.35,-50),(.75,-26)])); face(w,t,'soft','kw3',seed=4); bpy.context.view_layer.update(); ha=w.b['handL'].matrix_world.translation; hb.location=ha+Vector((0,-.06,.05)); hb.scale=((.40,)*3 if t<G else (.001,)*3); rb.scale=((1.25,)*3 if t>=G else (.001,)*3); 
        p=at(KD,.02); return dict(win=mixw(win((p[0],p[1],1.05),2.05,.5,.47),win((p[0],p[1],.95),2.95,.5,.48),ss(t,.3,DUR)),fx=[('petals',22,'#f7c6d0'),('sun',),('glow',G,rb,'#9a62ff',1.1)],bloom=.5)
    return tick
# ------------------------------------------------------------------ growing up
def train(age,mood,H,wear,ws=None,extra=None,amb=(),kind='wood',rx=-.72,zoom=(1.16,1.28),dd=5.45):
    meadow(mood,((4.92,-1.5,1.5),)+(((4.40,.5,1.5),) if ws else ())); r=cast(rook(age)); wield(r,kind,1.3 if age=='kid' else 1.7,rib=True); d=dmy(dd,.22,wear); w=None
    if ws: w=cast(wren(age)); b=bale((*at(4.98,1.02),0),-24,.80)
    def tick(t):
        u=near(t,H); sp=sum(-(18+10*wear)*spring(t-h,2,3) for h in H); d['spin'].rotation_euler=(0,0,D(sp)); d['head'].rotation_euler=(0,D(sum(9*spring(t-h,3,3) for h in H)),0); r.put(*at(KD,rx),48); r.pose(t,wind=.5,**slashes(t,H,k=1.1)); face(r,t,'grit' if -.3<u<.2 else 'focus',seed=2)
        if w: w.put(*at(4.86,1.00),-50); w.pose(t,plant=False,hipz=.48/w.dim[8]+.12,wind=.2,hiR=(-78,6,0),hiL=(-78,-6,0),knR=70,knL=74,T=(8,0,0),N=(4,8*math.sin(t*1.5),0),shR=(-42,-8,16),elR=-86,shL=(-42,8,-16),elL=-86); face(w,t,'soft',seed=4)
        c=at(KD,-.14 if not w else .06); return dict(win=win((c[0],c[1],.98 if age=='kid' else 1.12),zoom[0]+(zoom[1]-zoom[0])*t/DUR,.5,.49),shake=[(h,7) for h in H],fx=[('straw',h,(*at(5.2,-.05),1.05),14) for h in H]+list(amb))
    return tick
def s_grow1(): return train('kid','morning',[.42,1.12,1.82,2.5],1,amb=[('petals',14,'#ffffff')])
def s_grow2(): return train('teen','snow',[.38,1.02],2,amb=[('snow',150)],rx=-.80)
def s_grow3(): return train('teen','sunset',[.55,1.45,2.3],2,ws=1,amb=[('leaves',26),('sun',)],rx=-.84,zoom=(1.0,1.07))
def s_grow4():
    meadow('day',()); w=cast(wren('adult')); w.put(*at(5.6,.0),-24)
    def tick(t): w.pose(t,wind=.4,sway=.25*math.sin(t*2),N=(0,tr(t,[(0,10),(DUR,-4)]),tr(t,[(0,-26),(.7,6)])),shR=(-30,-6,18),elR=-80,shL=(-30,6,-18),elL=-80); face(w,t,'soft'); return dict(win=win(headpos(w,-.35),2.35+.2*t,.5,.43),fx=[('petals',30,'#f7c6d0')],bloom=.22)
    return tick
def s_grow5():
    meadow('day',()); r=wield(cast(rook('ranger')),'wood',1.7,rib=True); r.put(*at(5.6,.0),24)
    def tick(t): r.pose(t,wind=.55,N=(0,0,tr(t,[(0,30),(.6,-4)])),shR=(-142,-24,0),elR=-108,shL=(6,-16,0),elL=-16,T=(-2,0,0)); sw(r,130,0,0); face(r,t,'smileR',seed=2); return dict(win=win(headpos(r,-.35),2.3+.2*t,.5,.43),fx=[('petals',18,'#ffffff')],bloom=.4)
    return tick
def s_grow6():
    meadow('day',((4.92,-1.5,1.5),)); r=wield(cast(rook('ranger')),'wood',1.7,rib=True); d=dmy(5.5,.36,3); H=Lw('n6','didnt')-.02 if any(a.lower().startswith("didn") for a,_ in LN['n6']['words']) else Lw('n6','make')-.2; F=H+.62; top0=d['top'].location.copy()
    def tick(t):
        u=t-H; q=slash(u,k=1.3) if t<H+.45 else dict(shR=tr(t,[(H+.45,(-44,-8,34)),(H+1.0,(-30,14,-10))]),elR=-14,shL=(8,-14,0),T=(tr(t,[(H+.45,12),(H+1.0,0)]),0,tr(t,[(H+.45,-20),(H+1.,0)])),N=(tr(t,[(F,0),(F+.3,10)]),0,tr(t,[(F+.5,0),(F+.8,-30)])),hiR=(8,4,0),hiL=(-8,-4,0),knL=10); r.put(*at(KD,-.74),48); r.pose(t,wind=.5-.3*ss(t,H,F),**q); face(r,t,'focus' if t<H-.4 else 'grit' if t<H+.3 else 'see' if t<F+.55 else 'shy',seed=2) ; r.want=r.want if 'see' not in r.want and 'shy' not in r.want else r.want.replace('see','shy')
        s=max(0,t-H-.10); k=min(1,s/.52); d['top'].location=(top0[0]+1.5*k*k*.8,top0[1]-.35*k,top0[2]-2.05*k*k+.10*max(0,math.sin(min(1,max(0,(s-.52)/.2))*math.pi))); d['top'].rotation_euler=(D(-20*k),D(96*k*k),0); d['spin'].rotation_euler=(0,0,D(-8*spring(t-H,2,3)))
        c=at(KD,-.05); a=win((c[0],c[1],1.15),1.14,.5,.48); b=win((c[0],c[1],1.1),1.24,.5,.48); return dict(win=mixw(a,b,ss(t,0,H)),shake=[(H,18),(H+.62,16)],fx=[('slash',H,(*at(5.1,.30),1.15),1.0),('straw',H,(*at(5.2,.36),1.1),46),('dust',F,(*at(5.0,1.0),.05),1.0,9),('petals',14,'#ffffff')])
    return tick
# ------------------------------------------------------------------ castle
def hall(rk=True):
    camset('throne'); lights('throne'); r=cast(rook('knight')); r.put(*at(6.9,-.62),54); k=wield(cast(king()),'steel',2.6); k.put(*at(7.0,.60),-44); w=cast(wren('adult')); w.put(*at(8.4,1.28),-24); return r,k,w
def kneel(up=0.): return dict(plant=False,hipz=1.22+.83*up,hiR=(20*(1-up),4,0),knR=88*(1-up),hiL=(-80*(1-up),-5,0),knL=86*(1-up))
def s_knight1():
    r,k,w=hall(); a=L('king0'); u0=a+.05
    def tick(t):
        up=0; r.pose(t,wind=.12,T=(10-6*up,0,0),N=(tr(t,[(a,22),(a+.6,22),(a+1.2,-6)]),0,0),shR=(-34,6,0),elR=-50,shL=(-46,-4,-16),elL=-72,**kneel(up)); face(r,t,'down' if t<a+.9 else 'proud',seed=2)
        k.pose(t,wind=.08,shR=tr(t,[(0,(-84,0,6)),(a-.05,(-84,0,6)),(a+.35,(-104,0,14)),(a+.75,(-84,0,-8)),(a+1.3,(-84,0,-8)),(a+1.9,(-34,8,0))]),elR=-6,shL=tr(t,[(a+1.2,(-10,-10,0)),(a+1.7,(-70,0,40)),(DUR,(-74,0,44))]),elL=-24,N=(tr(t,[(0,10),(a+1.2,10),(a+1.8,-6)]),0,0)); sw(k,84,0,0); face(k,t,'grand','king0',seed=3); w.pose(t,wind=.1,shR=(-46,-6,20),shL=(-46,6,-20),elR=-84,elL=-84,hop=.02*math.sin(t*9)); face(w,t,'awe' if t<a+1.4 else 'soft',seed=4)
        c=at(7,0); return dict(win=mixw(win((c[0],c[1],1.45),1.06,.5,.47),win((c[0]+.05,c[1],1.50),1.42,.5,.46),ss(t,.1,DUR)),fx=[('motes',46),('ray',)]+([('confetti',a+2.0,40)] if t>a+2 else []),bloom=.6)
    return tick
def s_oath():
    r,k,w=hall(); k.put(*at(7.0,1.3),-66)
    def tick(t): r.pose(t,wind=.1,T=(6,0,0),N=(-12,0,-26),shR=(-34,6,0),elR=-50,shL=(-60,0,-30),elL=-96,**kneel()); face(r,t,'proud','ra0',seed=2); k.pose(t); w.pose(t); face(k,t,'stern'); face(w,t,'soft'); return dict(win=win(headpos(r,-.80),2.9+.2*t,.46,.44),fx=[('motes',40),('ray',)],bloom=.6)
    return tick
def s_ring():
    camset('throne'); lights('throne'); k=cast(king()); k.put(*at(6.6,.1),4)
    def tick(t): k.pose(t,wind=.05,shR=(-16+1.5*math.sin(t*2),-13,0),elR=-7,handR=(0,0,tr(t,[(0,10),(.7,-6)])),shL=(-10,10,0),elL=-10,T=(2,0,0)); face(k,t,'stern'); bpy.context.view_layer.update(); h=k.b['handR'].matrix_world.translation; return dict(win=mixw(win((h.x+.12,h.y,h.z+.42),2.6,.5,.47),win((h.x,h.y-.15,h.z),6.8,.5,.47),ss(t,0,DUR*.55)),fx=[('glint',.95,k,.8),('motes',20)],bloom=.4)
    return tick
def s_night1():
    meadow('night',((4.75,-1.6,1.6),)); r=cast(rook('ranger')); w=cast(wren('adult')); bq=prop(E(r.b['handL'])); posy(bq); A=L('n7')
    def tick(t):
        x=tr(t,[(0,-1.30),(DUR-.7,-.66),(DUR,-.62)]); mv=1-ss(t,DUR-.8,DUR-.4); g=walk(t*7.6,24*mv,10); r.put(*at(5.2,x),66); r.pose(t,wind=.22,hop=.03*abs(math.sin(t*7.6))*mv,**{**g,'shL':(44,8,30),'elL':-62,'N':(2,0,0)}); face(r,t,'love',seed=2); w.put(*at(5.35,.78),tr(t,[(0,22),(1.6,22),(2.4,-44)])); w.pose(t,wind=.25,sway=.1*math.sin(t*1.4),shR=(-34,-6,18),elR=-80,shL=(-34,6,-18),elL=-80,N=(tr(t,[(0,-14),(1.6,-14),(2.4,8)]),0,0)); face(w,t,'soft' if t<1.7 else 'sadL',seed=4); c=at(5.2,.05); return dict(win=mixw(win((c[0],c[1],1.5),1.05,.5,.56),win((c[0],c[1],1.25),1.09,.5,.52),ss(t,.2,DUR)),fx=[('flies',34)],bloom=.5)
    return tick
def posy(e):
    R=np.random.default_rng(3)
    for i in range(11): a=R.uniform(0,6.28); r=R.uniform(.05,.24); box('st',(.025,.025,.5),plain('#48702e'),e,(r*.4*math.cos(a),r*.4*math.sin(a),-.15),(R.uniform(-9,9),R.uniform(-9,9),0),bev=.006); p=(r*math.cos(a),r*math.sin(a),.16+R.uniform(0,.12)); m=plain(['#ffffff','#b48cf2','#ffb3c4','#ffd34d'][i%4],.6); [box('pt',(.13,.05,.02),m,e,(p[0]+.05*math.cos(j*1.257),p[1]+.05*math.sin(j*1.257),p[2]),(0,-14,math.degrees(j*1.257)),bev=.008) for j in range(5)]; box('ct',(.05,.05,.04),plain('#e8b23a'),e,(p[0],p[1],p[2]+.02),bev=.015)
    e.rotation_euler=(D(80),0,0)
def lovers(rx=-.55,wx=.62): meadow('night',((4.75,-1.6,1.6),)); r=cast(rook('ranger')); w=cast(wren('adult')); r.put(*at(5.2,rx),62); w.put(*at(5.3,wx),-56); return r,w
def s_wacl():
    r,w=lovers(); bq=prop(E(r.b['handL'])); posy(bq); b=L('wa1'); war=Lw('wa1','war')
    def tick(t): r.pose(t,shL=(44,8,30),elL=-62,wind=.2); face(r,t,'smileR' if t<1.6 else 'sad',seed=2); w.pose(t,wind=.25,T=(5,0,0),N=(tr(t,[(0,12),(.5,0),(b-.2,10),(b+.3,-2)]),tr(t,[(0,0),(b,5)]),tr(t,[(b-.3,0),(b,14),(war-.2,0)])),shR=(-44,-8,18),elR=-92,shL=(-44,8,-18),elL=-92,hop=.012*math.sin(t*15)*ss(t,b,b+.3)); face(w,t,'sadL' if t<b-.1 else 'cry','wa0','wa1',seed=4); return dict(win=win(headpos(w,-.25),(2.45 if t<b-.12 else 3.15)+.06*t,.53,.43),fx=[('flies',22)],bloom=.45)
    return tick
def s_racl():
    r,w=lovers(); bq=prop(E()); posy(bq); bq.scale=(.42,)*3; F=.42; a=L('ra1')
    def tick(t):
        r.pose(t,wind=.2,N=(tr(t,[(0,-2),(.5,12),(a-.1,12),(a+.2,-4)]),0,0),shL=tr(t,[(0,(40,-10,24)),(F,(40,-10,24)),(F+.3,(12,-10,0))]),elL=tr(t,[(0,-50),(F+.3,-12)])); face(r,t,'sad' if t<a-.15 else 'smileR' if False else 'sad','ra1',seed=2); w.pose(t); face(w,t,'cry'); bpy.context.view_layer.update(); h=r.b['handL'].matrix_world.translation if t<F else None; s=max(0,t-F); z=max(.10,.86-4.9*s*s); p=at(5.05,-.30); bq.location=(p[0],p[1],z); bq.rotation_euler=(D(80+90*min(1,s*2.4)),D(40*min(1,s*2.4)),0)
        return dict(win=win((*at(5.1,-.36),.62),2.3,.5,.45) if t<.85 else win(headpos(r,-.25),2.75+.1*t,.47,.43),fx=[('flies',20),('petal1',F+.36,(*at(5.0,-.30),.15))],bloom=.4)
    return tick
def s_beg():
    r,w=lovers(-.50,.50); a=L('wa2'); b=L('ra2'); j=Lw('ra2','just') if any(x[0].lower().startswith('just') for x in LN['ra2']['words']) else b+1.4
    def tick(t):
        rc=ss(t,a+.5,a+1.0)*(1-ss(t,j-.3,j+.2)); r.put(*at(5.2,-.50-.10*ss(t,j,j+.8)),tr(t,[(0,62),(j-.3,62),(j+.5,4)])); r.pose(t,wind=.2,N=(tr(t,[(0,4),(b-.4,16),(b,2),(j,14),(DUR,20)]),0,tr(t,[(b-.6,0),(b-.2,-18),(b+.1,0)])),shL=tr(t,[(a+.5,(6,-8,0)),(a+1.0,(-46,-4,-8)),(j-.3,(-46,-4,-8)),(j+.2,(6,-8,0))]),elL=-14); face(r,t,'sad' if t<b-.3 else 'sad' if t<j else 'down','ra2',seed=2)
        w.pose(t,wind=.22,T=(tr(t,[(a,4),(a+.8,12),(j,12),(j+.6,4)]),0,0),N=(-4,tr(t,[(a,0),(a+1,8)]),0),shR=tr(t,[(a,(-34,-6,18)),(a+.6,(-66,0,10)),(j-.3,(-66,0,10)),(j+.5,(-24,-4,10))]),elR=tr(t,[(a,-80),(a+.6,-10),(j-.3,-10),(j+.5,-60)]),shL=(-40,8,-18),elL=-92,hop=.012*math.sin(t*15)); face(w,t,'cry' if t<j+.3 else 'cryd','wa2',seed=4)
        c=at(5.2,0); two=win((c[0],c[1],1.52),1.70,.5,.46); W_=two if t<b-.12 else win(headpos(r,-.25),2.75,.47,.43) if t<j+.55 else win((c[0],c[1],1.45),1.42,.5,.47); return dict(win=(W_[0],W_[1],W_[2]*(1+.012*t)),fx=[('flies',24),('dim',j+.3,.35)],bloom=.4)
    return tick
def s_gate1():
    camset('gate'); lights('gate'); r=cast(rook('knight')); r.put(*at(7.0,-.40),8)
    def tick(t): r.pose(t,wind=.10,sway=.1*math.sin(t*2),N=(tr(t,[(0,8),(2.2,18),(DUR,18)]),0,0),shR=(4,8,0),shL=(4,-8,0),elR=-8,elL=-8); face(r,t,'down' if t>1.8 else 'sad',seed=2); c=at(7.0,-.34); return dict(win=mixw(win((c[0],c[1],2.05),1.0,.5,.52),win((c[0],c[1],1.60),2.2,.5,.44),ss(t,.2,DUR)),fx=[('rain',260),('drops',7.0),('flick',)],bloom=.55)
    return tick
def medal(parent):
    g=gold(); [box('rb',(.05,.012,.42),cloth('#23417a',60),parent,(s*.085,0,-.20),(0,s*22,0),bev=.004) for s in(-1,1)]; o=cyl(.115,.03,(0,.015,-.50),g,parent=parent); o.rotation_euler=(D(90),0,0); o2=cyl(.095,.036,(0,.02,-.50),metal('#c2882a',.35),parent=parent); o2.rotation_euler=(D(90),0,0); stag(parent,g,(0,-.03,-.51),.30)
def s_medal():
    camset('gate'); lights('gate'); X,Y,Z=.62,.86,1.62; hk=E(None,(X,-.02,Z)); box('hk',(.05,.16,.05),metal('#2b2d33',.5),hk,(0,-.03,.02),bev=.01); m=prop(E(None,(X,-.10,Z))); medal(m); r=cast(rook('knight')); r.put(X-.30,-1.0,160); T0=.95
    def tick(t):
        k=ss(t,0,T0-.1); go=ss(t,T0+.25,T0+1.0); r.put(X-.30-.95*go,-1.0-.5*go,160-60*go); r.pose(t,wind=.1,shR=(-88*(1-go)+4*go,0,-8),elR=-10,N=(14,0,0)); face(r,t,'down'); m.location=(X-.02*(1-k),-.10-.24*(1-k),Z+.05*(1-k)); m.rotation_euler=(0,D(24*spring(t-T0,.9,1.1)+(6*math.sin(t*7) if t<T0 else 0)),0); return dict(win=win((X,-.1,1.42),2.9+.35*t,.5,.46),fx=[('rain',200),('glint',T0+.75,m,.6),('flick',)],bloom=.6)
    return tick
def s_leave():
    camset('gate'); lights('gate'); r=cast(rook('knight'))
    def tick(t): ph=t*5.6; r.put(*at(7.6-1.05*t,-.46+.02*t),6); g=walk(ph,20,12); r.pose(t,wind=.12,sway=.14*math.sin(ph),hop=.03*abs(math.sin(ph)),**{**g,'N':(20,0,0),'T':(8,0,2*math.sin(ph))}); face(r,t,'down',seed=2); c=at(6,-.2); return dict(win=win((c[0],c[1],1.75),1.12,.5,.50),fx=[('rain',300),('drops',6.0),('flick',),('dim',DUR-1.5,1.)],bloom=.5)
    return tick
# ------------------------------------------------------------------ five years later
def bar():
    camset('tavern'); lights('tavern'); r=cast(rook('fat')); r.put(0,.35,0); tb=table((0,-.45),0,1.75,.80); return r
def seat(p,x,y,rz): p.put(x,y,rz); return dict(plant=False,hipz=.52/p.dim[8]+.1,hiR=(-82,8,0),hiL=(-82,-8,0),knR=80,knL=80)
def s_tavern1():
    r=bar(); mg=prop(mug((0,0,0),1.15)); a=cast(P('t1','man',SKIN['c'],'folk','#6b3d28','#cdbb95',hair=lambda H,hd:hair_short(H,hd,hairm('#2a1a12'),31,n0=34,lay=3))); b=cast(folk(2)); c=cast(folk(4)); st=[seat(a,-1.02,-.30,38),seat(b,1.08,.05,-40),seat(c,1.42,1.0,-30)]; [scan('wooden_stool_01',(p.pos[0],p.pos[1],0),1.) for p in(a,b,c)]; m2=mug((-.42,-.42,.80)); m3=mug((.55,-.35,.80)); candle((.18,-.62,.80),.15); scan('wooden_candlestick',(.0,-.1,-5)) if False else None; NN=[b_-OFF for a_,b_ in LN['rf0']['words'] if a_.lower().startswith('ninety')]; N9=NN[-1]; H=N9+.05; J=L('t10')
    def tick(t):
        sl=ss(t,H-.45,H-.15)*(1-ss(t,H-.10,H)); lean=6*math.sin(t*2.1); up=tr(t,[(0,0.),(L('rf0')+.3,1.),(H-.5,1.),(H-.2,1.25),(H,-.1),(H+.7,0.),(DUR,0.)])
        r.pose(t,wind=.12,hop=.04*spring(t-H,3,4),T=(tr(t,[(0,2),(L('rf0')+.3,-8),(H-.2,-10),(H,20),(H+.6,8),(J+.4,2)]),lean,0),N=(-6,-lean*.6,tr(t,[(J,0),(J+.3,-30),(J+1.4,-30),(J+1.9,20)])),shR=(tr(t,[(0,-60),(L('rf0')+.3,-150),(H-.5,-150),(H-.2,-168),(H,-60),(DUR,-58)]),-14*max(0,up),10*(1-max(0,min(1,up)))),elR=tr(t,[(0,-40),(L('rf0')+.3,-22),(H,-16),(DUR,-30)]),shL=tr(t,[(0,(-40,-6,-10)),(H-.2,(-140,20,0)),(H,(-56,-4,-14)),(DUR,(-52,-4,-14))]),elL=-26); face(r,t,'drunk' if t<J else 'grit','rf0',seed=2)
        if t<J: r.want=f"rf_{'grit' if t>H-.4 else 'drunk'}_{mouth_at(t,'rf0')}"
        bpy.context.view_layer.update(); h=r.b['handR'].matrix_world; mg.location=h.translation+Vector((0,-.13,-.02)); mg.rotation_euler=(D(10*math.sin(t*5)),D(12*math.sin(t*4)),D(-60)); lg=ss(t,J-.1,J+.15); ho=.05*abs(math.sin(t*11))*lg
        for p,s,q,sd in((a,st[0],0,3),(b,st[1],1,5),(c,st[2],2,7)): p.pose(t,seed=sd,hop=ho*(1+.3*q),**{**s,'T':(tr(t,[(J-.1,4),(J+.2,-12),(J+.6,10),(J+1.0,-8)])*1.,0,0),'shR':tr(t,[(J,(-50,0,10)),(J+.3,(-86,0,16+10*q)),(DUR,(-70,0,16))]) if q==0 else (-56+20*lg*math.sin(t*12),0,14),'elR':-40,'shL':(-52,0,-10),'elL':-46})
        face(a,t,'grin' if t<J-.05 else 'laugh','t10',seed=3); [face(p,t,'see' if t<J-.1 else 'laugh',seed=s) for p,s in((b,5),(c,7))]
        if t>J: b.want=f'fo_laugh_{1+int(t*8)%2}'; c.want=f'{c.who}_laugh_{1+int(t*8+1)%2}'
        A_=win((0,.2,1.52),1.32,.5,.47); B_=win(headpos(r,-.55),2.1,.5,.45); C_=win((-.35,0,1.30),1.75,.47,.46); W_=mixw(A_,win((0,.2,1.58),1.5,.5,.46),t/2.2) if t<NN[0]+.9 else B_ if t<J-.12 else C_; return dict(win=W_,shake=[(H,22)],fx=[('splash',H,(.1,-.2,1.0),18),('embers',26),('motes',24),('flick',)],bloom=.28)
    return tick
def s_gossip():
    camset('tavern'); lights('tavern'); table((0,.55),0,1.5,.75); a=cast(P('t2','man',SKIN['c'],'folk','#54613c','#b9a98a',hair=lambda H,hd:hair_short(H,hd,hairm('#5b4a3a'),33,n0=34,lay=3,fr=44))); b=cast(folk(0)); sa=seat(a,.62,1.05,-48); sb=seat(b,-.66,1.0,46); [scan('wooden_stool_01',(p.pos[0],p.pos[1],0),1.) for p in(a,b)]; candle((0,.5,.80),.17,1.2); mug((-.3,.42,.80)); mug((.34,.40,.80)); m=Lw('t20','murdered')
    def tick(t): k=ss(t,.1,.6); a.pose(t,**{**sa,'T':(8+12*k,0,0),'N':(-10,0,tr(t,[(m-1.4,0),(m-1.1,34),(m-.7,34),(m-.4,0)])),'shR':tr(t,[(0,(-60,0,16)),(.6,(-78,0,-4)),(m-.3,(-78,0,-4)),(m,(-60,0,20))]),'elR':-52+8*math.sin(t*4),'shL':(-50,0,-6),'elL':-58}); face(a,t,'whisper','t20',seed=3); b.pose(t,seed=4,**{**sb,'T':(6+10*k-18*ss(t,m,m+.3),0,0),'N':(-6,0,0),'shR':(-56,0,16),'elR':-50,'shL':(-56,0,-16),'elL':-50}); face(b,t,'smileR' if t<m else 'see',seed=5); return dict(win=mixw(win((0,1.,1.42),1.72,.5,.46),win(headpos(a,-1.0),2.7,.55,.44),ss(t,.8,m)),fx=[('embers',14),('motes',26),('flick',),('dim',m-.6,.3)],bloom=.28)
    return tick
def s_note():
    camset('tavern'); lights('tavern'); table((0,.55),0,1.5,.75); a=cast(P('t2','man',SKIN['c'],'folk','#54613c','#b9a98a',hair=lambda H,hd:hair_short(H,hd,hairm('#5b4a3a'),33,n0=34,lay=3,fr=44))); sa=seat(a,.10,1.05,-24); scan('wooden_stool_01',(a.pos[0],a.pos[1],0),1.); candle((.34,.42,.80),.17,1.2); mug((-.42,.42,.80)); n0=Lw('t21','note'); y0=Lw('t21','you')
    def tick(t):
        k=ss(t,y0-1.0,y0-.2); a.pose(t,**{**sa,'T':(12+8*k,0,0),'N':(-10-6*k,tr(t,[(y0-.6,0),(y0+.6,9)]),tr(t,[(0,30),(.5,-34),(n0,-34),(n0+.5,20),(y0-1.,20),(y0-.3,24)])),'shR':tr(t,[(0,(-60,0,16)),(.6,(-74,0,0)),(n0+.3,(-74,0,0)),(n0+.8,(-60,0,18))]),'elR':-54+6*math.sin(t*2.6),'shL':(-52,0,-8),'elL':-56}); face(a,t,'whisper','t21',seed=3)
        return dict(win=mixw(win((.05,1.,1.42),2.0,.5,.46),win(headpos(a,-.45),3.1,.5,.44),ss(t,.2,y0+.8)),fx=[('embers',14),('motes',26),('flick',),('dim',y0-.9,.42)],bloom=.28)
    return tick
def s_drop():
    r=bar(); mg=prop(mug((0,0,0),1.15)); a=L('rf1'); F=.55; G=F+.62
    def tick(t):
        r.pose(t,wind=.06,T=(tr(t,[(0,8),(a+.3,2)]),0,0),N=(tr(t,[(0,8),(.5,-2)]),0,tr(t,[(0,-30),(.45,14),(a,10)])),shR=(-72,0,10),elR=-30,shL=(-46,-4,-14),elL=-30); face(r,t,'drunk' if t<.25 else 'sober','rf1',seed=9); bpy.context.view_layer.update(); h=r.b['handR'].matrix_world.translation+Vector((0,-.13,-.02)); s=max(0,t-F); mg.location=(h.x,h.y-.32*min(1,s*2.4),h.z-1.55*s*s*1.6 if h.z-1.55*s*s*1.6>-.6 else -3); mg.rotation_euler=(D(-150*s),D(50*s),D(-60))
        return dict(win=win((h.x+.12,h.y,1.12),2.5,.46,.46) if .30<t<G-.10 else win(headpos(r,-.5),2.35+.22*t,.5,.44),shake=[(G,12)],fx=[('motes',18),('flick',),('dim',.4,.28)],bloom=.28)
    return tick
def s_under1():
    camset('under'); lights('under'); S=prop(E(None,(.30,.30,.10))); S.scale=(.30,)*3; sword_wood(S,1.7); rb=ribbon_on(S); S.rotation_euler=(D(-10),D(32),D(0)); 
    def tick(t): return dict(win=mixw(win((.05,.1,.42),1.25,.5,.47),win(tuple(rb.matrix_world.translation),2.6,.5,.46),ss(t,.1,DUR)),fx=[('motes',16),('glow',.55,rb,'#9a62ff',.75),('ribglow',.55,rb),('dim',0,.35)],bloom=.7)
    bpy.context.view_layer.update(); return tick
def s_end():
    camset('tavern'); lights('tavern'); r=wield(cast(rook('fat')),'wood',1.7,rib=True); r.put(0,.35,0); lp=lamp('POINT',(-.55,-.55,1.35),0,0,'#8a55ff',.2)
    def tick(t):
        k=ss(t,.2,1.0); lp.energy=26*k*(1+.12*math.sin(t*23)); r.pose(t,wind=.12+.55*k,sway=.2*k*math.sin(t*5),T=(tr(t,[(0,12),(1.0,0)]),0,0),N=(tr(t,[(0,18),(1.1,4)]),0,0),shR=tr(t,[(0,(-40,0,10)),(1.0,(-66,0,26))]),elR=tr(t,[(0,-30),(1.0,-46)]),shL=(4,-12,0),elL=-20); sw(r,112-10*k,0,0); face(r,t,'dark' if t<.7 else 'glow',seed=9); r.want=f"rf_{'dark' if t<.7 else 'glow'}_0"
        return dict(win=mixw(win(headpos(r,-1.1),1.7,.5,.46),win(headpos(r,-.15),3.3,.5,.46),ss(t,.3,DUR)),fx=[('embers',60),('ribglow',0,r.rib),('glow',.1,r.rib,'#9a62ff',.80),('eyes',.75,r),('dim',0,.42)],bloom=.8)
    return tick
def rollcall():
    import cairocffi as C; W_,H_=1500,2700; f='/tmp/roll%d.png'%os.getpid(); n=noise2(H_,W_,5); n=(n-n.min())/(n.max()-n.min()); base=np.array([.86,.76,.56])*(.80+.26*n[...,None]); yy,xx=np.mgrid[0:H_,0:W_]; edge=np.clip(np.minimum.reduce([xx,W_-xx,yy,H_-yy])/150,0,1)[...,None]; base*=.62+.38*edge; q=np.dstack([np.clip(base[...,::-1],0,1)*255,np.full((H_,W_),255)]).astype(np.uint8).copy(); S=C.ImageSurface.create_for_data(bytearray(q.tobytes()),C.FORMAT_ARGB32,W_,H_); c=C.Context(S); R=np.random.default_rng(8); c.select_font_face('serif',C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD)
    c.set_source_rgb(.16,.09,.06); c.set_font_size(84); t_="THE KING'S TOURNAMENT"; c.move_to(W_/2-c.text_extents(t_)[2]/2,300); c.show_text(t_); c.set_line_width(8); c.move_to(300,360); c.line_to(1200,360); c.stroke(); c.set_line_cap(C.LINE_CAP_ROUND)
    for i,nm in enumerate(['Sir Aldous','Sir Brannoc','Sir Corwin','Sir Dunstan','Sir Edric','Sir Fenwick','Sir Garrick','Sir Hadrian']):
        y=560+i*225; c.set_source_rgb(.18,.10,.07); c.set_font_size(132); c.move_to(150,y); c.show_text(str(92+i)); c.move_to(430,y); c.show_text(nm); c.set_source_rgba(.62,.05,.04,.92); c.set_line_width(20); c.move_to(120,y-30+R.uniform(-24,24)); c.curve_to(500,y-80+R.uniform(-20,50),900,y+R.uniform(-60,20),1380,y-50+R.uniform(-34,34)); c.stroke()
    y=560+8*225; c.set_source_rgb(.12,.06,.05); c.set_font_size(150); c.move_to(100,y); c.show_text('100'); c.move_to(430,y); c.show_text('Sir'); c.set_font_size(132); c.move_to(720,y); c.show_text('Rmarmh'); c.set_line_width(11)
    for j in range(9): # the name is scratched out, over and over
        y_=y-92+j*12; c.move_to(690,y_); [c.curve_to(690+k*33+R.uniform(-30,30),y_+R.uniform(-60,60),700+k*33+R.uniform(-30,30),y_+R.uniform(-60,60),710+k*33+R.uniform(-22,22),y_+R.uniform(-42,42)) for k in range(18)]; c.stroke()
    S.write_to_png(f); return f
def s_list():
    """the hook: ninety-nine names crossed out, the hundredth scratched away"""
    camset('arena'); lights('arena'); Y=-6.; w,h=1.30,2.34; z0=1.90; box('bd',(1.9,.08,5.2),tex('old_planks_02',1.1,(.62,.50,.40)),None,(0,Y+.07,z0),bev=.02); m=bpy.data.materials.new('roll'); m.use_nodes=True; T_=m.node_tree; i_=T_.nodes.new('ShaderNodeTexImage'); i_.image=bpy.data.images.load(rollcall()); T_.links.new(i_.outputs[0],T_.nodes['Principled BSDF'].inputs['Base Color']); T_.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9
    NX,NZ=16,30; vs=[(w*(a/NX-.5),Y-.012-.05*(abs(2*a/NX-1)**6+abs(2*b/NZ-1)**8)-.008*math.sin(a*.9+b*.5),z0+h*(b/NZ-.5)) for b in range(NZ+1) for a in range(NX+1)]; o=obj('roll',vs,[(b*(NX+1)+a,b*(NX+1)+a+1,(b+1)*(NX+1)+a+1,(b+1)*(NX+1)+a) for b in range(NZ) for a in range(NX)],m); uv_=o.data.uv_layers.new()
    for l_ in o.data.loops: k_=l_.vertex_index; uv_.data[l_.index].uv=(k_%(NX+1)/NX,k_//(NX+1)/NZ)
    for x in(-.56,.56): cyl(.028,.05,(x,Y-.06,z0+1.08),metal('#3a3c42',.4)).rotation_euler=(D(90),0,0)
    g=wield(cast(P('ra','man',SKIN['a'],'foe')),'steel',2.5); [setattr(c_,'visible_camera',False) for c_ in g.b['root'].children_recursive]; a=Lw('n11','there'); row=z0+h/2-h*(560+8*225-55)/2700
    def tick(t):
        g.put(tr(t,[(0,-3.2),(a-.2,-2.7),(a+1.2,-.95)]),Y-1.0,30,.95); g.pose(t,wind=.3,**{**walk(t*4,14,6),'shR':(10,14,0)}); face(g,t,'focus')
        return dict(win=mixw(win((0,Y,z0+.12),1.04,.5,.47),win((-.02,Y,row+.06),1.34,.5,.53),ss(t,.5,a+.5)),fx=[('dim',a+.2,.30),('black',Le('n11')+1.0)],bloom=.3,crowd=8)
    return tick
def smooth(tick,t,cache):
    """every joint = soft average over about a tenth of a second; elbows, hands and head trail a little behind the body"""
    n=round(t*FPS*2)
    for q in range(n-6,n+5):
        if q not in cache: P.REC={}; tick(q/FPS/2); cache[q]=P.REC; P.REC=None
    for p in cache[n]:
        p.avg={b:tuple(sum(G_*cache[n+d-LAG.get(b,0)][p][b][c] for d,G_ in GW)for c in range(3)) for b in cache[n][p]}
LAG=dict(elR=1,elL=1,handR=2,handL=2,N=1,H=2); GW=[(d,math.exp(-d*d/6.5)) for d in range(-4,5)]; GW=[(d,g/sum(x for _,x in GW)) for d,g in GW]
def run(W,spp,O,frames):
    global OFF,DUR; import cv2; os.makedirs(O,exist_ok=True); H=W*16//9; done=None
    for f in frames:
        out=f'{O}/{f:04d}.jpg'
        if os.path.exists(out): continue
        s=next(x for x in TL['shots'] if x['f0']<=f<x['f1']); t0=time.time()
        if done!=s['id']:
            fresh(); LIBM.clear(); MOV.clear(); WHO.clear(); OFF=s['f0']/FPS; DUR=(s['f1']-s['f0'])/FPS; tick=globals()['s_'+s['id']](); done=s['id']; cache={}; g=quad(-60,60,-40,60,0,plain('#8a7a5a',.95)); g.is_shadow_catcher=True; render_setup(W,spp); r=sc.render; r.film_transparent=True; r.image_settings.color_mode='RGBA'; r.use_persistent_data=True; r.use_motion_blur=True; r.motion_blur_shutter=.5; q=sc.cycles; q.max_bounces=4; q.diffuse_bounces=2; q.glossy_bounces=2; q.denoising_quality='FAST'; q.denoising_prefilter='FAST'; q.adaptive_threshold=.08; LENS=CAM.data.lens
        t=(f-s['f0'])/FPS; cam_=[]
        for g_ in(f-1,f+1,f):
            smooth(tick,(g_-s['f0'])/FPS,cache); R_=tick((g_-s['f0'])/FPS); cx,cy,z=R_['win']; z=max(1.,z); m=.5/z; cx=min(1-m,max(m,cx)); cy=min(1-m,max(m,cy)); c_=CAM.data; c_.sensor_height=24/z; c_.shift_x=(cx-.5)*9/16*z; c_.shift_y=-(cy-.5)*z
            for o in MOV: o.keyframe_insert('location',frame=g_); o.keyframe_insert('rotation_euler',frame=g_); o.keyframe_insert('scale',frame=g_)
        for p in WHO: p.look(getattr(p,'want',p.who+'_focus_0'))
        sc.frame_set(f); p='/tmp/a%d.png'%os.getpid(); sc.render.filepath=p; bpy.ops.render.render(write_still=True); im=cv2.imread(p,-1); cv2.imwrite(out,finish(im,s,t,(cx,cy,z),R_,W,H,f),[1,96]); print('FRAME',f,s['id'],round(time.time()-t0,1),flush=True)
if __name__=='__main__':
    W,S_,O,ab=sys.argv[1:5]; run(int(W),int(S_),O,[int(x) for x in ab.split(',')] if ',' in ab or '-' not in ab else range(*map(int,ab.split('-'))))
