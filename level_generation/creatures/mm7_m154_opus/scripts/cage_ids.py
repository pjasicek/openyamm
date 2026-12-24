"""One-off: the vertex numbers of the face loops (lids, lips, nostrils) known from an earlier character's cut-out head, translated to the numbers of the whole base mesh.
Reads that project's body.blend, writes scripts/face_ids.json."""
import bpy, bmesh, json, re
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; Q = P.parent / 'mm8_m424_opus'
bpy.ops.wm.open_mainfile(filepath=str(Q / 'work/body.blend')); me = bpy.data.objects['Body'].data; print('body verts', len(me.vertices))
bm = bmesh.new(); bm.from_mesh(me); lay = bm.verts.layers.int.new('o'); 
for v in bm.verts: v[lay] = v.index
keep = lambda c: abs(c.x) < .16 and c.z > 1.30 and (c.z > 1.50 or (c.y < 0 and abs(c.x) < .10) or (c.z > 1.455 and abs(c.x) < .13))
bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median())], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
ids = [v[lay] for v in bm.verts]; n = len(np.load(Q / 'work/skin_cage.npz')['X']); print(len(ids), n); assert len(ids) == n
src = (Q / 'scripts/face_low.py').read_text(); g = {}; exec('\n'.join(l for l in src.splitlines() if re.match(r'(R1|R2|R3|KEEP|UP|RIM_N|RIM_U) ?[=,]', l)), g); out = {}
for k in ('R1', 'R2', 'R3', 'RIM_N', 'PIT', 'RIM_U'): out[k] = [ids[i] for i in g[k]]
for k in ('UP', 'LO'): out[k] = {str(ids[a]): b for a, b in g[k].items()}
b2 = re.search(r'drop = inside\(F, R1, (\[[^\]]*\])', src).group(1); out['B1'] = [ids[i] for i in eval(b2)]
half = eval(re.search(r'half = (\[[^\]]*\])', src).group(1)); q = eval(re.search(r'; q = (\[[^\]]*\])', src).group(1)); out['HALF'], out['MOUTH_IN'] = [ids[i] for i in half], [ids[i] for i in q]; out['WING'] = ids[2655]; out['MISS'] = None
(P / 'scripts/face_ids.json').write_text(json.dumps(out)); print({k: (len(v) if v and not isinstance(v, int) else v) for k, v in out.items()})
