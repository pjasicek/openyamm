"""Hellwyrm UVs (TEXTURE_QUALITY_PASS.md section 0): the accepted MM9 Dragon King LOD0 (mesh, weights, clips kept) gets
new claude_shared/uv_atlas.py layouts with the default route (PartUV charts, seam pass, sparrow packing):

- body set (material 0, 7,433 triangles): one square;
- head set (material 1 minus the mouth cavity): the band v 0..0.8 under the approved mouth strip (height_share 0.8,
  as mm9_dragonking_claude/scripts/texpass/uv_head.py); the cavity's faces keep their UVs and texels.

Writes per original triangle (LOD0 order of the GLB primitives: body then head) the three corner positions (glTF
space) and the new corner UVs (glTF convention), and the two Meshy upload GLBs (static, no material):
body upload = the whole dragon with the body UVs and every head face collapsed to one point (Meshy sees the head),
head upload = head faces without the mouth, with the head UVs.

Args (Blender): <runtime glb> <out npz> <body upload glb> <head upload glb> <report json>
Never re-run once an upload went to Meshy (sparrow packs differently per run)."""
import bpy, bmesh, sys, os, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'claude_shared'))
import uv_atlas

GLB, NPZ, UP_BODY, UP_HEAD, REPORT = sys.argv[sys.argv.index('--') + 1:]
STRIP = 0.8025  # Blender v above this = the approved mouth strip (glTF v < 0.1975)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
body = next(o for o in bpy.context.scene.objects if o.type == 'MESH' and o.data.name.startswith('DragonKing')
            and not o.name.endswith('Shadow'))
rig = body.parent if body.parent and body.parent.type == 'ARMATURE' else next(
    o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
if rig.animation_data:
    rig.animation_data.action = None
for b in rig.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
me = body.data
n = len(me.polygons)
assert all(len(p.vertices) == 3 for p in me.polygons)
mat = np.array([p.material_index for p in me.polygons])
flat = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', flat)
old_uv = flat.reshape(-1, 2)
loop_start = np.array([p.loop_start for p in me.polygons])
corner_uv = np.stack([old_uv[loop_start + k] for k in range(3)], 1)        # (n,3,2) blender convention
loops_v = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', loops_v)
co = np.array([body.matrix_world @ v.co for v in me.vertices])
corner_pos = np.stack([co[loops_v[loop_start + k]] for k in range(3)], 1)  # (n,3,3) blender world
mouth = (mat == 1) & (corner_uv[:, :, 1] > STRIP).all(1)
print('HW faces', n, 'body', int((mat == 0).sum()), 'head', int((mat == 1).sum()), 'mouth', int(mouth.sum()))


def unwrap_set(select, **options):
    dup = body.copy(); dup.data = me.copy(); dup.modifiers.clear(); dup.parent = None
    dup.matrix_world = body.matrix_world
    bpy.context.scene.collection.objects.link(dup)
    dm = dup.data
    dm.attributes.new('tp_face', 'INT', 'FACE').data.foreach_set('value', list(range(n)))
    bm = bmesh.new(); bm.from_mesh(dm); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not select[f.index]], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(dm); bm.free(); dm.update()
    report = uv_atlas.unwrap(dup, **options)
    src = np.zeros(len(dm.polygons), np.int32); dm.attributes['tp_face'].data.foreach_get('value', src)
    du = dm.uv_layers['UVMap'].data if 'UVMap' in dm.uv_layers else dm.uv_layers.active.data
    out = {}
    for p in dm.polygons:
        f = int(src[p.index])
        res = np.zeros((3, 2))
        for li in p.loop_indices:
            pos = np.array(dup.matrix_world @ dm.vertices[dm.loops[li].vertex_index].co)
            k = int(np.argmin(np.linalg.norm(corner_pos[f] - pos, axis=1)))
            res[k] = du[li].uv
        out[f] = res
    bpy.data.objects.remove(dup)
    return out, report


new_uv = corner_uv.copy()
body_uv, body_rep = unwrap_set(mat == 0)
for f, uv in body_uv.items():
    new_uv[f] = uv
head_uv, head_rep = unwrap_set((mat == 1) & ~mouth, height_share=0.8)
for f, uv in head_uv.items():
    new_uv[f] = uv
assert len(body_uv) == (mat == 0).sum() and len(head_uv) == ((mat == 1) & ~mouth).sum()


def area(uv):
    e1, e2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    return np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2


rep = {'body': body_rep, 'head': head_rep, 'faces': n, 'mouth_faces': int(mouth.sum()),
       'zero_area_body': int((area(new_uv[mat == 0]) < 1e-10).sum()),
       'zero_area_head': int((area(new_uv[(mat == 1) & ~mouth]) < 1e-10).sum()),
       'head_v_max': float(new_uv[(mat == 1) & ~mouth][:, :, 1].max())}
json.dump(rep, open(REPORT, 'w'), indent=1, default=str)
# glTF space: (x, y, z)_gltf = (x, z, -y)_blender; v_gltf = 1 - v_blender
pg = corner_pos[..., [0, 2, 1]] * np.array([1, 1, -1])
uvg = new_uv.copy(); uvg[..., 1] = 1 - uvg[..., 1]
np.savez(NPZ, pos=pg, uv=uvg, mat=mat, mouth=mouth)


def export_upload(path, select, collapse=None):
    up = body.copy(); up.data = me.copy(); up.modifiers.clear(); up.parent = None
    up.matrix_world = body.matrix_world
    bpy.context.scene.collection.objects.link(up)
    um = up.data
    bm = bmesh.new(); bm.from_mesh(um); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not select[f.index]], context='FACES')
    bm.to_mesh(um); bm.free()
    # after deleting, the remaining faces keep their order; set their UVs
    keep = np.nonzero(select)[0]
    uv = new_uv[keep].copy()
    if collapse is not None:
        uv[collapse[keep]] = 0.25 / 2048
    while len(um.uv_layers) > 1:
        um.uv_layers.remove(um.uv_layers[-1])
    um.uv_layers[0].data.foreach_set('uv', uv.reshape(-1).astype(np.float32))
    um.materials.clear()
    up.vertex_groups.clear()
    for o in bpy.data.objects:
        o.select_set(o == up)
    bpy.context.view_layer.objects.active = up
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB', export_yup=True,
                              export_skins=False, export_animations=False, export_materials='NONE',
                              export_attributes=False)
    bpy.data.objects.remove(up)


export_upload(UP_BODY, ~mouth, collapse=(mat == 1))
export_upload(UP_HEAD, (mat == 1) & ~mouth)
print('HW_UV', json.dumps({k: rep[k] for k in ('faces', 'mouth_faces', 'zero_area_body', 'zero_area_head',
                                               'head_v_max')}))
