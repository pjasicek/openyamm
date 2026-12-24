"""dump_npz.py <name> ...: work/<name>.blend as plain arrays work/<name>.npz."""
import bpy, sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]
for n in sys.argv[sys.argv.index('--') + 1:]:
    bpy.ops.wm.open_mainfile(filepath=str(P / f'work/{n}.blend')); D = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        me = o.data; me.calc_loop_triangles(); k = len(me.loop_triangles); v = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', v); f = np.empty(k * 3, 'i4'); me.loop_triangles.foreach_get('vertices', f); m = np.empty(k, 'i4'); me.loop_triangles.foreach_get('material_index', m); c = np.array([x.diffuse_color[:3] if x else (.5, .5, .5) for x in me.materials] or [(.5, .5, .5)]); D[o.name + '|v'] = v.reshape(-1, 3); D[o.name + '|f'] = f.reshape(-1, 3); D[o.name + '|c'] = c[np.clip(m, 0, len(c) - 1)]
    np.savez(P / f'work/{n}.npz', **D); print('DUMP', n, len(D) // 3)
