"""Step 3c: uv_out.py -- <set>: the frozen layout as numbers: work/geo_<set>.npz (f = vertices of rig.npz per corner, uv per corner, part per face)."""
import bpy, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]
for which in sys.argv[sys.argv.index('--') + 1:]:
    bpy.ops.wm.open_mainfile(filepath=str(P / f'work/frozen/uv_{which}.blend')); me = bpy.data.objects[which].data; s = np.zeros(len(me.vertices), 'i4'); me.attributes['src'].data.foreach_get('value', s); p = np.zeros(len(me.vertices), 'i4'); me.attributes['part'].data.foreach_get('value', p)
    f = np.zeros(3 * len(me.polygons), 'i4'); me.loops.foreach_get('vertex_index', f); uv = np.zeros(2 * len(f), 'f4'); me.uv_layers.active.data.foreach_get('uv', uv); co = np.zeros(3 * len(s), 'f4'); me.vertices.foreach_get('co', co)
    g = np.load(P / ('work/rig.npz' if which == 'Quiver' else 'work/bake_in.npz')); assert np.abs(co.reshape(-1, 3) - g['v'][s]).max() < 2e-5, 'the mesh changed after the unwrap'; np.savez(P / f'work/geo_{which}.npz', f=s[f].reshape(-1, 3), uv=uv.reshape(-1, 3, 2), part=p[f.reshape(-1, 3)[:, 0]]); print('GEO', which, len(f) // 3)
