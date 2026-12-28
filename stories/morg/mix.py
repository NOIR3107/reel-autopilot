exec(open('../kit/mixkit.py').read())
def boom(t,g=1.,p=0.): at(t,sub(.9*g),wet=.2); at(t,R('distant-bass-boom',.35*g),R('groundhit',.4*g),pan=p)
def metal(t,g=.3,r=1.,p=0.): at(t,R('bfh1_metal_hit_03',g,None,r),pan=p); at(t,R('impactBell_heavy_001',g*.35,None,1.3*r),pan=p)
def wind(a,b,g=.16): bed(S('wind-2'),a,b,g,1.); bed(S('wind-1'),a,b,g*.6,.8)
def roar(t,k=1,g=.6,r=.75,p=0.,d=None): at(t,R(f'sfx/roar-{k}',g,d,r),wet=.35,pan=p)
def growl(a,b,g=.16): bed('creature_monster_02',a,b,g,.6); bed('fire_loop',a,b,g*.6,.8)
def bells(t,g=.3,n=3,r=.8): [at(t+.16*i,R('bell_01' if i%2 else 'impactBell_heavy_003',g*(1-.2*i),None,r*(1+.12*(i%3))),pan=(-.6,.6,-.3,.3)[i%4],wet=.4) for i in range(n)]
def wreck(t,g=1.,p=0.): boom(t,1.1*g,p); at(t,R('bfh1_wood_breaking_02',.55*g,None,.85),R('bfh1_rock_breaking_01',.5*g,None,.8),pan=p); [at(t+.07+.09*i,R(['bfh1_rock_falling_01','wood_falling_02','bfh1_rock_falling_04','bfh1_glass_breaking_02','wood_falling_04','bfh1_rock_falling_06'][i%6],(.36-.035*i)*g,None,.8+.06*i),pan=float(rg.uniform(-.7,.7))) for i in range(8)]
def cheer(a,b,g=.4,o=0.): bed('sfx/crowd.ogg',a,b,g,1.,o,.18); bed(S('crowd-1'),a,b,g*.7,1.12,1.+o,.18)
def shing(t,g=.5,r=1.,p=0.): at(t,R('sword-1',g,None,r),R('fast-metal-whoosh',g*.6),pan=p)
def magic(t,g=.35,r=1.): at(t,R('magic-shimmer-burst',g,None,r),R('big-sparkle-26',g*.7),wet=.4)
def feet(a,b,g=.2,dt=.09): [at(t,R(f'hard-footstep{1+i%4}',g*float(rg.uniform(.6,1)),None,float(rg.uniform(.8,1.2))),pan=float(rg.uniform(-.8,.8))) for i,t in enumerate(np.arange(a,b,dt))]
BT=.36 # the bite
# he eats a town
z=Z['eat']; c=z+Q['eat'][0]; roar(z,2,.5,.8,d=.5); wreck(z+BT,1.25); at(z+BT-.01,R('sfx/eat-1',.55,None,.6),R('explosion-2',.3)); [at(z+BT+.5+.37*i,R(f'sfx/eat-{1+i%3}',.26-.03*i,None,.62),R('bfh1_rock_hit_01',.14,None,.8)) for i in range(4)]; bells(z+BT+.25,.26,4); bells(z+1.75,.13,2,.9); growl(z+1.,E['eat'],.1); at(c+.12,R('bell_01',.55,None,.62),R('impactBell_heavy_004',.4,None,.7),wet=.5); boom(c+.13,.6)
# he wants yours
z=Z['yours']; a=z+Q['yours'][0]; growl(z,E['yours'],.18); [at(z+.1+.55*k,sub(.4),wet=.1) for k in range(3)]; boom(a+.33,1.); at(a+.3,R('spell_fire_03',.35,None,.7)); roar(E['yours']-.5,1,.85,.72); at(E['yours']-.5,air(.5,300,2200,.5))
# everyone runs, the fist lands
z=Z['run']; [at(z+t,R(k,g,None,r),pan=p) for t,k,g,r,p in((.0,'scream-1',.26,1.,-.5),(.12,'scream-3',.22,1.05,.5),(.5,'scream_01',.2,1.,.2),(.8,'scream-5',.18,1.,-.3))]; feet(z,E['run'],.24,.06); wreck(z+.34,1.,.5); growl(z,E['run'],.12)
# one boy stands
z=Z['stand']; a,b=[z+q for q in Q['stand']]; boom(z+.03,.5); wind(z,E['stand'],.24); growl(z,E['stand'],.09); at(z+.2,R('np_cloth3',.24)); at(z+1.1,R('np_cloth2',.2)); at(b-.32,air(.35,500,1800,.35)); at(b+.34,R('bfh1_metal_hit_01',.32,None,1.5)); at(b+.55,R('bfh1_metal_hit_01',.26,None,1.9)); at(b+.68,R('bfh1_metal_hit_01',.14,None,2.1))
# he laughs, he bends down
z=Z['laugh']; a,b=[z+q for q in Q['laugh']]; at(z+.05,R('laugh-2',.62,1.25,.52),wet=.4); at(z+.05,R('creature_monster_01',.3,1.2,.62),wet=.3); [boom(z+.2+.22*k,.35) for k in range(4)]; bells(z+.3,.16,4,.9); growl(a-.1,E['laugh'],.14); boom(a+.02,.5); boom(b+.05,.7)
# light, and an army
z=Z['rise']; a,b=[z+q for q in Q['rise']]; at(z+.06,air(.25,500,3000,.5)); shing(z+.24,.55); magic(z+.28,.5); boom(z+.28,.9); [at(a-.1+.13*r,R('magical-appearance-poof',.26-.012*r,None,.85+.05*r),R('bfh1_metal_hit_03',.09,None,1.2+.05*r),pan=(-.5,.5)[r%2],wet=.3) for r in range(9)]; boom(b+.35,.8); at(b+.35,R('bfh1_wood_hit_02',.4,None,.7)); cheer(b+.3,E['rise']+.1,.24)
# 246, and they charge
z=Z['charge']; a,b=[z+q for q in Q['charge']]; boom(z+.22,1.); metal(z+.23,.4,.7); bed(S('crowd-1'),z,b,.12); go=b-.3; cheer(b+.1,E['charge']+.1,.55,1.); feet(go,E['charge'],.3,.035); shing(b+.35,.4,1.1); boom(b+.35,1.); [boom(b+.6+.17*k,.4) for k in range(4)]
# they climb, they hit, the horn comes off
z=Z['climb']; a,b=[z+q for q in Q['climb']]; bed('crowd',z,E['climb'],.2,1.,3.); growl(z,E['climb'],.16); [at(z+.1+.13*k,R('fast-cloth-swish',.12,None,1.+.05*k),pan=float(rg.uniform(-.6,.6))) for k in range(9)]; [(at(a+q,R('explosion-3',.26),R('bfh1_metal_hit_03',.3,None,.9+.1*i),pan=p),boom(a+q,.5,p)) for i,(q,p) in enumerate(((.02,-.4),(.22,.4),(.45,-.1),(.62,.5)))]; roar(a+.3,3,.34,.8); at(b-.3,air(.35,400,3500,.6)); shing(b-.03,.95,.9,.4); boom(b+.05,1.2); at(b+.06,R('bfh1_wood_breaking_03',.6,None,.7),R('bfh1_rock_breaking_02',.4)); roar(b+.28,4,.8,.7); cheer(b+.3,E['climb'],.5,2.); bells(b+.3,.3,3,1.1)
# silence, a smile
z=Z['smile']; a=z+Q['smile'][0]; growl(z,E['smile'],.1); [at(z+.15+.6*k,sub(.5),wet=.05) for k in range(5)]; at(a-.35,R('stone_door',.3,.7,.6)); at(a+.33,R('creature_monster_03',.36,None,.6),wet=.4)
# one swing
z=Z['swing']; a,b=[z+q for q in Q['swing']]; bed(S('crowd-1'),z,a-.3,.12); at(z+.35,R('gasp1',.3)); at(a-.22,air(.55,180,900,1.)); at(a-.2,R('super-slow-whoosh',.6,None,.8)); boom(a+.05,1.3); at(a+.08,R('explosion-1',.45),R('glass-breaking-2',.35)); [at(a+.1+.05*k,R(f'scream-{1+k%6}',.13,.5,1.2),R('bfh1_metal_hit_03',.12,None,1.1+.08*k),pan=.8-.2*k) for k in range(8)]; [at(a+.35+.08*k,R('sparkle-1',.16,None,1.2-.05*k),pan=float(rg.uniform(-.6,.6))) for k in range(7)]; wind(b-.3,E['swing'],.22); growl(b-.2,E['swing'],.1)
# Ash is on his knees
z=Z['kneel']; a,b=[z+q for q in Q['kneel']]; wind(z,E['kneel'],.26); at(z+.02,R('bfh1_metal_hit_01',.3,None,.8)); [at(z+.2+.85*k,sub(.34),wet=.05) for k in range(5)]; at(z+.8,R('distant-star-sparkle',.2)); growl(z,E['kneel'],.05)
# five hundred: fire
z=Z['fire']; a,b=[z+q for q in Q['fire']]; at(z+.03,air(.2,500,2500,.4)); boom(a+.02,1.); metal(a+.03,.42,.7); at(b-.1,air(.2,400,2500,.4)); at(b+.05,R('flame-thrower',.55,None,.9),R('spell_fire_01',.5,None,.8)); boom(b+.35,1.); bed('fire_loop',b+.05,E['fire']+.05,.5)
# one thousand: he falls
z=Z['fall']; a,b=[z+q for q in Q['fall']]; bed('fire_loop',z,E['fall'],.2); boom(a+.02,1.); metal(a+.03,.42,.7); roar(b-.2,5,.7,.68); L_=b-.12+.62; at(b-.1,air(.6,900,200,.6)); boom(L_,1.5); wreck(L_+.02,1.2); bells(L_+.05,.35,4,.7); cheer(L_+.05,E['fall']+.1,.7,3.)
# the next town
z=Z['follow']; a,b=[z+q for q in Q['follow']]; wind(z,E['follow'],.2); boom(z+.98,.7); growl(z+.95,E['follow'],.16); [boom(z+t,.4) for t in(1.45,1.9)]; bells(z+1.,.14,3,.8); roar(E['follow']-.75,2,.55,.8)
finish(hits=[Z['eat']+BT,Z['yours']+Q['yours'][0]+.33,Z['run']+.34,Z['rise']+.28,Z['charge']+.22,Z['climb']+Q['climb'][1]+.05,Z['swing']+Q['swing'][0]+.05,Z['fire']+Q['fire'][1]+.35,Z['fall']+Q['fall'][1]+.5],
 music=[(0,.9),(Z['stand']-.02,.9),(Z['stand']+.1,.35),(Z['laugh'],.4),(Z['rise']-.05,.2),(Z['rise']+.28,1.),(Z['charge'],1.1),(Z['charge']+Q['charge'][1]+.3,1.5),(E['climb']-.05,1.4),(Z['smile']+.02,.0),(Z['swing'],.0),(Z['swing']+Q['swing'][0],.0),(Z['kneel'],.0),(Z['fire']-.1,.1),(Z['fire']+Q['fire'][0],.9),(E['fall'],1.35),(Z['follow']-.05,.15),(Z['follow']+.8,.5),(E['follow'],.8)],track='chase')
