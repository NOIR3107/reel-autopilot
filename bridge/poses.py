import json
O=[1500,1500]; pal=lambda n,**p:[n,'pal',p,*O]
J=[pal('mayor_gold',who='mayor',L=[-215,-300],R=[300,-880],m='smug',hold='bag',tilt=-.05),pal('mayor_calm',who='mayor',L=[-205,-270],R=[205,-270],m='calm'),
pal('nell_calm',who='nell',L=[-180,-270],R=[180,-270],m='calm',look=[-6,0]),pal('nell_think',who='nell',L=[-150,-330],R=[96,-556,-.3],m='think',over=1,look=[10,-12],tilt=.08),pal('nell_cut',who='nell',L=[190,-430],R=[290,-560],m='smug',over=1,hold='hammer',look=[12,0],lean=.05),pal('nell_gold',who='nell',L=[-270,-840],R=[290,-900],m='cheer',hold='bag'),pal('nell_shock',who='nell',L=[-250,-660],R=[250,-660],m='shock',go=1),pal('nell_push',who='nell',L=[250,-480],R=[270,-400],m='grit',over=1,lean=.2,F=[[-190,-14],[40,-14]],turn=1),
pal('bruno_proud',who='bruno',L=[-150,-330,1.9],R=[150,-330,-1.9],b=-110,m='smug',over=1,look=[8,0]),pal('bruno_laugh',who='bruno',L=[-90,-380,1.2],R=[350,-600,1.4],m='cheer',lean=-.08,tilt=-.1,over=1),pal('bruno_shout',who='bruno',L=[-300,-800],R=[300,-820],m='shout',go=1,sweat=1),pal('bruno_panic',who='bruno',L=[-260,-740],R=[260,-740],m='shock',go=1,sweat=1),pal('bruno_soaked',who='bruno',L=[-190,-280],R=[170,-420],m='sad',hold='cheese',over=1,wet=1),pal('bruno_barrel',who='bruno',L=[-300,-820],R=[300,-850],m='shout',go=1,wet=1),pal('bruno_stone',who='bruno',L=[-200,-960,.2],R=[200,-960,-.2],m='grit',b=70),pal('bruno_haul',who='bruno',L=[-280,-640],R=[-260,-540],m='grit',lean=.12,over=1,F=[[-40,-14],[170,-14]],turn=1)]
for i in range(9):
    for m,(e,L,R,x) in enumerate([('calm',[-180,-270],[180,-270],{}),('shock',[-240,-690],[240,-690],dict(go=1)),('cheer',[-260,-850],[260,-870],{}),('cheer',[-280,-760],[230,-920],{})]): J.append([f'f{i}_{m}','folk',dict(i=i,m=e,L=L,R=R,tilt=(i%5-2)*.04,**x),*O])
for c,h in dict(d='#d8c7a6',g='#b9b6b2',b='#8f7a5c').items():
    for i in range(3): J.append([f'dust{c}{i}','dust',dict(i=i+1,c=h),560,560])
json.dump(J,open('/home/claude/bridge/all.json','w'))
