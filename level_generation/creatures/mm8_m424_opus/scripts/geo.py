"""Dumps the frozen UV meshes: geo.py <Head|Body> -> work/geo_<set>.npz (v, f, part, corner normals, corner uvs)."""
import bpy, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; which = sys.argv[sys.argv.index('--') + 1]; bpy.ops.wm.open_mainfile(filepath=str(P / f'work/uv_{which}.blend')); me = bpy.data.objects[which].data; me.calc_loop_triangles(); L = len(me.loops); u = np.empty(L * 2); me.uv_layers.active.data.foreach_get('uv', u); u = u.reshape(-1, 2); n = np.array([x.vector[:] for x in me.corner_normals]); lt = np.array([t.loops[:] for t in me.loop_triangles]); lv = np.array([x.vertex_index for x in me.loops])
np.savez(P / f'work/geo_{which}.npz', v=np.array([x.co[:] for x in me.vertices]), f=lv[lt], n=n[lt], uv=u[lt], part=np.array([x.value for x in me.attributes['part'].data])); print('GEO', which, len(lt), 'tris; smooth', sum(p.use_smooth for p in me.polygons), 'of', len(me.polygons), 'uv layers', [x.name for x in me.uv_layers], 'uv range', u.min(0), u.max(0))
