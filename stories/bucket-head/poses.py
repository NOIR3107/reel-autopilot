import json,math
O=[1500,1500]; J=[]; pal=lambda n,**p:J.append([n,'pal',p,*O]); c=lambda a:math.cos(a); s=lambda a:math.sin(a)
JUMP=[[-110,-80],[110,-60]]
# ---- Gus, on deck
pal('g_shock0',who='gusn',L=[-290,-800],R=[290,-790],m='shock',go=1,sweat=1); pal('g_shock1',who='gusn',L=[-310,-720],R=[310,-740],m='shout',go=1,sweat=1,tilt=.06)
pal('g_dive0',who='gusn',L=[-250,-820],R=[250,-840],m='grit',go=1,F=JUMP,lean=.1,over=1); pal('g_dive1',who='gusn',L=[60,-900],R=[230,-920],m='shout',go=1,F=[[-150,-60],[40,-30]],over=1)
pal('g_han0',who='gusn',L=[-170,-330],R=[300,-760],m='cheer',hold='handle',over=1,wet=1); pal('g_han1',who='gusn',L=[-190,-350],R=[290,-700],m='smug',hold='handle',over=1,wet=1,look=[16,0],tilt=.06); pal('g_han2',who='gusn',L=[-240,-700],R=[250,-560],m='shock',hold='handle',over=1,wet=1,look=[14,8])
pal('g_wet0',who='gusf',L=[-190,-280],R=[190,-280],m='sad',over=1,wet=1); pal('g_wet1',who='gusf',L=[-210,-320],R=[210,-330],m='grit',over=1,wet=1,look=[14,-8],tilt=.07); pal('g_wet2',who='gusf',L=[-230,-420],R=[230,-420],m='shock',go=1,over=1,wet=1,tilt=-.06)
for i,m in enumerate(['smug','grit']): pal(f'g_rdy{i}',who='gusn',L=[-220,-900,.2],R=[220,-900,-.2],m=m,b=60,over=1,look=[0,-12],go=1)
pal('g_bon0',who='gusb',L=[-230,-840,.3],R=[230,-840,-.3],m='grit',b=70,over=1); pal('g_bon1',who='gusb',L=[-240,-690,.5],R=[240,-690,-.5],m='smug',b=70,over=1); pal('g_bon2',who='gusb',L=[-200,-320],R=[260,-900],m='cheer',over=1)
pal('g_bju0',who='gusb',L=[-290,-860],R=[290,-850],m='cheer',F=JUMP,go=1,over=1); pal('g_pop0',who='gusb',L=[-300,-620],R=[300,-700],m='shock',F=[[-120,-40],[70,-80]],go=1,over=1,wet=1); pal('g_pop1',who='gusb',L=[-290,-780],R=[310,-560],m='shout',F=[[-60,-90],[130,-40]],go=1,over=1,wet=1)
pal('g_sit0',who='gusb',L=[-250,-520],R=[260,-560],m='cheer',F=[[-150,-120],[150,-120]],go=1,over=1,wet=1); pal('g_sit1',who='gusb',L=[-270,-640],R=[270,-600],m='shock',F=[[-140,-100],[160,-130]],go=1,over=1,wet=1)
# ---- Gus under water, holding his breath, upside down from the boat (turned over in the scene)
pal('g_peek0',who='gusq',L=[-200,-840],R=[200,-840],m='think',go=1,over=1,F=[[-60,-60],[60,-60]]); pal('g_peek1',who='gusq',L=[-240,-780],R=[240,-800],m='shock',go=1,over=1,F=[[-80,-50],[50,-70]])
# ---- the pipe
for i,(l,r) in enumerate([([-250,-420],[90,-600]),([-240,-480],[100,-600])]): pal(f'g_pipe{i}',who='gus',L=l,R=[*r,-.4],m=['smug','grit'][i],over=1,look=[6,-10*i])
pal('g_float0',who='gus',L=[-270,-700],R=[90,-600,-.4],m='smug',over=1,F=[[-90,-50],[80,-20]]); pal('g_float1',who='gus',L=[-290,-620],R=[90,-600,-.4],m='smug',over=1,F=[[-60,-20],[100,-60]])
for i in(0,1,2): pal(f'g_suck{i}',who='gusp' if i else 'gusq',L=[[-200,-560],[-160,-540],[-180,-600]][i],R=[90,-600,-.4],m=['shock','grit','shock'][i],over=1,go=0,sweat=1,tilt=[0,.05,-.05][i],look=[0,-8])
pal('g_up0',who='gusp',L=[-230,-240],R=[230,-250],m='shout',go=1,over=1,F=[[-60,10],[60,-10]]); pal('g_up1',who='gusp',L=[-250,-300],R=[220,-210],m='shock',go=1,over=1,F=[[-40,-20],[80,10]])
# ---- the bell (sitting: feet forward and up)
ST=[[-150,-96],[150,-96]]
pal('g_bel0',who='gus',L=[-200,-300],R=[200,-300],m='calm',F=ST,over=1); pal('g_bel1',who='gus',L=[-230,-360],R=[270,-820],m='cheer',F=ST,over=1); pal('g_bels',who='gus',L=[-270,-760],R=[270,-760],m='shock',F=ST,go=1,over=1)
pal('g_bad0',who='gusi',L=[-190,-290],R=[120,-520],m='sad',F=ST,over=1); pal('g_bad1',who='gusg',L=[-180,-270],R=[60,-640],m='sad',F=ST,over=1,tilt=.14); pal('g_bad2',who='gusg',L=[-190,-270],R=[190,-270],m='shout',F=ST,over=1,tilt=-.14,blink=1); pal('g_bad3',who='gusg',L=[-190,-260],R=[180,-260],m='think',F=ST,over=1,tilt=.24,blink=1); pal('g_hic',who='gusg',L=[-250,-560],R=[250,-540],m='shock',F=[[-150,-140],[150,-150]],over=1,go=1)
pal('g_air0',who='gus',L=[-150,-430],R=[250,-520],m='cheer',F=ST,over=1); pal('g_air1',who='gus',L=[-260,-820],R=[270,-840],m='cheer',F=ST,over=1,go=1)
for i in(0,1): pal(f'g_rea{i}',who='gusq',L=[-300,[-560,-620][i]],R=[[400,440][i],[-420,-400][i],1.6],m=['grit','shock'][i],go=1,over=1,lean=.16,F=[[-120,-14],[[330,372][i],[-120,-110][i],-.5]],turn=1,look=[16,8],sweat=1)
# ---- the helmet
pal('g_hel0',who='gush0',L=[-230,-280],R=[230,-280],m='shock',over=1); pal('g_hel1',who='gush0',L=[-250,-320],R=[240,-330],m='grit',over=1,tilt=.08); pal('g_hel2',who='gush0',L=[-230,-300],R=[270,-860],m='cheer',over=1); pal('g_hel3',who='gush0',L=[-220,-280],R=[220,-280],m='smug',over=1,look=[14,0]); pal('g_hel4',who='gush0',L=[-220,-300],R=[220,-300],m='calm',over=1,look=[14,0])
pal('g_walk0',who='gush0',L=[-260,-420],R=[230,-560],m='smug',over=1,F=[[-110,-14],[110,-50]],turn=1,look=[14,0]); pal('g_walk1',who='gush0',L=[-230,-560],R=[260,-420],m='smug',over=1,F=[[-60,-60],[70,-14]],turn=1,look=[14,0])
for i,(l,m) in enumerate([(.4,'smug'),(.9,'smug'),(1.35,'shock'),(1.35,'shout')]): pal(f'g_bend{i}',who=f'gushb{i}',L=[[-250,-560],[-240,-620],[-280,-700],[-300,-520]][i],R=[[250,-420],[270,-420],[280,-620],[300,-420]][i],m=m,go=1,over=1,lean=l,F=[[-80,-14],[70,-14]])
pal('g_fsh0',who='gushf',L=[-240,-330],R=[240,-330],m='shock',over=1,go=1,look=[16,8]); pal('g_fsh1',who='gushf',L=[-240,-360],R=[240,-350],m='grit',over=1,go=1,look=[18,10])
SQ=[[-190,-14],[190,-14]]
for i in(0,1): pal(f'g_pol{i}',who='gush0',L=[-190,-300,2.],R=[300,[-560,-520][i],.9],m=['smug','calm'][i],over=1,hold='pinky',look=[12,8]); pal(f'g_squ{i}',who='gush0',L=[-250,-330,1.6],R=[330,[-330,-300][i],1.7],m=['smug','calm'][i],over=1,hold='pinky',F=[[-210,-96],[210,-96]],look=[12,10],knee=-60)
pal('g_yay0',who='gush0',L=[-280,-820],R=[280,-850],m='cheer',over=1,go=1); pal('g_yay1',who='gush0',L=[-300,-760],R=[300,-780],m='cheer',over=1,go=1,F=[[-90,-60],[90,-60]])
# ---- the end
pal('g_buc0',who='gusn',L=[-190,-300],R=[330,-760],m='smug',hold='bucket',over=1,look=[14,4]); pal('g_buc1',who='gusn',L=[-200,-320],R=[380,-820],m='smug',hold='bucket',over=1,look=[16,6]); pal('g_buc2',who='gusn',L=[-220,-330],R=[330,-560],m='cheer',go=1,over=1); pal('g_buc3',who='gusn',L=[-200,-330,1.9],R=[200,-330,-1.9],b=-90,m='smug',over=1,look=[12,4]); pal('g_wlk0',who='gusn',L=[-240,-420],R=[210,-560],m='smug',over=1,F=[[-110,-14],[110,-50]],turn=1); pal('g_wlk1',who='gusn',L=[-210,-560],R=[240,-420],m='smug',over=1,F=[[-60,-60],[70,-14]],turn=1)
# ---- Dot
for i,(q,l) in enumerate([([250,-900],-.06),([230,-600],.1),([260,-760],.02)]): pal(f'd_ham{i}',who='dot',L=[-160,-420],R=q,m=['grit','shout','grit'][i],hold='wrench',over=1,lean=l,look=[-10,4])
pal('d_wag0',who='dot',L=[-150,-330,1.9],R=[230,-800,-.35],m='think',over=1); pal('d_wag1',who='dot',L=[-150,-330,1.9],R=[270,-790,.4],m='shout',over=1,tilt=.05); pal('d_wag2',who='dot',L=[-150,-330,1.9],R=[230,-810,-.35],m='grit',over=1,tilt=-.05)
pal('d_no0',who='dot',L=[130,-600,.7],R=[-130,-600,-.7],m='grit',over=1); pal('d_no1',who='dot',L=[150,-620,.7],R=[-150,-620,-.7],m='shout',over=1,tilt=.06); pal('d_calm',who='dot',L=[-170,-280],R=[190,-300],m='smug',hold='wrench',over=1); pal('d_shock',who='dot',L=[-240,-680],R=[240,-680],m='shock',go=1,over=1); pal('d_cheer',who='dot',L=[-250,-820],R=[250,-840],m='cheer',go=1,over=1,F=JUMP); pal('d_laugh',who='dot',L=[-90,-370,1.2],R=[290,-560,1.4],m='cheer',over=1,lean=-.08,tilt=-.1)
# ---- Crane
H=dict(hd=.88,over=1)
pal('c_tap0',who='crane',L=[-250,-400],R=[230,-560],m='smug',hold='cuptap',look=[-14,6],**H); pal('c_tap1',who='crane',L=[-250,-400],R=[230,-560],m='cheer',hold='cuptap',look=[-14,6],tilt=-.06,**H); pal('c_tap2',who='crane',L=[-250,-400],R=[230,-560],m='shout',hold='cuptap',tilt=.04,**H); pal('c_wlk0',who='crane',L=[-200,-330],R=[230,-560],m='smug',hold='cupum',F=[[-90,-14],[70,-50]],turn=-1,**H); pal('c_wlk1',who='crane',L=[-200,-330],R=[230,-560],m='smug',hold='cupum',F=[[-20,-50],[30,-14]],turn=-1,**H); pal('c_sip',who='crane',L=[-200,-330],R=[70,-560],m='calm',hold='cupum',tilt=.05,**H)
CS=[[-130,-150],[130,-150]]
pal('c_sit0',who='crane',L=[-190,-290],R=[230,-540],m='smug',hold='cup',F=CS,**H); pal('c_sit1',who='crane',L=[-190,-290],R=[90,-560],m='calm',hold='cup',F=CS,tilt=.05,**H); pal('c_oof',who='crane',L=[-280,-640],R=[290,-660],m='shock',go=1,F=[[-190,-190],[190,-200]],**H)
for i in(0,1): pal(f'c_pump{i}',who='crane',L=[-150,[-560,-330][i]],R=[-90,[-580,-350][i]],m=['grit','sad'][i],lean=-.1-.1*i,sweat=1,**H)
for i in range(6): a=i/6*6.283; pal(f'c_run{i}',who='crane',L=[-190+80*c(a),-600-60*s(a)],R=[190-80*c(a),-600+60*s(a)],m='cheer',go=1,lean=-.16,F=[[-10+150*c(a),-14-90*max(0,-s(a))],[10-150*c(a),-14-90*max(0,s(a))]],turn=-1,**H)
pal('c_mine0',who='crane',L=[-210,-330],R=[210,-330],m='shout',F=CS,**H); pal('c_mine1',who='crane',L=[-260,-420],R=[260,-420],m='cheer',go=1,F=CS,tilt=.07,**H); pal('c_mine2',who='crane',L=[-190,-300],R=[190,-300],m='smug',F=CS,tilt=-.06,**H)
pal('c_fall0',who='cranen',L=[-280,-840],R=[280,-860],m='shock',go=1,F=[[-120,-60],[110,-90]],**H); pal('c_fall1',who='cranen',L=[-300,-760],R=[290,-900],m='shout',go=1,F=[[-90,-90],[130,-60]],**H)
pal('c_bob0',who='cranen',L=[-290,-560],R=[290,-560],m='sad',go=0,wet=1,**H); pal('c_bob1',who='cranen',L=[-300,-640],R=[290,-520],m='shock',go=1,wet=1,look=[-8,-8],**H); pal('c_buk0',who='craneb',L=[-290,-560],R=[290,-560],m='sad',wet=1,**H); pal('c_buk1',who='craneb',L=[-300,-700],R=[290,-660],m='shock',go=1,wet=1,tilt=.08,**H)
# ---- animals and loose things
for n,col in dict(o='#ff9a3c',y='#ffd23a',p='#f07aa8',b='#6fb7ff').items():
    for i in(0,1,2): J.append([f'fish_{n}{i}','fish',dict(c=col,t=[-26,0,26][i],o=0),440,340])
for n,p in dict(crab0=dict(w=1),crab1=dict(w=-1),crab_look=dict(lx=-9,up=1),crab_th0=dict(w=1,th=1,smile=1),crab_th1=dict(w=-1,th=1,smile=1),crab_sal0=dict(w=0,th=1,sal=1,smile=1),crab_sal1=dict(w=.5,th=1,sal=1,smile=1)).items(): J.append([n,'crab',p,560,460])
for i in(0,1,2): J.append([f'gull{i}','gull',dict(f=i),600,440])
J+=[['cap','cap',{},500,480],['hat','hat',{},560,560],['bucket','bucket',{},620,560]]+[[f'stink{i}','stink',dict(f=i),420,400] for i in range(4)]
json.dump(J,open('poses.json','w')); print(len(J))
