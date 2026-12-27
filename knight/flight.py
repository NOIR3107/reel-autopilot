"""Look test 2: Rook flies (episode 7 body). python flight.py <width> <samples> <out folder> <a-b | a,b,c>"""
import sys,os; __file__=os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),'scene.py'); s=open(__file__).read(); exec(s[:s.index("if __name__=='__main__'")])
from mathutils import Euler
FPS=30; LN={}; _S=[('launch',52),('soar',80),('hover',84),('dive',26),('impact',90)]; _f=0; TL=dict(fps=30,lines={},shots=[])
for a_,n_ in _S: TL['shots'].append(dict(id=a_,f0=_f,f1=_f+n_)); _f+=n_
TL['frames']=_f
def hero(L_=2.1): r=wield(cast(rook_ep(7)),'wood',L_,rib=True); r.gl=prop(box('gb',(.33,.13,L_+.4),glowm('#a56bff',3.2),r.S,(0,0,1.62),bev=.05,taper=.8)); return r
def fly(p,t,C,rx,rz,roll=0,**k):
    """body centre at C, leaning forward rx degrees (90 = flat, head first), turned rz, rolled round its own length"""
    off=Euler((D(rx),0,D(rz))).to_matrix()@Vector((0,0,2.75*p.dim[8])); q=Vector(C)-off; p.pos=tuple(q); p.rz=rz; p.pose(t,**{**dict(plant=False,hipz=p.dim[0]+p.dim[1],root=(rx,0,rz),hip=(0,0,roll)),**k})
def foes(F): return [wield(cast(P('ra','man',SKIN['a'],'foe')),'steel',2.4) for _ in F]
def crowd(fo,F,t,HI,back=0.):
    for i,(f,(x,d,rz)) in enumerate(zip(fo,F)):
        w=t-HI-.03*i-.04
        if w<=0:
            st=ss(t,0,.5); f.put(*at(d,x*(1.12-.12*st)),rz); f.pose(t,wind=.4,seed=i,hiR=(14,4,0),hiL=(-16,-4,0),knR=10,knL=14,shR=(-70-20*math.sin(i),0,20),elR=-40,shL=(-70,-10,20),elL=-80,T=(-10,0,0),N=(-12*back,0,0)); sw(f,74)
        else:
            v=(2.6,3.2,2.9,3.5,3.0,2.7)[i%6]; far=1-math.exp(-w*1.7); sg=1 if x>0 else -1; near=d<7; px_,py_=at(d+(far*2.4 if not near else -far*1.2),x+sg*far*(2.1 if not near else 2.8)); hz=max(0,v*w*1.35-4.2*w*w); f.pos=(px_,py_,0); f.rz=rz
            f.pose(t,plant=False,hipz=max(.42,2.0-2.2*w) if hz<=0 else 2.0,hop=hz/.42,wind=.9,seed=i,root=(-min(88,270*w),0,rz+sg*60*min(1,w*2)),shR=(-150,-40,0),shL=(-140,45,0),elR=-20,elL=-30,hiR=(-40,10,0),hiL=(-70,-10,0),knR=40,knL=60); sw(f,60)
        face(f,t,'grit')
