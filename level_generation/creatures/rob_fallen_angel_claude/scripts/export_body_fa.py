"""Export the variant body for splicing: adds the linings (memory "Meshy cloth lining": an exact offset inner copy
with the same UVs and weights, normals flipped) of the robe (ROBE_IN m inward) and of the hair curtain (HAIR_IN m
toward the body), then exports LOD0 and the rig in rest pose as a skinned GLB without clips or materials.
The upload to Meshy (uv_fa.py) has no linings: they share the outer surface's paint.
Args: <blend> <out glb> [robe_in] [hair_in]"""
import bpy
import bmesh
import sys
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
ROBE_IN = float(argv[2]) if len(argv) > 2 else 0.006
HAIR_IN = float(argv[3]) if len(argv) > 3 else 0.005
bpy.ops.wm.open_mainfile(filepath=argv[0])
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
body = bpy.data.objects['Body']
if rig.animation_data:
    rig.animation_data.action = None
    for t in list(rig.animation_data.nla_tracks):
        t.mute = True
for b in rig.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
me = body.data
bm = bmesh.new()
bm.from_mesh(me)
pl = bm.faces.layers.int['part']
bm.normal_update()
for src, dst, dist in ((1, 3, ROBE_IN), (2, 4, HAIR_IN)):
    faces = [f for f in bm.faces if f[pl] == src]
    vn = {}
    for f in faces:
        for v in f.verts:
            vn.setdefault(v, Vector())
            vn[v] += f.normal * f.calc_area()
    res = bmesh.ops.duplicate(bm, geom=faces)
    vmap = res['vert_map']
    for v_old, v_new in vmap.items():
        if v_old in vn:
            n = vn[v_old].normalized()
            v_new.co = v_old.co - n * dist
    new_faces = [e for e in res['geom'] if isinstance(e, bmesh.types.BMFace)]
    for f in new_faces:
        f[pl] = dst
    bmesh.ops.reverse_faces(bm, faces=new_faces)
    print('LINING part', src, '->', dst, len(new_faces), 'faces, offset', dist)
bm.to_mesh(me)
bm.free()
me.update()
print('BODY tris', len(me.polygons), 'verts', len(me.vertices))
for o in bpy.data.objects:
    o.select_set(o in (body, rig))
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=argv[1], use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=False, export_skins=True, export_all_influences=False,
                          export_attributes=False, export_morph=False, export_materials='NONE',
                          export_reset_pose_bones=True)
print('EXPORTED', argv[1], len(body.data.polygons))
