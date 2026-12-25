exec(open('../kit/mixkit.py').read())
M='train-brake/sfx/'; HARM='SFX100/slam_02' if any('SFX100/slam_02' in f for f in FILES) else 'slam_02'
def train(a,b,g=.3,r=1.): bed('TrainLoop1.wav',a,b,g,r); bed('tornado',a,b,g*.28,.7,6.); bed(M+'wind-2',a,b,g*.4,1.1)
def whistle(t,g=.5,k=1,r=1.,pan=0.,d=None): at(t,R(M+f'steam_whistle-{k}',g,d,r),pan=pan,wet=1.2)
def screech(t,g=.4,d=None,pan=0.): at(t,R('sfx/screech.ogg',g,d,.85),pan=pan-.2); at(t+.12,R('sfx/screech2.ogg',g*.8,d,.7),pan=pan+.3); at(t,air(.8,2600,900,g*.4),pan=pan)
def hiss(t,g=.35,n=1,pan=0.): [at(t+.6*k,R(M+f'hiss-{1+k%4}',g*(1-.15*k)),pan=pan) for k in range(n)]
def moo(t,g=.35,r=.8,pan=-.2): at(t,R(M+'cow-1',g,None,r),pan=pan)
def bell(t,g=.12,pan=-.2): at(t,R(M+'bell-2',g,None,.6),pan=pan)
def clank(t,g=.4,pan=0.,r=.8): at(t,R('metal-hammer-hit-1',g,None,r),pan=pan); at(t,sub(g*1.2),wet=.15)
def steps(t0,t1,dt=.13,g=.13): [at(t,R('impactWood_heavy_00%d'%(i%5),g,.12,1.35+.1*(i%3)),pan=.2*(-1)**i) for i,t in enumerate(np.arange(t0,t1,dt))]
def ratch(t0,t1,g=.2,r=1.): [at(t,R('mechanical-ratchet-heavy',g,.22,r),pan=.1) for t in np.arange(t0,t1,.24)]
# hook
z=Z['hook']; c1,c2=[z+q for q in Q['hook']]; train(z,E['hook'],.5); whistle(z,.8,1); screech(z+.05,.35); at(z+.7,air(.8,300,1400,.6)); at(c1-.2,sub(.8)); [bell(c1+.1+k*.35,.16) for k in range(3)]; moo(c1+.62,.42); whistle(c1+.15,.34,2); at(c2,R(M+'pop-2',.35),R(M+'whoosh-4',.25)); steps(c2+.3,E['hook'],.2,.12)
# roof
z=Z['roof']; a,l,u=[z+q for q in Q['roof']]; train(z,E['roof'],.3); steps(z,z+.85,.12,.24); ratch(z+.9,l-.05,.3); at(l,air(.4,500,1500,.35)); at(l+.46,R('impactWood_heavy_002',.45,None,.8)); at(l+.17,R(M+'pop-2',.2)); at(l+.74,R(M+'spring-1',.22)); ratch(l+.55,u,.25,1.1); at(l+.75,R('mechanical-ratchet-heavy',.3,None,1.7),pan=.4); at(u+.2,R('sfx/squeak.ogg',.2),pan=.4)
# petes
z=Z['petes']; now,tn=[z+q for q in Q['petes']]; train(z,tn,.3); bed('TrainLoop1.wav',tn,E['petes'],.4,.8); steps(z,tn-.4,.09,.2); [at(z+t,R('sfx/bonk.ogg',.3,None,.9+.1*i),pan=p) for i,(t,p) in enumerate(((.35,-.3),(1.05,.3),(1.75,0)))]; at(tn-.6,air(.7,250,1100,.6)); [at(tn-.34+.07*i,R(M+'slap-1',.22,None,1+.08*i),pan=-.4+.2*i) for i in range(5)]; at(tn,sub(.9)); [at(tn+.05+.045*i,R(M+'pop-2',.3,None,.8+.13*i)) for i in range(5)]; whistle(tn+.2,.2,2,.9)
# idea
z=Z['idea']; ai,on=[z+q for q in Q['idea']]; po=min(ai+.62,on-.08); pl=on+.32; train(z,E['idea'],.2); bed(M+'campfire-1',z,E['idea'],.18); [at(z+.2+k*.37,R('impactMetal_heavy_000',.05,.2,1.5),pan=.4) for k in range(9)]; at(z+.95,R(M+'wrench-1',.15,.5)); at(ai,air(po-ai,900,2600,.7)); hiss(ai,.35); at(po,R(M+'pop-2',.6,None,.8),R(M+'spring-1',.35)); clank(pl+.15,.4); hiss(pl+.2,.4,2,.3); screech(pl+.3,.12)
# doubt
z=Z['doubt']; tr,sn=[z+q for q in Q['doubt']]; train(z,E['doubt'],.2); bed(M+'campfire-1',z,E['doubt'],.16); at(sn-.22,R(M+'breath-1',.35)); at(sn,R('Human/cough1',.4,.5,1.15),R(M+'hiss-2',.35,.35),pan=.3); at(sn+.05,air(.3,800,2200,.3)); at(sn+.3,R(M+'slap-1',.4)); moo(sn+.5,.16,.95)
# snap
z=Z['snap']; un,sp,no=[z+q for q in Q['snap']]; train(z,un,.3); hiss(z+.2,.6,1); screech(z+.24,.6); clank(z+.22,.6); [at(z+.35+.12*k,R('impactWood_heavy_00%d'%k,.3),pan=.3) for k in range(3)]; bed(M+'wind-2',un,no,.15); at(un+.1,R('wood_squeak_01',.35,None,.7)); at(un+.45,R('sfx/squeak.ogg',.25,None,.7)); at(sp,R(M+'whip-1',.8),sub(.7)); [at(sp+.05+k*.16,R(M+f'hiss-{1+k%4}',.5),pan=.4*(-1)**k) for k in range(4)]; train(no,E['snap'],.55); whistle(no+.25,.45,1,1.05); screech(no+.5,.15); bell(no+.2); bell(no+.45); moo(E['snap']-.75,.25)
# flip
z=Z['flip']; fp,nw,lo,sl=[z+q for q in Q['flip']]; bed('TrainLoop2.wav',z,sl,.09,.8); bed(M+'campfire-1',z,E['flip'],.12); ratch(z,fp,.2); at(fp,air(.35,500,1600,.4)); clank(fp+.36,.5,.2); hiss(nw,.3,2,.3); [at(nw+.1+k*.13,R(M+'pop-2',.07,None,1.4+.1*(k%4)),pan=.4) for k in range(10)]; at(lo,R(M+'whip-1',.35),R('metal_spring_01',.3)); hiss(lo+.02,.6,2,.5); clank(sl,1.,.1,.65); at(sl,R(HARM,.5)); screech(sl+.02,.35,.5); at(sl+.05,R('sfx/squeak.ogg',.4,None,1.7)); [at(sl+.3+k*.14,R(M+'spring-3',.12,None,1.3)) for k in range(2)]
# cut
z=Z['cut']; sn=z+Q['cut'][0]; train(z,E['cut'],.34); [at(z+t,R(M+f'scissors-{1+i%2}',.4,None,.75),pan=.1) for i,t in enumerate((.15,.5,.85))]; at(sn,R(M+'scissors-1',.9,None,.55),R('Jagged Scissors 1',.5)); clank(sn+.02,.35,0,1.2); at(sn+.02,R(M+'whip-1',.5)); hiss(sn+.03,.65,3,.1); clank(sn+.18,.6); screech(sn+.2,.5); screech(sn+.95,.4)
# stop
z=Z['stop']; st,go=[z+q for q in Q['stop']]; ts=st+1.2; train(z,ts,.4); whistle(z,.3,2); hiss(st,.5,2); clank(st,.7); screech(st+.05,.7); screech(st+.6,.5); at(ts,sub(.95)); clank(ts,.6,0,.6); [at(ts+.05+k*.07,R('impactMetal_heavy_00%d'%(k%5),.22,.3,.8),pan=.5*(-1)**k) for k in range(4)]; at(go+.05,air(1.6,1900,500,.4,.5,1.4)); at(go+.05,R(SCM,.3,1.6,1.35),pan=-.1); at(go+1.6,R(M+'pop-2',.3)); hiss(ts+.2,.25,2,-.3); bell(ts+.4)
# mud
z=Z['mud']; ch,en=[z+q for q in Q['mud']]; bed('forest-ambience',z,E['mud'],.12); [at(z+.3+.55*k,R(M+f'hiss-{1+k%4}',.1,None,.7),pan=.4) for k in range(5)]; at(z+.24,sub(.9)); splash(z+.24,.9,.1,1,.75); at(z+.25,R(M+'squish-1',.7,None,.7)); at(z+.62,R(M+'pop-2',.45,None,.6),R(M+'squish-3',.3)); at(ch+.03,air(.4,2400,600,.5),R(M+'hiss-2',.35,.4)); at(ch+.03,sub(.6)); moo(ch+.4,.5,.9); [bell(ch+.55+k*.2,.16-.02*k,-.3-.1*k) for k in range(6)]; [at(ch+.5+k*.17,R('bfh1_rock_falling_06',.2,.16,.8+.05*k),pan=-.4) for k in range(7)]
# end
z=Z['end']; br,sp=[z+q for q in Q['end']]; ts=sp+.32; train(z,ts,.3); at(z+.1,R(M+'pop-2',.5,None,.6),R(M+'clang-2',.3)); [at(z+.2+k*.2,R(M+'chain-2',.14),pan=.1) for k in range(6)]; hiss(z+.1,.35,3); clank(br,.8); screech(br+.03,.6); screech(br+.4,.4); at(ts,sub(.8)); clank(ts,.4); bed('forest-ambience',ts,E['end'],.12); [bell(ts+.25+k*.35,.15) for k in range(3)]; moo(ts+.4,.3); whistle(E['end']-.5,.7,1,1.,0.,.55)
finish(hits=[Z['hook'],Z['petes']+Q['petes'][1],Z['snap']+.22,Z['snap']+Q['snap'][1],Z['flip']+Q['flip'][3],Z['cut']+Q['cut'][0],Z['stop']+Q['stop'][0]+1.2,Z['mud']+.24,Z['end']+Q['end'][0]],
 music=[(0,.6),(Z['roof']-.1,.6),(Z['roof'],1),(Z['flip']-.1,.95),(Z['flip'],.75),(Z['cut'],1),(Z['stop']+Q['stop'][1],.9),(Z['stop']+Q['stop'][1]+.1,.3),(Z['mud']+.2,.3),(Z['mud']+.6,.8),(Z['end'],1.),(DUR-.3,.8),(DUR,.5)],track='chase')
