import sys; exec(open('lib.py').read()); HERE='/home/claude/k'; TEX='/home/claude/tex'; __file__=HERE+'/sheet.py'; exec(open('cast.py').read())
fresh(); t0=time.time()
foe=P('fo','man',SKIN['a'],'folk','#54613c','#b9a98a',hair=lambda H,hd:hair_short(H,hd,hairm('#5b4a3a'),33,n0=34,lay=3,fr=44)); foe.put(-.1,0,8); foe.pose(.2); foe.look('fo_smileR_0')
X=[1.7,3.55,5.45,7.4,9.45,11.65,14.1]
for i,x in enumerate(X):
    p=rook('fat') if i==0 else rook_ep(i+1); p.put(x,0,-8 if i%2 else 8); f=('rf_drunk_0','ra_sad_0','ra_focus_0','ra_focus_0','ra_grit_0','ra_grit_0','ra_grit_0')[i]; p.pose(.3,wind=.1); p.look(f)
    if i: S=E(p.b['handR']); S.rotation_euler=(D(78),0,0); (sword_wood)(S,1.5+.09*i); i>2 and ribbon_on(S,glowm('#9a62ff',1.+i)); p.pose(.3,wind=.1+.05*i,shR=(-38,4,-8),elR=-22,shL=(8,-9,0),elL=-26)
gp=obj('g',[(-9,-9,0),(24,-9,0),(24,9,0),(-9,9,0)],[(0,1,2,3)],plain('#8d8a80',.9)); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.7,.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
sd=bpy.data.lights.new('s','SUN'); sd.energy=3.6; sd.color=(1,.87,.7); sd.angle=.04; so=bpy.data.objects.new('s',sd); col.objects.link(so); so.rotation_euler=Vector((-.5,-.7,.6)).to_track_quat('Z','Y').to_euler()
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); col.objects.link(cam); sc.camera=cam; cam.location=(6.85,-18,1.62); cam.rotation_euler=(D(90),0,0); cd.lens=37; cd.sensor_width=36
sc.render.resolution_x=1800; sc.render.resolution_y=420; q=sc.cycles; q.samples=14; q.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.3; sc.render.filepath=HERE+'/sheet.png'
print('built',time.time()-t0); bpy.ops.render.render(write_still=True); print('done',time.time()-t0, sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'))
