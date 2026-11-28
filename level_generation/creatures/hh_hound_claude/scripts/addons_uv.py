"""One shared 1K add-on atlas for the hound's rigid add-ons (source/hes_hound_<part>.glb: collar_ab, collar_c,
shoulders, back_front, back_mid, back_rear). Each piece is in its carrier joint's local space; they are spread apart on
a line for the unwrap (the seam pass's cameras must not see one piece through another), unwrapped together with
uv_atlas (xatlas charts: the pieces have no skin weights for PartUV's part tree; sparrow packing; 1024), then put back.
Writes work/addons_uv.blend (objects AddOn_<part>, joint-local) and the static Meshy upload
texturing/addons_upload.glb (the spread-out layout). Refuses to overwrite an existing layout."""
import bpy, os, sys, json
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, '..', 'claude_shared'))
import uv_atlas
if os.path.exists(os.path.join(HERE, 'texturing', 'addons_upload.glb')):
    raise SystemExit('texturing/addons_upload.glb exists: a paint may belong to this layout')
PARTS = ['collar_ab', 'collar_c', 'shoulders', 'back_front', 'back_mid', 'back_rear']
bpy.ops.wm.read_factory_settings(use_empty=True)
objs = []
for k, part in enumerate(PARTS):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, 'source', f'hes_hound_{part}.glb'))
    new = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in new: o.select_set(True)
    bpy.context.view_layer.objects.active = new[0]
    if len(new) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = 'AddOn_' + part
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in list(bpy.data.objects):
        if o.type != 'MESH' and o.name not in [x.name for x in objs]:
            bpy.data.objects.remove(o)
    ob.data.materials.clear()
    objs.append(ob)
    print('PART', part, 'tris', len(ob.data.polygons), 'dims', tuple(round(d, 3) for d in ob.dimensions))
# spread for the unwrap; remember offsets
offs = {}
for k, ob in enumerate(objs):
    off = Vector((k * 0.8, 0, 0)); offs[ob.name] = off
    ob.data.transform(__import__('mathutils').Matrix.Translation(off))
for o in bpy.data.objects: o.select_set(o in objs)
bpy.context.view_layer.objects.active = objs[0]
for ob in objs:   # keep the part per face through the join
    a = ob.data.attributes.new('addon', 'INT', 'FACE')
    for i in range(len(ob.data.polygons)): a.data[i].value = PARTS.index(ob.name[6:])
bpy.ops.object.join()
allp = bpy.context.view_layer.objects.active; allp.name = 'AddOns'
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT')
report = uv_atlas.unwrap(allp, charts='xatlas', size=1024)
json.dump(report, open(os.path.join(HERE, 'work', 'addons_uv_report.json'), 'w'), indent=1, default=str)
print('UV_REPORT', {k: report.get(k) for k in ('charts_used', 'packer_used', 'fallbacks', 'utilization', 'atlas')})
os.makedirs(os.path.join(HERE, 'texturing'), exist_ok=True)
for o in bpy.data.objects: o.select_set(o == allp)
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, 'texturing', 'addons_upload.glb'), use_selection=True,
                          export_format='GLB', export_yup=True, export_skins=False, export_animations=False,
                          export_materials='NONE', export_attributes=False)
# split back into joint-local pieces
import bmesh
uv_parts, xyz_parts, part_ids = [], [], []
for k, part in enumerate(PARTS):
    c = allp.copy(); c.data = allp.data.copy(); c.name = 'AddOn_' + part; bpy.context.scene.collection.objects.link(c)
    bm = bmesh.new(); bm.from_mesh(c.data); lay = bm.faces.layers.int['addon']
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[lay] != k], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(c.data); bm.free()
    c.data.transform(__import__('mathutils').Matrix.Translation(-Vector((k * 0.8, 0, 0))))
    c.data.calc_loop_triangles()
    uv_layer = c.data.uv_layers.active.data
    for triangle in c.data.loop_triangles:
        xyz = [c.matrix_world @ c.data.vertices[i].co for i in triangle.vertices]
        tex = [uv_layer[i].uv for i in triangle.loops]
        xyz_parts.append([(v.x, v.z, -v.y) for v in xyz])
        uv_parts.append([(v.x, 1 - v.y) for v in tex])
        part_ids.append(k)
np.savez(os.path.join(HERE, 'work', 'addons_layout.npz'), xyz=xyz_parts, uv=uv_parts, part=part_ids, names=PARTS)
bpy.data.objects.remove(allp)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'addons_uv.blend'))
print('SAVED addons_uv.blend', [o.name for o in bpy.data.objects])