G0=7.9
def s_launch():
    meadow('night',((6.9,-2.2,2.2),)); r=hero(); cx_,cy_=at(G0,0.); lt=lamp('POINT',(cx_,cy_-.7,2.9),0,0,'#a884ff',.25); lo=lamp('POINT',(cx_,cy_-1.0,.9),0,0,'#a884ff',.25); lb=lamp('AREA',(cx_+.4,cy_+2.2,3.4),(cx_,cy_,1.2),0,'#b49aff',1.6); F=[(-1.75,8.9,24),(1.80,9.1,-26),(.95,10.9,-8),(-.95,11.2,8)]; fo=foes(F); BO,CR,UP_=.22,.62,1.02
    zp=lambda t: 0 if t<UP_ else 26*(t-UP_)**1.7
    def tick(t):
        c=ss(t,CR,CR+.26)*(1-ss(t,UP_-.06,UP_+.05)); up=ss(t,UP_-.06,UP_+.08); q=dict(shR=tr(t,[(0,(-170,-6,0)),(CR,(-170,-6,0)),(CR+.28,(40,20,0)),(UP_+.08,(-176,-4,0))]),elR=tr(t,[(0,-6),(CR+.2,-24),(UP_+.08,-4)]),shL=tr(t,[(0,(20,-44,0)),(CR+.28,(46,-36,0)),(UP_+.08,(16,-14,0))]),elL=tr(t,[(0,-36),(UP_,-20)]),T=(tr(t,[(0,-14),(CR,-8),(CR+.28,34),(UP_+.08,-8)]),0,0),N=(tr(t,[(0,-14),(CR+.28,-34),(UP_+.08,-24)]),0,0),hiR=(-78*c+6*up,6,0),knR=96*c+10*up+4,hiL=(-70*c+12*up,-7,0),knL=92*c+26*up+4)
        r.put(cx_,cy_,10,zp(t)); r.pose(t,plant=False,hipz=2.24-1.15*c,wind=tr(t,[(0,.9),(CR,.7),(UP_,.5),(UP_+.1,.12)]),sway=.3*math.sin(t*9),**q); sw(r,tr(t,[(0,176),(CR,176),(CR+.28,120),(UP_+.08,176)])); face(r,t,'grit',seed=9); fk=.75+.25*math.sin(t*61)*math.sin(t*37); lt.energy=fk*42*(1-up); lo.energy=90*fk*c+230*fk*math.exp(-max(0,t-UP_)*5)*(t>UP_); lb.energy=(320*fk+900*math.exp(-max(0,t-UP_)*4)*(t>UP_)); crowd(fo,F,t,UP_)
        gd=(cx_,cy_,.02); a=win((cx_,cy_,1.75),1.02,.5,.56); b=win((cx_,cy_,1.5),1.22,.5,.56); 
        return dict(win=mixw(a,b,ss(t,.3,UP_)) if t<UP_ else mixw(b,win((cx_,cy_,2.6),1.0,.5,.52),ss(t,UP_,UP_+.35)),shake=[(BO,30),(UP_,48),(UP_+.12,30)],bloom=.36,fx=[('storm',[0,BO,BO+.2,CR,UP_,UP_+.15,UP_+.3]),('skybolts',5),('rocks',-.6,gd,1.8,30,UP_),('aura',-1,r,1.1),('bolt',BO,r.S,.6,.10),('bolt',CR+.08,r.S,.34,-.18),('arcs',-1,r,r.S,1.5),('cracks',UP_-.2,gd,3.2),('shock',UP_,gd,5.4),('shock',UP_+.10,gd,3.4),('dust',UP_,(cx_,cy_,.05),2.6,18),('burst',UP_,(cx_,cy_,.4),.5),('trail',UP_,lambda u:(cx_,cy_,zp(u)+.6),.45),('bolt',UP_,gd,.34,.0),('flash',BO,.55),('flash',UP_,.8),('zoomb',BO,(cx_,cy_,2.4),.08),('zoomb',UP_,(cx_,cy_,1.),.20),('split',UP_,22),('eyes',-1,r)])
    return tick
def s_soar():
    camset('sky'); lights('sky'); r=hero(); lt=lamp('POINT',(0,-1.4,31.6),0,0,'#a884ff',.3); RO=1.25
    path=lambda t: (tr(t,[(-.4,-3.6),(.45,-.75),(1.7,.35),(DUR+.1,3.2)]),tr(t,[(-.4,1.6),(.6,0),(DUR,-1.0)]),tr(t,[(-.4,28.6),(.5,30.7),(1.6,31.7),(DUR+.1,34.4)])+.10*math.sin(t*3.1))
    def tick(t):
        roll=360*ss(t,RO,RO+.62); fly(r,t,path(t),tr(t,[(0,58),(.6,70),(1.7,64),(DUR,44)]),tr(t,[(0,44),(1.2,30),(1.9,30),(DUR,52)]),roll,wind=.16+.05*math.sin(t*13),sway=.28*math.sin(t*8),shR=(-168+3*math.sin(t*9),14,0),elR=-5,shL=(22+4*math.sin(t*7),-20,0),elL=-16,T=(-8+2*math.sin(t*5),0,0),N=(-44,0,tr(t,[(0,0),(.7,-22),(1.2,-8)])),hiR=(8+4*math.sin(t*6),3,0),knR=10,hiL=(16+4*math.sin(t*6+1.5),-3,0),knL=30); sw(r,176); face(r,t,'grit',seed=9); fk=.75+.25*math.sin(t*61)*math.sin(t*37); lt.energy=30*fk
        c=path(t); a=win((c[0]*.55,0,31.25+(c[2]-31.2)*.55),1.36,.5,.5); return dict(win=a,pan=(t*.10,-t*.07),shake=[(RO+.3,14)],bloom=.36,fx=[('rush',1.15,-.75,1.),('skybolts',7),('lines',0,DUR+1,-33),('aura',-1,r,.8),('trail',-1,path,.55),('arcs',-1,r,r.S,1.3),('eyes',-1,r)])
    return tick
