"""Crown UVs: uv_atlas.py defaults on the placed crown (work/crown_placed.glb), one 2K set; writes the Meshy upload
export/crown_upload.glb (static, UVs only) and work/crown_uv.json. Never re-run once uploaded."""
import bpy, bmesh, sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'claude_shared'))
import uv_atlas
IN, UP, REP = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=IN)
o = next(x for x in bpy.context.scene.objects if x.type == 'MESH')
bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free()
rep = uv_atlas.unwrap(o)
json.dump(rep, open(REP, 'w'), indent=1, default=str)
for x in bpy.data.objects: x.select_set(x == o)
bpy.context.view_layer.objects.active = o
bpy.ops.export_scene.gltf(filepath=UP, use_selection=True, export_format='GLB', export_yup=True, export_skins=False,
                          export_animations=False, export_materials='NONE', export_attributes=False)
print('CROWN_UV', {k: rep.get(k) for k in ('atlas', 'charts_used', 'packer_used', 'fallbacks')})
