"""poses.json: every drawing of the cast. Feet at 0,0, up is negative."""
import json,math
J=[]; c=lambda i,n:math.cos(i/n*6.283); s=lambda i,n:math.sin(i/n*6.283)
def pal(n,who,L,R,m,**p): J.append([n,'pal',dict(who=who,L=L,R=R,m=m,**p),1500,1500])
def art(n,kind,w,h,**p): J.append([n,kind,p,w,h])
ST=lambda i,n=6,h=110:[[-74,-14-h*max(0,s(i,n))],[74,-14-h*max(0,-s(i,n))]] # running at us
kick=lambda i,n=4,a=50:[[-70+a*c(i,n),-14-50*max(0,s(i,n))],[70-a*c(i,n),-14-50*max(0,-s(i,n))]]
SIT=[[-120,-150],[130,-130]]
for i in range(3): pal(f'g_push{i}','gus',[-250,-640+20*i],[250,-660+20*i],['grit','grit','shock'][i],go=1,sweat=1,F=[[-120,-14],[120,-14]],tilt=.05*(i-1),look=[0,-8])
for who,q in(('gus','g_run'),('gusn','g_runn')):
    for i in range(6): pal(f'{q}{i}',who,[-280,-760-120*s(i,6)],[280,-760+120*s(i,6)],['shout','shock','shout','shout','shock','shout'][i],go=1,sweat=1,F=ST(i),tilt=.07*c(i,6),lean=.05*s(i,6))
