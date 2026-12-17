"""Per-face data of the UV blend for compose_dv.py and whip_tex.py: triangulated corners' UVMap and HeadUV, face masks
(head, whip, hand, fpart), rest-pose face centre heights, vertex positions and triangles; the whip's corner attributes.
Args: <uv blend> <out npz>"""
import bpy, bmesh, sys
import numpy as np
IN, OUT = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; me = body.data
n = len(me.polygons); assert all(len(p.vertices) == 3 for p in me.polygons), 'triangles expected'
fa = {}
for k in ('head', 'whip', 'hand', 'fpart', 'part'):
    a = np.zeros(n, np.int32)
    if k in me.attributes: me.attributes[k].data.foreach_get('value', a)
    fa[k] = a
nl = len(me.loops)
UV = np.zeros(nl * 2); me.uv_layers['UVMap'].data.foreach_get('uv', UV); UV = UV.reshape(-1, 2)
HU = np.zeros(nl * 2); me.uv_layers['HeadUV'].data.foreach_get('uv', HU); HU = HU.reshape(-1, 2)
s = np.zeros(nl); me.attributes['wp_s'].data.foreach_get('value', s)
ph = np.zeros(nl); me.attributes['wp_phi'].data.foreach_get('value', ph)
li = np.array([list(p.loop_indices) for p in me.polygons])
tri = np.array([list(p.vertices) for p in me.polygons])
co = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices])
w = fa['whip'] > 0
np.savez(OUT, UV=UV[li], HU=HU[li], head=fa['head'] > 0, whip=w, hand=fa['hand'] > 0, fpart=fa['fpart'], part=fa['part'],
         cz=co[tri].mean(1)[:, 2], tri=tri, co=co, uv=UV[li][w], s=s[li][w], phi=ph[li][w])
print('DUMP parts', np.bincount(fa['part']).tolist(), 'faces', n, 'head', int(fa['head'].sum()), 'whip', int(w.sum()))
