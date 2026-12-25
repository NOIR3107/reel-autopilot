import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../kit/kit.py')).read())
# ================= materials
TX,TY,TR,TH=-4.6,7.5,3.3,40.; S=math.sin; C_=math.cos; PI=math.pi; K1=1.25  # tower centre, radius, height; size of the cast
def uvmat(name,tx,su,sv,tint,k=.5,bump=1.2):
    m=N(name); c=m.n('TexCoord'); mp=m.n('Mapping'); mp.inputs['Scale'].default_value=(su,sv,1); m.l(c.outputs['UV'],mp.inputs[0]); q=scan(m,tx,mp.outputs[0],0); g=m.n('NewGeometry'); n=m.noise(g.outputs['Position'],.35,8,.7); co=m.mixc(k,q['diff'],hexc(tint),'MULTIPLY'); m.l(m.mixc(m.math('MULTIPLY',mask(m,n,.42,.7),.55),co,hexc('#5d5a3a'),'MULTIPLY'),m.b.inputs['Base Color']); m.l(q['rough'],m.b.inputs['Roughness']); m.bump(q['disp'],bump,.09); return m.m
def cobble():
    m=N('cob'); q=flat(m,'cobblestone_floor_08',.3); g=m.n('NewGeometry'); n=m.noise(g.outputs['Position'],.22,8,.65); m.l(m.mixc(.8,q['diff'],m.ramp(n,[(.3,'#a38c6c'),(.55,'#e6d3b0'),(.75,'#f7ead0')]),'MULTIPLY'),m.b.inputs['Base Color']); m.l(q['rough'],m.b.inputs['Roughness']); m.bump(q['disp'],1.,.08); return m.m
def striped(name,a,b,n,duty,tx=None,thin=.35,off=0.): # cloth with stripes along the mesh attribute "st"; light shines through it
    m=N(name); u=m.n('Attribute',attribute_name='st'); f=m.math('FRACT',m.math('ADD',m.math('MULTIPLY',u.outputs['Fac'],n),100.5+off),0.); c=m.mixc(m.math('LESS_THAN',f,duty),hexc(a),hexc(b))
    if tx: q=scan(m,tx,m.coord((1.6,)*3,False)); c=m.mixc(.55,c,q['diff'],'MULTIPLY'); m.bump(q['disp'],.5,.01)
    m.l(c,m.b.inputs['Base Color']); m.b.inputs['Roughness'].default_value=.85; t=m.n('BsdfTranslucent'); m.l(c,t.inputs[0]); x=m.n('MixShader'); x.inputs[0].default_value=thin; m.l(m.b.outputs[0],x.inputs[1]); m.l(t.outputs[0],x.inputs[2]); m.l(x.outputs[0],m.t.nodes['Material Output'].inputs[0]); return m.m
SHEET=striped('sheet','#fffaf0','#3f78b8',3.5,.2,'rough_linen',.4); BROLLY=striped('brolly','#c92f27','#fff3d8',.5,.5,None,.4); AWN=striped('awn','#c92f27','#fff6e2',1.6,.5,None,.3)
def crust():
    m=N('crust'); n=m.noise(m.coord((5.,)*3),2.,8,.7); m.l(m.ramp(n,[(.3,'#8a4a1a'),(.5,'#c98436'),(.72,'#f0c583')]),m.b.inputs['Base Color']); m.b.inputs['Roughness'].default_value=.55; m.bump(n,.6,.02); return m.m
