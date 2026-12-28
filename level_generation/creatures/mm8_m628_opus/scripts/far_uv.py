"""far_uv.py <level>: own charts for a far level with claude_shared/uv_atlas.py (inside Blender: far.sh): every small closed piece is cut open into one chart -> work/reduce/uv_<level>.npz: uv (F,3,2), v up, and the texture size. The head gets more density, what is hardly seen less."""
import sys, bpy
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; O = P / 'work/reduce'; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
SIZE = {'1': 1024, '2': 512, '3': 256}; F = dict(Skull=1.5, Jaw=1.5, Teeth=1.9, Lining=.45, Dark=.35)
for l in sys.argv[sys.argv.index('--') + 1:]:
    z = np.load(O / f'geo_{l}.npz'); v, f = z['v'], z['f']; cls = np.array([x.split('.')[0].split('|')[0] for x in z['lab'].astype(str)]); bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new('m'); me.from_pydata(v.tolist(), [], f.tolist()); assert len(me.polygons) == len(f); o = bpy.data.objects.new('m', me); bpy.context.scene.collection.objects.link(o)
    for c, k in F.items():
        if (cls == c).any(): o.vertex_groups.new(name=c).add([int(x) for x in np.unique(f[cls == c])], 1., 'REPLACE')
    N = SIZE[l[0]]; r = uv_atlas.unwrap(o, size=N, margin_px=2 if N > 600 else 1, charts='xatlas', cut_closed=True, merge_below=14, seam_rounds=2, group_factors=F, weld=0, packer='sparrow', sparrow_seconds=20, sparrow_runs=4); u = np.zeros(len(me.loops) * 2, 'f4'); me.uv_layers['UVMap'].data.foreach_get('uv', u); u = u.reshape(-1, 3, 2).astype(float); assert [list(p.vertices) for p in me.polygons] == f.tolist()
    a = np.abs((u[:, 1, 0] - u[:, 0, 0]) * (u[:, 2, 1] - u[:, 0, 1]) - (u[:, 1, 1] - u[:, 0, 1]) * (u[:, 2, 0] - u[:, 0, 0])) / 2; t = v[f]; A = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2; b = ~np.isin(cls, list(F)); np.savez(O / f'uv_{l}.npz', uv=u, size=N); print('FARUV', l, 'charts', r['charts'], 'filled', round(a.sum(), 2), f'{np.sqrt(A[b].sum() / a[b].sum()) / N * 1000:.2f} mm per texel', 'range', u.min().round(4), u.max().round(4), r['packer_used'], flush=True)
