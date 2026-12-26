"""The battlefield behind the giant: a photo-real meadow, one plate per camera. python field.py <width> <samples> <out.png> <camera>"""
import sys,os,json
B=os.path.dirname(os.path.abspath(__file__)); CAMS=json.load(open(B+'/cams.json')); NAME=sys.argv[4]; W0=next((p for p in(B+'/world.py',B+'/../bridge/world.py',B+'/../reel-autopilot/bridge/world.py') if os.path.exists(p)),None)
sys.argv[4]='lib'; _src=open(W0).read().replace("B=os.path.dirname(os.path.abspath(__file__))",f"B={os.path.dirname(os.path.abspath(W0))!r}"); __file__=W0; exec(_src); W=int(sys.argv[1]) if sys.argv[1].isdigit() else W
cx=lambda y:y*0.
def land(x,y):
    r=np.hypot(x*1.,np.maximum(np.abs(y+4)-16,0)*.8); z=(fbm(x*.16,y*.16,1)-.5)*.5*ss(r,3,14); z=z+ss(r,17,60)*(17*fbm(x*.03+3,y*.03,2,5)+1.5)*(.35+.65*ss(np.abs(x),10,40)); z=z+ss(y,55,150)*(42*fbm(x*.017+1,y*.012+5,8,5)*(.45+.55*ss(np.abs(x),0,50))); return z+(fbm(x*1.6,y*1.6,5,4)-.5)*.07
H=lambda x,y: float(land(np.array([x*1.]),np.array([y*1.]))[0])
C=CAMS[NAME]; look(C['p'],C['to'],C['fov'],C.get('focus',[0,-3,1]),C.get('f',5.))
sky('kloofendal_48d_partly_cloudy_puresky',.85,C.get('rot',.6),((-.62,-.5,.42),4.6,'#ffd6a0',.012))
f=lambda a,b,n:np.linspace(a,b,n); xs=np.concatenate([f(-120,-18,90)[:-1],f(-18,18,260),f(18,120,90)[1:]]); ys=np.concatenate([f(-34,14,300)[:-1],f(14,60,130)[:-1],f(60,230,130)]); X,Y=np.meshgrid(xs,ys); grid(X,Y,land(X,Y),ground(-9.),'land')
VILLAGE[:]=[(-17,30,.5,1.),(-25,39,.1,1.15),(20,34,-.5,1.1),(29,46,.2,1.2),(-12,47,.2,.95)]; village()
rr=random.Random(8); P=[patch(i,n=900,rad=.7,h0=.07+.035*i) for i in range(5)]
for p in P: p.location=(0,0,-80)
c=cam.location; fw=(V(C['to'])-c).normalized(); th=math.radians(C['fov']); n=0; tries=0; near=C.get('grass',5200)
while n<near and tries<near*40: # only where the camera looks
    tries+=1; y=-33+rr.random()*58; x=rr.uniform(-20,20); d=V((x,y,0))-c
    if d.dot(fw)<.5: continue
    a=math.atan2(d.x*fw.y-d.y*fw.x,d.x*fw.x+d.y*fw.y)
    if abs(a)>math.atan(math.tan(th/2)*.5625)+.12 or rr.random()>min(1,(17/max(d.length,1))**1.1) or y>8+16*rr.random(): continue
    o=P[min(4,int(rr.random()**1.5*5))].copy(); COL.objects.link(o); o.location=(x,y,H(x,y)-.015); o.rotation_euler=((H(x,y+.3)-H(x,y-.3))/.6,-(H(x+.3,y)-H(x-.3,y))/.6,rr.random()*6.28); o.scale=(rr.uniform(.85,1.3),)*3; n+=1
for i in range(170):
    y=rr.uniform(6,60); x=rr.uniform(-34,34)
    if abs(x)<4+y*.12: continue
    put(rr.choice(['shrub_02','fern_02','shrub_02']),(x,y,H(x,y)-.05),rr.uniform(.9,2.2),rr=rr)
for i in range(46):
    s=rr.choice([-1,1]); y=rr.uniform(-12,34); x=s*rr.uniform(8.5,20); put(rr.choice(['rock_moss_set_01','rock_moss_set_02','rock_07']),(x,y,H(x,y)-.1),rr.uniform(.7,2.2),rr=rr)
n=0
while n<190:
    y=14+rr.random()**1.2*120; x=rr.uniform(-75,75)
    if abs(x)<9+y*.10 or any(abs(x-hx)<5.5 and -4<hy-y<22 for hx,hy,*_ in VILLAGE): continue
    put(rr.choice(['island_tree_02','island_tree_01','fir_sapling_medium','fir_sapling_medium','fir_sapling_medium']),(x,y,H(x,y)-.2),rr.uniform(.9,1.7),rr=rr); n+=1
HZ=mistmat('#dfe6ea',.3,.5); [card((x,y,z),w,h,HZ) for x,y,z,w,h in[(0,40,3.2,90,7),(-18,62,12,110,22),(20,88,17,150,32),(0,135,24,240,54)]]
r=sc.render; r.engine='CYCLES'; q=sc.cycles; q.samples=int(sys.argv[2]); q.use_adaptive_sampling=True; q.adaptive_threshold=.03; q.use_denoising=True; q.denoiser='OPENIMAGEDENOISE'; q.max_bounces=5; q.transparent_max_bounces=20; q.diffuse_bounces=2; q.glossy_bounces=2; q.sample_clamp_indirect=4
W=int(os.environ.get('WIDTH',sys.argv[1])); r.resolution_x=W; r.resolution_y=W*16//9; r.resolution_percentage=100; r.image_settings.file_format='PNG'; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.38; r.filepath=os.path.abspath(OUTP); bpy.ops.render.render(write_still=True); print('objects',len(bpy.data.objects))
