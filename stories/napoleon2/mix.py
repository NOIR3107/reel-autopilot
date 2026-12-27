exec(open('../kit/mixkit.py').read())
NEAR|={'crown','king','paris','name','one'}; TB='train-brake/sfx/'; FILES+=glob.glob('/home/claude/stories/train-brake/sfx/*.mp3')
D=lambda k:f'np_drum-{k}'; bpm=112; bt=60/bpm
def drums(a,b,g=.2,busy=1): # a military march on real drums
    k=0; t=a
    while t<b-.05:
        at(t,R(D(4),g*1.15,None,.7) if k%4==0 else R(D(1),g*.75,None,1.),wet=.4); 
        if busy and k%4 in(1,3): [at(t+bt/2+q*bt/6,R(D(1),g*(.35+.12*q),None,1.12),wet=.3) for q in range(3)]
        k+=1; t+=bt/ (1 if not busy else 1)
def clack(t,g=.4,n=4,pan=None): [at(t+.018*i,R(f'np_reload-{1+(i*2)%4}' if i%4!=1 else 'np_reload-4',g*(1-.1*i),None,.9+.07*i),pan=float(rg.uniform(-.7,.7)) if pan is None else pan) for i in range(n)]
MUD=iter(range(10**6))
def squelch(t,g=.25,pan=0.): k=next(MUD); at(t,R('mud_%02d'%(1+k*5%24),g*1.2,.4,.92+.05*(k%3)),R(TB+'squish-1',g*.22,.2,.85),pan=pan)
def steps(a,b,dt=.33,g=.22,k=squelch): [k(t,g*(1 if i%2 else .85),.15*(-1)**i) for i,t in enumerate(np.arange(a,b,dt))]
def cheer(a,b,g=.4,o=0.): bed('sfx/crowd.ogg',a,b,g,1.,o,.18); bed(S('crowd-1'),a,b,g*.7,1.12,1.+o,.18)
def wind(a,b,g=.16): bed(S('wind-2'),a,b,g,1.); bed(S('wind-1'),a,b,g*.6,.8)
def boom(t,g=1.,p=0.): at(t,sub(.9*g),wet=.2); at(t,R('distant-bass-boom',.35*g),R('groundhit',.4*g),pan=p)
def metal(t,g=.3,r=1.,p=0.): at(t,R('bfh1_metal_hit_03',g,None,r),pan=p); at(t,R('impactBell_heavy_001',g*.35,None,1.3*r),pan=p)
def gulls(t,g=.2,p=.5): at(t,R('np_seagull-1',g,None,1.),pan=p)
# five golden statues slam down on the winners' stand, then wake up
z=Z['intro']; Qi=Q['intro']; NEAR|={'intro'}
for j,a in enumerate(Qi[:5]): g=(1.25,.7,.75,.8,.9)[j]; boom(z+a,g,(-.4,.4,-.4,.4,0)[j]); at(z+a,R('bfh1_rock_hit_01',.42*g,None,.85+.05*j),pan=(-.4,.4,-.4,.4,0)[j]); metal(z+a+.01,(.55 if j==0 else .22),.7+.08*j,(-.4,.4,-.4,.4,0)[j])
metal(z+Qi[0],.6,1.15); at(z+Qi[4]+.02,R('np_cloth3',.4),R('fast-cloth-swish',.3)); W=z+Qi[5]; at(W-.5,air(.5,400,2600,.45)); at(W+.12,R('big-sparkle-26',.42)); boom(W+.1,.8); cheer(W+.12,E['intro']+.25,.34,2.)
# number five drops beside him
z=Z['five']; a=z+Q['five'][0]; at(a-.3,air(.3,2400,500,.5)); boom(a,1.); metal(a+.01,.42,.7,.4); [squelch(a+.05+.09*k,.4,.3*(-1)**k) for k in range(3)]; at(a+.02,R('gasp1',.22),pan=-.3); steps(a+.5,E['five'],.33,.2)
# a wall of guns
z=Z['wall']; wind(Z['five'],E['wall'],.15); boom(z+.13,1.25); metal(z+.13,.7,.8); metal(z+.145,.5,1.15,.4); at(z+.13,R('bfh1_wood_hit_01' if any('bfh1_wood_hit_01' in f for f in FILES) else 'bfh1_metal_hit_01',.7)); clack(z+.13,.75,7); clack(z+.8,.42,5); at(z+.83,R('bfh1_metal_hit_01',.2)); w=z+Q['wall'][0]; at(w-.5,air(.8,300,1100,.5)); boom(w,.5); steps(w-.1,E['wall'],.33,.34); clack(z+1.62,.25,3)
# the crown
z=Z['crown']; a=z+Q['crown'][0]; at(z,air(.35,500,1800,.45)); at(a,R(TB+'pop-2',.4,None,.9)); metal(a+.02,.18,2.2); at(a+.03,R('gasp1',.28,None,1.15),pan=-.3); at(a+.25,air(.35,700,2200,.35)); metal(a+.62,.2,1.9,.4); at(a+.66,R(S('laugh-1'),.28,1.,.9),pan=.4)
# the tiny island
z=Z['island']; a,b=[z+q for q in Q['island']]; bed(S('ocean_wave-1'),z,E['island'],.34,1.); bed(S('water_flow-2'),z,E['island'],.08); wind(z,E['island'],.1); gulls(z+.12,.22,.5); gulls(z+1.95,.16,-.5); at(a-.3,air(.8,1500,350,.45)); splash(z+1.35,.22,.4); splash(z+2.3,.2,-.4); at(b-1.,R('fast-cloth-whoosh',.22),pan=-.6); at(b-.45,air(.45,500,2300,.4),pan=-.3); at(b,R(TB+'slap-1',.6),R('np_cloth1',.3)); at(b+.12,R('np_cloth2',.25)); at(b+.36,R('np_cloth4',.22))
# the boat
z=Z['boat']; b=z+Q['boat'][0]; river(z,E['boat'],.5); wind(z,E['boat'],.3); [splash(z+t,.3,p) for t,p in((.1,-.4),(.75,.4),(1.2,-.3))]; at(z+.05,R('creak1',.3)); at(z+1.,R('creak2',.26)); at(z+.3,R('np_cloth3',.22,None,.7)); splash(b,.75,0,2,.8); boom(b,.8); splash(b+.12,.5,.4); drums(z+.02,E['boat'],.2)
# the road block
z=Z['road']; a=z+Q['road'][0]; drums(z,a-.05,.26); steps(z+.03,a-.15,.167,.24); steps(z+.08,a-.15,.167,.16); wind(z,E['road'],.12); at(a-.24,R('creak3',.25,.24),air(.24,400,1500,.4)); boom(a+.02,1.); at(a+.02,R('bfh1_wood_hit_02',.5)); metal(a+.03,.2,.8); clack(a+.3,.42,6)
# alone
z=Z['alone']; a=z+Q['alone'][0]; wind(z,E['alone'],.26); [squelch(z+t,.5,p) for t,p in((.12,-.1),(.45,.12),(.79,-.1),(1.1,.1))]; at(a-.14,air(.9,900,250,.4)); boom(a-.1,.45); steps(a+.05,E['alone'],.33,.16); bed('tornado',a-.1,E['alone'],.07,.7,6.)
# the coat
z=Z['coat']; a,b,c=[z+q for q in Q['coat']]; a+=.18; wind(z,E['coat'],.18); at(z+.1,R('np_cloth1',.3)); at(a-.03,R('fast-cloth-swish',.65),R('np_cloth3',.4)); at(a,air(.35,600,2400,.6)); boom(a+.02,.7); clack(a+.35,.22,3); at(b-.12,air(.3,300,900,.25)); boom(c+.38,.7); clack(c+.55,.2,3)
# nobody shoots
z=Z['quiet']; a,b=[z+q for q in Q['quiet']]; wind(z,E['quiet'],.12); [at(z+.1+k*.62,sub(.42),wet=.05) for k in range(3)]; [at(z+.28+k*.62,sub(.26),wet=.05) for k in range(3)]; [at(z+t,R('np_reload-3',.09,None,1.2),pan=p) for t,p in((.2,-.4),(.55,.4),(.95,-.1))]; at(a+.18,air(.3,900,400,.15)); squelch(a+.72,.4,.2); at(a+.74,R('bfh1_wood_hit_01',.2)); at(b-.24,R(TB+'breath-1',.22))
# long live the emperor, and they join
z=Z['vive']; a=z+Q['vive'][0]; wind(z,E['vive'],.1); boom(z+.05,.6); cheer(a+.15,E['join'],.4); z=Z['join']; drums(z,E['join'],.3); boom(z+.05,.8); [squelch(z+t,.24,p) for t,p in((.1,-.5),(.5,.5),(.95,0))]; at(z+.1,R('np_cloth3',.3,None,.7),pan=-.5); at(z+.9,R('np_cloth1',.25,None,.7),pan=.5)
# the king runs
z=Z['king']; a,b=[z+q for q in Q['king']]; at(z+.35,R(S('laugh-1'),.1,.6,.85)); at(a-.62,R('door_open_01',.4),pan=-.5); at(a-.35,R('door_close_02',.35),pan=-.5); at(a+.05,R('gasp1',.4,None,.9)); at(a,air(.3,500,1900,.35)); at(a+.36,R('bfh1_wood_hit_02',.35)); [at(t,R('impactWood_heavy_00%d'%(i%5),.3,.12,1.2+.1*(i%3)),pan=.1*(-1)**i) for i,t in enumerate(np.arange(b+.1,E['king'],.12))]; at(b+.12,air(.5,400,1500,.4)); metal(b+.85,.3,1.7,-.1); metal(b+1.02 if b+1.02<E['king'] else b+.95,.16,2.1,-.1)
# paris is his
z=Z['paris']; a=z+min(Q['paris'][0],.5); cheer(z,E['paris'],.42,2.); drums(z,E['paris'],.24); at(a-.25,R('fast-cloth-swish',.5),R('np_cloth3',.4,None,.8)); boom(a+.05,.75)
# he crowns himself
z=Z['name']; a=z+Q['name'][0]; at(a-.62,air(.45,400,1300,.3)); metal(a+.02,.26,1.5); at(a+.36,R('big-sparkle-26',.28)); boom(a+.36,.8); cheer(a+.7,E['name'],.2,1.); at(E['name']-.5,air(.5,300,1200,.25))
# who is number one
z=Z['one']; a,b=[z+q for q in Q['one']]; at(a-.02,R('lever-1',.4),R('Click Button 1',.2)); at(a+.02,sub(.4)); at(b+.35,R('np_cloth3',.45),R('fast-cloth-swish',.25),pan=.4); [at(b+.15+.12*k,R('np_cloth2',.18,None,.9+.1*k),pan=.4) for k in range(3)]; at(b+.4,R(S('laugh-2'),.12,.5,.8),pan=.4)
e=E['quiet']; finish(hits=[Z['intro']+Q['intro'][0],Z['intro']+Q['intro'][5]+.1,Z['wall']+.13,Z['five']+Q['five'][0],Z['boat']+Q['boat'][0],Z['road']+Q['road'][0],Z['coat']+Q['coat'][0]+.18,Z['join']+.05],music=[(0,.9),(Z['alone'],.8),(Z['alone']+.8,.35),(Z['coat'],.6),(Z['coat']+1.5,.8),(E['coat']-.3,.7),(Z['quiet']+.1,.0),(Z['join']-.1,.0),(Z['join']+.05,1.3),(E['paris'],1.2),(Z['one']-.1,1.),(Z['one']+.1,.45),(E['one'],.6)],track='chase')