def s_hover():
    camset('sky'); lights('sky'); r=hero(); lt=lamp('POINT',(-.5,-1.2,33.2),0,0,'#a884ff',.3); lk=lamp('AREA',(.5,2.6,33),(0,0,31.4),0,'#b79cff',2.2); CO=.42
    def tick(t):
        k=ss(t,0,.45); z=31.05+.10*math.sin(t*1.9)+.25*k; fly(r,t,(0,0,z),tr(t,[(0,34),(.45,0),(DUR,-6)]),tr(t,[(0,30),(.5,8),(DUR,-4)]),0,wind=tr(t,[(0,.4),(.5,.9),(DUR,.97)]),sway=.35*math.sin(t*6),shR=tr(t,[(0,(-174,-4,0)),(.5,(-174,-10,0)),(DUR,(-172,-12,0))]),elR=-6,shL=tr(t,[(0,(20,-18,0)),(.55,(16,-64,0)),(DUR,(10,-74,0))]),elL=tr(t,[(0,-14),(.6,-34)]),T=(tr(t,[(0,-4),(.6,-12),(DUR,-16)]),0,0),N=(tr(t,[(0,-26),(.5,-8),(1.5,4),(DUR,6)]),0,0),hiR=(10,5,0),knR=14,hiL=(-16+3*math.sin(t*2),-6,0),knL=52); sw(r,176); face(r,t,'grit',seed=9); fk=.7+.3*math.sin(t*61)*math.sin(t*37); on=ss(t,CO,CO+.2); lt.energy=(24+50*on)*fk; lk.energy=(200+750*on)*fk
        a=win((0,0,31.9),1.0,.5,.52); b=win((0,0,31.8),1.32,.5,.50); fc=win(headpos(r,0),1,.5,.5); hd_=r.b['H']; bpy.context.view_layer.update(); hp=hd_.matrix_world.translation; fc=win((hp.x,hp.y,hp.z-.25),3.0+.35*(t-1.85),.5,.43)
        return dict(win=mixw(a,b,ss(t,.2,1.85)) if t<1.85 else fc,pan=(.36+t*.02,-.2-t*.015),shake=[(CO,34)]+[(CO+.22*i,13) for i in range(1,9)],bloom=.36,fx=[('rush',.20,-.05,.8),('skybolts',9),('aura',-1,r,1.2),('halo',.55,r,1.15,3),('converge',CO,r.S,7,1.85),('arcs',-1,r,r.S,2.0),('flash',CO,.75),('zoomb',CO,(0,0,32.6),.14),('split',CO,18),('flash',1.85,.5),('split',1.85,14),('eyes',-1,r)])
    return tick
def s_dive():
    camset('sky'); lights('sky'); r=hero(); lt=lamp('POINT',(0,-1.4,31.6),0,0,'#a884ff',.3); path=lambda t: (tr(t,[(-.3,.9),(DUR,-.25)]),tr(t,[(-.3,2.),(DUR,-1.6)]),tr(t,[(-.35,35.2),(.25,31.9),(DUR,30.6)]))
    def tick(t): fly(r,t,path(t),tr(t,[(0,132),(.4,150),(DUR,156)]),24,40*math.sin(t*3),wind=.14,sway=.25*math.sin(t*12),shR=(-174,-4,0),elR=-5,shL=(26,-20,0),elL=-14,T=(-6,0,0),N=(-30,0,0),hiR=(8,3,0),knR=8,hiL=(18,-3,0),knL=34); sw(r,176); face(r,t,'grit',seed=9); lt.energy=36; return dict(win=win((0,0,31.4),1.12,.5,.5),pan=(.5,.1+t*.35),shake=[(i*.1,9) for i in range(9)],bloom=.36,fx=[('rush',.05,2.6,1.),('skybolts',9),('lines',-1,9,90),('aura',-1,r,1.1),('trail',-1,path,.6),('arcs',-1,r,r.S,1.8),('eyes',-1,r)])
    return tick
