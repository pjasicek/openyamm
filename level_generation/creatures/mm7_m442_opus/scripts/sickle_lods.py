"""sickle_lods.py: LOD1-3 of the sickle by edge collapse that keeps UVs; raises the count until 93 % of LOD0's side view is drawn (measured by rasterising front faces from both sides). -> work/lod/sickle<level>.npz"""
import bpy, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); from geo import P, load; from raster import tri
q = load('Sickle'); V, F, UV = q['v'], q['f'], q['uv']; bpy.ops.wm.read_factory_settings(use_empty=True); s = np.linalg.svd(V - V.mean(0), full_matrices=False)[2]; thin = s[2]; px = lambda v: np.stack([(v - V.mean(0)) @ s[0], (v - V.mean(0)) @ s[1]], -1) * 1100 + 256; blade = lambda v: v
def side(v, f, d): n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) @ d; m = np.zeros((512, 512), bool); [m.__setitem__((r, c), True) for i, r, c, b in tri(px(v)[f[n > 0]], 512, 512, 0)]; return m
M0 = [side(V, F, d) for d in (thin, -thin)]; print('side pixels', [int(m.sum()) for m in M0])
for lv, n in ((1, 200), (2, 100), (3, 60)):
    while True:
        me = bpy.data.meshes.new('s'); me.from_pydata(V.tolist(), [], F.tolist()); me.uv_layers.new(name='UVMap').data.foreach_set('uv', UV.ravel()); o = bpy.data.objects.new('s', me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / len(F); m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d'); me = o.data; v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); uv = np.array([l.uv[:] for l in me.uv_layers[0].data]).reshape(-1, 3, 2); bpy.data.objects.remove(o); sh = [float((side(v, f, d) & a).sum() / a.sum()) for d, a in zip((thin, -thin), M0)]
        if min(sh) >= .93 or n > 380: break
        n = int(n * 1.12) + 2
    np.savez(P / f'work/lod/sickle{lv}.npz', v=v, f=f, uv=uv); print('SICKLE LOD', lv, len(f), 'side drawn', np.round(sh, 3))
