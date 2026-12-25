import json,math
J=[]; O=[1500,1500]
def e(n,**p): p.setdefault('leg','sit'); p.setdefault('L',[-170,-250]); p.setdefault('R',[170,-250]); J.append([n,'egg',p,*O])
def v(n,**p): J.append([n,'vera',p,*O])
def g(n,**p): J.append([n,'grubb',p,*O])
# egg in the seat, seen from the front
e('e_calm0',m='calm'); e('e_calm1',m='calm',blink=1); e('e_calm2',m='smug',look=[14,0]); e('e_proud',m='smug',tilt=.05); e('e_cheer0',m='cheer',L=[-280,-640],R=[270,-660],go=1); e('e_cheer1',m='cheer',L=[-250,-700],R=[290,-600],go=1,tilt=.05)
e('e_look',m='think',look=[0,34],L=[-200,-330],R=[200,-330]); e('e_ride0',m='cheer',L=[-270,-560],R=[270,-600],go=1,tilt=-.03); e('e_ride1',m='cheer',L=[-280,-600],R=[260,-560],go=1,tilt=.04)
e('e_shock0',m='shock',L=[-270,-520],R=[270,-540],go=1); e('e_shock1',m='shout',L=[-280,-600],R=[280,-460],go=1,tilt=.05)
# flying at the camera
for i,(l,r,f,m) in enumerate([([-300,-560],[290,-520],[[-130,-90,.7],[110,-40,-.3]],'shout'),([-280,-640],[310,-440],[[-90,-40,.3],[140,-100,-.8]],'shout'),([-310,-470],[270,-640],[[-140,-60,.5],[130,-80,-.5]],'shock')]): e(f'e_fly{i}',leg='fly',m=m,L=l,R=r,F=f,go=1,nocap=1,sy=1.06,sx=.96)
e('e_reach',leg='fly',m='shout',L=[-250,-700],R=[120,-860],F=[[-130,-70,.5],[120,-80,-.5]],nocap=1,go=1)
e('e_land',leg='slide',m='grit',L=[-260,-420],R=[260,-420],go=1,nocap=1,sy=.8,sx=1.16)
for i in(0,1,2): e(f'e_diz{i}',leg='sit',m='sad',dizzy=1+i*2.1,L=[-200,-240-20*i],R=[200,-280+20*i],nocap=1,tilt=[-.09,.0,.09][i])
for i in(0,1,2): e(f'e_dz{i}',leg='slide',m='sad',dizzy=1+i*2.1,L=[-215,-70-14*i],R=[215,-98+14*i],nocap=1,sy=.86,sx=1.06,tilt=[-.09,.0,.09][i],F=[[-120,-34,-.5],[120,-34,.5]])
e('e_sad',m='sad',nocap=1,look=[8,-8])
# side view: he folds over the lap strap
B=[-.14,.0,.25,.55,.85,1.15,1.42,1.62]
for i,b in enumerate(B): e(f's_fold{i}',leg='side',bend=b,m=['calm','smug','shock','shock','shout','shout','grit','grit'][i],look=[34,0],rel=1,L=[-150,170] if i<2 else [-120,-150-6*i],R=[190,150] if i<2 else [230,-120+10*i],go=i>1,b=20,kick=0)
e('s_ride',leg='side',m='cheer',look=[34,0],bend=-.06,L=[-250,-600],R=[260,-600],go=1); e('s_dizzy0',leg='side',m='sad',look=[34,0],mark=1,dizzy=1,bend=.1,L=[-150,-260],R=[210,-270]); e('s_dizzy1',leg='side',m='sad',look=[34,0],mark=1,dizzy=3.,bend=-.1,L=[-150,-280],R=[220,-250])
# soap
e('e_slip0',m='shock',L=[-240,-760],R=[240,-760],go=1,sx=.93,sy=1.05); e('e_slip1',m='shout',L=[-170,-860],R=[170,-860],go=1,sx=.86,sy=1.1)
for i in(0,1,2): e(f'e_skate{i}',leg='slide',m=['shout','cheer','shout'][i],L=[-300,-330-60*i],R=[300,-450+60*i],go=1,nocap=1,tilt=[-.1,.0,.1][i],F=[[-130,-60-20*i,.5],[130,-100+20*i,-.5]])
# buckle on the belly
for i,q in enumerate([.12,.42,.6]): e(f'e_belly{i}',m=['grit','shout','shock'][i],pin=q,L=[-270,-360-60*i],R=[270,-360-60*i],go=1,sy=1-.03*i,gape=[0,1,1][i],notie=1,fs=.66)
e('e_pop',m='shock',pin=.6,L=[-280,-520],R=[280,-520],go=1,gape=2,notie=1,fs=.66); e('e_wait',m='calm',notie=1,look=[0,20]); e('e_sick',m='sad',notie=1,pin=.3,tilt=.06,L=[-120,-250],R=[120,-250])
# the right strap
e('e_brow',m='calm',brow=1,look=[20,14],L=[-170,-250],R=[240,-250]); e('e_click0',m='smug',look=[24,24],R=[256,-210],L=[-170,-260]); e('e_click1',m='cheer',look=[10,8],R=[250,-240],L=[-240,-480],go=0)
for i in(0,1): e(f'e_tea{i}',m='smug' if i else 'calm',tea=1,R=[150-16*i,-330-60*i],ta=-.22*i,L=[-180,-250],hold=1,blink=i,nocap=1); 
e('e_jerk',m='grit',tea=1,R=[176,-300],ta=.1,L=[-180,-250],hold=1,nocap=1,tilt=.05)
# Vera
for i,m in enumerate(['grit','cheer','smug']): v(f'v_hold{i}',L=[-190,-925],R=[190,-925],m=m,hold='pillow',dent=[.95,.7,.6][i],flap=[1,-.3,.5][i],b=60)
v('v_dive0',L=[-190,-760],R=[190,-760],m='shout',hold='pillow',over=1,lean=0,flap=-1,F=[[-110,-60],[120,-30]]); v('v_catch',L=[-180,-560],R=[180,-560],m='grit',hold='pillow',over=1,dent=.75,flap=.8)
for i,m in enumerate(['calm','think','smug']): v(f'v_talk{i}',L=[-180,-280],R=[[96,-552,-.3],[104,-560,-.3],[230,-820]][i],m=m,over=1,look=[-8,[0,-14,-6][i]],tilt=[.03,.07,-.03][i],flap=[-.3,.2,.5][i])
v('v_idea',L=[-200,-330],R=[240,-880],m='cheer',flap=.8); v('v_carry0',L=[-150,-430],R=[150,-430],hold='pillow',over=1,m='calm',dent=.6,flap=-.2); v('v_carry1',L=[-150,-440],R=[150,-440],hold='pillow',over=1,m='think',dent=.6,flap=.4)
v('v_pull0',L=[190,-520],R=[260,-440],m='grit',over=1,lean=.08,flap=-.5,side=-1,hold='strap'); v('v_pull1',L=[230,-470],R=[330,-380],m='grit',over=1,lean=.2,flap=.5,side=-1,hold='strap'); v('v_done',L=[-240,-700],R=[250,-560],m='smug',flap=.2,side=-1)
v('v_wr0',L=[-150,-420],R=[-250,-560],m='grit',hold='wrench',wa=-.9,over=1,lean=-.08,flap=.3); v('v_wr1',L=[-150,-400],R=[-270,-470],m='smug',hold='wrench',wa=-1.5,over=1,lean=-.12,flap=-.4); v('v_wr2',L=[-230,-640],R=[200,-760],m='cheer',hold='wrench',wa=.3,flap=.6)
v('v_give0',L=[-260,-700],R=[290,-760],m='cheer',hold='plan',flap=.5); v('v_give1',L=[-280,-640],R=[270,-660],m='smug',hold='plan',flap=-.4); v('v_cheer0',L=[-260,-840],R=[270,-860],m='cheer',go=1,flap=.7); v('v_cheer1',L=[-280,-760],R=[240,-920],m='cheer',go=1,flap=-.5,F=[[-90,-60],[90,-60]]); v('v_shock',L=[-240,-660],R=[240,-660],m='shock',go=1,flap=1)
# Grubb
for i in range(4): a=i/4*6.283; c,q=math.cos(a),math.sin(a); g(f'g_walk{i}',L=[-190+60*c,-330],R=[270,-430-30*q],hold='cane',ca=a+.4,m='smug',tilt=.04*c,F=[[-20+70*c,-14-46*max(0,q)],[20-70*c,-14-46*max(0,-q)]])
g('g_nose0',L=[-250,-640],R=[270,-420],hold='cane',m='shock',nose=1); g('g_nose1',L=[-210,-560],R=[270,-420],hold='cane',m='grit',nose=1,tilt=.08)
g('g_laugh0',L=[-128,-330,1.4],R=[128,-330,-1.4],b=-90,over=1,m='cheer',lean=-.06,tilt=-.08); g('g_laugh1',L=[-128,-330,1.4],R=[128,-330,-1.4],b=-90,over=1,m='smug',lean=.03,tilt=.04); g('g_snap0',L=[-190,-360,1.4],R=[190,-360,-1.4],b=-80,over=1,m='shout',belt=-26,lean=-.05); g('g_snap1',L=[-230,-420],R=[230,-420],over=1,m='cheer',belt=16)
g('g_stand0',L=[-190,-290],R=[260,-420],hold='cane',m='smug'); g('g_stand1',L=[-200,-320],R=[266,-440],hold='cane',m='calm',tilt=.05,blink=1); g('g_eek',L=[-250,-740],R=[250,-740],go=1,m='shock',sweat=1)
g('g_flip0',L=[-290,-720],R=[290,-700],go=1,m='shout',F=[[-190,-60,.6],[180,-110,-.6]]); g('g_flip1',L=[-270,-560],R=[300,-820],go=1,m='shock',F=[[-120,-120,.8],[200,-60,-.4]])
g('g_bread0',L=[-240,-700],R=[240,-700],go=1,m='shock',bread=1); g('g_bread1',L=[-190,-300],R=[190,-300],m='grit',bread=1,tilt=.08)
g('g_sale0',L=[-215,-370],R=[60,-380],m='smug',hold='sale',over=1); g('g_sale1',L=[-250,-600],R=[70,-410],m='cheer',hold='sale',tilt=.05,over=1); g('g_free0',L=[-250,-640],R=[250,-620],go=1,m='shock',free=1); g('g_free1',L=[-190,-300],R=[190,-300],m='sad',free=1,tilt=.06)
g('g_spy0',L=[-150,-430],R=[150,-430],over=1,m='think',look=[-34,0],disguise=1); g('g_spy1',L=[-150,-440],R=[150,-440],over=1,m='think',look=[34,0],disguise=1); g('g_ask0',L=[-150,-430],R=[60,-560,-.4],over=1,m='smug',disguise=1); g('g_ask1',L=[-150,-430],R=[70,-540,-.4],over=1,m='shout',disguise=1); g('g_found',L=[-150,-430],R=[150,-430],over=1,m='shock'); g('g_grin',L=[-150,-430],R=[190,-400],over=1,m='smug')
for i in(0,1): g(f'g_ride{i}',L=[-150,-470],R=[150,-470],over=1,m=['smug','cheer'][i],tilt=[-.03,.04][i])
g('g_jerk',L=[-280,-560],R=[280,-560],go=1,m='shout',shorts=1); g('g_bare0',L=[-150,-300],R=[150,-300],over=1,m='shock',shorts=1); g('g_bare1',L=[-60,-280],R=[60,-280],over=1,m='grit',shorts=1,sweat=1,tilt=.05)
J+=[['sack0','sack',dict(i=0),*O],['sack1','sack',dict(i=2),*O],['cap','cap',{},560,560],['beard','beard',{},560,560],['sandwich','sandwich',{},560,560],['plan','plan',{},560,560],['t_free','sign',dict(t='FREE',c='#d3261f'),560,560],['t_sale','sign',dict(t='FOR SALE',c='#241f2b'),560,560],['trous0','trousers',dict(a=.6),760,560],['trous1','trousers',dict(a=-.6),760,560],['pillow','pillow',dict(dent=0),760,560],['pillow1','pillow',dict(dent=.8),760,560]]+[[f'feather{i}','feather',dict(i=i),560,560] for i in(0,1)]
F=[[-62,-14],[62,-14]]
for i in(1,4,6):
    for q,(m,l,r) in enumerate([('smug',[-140,-420],[140,-420]),('cheer',[-250,-780],[250,-860]),('cheer',[-200,-860],[290,-740])]): J.append([f'f{i}_{q}','folk',dict(i=i,v=i%4 if i!=6 else 3,m=m,L=l,R=r,go=q>0),*O])
json.dump(J,open('poses.json','w')); print(len(J))