def s_impact():
    meadow('night',((6.9,-2.2,2.2),)); r=hero(); cx_,cy_=at(G0,0.); lt=lamp('POINT',(cx_,cy_-.8,2.7),0,0,'#a884ff',.25); lo=lamp('POINT',(cx_,cy_-1.0,.9),0,0,'#a884ff',.25); lb=lamp('AREA',(cx_+.4,cy_+2.2,3.4),(cx_,cy_,1.2),0,'#b49aff',1.6); F=[(-1.55,8.7,24),(1.60,8.9,-26),(.80,10.9,-8),(-.85,11.2,8),(-1.35,6.3,150),(1.40,6.4,-150)]; fo=foes(F); HI,RI=.46,1.45; zp=lambda t: 0 if t>=HI else 30*(HI-t)
    def tick(t):
        rec=ss(t,RI,RI+.8); cr=1-rec; fl=(1.0*rec+.08*math.sin((t-RI)*2.4)*rec); fk=.75+.25*math.sin(t*61)*math.sin(t*37)
        if t<HI: fly(r,t,(cx_,cy_,zp(t)+1.2),160,14,wind=.12,shR=(-174,-4,0),shL=(26,-20,0),N=(-30,0,0)); sw(r,176)
        else:
            r.put(cx_,cy_,tr(t,[(HI,18),(RI+.8,2)]),fl); r.pose(t,plant=False,hipz=2.24-1.06*cr,wind=tr(t,[(HI,.98),(RI,.75),(RI+.8,.92)]),sway=.3*math.sin(t*6),shR=tr(t,[(RI,(-46,0,10)),(RI+.7,(10,34,0))]),elR=tr(t,[(RI,-4),(RI+.7,-14)]),shL=tr(t,[(HI,(30,-46,0)),(RI,(26,-40,0)),(RI+.7,(8,-46,0))]),elL=-24,T=(tr(t,[(HI,38),(RI,32),(RI+.8,-6)]),0,0),N=(tr(t,[(HI,-6),(RI-.2,16),(RI+.6,2)]),0,0),hiR=(20*cr+6*rec,5,0),knR=86*cr+12*rec,hiL=(-82*cr-14*rec,-7,0),knL=86*cr+46*rec); sw(r,tr(t,[(HI,118),(RI,118),(RI+.7,150)]))
        face(r,t,'grit',seed=9); w=max(0,t-HI); lt.energy=40*fk*rec; lo.energy=(300*math.exp(-w*4)+30)*fk*(t>HI); lb.energy=60+(1300*math.exp(-w*3)+300)*fk*(t>HI); crowd(fo,F,t,HI,1.)
        gd=(cx_,cy_,.02); hv=(cx_,cy_-.75,.05); a=win((cx_,cy_,1.75),1.0,.5,.56); sl=win((cx_,cy_,1.3),1.10,.5,.56); en=win((cx_,cy_,2.35),1.36,.5,.50); ring=[('bolt',HI+.10+.07*i,(*at(G0+1.6*math.sin(i*1.26+.4),2.0*math.cos(i*1.26+.4)),.05),.42,.10*math.cos(i*2.)) for i in range(6)]
        return dict(win=a if t<HI else mixw(sl,en,ss(t,RI-.1,RI+1.2)),shake=[(HI,60),(HI+.12,42),(HI+.28,28),(HI+.45,16)],bloom=.36,fx=[('storm',[0,.2,HI,HI+.15,HI+.3,HI+.6,HI+1.0,HI+1.35,HI+1.9]),('skybolts',6),('trail',-1,lambda u:(cx_,cy_,zp(min(u,HI))+1.2),.30) if t<HI+.12 else('motes',0),('bolt',HI,hv,.55,.02),('bolt',HI+.05,hv,.45,-.22),*ring,('aura',HI,r,1.2),('halo',RI+.5,r,1.2,2),('arcs',HI,r,r.S,2.0 if t<RI+1 else 1.3),('cracks',HI,hv,4.6),('shock',HI,hv,6.4),('shock',HI+.12,hv,4.4),('shock',HI+.26,hv,2.8),('rocks',HI-.4,gd,2.4,34,HI),('rocks',RI-.2,gd,1.9,24),('burst',HI,(*hv[:2],.4),.5),('dust',HI,(*hv[:2],.05),3.0,20),('flash',HI,.95),('zoomb',HI,(cx_,cy_,.6),.28),('split',HI,30),('eyes',HI,r)])
    return tick
if __name__=='__main__': W,S_,O,ab=sys.argv[1:5]; run(int(W),int(S_),O,[int(x) for x in ab.split(',')] if ',' in ab or '-' not in ab else range(*map(int,ab.split('-'))))
