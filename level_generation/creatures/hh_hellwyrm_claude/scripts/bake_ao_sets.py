"""AO per texture set of the grey Hellwyrm LOD0 (export/hh_hellwyrm_grey.glb): the set's faces are baked, the other
set's faces occlude. Args (Blender): <glb> <material name> <out png> [reach] [size]"""
import bpy, bmesh, sys, os, runpy
glb, matname, out = sys.argv[sys.argv.index('--') + 1:][:3]
rest = sys.argv[sys.argv.index('--') + 1:][3:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
o = next(x for x in bpy.context.scene.objects if x.type == 'MESH')
slot = [m.name for m in o.data.materials].index(matname)
occ = o.copy(); occ.data = o.data.copy(); bpy.context.scene.collection.objects.link(occ)
for obj, keep_slot in ((o, True), (occ, False)):
    bm = bmesh.new(); bm.from_mesh(obj.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.material_index == slot) != keep_slot], context='FACES')
    bm.to_mesh(obj.data); bm.free()
o.name = 'BakeTarget'
sys.argv = ['blender', '--', 'BakeTarget', out] + rest
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'claude_shared',
                            'bake_creature_ao.py'), run_name='__main__')
