"""Whip triangles for the texture bake: body UVs and the corner attributes wp_s / wp_phi (whip_dv.py) of every whip
face. Args: <uv blend> <out npz>"""
import bpy, sys
import numpy as np
IN, OUT = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=IN)
me = bpy.data.objects['Body'].data
n = len(me.polygons)
wf = np.zeros(n, np.int32); me.attributes['whip'].data.foreach_get('value', wf)
nl = len(me.loops)
uv = np.zeros(nl * 2); me.uv_layers['UVMap'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
s = np.zeros(nl); me.attributes['wp_s'].data.foreach_get('value', s)
ph = np.zeros(nl); me.attributes['wp_phi'].data.foreach_get('value', ph)
tri_uv, tri_s, tri_p = [], [], []
for p in me.polygons:
    if not wf[p.index]:
        continue
    li = list(p.loop_indices)
    for k in range(1, len(li) - 1):
        t = [li[0], li[k], li[k + 1]]
        tri_uv.append(uv[t]); tri_s.append(s[t]); tri_p.append(ph[t])
np.savez(OUT, uv=np.array(tri_uv), s=np.array(tri_s), phi=np.array(tri_p))
print('WHIPUV', len(tri_uv), float(np.min(tri_s)), float(np.max(tri_s)))
