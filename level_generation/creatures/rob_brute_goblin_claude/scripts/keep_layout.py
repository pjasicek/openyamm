"""Keep the base's own LOD0 UV layout (it passes the texture_quality gate) as the texture-pass layout (Blender).
Writes the same files as uv.py, from the dump's old UVs instead of a new unwrap:
- work/<out>.npz: corner UVs (T,3,2, glTF v down) in the dump's triangle order, tri, xyz, part;
- texturing/<out>_body_upload.glb: static, no materials, smooth normals, glTF frame = the GLB's bind pose.
Refuses to overwrite a layout. Args after --: [out=uv_keep]"""
import json
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tp  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
options = dict(a.split('=', 1) for a in argv)
name = options.get('out', 'uv_keep')
out_npz = str(tp.HERE / 'work' / (name + '.npz'))
if os.path.exists(out_npz):
    raise SystemExit(f'{out_npz} exists: a paint may belong to it')

d = np.load(tp.BEFORE)
pos, tri, weld, part = d['pos'], d['tri'], d['weld'], d['part']
gl = d['uv'][tri]                                                # (T,3,2) glTF v down
nweld = int(weld.max()) + 1
wpos = np.zeros((nweld, 3))
wpos[weld] = pos
wtri = weld[tri]
blender = np.stack([wpos[:, 0], -wpos[:, 2], wpos[:, 1]], 1)     # glTF Y-up -> Blender Z-up
np.savez(out_npz, uv=gl, tri=tri, xyz=pos[tri], part=part)
json.dump({'kept': 'base LOD0 UVs', 'faces': len(tri)}, open(out_npz.replace('.npz', '_report.json'), 'w'), indent=1)

bpy.ops.wm.read_factory_settings(use_empty=True)
up = name + '_body_upload'
me = bpy.data.meshes.new(up)
me.from_pydata(blender.tolist(), [], wtri.tolist())
me.update()
assert len(me.polygons) == len(tri)
for p in me.polygons:
    assert tuple(p.vertices) == tuple(wtri[p.index])
    p.use_smooth = True
bl = gl.copy()
bl[..., 1] = 1 - bl[..., 1]                                      # glTF v down -> Blender v up
layer = me.uv_layers.new(name='UVMap')
loops = np.zeros((len(me.loops), 2), np.float32)
for p in me.polygons:
    loops[list(p.loop_indices)] = bl[p.index]
layer.data.foreach_set('uv', loops.ravel())
ob = bpy.data.objects.new(up, me)
bpy.context.scene.collection.objects.link(ob)
ob.select_set(True)
bpy.context.view_layer.objects.active = ob
os.makedirs(tp.HERE / 'texturing', exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(tp.HERE / 'texturing' / (up + '.glb')), use_selection=True,
                          export_format='GLB', export_yup=True, export_skins=False, export_animations=False,
                          export_materials='NONE', export_attributes=False)
print('UPLOAD', up, len(me.polygons))
