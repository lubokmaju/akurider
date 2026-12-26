"""Versi ringan kapcai dan orang untuk trafik dan orang awam."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from blend import *
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/models/'
for n,k in(('kapcai',.13),('orang',.085)):
    reset(); bpy.ops.import_scene.gltf(filepath=R+n+'.glb')
    for o in list(bpy.data.objects):
        if o.type!='MESH': continue
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-4)
        bm.to_mesh(o.data); bm.free(); m=o.modifiers.new('d','DECIMATE'); m.ratio=k
        bpy.context.view_layer.objects.active=o; apply(o); o.data.shade_smooth()
    export(R+n+'_r.glb')
