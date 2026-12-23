"""warp_blend.py: work/high.blend in her final proportions -> work/high_w.blend (review pictures and the bake)."""
import bpy, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); from warp import warp
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/high.blend'))
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    n = len(o.data.vertices); q = np.empty(n * 3, 'f4'); o.data.vertices.foreach_get('co', q); M = np.array(o.matrix_world); v = q.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; v = warp(v); I = np.linalg.inv(M); o.data.vertices.foreach_set('co', (v @ I[:3, :3].T + I[:3, 3]).astype('f4').ravel()); o.data.update()
import bmesh
from mathutils.bvhtree import BVHTree
def tree(n, m=None):
    v, f = [], []
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.split('.')[0] == n:
            b = len(v); v += [o.matrix_world @ x.co for x in o.data.vertices]; f += [[b + i for i in p.vertices] for p in o.data.polygons if m is None or p.material_index == m]
    return BVHTree.FromPolygons(v, f)
bo, tr, cl, fr = tree('Bodice'), tree('Bodice', 1), [tree('Shirt'), tree('Sleeve')], tree('Frill'); far = lambda t, c: t.find_nearest(c)[3]      # the body well under bodice, shirt and sleeve goes: it came through the cloth and would be baked
for o in [x for x in bpy.data.objects if x.type == 'MESH' and x.name.split('.')[0] in ('Skin', 'Arm')]:
    bm = bmesh.new(); bm.from_mesh(o.data); h = {v for v in bm.verts if (far(bo, v.co) < .03 and far(tr, v.co) > .034) or (min(far(t, v.co) for t in cl) < .05 and far(fr, v.co) > .05 and v.co.z < 1.42 and abs(v.co.x) > .115)}
    d = [f for f in bm.faces if all(v in h for v in f.verts)]; bmesh.ops.delete(bm, geom=d, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free(); print('covered body removed', o.name, len(d))
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/high_w.blend')); print('WARPED')
