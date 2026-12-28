exec(open('../kit/mixkit.py').read())
def boom(t,g=1.,p=0.): at(t,sub(.9*g),wet=.2); at(t,R('distant-bass-boom',.35*g),R('groundhit',.4*g),pan=p)
def slam(t,g=1.): boom(t,g); at(t+.01,R('impactSoft_heavy_001',.55*g,None,.6),R('bfh1_wood_hit_02',.35*g,None,.7)); [at(t+.08+.05*i,R('impactSoft_heavy_00%d'%(i%5),.1*g,None,1.6+.1*i),pan=float(rg.uniform(-.7,.7))) for i in range(6)]
def engines(a,b,g=.13): bed('Engine2Loop',a,b,g,1.); bed('Engine1Loop',a,b,g*.8,1.22); bed('Engine2Loop',a,b,g*.5,.72)
def rub(a,b,g=.4): [at(t,R('wood_squeak_0%d'%(1+i%2),g*.35,.17,1.5+.25*(i%3)),R('scratch_00%d'%(1+i%5),g*.6,None,.6),pan=(-.4,.4)[i%2]) for i,t in enumerate(np.arange(a,b,.185))]
def growl(a,b,g=.14): bed('creature_monster_02',a,b,g,.6)
def skid(t,k,g=.35,r=1.,p=0.): at(t,R(f'Skid{k}',g,None,r),pan=p)
end=E['purple']
for a in('hook','red','blue','green','purple','yellow','pink'): engines(Z[a],E[a],.15 if a!='hook' else .11)
# the hook
z=Z['hook']; q=[.18]+Q['hook']; [slam(z+t,1.25 if i in(0,3) else .85) for i,t in enumerate(q)]; skid(z+.2,3,.3,1.,-.5); skid(z+.3,5,.25,1.1,.5); at(z+.1,R('gasp1',.25)); growl(z+.4,E['hook'],.12); [at(z+t-.5,R('super-slow-whoosh',.28,.55,1.2)) for t in q[1:]]
# the hunter
z=Z['meet']; bed('Engine1Loop',z,E['meet'],.07,.7); rub(z,E['meet'],.38); growl(z,E['meet'],.18); at(z+.6,R('whoosh-for-whip-zoom',.4)); boom(z+Q['meet'][0]+.35,.9)
# the tricks
z=Z['red']; at(z+.05,R('Engine2Loop',.45,.9,1.7),R('fast-metal-whoosh',.35)); skid(z+.55,2,.3); 
z=Z['blue']; c=z+Q['blue'][0]; bed(S('water_flow-1'),c,E['blue'],.6,1.3); [splash(c+.05+.3*i,.45,(-.5,.5)[i%2]) for i in range(5)]; skid(c+.4,6,.3,1.,-.4); skid(c+.7,8,.25,1.,.4)
z=Z['green']; c=z+Q['green'][0]; at(c-.32,R('whoosh-for-whip-zoom',.45)); [at(c-.3+.09*i,R('bfh1_wood_hit_01' if i%2 else 'np_cloth2',.16,.2,1.6+.1*i),pan=-.6+.15*i) for i in range(8)]; at(c,R('impactSoft_heavy_002',.5)); at(c+.02,R('np_cloth3',.4)); skid(c+.15,4,.38,.9,-.4)
z=Z['purple']; [(at(z+t,R('teleport-shimmer',.42,.9,1.+.12*i),R('magical-appearance-poof',.4)),boom(z+t,.4)) for i,t in enumerate(Q['purple'])]
z=Z['yellow']; a,b=[z+q for q in Q['yellow']]; [at(a-.1+.2*i,R('cartoon-pop',.3,None,.9+.08*i),pan=(-.5,.5)[i%2]) for i in range(7)]; [at(a+.4+.2*i,R('impactSoft_heavy_003',.14,None,1.8)) for i in range(6)]; at(b-.12,R('popping-squeak',.5)); skid(b-.08,1,.55); skid(b+.35,7,.4,.9,.3); boom(b+.42,.6); at(b+.1,R('scream-1',.14,.8,1.3))
z=Z['pink']; c,d=[z+q for q in Q['pink']]; [slam(z+t,.75) for t in [.5+.62*i for i in range(12)] if t<Q['pink'][0]]; growl(z,d,.16); at(c+.02,R('bubble-1',.5,None,.8),R('cartoon-balloon-pop',.0)); [at(c+.1+.11*i,R('bubble-1-2',.22,None,.8+.07*i)) for i in range(7)]; at(d-.1,air(.9,400,1400,.3)); at(d+1.15,R('cartoon-balloon-pop',.65),R('vocal-bubble-pop',.4)); skid(d+1.2,5,.3)
# brown
z=Z['brown']; c0,c1,c2=[z+q for q in Q['brown']]; bed('Engine2Loop',z,c2,.09,.85); at(z+.9,air(1.6,120,420,.25)); growl(c0-.6,c2,.2); boom(c0-.05,.7); [at(z+t,sub(.4),wet=.05) for t in np.arange(1.,c1-z,.55)]; slam(c2+.0,1.35); rub(c2+.05,E['brown'],.85); bed('Engine2Loop',c2,c2+1.1,.2,1.8); at(c2+.1,R('scream-3',.14,.9,1.2))
# gone
z=Z['gone']; c=z+Q['gone'][0]; [at(z+.05+.13*i,R('impactSoft_heavy_00%d'%(i%5),.12,None,1.4+.03*i),pan=math.sin(i) if 'math' in globals() else 0) for i in range(12)]; [at(c+.0+.07*i*(1+.02*i),R('impactSoft_heavy_004',.3*.86**i,None,1.3+.04*i)) for i in range(9)]; bed(S('wind-2'),z,E['gone'],.18); growl(z,E['gone'],.07)
# who is next
z=Z['next']; c=z+Q['next'][0]; [at(z+t,sub(.5),wet=.05) for t in np.arange(.15,Q['next'][0],.62)]; growl(z,E['next'],.12); at(c-.35,R('stone_door',.3,.7,.6)); boom(c+.35,.7)
# the rule
z=Z['vote']; a,b=[z+q for q in Q['vote']]; at(a-.25,R('whoosh-for-whip-zoom',.45)); at(a+.0,R('impactSoft_heavy_001',.8,None,1.1),R('paper-3',.6)); boom(a,.6); [at(z+.2+.8*(i%8)*.42+.0,R('cartoon-pop',.13,None,1.+.07*i),pan=(-.6,.6,-.2,.2)[i%4]) for i in range(14)]; [at(t,R('Engine1Loop',.1,.3,1.6+.1*(i%3)),pan=(-.5,.5)[i%2]) for i,t in enumerate(np.arange(z+.1,E['vote']-.3,.43))]; growl(a+.2,E['vote'],.07); boom(b+.4,.5)
finish(hits=[Z['hook']+t for t in [.18]+Q['hook']]+[Z['brown']+Q['brown'][2],Z['vote']+Q['vote'][0],Z['yellow']+Q['yellow'][1]],music=[(0,1.),(E['hook']-.05,1.),(Z['meet'],.5),(E['meet']-.05,.6),(Z['red'],1.25),(E['pink']-.1,1.25),(Z['brown']+.1,.45),(Z['brown']+Q['brown'][0]-.6,.0),(E['brown'],.0),(Z['gone']+1.5,.0),(Z['next']-.1,.25),(Z['next']+Q['next'][0],.4),(Z['vote'],1.1),(E['vote'],1.2)],track='chase')
