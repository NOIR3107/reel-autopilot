N=lambda i:s(f'narrator{i}')
shot('hook',max(3.1,.15+N(0)+.6),[(.15,'narrator0')],[.17,1.25])
shot('sink',max(2.5,.1+N(1)+.35),[(.1,'narrator1')],[.62])
shot('crane',max(3.,.45+s('crane0')+.35),[(.45,'crane0')])
a=.1+N(2)+.15; j=a+w('narrator3',2)*.6; p=max(j+1.05,a+w('narrator3',4)); shot('bucket',max(p+1.75,a+N(3)+.4),[(.1,'narrator2'),(a,'narrator3')],[.3,j,p,p+.95])  # bucket on, jump, pop, land on Crane
a=max(1.9,.1+N(4)+.1); shot('pipe',a+N(5)+.3,[(.1,'narrator4'),(a,'narrator5')],[.75,a+w('narrator5',3)])  # feet on the sand, the sea squeezes
shot('suck',max(2.5,.1+N(6)+.95),[(.1,'narrator6')],[max(1.65,.1+N(6)+.1)])
b=max(.62,.1+w('narrator7',4)*.6); shot('bell',max(2.5,.1+N(7)+.4),[(.1,'narrator7')],[b])
shot('stale',max(2.6,.1+N(8)+.95),[(.1,'narrator8')],[max(1.2,.1+w('narrator8',4)+.15)])
shot('barrels',max(2.9,.1+N(9)+.45),[(.1,'narrator9')],[.75,1.15,1.55])
shot('reach',max(2.5,.1+N(10)+.5),[(.1,'narrator10')])
shot('helmet',max(3.,.1+N(11)+.4),[(.1,'narrator11')],[.35,.8,1.25])
shot('rule',max(2.4,.1+N(12)+.3),[(.1,'narrator12')],[.1+w('narrator12',2)])
k=max(.55,.15+w('narrator13',1)); shot('bend',max(k+2.45,.15+N(13)+1.2),[(.15,'narrator13')],[k,k+1.3])  # bends, snaps back up
q=.1+w('narrator14',6); shot('polite',max(q+1.5,.1+N(14)+.45),[(.1,'narrator14')],[max(1.45,q-.35),max(1.75,q)])  # hooks it, up it goes
m=1.15; c=m+s('crane1')+.1; shot('mine',c+1.55,[(m,'crane1')],[.4,m-.05,c])  # chest lands, Crane sits, the deck gives
g=.75; e=max(1.75,g+s('gus0')+.25); shot('end',e+.95,[(g,'gus0')],[.55,e])
