import json,math
O=[1500,1500]; pal=lambda n,w,**p:[n,'pal',dict(who=w,**p),*O]; J=[]; A=J.append
for i in range(5):
    w=f'sol{i}'
    A(pal(f's{i}_aim',w,L=[6,-560],R=[96,-520],m='grit',over=1,tilt=.13,look=[0,2])); A(pal(f's{i}_aim2',w,L=[6,-560],R=[96,-520],m='shock',over=1,tilt=.13,sweat=1)); A(pal(f's{i}_up',w,L=[-40,-470],R=[110,-430],m='grit',over=1)); A(pal(f's{i}_cheer',w,L=[-240,-860],R=[250,-880],m='cheer',go=1)); A(pal(f's{i}_shout',w,L=[-240,-820],R=[240,-900],m='shout',go=1,tilt=-.05))
for i in range(6):
    a=i/6*6.283; c,q=math.cos(a),math.sin(a); A([f'n_back{i}','back',dict(F=[[-54,-14-64*max(0,q)],[54,-14-64*max(0,-q)]],L=[-168-10*c,-246-26*q],R=[168+10*c,-246+26*q],sway=16*c,tilt=.02*c),*O])
    A(pal(f'n_walk{i}','nap',F=[[-50,-14-70*max(0,q)],[50,-14-70*max(0,-q)]],L=[-176-10*c,-270-30*q],R=[176+10*c,-270+30*q],m='calm',tilt=.025*c))
A(pal('n_grip','nap',L=[-60,-440],R=[70,-440],m='grit',over=1)); A(pal('n_open0','napx',L=[-268,-440],R=[268,-440],m='grit',go=0)); A(pal('n_open1','napy',L=[-280,-466],R=[280,-466],m='grit',tilt=.045)); A(pal('n_open2','napo',L=[-300,-450],R=[300,-450],m='smug')); A(pal('n_hand','napo',L=[-170,-280],R=[20,-370],m='smug',over=1))
json.dump(J,open('poses.json','w')); print(len(J))
