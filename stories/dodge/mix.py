import sys; sys.path.insert(0,'.'); from plan import P as PL
exec(open('../kit/mixkit.py').read())
SD={'R':.6,'L':-.6,'D':0.}
def boom(t,g=1.,p=0.): at(t,sub(.9*g),wet=.2); at(t,R('distant-bass-boom',.35*g),R('groundhit',.4*g),pan=p)
def roar(t,k=1,g=.6,r=.75,p=0.,d=None): at(t,R(f'sfx/roar-{k}',g,d,r),wet=.35,pan=p)
def growl(a,b,g=.16): bed('creature_monster_02',a,b,g,.6)
def slam(t,k,p,g=1.):
    boom(t,.85*g,p*.5)
    if k=='house': at(t,R('bfh1_wood_breaking_02',.4*g,None,.85),R('bfh1_rock_breaking_01',.3*g,None,.9),pan=p)
    elif k=='hand': at(t,R('bfh1_rock_hit_01',.5*g,None,.7),R('stone_door',.25*g,.5,.7),pan=p)
    else: at(t,R('bfh1_wood_hit_02',.4*g,None,.6),pan=p); [at(t+.03+.11*i,R('impactBell_heavy_003',.16*g,None,.9+.1*i),pan=(-.4,.1,.5)[i],wet=.3) for i in range(3)]
# the beat, 120 a minute: every dodge lands on it
def kick(t,g=.8): e=T_(.32); at(t,g*np.sin(P*(46*e+9*(1-np.exp(-e*30))))*np.exp(-e*11),wet=.02)
def clap(t,g=.3): e=T_(.2); x=hp(rg.normal(size=len(e)),900)*np.exp(-e*26); at(t,g*x*.5,wet=.12)
def hat(t,g=.1,p=0.): e=T_(.05); at(t,g*hp(rg.normal(size=len(e)),7000)*np.exp(-e*85),pan=p,wet=.02)
def tom(t,f,g=.4,p=0.): e=T_(.36); at(t,g*np.sin(P*(f*e+6*(1-np.exp(-e*22))))*np.exp(-e*10),pan=p,wet=.12)
def bass(t,f,d=.23,g=.2): e=T_(d); x=sum(np.sin(P*f*k*e)/k for k in(1,2,3,4,5)); at(t,g*lp(x,520)*np.minimum(1,e*200)*np.minimum(1,(d-e)*60),wet=.0)
for b in np.arange(1.,25.25,.5): # beats
    lv=1 if b<7.25 else 2 if b<13.5 else 3 if b<21 else 4
    if 13.5<b<14.5: tom(b,70,.5); tom(b+.25,60,.4); continue
    kick(b,.75); (clap(b,.26) if int(round(b*2))%2 else None)
    for k in range(2 if lv==1 else 4): hat(b+k*(.25 if lv==1 else .125),.09 if k%2 else .06,.3)
    f=55*2**([0,0,3,0,-2,0,5,3][int(round(b*2))%8]/12); bass(b,f); bass(b+.25,f*(2 if lv>2 else 1),.2,.16)
    if lv>=3: tom(b+.375,110,.26,-.4); tom(b+.25,90,.24,.4)
    if lv==4: kick(b+.25,.55); clap(b+.25,.14)
for t in(6.75,13.,20.5): [tom(t+.125*k,130-14*k,.4,-.5+.3*k) for k in range(4)]; at(t,air(.5,300,3600,.4))
# steps and breath
for i,t in enumerate(np.arange(1.15,26.2,.25)): at(t,R(f'hard-footstep{1+i%4}',.16,None,1.+.05*(i%3)),pan=.15*(-1)**i)
for i,(T,m,k,call,sw) in enumerate(PL): # each thing falls, slides, goes past your ear
    t0=T-(1.3 if T<7.5 else 1.22 if T<21 else 1.); p=-SD[m] if not sw else SD[m]; slam(t0,k,p,1. if T<21 else .62); at(T-.16,air(.32,350,2600,.55),pan=-SD[m]); at(T-.05,R('fast-cloth-swish',.3,None,.8),pan=-SD[m])
    if sw: at(T-.86,R('stone_door',.4,.5,.8),R('super-slow-whoosh',.3,.6,1.4),pan=0); boom(T-.56,.5,-SD[m])
    at(T,R('sparkle-1',.1,None,1.2),pan=0) if T<21 else None
# he is behind you
roar(0.,1,.9,.75,d=1.2); boom(.02,1.1); growl(0,1.2,.2); at(.86,air(.35,300,2400,.6)); roar(13.62,3,.75,.75,d=1.); at(13.6,air(.3,300,2400,.5)); at(14.4,air(.3,300,2400,.5)); boom(13.66,1.); [growl(a,a+1.1,.1) for a in(5.2,10.2,18.2,22.4)]
# safe, for one second
at(25.35,R('success_jingle' if any('success_jingle' in f for f in FILES) else 'big-sparkle-26',.35)); bed('sfx/crowd.ogg',25.4,26.95,.3,1.,2.); at(25.5,R('magic-shimmer-burst',.3)); [at(a,sub(.5),wet=.05) for a in(26.3,26.6)]
boom(26.95,1.6); at(26.95,R('explosion-2',.55),R('bfh1_rock_breaking_01',.6,None,.8),R('bfh1_wood_breaking_02',.5,None,.8)); [at(27.+.08*i,R(['bfh1_rock_falling_01','wood_falling_02','bfh1_rock_falling_04'][i%3],.3-.03*i,None,.85),pan=(-.6,.6)[i%2]) for i in range(7)]; growl(26.98,28.2,.24); roar(27.98,4,.5,.8,d=.3); at(28.2,R('sfx/eat-1',.9,None,.55)); boom(28.21,1.4)
growl(28.35,30.9,.13); [at(a,sub(.45),wet=.05) for a in(28.5,29.,29.5,30.,30.4)]; roar(30.5,2,.5,.8,d=.4)
finish(hits=[0.02,26.95,28.2]+[p[0]-(1.3 if p[0]<7.5 else 1.22 if p[0]<21 else 1.) for p in PL if p[0]<21],music=[(0,.0),(31,.0)],track='chase')
