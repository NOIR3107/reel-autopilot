import bpy,sys,glob
from mathutils import Vector as V
for n in sys.argv[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); f=glob.glob(f'/home/claude/tex/polyhaven-models-*/{n}/1k/{n}_1k.gltf')[0]; bpy.ops.import_scene.gltf(filepath=f); bpy.context.view_layer.update()
    print('==',n)
    for o in bpy.data.objects:
        if o.type=='MESH': P=[o.matrix_world@V(c) for c in o.bound_box]; print('  ',o.name,len(o.data.polygons),[round(min(p[i] for p in P),2) for i in(0,1,2)],[round(max(p[i] for p in P),2) for i in(0,1,2)])
