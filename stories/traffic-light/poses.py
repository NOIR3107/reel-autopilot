import json,math
O=[1500,1500]; pal=lambda n,w,**p:J.append([n,'pal',dict(who=w,**p),*O]); J=[]; I=lambda n,w,W=560,H=560,**p:J.append([n,w,p,W,H])
F6=lambda i,s=150:(lambda c,q:[[-10+s*c,-14-90*max(0,q)],[10-s*c,-14-90*max(0,-q)]])(math.cos(i/6*6.283),math.sin(i/6*6.283)); W2=lambda a,sh=116,r=270:[sh+r*math.cos(a),-478-r*math.sin(a)]; SIT=[[-220,-150,.2],[220,-150,-.2]]
# constable
pal('c_stand','con',L=[-190,-290],R=[200,-290],m='calm',over=1); pal('c_blink','con',L=[-190,-290],R=[200,-290],m='calm',over=1,blink=1,tilt=.05); pal('c_shock','con',L=[-250,-680],R=[250,-680],m='shock',go=1,sweat=1); pal('c_happy','con',L=[-260,-800],R=[260,-820],m='cheer',go=1); pal('c_proud','con',L=[-150,-330,1.9],R=[150,-330,-1.9],b=-100,m='smug',over=1); pal('c_proud1','con',L=[-150,-330,1.9],R=[150,-330,-1.9],b=-100,m='cheer',over=1,tilt=.07)
for i in range(6): a=i/6*6.283; r=W2(a); l=W2(a+2.2); pal(f'c_mill{i}','con',R=r,L=[-l[0],l[1]],m=['shout','grit','shout','shock','grit','shout'][i],go=1,sweat=1,tilt=.07*math.sin(a),F=[[-70,-14-30*(i%2)],[70,-14-30*(1-i%2)]])
for i in range(4): pal(f'c_spin{i}','con',L=[-330,-500+40*(i%2)],R=[330,-540-40*(i%2)],m=['shock','shout','shock','grit'][i],go=1,sweat=1,tilt=[.12,-.1,-.14,.1][i],lean=[.08,-.06,-.08,.06][i],F=[[-30,-60],[40,-14]] if i%2 else [[-40,-14],[30,-60]])
pal('c_crank0','con',L=[100,-330],R=[260,-330],m='grit',over=1,lean=.1,look=[10,8]); pal('c_crank1','con',L=[230,-470],R=[120,-480],m='grit',over=1,lean=.04,look=[10,-4],tilt=.06); pal('c_point0','con',L=[-160,-320],R=[250,-820],m='cheer',go=1,look=[6,-10]); pal('c_point1','con',L=[-180,-340],R=[230,-860],m='shout',go=1,look=[8,-14],tilt=.06)
for i in range(2): pal(f'c_cling{i}','con',L=[120,-560+60*i],R=[170,-430-40*i],m=['shock','grit'][i],over=1,go=1,sweat=1,F=[[110,-150-40*i],[150,-80+30*i]],lean=.05,tilt=-.12)
pal('c_bow0','con',L=[-170,-300],R=[60,-380],m='cheer',over=1,lean=.25,tilt=.1); pal('c_bow1','con',L=[-260,-420],R=[60,-380],m='cheer',over=1,lean=.55,tilt=.25,go=1)
pal('c_sniff0','con',L=[-170,-300],R=[170,-300],m='think',over=1,look=[0,-12],tilt=-.08); pal('c_sniff1','con',L=[-170,-300],R=[110,-540],m='calm',over=1,blink=1,tilt=.1,lean=.06); pal('c_sniff2','con',L=[-170,-300],R=[110,-540],m='smug',over=1,look=[16,6],tilt=.12,lean=.08); pal('c_oh','con',L=[-210,-560],R=[210,-560],m='shock',over=1,go=1,look=[0,8],sweat=1)
for i in range(2): pal(f'cs_fly{i}','cs',L=[-320,-640+80*i],R=[320,-700-60*i],m='shout',go=1,F=[[-170,-70-40*i],[180,-110+50*i]],tilt=.1-.2*i)
pal('cs_sit0','cs',L=[-230,-250],R=[230,-250],m='shock',F=SIT); pal('cs_sit1','cs',L=[-230,-250],R=[230,-250],m='calm',blink=1,F=SIT,tilt=.06); pal('cs_sit2','cs',L=[-230,-250],R=[230,-250],m='shock',F=SIT,look=[-16,-6],tilt=-.07); pal('cs_cough','cs',L=[-230,-250],R=[60,-540],m='sad',F=SIT,over=1,tilt=.12,lean=.06)
pal('cs_st0','cs',L=[-180,-300],R=[180,-300],m='shock',over=1); pal('cs_st1','cs',L=[-180,-300],R=[180,-300],m='shock',over=1,blink=1,tilt=.04); pal('cs_st2','cs',L=[-180,-300],R=[180,-300],m='shock',over=1,look=[-18,0],tilt=-.06)
for i in range(3): pal(f'co_wave{i}','co',L=[-190,-300],R=[[250,-840],[120,-900],[300,-700]][i],m=['cheer','calm','shout'][i],go=1,tilt=.04*(i-1))
pal('co_tap0','co',L=[-190,-300],R=[190,-330],m='think',over=1,look=[-14,-4]); pal('co_tap1','co',L=[-190,-300],R=[190,-330],m='sad',over=1,blink=1)
# cabman
for i in range(2): pal(f'k_drive{i}','cab',L=[-150,-400+30*i],R=[190,-520-40*i],m=['smug','grit'][i],over=1,hold='whip',look=[-10,0],tilt=.04*(1-2*i))
for i in range(3): pal(f'k_laugh{i}','cab',L=[[-330,-430],[-320,-470],[-60,-330]][i],R=[90,-320],m=['cheer','shout','cheer'][i],over=1,tilt=[.1,-.1,.16][i],lean=[.04,-.05,.08][i],go=i<2)
for i,(m,l) in enumerate((('smug',[-150,-400]),('shout',[-290,-560]),('cheer',[-270,-460]),('grit',[-150,-400]))): pal(f'k_talk{i}','cab',L=l,R=[190,-520],m=m,over=1,hold='whip',tilt=[-.06,.06,-.03,.08][i],look=[-10,0])
pal('k_shock','cabb',L=[-250,-700],R=[250,-700],m='shock',go=1,sweat=1); pal('k_grab','cabb',L=[-120,-880],R=[130,-880],m='shout',go=1,sweat=1); pal('k_lookup','cabb',L=[-190,-300],R=[170,-850],m='grit',go=1,look=[6,-14])
for i in range(2): pal(f'k_slide{i}','cab',L=[-330,-560-60*i],R=[-250,-480],m=['shock','shout'][i],go=1,sweat=1,lean=-.45,F=[[120,-60],[240,-110-40*i]],tilt=.2)
pal('k_grind0','cab',L=[-120,-380],R=[130,-380],m='grit',over=1,sweat=1,tilt=.05); pal('k_grind1','cab',L=[-130,-390],R=[120,-370],m='grit',over=1,sweat=1,tilt=-.05,look=[0,-10]); pal('k_nos0','cabn',L=[-150,-400],R=[190,-520],m='smug',over=1,hold='whip'); pal('k_nos1','cabn',L=[-270,-620],R=[190,-520],m='cheer',over=1,hold='whip',go=1)
for i,(m,t) in enumerate((('grit',.04),('shout',-.04),('think',.03),('calm',0))): pal(f'o_wait{i}','cao',L=[-150,-380],R=[210,-560],m=m,over=1,hold='umb',tilt=t,look=[-6,-12] if i!=1 else [0,0])
pal('o_shock','cao',L=[-240,-720],R=[210,-640],m='shock',go=1,hold='umb',look=[0,-10]); pal('o_duck0','cao',L=[-140,-880],R=[140,-880],m='shock',over=1,go=1,sweat=1); pal('o_duck1','cao',L=[-140,-880],R=[140,-880],m='grit',over=1,go=1,sweat=1,tilt=.06)
# walkers, drivers
for w in('gent','gentb','lady'):
    for i in range(6): a=i/6*6.283; pal(f'{w}_run{i}',w,L=[-150+110*math.cos(a),-430-60*math.sin(a)],R=[150-110*math.cos(a),-430+60*math.sin(a)],m='shout' if i<3 else 'shock',go=1,sweat=1,lean=.14,F=F6(i),turn=1,over=1)
    pal(f'{w}_leap',w,L=[-300,-740],R=[300,-700],m='shout',go=1,lean=.3,F=[[-210,-90,.5],[190,-60,-.4]])
