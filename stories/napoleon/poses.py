import json,math
O=[1500,1500]; pal=lambda n,w,**p:[n,'pal',dict(who=w,**p),*O]; J=[]; A=J.append
for i in range(5):
    w=f'sol{i}'
    A(pal(f's{i}_aim',w,L=[6,-560],R=[96,-520],m='grit',over=1,tilt=.13,look=[0,2])); A(pal(f's{i}_aim2',w,L=[6,-560],R=[96,-520],m='shock',over=1,tilt=.13,sweat=1)); A(pal(f's{i}_up',w,L=[-40,-470],R=[110,-430],m='grit',over=1)); A(pal(f's{i}_cheer',w,L=[-240,-860],R=[250,-880],m='cheer',go=1)); A(pal(f's{i}_shout',w,L=[-240,-820],R=[240,-900],m='shout',go=1,tilt=-.05))
for i in range(6):
    a=i/6*6.283; c,q=math.cos(a),math.sin(a); A([f'n_back{i}','back',dict(F=[[-54,-14-64*max(0,q)],[54,-14-64*max(0,-q)]],L=[-168-10*c,-246-26*q],R=[168+10*c,-246+26*q],sway=16*c,tilt=.02*c),*O])
    A(pal(f'n_walk{i}','nap',F=[[-50,-14-70*max(0,q)],[50,-14-70*max(0,-q)]],L=[-176-10*c,-270-30*q],R=[176+10*c,-270+30*q],m='grit',tilt=.025*c))
A(pal('n_grip','nap',L=[-60,-440],R=[70,-440],m='grit',over=1)); A(pal('n_open0','napx',L=[-268,-440],R=[268,-440],m='grit',go=0)); A(pal('n_open1','napy',L=[-280,-466],R=[280,-466],m='grit',tilt=.045)); A(pal('n_open2','napw',L=[-268,-440],R=[268,-440],m='grit')); A(pal('n_open3','napw',L=[-280,-466],R=[280,-466],m='smug',tilt=.04)); A(pal('n_smug','nap',L=[-176,-270],R=[176,-270],m='smug')); A(pal('n_hand','napo',L=[-170,-280],R=[20,-370],m='smug',over=1))

for i in range(6):
    a=i/6*6.283; c,q=math.cos(a),math.sin(a); F=[[-62,-14-95*max(0,q)],[62,-14-95*max(0,-q)]]
    A(pal(f'k_run{i}','king',F=F,L=[-250-14*q,-640-60*q],R=[256,-300+24*c],m='shock' if i%3 else 'shout',hold='bag',tilt=.06*c,go=1,sweat=1))
A(pal('k_sit','king',L=[-190,-300],R=[190,-300],m='smug')); A(pal('k_sit2','king',L=[-190,-300],R=[190,-300],m='cheer',tilt=-.05)); A(pal('k_shock','king',L=[-250,-560],R=[250,-560],m='shock',go=1,sweat=1)); A(pal('k_grab','king',L=[-300,-790],R=[190,-300],m='smug',go=1,tilt=-.08)); A(pal('k_win','king',L=[-230,-760],R=[230,-760],m='cheer',go=1))
A(pal('c_proud','napc',L=[-190,-300],R=[190,-300],m='smug')); A(pal('c_shock','napc',L=[-250,-620],R=[250,-620],m='shock',go=1)); A(pal('c_grit','napc',L=[-180,-300],R=[180,-300],m='grit')); A(pal('c_lift','napc',L=[-190,-310],R=[210,-740],m='smug')); A(pal('c_lift2','napc',L=[-130,-930],R=[130,-930],m='smug')); A(pal('c_hand','napc',L=[-170,-280],R=[20,-370],m='smug',over=1)); A(pal('c_hand2','napc',L=[-170,-280],R=[20,-370],m='cheer',over=1,tilt=.05))
A(pal('n_sad','nap',L=[-150,-250],R=[150,-250],m='sad',tilt=.1)); A(pal('n_sad2','nap',L=[-150,-250],R=[150,-250],m='sad',tilt=-.06,blink=1)); A(pal('n_flail','nap',L=[-270,-600],R=[270,-640],m='shock',go=1)); A(pal('n_flail2','nap',L=[-290,-500],R=[260,-520],m='shock',go=1)); A(pal('n_grit','nap',L=[-190,-280],R=[190,-280],m='grit')); A(pal('n_point','nap',L=[-190,-280],R=[300,-640],m='grit')); A(pal('n_point2','napr',L=[-190,-290],R=[310,-600],m='grit')); A(pal('n_shh','napo',L=[-190,-280],R=[60,-560],m='smug',over=1,tilt=.1)); A(pal('n_shh2','napo',L=[-190,-280],R=[230,-560],m='cheer',tilt=.13,go=1)); A(pal('n_ride','napo',L=[-300,-760],R=[300,-800],m='cheer',go=1)); A(pal('n_ride2','napo',L=[-310,-660],R=[310,-660],m='cheer',go=1,tilt=.06))
for i,(l,r) in enumerate([([-200,-430],[200,-430]),([-120,-330],[120,-330])]): A(pal(f'row{i}','sol1',L=l,R=r,m='grit' if i else 'shout',sweat=1))
A(['paper','paper',{},*O])
for n,w,q in(('p5','nap',dict(L=[-190,-280],R=[60,-440],over=1)),('p4','run4',dict(L=[-190,-290],R=[214,-800])),('p3','ball3',dict(L=[-190,-290],R=[214,-560],hold='ball')),('p2','khan2',dict(L=[-196,-300],R=[206,-420]))): A(pal(n+'_a',w,m='sad' if n!='p2' else 'grit',**q)); A(pal(n+'_b',w,m='smug',**q))
json.dump(J,open('poses.json','w')); print(len(J))
