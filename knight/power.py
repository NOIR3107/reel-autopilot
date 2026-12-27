"""Look test: Rook at full power (episode 7 body). python power.py <width> <samples> <out folder> <a-b | a,b,c>"""
import sys; s=open('/home/claude/k/scene.py').read(); __file__='/home/claude/k/scene.py'; exec(s[:s.index("if __name__=='__main__'")]); FPS=30; LN={}; TL=dict(fps=30,frames=168,shots=[dict(id='power',f0=0,f1=168)],lines={})
def s_power():
    meadow('night',((6.9,-2.2,2.2),)); r=wield(cast(rook_ep(7)),'wood',2.1,rib=True); D0=7.9; cx_,cy_=at(D0,0.); gl=prop(box('gb',(.33,.13,2.5),glowm('#a56bff',3.2),r.S,(0,0,1.62),bev=.05,taper=.8)); lt=lamp('POINT',(cx_,cy_-.7,2.9),0,0,'#a884ff',.25); lo=lamp('POINT',(cx_,cy_-1.0,.9),0,0,'#a884ff',.25); lb=lamp('AREA',(cx_+.4,cy_+2.2,3.4),(cx_,cy_,1.2),0,'#b49aff',1.6)
    F=[(-1.75,8.9,24),(1.80,9.1,-26),(.95,10.9,-8)]; fo=[]; UPT,BO,JU,HI=.95,1.45,2.75,3.30
    for x,d,rz in F: f=wield(cast(P('ra','man',SKIN['a'],'foe')),'steel',2.4); fo.append(f)
    def tick(t):
        k1=ss(t,UPT-.35,UPT+.30); on=1 if t>=BO else 0; j=ss(t,JU,JU+.26); dn=ss(t,HI-.16,HI); hop=1.15*math.sin(min(1,max(0,(t-JU)/(HI-JU)))*math.pi) if t<HI else 0; rec=ss(t,HI+1.0,HI+1.7)
        q=dict(shR=tr(t,[(0,(6,14,0)),(UPT-.35,(16,20,0)),(UPT+.30,(-176,-6,0)),(JU-.2,(-176,-6,0)),(JU+.2,(-190,-10,0)),(HI-.12,(-188,-8,0)),(HI,(-46,0,10)),(HI+1.0,(-46,0,10)),(HI+1.7,(8,16,0))]),elR=tr(t,[(0,-16),(UPT+.3,-5),(JU+.2,-34),(HI-.12,-40),(HI,-4),(HI+1.7,-12)]),
          shL=tr(t,[(0,(6,-16,0)),(UPT+.3,(14,-30,0)),(BO+.1,(24,-46,0)),(JU,(18,-34,0)),(JU+.2,(-120,-20,0)),(HI-.12,(-150,-10,0)),(HI,(30,-46,0)),(HI+1.7,(6,-16,0))]),elL=tr(t,[(0,-18),(BO+.1,-40),(JU,-30),(HI,-20),(HI+1.7,-24)]),
          T=(tr(t,[(0,10),(UPT-.3,14),(UPT+.3,-10),(BO+.1,-15),(JU-.15,-4),(JU,14),(JU+.3,-20),(HI,38),(HI+1.0,34),(HI+1.7,0)]),0,tr(t,[(0,0),(JU,0),(JU+.3,14),(HI,-10),(HI+1.7,0)])),N=(tr(t,[(0,20),(UPT-.2,18),(UPT+.35,-16),(BO+.5,-2),(JU,4),(HI,-6),(HI+1.0,14),(HI+1.7,-3)]),0,0))
        cr=ss(t,HI-.12,HI)*(1-rec); q.update(hiR=(20*cr-6*(1-cr),5,0),knR=86*cr+6,hiL=(-82*cr+4*(1-cr),-7,0),knL=86*cr+6)
        if hop>0: q.update(hiR=(-30*j*(1-dn)+20*dn,6,0),knR=70*j*(1-dn)+86*dn,hiL=(-60*j*(1-dn)-60*dn,-6,0),knL=80)
        r.put(cx_,cy_,tr(t,[(0,14),(JU,10),(HI,18),(HI+1.7,4)])); r.pose(t,plant=False,hipz=(2.24-1.06*cr),hop=hop/r.dim[8],wind=tr(t,[(0,.35),(BO,.45),(BO+.2,.95),(JU,.7),(HI,.98),(HI+1.2,.6)]),sway=.3*math.sin(t*7),**q)
        sw(r,tr(t,[(0,140),(UPT-.3,140),(UPT+.3,176),(JU,176),(JU+.2,96),(HI-.10,90),(HI,118),(HI+1.0,118),(HI+1.7,140)])); face(r,t,'down' if t<UPT-.25 else 'focus' if t<BO else 'grit',seed=9); gl.scale=(1,1,1) if on else (.001,)*3; r.rib.scale=(1.2,)*3
        fk=.75+.25*math.sin(t*61)*math.sin(t*37); lt.energy=on*fk*(60 if t<BO+.25 else 34)*(t<HI-.05); lo.energy=(30*fk+190*math.exp(-(t-HI)*5)*fk) if t>HI else 0; lb.energy=60+on*fk*(380 if t<BO+.3 else 220)+(900*math.exp(-(t-HI)*4) if t>HI else 0)
        for i,(f,(x,d,rz)) in enumerate(zip(fo,F)):
            w=max(0,t-HI-.03*i-.05); adv=1-math.exp(-t*.7); X_=x*(1.18-.18*adv); f.put(*at(d,X_),rz); st=min(1,t/1.2)
            if w<=0: g=walk(t*6+i,18*(1-ss(t,1.0,1.5)),6); lean=ss(t,BO,BO+.25); f.pose(t,wind=.2+.5*on,seed=i,**{**g,'shR':(-70-20*math.sin(i),0,20),'elR':-40,'shL':(-20-70*lean,-10,20*lean),'elL':-30-60*lean,'T':(8-22*lean,0,0)}); sw(f,74)
            else:
                v=(2.6,3.0,3.4)[i]; far=1-math.exp(-w*1.6); sg=(-1,1,1)[i]; px_,py_=at(d+far*2.2,X_+sg*far*1.9); hz=max(0,v*w*1.25-4.2*w*w); f.pos=(px_,py_,0); f.pose(t,plant=False,hipz=max(.42,2.0-2.2*w) if hz<=0 else 2.0,hop=hz/.42,wind=.9,seed=i,root=(-min(88,260*w),0,rz+sg*60*min(1,w*2)),shR=(-150,-40,0),shL=(-140,45,0),elR=-20,elL=-30,hiR=(-40,10,0),hiL=(-70,-10,0),knR=40,knL=60); sw(f,60)
            face(f,t,'grit')
        gd=(cx_,cy_,.02); hv=(cx_,cy_-.75,.05); c=win((cx_,cy_,1.45),1.30,.5,.56); up=win((cx_,cy_,1.9),1.0,.5,.56); fc=win(headpos(r,-.12),3.1,.5,.42); sl=win((cx_,cy_,1.2),1.16,.5,.56); en=win((cx_,cy_,1.75),2.0,.5,.46)
        W_=mixw(c,up,ss(t,0,UPT+.35)) if t<BO+.42 else mixw(fc,(fc[0],fc[1],fc[2]*1.12),(t-BO-.42)/.8) if t<JU-.16 else sl if t<HI+.9 else mixw(sl,en,ss(t,HI+.9,HI+2.2))
        return dict(win=W_,shake=[(BO,30),(BO+.12,22),(HI,46),(HI+.13,30),(HI+.3,16)],bloom=.38,fx=[('storm',[.25,.95,BO,BO+.2,JU+.1,HI,HI+.18,HI+.8,HI+1.35,HI+1.9]),('rocks',.35,gd,1.75,26,HI),('aura',BO,r,1.),('bolt',.95,(cx_-3.5,cy_+14,2.),.22,.05),('bolt',BO,r.S,.62,.10),('arcs',BO,r,r.S,1. if t<HI+1.2 else .7),('bolt',JU+.12,r.S,.40,-.16),('cracks',HI,hv,3.4),('shock',HI,hv,5.2),('shock',HI+.12,hv,3.6),('bolt',HI,hv,.40,.02),('bolt',HI+.10,(*at(9.3,-1.9),.05),.36,-.12),('bolt',HI+.20,(*at(9.5,1.9),.05),.36,.14),('burst',HI,(*hv[:2],.4),.45),('dust',HI,(*hv[:2],.05),2.4,16),('bolt',HI+1.9,(cx_+3.,cy_+16,2.),.25,.05),('flash',BO,.7),('flash',HI,.8),('zoomb',BO,(cx_,cy_,2.2),.10),('zoomb',HI,(cx_,cy_,.6),.22),('split',BO,14),('split',HI,24),('eyes',BO,r)])
    return tick
W,S_,O,ab=sys.argv[1:5]; run(int(W),int(S_),O,[int(x) for x in ab.split(',')] if ',' in ab or '-' not in ab else range(*map(int,ab.split('-'))))
