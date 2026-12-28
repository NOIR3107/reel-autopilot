"""People, props and materials of the knight series. Units: studs, 1 grown man = about 5.3; put() scales them into the scene."""
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib.py')).read()) if 'fresh' not in globals() else None
D=math.radians
def M_(name,f):
    if name not in MATS: MATS[name]=f()
    return MATS[name]
def cloth(c,weave=70,wr=.25,sheen=.35,rough=.88):
    def f():
        m=mat('cl'+c,c,rough,sheen=sheen,noise=.16,nscale=2.2); n=m.node_tree.nodes; l=m.node_tree.links; p=n['Principled BSDF']; tc=n.new('ShaderNodeTexCoord'); prev=None
        for sc_,st,dist,strc in((1.9,wr,.12,(1,1,.8)),(weave,.22,.02,(1,1,1))):
            mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=strc; l.new(tc.outputs['Object'],mp.inputs[0]); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=sc_; t.inputs['Detail'].default_value=3; l.new(mp.outputs[0],t.inputs['Vector']); b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=st; b.inputs['Distance'].default_value=dist; l.new(t.outputs[0],b.inputs['Height'])
            if prev: l.new(prev.outputs[0],b.inputs['Normal'])
            prev=b
        l.new(prev.outputs[0],p.inputs['Normal']); return m
    return M_('cloth%s%s'%(c,weave),f)