for i in range(4): pal(f'g_flat{i}','gusn',[-330,-420-50*(i%2)],[330,-440-40*(i%2)],['shock','sad','grit','smug'][i],go=1,F=[[-190,-20],[190,-20]],blink=i==1,look=[[0,0],[0,6],[12,-6],[12,-6]][i])
for i in range(4): pal(f'g_pull{i}','gus',[150+20*c(i,4),-440],[290+20*c(i,4),-500],['grit','smug','grit','shock'][i],over=1,lean=.16+.05*s(i,4),F=[[-150,-14],[80-20*c(i,4),-14]],turn=1,look=[14,0],sweat=i%2)
for i in range(4): pal(f'g_drag{i}','gus',[-46,-985],[56,-1000],['shout','shock','shout','grit'][i],F=kick(i,4,80),look=[0,-10],tilt=.07*s(i,4))
for i in range(6): pal(f'g_crank{i}','gus',[-150,-420],[300+90*c(i,6),-480-90*s(i,6)],['smug','cheer','smug','smug','cheer','smug'][i],over=1,lean=.05*s(i,6),blink=i==3,look=[12,-4],tilt=.05*c(i,6))
pal('g_oh0','gus',[-280,-700],[290,-720],'shock',go=1,look=[-16,8]); pal('g_oh1','gus',[-190,-820],[190,-830],'shout',go=1,look=[-16,8],tilt=-.08)
for i in range(4): pal(f'g_ride{i}','gus',[-270,-780-90*(i%2)],[270,-870+90*(i%2)],['cheer','shout','cheer','cheer'][i],go=1,tilt=.07*(-1)**i,look=[0,-6])
for i in range(3): pal(f'g_step{i}','gus',[-250,-800-60*(i%2)],[250,-850+50*(i%2)],['cheer','smug','cheer'][i],go=0,tilt=.06*(i-1))
for i in range(3): pal(f'g_sag{i}','gus',[-150-20*i,-280],[150+20*i,-270],['shock','sad','sad'][i],over=1,tilt=[0,-.1,.08][i],look=[[16,-14],[0,8],[0,8]][i],blink=i==2)
for n in(1,2,3): pal(f'g_brd{n}a',f'gusb{n}',[-170,-300],[170,-300],'calm',tilt=-.05); pal(f'g_brd{n}b',f'gusb{n}',[-250,-520],[180,-300],['think','smug','sad'][n-1],tilt=.05,blink=n==2)
for i in range(4): pal(f'g_lev{i}','gusb3',[170-60*i,-560+60*i],[290-90*i,-600+70*i],['grit','grit','cheer','grit'][i],over=1,lean=.12-.09*i,F=[[-110,-14],[100,-14]],look=[14,-4],sweat=i>1)
for i in range(4): pal(f'g_soot{i}','gusk',[-170-60*(i==2),-300-200*(i==2)],[170,-300],['shock','calm','shout','calm'][i],go=1,blink=i==1,tilt=[0,.06,-.1,0][i])
for i in range(3): pal(f'g_hook{i}','gus',[250,-820-30*i],[330,-700+30*i],['grit','grit','smug'][i],go=0,over=1,lean=.06*(i-1),look=[14,-10])
for i in range(3): pal(f'g_off{i}','gus',[-260,-880-40*i],[260,-900+30*i],['think','cheer','cheer'][i],go=1,tilt=.05*(i-1),look=[0,-12])
for i in range(4): pal(f'g_tea{i}','gus',[-150,-360-20*(i%2)],[[210,-430],[150,-560],[220,-470],[210,-430]][i],['smug','calm','cheer','smug'][i],over=1,hold='cup',blink=i==1,tilt=[.04,-.09,.03,-.03][i],look=[[0,6],[0,0],[-12,10],[-14,10]][i])
for i in range(2): pal(f'g_sw{i}','gus',[-170,-330],[230,-640+20*i],['smug','cheer'][i],over=1,hold='switch',tilt=.05*(2*i-1),look=[14,0])
for i in range(3): pal(f'g_wave{i}','gus',[-150,-360],[[260,-900],[330,-860],[210,-930]][i],['cheer','smug','cheer'][i],go=1,tilt=.05*(i-1),look=[14,8])
# Mort
for i in range(4): pal(f'm_laugh{i}','mort',[[-300,-520],[-320,-560],[-60,-340],[-300,-500]][i],[210,-470-30*(i%2)],['cheer','shout','cheer','shout'][i],over=1,hold='carrot',F=SIT,lean=[-.07,.05,-.1,.03][i],tilt=[-.12,.06,.1,-.05][i],look=[-16,10])
for i in range(3): pal(f'm_watch{i}','mort',[-110,-330],[210,-470-20*i],['smug','cheer','shock'][i],over=1,hold='carrot',F=SIT,tilt=.07*(i-1),look=[-14,12])
for i in range(4): pal(f'm_brl{i}','mort',[-190,-470-60*(i%2)],[190,-500+60*(i%2)],['think','shock','shout','shock'][i],go=1,tilt=.08*(-1)**i,look=[[14,0],[14,-10],[0,-12],[14,-4]][i])
for i,n in enumerate((1,6,14,20)): pal(f'm_sgn{i}','mort',[-250+200*(i%2),-560],[350,-600-20*(i%2)],['smug','cheer','cheer','cheer'][i],hold=f'sign{n}',over=1,tilt=[-.05,.08,-.08,.05][i],lean=.03*(-1)**i,look=[-14,0])
for i in range(4): pal(f'm_point{i}','mort',[-220,-560-120*(i%2)],[[260,-900],[290,-860],[270,-930],[300,-880]][i],['shout','shock','shout','shout'][i],go=1,lean=.05*(-1)**i,tilt=[.08,-.04,.1,0][i],look=[12,-16],sweat=i==2)
for i in range(4): pal(f'm_wet{i}','mortw',[-170,-300-30*(i%2)],[170,-300-30*(i%2)],['shock','sad','calm','shock'][i],go=1,wet=1,tilt=[0,.05,-.05,.04][i],blink=i==1,look=[0,[-10,4,4,-18][i]])
for i in range(3): pal(f'm_jaw{i}','mortw',[-200,-420-60*i],[190,-440],['shock','shout','shock'][i],go=1,wet=1,look=[-8,-20],tilt=-.08+.05*i)
for i in range(2): pal(f'm_trust{i}','mort',[-160,-400],[[250,-760],[230,-700]][i],['smug','cheer'][i],over=1,tilt=.07*(2*i-1),look=[10,-6])
for who,q in(('mort','m_run'),('mortn','m_runn')):
    for i in range(6): pal(f'{q}{i}',who,[-250,-780-120*s(i,6)],[250,-780+120*s(i,6)],['shout','shock','shout','shout','shock','shout'][i],go=1,sweat=1,F=ST(i),tilt=.08*c(i,6),lean=.05*s(i,6))
# the donkey and loose things
D=[1300,1240]
for i in range(3): art(f'd_std{i}','donkey',*D,m='calm',t=i,ear=[0,.12,-.1][i],bl=i==1,j=0); art(f'd_chew{i}','donkey',*D,m='chew',t=i,j=[0,1,.5][i],cap=1,ear=[0,.1,-.08][i],bl=i==2)
for i in range(4): art(f'd_run{i}','donkey',*D,m='run',l=i,t=i,j=.4)
for i in range(2): art(f'd_bray{i}','donkey',*D,m='bray',t=i,ear=.3+.3*i)
art('cap','cap',460,460); art('straw','straw',640,460)
for i in range(3): art(f'dustw{i}','dust',560,560,i=i+1,c='#f4f8fa')
json.dump(J,open('poses.json','w')); print(len(J))
