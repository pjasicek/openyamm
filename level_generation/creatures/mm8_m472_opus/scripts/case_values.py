"""case_values.py: everything the lead's regression case needs, read from export/mm8_m472.glb (nodes, joints, clips, sockets, tiers, bounds)."""
import json, struct, sys, hashlib; import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; F = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'export/mm8_m472.glb'; SCALE = 112.985807685359
b = F.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); names = [x.get('name') for x in j['nodes']]; A = j['accessors']
print('sha256', hashlib.sha256(b).hexdigest(), len(b), 'bytes')
for i, x in enumerate(j['nodes']):
    if 'mesh' in x:
        m = j['meshes'][x['mesh']]; pr = m['primitives']; lo = [min(A[p['attributes']['POSITION']]['min'][k] for p in pr) for k in range(3)]; hi = [max(A[p['attributes']['POSITION']]['max'][k] for p in pr) for k in range(3)]
        print('mesh node', names[i], sum(A[p['indices']]['count'] for p in pr) // 3, 'tris', len(pr), 'primitives', 'min', [round(v, 4) for v in lo], 'max', [round(v, 4) for v in hi], 'height x scale %.2f' % ((hi[1] - lo[1]) * SCALE))
print('skins', [(s.get('name'), len(s['joints'])) for s in j['skins']]); print('sockets', [(k, names[next(i for i, x in enumerate(j['nodes']) if names.index(k) in x.get('children', []))]) for k in names if k and 'Socket' in k])
print('skirt', [k for k in names if k and k.startswith('Skirt')]); print('nodes wanted', {k: k in names for k in ('Skirt0_3', 'Robe_00_3', 'B_R_Finger42', 'B_Spine', 'B_Neck', 'B_Head')})
for a in j['animations']: print('clip', a['name'], max(A[s['input']]['max'][0] for s in a['samplers']))
print('variants', j.get('extensions', {}).get('KHR_materials_variants')); print('materials', [m.get('name') for m in j['materials']], 'images', len(j.get('images', [])))
if len(sys.argv) < 2:      # the engine's picking bounds are those of the posed mesh
    from pose import Fig
    G = Fig(clips='frozen/clips'); h = [np.ptp(G.mesh('Standing', k)[:, 2]) * SCALE for k in range(0, G.n('Standing'), 10)]; print('posed height in Standing x scale: %.2f to %.2f' % (min(h), max(h)))