leather=lambda c='#5a3320': M_('lea'+c,lambda: mat('lea',c,.5,bump=.25,bscale=45,noise=.3,nscale=5))
metal=lambda c='#a8adb8',r=.3: M_('met'+c+str(r),lambda: mat('met',c,r,metal=1,noise=.14,nscale=7,bump=.08,bscale=30))
gold=lambda: metal('#d9a441',.28); brass=lambda: metal('#b98a3c',.35)
plain=lambda c,r=.6: M_('pl%s%s'%(c,r),lambda: mat('pl',c,r))
woodm=lambda c='#8d5f36': M_('wo'+c,lambda: mat('wo',c,.6,noise=.5,nscale=4,stretch=(12,12,.9),bump=.3,bscale=12))
hairm=lambda c: M_('ha'+c,lambda: mat('ha',c,.42,noise=.55,nscale=7,stretch=(9,9,.6),bump=.5,bscale=26))
def glowm(c,s):
    def f():
        m=bpy.data.materials.new('gl'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=rgb(c); p.inputs['Emission Color'].default_value=rgb(c); p.inputs['Emission Strength'].default_value=s; return m
    return M_('gl%s%s'%(c,s),f)
E=lambda p=None,loc=(0,0,0): empty('j',p,loc)
AGE={ # leg upper, lower, leg w, torso (w,d,h), arm upper, lower, arm w, head half sizes, world scale
 'kid':(.62,.72,.62,(1.30,.76,1.30),.62,.62,.58,(.69,.64,.67),.37),'teen':(.80,.92,.70,(1.46,.82,1.60),.80,.80,.65,(.655,.61,.65),.40),'man':(.97,1.07,.79,(1.68,.90,1.86),.92,.92,.73,(.63,.59,.635),.42),
 'fat':(.88,1.02,.92,(2.15,1.42,1.90),.90,.90,.86,(.70,.65,.66),.45),'girl':(.60,.70,.5,(1.12,.68,1.18),.58,.58,.50,(.66,.61,.65),.365),'maid':(.78,.90,.55,(1.24,.73,1.44),.74,.74,.53,(.635,.59,.63),.395),'lady':(.98,1.12,.6,(1.34,.78,1.62),.86,.86,.56,(.61,.565,.61),.42),'king':(.97,1.07,.84,(1.86,1.05,1.86),.92,.92,.80,(.64,.6,.64),.44),
 'hero':(.98,1.12,.84,(1.96,1.00,1.92),.95,.94,.82,(.63,.59,.635),.452)} # Neel, Dec 28 2026: Rook is always taller and broader in the shoulders than everyone else
def rig(a):
    lu,ll,lw,tor,au,al,aw,hd,sc_=AGE[a]; r=E(); hip=E(r,(0,0,lu+ll)); T=E(hip); N=E(T,(0,0,tor[2]+.03)); H=E(N,(0,-.01,.09+hd[2]*.96)); b=dict(root=r,hip=hip,T=T,N=N,H=H); xs=tor[0]/2+aw*.52+.02
    for s,k in((-1,'R'),(1,'L')):
        b['sh'+k]=E(T,(s*xs,0,tor[2]-aw*.48)); b['el'+k]=E(b['sh'+k],(0,0,-au)); b['hi'+k]=E(hip,(s*tor[0]*.253,0,0)); b['kn'+k]=E(b['hi'+k],(0,0,-lu)); b['hand'+k]=E(b['el'+k],(0,-.02,-al*.94))
    r.scale=(sc_,)*3; return b
def scarf(T,tor,m,big=1.):
    sv=[];sf=[];NA,NS=64,14; w,d,h=tor[0]*.355*big,tor[1]*.555*big,tor[2]
    for i in range(NA):
        a=2*math.pi*i/NA
        for j in range(NS):
            t=2*math.pi*j/NS; f1=1+.13*math.sin(5*t+3*a)+.07*math.sin(9*t-4*a); sq=(abs(math.cos(a))**2.6+abs(math.sin(a))**2.6)**(-1/2.6); rr=.13*f1*math.cos(t); sv.append(((w*sq+rr)*math.cos(a),(d*sq+rr)*math.sin(a)-.03,h+.11+.18*big*f1*math.sin(t)+.05*math.sin(a)+.03*math.sin(2*a+1)))
    for i in range(NA):
        for j in range(NS): sf.append((i*NS+j,((i+1)%NA)*NS+j,((i+1)%NA)*NS+(j+1)%NS,i*NS+(j+1)%NS))
    obj('scarf',sv,sf,m,parent=T)
def flag(parent,m,w,l,org,rows=20,cols=7,trim=None):
    """cloth strip redrawn every frame: fn(t, wind) with u 0..1 down its length"""
    f=[(i*cols+j,i*cols+j+1,(i+1)*cols+j+1,(i+1)*cols+j) for i in range(rows-1) for j in range(cols-1)]; o=obj('flag',[(0,0,0)]*(rows*cols),f,[m]+([trim] if trim else []),parent=parent); o.modifiers.new('s','SOLIDIFY').thickness=.045
    if trim:
        for p in o.data.polygons: p.material_index=1 if p.index//(cols-1)>=rows-3 or p.index%(cols-1) in(0,cols-2) else 0
    def upd(t,wind,sway=0.):
        v=[]
        for i in range(rows):
            u=i/(rows-1)
            for j in range(cols):
                x=(j/(cols-1)-.5)*w*(1+.22*u); v+=[org[0]+x+sway*u*u+.05*math.sin(t*5-u*5)*u*wind, org[1]+u*l*.92*wind+.07*math.sin(t*8-u*7+j*.6)*u*(.35+wind)+.035*math.sin(j*2.1+u*3)*u, org[2]-u*l*math.sqrt(max(.02,1-.8*wind*wind))]
        o.data.vertices.foreach_set('co',v); o.data.update()
    upd(0,.1); return upd
FRNT=-math.pi/2
def hair_short(H,hd,m,seed=1,n0=44,lay=5,fr=57,side=92,back=118,wd=(.05,.10),messy=1.,lift0=.02):
    R=np.random.default_rng(seed); A=[a*1.05 for a in hd]; end=lambda ph:(D(fr) if angd(ph,FRNT)<.8 else D(side) if angd(ph,FRNT)<1.45 else D(back)); cap('c',[a*1.03 for a in hd],lambda p:end(p)-.12,m,H); V=[];F=[]
    for L in range(lay):
        n=n0-3*L
        for i in range(n):
            ph=2*math.pi*(i+R.random()*.8)/n; e=end(ph)*(1.06-.13*L)+R.uniform(-.12,.12)*messy; sw=R.uniform(.12,.5)*(1 if R.random()<.85 else -1); pts=[];ns=[]; lift=lift0+.025*L+R.random()*.02
            for s in np.linspace(0,1,12):
                th=.1+(e-.1)*s; p2=ph+sw*s*s; d=np.array([math.sin(th)*math.cos(p2),math.sin(th)*math.sin(p2)+.25*(1-s),math.cos(th)]); q=sell(d,A,3.2); nn=q/np.array(A)**2; nn/=np.linalg.norm(nn); pts.append(q+nn*(lift*math.sin(math.pi*min(1,s*.8))*1.6+(.03+.022*L*messy)*s**4)); ns.append(nn)
            lock(V,F,pts,ns,R.uniform(*wd),.026,ring=6)
    obj('h',V,F,m,parent=H)
def hair_long(H,hd,m,seed=2,lon=1.75,n0=66,lay=4,flare=.05):
    R=np.random.default_rng(seed); A=[a*1.045 for a in hd]; end=lambda ph:(D(48) if angd(ph,FRNT)<.6 else D(76) if angd(ph,FRNT)<.95 else D(112)); cap('c',[a*1.03 for a in hd],lambda p:end(p)-.02,m,H); V=[];F=[]
    for L in range(lay):
        for i in range(n0):
            ph=2*math.pi*(i+R.random()*.7)/n0; af=angd(ph,FRNT); sd=1 if math.cos(ph)>0 else -1
            if af<.05: continue
            tgt=FRNT+sd*max(af,1.06+.09*L+R.random()*.22); ln=(lon+R.uniform(-.3,.25)) if af>1.0 else lon*.66+R.uniform(-.25,.3); pts=[];ns=[]; phs=R.uniform(0,.9)+L*1.3
            for s in np.linspace(0,1,20):
                if s<.45:
                    k=s/.45; th=.07+(D(90)-.07)*k; p2=(FRNT+sd*af)+(tgt-(FRNT+sd*af))*k**1.9; d=np.array([math.sin(th)*math.cos(p2),math.sin(th)*math.sin(p2),math.cos(th)]); q=sell(d,A,3.4); nn=q/np.array(A)**2; nn/=np.linalg.norm(nn); p=q+nn*(.02+.022*L); last=(p,nn)
                else:
                    k=(s-.45)/.55; p0,nn=last; hn=np.array([nn[0],nn[1],0]); hn/=np.linalg.norm(hn); p=p0+np.array([0,0,-ln*k])+hn*(.055*math.sin(k*7+phs)*k+flare*k)+np.array([.05*math.sin(k*8+phs),0,0])*k; nn=hn
                pts.append(p);ns.append(nn)
            lock(V,F,pts,ns,R.uniform(.045,.085),.022,ring=6)
    obj('h',V,F,m,parent=H)
def beard(H,hd,m,seed=3,lon=.7,n=70,top=.15):
    R=np.random.default_rng(seed); V=[];F=[]
    for i in range(n):
        x=R.uniform(-.95,.95); side=abs(x); z0=(-.72-R.uniform(0,.12) if side<.40 else -.62+(side-.40)*1.25-R.uniform(0,.3)*(1-side*.6)); d=np.array([x*hd[0],-hd[1]*(1.05-.25*side**3),z0*hd[2]]); q=sell(d,[a*1.02 for a in hd],4.2); L=lon*(1-.55*side)*R.uniform(.7,1.1); pts=[q+np.array([-x*.10*s*s+.03*math.sin(i+s*4)*s,-.07*math.sin(s*2.6),-L*s]) for s in np.linspace(0,1,9)]
        lock(V,F,pts,[np.array([0,-1,.1])]*9,R.uniform(.05,.09),.03,ring=6)
    for sd in(-1,1): lock(V,F,[np.array([sd*(.03+.23*s),-hd[1]*1.04-.01,-.345*hd[2]-.09*s*s]) for s in np.linspace(0,1,8)],[np.array([0,-1,0])]*8,.036,.022)
    obj('beard',V,F,m,parent=H)
def ring_band(H,hd,z,m,r=.018,spikes=0,h=.17,jew=None,tilt=-.05):
    cv=[];q_=lambda a:(abs(math.cos(a))**3.2+abs(math.sin(a))**3.2)**(-1/3.2); A,Bb=hd[0]*1.085,hd[1]*1.09
    for i in range(80):
        a=2*math.pi*i/80
        for k in range(6): t=2*math.pi*k/6; cv.append(((A*q_(a)+r*math.cos(t))*math.cos(a),(Bb*q_(a)+r*math.cos(t))*math.sin(a),z+r*1.7*math.sin(t)+tilt*math.sin(a)))
    obj('band',cv,[(i*6+k,((i+1)%80)*6+k,((i+1)%80)*6+(k+1)%6,i*6+(k+1)%6) for i in range(80) for k in range(6)],m,parent=H)
    for i in range(spikes):
        a=2*math.pi*i/spikes+FRNT; x,y=A*q_(a)*math.cos(a),Bb*q_(a)*math.sin(a); hh=h*(1.25 if i%2==0 else .8); box('sp',(.10,.05,hh),m,H,(x,y,z+hh/2+tilt*math.sin(a)),(0,0,math.degrees(a)+90),bev=.02); jew and i%2==0 and box('j',(.07,.05,.08),jew,H,(x*1.03,y*1.03,z+.01+tilt*math.sin(a)),(0,0,math.degrees(a)+90),bev=.02)
def stag(parent,m,loc,s=1.,rot=(0,0,0)):
    """our own crest: a stag head made of small plates"""
    e=empty('stag',parent,loc,rot); e.scale=(s,)*3; box('hd',(.13,.04,.22),m,e,(0,0,-.05),bev=.015,taper=.6)
    for d in(-1,1):
        box('ear',(.10,.03,.05),m,e,(d*.10,0,.05),(0,d*-20,0),bev=.012); pts=[((d*.04,0,.06),(d*.13,0,.24)),((d*.13,0,.24),(d*.10,0,.42)),((d*.10,0,.17),(d*.24,0,.25)),((d*.125,0,.29),(d*.25,0,.38))]
        for a,b_ in pts: v=Vector(b_)-Vector(a); box('an',(.035,.03,v.length+.02),m,e,(Vector(a)+Vector(b_))/2,(0,math.degrees(math.atan2(v.x,v.z)),0),bev=.01)
SKINS=dict(rook='#dda17c',wren='#f3c6a9',king='#e8b596',a='#c98a62',b='#8a5a3c',c='#efc09c',d='#5f3d2a')
class P:
    """A person. bones: hip T N H shL/R elL/R handL/R hiL/R knL/R"""
    def __init__(s,who,age,skin,outfit,col='#233d63',col2='#d8c8a8',hair=None):
        s.who,s.age=who,age; lu,ll,lw,tor,au,al,aw,hd,sc_=AGE[age]; s.dim=(lu,ll,lw,tor,au,al,aw,hd,sc_); b=s.b=rig(age); s.flags=[]; s.skirt=None; T,H=b['T'],b['H']; sk=plain(skin,.55)
        s.tex=head(hd,skin,H); box('neck',(.42,.42,.3),sk,b['N'],(0,0,.02),bev=.1)
        for d in(-1,1): box('ear',(.1,.2,.25),sk,H,(d*hd[0],.03,-.05),bev=.045)
        s.ep_=col; getattr(s,'o_'+outfit)(col if outfit=='hero' else cloth(col),cloth(col2,90),sk); hair and hair(H,hd)
    def legs(s,m,boot,cuff=None,strap=True,shin=None):
        lu,ll,lw=s.dim[:3]
        for k in 'RL':
            h,n=s.b['hi'+k],s.b['kn'+k]; box('th',(lw,lw*1.03,lu+.24),m,h,(0,0,-lu/2+.0),bev=.05); box('sh',(lw*.97,lw*1.0,ll*.55),shin or m,n,(0,0,-ll*.12),bev=.05); box('bo',(lw*1.06,lw*1.1,ll*.72),boot,n,(0,0,-ll*.60),bev=.06); box('toe',(lw*1.06,lw*1.36,ll*.32),boot,n,(0,-lw*.13,-ll*.82),bev=.09); box('so',(lw*1.1,lw*1.42,.08),leather('#241712'),n,(0,-lw*.13,-ll+.04),bev=.03); box('cu',(lw*1.16,lw*1.2,ll*.18),cuff or boot,n,(0,0,-ll*.26),bev=.05)
            if strap:
                for z in(.48,.66): box('st',(lw*1.1,lw*1.14,.06),leather('#35211a'),n,(0,0,-ll*z),bev=.02); box('bk',(.12,.05,.11),metal('#8a8a90',.38),n,(.18*lw/.8,-lw*.58,-ll*z),bev=.02)
    def arms(s,m,hand,fore=None,wrist=None,roll=False):
        au,al,aw=s.dim[4:7]
        for k in 'RL':
            a,e=s.b['sh'+k],s.b['el'+k]; box('ua',(aw,aw*1.03,au+aw*.5),m,a,(0,0,-au/2+aw*.08),bev=.07); box('fa',(aw*.96,aw*.98,al*.62),hand if roll else (fore or m),e,(0,0,-al*.09),bev=.06)
            if roll: box('rl',(aw*1.12,aw*1.14,.2),m,e,(0,0,.02),bev=.07)
            if wrist: box('wr',(aw*1.03,aw*1.05,al*.52),wrist,e,(0,0,-al*.46),bev=.05); [box('ws',(aw*1.07,aw*1.09,.06),leather('#35211a'),e,(0,0,-al*z),bev=.02) for z in(.30,.62)]
            else: box('wr',(aw*.93,aw*.95,al*.55),fore or (hand if roll else m),e,(0,0,-al*.48),bev=.05)
            box('hn',(aw*.88,aw*.9,aw*.5),hand,s.b['hand'+k],(0,.02,0),bev=.1)
    def torso(s,m,belt=True,flaps=0,trim=None,buckle=True):
        w,d,h=s.dim[3]; T=s.b['T']; box('bo',(w,d,h),m,T,(0,0,h/2),bev=.07,taper=.95)
        if flaps:
            for sg,k in((-1,'R'),(1,'L')): fl=s.b['hi'+k]; box('fF',(w*.48,.07,flaps),m,fl,(sg*.01,-d*.5,-flaps*.42),(-4,0,0),bev=.03); trim and box('tr',(w*.485,.08,.06),trim,fl,(sg*.01,-d*.52,-flaps*.9),(-4,0,0),bev=.02); box('fS',(.07,d*.96,flaps),m,T,(sg*w*.505,0,-flaps*.36),(0,sg*-5,0),bev=.03)
            box('fB',(w*.95,.07,flaps),m,T,(0,d*.51,-flaps*.36),(5,0,0),bev=.03)
        if belt: box('be',(w*1.035,d*1.07,.18),leather(),T,(0,0,.2),bev=.04); buckle and (box('b1',(.28,.07,.26),brass(),T,(-.08,-d*.555,.2),bev=.03),box('b2',(.16,.09,.14),leather('#35211a'),T,(-.08,-d*.555,.2),bev=.02))
    # ---- outfits
    def o_kidrook(s,c,c2,sk):
        s.legs(cloth('#5b4a3a'),leather('#6b4428'),cuff=cloth('#cbb894',90),shin=cloth('#cbb894',90),strap=False); w,d,h=s.dim[3]; T=s.b['T']; s.torso(c2,belt=False); s.arms(c2,sk,roll=True); vest=cloth('#6f4a2c',60); s.b['T']
        for sg in(-1,1): box('v',(w*.36,.09,h*.86),vest,T,(sg*w*.335,-d*.505,h*.52),bev=.035); box('vs',(.09,d*1.05,h*.86),vest,T,(sg*w*.51,0,h*.52),bev=.035); box('kn',(s.dim[2]*.6,.05,.3),cloth('#8a6b3c',50),s.b['hi'+('R' if sg<0 else 'L')],(0,-s.dim[2]*.52,-s.dim[0]*.8),(0,sg*8,0),bev=.02)
        box('vb',(w*1.03,.09,h*.86),vest,T,(0,d*.505,h*.52),bev=.035); box('p1',(.26,.04,.24),cloth('#a34a34',50),T,(w*.34,-d*.57,h*.38),(0,9,0),bev=.015)
        for i in range(4): box('ro',(w*1.05,d*1.1,.045),cloth('#b59a62',40),T,(0,0,.10+.05*i),(0,(-1)**i*1.5,0),bev=.02)
        box('k1',(.1,.08,.34),cloth('#b59a62',40),T,(.12,-d*.58,-.04),(0,10,0),bev=.03); box('k2',(.1,.08,.28),cloth('#b59a62',40),T,(-.02,-d*.58,-.02),(0,-14,0),bev=.03)
        for i in range(3): box('l',(.24,.035,.035),leather(),T,(0,-d*.52,h-.14-.13*i),(0,24*(-1)**i,0),bev=.012)
        scarf(T,s.dim[3],cloth('#9e3325',60),1.12); s.flags.append(flag(T,cloth('#9e3325',60),.36,1.15,(-.3,d*.62,h+.08)))
    def o_ranger(s,c,c2,sk):
        w,d,h=s.dim[3]; T=s.b['T']; s.legs(cloth('#4a3b30'),leather()); s.torso(c,flaps=.54*h/1.86,trim=brass()); s.arms(c2,sk,wrist=leather()); f=h/1.86
        box('po',(.34,.24,.34),leather(),T,(w*.35,-d*.57,.1),bev=.06); box('pf',(.36,.26,.14),leather('#35211a'),T,(w*.35,-d*.57,.23),bev=.04); box('sx',(.18,d*1.08,2.1*f),leather(),T,(0,0,h*.55),(0,40,0),bev=.035); box('pl',(.3,.05,.62*f),c2,T,(0,-d*.495,h*.83),bev=.02)
        for i in range(4): box('lc',(.3,.035,.035),leather(),T,(0,-d*.53,h-.1-.13*f*i),(0,24*(-1)**i,0),bev=.012)
        for sg in(-1,1): box('yo',(w*.3,d*1.04,.07),leather('#35211a'),T,(sg*w*.345,0,h),(0,sg*5,0),bev=.03)
        scarf(T,s.dim[3],cloth('#9e3325',60)); s.flags.append(flag(T,cloth('#9e3325',60),.42,1.3,(-.34,d*.62,h+.06)))
    def o_knight(s,c,c2,sk,met=None,cape='#2a4a7e',sc=True):
        w,d,h=s.dim[3]; T=s.b['T']; m=met or metal(); dk=metal('#6d7280',.35); lu,ll,lw,_,au,al,aw=s.dim[:7]; ed=gold() if met is None else metal('#7c2f22',.4)
        s.legs(m,m,cuff=dk,strap=False); s.arms(m,m,wrist=m)
        for k in 'RL':
            a,e,h_,n=s.b['sh'+k],s.b['el'+k],s.b['hi'+k],s.b['kn'+k]
            for i in range(3): box('pa',(aw*(1.34-.08*i),aw*(1.36-.08*i),.20),m,a,(0,0,.22-.17*i),bev=.08,seg=5); box('pe',(aw*(1.36-.08*i),aw*(1.38-.08*i),.035),ed,a,(0,0,.13-.17*i),bev=.012)
            box('elb',(aw*1.14,aw*1.2,.3),dk,e,(0,.02,.03),bev=.1); box('kne',(lw*1.12,lw*1.18,.32),dk,n,(0,-.03,.02),bev=.1); box('ks',(.14,.1,.2),ed,n,(0,-lw*.62,.02),bev=.03)
            for i in range(2): box('gr',(lw*1.09,lw*1.13,.05),ed,n,(0,0,-ll*(.42+.2*i)),bev=.015)
            for i in range(3): box('kn',(aw*.92,.06,.09),dk,s.b['hand'+k],(0,-aw*.45,.08-.1*i),bev=.02)
        s.torso(m,flaps=0); box('br',(w*.92,.14,h*.55),m,T,(0,-d*.5,h*.70),bev=.06,seg=5); box('rg',(.05,.18,h*.52),ed,T,(0,-d*.52,h*.70),bev=.02); box('gor',(w*.62,d*.98,.17),dk,T,(0,0,h+.04),bev=.07)
        for sg,k in((-1,'R'),(1,'L')):
            for i in range(3): box('ta',(w*.5,.10,.24),m,s.b['hi'+k],(sg*.01,-d*.52,.02-.19*i),(-5,0,0),bev=.04); box('ts',(.1,d*.9,.24),m,T,(sg*w*.52,0,-.03-.19*i),(0,sg*-7,0),bev=.04)
        for sg in(-1,1):
            for z in(.52,.9): box('rv',(.055,.06,.055),ed,T,(sg*w*.40,-d*.585,h*z),bev=.02)
        if met is None:
            tb=cloth(cape); box('tab',(w*.40,.05,h*.98),tb,T,(0,-d*.60,h*.42),bev=.02); box('tab2',(w*.40,.05,.62),tb,T,(0,-d*.62,-.30),(-6,0,0),bev=.02); stag(T,gold(),(0,-d*.65,h*.64),.95); box('be2',(w*1.05,d*1.24,.16),leather(),T,(0,-.02,.2),bev=.04); box('bu2',(.26,.07,.24),brass(),T,(0,-d*.66,.2),bev=.03)
        if cape: s.flags.append(flag(T,cloth(cape),w*.98,2.5,(0,d*.60,h-.02),rows=24,cols=9,trim=gold() if met is None else None)); [box('cl',(.2,.2,.1),gold(),T,(sg*w*.42,d*.30,h+.06),bev=.05) for sg in(-1,1)]
        if sc: scarf(T,s.dim[3],cloth('#9e3325',60),.96)
    def o_foe(s,c,c2,sk):
        s.o_knight(c,c2,sk,met=metal('#3d3f49',.36),cape='#5e1f1c',sc=False); H=s.b['H']; hd=s.dim[7]; m=metal('#3d3f49',.36); box('he',(hd[0]*2.14,hd[1]*2.2,hd[2]*2.1),m,H,(0,0,.05),bev=.26,seg=8); box('vis',(hd[0]*1.66,.12,.13),plain('#050506',.9),H,(0,-hd[1]*1.09,.04),bev=.03); box('no',(.10,.16,hd[2]*1.5),metal('#7c2f22',.4),H,(0,-hd[1]*1.10,.02),bev=.03); box('cr',(.10,hd[1]*1.9,.22),cloth('#8c241c',30),H,(0,.05,hd[2]*1.22),bev=.05)
        for i in range(8): box('ho',(.04,.05,.10),plain('#050506',.9),H,((i%4-1.5)*.16,-hd[1]*1.11,-.22-.16*(i//4)),bev=.01)
    def o_fat(s,c,c2,sk):
        w,d,h=s.dim[3]; T=s.b['T']; lin=cloth('#b7a581',80); s.legs(cloth('#3f352c'),leather('#432a1c'),strap=False); box('bo',(w*.92,d*.86,h),lin,T,(0,.05,h/2),bev=.2,seg=6)
        V=[];F=[]; N_,M_n=48,32
        for j in range(M_n+1):
            for i in range(N_): th=math.pi*j/M_n;ph=2*math.pi*i/N_; V.append((math.sin(th)*math.cos(ph),math.sin(th)*math.sin(ph),math.cos(th)))
        V=sell(V,(w*.52,d*.66,h*.47),2.7)+np.array([0,-.12,h*.38])
        for j in range(M_n):
            for i in range(N_): F.append((j*N_+i,(j+1)*N_+i,(j+1)*N_+(i+1)%N_,j*N_+(i+1)%N_))
        obj('belly',V,F,lin,parent=T); s.arms(lin,sk,roll=True); box('be',(w*1.0,d*1.12,.15),leather('#432a1c'),T,(0,-.08,.02),(6,0,0),bev=.05); box('bk',(.26,.08,.22),brass(),T,(0,-d*.66,-.03),bev=.03); vest=cloth('#4a3a2a',50)
        for sg in(-1,1): box('v',(w*.20,.10,h*.9),vest,T,(sg*w*.46,-d*.36,h*.52),(0,sg*4,sg*-28),bev=.04); box('vs',(.1,d*.8,h*.94),vest,T,(sg*w*.50,.1,h*.52),bev=.04)
        for p_,z in(((.3,-.62),.62),((-.45,-.55),.45),((.1,-.66),.28)): box('stn',(.2,.03,.14),cloth('#8f7a50',30),T,(p_[0],-d*.77+abs(p_[0])*.2,h*z),(0,20,0),bev=.012)
        scarf(T,(w*.8,d*.78,h),cloth('#7d3a2c',50)); s.flags.append(flag(T,cloth('#7d3a2c',50),.42,1.2,(-.34,d*.55,h+.06)))
    def o_dress(s,c,c2,sk,lon=1.):
        w,d,h=s.dim[3]; T=s.b['T']; g_=gold(); f=h/1.62; box('bo',(w,d,h),c,T,(0,0,h/2),bev=.08,taper=.84); box('pan',(w*.37,.05,h*.86),c2,T,(0,-d*.48,h*.5),bev=.02); lu,ll=s.dim[:2]; L=(lu+ll+.05)*lon
        for i in range(5): box('lc',(w*.31,.03,.03),g_,T,(0,-d*.525,(.34+.22*i)*f),(0,25*(-1)**i,0),bev=.01)
        for sg in(-1,1): box('pt',(.045,.06,h*.86),g_,T,(sg*w*.194,-d*.49,h*.5),bev=.015); box('yk',(w*.31,d*1.03,.06),g_,T,(sg*w*.343,0,h),bev=.025); box('emb',(.05,.03,h*.5),g_,T,(sg*w*.34,-d*.485,h*.6),(0,sg*7,0),bev=.012)
        for sg in(-1,1):
            for z in(.42,.58,.74): box('lf',(.10,.03,.05),g_,T,(sg*w*(.335+.02),-d*.49,h*z),(0,sg*-35,0),bev=.012)
        box('sash',(w*.9,d*.93,.15),g_,T,(0,0,.07),bev=.05); box('col',(w*.64,d*.92,.11),c2,T,(0,0,h+.02),bev=.04); box('bro',(.15,.07,.18),plain('#5a2fae',.1),T,(0,-d*.525,h-.12),bev=.035)
        SN,SK_=132,24; r0,r1=w*.375,w*.375+.33*L
        def co(sw,t):
            v=[]
            for j in range(SK_+1):
                u=j/SK_
                for i in range(SN):
                    a=2*math.pi*i/SN; r=r0+(r1-r0)*u**.8; fold=1+.085*u**.8*math.cos(13*a+1.2*math.sin(2*a))+.03*u*math.sin(29*a+1); x=math.cos(a);y=math.sin(a); q=(abs(x)**3.2+abs(y)**3.2)**(-1/3.2); q=q*(1-u)**1.5+1-(1-u)**1.5; v+=[x*r*fold*q*1.12+sw*u*u*.28+.03*u*math.sin(t*8+3*a)*abs(sw),y*r*fold*q*(.76+.2*u),.12-(L+.06)*u-.03*u*math.cos(13*a)]
            return v
        o=obj('sk',np.array(co(0,0)).reshape(-1,3),[(j*SN+i,(j+1)*SN+i,(j+1)*SN+(i+1)%SN,j*SN+(i+1)%SN) for j in range(SK_) for i in range(SN)],[c,g_,c2],parent=s.b['hip'])
        for p in o.data.polygons: j=p.index//SN; p.material_index=1 if j in(SK_-1,SK_-4) else 2 if j in(SK_-2,SK_-3) else 0
        o.modifiers.new('s','SOLIDIFY').thickness=.035
        def upd(sw,t): o.data.vertices.foreach_set('co',co(sw,t)); o.data.update()
        s.skirt=upd; au,al,aw=s.dim[4:7]
        for k in 'RL':
            a,e=s.b['sh'+k],s.b['el'+k]; box('pf',(aw*1.32,aw*1.32,aw*.9),c2,a,(0,0,-.08),bev=.2,seg=7); box('pb',(aw*1.1,aw*1.1,.07),g_,a,(0,0,-aw*.62),bev=.025); box('ua',(aw,aw*1.03,au*.95),c,a,(0,0,-au*.68),bev=.06); box('fa',(aw*.97,aw*1.0,al*.98),c,e,(0,0,-al*.30),bev=.06); box('cu',(aw*1.1,aw*1.14,.12),c2,e,(0,0,-al*.72),bev=.04); box('cg',(aw*1.12,aw*1.16,.03),g_,e,(0,0,-al*.64),bev=.01); box('hn',(aw*.88,aw*.9,aw*.58),sk,s.b['hand'+k],(0,.02,0),bev=.09)
        for k in 'RL': n=s.b['kn'+k]; box('shoe',(.36,.5,.2),leather('#7c4a34'),n,(0,-.06,-ll+.1),bev=.07); lon<1 and box('sock',(.30,.32,ll*.8),c2,n,(0,0,-ll*.45),bev=.05)
    def o_kiddress(s,c,c2,sk): s.o_dress(c,c2,sk,lon=.80)
    def o_king(s,c,c2,sk):
        w,d,h=s.dim[3]; T=s.b['T']; g_=gold(); fur=M_('fur',lambda: mat('fur','#efe9dc',.95,bump=.9,bscale=22,noise=.12,sheen=.8)); s.legs(cloth('#3a2030'),leather('#2c1a18')); s.torso(c,belt=False); s.arms(c,sk,wrist=cloth('#e8d9b4',80)); box('rob',(w*1.08,d*1.15,1.7),c,s.b['hip'],(0,0,-.72),bev=.12,taper=1.18); box('rf',(w*1.3,d*1.4,.2),fur,s.b['hip'],(0,0,-1.55),bev=.08); box('pn',(w*.34,.06,h+1.5),cloth('#e8d9b4',80),T,(0,-d*.585,h*.15),bev=.02)
        for sg in(-1,1): box('gt',(.07,.08,h+1.5),g_,T,(sg*w*.18,-d*.59,h*.15),bev=.02); box('fc',(w*.24,.18,h*.8),fur,T,(sg*w*.30,-d*.56,h*.66),(0,sg*-10,0),bev=.08)
        box('fcol',(w*1.12,d*1.3,.34),fur,T,(0,0,h-.02),bev=.15,seg=6); box('be',(w*1.1,d*1.2,.18),g_,T,(0,0,.2),bev=.05); stag(T,g_,(0,-d*.68,h*.62),1.1); s.flags.append(flag(T,c,w*1.15,3.2,(0,d*.66,h),rows=22,cols=9,trim=fur))
        r=s.b['handR']; box('ring',(.24,.12,.20),g_,r,(.0,-s.dim[6]*.50,.02),bev=.04); stag(r,plain('#1c1420',.4),(0,-s.dim[6]*.50-.07,.0),.34)
        ring_band(s.b['H'],s.dim[7],.40,g_,.035,spikes=10,h=.30,jew=plain('#8c1c2c',.1),tilt=0)
    def o_folk(s,c,c2,sk):
        s.legs(cloth('#43372d'),leather('#4b2f1f'),strap=False); w,d,h=s.dim[3]; s.torso(c,flaps=.4,buckle=False); s.arms(c2,sk); box('yo',(w*.6,d*1.03,.09),c2,s.b['T'],(0,0,h),bev=.03); box('vn',(w*.22,.05,h*.5),c2,s.b['T'],(0,-d*.5,h*.72),bev=.02)
    # ---- posing: angles in degrees, forward swing of a limb is negative x
    def put(s,x,y,rz=0,z=0): s.pos=(x,y,z); s.rz=rz
    REC=None; avg=None # see smooth() in scene.py
    def pose(s,t,face=None,plant=True,hop=0,wind=.15,sway=0,seed=0,**k):
        b=s.b; a=seed+sum(map(ord,s.who))*.7; W=lambda w,o=0: math.sin(t*w+a+o); br=W(2.6); q=dict(T=(0,0,0),N=(0,0,0),shR=(4,5,0),shL=(4,-5,0),elR=-10,elL=-10,hiR=(0,2,0),hiL=(0,-2,0),knR=2,knL=2,handR=(0,0,0),handL=(0,0,0)); q.update(k); st={}
        idle=dict(T=(.9*br,.9*W(.9),1.4*W(.63,2)),N=(-.6*br+.9*W(1.3,1),1.3*W(.8,3),1.8*W(.55,4)),shR=(1.3*W(2.6,-.6),.8*W(1.1),0),shL=(1.3*W(2.6,-.8),.8*W(1.1,2),0)) # nobody ever stands frozen
        for n,v in q.items():
            if n in b: v=v if isinstance(v,(tuple,list)) else (v,0,0); st[n]=tuple(D(x+y) for x,y in zip(v,idle.get(n,(0,0,0))))
        lu,ll=s.dim[:2]; dep=max(lu*math.cos(D(q['hi'+c][0]))*math.cos(D(q['hi'+c][1]))+ll*math.cos(D(q['hi'+c][0]+(q['kn'+c] if not isinstance(q['kn'+c],tuple) else q['kn'+c][0]))) for c in 'RL'); hz=q.get('hipz',dep if plant else lu+ll)+hop
        st['@hip']=(q.get('hx',0),q.get('hy',0),hz); st['hip']=tuple(D(x) for x in q.get('hip',(0,0,0))); st['@root']=tuple(s.pos); st['root']=tuple(D(x) for x in q.get('root',(0,0,s.rz)))
        if P.REC is not None: P.REC[s]=st; return
        for n,v in(s.avg or st).items():
            if n[0]=='@': b[n[1:]].location=v
            else: b[n].rotation_euler=v
        for i,f in enumerate(s.flags): f(t+seed,wind,sway)
        if s.skirt: s.skirt(sway,t)
        if face: s.face=face
    def look(s,f):
        if f not in IM: IM[f]=bpy.data.images.load(os.path.join(HERE,'f',f+'.png'))
        s.tex.image=IM[f]
    def bones(s): return list(s.b.values())
def walk(ph,a=26,arm=22): s=math.sin(ph); c_=math.cos(ph); return dict(hiR=(-a*s,2,0),hiL=(a*s,-2,0),knR=max(0,a*1.1*c_)+4,knL=max(0,-a*1.1*c_)+4,shR=(arm*s,6,0),shL=(-arm*s,-6,0),elR=-22-12*s,elL=-22+12*s,T=(4,0,-5*s),N=(0,0,4*s))
SKIN=SKINS
def rook(age):
    red=hairm('#7c3114')
    if age=='kid': return P('rk','kid',SKIN['rook'],'kidrook',hair=lambda H,hd:hair_short(H,hd,red,5,n0=40,wd=(.06,.12),messy=1.5,fr=60,side=96,back=112,lift0=.04))
    if age=='teen': return P('rt','teen',SKIN['rook'],'ranger','#2b4a5c',hair=lambda H,hd:hair_short(H,hd,red,6,messy=1.2))
    if age=='fat': return P('rf','fat',SKIN['rook'],'fat',hair=lambda H,hd:(hair_short(H,hd,hairm('#5e2813'),8,messy=1.6,fr=62,side=118,back=142,wd=(.06,.12)),beard(H,hd,hairm('#6b2c14'),4,lon=.34,n=90)))
    return P('ra','hero',SKIN['rook'],age,hair=lambda H,hd:hair_short(H,hd,red,7))
# Rook from episode 2 to 7 (Neel, Dec 28 2026: his physique gets better in every episode, always the tallest, broad shoulders)
# legs, torso, arms, scale; waist = how narrow the bottom of the torso is
BUILD={2:dict(d=(.92,1.05,.90,(2.06,1.22,1.90),.92,.90,.86,(.68,.63,.65),.452),waist=.96),3:dict(d=(.96,1.10,.88,(2.04,1.08,1.94),.94,.92,.88,(.65,.61,.645),.456),waist=.88),4:dict(d=(.99,1.13,.88,(2.12,1.06,1.98),.96,.94,.92,(.63,.59,.635),.462),waist=.80),5:dict(d=(1.00,1.15,.90,(2.22,1.08,2.02),.98,.96,.97,(.63,.59,.635),.470),waist=.75),6:dict(d=(1.02,1.17,.92,(2.34,1.10,2.06),1.0,.98,1.03,(.63,.59,.635),.478),waist=.71),7:dict(d=(1.04,1.20,.94,(2.46,1.12,2.10),1.02,1.0,1.09,(.63,.59,.635),.488),waist=.67)}
def rook_ep(n):
    AGE['b%d'%n]=BUILD[n]['d']; red=hairm('#7c3114' if n>2 else '#6b2c14'); messy=[1.6,1.4,1.2,1.25,1.4,1.6][n-2]
    p=P('ra','b%d'%n,SKIN['rook'],'hero',col=n,hair=lambda H,hd:(hair_short(H,hd,red,7,messy=messy,fr=57+4*max(0,n-4),side=92+7*max(0,n-3),back=118+10*max(0,n-3)),n==2 and beard(H,hd,red,4,lon=.20,n=70))); p.ep=n; return p
def o_hero(s,n,c2,sk):
    w,d,h=s.dim[3]; lu,ll,lw,_,au,al,aw=s.dim[:7]; T=s.b['T']; wa=BUILD[n]['waist']; dark=['#8f8064','#54503f','#2c4663','#26405f','#20344f','#181f33'][n-2]; top=cloth(dark,80); st=metal('#8f97a6' if n<6 else '#4a5166',.3); ed=gold() if n<7 else glowm('#7a3cff',1.5); skin=sk
    s.legs(cloth('#43372d' if n<5 else '#232733'),leather('#4b2f1f' if n<6 else '#1f1a1c'),strap=n<6); at=lambda z: wa+(1-wa)*z # half-width of the V at height z (0..1)
    box('bo',(w,d*.94,h),top,T,(0,0,h/2),bev=.10,taper=wa,seg=6)
    for sg,k in((-1,'R'),(1,'L')):
        a,e,hn=s.b['sh'+k],s.b['el'+k],s.b['hand'+k]
        if n>2: box('pec',(w*.43,.20+.03*n,h*.30),top,T,(sg*w*.215,-d*.44,h*.74),(-7,0,0),bev=.10,seg=6); box('lat',(w*.16,d*.8,h*.5),top,T,(sg*w*(.415+.004*n),.04,h*.64),(0,sg*(9+2.2*n),0),bev=.10,seg=6); box('trap',(w*.30,d*.62,.20+.03*n),top,T,(sg*w*.24,.05,h+.02),(0,sg*14,0),bev=.09,seg=6)
        dl=1.22+.03*n if n>2 else 1.06; box('del',(aw*dl,aw*dl,aw*(.86+.03*n)),skin if n in(3,4) else top,a,(sg*aw*.05,0,-aw*.10),bev=.17,seg=8); box('ua',(aw*.96,aw*1.0,au+aw*.4),skin if n>2 else c2,a,(0,0,-au/2),bev=.09,seg=6)
        if n>2: box('bic',(aw*.80,aw*.46,au*.56),skin,a,(0,-aw*.36,-au*.56),bev=.14,seg=8); box('tri',(aw*.84,aw*.40,au*.60),skin,a,(0,aw*.40,-au*.50),bev=.13,seg=8)
        box('fa',(aw*1.0,aw*1.03,al*.62),skin,e,(0,0,-al*.12),bev=.10,seg=6); box('wr',(aw*1.04,aw*1.06,al*.46),leather('#4b2f1f') if n<5 else st,e,(0,0,-al*.54),bev=.05); [box('ws',(aw*1.08,aw*1.10,.05),ed if n>4 else leather('#35211a'),e,(0,0,-al*z),bev=.02) for z in(.36,.72)]
        box('hn',(aw*.88,aw*.9,aw*.5),skin,hn,(0,.02,0),bev=.1)
        if n==2: box('sl',(aw*1.14,aw*1.16,.22),c2,e,(0,0,.04),bev=.07)
        if n>4 or(n==4 and k=='L'): # shoulder armour, one plate more each episode
            X_,Z_=s.b['sh'+k].location.x,s.b['sh'+k].location.z
            for i in range(min(3,n-3)): R_=sg*(16+7*i); q=dict(bev=.09,seg=5); box('pa',(aw*(1.40+.03*i),aw*1.44,.26),st,T,(X_+sg*(.02+.07*i),0,Z_+.42-.21*i),(0,R_,0),**q); box('pe',(aw*(1.42+.03*i),aw*1.46,.045),ed,T,(X_+sg*(.02+.07*i)-sg*.0,0,Z_+.31-.21*i),(0,R_,0),bev=.012)
    if n==2: box('bel',(w*.86,.42,h*.50),top,T,(0,-d*.40,h*.30),bev=.19,seg=8); [box('stn',(.2,.03,.14),cloth('#6f6040',30),T,(x,-d*.62,h*z),(0,20,0),bev=.012) for x,z in((.35,.3),(-.4,.42))]
    if n>=4:
        for i in range(3):
            for sg in(-1,1): box('ab',(w*at(.12+.17*i)*.20,.09,h*.135),top,T,(sg*w*at(.12+.17*i)*.115,-d*.46*at(.12+.17*i),h*(.17+.165*i)),(-4,0,0),bev=.045,seg=5)
    if n>=6: box('cp',(w*.80,.12,h*.34),st,T,(0,-d*.60-.02*n,h*.75),(-6,0,0),bev=.07,seg=5); box('cpe',(w*.82,.13,.05),ed,T,(0,-d*.61-.02*n,h*.585),(-6,0,0),bev=.015); stag(T,ed,(0,-d*.68-.02*n,h*.66),.95)
    elif n>=3: box('str',(.20,d*1.24+.05*n,2.2),leather(),T,(0,-.02,h*.56),(0,40,0),bev=.035)
    box('be',(w*wa*1.06,d*wa*1.10,.20),leather() if n<7 else leather('#1f1a1c'),T,(0,0,.14),bev=.05); box('bk',(.32,.08,.28),brass() if n<7 else ed,T,(0,-d*wa*.56,.14),bev=.03)
    if n>=3:
        for sg,k in((-1,'R'),(1,'L')): box('fF',(w*wa*.46,.07,.52+.05*n),top,s.b['hi'+k],(sg*.02,-lw*.60,-.20-.02*n),(-5,0,0),bev=.03); box('fe',(w*wa*.465,.08,.05),ed if n>4 else leather(),s.b['hi'+k],(sg*.02,-lw*.62,-.42-.045*n),(-5,0,0),bev=.02)
    if n==7: # magic runs through the seams
        for sg in(-1,1): box('ru',(.05,.05,h*.42),ed,T,(sg*w*.30,-d*.50,h*.28),(0,sg*13,0),bev=.015); [box('rl',(.05,.05,ll*.5),ed,s.b['kn'+k],(0,-lw*.60,-ll*.40),bev=.015) for k in 'RL']
    if n>=5: s.flags.append(flag(T,cloth('#7c2a20' if n<7 else '#8a2420',60),w*(.86 if n<7 else 1.0),[1.9,2.5,3.1][n-5],(0,d*.60,h-.02),rows=24,cols=9,trim=ed))
    scarf(T,(w*.86,d*.98,h),cloth('#9e3325',60),1.0); n<5 and s.flags.append(flag(T,cloth('#9e3325',60),.42,1.3,(-.34,d*.62,h+.06)))
P.o_hero=lambda s,c,c2,sk: o_hero(s,s.ep_,c2,sk)
def bow(H,hd,m,loc,s=1.):
    e=empty('bow',H,loc); e.scale=(s,)*3
    for d in(-1,1): box('lp',(.30,.09,.20),m,e,(d*.17,0,.02),(0,d*-18,d*12),bev=.05,taper=.6); box('tl',(.09,.04,.36),m,e,(d*.08,.0,-.2),(0,d*-16,0),bev=.018)
    box('kn',(.12,.13,.13),m,e,bev=.045); return e
def wren(age):
    bl=hairm('#c79a55'); vi=cloth('#6a3fb5',90)
    if age=='kid':
        p=P('wk','girl',SKIN['wren'],'kiddress','#3f9d8f','#f3e7d0',hair=lambda H,hd:hair_long(H,hd,bl,3,lon=.85,flare=.12)); p.bow=bow(p.b['H'],p.dim[7],vi,(.42,-.38,.62),1.25); return p
    if age=='teen': p=P('wt','maid',SKIN['wren'],'dress','#2c857c','#f0e4cd',hair=lambda H,hd:hair_long(H,hd,bl,4,lon=1.35)); ring_band(p.b['H'],p.dim[7],.36,gold(),.016,tilt=-.05); return p
    p=P('wa','lady',SKIN['wren'],'dress','#1d6f6c','#efe3cc',hair=lambda H,hd:hair_long(H,hd,bl,2)); ring_band(p.b['H'],p.dim[7],.34,gold(),.018,tilt=-.05)
    for i,h in((-2,.09),(-1,.14),(0,.22),(1,.14),(2,.09)): box('sp',(.05,.04,h),gold(),p.b['H'],(i*.13,-.645+.008*i*i,.39+h/2),bev=.015)
    box('cg',(.075,.05,.1),plain('#5a2fae',.08),p.b['H'],(0,-.67,.41),bev=.025); return p
def king(): w=hairm('#d8d4ca'); return P('king','king',SKIN['king'],'king','#6e1f2b',hair=lambda H,hd:(hair_long(H,hd,w,9,lon=.55,n0=50,lay=3),beard(H,hd,w,5,lon=1.0,n=90)))
FOLK=[('fo','man','a','#7a4a2a','#cdbb95','#2a1a12',0),('fg','lady','c','#7d3b4c','#e6d8bf','#6b3a20',1),('fo','man','b','#3f5f3a','#c9b78f','#15100d',0),('fo','man','c','#8a6a2c','#ddd0b2','#8a5a2a',0),('fg','lady','a','#3b5f7d','#e6d8bf','#1f1410',1),('fo','kid','c','#9a4a34','#e0d2b4','#a06a30',0),('fg','girl','b','#a8823a','#efe3cc','#120d0a',1),('fo','man','d','#5a3f6b','#c9b78f','#0f0b09',0)]
def folk(i,who=None,age=None):
    w,a,sk,c,c2,h,g=FOLK[i%8]; return P(who or w,age or a,SKIN[sk],'kiddress' if a=='girl' and g else 'dress' if g else 'folk',c,c2,hair=lambda H,hd:hair_long(H,hd,hairm(h),20+i,lon=.8+.12*(i%4),n0=40,lay=2) if g else hair_short(H,hd,hairm(h),20+i,n0=30,lay=3,wd=(.07,.13),fr=50+3*(i%4)))
# ---------------- props
def sword_wood(parent,L=1.9,ribbon=False):
    w=woodm(); box('gr',(.13,.13,.62),leather('#35211a'),parent,(0,0,0),bev=.05); box('po',(.2,.2,.18),w,parent,(0,0,-.37),bev=.07); box('gu',(.80*L/1.9,.17,.14),w,parent,(0,0,.36),bev=.05); e=.135
    bv=[(-e,-.045,0),(e,-.045,0),(e,.045,0),(-e,.045,0),(-.115,-.04,L),(.115,-.04,L),(.115,.04,L),(-.115,.04,L),(0,-.02,L+.3),(0,.02,L+.3)]; o=obj('bl',bv,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(3,2,1,0),(4,5,8),(6,7,9),(5,6,9,8),(7,4,8,9)],w,parent=parent,loc=(0,0,.42),smooth=False); q=o.modifiers.new('b','BEVEL'); q.width=.025; q.segments=3
    for z,sg in((.7,1),(1.1,-1),(1.5,1)): box('nk',(.05,.12,.03),woodm('#4b2f1a'),parent,(sg*.125,0,z),(0,sg*28,0),bev=.01)
    return ribbon_on(parent) if ribbon else None
def ribbon_on(parent,m=None):
    m=m or cloth('#6a3fb5',90); e=empty('rib',parent,(0,0,.30)); [box('rw',(.19,.19,.07),m,e,(0,0,-.09*i),(0,(-1)**i*8,0),bev=.02) for i in range(3)]; b=bow(e,None,m,(0,-.13,-.06),.95); return e
def sword_steel(parent,L=2.4):
    s=metal('#c9d0dc',.18); g=gold(); box('gr',(.12,.12,.6),leather('#2a1c3c'),parent,bev=.05); box('po',(.22,.16,.2),g,parent,(0,0,-.38),bev=.07); box('gu',(.95,.15,.12),g,parent,(0,0,.35),bev=.045); box('gc',(.2,.2,.18),g,parent,(0,0,.35),bev=.05)
    bv=[(-.14,0,0),(0,-.045,0),(.14,0,0),(0,.045,0),(-.12,0,L),(0,-.035,L),(.12,0,L),(0,.035,L),(0,0,L+.34)]; obj('bl',bv,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(3,2,1,0),(4,5,8),(5,6,8),(6,7,8),(7,4,8)],s,parent=parent,loc=(0,0,.4),smooth=False)
def straw(parent,loc,n,L,spread,seed=0):
    R=np.random.default_rng(seed); V=[];F=[]
    for i in range(n):
        d=np.array([R.normal(0,spread),R.normal(0,spread),R.uniform(-1,-.2)]) if spread<2 else R.normal(size=3); d/=np.linalg.norm(d); a=np.cross(d,[.3,.5,.8]); a/=np.linalg.norm(a); l=L*R.uniform(.5,1.1); p=np.array(loc)+R.normal(0,.05,3); k=len(V); V+=[p-a*.012,p+a*.012,p+d*l+a*.008,p+d*l-a*.008]; F.append((k,k+1,k+2,k+3))
    obj('straw',V,F,M_('straw',lambda: mat('straw','#d2b25e',.8)),smooth=False,parent=parent)
def dummy(wear=0):
    """spinning training dummy: root -> spin -> (body, arms). wear 0 new .. 3 wrecked. Returns dict(root, spin, top)"""
    R=np.random.default_rng(40+wear); r=E(); r.scale=(.42,)*3; w=woodm('#7a5230'); sac=cloth('#a98f5e',38,wr=.45); rope=cloth('#c9b078',40); dk=woodm('#4b2f1a')
    for a in(0,90): box('ft',(2.0,.24,.2),w,r,(0,0,.1),(0,0,a+20),bev=.05); 
    for a in range(4): an=D(a*90+20); box('br',(.16,.16,1.0),w,r,(math.cos(an)*.42,math.sin(an)*.42,.5),(0,-40*(1),math.degrees(an)) if False else (math.degrees(-math.sin(an)*.72) if False else 0,0,0),bev=.03) if False else None
    box('po',(.3,.3,1.75),w,r,(0,0,.95),bev=.06); [box('rp',(.36,.36,.06),rope,r,(0,0,.28+.07*i),(0,(-1)**i*4,0),bev=.02) for i in range(4)]; s=E(r,(0,0,1.75)); top=E(s,(0,0,.55)); k=len
    box('lower',(1.12,.86,.72),sac,s,(0,0,.18),bev=.22,seg=7); box('upper',(1.26,.94,1.15),sac,top,(0,0,.52),bev=.26,seg=7); box('core',(.24,.24,.8),w,top,(0,0,-.05),bev=.05); straw(s,(0,0,-.12),70,.42,.6,3+wear)
    for i in range(5): box('ro',(1.31-.02*abs(i-2),.99,.055),rope,top,(0,0,.18+.17*i),(0,(-1)**i*5,0),bev=.02)
    box('x1',(.95,.05,.09),cloth('#8c2f22',50),top,(0,-.49,.62),(0,45,0),bev=.02); box('x2',(.95,.05,.09),cloth('#8c2f22',50),top,(0,-.50,.62),(0,-45,0),bev=.02); box('arm',(3.7,.2,.2),w,top,(0,.05,.92),(0,2,0),bev=.05)
    for sg in(-1,1): [box('ar',(.07,.26,.26),rope,top,(sg*(1.62+.07*i),.05,.92),(0,0,0),bev=.02) for i in range(3)]; straw(top,(sg*1.84,.05,.92),34,.36,3,9+sg)
    box('ch',(.05,.05,.42),metal('#6b6b70',.4),top,(1.62,.05,.62),bev=.015); box('bag',(.50,.50,.60),leather('#6b4428'),top,(1.62,.05,.16),bev=.2,seg=6); [box('bs',(.52,.52,.05),leather('#35211a'),top,(1.62,.05,.10+.14*i),bev=.02) for i in range(2)]
    sh=E(top,(-1.55,-.16,.86)); box('sd',(.92,.10,1.02),woodm('#8d5f36'),sh,bev=.16,seg=6); box('se',(.98,.07,1.08),metal('#6b6b70',.4),sh,(0,.03,0),bev=.18,seg=6); box('sb',(.26,.16,.26),metal('#8a8a90',.35),sh,(0,-.07,0),bev=.1); [box('sp',(.86,.02,.03),dk,sh,(0,-.055,z),bev=.008) for z in(-.25,.25)]
    h=E(top,(0,-.02,1.52)); box('hs',(.92,.86,.86),sac,h,bev=.3,seg=8); box('nk',(.6,.58,.1),rope,h,(0,0,-.42),bev=.04); bk=E(h,(0,0,.30)); bk.rotation_euler=(D(-4),D(9),0); m=metal('#8d9097',.38); box('bu',(1.02,.98,.62),m,bk,(0,0,.16),bev=.12,taper=1.12,seg=6); box('br1',(1.17,1.13,.08),metal('#6b6b70',.4),bk,(0,0,-.14),bev=.03); [box('dn',(.12,.05,.09),metal('#55565c',.5),bk,(x,-.53,z),(0,20,0),bev=.03) for x,z in((-.2,.2),(.28,.05))]
    ink=plain('#2a1a14',.9)
    for sg in(-1,1): [box('ey',(.22,.03,.05),ink,h,(sg*.21,-.44,.05),(0,a,0),bev=.01) for a in(45,-45)]
    [box('mo',(.12,.03,.045),ink,h,(-.21+.14*i,-.44,-.2),(0,25*(-1)**i,0),bev=.01) for i in range(4)]
    for i in range(wear*4): an=R.uniform(-1,1); box('cut',(R.uniform(.3,.6),.03,.045),plain('#5c4a28',.9),top,(R.uniform(-.3,.3),-.485,R.uniform(.15,.95)),(0,an*50,0),bev=.01); straw(top,(R.uniform(-.4,.4),-.48,R.uniform(.1,.9)),16,.3,3,60+i)
    for i in range(wear): e=E(top,(R.uniform(-.4,.4),-.5,R.uniform(.3,1.0))); e.rotation_euler=(D(R.uniform(-20,10)),0,D(R.uniform(-20,20))); box('as',(.04,.9,.04),w,e,(0,-.42,0),bev=.01); box('fl',(.02,.2,.16),cloth('#c9c0ae',50),e,(0,-.85,0),bev=.005)
    if wear>1: box('pt',(.42,.04,.36),cloth('#5a6b3a',50),top,(.28,-.50,.3),(0,12,0),bev=.02)
    return dict(root=r,spin=s,top=top,head=h)
def tex(name,rep=1.,tint=None,res='1k',rough=1.,bump=1.,proj='box'):
    """scanned surface, box-projected in world space, rep = metres one tile covers"""
    k='tx%s%s%s'%(name,rep,tint)
    def f():
        d=glob.glob(f'{TEX}/polyhaven-textures-*/{name}/*k')[0]; g=lambda s_:(glob.glob(f'{d}/{name}_{s_}_*k.jpg') or [None])[0]; m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; p=n['Principled BSDF']; ge=n.new('ShaderNodeNewGeometry') if proj=='box' else n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/rep,)*3; l.new(ge.outputs['Position'] if proj=='box' else ge.outputs['Object'],mp.inputs[0])
        def im(s_,cs):
            fn=g(s_)
            if not fn: return None
            t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(fn,check_existing=True); t.image.colorspace_settings.name=cs; t.projection='BOX'; t.projection_blend=.15; l.new(mp.outputs[0],t.inputs[0]); return t
        c_=im('diff','sRGB') or im('diffuse','sRGB') or im('col_1','sRGB') or im('col_01','sRGB') or im('coll1','sRGB'); r_=im('rough','Non-Color'); h_=im('disp','Non-Color') or im('height','Non-Color')
        o_=c_.outputs[0]
        if tint: mx=n.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; l.new(o_,mx.inputs[1]); mx.inputs[2].default_value=tuple(min(1,v) for v in tint)+(1,); o_=mx.outputs[0]
        l.new(o_,p.inputs['Base Color']); r_ and l.new(r_.outputs[0],p.inputs['Roughness'])
        if h_: b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.7*bump; b.inputs['Distance'].default_value=.05*rep; l.new(h_.outputs[0],b.inputs['Height']); l.new(b.outputs[0],p.inputs['Normal'])
        return m
    return M_(k,f)
LIBM={}
def scan(name,loc,s=1.,rz=0,rot=None,parent=None):
    if name not in LIBM or LIBM[name][0]!=id(sc):
        f=glob.glob(f'{TEX}/polyhaven-models-*/{name}/1k/{name}_1k.gltf')[0]; old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); new=[o for o in bpy.data.objects if o not in old]; me=[(o.data,o.matrix_world.copy()) for o in new if o.type=='MESH']; [bpy.data.objects.remove(o) for o in new]; LIBM[name]=(id(sc),me)
    e=E(parent,loc); e.rotation_euler=rot or (0,0,D(rz)); e.scale=(s,)*3
    for me,mw in LIBM[name][1]: o=bpy.data.objects.new(name,me); col.objects.link(o); o.parent=e; o.matrix_local=mw
    return e