for w in('dra','drb','drc'):
    for i in range(2): pal(f'{w}_go{i}',w,L=[-150,-400-20*i],R=[150,-420+20*i],m=['calm','smug'][i],over=1,tilt=.05*(1-2*i))
    pal(f'{w}_shock',w,L=[-240,-700],R=[240,-700],m='shock',go=1,sweat=1); pal(f'{w}_shout',w,L=[-260,-640],R=[150,-420],m='shout',go=1,tilt=-.08); pal(f'{w}_tip0',w,L=[-150,-400],R=[190,-830],m='cheer',over=1,tilt=.08); pal(f'{w}_tip1',w,L=[-150,-400],R=[210,-860],m='smug',over=1,tilt=-.02)
# America
pal('t_ham0','tink',L=[-180,-560],R=[220,-820],m='grit',hold='hammer',look=[-8,-8]); pal('t_ham1','tink',L=[-180,-560],R=[60,-600],m='grit',hold='hammer',over=1,look=[-8,-4],lean=-.08,tilt=-.08); pal('t_proud0','tink',L=[-260,-760],R=[210,-420],m='cheer',go=1,hold='driver'); pal('t_proud1','tink',L=[-280,-700],R=[220,-470],m='smug',go=1,hold='driver',tilt=.08); pal('t_flip','tink',L=[-250,-600],R=[190,-330],m='shout',over=1,hold='driver',look=[-14,0]); pal('t_shock','tink',L=[-250,-720],R=[250,-720],m='shock',go=1,sweat=1); pal('t_wince','tink',L=[-90,-640],R=[90,-640],m='grit',over=1,blink=1,go=1)
pal('u_screw0','us',L=[-130,-330],R=[130,-860],m='grit',over=1,look=[6,-14]); pal('u_screw1','us',L=[-130,-330],R=[190,-850],m='grit',over=1,look=[6,-14],tilt=.08,lean=.04); pal('u_paint0','us',L=[-190,-360],R=[170,-760],m='calm',over=1,hold='brush',look=[8,-8]); pal('u_paint1','us',L=[-190,-360],R=[240,-640],m='smug',over=1,hold='brush',look=[8,-4],tilt=.06); pal('u_bite','us',L=[-190,-360],R=[90,-430],m='cheer',over=1,hold='brush',tilt=.1); pal('u_bite1','us',L=[-190,-360],R=[90,-430],m='shock',over=1,hold='brush',tilt=.02,look=[0,10]); pal('u_ok0','us',L=[-150,-330,1.9],R=[250,-800],m='cheer',go=1); pal('u_ok1','us',L=[-150,-330,1.9],R=[230,-850],m='smug',go=1,tilt=.06)
# horses
H=lambda n,**p:J.append([n,'horse',p,*O])
for c in 'abc':
    for i in range(6): H(f'h{c}_run{i}',c=c,s=i/6,a=1,nod=16*math.sin(i*2.1),t=.8*math.sin(i*1.05),m='smug' if c=='a' else 'grit')
    for i in range(2): H(f'h{c}_rear{i}',c=c,rear=.55+.08*i,s=.5*i,m='neigh' if i else 'shock',t=.9-.6*i)
    for i,(t,b,k) in enumerate(((-.3,0,0),(.5,0,8),(.9,1,8),(.2,0,3))): H(f'h{c}_st{i}',c=c,t=t,blink=b,nod=k,look=[0,0] if i<3 else [-14,0])
    H(f'h{c}_skid',c=c,skid=1,m='grit',t=1.2,nod=-20,tilt=.1); H(f'h{c}_shock',c=c,m='shock',t=1.1,nod=-20,tilt=-.05)
