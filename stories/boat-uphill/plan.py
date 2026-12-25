n=lambda i:s(f'narrator{i}'); x=lambda i,k:w(f'narrator{i}',k); m=lambda i:s(f'mort{i}')
r=.12+x(0,7); shot('hook',max(3.35,.12+n(0)+.5),[(.12,'narrator0')],[.3,r])                                  # rope snaps, "Run!"
shot('mort',max(2.8,.3+m(0)+.2),[(.3,'mort0')],[.3,.3+w('mort0',3)])                                          # he laughs, "Buy a donkey"
d=.1+x(1,5); shot('drag',max(d+1.9,.1+n(1)+.45),[(.1,'narrator1')],[d])                                       # the rope goes tight on "It"
p=.1+x(2,5); shot('winch',max(p+2.15,.1+n(2)+.7),[(.1,'narrator2')],[p,p+1.45])                               # planks tear off, the boat arrives
g=.1+x(3,3); a=.1+x(3,5); u=.1+x(3,8); shot('lock',max(u+1.7,.1+n(3)+.8),[(.1,'narrator3')],[g,a,u])          # gates, water, up
o=.1+x(4,2); q=.1+n(4)+.25; shot('stairs',max(q+n(5)+.55,4.8),[(.1,'narrator4'),(q,'narrator5')],[o,q+x(5,1),q+n(5)]) # "The hill", the beard grows, done
b=.1+x(6,4)-.1; shot('crane',max(b+2.1,.1+n(6)+1.),[(.1,'narrator6')],[b,b+.75])                              # it bends, bang
h=.1+x(7,7)-.05; shot('balance',max(h+1.1,.1+n(7)+.5),[(.1,'narrator7')],[.1+x(7,3),h])                       # second tub hooks on, level
e=.1+m(1)+.1; z=e+n(8)+.08; shot('weigh',z+n(9)+.5,[(.1,'mort1'),(e,'narrator8'),(z,'narrator9')],[e+x(8,3),e+x(8,7),z+x(9,4),e]) # goes in, spills, dials, "No!"
t=.1+x(10,3); shot('wheel',max(5.2,.1+n(10)+.85),[(.1,'narrator10')],[.1+x(10,1),t])                          # switch, "turns"
k=.1+n(11)+.1; shot('end',k+n(12)+.4,[(.1,'narrator11'),(k,'narrator12')],[k-.15,k+x(12,7)])                  # the donkey bolts, the hat hangs on "goes"
