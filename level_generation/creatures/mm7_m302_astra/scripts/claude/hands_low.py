"""Blender: reduces the coarse distance-field hands to game size. hands_low.py -- <triangles per hand>"""
import os, sys, bpy
from pathlib import Path
import numpy as np
W = Path(__file__).resolve().parents[2] / 'work/claude'; N = int(sys.argv[-1]); a = np.load(W / 'hands_sdf.npz'); out = {k: a[k] for k in ('socket', 'Rj', 'Lj')}
only = os.environ.get('HANDS', 'RL')
if only != 'RL': out = {**dict(np.load(W / 'hands_low.npz')), **{k: a[k] for k in ('socket', 'Rj', 'Lj')}}
for S in only:
    v, f, w = a[f'{S}low_v'], a[f'{S}low_f'], a[f'{S}low_w']; me = bpy.data.meshes.new(S); me.from_pydata(v.tolist(), [], f.tolist()); me.update(); o = bpy.data.objects.new(S, me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = N / len(f); m.use_collapse_triangulate = True; bpy.context.view_layer.update(); r = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); x = np.array([q.co[:] for q in r.vertices]); t = np.array([q.vertices[:] for q in r.polygons])
    d = ((x[:, None] - v[None, ::3]) ** 2).sum(-1); near = d.argsort(1)[:, :4]; g = w[::3][near].mean(1); g[g < .04] = 0; k = np.argsort(-g, 1)[:, 4:]; np.put_along_axis(g, k, 0, 1); out[S + 'v'], out[S + 'f'], out[S + 'w'] = x, t, g / g.sum(1, keepdims=True); print(S, len(f), '->', len(t))
np.savez(W / 'hands_low.npz', **out)