# ------------------------------------------------------------------ episode 2
AGE['fat2']=(.90,1.04,.91,(2.10,1.20,1.92),.91,.90,.87,(.69,.64,.655),.452) # Rook half way through the training
AGE['brute']=(.80,.92,1.06,(2.72,1.36,1.92),1.02,1.00,1.12,(.66,.62,.60),.432) # Grub: a wall on short legs, still a little lower than Rook
def o_grub(s,c,c2,sk):
    w,d,h=s.dim[3]; T=s.b['T']; lw,aw=s.dim[2],s.dim[6]; s.legs(cloth('#33302e'),leather('#2c1d15')); box('bo',(w,d*.96,h),c,T,(0,0,h/2),bev=.16,seg=6,taper=.86); s.arms(c,sk,roll=True); lt=leather('#4a2d1c'); ir=metal('#6f7078',.4)
    box('ap',(w*.62,.08,h*1.02),lt,T,(0,-d*.50,h*.44),bev=.04); box('ap2',(w*.62,.08,.78),lt,T,(0,-d*.53,-.34),(-6,0,0),bev=.04); box('be',(w*.94,d*1.04,.24),leather('#1f1410'),T,(0,0,.16),bev=.05); box('bk',(.46,.10,.36),ir,T,(0,-d*.57,.16),bev=.05)
    for sg in(-1,1): box('as',(.15,d*1.02,.10),lt,T,(sg*w*.24,0,h+.01),bev=.03); box('fu',(w*.36,d*1.04,.34),M_('gfur',lambda: mat('gfur','#4c4038',.95,bump=.9,bscale=22,noise=.2,sheen=.8)),T,(sg*w*.34,0,h-.03),(0,sg*12,0),bev=.14,seg=6)
    for i in range(6): box('bl',(.22,.05,.30),cloth('#d8caa4',30),T,((i%3-1)*.44+.05*(i//3),-d*.565-.02*(i%2),.72+.40*(i//3)),(0,(-9,6,-4,8,-6,10)[i],0),bev=.01) # unpaid bills pinned on his apron
    for i in range(9): cyl(.055,.05,(sg_:=(i%2*2-1)*0+(-.62+.155*i),-d*.60,.42-.16*math.sin(math.pi*i/8)+.0),ir,parent=T).rotation_euler=(D(90),0,D(20*(-1)**i))
    for k in 'RL': e=s.b['el'+k]; box('br',(aw*1.06,aw*1.08,.34),leather('#241712'),e,(0,0,-s.dim[5]*.52),bev=.05); [box('sp',(.07,.10,.07),ir,e,(aw*.30*j,-aw*.57,-s.dim[5]*.52),bev=.02) for j in(-1,0,1)]; box('kn',(aw*.9,.10,.13),ir,s.b['hand'+k],(0,-aw*.47,.04),bev=.03)
P.o_grub=o_grub
def grub():
    bl=hairm('#1f1715')
    def hr(H,hd): beard(H,hd,bl,12,lon=.72,n=110); [lock_tail(H,hd,bl,sd) for sd in(-1,1)]; box('sc1',(.03,.03,.34),plain('#e2a58a',.5),H,(-hd[0]*.42,-hd[1]*1.01,hd[2]*.62),(0,24,0),bev=.01); [cyl(.075,.03,(sd*hd[0]*1.10,-.02,-.20),gold(),parent=H).__setattr__('rotation_euler',(0,D(90),0)) for sd in(-1,1)]
    return P('gr','brute','#c08462','grub','#5b2f28','#5b2f28',hair=hr)
def lock_tail(H,hd,m,sd): # two braids in the beard
    for i in range(6): box('bd',(.17-.015*i,.16-.012*i,.15),m,H,(sd*.24,-hd[1]*1.12-.02,-hd[2]*1.18-.135*i),(0,0,45 if i%2 else 0),bev=.05)
    box('bt',(.17,.17,.07),gold(),H,(sd*.24,-hd[1]*1.12-.02,-hd[2]*1.18-.62),bev=.02)
def o_tam(s,c,c2,sk):
    """every colour on him is a little washed out: he is fading from the world"""
    w,d,h=s.dim[3]; T=s.b['T']; f=h/1.86; s.legs(cloth('#4b4f55'),leather('#5a5048')); s.torso(c,flaps=.46,trim=metal('#a9adb3',.4)); s.arms(c2,sk,wrist=leather('#5a5048')); ck=cloth('#7f8a90',46); si=metal('#b9bdc4',.3)
    box('vn',(w*.24,.05,h*.46),c2,T,(0,-d*.5,h*.76),bev=.02); [box('lc',(.24,.035,.035),leather('#5a5048'),T,(0,-d*.53,h-.16-.15*i),(0,24*(-1)**i,0),bev=.012) for i in range(3)]; box('sx',(.13,d*1.08,2.0*f),leather('#5a5048'),T,(0,0,h*.55),(0,-40,0),bev=.03); box('bag',(.46,.26,.42),leather('#6b5f54'),T,(w*.47,-d*.30,-.02),bev=.08); box('bagf',(.48,.28,.20),leather('#5a5048'),T,(w*.47,-d*.30,.13),bev=.05)
    box('hood',(w*.98,d*.62,.40),ck,T,(0,d*.40,h+.02),(14,0,0),bev=.17,seg=6)
    for sg in(-1,1): box('cw',(w*.34,d*1.10,.15),ck,T,(sg*w*.35,.03,h+.01),(0,sg*11,0),bev=.07,seg=5); box('cf',(w*.17,.10,h*.34),ck,T,(sg*w*.38,-d*.53,h*.84),(0,sg*-12,0),bev=.04)
    cyl(.13,.06,(-w*.20,-d*.60,h*.93),si,parent=T).rotation_euler=(D(90),0,0); s.flags.append(flag(T,ck,w*1.02,2.7,(0,d*.60,h-.02),rows=24,cols=9))
P.o_tam=o_tam
def tam(): return P('tm','man','#e6bd9f','tam','#66747c','#c9c6bd',hair=lambda H,hd:hair_short(H,hd,hairm('#8d8272'),51,n0=42,lay=5,messy=1.35,fr=60,side=100,back=124,lift0=.03))
def o_sable(s,c,c2,sk):
    w,d,h=s.dim[3]; T=s.b['T']; f=h/1.62; blk=leather('#1c1718'); rd=c; g_=metal('#c0703a',.3); s.legs(cloth('#231d20'),blk); box('bo',(w,d,h),blk,T,(0,0,h/2),bev=.08,taper=.80); s.arms(rd,leather('#241c1c'),wrist=blk); aw=s.dim[6]
    for sg in(-1,1): box('co',(w*.36,.09,h*.96),rd,T,(sg*w*.30,-d*.50,h*.50),(0,sg*4,0),bev=.04); box('cs',(.09,d*1.02,h*.98),rd,T,(sg*w*.49,0,h*.50),(0,sg*5,0),bev=.04); box('ct',(.05,.10,h*.96),g_,T,(sg*w*.13,-d*.52,h*.50),(0,sg*4,0),bev=.015); box('sk1',(w*.42,.08,1.15),rd,s.b['hi'+('R' if sg<0 else 'L')],(sg*w*.06,-d*.40,-.50),(-6,0,0),bev=.03); box('lap',(w*.22,.10,h*.30),rd,T,(sg*w*.24,-d*.56,h*.88),(0,sg*28,0),bev=.03)
    box('cb',(w*1.0,.10,h),rd,T,(0,d*.50,h*.50),bev=.04); s.flags.append(flag(T,rd,w*1.05,1.9,(0,d*.54,.30),trim=g_)); [box('blt',(w*.93,d*1.08,.10),blk,T,(0,0,.12+.20*i),(0,(-1)**i*5,0),bev=.03) for i in range(2)]; box('bk',(.24,.08,.22),g_,T,(0,-d*.56,.14),bev=.03)
    for i in range(3): cyl(.055,.20,(-.34+.13*i,-d*.60,.34),plain('#5a1d14',.2),parent=T)
    for sg,k in((-1,'R'),(1,'L')):
        for i in range(2): box('pa',(aw*(1.42-.1*i),aw*(1.42-.1*i),.17),blk,s.b['sh'+k],(sg*.03,0,.20-.15*i),(0,sg*-10,0),bev=.07,seg=5)
    box('chok',(.50,.50,.12),blk,s.b['N'],(0,-.01,.02),bev=.04)
P.o_sable=o_sable
def sable():
    def hr(H,hd): hair_long(H,hd,hairm('#17100f'),61,lon=1.25,n0=60,lay=3,flare=.10); hair_long(H,[a*1.02 for a in hd],hairm('#7d1f12'),62,lon=1.45,n0=20,lay=1,flare=.13); ring_band(H,hd,.36,metal('#c0703a',.3),.020,tilt=.0)
    return P('sa','lady','#d9a27e','sable','#6b1c18','#241c1c',hair=hr)
def rook_mid(): return P('rf','fat2',SKIN['rook'],'fat',hair=lambda H,hd:(hair_short(H,hd,hairm('#6b2c14'),8,messy=1.4,fr=60,side=106,back=132,wd=(.06,.11)),beard(H,hd,hairm('#6b2c14'),4,lon=.24,n=80)))