CRUST=crust(); STRAW=N('straw'); _a=STRAW.n('Attribute',attribute_name='k'); STRAW.l(STRAW.ramp(_a.outputs['Fac'],[(0.,'#a8772a'),(.5,'#e0b04a'),(1.,'#fbe08c')]),STRAW.b.inputs['Base Color']); STRAW.b.inputs['Roughness'].default_value=.6; STRAW=STRAW.m
ROOFT=scanned('tiles','clay_roof_tiles_02',.42,'#f0a07a',.55,1.4); TOWER=uvmat('towerm','castle_wall_varriation',6,.3,'#f0dcb8'); TOP=scanned('topm','medieval_blocks_05',.4,'#f2dfba',.5,1.2,world=True); BLK=scanned('blk','medieval_blocks_05',.5,'#f2dcb4',.5,1.2); DARK=paintmat('dark','#1b1a1d',.12); PLK=scanned('plk','wood_planks',.6,'#e0b27c',.5)
# ================= building bits
land=lambda x,y:(lambda r:ss(r,44,130)*(34*fbm(x*.016+3,y*.016,2,5)-9)+ss(r,150,330)*70*fbm(x*.008,y*.008+5,8,5)+(fbm(x*.5,y*.5,5,3)-.5)*.35*ss(r,30,40)-.06)(np.hypot(x,y-5))
def tube(r,z0,z1,mat,loc=(0,0),n=64,r1=None,vk=1.):
    zs=np.linspace(z0,z1,max(2,int((z1-z0)/2)+1)); a=np.linspace(0,2*PI,n+1); A_,Z=np.meshgrid(a,zs); rr=r+((r1 if r1 is not None else r)-r)*(Z-z0)/(z1-z0); o=grid(loc[0]+rr*np.cos(A_),loc[1]+rr*np.sin(A_),Z,mat,'tube'); me=o.data; uv=me.uv_layers.new(); ix=np.zeros(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',ix); q=np.stack([A_.ravel()/(2*PI),Z.ravel()*vk],1)[ix]; uv.data.foreach_set('uv',q.astype(np.float32).ravel()); return o
def template(f):
    global COL; c=bpy.data.collections.new('tpl'); old=COL; COL=c
    try: f()
    finally: COL=old
    return c
def inst(c,loc,rz=0,s=1.): e=bpy.data.objects.new('inst',None); e.instance_type='COLLECTION'; e.instance_collection=c; COL.objects.link(e); e.location=loc; e.rotation_euler=(0,0,rz); e.scale=(s,)*3; return e
def gable(w,d,z,h,wall,over=.35,th=.14,cx=0,cy=0): # triangular ends and two tiled slopes, ridge along x
    a,b=w/2,d/2; me=bpy.data.meshes.new('gable'); me.from_pydata([(cx-a,cy-b,z),(cx-a,cy+b,z),(cx-a,cy,z+h),(cx+a,cy-b,z),(cx+a,cy+b,z),(cx+a,cy,z+h)],[],[(0,2,1),(3,4,5),(0,3,5,2),(1,2,5,4)]); obj('gable',me,wall); an=math.atan2(h,b); ln=math.hypot(b,h)+over
    for q in(-1,1): box((w+2*over,ln,th),ROOFT,(cx,cy+q*(b/2+over*.42),z+h/2-over*.28+.06),(-q*an,0,0),.02)
    box((w+2*over+.1,.26,.2),ROOFT,(cx,cy,z+h+.1),bev=.08)
def window(x,y,z,w,h,sh): # frame, dark glass and two shutters on a wall that faces -y
    box((w,.06,h),DARK,(x,y,z)); [box((.08,.12,h+.12),OAK,(x+q*w/2,y-.03,z)) for q in(-1,0,1)]; [box((w+.2,.12,.08),OAK,(x,y-.03,z+q*h/2)) for q in(-1,0,1)]; [box((w*.52,.06,h+.05),sh,(x+q*(w*.79),y-.05,z)) for q in(-1,1)]; box((w+.5,.26,.07),OAK,(x,y-.12,z-h/2-.08))
def house(col,sh,w,d,h,g):
    def f():
        W=scanned('wall'+col,'painted_plaster_wall',.4,col,.75); T=OLD; box((w,d,h),W,(0,0,h/2),bev=.03); gable(w,d,h,g,W); box((w+.12,d+.12,.6),BLK,(0,0,.3),bev=.05); y=-d/2-.03
        for z in(h*.5,h-.09): box((w+.06,.16,.2),T,(0,y,z))
        for x in np.linspace(-w/2+.08,w/2-.08,4): box((.18,.16,h-.6),T,(x,y,h/2+.3))
        for q in(-1,1): beam((q*w*.47,y,h*.53),(q*w*.2,y,h*.95),.14,.14,T)
        window(-w*.24,y,h*.76,.85,1.,sh); window(w*.24,y,h*.76,.85,1.,sh); window(w*.24,y,h*.27,.9,1.05,sh); box((1.05,.12,2.),PLK,(-w*.22,y-.02,1.)); [box((.14,.18,2.1),T,(-w*.22+q*.58,y-.03,1.05)) for q in(-1,1)]; box((1.35,.18,.16),T,(-w*.22,y-.03,2.1)); box((.7,.7,g+.9),BLK,(w*.28,d*.12,h+g*.62),bev=.04); [lathe([(.11,0),(.15,.35)],ROOFT,(w*.28+q,d*.12,h+g*1.07+.45),seg=12) for q in(-.17,.17)]
        for q in(-1,1): box((.06,.8,.9),DARK,(q*(w/2+.02),0,h*.72)); box((.1,1.,.1),OAK,(q*(w/2+.05),0,h*.72-.5))
    return f
def loaf(loc,s=1.,rz=0.,long=1.,parent=None): o=lathe([(.001,-.34*long),(.07,-.31*long),(.12,-.2*long),(.135,0),(.12,.2*long),(.07,.31*long),(.001,.34*long)],CRUST,loc,(0,PI/2,rz),16,parent); o.scale=(s*.85,s,s); return o
def town(near=True,ex=.3):
    global EXP; EXP=ex; q=random.Random(4); sky('kloofendal_48d_partly_cloudy_puresky',.8,.6,((-.6,-.62,.55),4.6,'#ffdcab',.012))
    f=lambda a,b,n:np.linspace(a,b,n); xs=np.concatenate([f(-330,-70,50)[:-1],f(-70,70,150),f(70,330,50)[1:]]); ys=np.concatenate([f(-60,90,150)[:-1],f(90,420,80)]); X,Y=np.meshgrid(xs,ys); grid(X,Y,land(X,Y),ground(-30),'land')
    a,r=np.meshgrid(np.linspace(0,2*PI,181),np.linspace(0,1,40)); rad=36+5*(fbm(np.cos(a)*3+9,np.sin(a)*3+9,4,4)-.5)*2; X,Y=r*rad*np.cos(a),5+r*rad*np.sin(a); grid(X,Y,.02+(fbm(X*.7,Y*.7,2,3)-.5)*.05-.25*r**12,cobble(),'square')
    H4=[template(house(c,paintmat('sh'+s,s,.5),*k)) for c,s,*k in(('#f6e6c4','#3f7d7a',6.,5.2,5.4,2.7),('#efc79a','#8a3a2c',5.2,5.6,6.,3.),('#e4e8dc','#44688f',7.,5.,5.,2.6),('#f2c9b0','#5a7a3c',5.4,5.2,6.4,3.2))]; i=0
    for rr,step in((20.5,6.9),(30,8.),(40,9.5),(52,12.),(66,16.)):
        a=-.5 if rr<25 else -.35+q.random()*.2
        while a<PI+.45:
            if q.random()<(1. if rr<25 else .86): rj=rr+q.uniform(-1,1)*(.5 if rr<25 else 2.); x,y=rj*C_(a),5+rj*S(a); inst(H4[i%4],(x,y,float(land(np.array([x]),np.array([y]))[0])-.1),math.atan2(-C_(a),S(a))+q.uniform(-.1,.1),q.uniform(.92,1.08)); i+=1+q.randrange(2)
            a+=step/rr
    # church, trees, haze
    box((5,5,13),BLK,(17,44,6.5),bev=.05); lathe([(3.9,0),(2.2,3.),(.02,12)],ROOFT,(17,44,13),(0,0,PI/4),4); box((7,12,7),BLK,(17,52,3.5)); box((1.3,.1,2.4),DARK,(17,41.45,10))
    tr=0
    while tr<150:
        a,d=q.uniform(-.3,PI+.3),q.uniform(42,175)**1.; x,y=d*C_(a),5+d*S(a)
        if d<72 and q.random()<.55: continue
        put('island_tree_02',(x,y,H(x,y)-.2),q.uniform(1.5,3.)*(1+.004*d),rr=q); tr+=1
    hz=mistmat('#dfe9f0',.34,.5); [card((x,y,z),w,h,hz) for x,y,z,w,h in((-30,110,16,170,34),(40,150,24,220,46),(0,230,40,420,90))]
    tower(); bakery()
    if near: # things that stand about in the square
        put('wine_barrel_01',(-1.6,1.6,0),1.25,.3); put('wine_barrel_01',(-.75,1.9,0),1.25,1.); put('wine_barrel_01',(8.6,-.4,0),1.3,2.); put('wooden_crate_02',(8.2,-1.5,0),1.5,.4); put('wooden_crate_02',(8.3,-1.4,.66),1.3,.9); put('planter_box_01',(1.7,-1.1,0),1.5,0); put('shrub_02',(1.7,-1.,.4),.55,0,k=1); put('wooden_bucket_01',(7.7,-2.2,0),1.3); put('wicker_basket_01',(1.4,-1.9,0),2.,.4)
def tower():
    tube(TR,-.5,TH-1.7,TOWER,(TX,TY)); tube(TR+.25,-.5,1.4,TOWER,(TX,TY)); q=random.Random(9)
    for z in np.arange(5.5,37,5.3): lathe([(TR-.05,-.2),(TR+.2,-.12),(TR+.24,.1),(TR-.05,.22)],BLK,(TX,TY,z),seg=64)
    for i in range(260): # stones that stick out
        a=q.uniform(-PI,.35); z=q.uniform(1.6,37.6); box((q.uniform(.3,.7),.3,q.uniform(.2,.34)),BLK,(TX+(TR-.05)*C_(a),TY+(TR-.05)*S(a),z),(0,0,a+PI/2),.035)
    for z,a in((8.3,-1.),(13.4,-.5),(18.9,-1.15),(24.1,-.45),(29.6,-1.),(34.6,-.55)): p=(TX+TR*C_(a),TY+TR*S(a)); [box(s,m,(p[0]+C_(a)*o,p[1]+S(a)*o,z+dz),(0,0,a+PI/2)) for s,m,o,dz in(((.7,.16,1.4),DARK,.02,0),((1.1,.3,.22),BLK,.08,.82),((1.1,.36,.2),BLK,.1,-.8),((.2,.28,1.5),BLK,.07,0))][:3]
    # the top
    lathe([(TR,-1.9),(TR+.1,-1.7),(4.05,-.75),(4.15,-.6),(4.15,.22),(3.8,.22),(3.8,0)],BLK,(TX,TY,TH),seg=72); lathe([(0.001,0),(3.9,0)],TOP,(TX,TY,TH),seg=64)
    for a in np.linspace(.02,PI-.02,11): box((.82,.42,1.05),BLK,(TX+3.95*C_(a),TY+3.95*S(a),TH+.7),(0,0,a+PI/2),.05)
    for a in np.linspace(-PI,PI,31): box((.3,.5,.55),BLK,(TX+3.72*C_(a),TY+3.72*S(a),TH-1.05),(0,0,a+PI/2),.04)
    x,y=TX-2.1,TY+2.4; tube(1.05,TH,TH+2.7,TOWER,(x,y),40); lathe([(1.4,-.1),(1.3,0),(.02,1.9)],ROOFT,(x,y,TH+2.7),seg=32); box((1.,.14,1.9),PLK,(x+.1,y-1.03,TH+.95)); [box((1.3,.2,.16),OLD,(x+.1,y-1.02,TH+z)) for z in(1.95,)]; [box((.14,.2,2.),OLD,(x+.1+k,y-1.03,TH+1.)) for k in(-.56,.56)]; rod((x,y,TH+4.4),(x,y,TH+5.6),.03,IRON)
    for i in(-1,0,1): box((.27,3.,.08),PINE if i else OAK,(TX+1.3+i*.29,TY-4.3,TH+.27)) # the plank
VANE=[]
def topset(): # what lives on the tower top: bed, washing line, vane. returns tick
    town(False); x,y=TX-2.1,TY+2.4; v=bpy.data.objects.new('vane',None); COL.objects.link(v); v.location=(x,y,TH+5.45); beam((-.7,0,0),(.6,0,0),.05,.05,IRON,parent=v); box((.4,.04,.34),IRON,(-.6,0,.06),parent=v); box((.26,.04,.26),IRON,(.62,0,0),(0,PI/4,0),parent=v); lathe([(.001,-.1),(.1,0),(.001,.1)],BRASS,(0,0,.1),seg=16,parent=v)
    b=put('old_bed_frame',(TX-1.9,TY-.35,TH),1.15,PI/2); box((2.1,1.,.34),scanned('matt','rough_linen',1.2,'#e9d9b8'),(TX-1.9,TY-.35,TH+.62),bev=.14); box((.55,.8,.24),scanned('pill','rough_linen',1.2,'#ffffff',.2),(TX-2.6,TY-.35,TH+.9),(0,-.2,0),.11)
    P0,P1=V((x+.9,y-.5,TH+2.6)),V((TX+3.1,TY+1.9,TH+2.9)); rod(P1-V((0,0,2.9)),P1+V((0,0,.1)),.05,OAK); put('wooden_crate_01',(TX+2.7,TY-.2,TH),1.4,.3); put('wine_barrel_01',(TX+2.9,TY+1.,TH),1.1,.4); put('wooden_bucket_01',(TX+2.1,TY+.6,TH),1.2); CL=[(.3,.55,.8,cloth('c1','#c9452f')),(.48,.5,.62,cloth('c2','#3f7d4a')),(.64,.42,.75,cloth('c3','#e8b24a')),(.8,.5,.6,cloth('c4','#7d5cb0'))]; ln=lambda k:P0.lerp(P1,k)-V((0,0,.55*4*k*(1-k)*.5))
    def at(t,wash=True):
        v.rotation_euler=(0,0,t*3.4+.9*S(t*2.3)); rope_at([ln(k) for k in np.linspace(0,1,14)],.018,ROPE)
        for i,(k,w,h,m) in enumerate(CL if wash else ()): U,Q=np.meshgrid(np.linspace(-.5,.5,9),np.linspace(0,1,9)); p=ln(k); wd=S(t*5+i)*.22+.3; cloth_grid(p.x+U*w,p.y-.02-(Q**1.5)*h*wd+.05*np.sin(U*8+t*9+i)*Q,p.z-Q*h*(.95-.1*wd),m)
    return at
def bakery():
    W=scanned('bwall','painted_plaster_wall',.4,'#f7e2b6',.75); x0,x1,y0,y1=2.4,7.2,-1.,2.8; b=lambda xa,xb,ya,yb,za,zb,m,bv=.02:box((xb-xa,yb-ya,zb-za),m,((xa+xb)/2,(ya+yb)/2,(za+zb)/2),bev=bv)
    b(x0,3.3,y0,y0+.3,0,4.4,W); b(6.3,x1,y0,y0+.3,0,4.4,W); b(3.3,6.3,y0,y0+.3,0,1.1,W); b(3.3,6.3,y0,y0+.3,4.05,4.4,W); b(x0,x1,y1-.3,y1,0,4.4,W)
    for x in(x0,x1-.3): b(x+.004,x+.296,y0+.02,0,0,4.38,W); b(x+.004,x+.296,2.2,y1-.02,0,4.38,W); b(x,x+.3,0,2.2,0,.95,W); b(x,x+.3,0,2.2,3.95,4.4,W); q=x+(0 if x==x0 else .3); [b(q-.1,q+.1,ya,yb,za,zb,OAK) for ya,yb,za,zb in((-.12,.05,.85,4.05),(2.15,2.32,.85,4.05),(-.12,2.32,.85,1.),(-.12,2.32,3.9,4.08))]
    b(x0+.1,x1-.1,y0+.1,y1-.1,.0,.75,PLK); b(x0-.1,x1+.1,y0-.35,y1+.1,4.4,6.9,W,.04); gable(4.9,4.2,6.9,2.6,W,cx=4.8,cy=.87); b(x0-.06,x1+.06,y0-.06,y1+.06,0,.55,BLK,.05); y=y0-.38
    for z in(4.45,6.82): box((5.1,.18,.22),OLD,(4.8,y,z))
    for x in(2.42,3.6,4.8,6.,7.18): box((.18,.18,2.4),OLD,(x,y,5.65))
    [beam((4.8+q*2.3,y,4.6),(4.8+q*1.3,y,6.7),.14,.14,OLD) for q in(-1,1)]; [window(4.8+q*.6,y,5.75,.62,1.,paintmat('bsh','#3f7d7a',.5)) for q in(-1,1)]; [b(xa,xb,y0-.06,y0+.1,za,zb,OAK) for xa,xb,za,zb in((3.18,3.34,1.,4.1),(6.26,6.42,1.,4.1),(3.18,6.42,3.98,4.14))]; b(3.1,6.5,y0-.5,y0+.45,1.08,1.2,PLK,.03); [beam((x,y0-.05,.6),(x,y0-.42,1.08),.1,.1,OAK) for x in(3.4,4.8,6.2)]
    # shelves of bread, a warm lamp, the sign
    for z in(1.9,2.7,3.5): b(2.9,6.7,2.05,2.5,z-.05,z,PLK); [loaf((3.2+i*.46,2.25,z+.12),.95,.2*((i*7)%3-1)+PI/2*((i+int(z))%2)) for i in range(8)]
    bulb((4.8,.6,3.9),140,'#ffc27a',.2); bulb((5.6,-.7,3.7),55,'#ffd9a8',.2); s=bpy.data.objects.new('sign',None); COL.objects.link(s); s.location=(2.75,-1.55,5.2); rod((2.75,-1.3,5.5),(2.75,-2.5,5.5),.035,IRON); loaf((2.75,-2.05,5.05),2.4,PI/2,.95); [rod((2.75,-2.05+q,5.5),(2.75,-2.05+q,5.2),.015,IRON) for q in(-.35,.35)]
def awning(k=0.): # striped, bends down by k at the middle; call it from tick
    U,Q=np.meshgrid(np.linspace(-1,1,61),np.linspace(0,1,14)); d=np.exp(-((U*2.1-.1)/.8)**2)*k; X=4.8+U*2.05; Y=-1.3-Q*1.45; Z=4.42-Q*.62-d*np.sin(Q*PI*.62)-.05*np.sin(Q*PI); o=grid(X,Y,Z,AWN,'awn',st=U*2.05); TMP.append(o); q=np.linspace(0,1,4); U,Q=np.meshgrid(np.linspace(-1,1,241),q); d=np.exp(-((U*2.1-.1)/.8)**2)*k; TMP.append(grid(4.8+U*2.05,-2.75+U*0-.02,3.8-d*.93-Q*(.24+.1*np.abs(np.sin(U*2.05*1.6*PI))),AWN,'awn',st=U*2.05)); [rope_at([(4.8+s*2.05,-1.3,3.3),(4.8+s*2.05,-2.73,3.78)],.025,IRON) for s in(-1,1)]
# ================= hay
def strawmesh(P,D,w,k): n=len(P); s=np.cross(D,rngs.normal(size=(n,3))); s/=np.linalg.norm(s,axis=1,keepdims=True)+1e-9; s*=w; v=np.stack([P-D-s,P-D+s,P+D+s,P+D-s],1).reshape(-1,3); return mesh(v,np.arange(n*4).reshape(-1,4),STRAW,'straw',False,k=np.repeat(k,4))
rngs=np.random.default_rng(5); HAYB=None
def cart(x,y): # the hay cart, on one handle
    e=bpy.data.objects.new('cart',None); COL.objects.link(e); e.location=(x,y,0); box((2.9,1.6,.12),PLK,(0,0,.92),parent=e); [box((2.95,.08,.42),PLK if i%2 else OAK,(0,s*.8,1.14),parent=e) for i,s in enumerate((-1,1))]; [box((.08,1.6,.42),OAK,(s*1.45,0,1.14),parent=e) for s in(-1,1)]; [beam((-1.3,s*.45,.88),(-3.,s*.45,.45),.1,.1,OAK,parent=e) for s in(-1,1)]
    for s in(-1,1): t=lathe([(.62,-.06),(.76,-.06),(.76,.06),(.62,.06),(.62,-.06)],OLD,(.3,s*.92,.75),(PI/2,0,0),36,e); [beam((.3-.68*C_(a),s*.92,.75-.68*S(a)),(.3+.68*C_(a),s*.92,.75+.68*S(a)),.07,.07,OAK,parent=e) for a in np.linspace(0,PI,6)[:-1]]; lathe([(.001,-.14),(.13,-.14),(.13,.14),(.001,.14)],IRON,(.3,s*.92,.75),(PI/2,0,0),16,e)
    hm=N('haym'); q=scan(hm,'riet_01',hm.coord((1.1,)*3)); hm.l(hm.mixc(.7,q['diff'],hexc('#f0c860'),'MULTIPLY'),hm.b.inputs['Base Color']); hm.bump(q['disp'],1.,.08); U,Q=np.meshgrid(np.linspace(-1,1,50),np.linspace(-1,1,40)); f=lambda U,Q:1.15+1.05*np.clip(1-np.abs(U)**2.6,0,1)**.6*np.clip(1-np.abs(Q)**2.6,0,1)**.6+(fbm(U*3+5,Q*3+5,3,4)-.5)*.35; m=grid(U*1.45,Q*.82,f(U,Q),hm.m,'hay'); m.parent=e
    n=9000; u,q=rngs.uniform(-1,1,n),rngs.uniform(-1,1,n); P=np.stack([u*1.5,q*.88,f(u,q)+rngs.uniform(-.03,.07,n)],1); D=rngs.normal(size=(n,3))*[1,1,.45]; D/=np.linalg.norm(D,axis=1,keepdims=True); D*=rngs.uniform(.07,.2,(n,1)); s=strawmesh(P,D,.006,rngs.random(n)); s.parent=e; return e
class Hay: # straw thrown up at t0
    def __init__(s,c,t0,n=1500,sp=2.2,up=4.4): g=rngs; s.c=np.array(c); s.t0=t0; s.p=g.normal(size=(n,3))*[.5,.35,.12]; s.v=g.normal(size=(n,3))*[sp,sp*.7,sp*.8]+[0,-.6,up]; s.d=g.normal(size=(n,3)); s.d/=np.linalg.norm(s.d,axis=1,keepdims=True); s.w=g.uniform(-9,9,n); s.l=g.uniform(.05,.15,(n,1)); s.k=g.random(n)
    def at(s,t):
        u=t-s.t0
        if u<=0: return
        q=(1-math.exp(-1.6*u))/1.6; P=s.c+s.p+s.v*q+[0,0,-3.2*u*u*(1 if u<1 else 1)]; a=s.w*u; D=s.d*np.cos(a)[:,None]+np.cross([.3,1,.2],s.d)*np.sin(a)[:,None]; k=P[:,2]>.05; TMP.append(strawmesh(P[k],D[k]*s.l[k],.008,s.k[k]))
# ================= people, sheet, umbrella
class Man(Act): # an Act that knows its size, may be another picture size and can be turned round
    def __init__(s,names,p=(0,0,0),k=K1,rz=0.,w=1500,h=1500): s.c=Cut(names,w,h,k); s.o=s.c.o; s.p=V(p); s.rz=rz; s.k=k; s.o.rotation_euler=(0,0,rz); s.o.location=s.p; s.sd=R.random()*6; s.fl=1
    def go(s,t,name,p,lean=0.,sq=.02,rate=7.,flip=False,k=1.): s.c.show(name); b=S(t*rate+s.sd); s.o.location=p; s.o.rotation_euler=(0,lean,s.rz); s.o.scale=((-1 if flip else 1)*(1-sq*b)*k,1,(1+sq*b)*k)
    def pt(s,x,y,q=1.): return s.o.location+s.o.rotation_euler.to_matrix()@V((x*q*PX*s.k*s.o.scale.x,0,-y*q*PX*s.k*s.o.scale.z))
    def off(s): s.o.location=OFF
HH=850*PX*K1
def hang(m,t,name,Hp,th,sq=.015): u=V((S(th),0,C_(th))); m.go(t,name,Hp-u*HH,th,sq); return u
def canopy(t,Hp,th,R_=1.9,op=1.,hole=0.,L=1.75,tip=0.,ropes=True,m=None,sd=0.,loose=None,fl_=1.):
    """The bed sheet as a parachute: Hp = where the ropes meet, th = tilt, op 0 (a flapping rag) .. 1 (open), hole = radius of the hole, tip = extra tilt of the cloth alone."""
    a_=th+tip; u=V((S(a_),0,C_(a_))); e1=V((C_(a_),0,-S(a_))); e2=V((0,1,0)); a,r=np.meshgrid(np.linspace(0,2*PI,129),np.linspace(max(hole,.0),1,30)); c4=np.cos(4*(a-PI/4)); sq=1+.15*c4*r**2; hgt=mix(1.35*R_,.66*R_,op)
    rad=R_*mix(.13,1,op)*sq*np.sin(r*PI*.46)/S(PI*.46)*(1+(1-op)*.55*np.sin(7*a+t*11+r*5)*r); z=L*mix(.55,1,op)+hgt*np.cos(r*PI*.45)*mix(1.4*(1.05-r)/(np.cos(r*PI*.45)+.05),1,op) if op<.999 else L+hgt*np.cos(r*PI*.45)
    z=z-.16*R_*r**5*c4*op+(.035+.12*(1-op))*fl_*r**2*np.sin(6*a+t*19+sd)*1.; rad=rad+.03*r*np.sin(8*a)*op; x=rad*np.cos(a); y=rad*np.sin(a)*.9; w=(1-op)*(np.sin(z*3.2-t*15)*.28*(z-L*.5)); x=x+w
    G_=[Hp[i]+x*e1[i]+y*e2[i]+z*u[i] for i in range(3)]; TMP.append(grid(*G_,m or SHEET,'canopy',st=r*np.cos(a)*sq+.143))
    P=lambda i,j:V((G_[0][i,j],G_[1][i,j],G_[2][i,j])); CR=[P(-1,int(k)) for k in(16,48,80,112)] # corners: right back, left back, left front, right front
    rope_at([P(-1,j) for j in range(0,129,2)],.022,ROPE); 
    if hole: rope_at([P(0,j) for j in range(0,129,3)],.04,REDT)
    for i,c in enumerate(CR if ropes else ()):
        if loose==i: continue
        s=1 if i in(0,3) else -1; h=Hp+V((C_(th),0,-S(th)))*(s*200*PX*K1)+V((0,.03 if i<2 else -.03,0)); rope_at([c,h],.02,ROPE); rope_at([h,Hp-V((S(th),0,C_(th)))*(540*PX*K1)+V((C_(th),0,-S(th)))*(s*.27)+V((0,-.03,0))],.02,ROPE)
    return CR,u,P
REDT=cloth('redt','#d23a2a')
def brolly(t,hp,th,k,fly_=None): # k 1 = open, 0 = blown inside out. fly_: (offset, tilt) of the torn off canopy
    u=V((S(th),0,C_(th))); e1=V((C_(th),0,-S(th))); L=1.0; a,r=np.meshgrid(np.linspace(0,2*PI,97),np.linspace(0,1,14)); sc_=1-.09*r**2*(1-np.abs(np.cos(4*a))); x=r*mix(.74,1.08,k)*sc_; z=mix(.02+.78*r**1.5,.36*(1-r**2.1),k)+.02*np.sin(8*a+t*31)*r; c=hp+u*L; e2=V((0,1,0)); d=u; q1=e1
    if fly_: c=c+fly_[0]; q=th+fly_[1]; d=V((S(q),0,C_(q))); q1=V((C_(q),0,-S(q)))
    G_=[c[i]+x*np.cos(a)*q1[i]+x*np.sin(a)*e2[i]+z*d[i] for i in range(3)]; TMP.append(grid(*G_,BROLLY,'brolly',st=a/(2*PI)*8+.001)); [rope_at([V((G_[0][i,j],G_[1][i,j],G_[2][i,j]))-d*.012 for i in range(0,14)],.011,IRON) for j in range(0,96,12)]
    rope_at([hp-u*.2,hp+u*(L+.42 if not fly_ else L)],.022,OAK); h=[hp-u*.2+e1*(.09-.09*C_(q))-u*.1*S(q) for q in np.linspace(0,PI,8)]; rope_at(h,.028,OLD)
def pop(t,t0): u=t-t0; return 1. if u<0 else (-.22*math.exp(-u*7)*C_(u*38)+.04*S(t*23)) # open -> inside out, with a wobble
class Birds:
    def __init__(s,L,k=.62): s.L=L; s.a=[Man([f'bird{i}' for i in range(3)],k=k,w=560,h=560) for _ in L]
    def at(s,t):
        for i,(a,(p,v,t0)) in enumerate(zip(s.a,s.L)): u=max(0,t-t0); a.go(t,f'bird{int(t*16+i)%3}',V(p)+V(v)*u+V((0,0,.12*S(t*9+i))),-.2 if v[0]>0 else .2,.03,9,v[0]<0)
floatp=lambda t,n,r=6:f'{n}{int(t*r)%4}'
DX,DY=-1.15,3.3 # the falling line beside the tower
# ================= the shots
def fallcam(P,y=-5.5,up=2.7,to=1.45,dx=.25,fov=50,f=5.): p=V(P); look(p+V((dx,y,up)),p+V((0,0,to)),fov,p+V((0,0,1.)),f)
def s_hook(): # falling; the umbrella pops inside out, then tears off
    town(False); M=Man([f'fall{i}' for i in range(4)]+[f'fallb{i}' for i in range(4)]); HT=Man(['hat'],w=460,h=460); PO,QU=CUE; HO=PO+.5; v=8.8; z=lambda t:37.4-v*t; B_=Birds([((DX+.9,DY+.6,z(.75)+.6),(2.6,-.6,1.),.1),((DX+1.3,DY-.4,z(1.0)+.4),(3.,.2,1.6),.4),((DX-.5,DY+.9,z(1.25)+.8),(-1.6,-.6,1.4),.6),((DX+.6,DY+1.2,z(1.75)+.2),(2.2,0,1.8),1.),((DX+1.2,DY-.2,z(2.35)+.4),(2.4,0,1.5),1.7)])
    def tick(t):
        th=.13*S(t*6.1)+.05*S(t*15); P=V((DX+.12*S(t*4),DY,z(t))); M.go(t,(f'fall{int(t*11)%4}' if t<HO else f'fallb{int(t*11)%4}'),P,th,.03,17); h=M.pt(170,-905); u=max(0,t-QU); brolly(t,h,th+.1*S(t*11),pop(t,PO),(V((.5*u,.3*u,5.5*u+6*u*u)),2.5*u) if u else None)
        q=t-HO; HT.go(t,'hat',M.pt(0,-815)+V((.35*q,-.1,.85*q+.5*q*q)),.35*S(q*5)+th*.5,.02,9) if q>0 else HT.off(); B_.at(t); k=math.exp(-((t-PO-.18)/.22)**2); s=shake(t,[(PO,.13),(QU,.09)])+V((.025*S(t*37),0,.025*S(t*43)))
        fallcam(P,-6.1+.5*sm(sg(t,1.6,3)),2.7,1.8+.4*k-.35*sm(sg(t,QU+.2,QU+.8)),.25+.25*S(t*1.2)); cam.location+=s
    return tick
CX,CY=2.75,-3.5
def s_hay(): # lands in the hay, the baker leans out and laughs; the hat comes last
    town(); LA,TK,HL=CUE; look((3.75,-10.6,1.75),(3.8,0,2.72),46,(3.4,-2.5,2),4.); e=cart(CX,CY); HY=Hay((CX,CY,2.1),LA); H2=Hay((CX,CY,2.),LA+.75,300,1.2,2.6); M=Man(['fallb0','fallb1']+[f'hayb{i}' for i in range(3)]); B=Man([f'btalk{i}' for i in range(4)]+[f'blaugh{i}' for i in range(3)]+['bwork0'],k=1.32); HT=Man(['hat','hatflat'],k=1.25,w=460,h=460); HT2=Man(['hatflat'],k=1.25,w=460,h=300); LF=[(loaf((0,0,0),1.25,.3*i,1.2),3.6+i*.62,-1.25+.1*(i%2)) for i in range(4)]
    fk=bpy.data.objects.new('fork',None); COL.objects.link(fk); rod((0,0,0),(0,0,1.75),.035,OAK,fk); [curve([[(0,0,1.7),(q*.6,0,1.76),(q,0,1.95),(q,0,2.3)]],.018,IRON,parent=fk) for q in(-.17,0,.17)]; fk.location=(CX+1.0,CY-.75,.75); fk.rotation_euler=(0,.1,0)
    PF=Puffs((CX,CY-.6,1.9),LA,9,'d',.9,2.6,1.6,.8); BD=Birds([((CX-.2,CY+3,3.6),(2.2,.8,1.4),LA),((CX+.6,CY+2.4,3.2),(-2.6,.8,1.6),LA+.05)],.5)
    def tick(t):
        u=t-LA; b=.16*math.exp(-max(0,u)*5)*S(max(0,u)*22)*(u>0); e.scale=(1,1,1-b); e.location=(CX,CY,.05*abs(b)); awning(.0)
        if u<0: M.go(t,'fallb0',(CX+.2,CY-.35,1.05-u*13),.3)
        else: M.go(t,f'hayb{[0,0,1,2,0,1][int(u*5)%6]}',(CX+.2,CY-.35,1.05+1.*math.exp(-u*3.4)*abs(S(u*6))-.1*S(min(1,u*3)*PI)),.1*S(t*6)*math.exp(-u*.4),.05*math.exp(-u)+.02,13)
        HY.at(t); H2.at(t); PF.at(t); BD.at(t); k=E3((t-.3)/.3); on=TK<t<HL-.1
        B.go(t,'bwork0' if t<.42 else fl(t,['btalk1','btalk0','btalk3','btalk2'],7) if on else fl(t,[f'blaugh{i}' for i in range(3)],8),(5.3-.05*k,-.35-.62*k,.75+.05*abs(S(t*9))*(t>.4)),(-.09*k+.05*S(t*8)),.03,11)
        for i,(o,x,y) in enumerate(LF): w=max(0,u-.02*i); o.location=(x,y,1.36+.55*abs(S(w*7+i*.3))*math.exp(-w*2.6)*(w>0)); o.rotation_euler=(.6*S(w*9)*math.exp(-w*2),PI/2,.3*i)
        tip=V((CX+1.0+.22,CY-.8,2.91)); q=t-HL; HT2.off(); HT.off()
        if -1.<q<0: HT.go(t,'hat',tip+V((.5*S(q*5),0,-2.6*q)),.5*S(q*6),.02)
        elif q>=0: HT2.go(t,'hatflat',tip+V((0,0,-.02)),.12*S(q*20)*math.exp(-q*4),.3*math.exp(-q*8)*S(q*30),1)
        fk.rotation_euler=(0,.1+.1*S(max(0,q)*24)*math.exp(-max(0,q)*4),0); cam.location=V((3.75+.03*t,-10.75+.2*t,1.7))+shake(t,[(LA,.22),(HL,.04)])
    return tick
def topcam(t,p=(1.7,-9.3,2.3),to=(.55,-1.5,1.42),fov=46): look((TX+p[0],TY+p[1],TH+p[2]),(TX+to[0],TY+to[1],TH+to[2]),fov,(TX+to[0],TY-2,TH+1),4.5)
def drape(t,P0,P1,back,w=1.7,n=(26,20),amp=.16): # the sheet held by one edge (P0,P1), streaming along "back"
    U,Q=np.meshgrid(np.linspace(0,1,n[0]),np.linspace(0,1,n[1])); wv=np.sin(Q*7-t*13+U*2)*amp*Q; b=V(back); return [P0[i]+(P1[i]-P0[i])*U+b[i]*Q*w+(wv if i==2 else .6*wv*(i==1)) for i in range(3)],U
def s_sheet(): # pulls the sheet from under the cat and jumps
    T=topset(); YK,LP=CUE; M=Man([f'pull{i}' for i in range(3)]+[f'runs{i}' for i in range(6)]+['leap0','leap1']); CT=Man(['catnap','catjump'],k=.8,w=800,h=700); PF=Puffs((TX-1.5,TY-.8,TH+.9),YK,6,'w',.6,1.6,1.,.7); BD=Man([f'bird{i}' for i in range(3)],k=.55,w=560,h=560); ST=V((TX-.05,TY-1.7,TH+.02)); ED=V((TX+1.3,TY-5.2,TH+.33)); GO=YK+.62
    U,Q=np.meshgrid(np.linspace(0,1,26),np.linspace(0,1,20)); bx=TX-2.85+U*2.; by=TY+.25-Q*1.35; bz=TH+.86-np.clip((Q-.72)*2.2,0,9)*.75+.03*np.sin(U*9+Q*7)
    def tick(t):
        T(t); k=sm(sg(t,GO,LP)); u=t-LP; p=ST.lerp(ED,k) if u<0 else ED+V((1.3*u,-.5*u,2.4*u-6.5*u*u)); 
        if t<GO: q=sg(t,YK,GO); M.go(t,'pull0' if t<YK-.12 else 'pull1' if t<YK+.3 else 'pull2',p+V((-.35*(1-q)-.08*S(t*20)*(t<YK),0,0)),.12*S(t*9)*(t<YK)+.1*q,.03,11,True)
        elif u<0: M.go(t,f'runs{int(t*14)%6}',p+V((0,0,.12*abs(S(t*15)))),.06,.03,14)
        else: M.go(t,'leap0' if u<.35 else 'leap1',p,.12*S(u*5),.03,9)
        hl,hr=(M.pt(200,-450),M.pt(270,-440)) if t<GO else (M.pt(-190,-900),M.pt(190,-900)); bk=V((-.9,.55,.28)) if u<0 else V((-.7,.5,.55)); a,uu=drape(t,hl,hr if t>=GO else hl+V((0,-.7,-.1)),bk,1.9); 
        if t>=GO: ex=np.clip(sg(t,GO,GO+.4),0,1); a=[a[i]+(U-.5)*(1.1*ex if i==0 else 0) for i in range(3)]
        w=np.clip((t-YK-.0-.22*(1-U)*1.)/.3,0,1); w=w*w*(3-2*w); cloth_grid2(bx+(a[0]-bx)*w,by+(a[1]-by)*w,bz+(a[2]-bz)*w+.5*np.sin(w*PI)*(t<GO+.3),SHEET,Q*2-1)
        c=t-YK
        if c<.12: CT.go(t,'catnap',(TX-2.0,TY-1.05,TH+.9),0,.03,3)
        else: q=c-.12; x=TX-2.+2.1*q; z=TH+.9+3.4*q-4.9*q*q; on=z<TH+.02 and q>.3; CT.go(t,'catjump' if q<.95 else 'catnap',(TX-2.+min(2.1*q,1.65),TY-1.1-1.1*min(q,.8),max(TH+.02,z)),(-.35+q*.9 if q<.7 else 0),.03,8)
        PF.at(t); BD.go(t,f'bird{int(t*15)%3}',V((TX+2.4-1.1*t,TY-.2,TH+2.2+.35*S(t*5)+.3*t)),.1,.03,9,True); a_=.32*sm(sg(t,0,DUR)); topcam(t,(.5+.9*k,-9.2-2.9*k,2.5+.3*k),(-.75+1.75*k,-1.4-1.6*k,1.25+.25*k)); cam.location+=shake(t,[(YK,.07),(LP,.05)])
    return tick
def cloth_grid2(X,Y,Z,mat,st): TMP.append(grid(X,Y,Z,mat,'cloth',st=st)); return TMP[-1]
def cocoon(t,M,k,spin): # the sheet twisted round him, from shins to nose; k 0..1 = how far it has wound up
    a,z=np.meshgrid(np.linspace(0,2*PI,73),np.linspace(0,1,44)); z=z*max(.02,k); body=np.sin(np.clip(z*1.02+.02,0,1)*PI)**.45; r=(.30+.17*body)*(1+.10*np.sin(3*a+z*15+spin)+.03*np.sin(9*a+z*30)); r[z>.97*k]*=.93; x=r*np.cos(a); y=r*np.sin(a)*1.05; h=.36+z*1.12; o=M.o; e=o.rotation_euler.to_matrix(); u=e@V((0,0,1)); q=e@V((1,0,0)); L=o.location; TMP.append(grid(L.x+x*q.x+h*u.x,L.y+y,L.z+x*q.z+h*u.z,SHEET,'wrap',st=z*1.7+a/(2*PI)*.2857)); return L+u*(.36+max(.02,k)*1.12)
def s_wrap(): # the sheet will not open, it winds round him; off the awning into the hay
    town(); WR,BO=CUE; M=Man([f'dive{i}' for i in range(3)]+[f'wrap{i}' for i in range(4)]); cart(CX,CY); A0_,B0=V((DX+.2,DY-.6,35.)),V((4.9,-2.15,3.95)); HY=Hay((CX,CY,2.1),BO+.62,1300); PF=Puffs((4.9,-2.4,4.1),BO,7,'d',.7,2.2,1.,.7); B=Man(['bwork0','bwork1','bup3','bup0'],k=1.32)
    BD=Birds([((1.2,1.6,24),(2.4,0,1.6),.3),((.4,2.2,17),(-2.4,.4,1.6),.9)]); AP=1.25; HD=.62 # height above the awning, time in the air
    def tick(t):
        k=sm(sg(t,WR-.1,WR+.75)); u=t-BO; q=(min(t,BO)/BO); q=.75*q+.25*q*q
        if u<0: p=A0_.lerp(B0,q); th=.16*S(t*6)*(1-k)+(t-WR)*7.2*(t>WR)*0+.35*S(t*7.5)*k; dip=0
        else:
            dip=1.05*math.exp(-u*6)*S(min(u*13,PI))*(u<.25)+.18*math.exp(-u*5)*S(u*25)*(u>=.25); a0=.14; w=sg(u,a0,HD); 
            p=B0+V((0,0,-.75*S(min(1,u/a0)*PI/2))) if u<a0 else V((mix(4.9,CX,w),mix(-2.15,CY-.35,w),mix(3.2,1.35,w)+2.2*4*w*(1-w))); th=.35*S(BO*7.5)*(1-w)-2*PI*sm(w)
            if u>=HD: r=u-HD; p=V((CX,CY-.35,1.35+.35*math.exp(-r*5)*abs(S(r*9)))); th=.12*S(r*9)*math.exp(-r*2)
        M.go(t,f'dive{int(t*12)%3}' if t<WR+.12 else f'wrap{int(t*9)%4}',p,th,.03+.22*(0<u<.14),17); h=M.pt(0,-860); 
        tail=cocoon(t,M,k,t*13) if k>0 else M.pt(0,-400)
        if k<1: # the rest still streams up from his hands
            hl,hr=M.pt(-200,-880),M.pt(200,-880); s=mix(1,.25,k); a,U=drape(t*1.4,hl.lerp(tail,k),hr.lerp(tail,k),V((.12*S(t*8),.1,1)),2.6*s,(26,34),.3); tw=.5*S(t*7)+a[2]*0; w=(U-.5)*.9*(1-k); cloth_grid2(a[0]+w*np.cos(a[2]*1.5+t*9),a[1]+w*np.sin(a[2]*1.5+t*9),a[2],SHEET,U*2-1)
        else: hl=tail; a,U=drape(t*1.4,hl-V((.1,0,0)),hl+V((.12,0,0)),V((.35*S(t*9),0,1 if u<.62 else .25)),.55,(8,14),.1); cloth_grid2(*a,SHEET,U*.3)
        awning(max(0,dip) if u>=0 else 0); HY.at(t); PF.at(t); BD.at(t); B.go(t,fl(t,['bup3','bup0'],5) if t>BO-.5 else fl(t,['bwork0','bwork1'],3),(5.6,-.5,.75),0,.03,10)
        s=shake(t,[(BO,.16),(BO+HD,.14)]); g=sm(sg(t,BO-.55,BO-.02)); P=V((p.x if u<0 else mix(p.x,3.9,.55),p.y,max(p.z,2.0))); c1=P+V((.2,-5.6,1.6)); c2=V((3.85,-11.2,3.1)); t1=P+V((0,0,1.35)); t2=V((3.9,-2,3.05)); look(c1.lerp(c2,g)+s,t1.lerp(t2,g),50,p,5.)
    return tick
def hung(t,x0,x1,y,z1,h,amp=.09,pull=0.): # the sheet pegged on a line across the tower top
    U,Q=np.meshgrid(np.linspace(0,1,40),np.linspace(0,1,24)); return x0+(x1-x0)*U,y-amp*Q*(1+np.sin(U*6+t*4.5))-pull*Q**2,z1-h*Q-.10*4*U*(1-U)*(1-Q)*.6+.05*np.sin(U*9+t*7)*Q,U,Q
def s_tie(): # knots at the belt, one rope catches the bread
    T=topset(); KN,TU=CUE; M=Man([f'tie{i}' for i in range(4)],k=1.45); P=V((TX+.35,TY-2.7,TH+.02)); LF=loaf((0,0,0),1.7,0,1.9); BK=Prop('wooden_crate_02',None,1.05); BK.at((TX+2.15,TY-2.5,TH),(0,0,PI/2)); BD=Birds([((TX-1.5,TY+.4,TH+3.),(1.5,0,.3),.2)],.55); zt=TH+3.15; x0,x1,ys=TX-1.35,TX+2.35,TY-1.6
    [rod((x,ys+.05,TH),(x,ys+.05,zt+.15),.05,OAK) for x in(x0-.1,x1+.1)]
    def tick(t):
        T(t,False); tug=[KN+i*.3 for i in range(8)]; j=max((q for q in tug if q<=t),default=None); u=t-j if j is not None else 9; pl=math.exp(-u*7)*S(min(u*18,PI)); big=t-TU; pb=math.exp(-max(0,big)*5)*(big>0)*S(min(max(0,big)*16,PI)); n='tie0' if t<KN-.05 else 'tie3' if big>.28 else fl(u,['tie1','tie2','tie1'],10) if u<.3 else 'tie0'; M.go(t,n,P+V((.05*S(t*5),0,.2*pb+.05*pl)),.05*S(t*7)+.06*pl,.03,12)
        X,Y,Z,U,Q=hung(t,x0,x1,ys,zt,1.75,.1,.35*pl+.5*pb); cloth_grid2(X,Y,Z,SHEET,U*2-1); rope_at([(X[0,i],Y[0,i]+.02,Z[0,i]) for i in range(0,40,3)],.02,ROPE); [rope_at([(X[0,i],Y[0,i]-.05,Z[0,i]+.08),(X[0,i],Y[0,i]-.05,Z[0,i]-.1)],.03,OAK) for i in(1,13,26,38)]
        g=lambda i,j:V((X[i,j],Y[i,j]-.02,Z[i,j])); by=M.pt(0,-312)+V((0,-.05,0)); hl,hr=M.pt({'tie0':-40,'tie1':-170,'tie2':-230,'tie3':-120}[n],-385),M.pt({'tie0':44,'tie1':170,'tie2':230,'tie3':120}[n],-385); sag=lambda a,b,s:[a.lerp(b,k)-V((0,.02,s*4*k*(1-k))) for k in np.linspace(0,1,12)]; s=.28*(1-pl)*(1-pb)+.02
        for c,h in((g(-1,1),hl),(g(-1,38),hr),(g(6,0),hl)): rope_at(sag(c,h+V((0,-.06,0)),s),.026,ROPE); rope_at([h+V((0,-.06,0)),by],.026,ROPE)
        for q in(-.07,.05): rope_at([by+V((q+.09*C_(a),-.04,.02+.06*S(a))) for a in np.linspace(0,6.28,12)],.024,ROPE)
        lp=V((TX+2.05,TY-3.,TH+.66+.42*pb+.08*pl)); LF.location=lp; LF.rotation_euler=(0,PI/2+.5*pb,.15+.2*pb); rope_at(sag(hr+V((0,-.06,0)),lp+V((-.25,0,.12)),s*.8),.026,ROPE); rope_at([lp+V((-.25,.2*C_(a),.2*S(a))) for a in np.linspace(0,6.28,14)],.026,ROPE)
        BD.at(t); topcam(t,(1.0+.18*t,-8.4+.22*t,1.9),(.75,-2.2,1.52),44); cam.location+=shake(t,[(TU,.04)])
    return tick
def s_open(): # it fills with a bang, he floats, then the swing starts
    town(False); OP,SW=CUE; M=Man([f'dive{i}' for i in range(3)]+[f'float{i}' for i in range(4)]+[f'swing{i}' for i in range(4)]); LF=loaf((0,0,0),1.2,0,1.8); X0,Y0=1.0,1.6; z0=33.; vf=9.; BD=Birds([((-1.4,3.4,24.6),(1.3,-.2,.1),1.),((3.4,3.,27.6),(-1.6,.1,.3),1.2)],.6); PF=Puffs((0,0,0),OP,8,'w',.8,3.,1.4,.7)
    zz=lambda t:z0-vf*t if t<OP else z0-vf*OP-1.5*(t-OP)-(vf-1.5)*(1-math.exp(-(t-OP)*9))/9+.35*math.exp(-(t-OP)*3)*S((t-OP)*9); b0=V((X0,Y0,zz(OP)+3.4)); PF.c=b0
    def tick(t):
        u=t-OP; op=0. if u<0 else 1-math.exp(-u*11)*C_(u*17); A_=.62*sm(sg(t,SW-.1,SW+1.1)); th=(.05*S(t*9) if u<0 else .06*S(u*2)*(1-sg(t,SW,SW+.5)))+A_*S((t-SW)*3.6)*(t>SW); Hp=V((X0+1.4*S(th)*-1.,Y0,zz(t))); u_=hang(M,t,f'dive{int(t*12)%3}' if u<0 else floatp(t,'float') if t<SW+.35 else floatp(t,'swing',9),Hp,th,.03); CR,uu,_=canopy(t,Hp,th,1.95,max(0,min(1.12,op)),loose=None); c=CR[3]
        dg=-th*1.5+.3*S(t*4); d=V((S(dg),0,-C_(dg)))*(1.15 if u>0 else .5)*(1 if u>0 else -1); l=c+d; rope_at([c,l],.018,ROPE); LF.location=l; LF.rotation_euler=(0,PI/2+.35*S(t*4),.2); PF.at(t); BD.at(t)
        fz=Hp.z+.55; cz=fz if u<0 else fz; s=shake(t,[(OP,.16)]); k=sm(sg(t,OP,OP+.5)); look(V((X0-.3+.5*t,Y0-mix(6.,7.5,k),cz+mix(1.6,1.1,k)))+s,(X0,Y0,cz+.25*k),52,(X0,Y0,cz),5.)
    return tick
def s_window(): # in at one side of the bakery, out at the other, in the baker's hat
    town(); IN=CUE[0]; M=Man([f'swing{i}' for i in range(4)]+[f'flour{i}' for i in range(3)]); B=Man(['bwork0','bwork1','bup3','bflour0','bflour1'],k=1.32); L=4.6; zc=6.7; ar=lambda t:(t-IN)*1.9+.99; th=lambda t:-1.*C_(min(PI,ar(t))+.22*max(0,ar(t)-PI))
    TIN=IN; TOUT=IN+.61; P1=Puffs((3.2,-.5,2.3),IN+.08,7,'w',.95,2.,1.4,.9); P2=Puffs((4.9,-.9,2.4),IN+.22,16,'w',1.25,3.2,2.2,1.5); P3=Puffs((7.5,.6,2.6),TOUT,9,'w',1.,2.4,1.4,1.1); SHU=[]
    for x,s in((2.38,-1),(7.22,1)):
        for y,q in((0,1),(2.2,-1)): e=bpy.data.objects.new('hinge',None); COL.objects.link(e); e.location=(x+s*.06,y,2.42); box((.07,1.08,2.9),paintmat('shu','#3f7d7a',.5),(0,q*.55,0),parent=e); [box((.1,.98,.12),OAK,(s*.03,q*.55,z),parent=e) for z in(-1.,1.)]; SHU.append((e,s,q))
    LF=[(loaf((0,0,0),1.2,.3*i,1.1),3.55+i*.48,V((R.uniform(-1,1.6),-1.6-R.random(),2.6+1.6*R.random()))) for i in range(6)]; SK=[lathe([(.001,0),(.3,0),(.36,.2),(.3,.6),(.12,.72),(.2,.86),(.001,.8)],scanned('sackm','rough_linen',2.,'#e8d6ae'),(3.75+.7*i,-.55,.75),seg=20) for i in range(1)]
    def tick(t):
        a=th(t); Hp=V((4.8+L*S(a),1.1,zc-L*C_(a)+1.05)); ins=TIN<t<TOUT; white=t>IN+.2; hang(M,t,(f'flour{int(t*8)%3}' if white else floatp(t,'swing',10)),Hp,-a*.75+.0,.04)
        # the sheet drags behind him through the window and fills again outside
        va=max(-1.,min(1.,(a+.0)/.4)); tr=.95 if t<IN+.35 else 1.; op=1-.97*sm(sg(t,IN-.34,IN-.06)) if t<TOUT+.12 else .03+.97*E3((t-TOUT-.12)/.4); lag=1.25*sm(sg(t,IN-.4,IN))*(1-sm(sg(t,TOUT+.1,TOUT+.45))); cth=-a*.9*(1-lag/1.25)-1.52*lag/1.25
        if not (IN+.1<t<TOUT-.12): canopy(t,Hp,cth,1.75,max(.02,op),L=1.6)
        for e,s,q in SHU: t0=IN-.12 if s<0 else TOUT-.1; u=t-t0; k=0 if u<0 else 1-math.exp(-u*5)*C_(u*14); e.rotation_euler=(0,0,q*s*-1*(2.1*min(1.15,k)+.0))
        u=t-IN-.18; hop=max(0,.3*math.exp(-u*3)*abs(S(u*8))) if u>0 else 0; B.go(t,fl(t,['bwork0','bwork1'],5) if u<-.35 else 'bup3' if u<0 else fl(t,['bflour0','bflour1'],6),(4.95+.25*min(1,max(0,u)*4),-.5,.75+hop),.0 if u<0 else .5*math.exp(-u*2)*S(u*11),.03+.1*math.exp(-max(0,u)*4)*(u>0),11)
        for o,x,v in LF: w_=t-IN-.15; p=V((x,-1.25,1.36))+(v*w_+V((0,0,-4.9*w_*w_)) if w_>0 else V((0,0,.02*abs(S(t*9))))); o.location=V((p.x,p.y,max(.12,p.z))); o.rotation_euler=(max(0,w_)*5 if p.z>.12 else 1.,PI/2,x)
        [q.at(t) for q in(P1,P2,P3)]; awning(.25*math.exp(-max(0,t-IN-.1)*4)*S(max(0,t-IN-.1)*20)); xc=mix(2.75,7.1,sm(sg(t,IN-.45,TOUT+.4))); look(V((xc,-11.2,2.7+.0*t))+shake(t,[(IN,.17),(TOUT-.05,.14)]),(xc+.1,0,3.25+.6*sm(sg(t,TOUT,TOUT+.6))),48,(xc,-.3,2.5),5.)
    return tick
def s_ham(): # heaves a ham on to his arms and jumps
    T=topset(); PK,JP=CUE; M=Man([f'ham{i}' for i in range(3)]+['hamjump','pull0','pull1'],k=1.4); ST=V((TX+.5,TY-2.4,TH+.02)); ED=V((TX+1.3,TY-5.3,TH+.33)); HM=Man(['hamobj'],k=1.4,w=460,h=560); BD=Birds([((TX+2.6,TY+.8,TH+2.6),(-1.3,0,.2),.1),((TX-2.,TY-1.5,TH+3.2),(1.6,-.4,.3),.8)],.55); PF=Puffs(ED,JP,5,'d',.6,1.6,.7,.6)
    def tick(t):
        T(t); u=t-JP; k=sm(sg(t,PK+.5,JP)); p=ST.lerp(ED,k) if u<0 else ED+V((.9*u,-.5*u,3.*u-6.*u*u)); 
        if t<PK+.12: M.go(t,fl(t,['pull0','pull1'],7),p+V((.35+.1*S(t*16),0,0)),.08*S(t*13),.03,12,True); HM.go(t,'hamobj',p+V((-.62+.12*S(t*16),-.06,0)),.18*S(t*16),.03)
        else: q=t-PK-.12; M.go(t,f'ham{int(t*7)%3}' if u<0 else 'hamjump',p+V((0,0,.14*abs(S(t*10))*(u<0)-.12*math.exp(-q*7))),.09*S(t*9),.05,15); HM.off()
        hs=M.pt(-60,-300),M.pt(60,-300); U,Q=np.meshgrid(np.linspace(0,1,30),np.linspace(0,1,26)); a,_=drape(t*.8,M.pt(-104,-480)+V((-.1,.12,0)),M.pt(104,-480)+V((.1,.12,0)),V((-.55,.75,-.35)) if u<0 else V((-.1,.3,1.)),1.9,(30,26),.14); cloth_grid2(a[0]+(U-.5)*Q*1.3,a[1],np.maximum(a[2],TH+.04+.02*np.sin(U*20)) if u<0 else a[2],SHEET,U*2-1)
        BD.at(t); PF.at(t); topcam(t,(.3+1.*k,-9.0-3.*k,2.2+.3*k),(.35+.85*k,-2.2-.8*k,1.35+.35*k),46); cam.location+=shake(t,[(PK+.14,.08),(JP,.05)])
    return tick
def s_harder(): # wild swings, the ham goes the other way, the dog follows the ham
    town(); HD=CUE[0]; M=Man([f'swing{i}' for i in range(4)]); HM=Man(['hamobj'],k=1.35,w=460,h=560); D=Man([f'dogrun{i}' for i in range(4)],k=.95,w=900,h=700); B=Man([f'blaugh{i}' for i in range(3)],k=1.3); BD=Birds([((-1.5,-2.6,5.6),(2.1,0,.5),.3),((4.6,-2.9,4.6),(-2.4,.2,.9),.9),((-.6,-2.2,7.),(1.6,.2,.4),1.6)],.6); w=2*PI/1.75; X0,Y0=1.75,-4.4; put('planter_box_01',(-1.7,.6,0),1.4,.2)
    ph=lambda t:w*(t+.32); am=lambda t:mix(.72,1.02,sm(sg(t,0,HD)))
    def tick(t):
        th=am(t)*S(ph(t)); piv=V((X0,Y0,7.0-.35*t)); Hp=piv+V((-1.8*S(th),0,-1.8*C_(th))); hang(M,t,floatp(t,'swing',10),Hp,th,.03); canopy(t,Hp,th,1.75,1.,L=1.55,tip=.12*S(ph(t)+.8)); bt=M.pt(0,-300); g=-1.05*S(ph(t)-.5)*-1.; hd=V((S(g),0,-C_(g))); hp=bt+hd*1.75; rope_at([bt+V((0,-.05,0)),hp+V((0,-.02,0))-hd*.25],.024,ROPE); HM.go(t,'hamobj',hp,-g,.02); HM.o.location=hp+hd*.62
        dx=lambda q:X0+(hx(q)-X0)*.92; hx=lambda q:(X0-1.8*S(am(q)*S(ph(q)))+1.75*S(1.05*S(ph(q)-.5))); x=dx(t-.14); v=dx(t-.1)-dx(t-.18); D.go(t,f'dogrun{int(t*15)%4}',(x,Y0-.5,.0+.14*abs(S(t*16))),-.08,.03,14,v<0); BD.at(t); B.go(t,fl(t,[f'blaugh{i}' for i in range(3)],7),(5.0,-.6,.75),.05*S(t*7),.03,11); awning()
        look(V((X0+.15*S(t*1.3),-15.2+.35*t,3.6))+V((0,0,0)),(X0,Y0,4.15),51,(X0,Y0,4),6.); cam.rotation_euler.rotate_axis('Z',.10*S(ph(t)))
    return tick
def s_air(): # the air under the cloth pours out on one side, then the other
    town(False); S1,S2=CUE; M=Man([f'green{i}' for i in range(4)]); G_=Man([f'birdg{i}' for i in range(3)],k=.62,w=560,h=560); X0,Y0=1.2,2.; Z0=24.; W=[Man(['wind0','wind1'],k=.95,w=680,h=560) for _ in range(12)]
    def th(t): return .16*S(t*3)*(1-sg(t,S1-.3,S1))-.55*sm(sg(t,S1-.05,S1+.65))*(1-sm(sg(t,S2-.05,S2+.55)))+.55*sm(sg(t,S2-.05,S2+.6))*(1-.9*sm(sg(t,S2+.9,S2+1.7)))
    def tick(t):
        a=th(t); Hp=V((X0+1.7*-S(a),Y0,Z0-1.*t)); hang(M,t,floatp(t,'green',4),Hp,a,.02); tip=.22*(1 if a>0 else -1)*min(1,abs(a)*2); CR,u,_=canopy(t,Hp,a,2.05,1.,tip=tip,L=1.7); b=a+tip; e1=V((C_(b),0,-S(b))); G_.go(t,f'birdg{int(t*9)%3}',Hp+u*1.75+e1*(-.75-.12*S(t*5))+V((0,-.3,.0)),a+.2*S(t*6),.03,9)
        for i,o in enumerate(W): # rolls under the cloth, then shoots out from under one edge
            side=1 if i%2==0 else -1; t0=(S1 if side>0 else S2)-.42+(i//2)*.16; q=(t-t0)/.95
            if not 0<q<1: o.off(); continue
            r=mix(-.5,1.12,sm(min(1,q*1.6))) if q<.62 else 1.12+(q-.62)*3.0; hz=1.75+.75*C_(min(1,max(-1,r))*1.35)-.28 if q<.62 else 1.62+(q-.62)*3.4; p=Hp+u*(hz+.16*((i//2)%3-1))+e1*(side*r*2.05)+V((0,-.75-.25*((i//2)%3),0)); o.go(t,f'wind{(i//2)%2}',p-V((0,0,.35)),-.5*side*(q>.5),.04,12,side<0,.55+.65*S(min(1,q*1.5)*PI/2)-(.6*max(0,q-.8)/.2))
        s=V((.02*S(t*23),0,.02*S(t*27))); look(V((X0+.5*S(t*.7),Y0-8.1+.25*t,Hp.z-.55))+s,(X0,Y0,Hp.z+.85),52,(X0,Y0-.4,Hp.z+.6),6.)
    return tick
def s_snip(): # cuts a round hole in the middle of the sheet
    T=topset(); GO,DN=CUE; M=Man([f'snip{i}' for i in range(4)],k=1.4); x0,x1,ys=TX-.95,TX+2.75,TY-1.75; zt=TH+3.3; h=2.9; cx_,cz_,r0=(x0+x1)/2+.25,TH+2.05,.62; [rod((x,ys+.05,TH),(x,ys+.05,zt+.15),.05,OAK) for x in(x0-.1,x1+.1)]; BD=Birds([((TX+3.6,TY+1.6,TH+2.4),(-1.5,0,.12),DN-.35)],.6); PF=Puffs((cx_,ys-.3,cz_),DN,4,'w',.45,1.4,.8,.5)
    a,r=np.meshgrid(np.linspace(0,2*PI,121),np.linspace(0,1,16)); bx=np.clip(np.cos(a)*3.2,-1,1); bz=np.clip(np.sin(a)*3.2,-1,1); ed=np.maximum(np.abs(np.cos(a)),np.abs(np.sin(a))); ex=np.where(np.cos(a)>0,x1-cx_,cx_-x0)*np.cos(a)/ed; ez=np.where(np.sin(a)>0,zt-cz_,cz_-(zt-h))*np.sin(a)/ed; X=cx_+r0*np.cos(a)*(1-r)+ex*r; Z=cz_+r0*np.sin(a)*(1-r)+ez*r; fy=lambda X,Z,t:ys-.09*(zt-Z)/h*(1+np.sin((X-x0)*2.2+t*4.5))
    dr=np.linspace(0,r0,10); da,dr=np.meshgrid(np.linspace(0,2*PI,61),dr)
    def tick(t):
        T(t,False); k=sg(t,GO-.1,DN); an=PI*.95-2*PI*k; hx,hz=cx_+r0*C_(an),cz_+r0*S(an); u=t-DN; cloth_grid2(X,fy(X,Z,t),Z,SHEET,(X-cx_)/1.85); rope_at([(x,ys+.01,zt+.0) for x in np.linspace(x0-.1,x1+.1,6)],.02,ROPE); [rope_at([(x,ys-.05,zt+.08),(x,ys-.05,zt-.1)],.03,OAK) for x in(x0+.15,cx_-.8,cx_+.8,x1-.15)]
        n=max(2,int(60*k)); L=[(cx_+r0*C_(q),float(fy(np.array(cx_+r0*C_(q)),np.array(cz_+r0*S(q)),t))-.02,cz_+r0*S(q)) for q in np.linspace(PI*.95,an,n)]; rope_at(L,.028,REDT)
        f=max(0,u); fl1=V((.35*S(f*5),-.5*f-.35*sm(min(1,f*3)),.25*f-2.1*f*f)); tl=1.15*S(f*6)*min(1,f*4); xx,zz=cx_+dr*np.cos(da),cz_+dr*np.sin(da); lx,lz=dr*np.cos(da),dr*np.sin(da)
        if u<0: cloth_grid2(xx,fy(xx,zz,t)-.004,zz,SHEET,lx/1.85)
        else: cloth_grid2(cx_+fl1.x+lx*C_(tl),float(ys-.15)+fl1.y+lz*S(.9*min(1,f*3))+.0*lx,cz_+fl1.z+lz*C_(.9*min(1,f*3))-lx*S(tl)*.6+.05*np.sin(lx*8+t*12),SHEET,lx/1.85)
        # he walks round the cut with the scissors
        cut=t<DN; px=hx-.62+.0; M.go(t,(f'snip{int(t*13)%2}' if cut and t>GO-.12 else 'snip0' if cut else f'snip{2+int(t*8)%2}'),(min(px,cx_-.75)+.04*S(t*13),ys-.62,TH+.02+.55*max(0,(hz-cz_))+(.18*abs(S(t*11)) if not cut else 0)),.05*S(t*8)+(.1 if cut else 0),.03,13); BD.at(t); PF.at(t); topcam(t,(.3+.2*t,-9.1+.4*t,2.1),(.42,-1.9,1.72),45); cam.location+=shake(t,[(DN,.05)])
    return tick
def s_rock(): # the baker shouts up; the cut-out lands on his face
    town(); FA=CUE[0]; look((2.6,-9.6,3.5),(3.25,-3.6,1.85),46,(3.3,-3.9,1.7),4.); B=Man([f'bup{i}' for i in range(4)]+[f'bblind{i}' for i in range(3)],k=1.35); P=V((3.3,-4.,0)); PF=Puffs((3.3,-4.3,2.3),FA,5,'w',.5,1.5,.8,.5); a,r=np.meshgrid(np.linspace(0,2*PI,61),np.linspace(0,.62,12)); BD=Birds([((1.4,-1.8,3.6),(1.8,.2,.4),.2)],.55)
    def tick(t):
        u=t-FA; blind=u>0; st=.35*S(u*6)*(u>0); B.go(t,fl(t,[f'bblind{i}' for i in range(3)],7) if blind else fl(t,['bup0','bup1','bup2','bup3','bup1'],7),P+V((st,0,.1*abs(S(t*8 if not blind else t*13)))),.05*S(t*7)+(.14*S(u*9) if blind else 0),.035,11); x,z=r*np.cos(a),r*np.sin(a)
        f=B.pt(0,-668,1.12); 
        if not blind: q=min(1,max(0,(FA-t))/1.5); w=q; c=f+V((.9*S(w*7)*w,-.35+.3*w,.35+4.2*w)); tl=.9*S(w*7+1); X,Y,Z=c.x+x*C_(tl),c.y+z*.85,c.z+x*S(tl)*.8+z*.35+.06*np.sin(x*7+t*10)
        else: k=E3(u/.12); th=B.o.rotation_euler.y; q=1.05; dr_=np.maximum(0,(r-.25))*.0; bl=-.16*(1-(r/.62)**2)*1.; X=f.x+x*q*C_(th)+z*S(th)*q; Y=f.y-.30+bl-.05*np.sin(5*a+t*9)*(r/.62)**2; Z=f.z+z*q*C_(th)-x*S(th)-.08+.05*np.sin(4*a+t*14)*(r/.62)**2-.1*(r/.62)*np.clip(-z/.62,0,1)
        cloth_grid2(X,Y,Z,SHEET,x/.62*.55); PF.at(t); BD.at(t); awning(); cam.location=V((2.7+.1*t,-10.2+.3*t,3.35))+shake(t,[(FA,.08)])
    return tick
def s_calm(): # level and steady: tea on the way down
    town(); AR,LD=CUE; M=Man([f'tea{i}' for i in range(4)]+['land0','land1']); X0,Y0=1.35,-4.6; z=lambda t:max(0.02,9.2*(1-min(1,t/LD))**1.06+.02); W=[Man(['wind0','wind1'],k=.6,w=680,h=560) for _ in range(7)]; B=Man(['bup3','bwork1','bup0'],k=1.32); D=Man([f'dogrun{i}' for i in range(4)]+['dogsit'],k=.85,w=900,h=700); PF=Puffs((X0,Y0-.3,.1),LD,6,'d',.55,1.8,.5,.6); BD=Birds([((-1.,-3.5,7.6),(1.1,0,-.75),.3),((3.8,-3.6,8.),(-.9,0,-1.),.9)],.55);
    def tick(t):
        u=t-LD; zc=z(t); th=.05*S(t*1.7)*(1-sg(t,0,LD)); X=X0+.12*S(t*1.2)*(1-sg(t,0,LD)); M.go(t,f'tea{int(t*3.2)%4}' if u<0 else fl(t,['land0','land1'],4),(X,Y0,zc),th,.012 if u<0 else .02+.12*math.exp(-u*7),5 if u<0 else 14); Hp=V((X,Y0+.05,zc+HH)); sk=max(0,u)
        CR,uu,P_=canopy(t,Hp-V((0,0,.55*sk+.4*sk*sk)),th*.6,1.95,1.,.2,L=1.75,ropes=False,fl_=.6); [rope_at([c,M.pt((1 if i in(0,3) else -1)*132,-505)+V((0,.04,0)),M.pt((1 if i in(0,3) else -1)*120,-318)+V((0,.04,0))],.02,ROPE) for i,c in enumerate(CR)]; top_=Hp+V((0,0,1.75+.66*1.95-.55*sk))
        for i,o in enumerate(W): # a thin stream of air climbs out of the hole
            q=((t-AR+.5)/1.1+i/7)%1; on=t-AR+.5-q*1.1>-.2; p=top_+V((.22*S(q*9+i),-.25,-.55+q*2.1)); o.go(t,f'wind{i%2}',p,-1.35+.3*S(q*7),.03,9,i%2==0,(.35+.55*S(q*PI))) if on and u<.3 else o.off()
        B.go(t,fl(t,['bup3','bup3','bwork1'],2.5),(4.3,-.6,.75),.03*S(t*4),.03,8); D.go(t,'dogsit' if int(t*5)%3 else 'dogrun1',(X0+1.75,Y0-.35,.12*abs(S(t*6))),-.15,.03,9,True); awning(); PF.at(t); BD.at(t); k=sm(sg(t,LD-1.6,LD)); fz=mix(zc+2.1,2.55,k); look((X0+.35-.1*t,Y0-9.0+.1*t,mix(fz+.35,2.5,k)),(X0+.15,Y0,fz+.2),50,(X0,Y0,fz),5.)
    return tick
def s_bag(): # the sheet folds itself, he sits on the bag, the dog climbs out
    town(); IN,SI=CUE; M=Man([f'stuff{i}' for i in range(3)]+[f'sit{i}' for i in range(3)]+['land1'],k=1.4); SK=Man([f'sack{i}' for i in range(3)],k=1.35,w=620,h=560); D=Man([f'dogrun{i}' for i in range(4)]+['dogsit'],k=.8,w=900,h=700); X0,Y0=1.7,-4.6; BX,BY=X0+.35,Y0-.25; f0=.12; st=(IN-f0)/3; U,V_=np.meshgrid(np.linspace(-1,1,61),np.linspace(-1,1,61)); PF=Puffs((BX,BY,.3),SI,8,'d',.65,2.4,.8,.6); CO=SI+.75; P2=[Puffs((X0-.6,Y0-.6,.1),f0+st*(i+.75),4,'d',.4,1.6,.4,.4) for i in range(3)]; B=Man(['bwork0','bwork1'],k=1.32); BD=Birds([((-.6,-2,4.4),(1.5,0,.3),.2)],.5)
    fold=lambda x,z,k,s,h:(np.where(x*s>0,x*C_(PI*k),x),np.where(x*s>0,(h-z)*k*(k>.5)+z*(1-k)+np.abs(x)*S(PI*k),z))
    def tick(t):
        k=[sm(sg(t,f0+i*st,f0+i*st+st*.85)) for i in range(3)]; g=sg(t,IN-.05,IN+.32)
        if g<1: # three big flips, then it hops into the bag
            x,y,z=U*1.35,V_*1.15,U*0+.1+.02*np.sin(U*9+V_*7); x,z=fold(x,z,k[0],1,.1); y,z=fold(y,z,k[1],1,.2); x=x+.675; x,z=fold(x,z,k[2],1,.36); x=x-.675+1.*k[2]; s=1-.55*g; c=V((X0-.15,Y0-.75,0)).lerp(V((BX,BY-.1,1.0)),sm(g)); z=z*s+c.z+1.5*4*g*(1-g)*.8; cloth_grid2(x*s+c.x,y*s+c.y,z,SHEET,U)
        u=t-SI; q=t-IN; sq=0 if u<0 else .30*math.exp(-u*5)*C_(u*21); bump=.05*S(t*31)*(u>.15)*(t<CO); SK.go(t,'sack0' if u<-.08 else 'sack2' if u<.12 else 'sack1' if t<CO else 'sack0',(BX,BY,.02),.05*S(t*17)*(q>0),0); SK.o.scale=(1+sq*.6+bump,1,1-sq-bump); top_=.02+(560-60-120)*PX*1.35*.72*(1-sq)
        if t<IN+.05: M.go(t,f'stuff{int(t*8)%3}',(X0-.55+.1*S(t*7),Y0+.35,.02+.12*abs(S(t*8))),.08*S(t*7),.03,12)
        elif u<0: w=sg(t,IN+.05,SI); M.go(t,'sit2',(mix(X0-.55,BX,w),Y0+.05,mix(.02,top_-.28,w)+1.3*4*w*(1-w)),.1*S(w*6),.03,9)
        elif t<CO: M.go(t,f'sit{int(t*9)%3}',(BX,BY-.03,top_-.28+.10*abs(S(t*13))),.07*S(t*11),.04,15)
        else: w=t-CO; M.go(t,'sit2',(BX-.75*min(1,w*3),BY+.4,max(.02,top_-.28+1.6*w-4.9*w*w)),-.2*S(min(1,w*3)*PI),.03,11)
        w=t-CO
        if w<0: D.off()
        else: D.go(t,f'dogrun{int(t*14)%4}',(BX+.15+.72*min(1,w*1.6),BY-.25,max(.0,.75+3.4*w-4.9*w*w)+(.08*abs(S(t*14)) if w>.7 else 0)),-.3+.35*min(1,w*1.6),.03,13)
        PF.at(t); [p.at(t) for p in P2]; B.go(t,fl(t,['bwork0','bwork1'],3),(4.0,-.6,.75),.04*S(t*5),.03,9); BD.at(t); awning(); look(V((X0+.3-.05*t,-12.3+.2*t,4.3))+shake(t,[(f0+st*.85,.05),(f0+st*1.85,.05),(f0+st*2.85,.05),(SI,.14),(CO,.06)]),(X0+.15,Y0,1.3),44,(X0,Y0-.3,1),4.5)
    return tick
def s_try(): # the baker's turn
    T=topset(); UM,JP=CUE; B=Man([f'bproud{i}' for i in range(4)]+['bwork0','bdrift1'],k=1.4); M=Man([f'tea{i}' for i in range(4)],k=1.25); ST=V((TX+1.1,TY-2.6,TH+.02)); ED=V((TX+1.3,TY-5.3,TH+.33)); SK=Man(['sack1'],k=.9,w=620,h=560); CT=Man(['catnap'],k=.75,w=800,h=700); PF=Puffs(ED,JP,6,'d',.7,1.8,.7,.6)
    def tick(t):
        T(t); u=t-JP; k=sm(sg(t,.7,JP-.05)); p=ST.lerp(ED,k) if u<0 else ED+V((.5*u,-.4*u,3.*u-6.*u*u)); B.go(t,fl(t,['bproud0','bproud1','bproud0','bproud2'],4.5) if u<0 else 'bproud1',p+V((0,0,.11*abs(S(t*9))*(u<0))),.06*S(t*6),.035,11); h=B.pt(250,-862,1.12); o=E3((t-UM+.25)/.22); brolly(t,h,.12*S(t*5)+.1,mix(3.,1.,o) if o<1 else 1.,None) if o>.02 else rope_at([h-V((0,0,.3)),h+V((0,0,1.3))],.05,REDT)
        M.go(t,f'tea{int(t*4)%4}',(TX-.75,TY-1.9,TH+.02+.05*abs(S(t*6))),.04*S(t*5),.025,9); SK.go(t,'sack1',(TX-1.75,TY-2.3,TH+.02),0,.01,4); CT.go(t,'catnap',(TX-1.9,TY-.95,TH+.9),0,.04,3); PF.at(t); topcam(t,(.5+.7*k,-10.2-3.*k,2.3+.3*k),(.55+.55*k,-2.3-.7*k,1.7+.5*k),47); cam.location+=shake(t,[(JP,.05)])
    return tick
def s_end(): # both drift down; then his umbrella pops
    town(False); PO=CUE[0]; M=Man([f'say{i}' for i in range(4)],k=1.25); B=Man([f'bdrift{i}' for i in range(3)]+[f'bfall{i}' for i in range(3)],k=1.2); HT=Man(['chef'],k=1.2*1.12,w=520,h=720); Z0=30.; X0,Y0=DX+.35,DY-.5; BD=Birds([((X0+2.4,Y0+1.5,Z0+.4),(-1.2,0,-.3),.2),((X0-.4,Y0-.4,Z0-6.4),(-2.2,0,1.6),PO+.05),((X0+1.8,Y0-.6,Z0-6.2),(2.2,0,1.5),PO+.02)],.55); v=1.6
    def tick(t):
        z=Z0-v*t; a=.05*S(t*2.1); Hp=V((X0-.85,Y0+.5,z+.72)); on=.35<t<PO-.05; hang(M,t,fl(t,['say1','say2','say0','say2','say1','say3'],7) if on else 'say0' if t<PO else 'say1',Hp,a+.03*S(t*8)*on,.02); canopy(t,Hp,a,1.95,1.,.2,L=1.75,fl_=.6)
        u=max(0,t-PO); th=.09*S(t*3.1)+(.12*S(u*31) if u else 0); f=0 if u<.16 else 7*(u-.16)**2+3.*(u-.16); p=V((X0+.92,Y0-.45,z-1.12+.08*S(t*3)-f)); B.go(t,f'bdrift{int(t*4)%3}' if u<.07 else f'bfall{int(t*14)%3}',p,th,.03,9 if not u else 20); h=B.pt(210,-885,1.12); brolly(t,h,th*.6,pop(t,PO))
        if u<.07: HT.off()
        else: HT.go(t,'chef',V((X0+.92,Y0-.5,z-1.12+.08*S(PO*3)+(668+60-0)*PX*1.2*1.12+.12*u)),.1*S(u*8),.02,8)
        BD.at(t); look(V((X0+.1+.25*S(t*.9),Y0-7.4+.3*t,z+1.55))+shake(t,[(PO,.13)]),(X0+.16,Y0,z+.72),50,(X0,Y0,z+.5),5.)
    return tick
run()