for i in range(6): H(f'ha_wh{i}',s=i/6,a=1,nod=16*math.sin(i*2.1),t=.8*math.sin(i*1.05),wh=1,blink=i==4)
for i in range(3): H(f'ha_hel{i}',hat=2,blink=i==1,t=[-.3,.5,.9][i],nod=[0,10,4][i],look=[[0,-14],[0,0],[-14,8]][i],m='smug' if i else 'sad'); H(f'hc_hel{i}',c='a',hat=1,blink=i==1,t=[-.3,.5,.9][i],nod=[0,10,4][i],m=['sad','smug','smug'][i])
for i in range(2): H(f'hc_duck{i}',c='a',hat=1,nod=170+16*i,m='shock',t=1.2,look=[-10,-14]); H(f'ha_rh{i}',hat=2,rear=.5+.08*i,s=.5*i,m='shock',t=.9)
# small things
I('helmet','helmet'); I('helmetf','helmet',flat=1); I('cabhat','cabhat',700,800); I('topper','topper',560,640); I('topperf','topper',560,640,flat=1); I('scarf0','scarf',a=0); I('scarf1','scarf',a=.14); I('whistle','whistle'); I('gas0','gas',560,760,i=0); I('gas1','gas',560,760,i=1); I('umb','umb',1000,700)
for i in range(3): I(f'paper{i}','paper',a=.4*i-.3)
for n,p in(('idle',{}),('peck',dict(m='peck')),('fly0',dict(m='fly',f=0)),('fly1',dict(m='fly',f=1)),('bag0',dict(m='fly',f=0,bag=1)),('bag1',dict(m='fly',f=1,bag=1))): I('b_'+n,'bird',640,640,**p)
for i in range(3): I(f'dustf{i}','dust',i=i+1,c=['#ff8a1f','#ffc93c','#ff6a1a'][i]); I(f'dustk{i}','dust',i=i+1,c='#4b4548')
json.dump(J,open('poses.json','w')); print(len(J))
