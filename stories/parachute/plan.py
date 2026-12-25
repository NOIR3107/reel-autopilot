n=lambda i:s(f'narrator{i}'); x=lambda i,k:w(f'narrator{i}',k)
shot('hook',max(3.1,.1+n(0)+.35),[(.1,'narrator0')],[.36,.1+x(0,7)])                       # umbrella pops, umbrella tears off on "quit"
e=.8+s('baker0'); shot('hay',e+.75,[(.8,'baker0')],[.22,.8,e+.12])                          # lands, baker talks, hat lands
l=max(2.2,.1+x(1,6)); shot('sheet',max(l+.95,.1+n(1)+.25),[(.1,'narrator1')],[.5,l])       # yank, leap
b=.1+n(2)+.1; shot('wrap',b+1.05,[(.1,'narrator2')],[.1+x(2,5),b])                          # wraps, bounces off the awning
shot('tie',max(2.5,.1+n(3)+.3),[(.1,'narrator3')],[.1+x(3,2),.1+x(3,7)])                    # knots, last tug
shot('open',.2+n(4)+1.1,[(.2,'narrator4')],[.2+x(4,1),.2+x(4,4)])                           # bang open, starts to swing
c=max(.85,.1+x(5,2)); shot('window',max(c+2.15,.1+n(5)+.4),[(.1,'narrator5')],[c])          # goes in
j=.1+n(6)-.05; shot('ham',j+.75,[(.1,'narrator6')],[.1+x(6,2),j])                           # picks it up, jumps
shot('harder',max(3.1,.1+n(7)+.9),[(.1,'narrator7')],[.1+x(7,3)])
shot('air',max(3.8,.1+n(8)+.9),[(.1,'narrator8')],[.1+x(8,2),.1+x(8,6)])                    # spills right, spills left
shot('snip',max(2.7,.1+n(9)+.5),[(.1,'narrator9')],[.1+x(9,2),.1+n(9)-.15])                 # starts to cut, disc falls
f=.15+s('baker1')+.05; shot('rock',f+.95,[(.15,'baker1')],[f])                              # disc on his face
d=max(4.5,.15+n(10)+1.2); shot('calm',d,[(.15,'narrator10')],[.15+x(10,2),d-.75])           # air up the hole, lands
k=.1+x(11,4); shot('bag',max(3.3,.1+n(11)+1.2),[(.1,'narrator11')],[k,k+.45])               # goes in the bag, sits
j=.1+n(12)-.1; shot('try',j+.7,[(.1,'narrator12')],[.1+x(12,6),j])                          # umbrella up, jumps
p=.4+s('inventor0')+.08; shot('end',p+.62,[(.4,'inventor0')],[p])                           # pop
