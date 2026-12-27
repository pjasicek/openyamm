"""reclip.py <old.glb> <clips.npz> <out.glb> [clip ...]: writes new turns of the cloth joints (Skirt*, Front*, Lock*) into the finished model, in place: mesh, textures, LODs, all other joints, sockets and times stay byte for byte. Fails if the clips differ anywhere else. With clip names only those are written, the others stay byte for byte."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
P = Path(__file__).resolve().parents[1]; old, clips, out = map(Path, sys.argv[1:4]); b = bytearray(old.read_bytes()); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); base = 28 + n; g = np.load(P / 'work/rig.npz'); q = np.load(clips); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
def buf(i): a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; assert a['componentType'] == 5126 and 'byteStride' not in v; w = {'VEC4': 4, 'VEC3': 3, 'SCALAR': 1}[a['type']]; return np.frombuffer(b, 'f4', a['count'] * w, base + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, w)
new, done, seen, ONLY = {}, 0, set(), sys.argv[4:]
for an in d['animations']:
    c = an['name']
    if c + '|R' not in q.files: print('not in the clips:', c); continue
    R = np.einsum('ab,fjbc->fjac', C, q[c + '|R']); p = q[c + '|p'] @ C.T
    for ch in an['channels']:
        s = an['samplers'][ch['sampler']]; nm = d['nodes'][ch['target']['node']]['name']; j = names.index(nm); k = par[j]; x = buf(s['output']); cloth = nm.startswith(('Skirt', 'Front', 'Lock'))
        if ch['target']['path'] == 'rotation':
            L = R[:, j] if k < 0 else R[:, k].transpose(0, 2, 1) @ R[:, j]; assert len(L) == len(x), (c, nm); t = Rotation.from_matrix(L).as_quat(); s_ = np.sign((t[1:] * t[:-1]).sum(1)); s_[s_ == 0] = 1; t[1:] *= np.cumprod(s_)[:, None]; e = 1 - np.abs((t * x).sum(1)).min()
            if cloth and ONLY and c not in ONLY: assert e < 1e-6, (c, nm, e)
            elif cloth: assert s['output'] not in seen; seen.add(s['output']); new[s['output']] = (t if (t[0] @ x[0]) >= 0 else -t).astype('f4'); done += 1
            else: assert e < 1e-6, (c, nm, e)
        else: L = p[:, j] if k < 0 else np.einsum('fba,fb->fa', R[:, k], p[:, j] - p[:, k]); assert np.abs(L - x).max() < 1e-5, (c, nm, np.abs(L - x).max())
used = [s[k] for an in d['animations'] for s in an['samplers'] for k in ('input', 'output')]
for i, t in new.items(): assert used.count(i) == 1; a = d['accessors'][i]; assert 'min' not in a; o = base + d['bufferViews'][a['bufferView']].get('byteOffset', 0) + a.get('byteOffset', 0); b[o:o + t.nbytes] = t.tobytes()
out.write_bytes(b); print('WROTE', out, len(b), 'bytes,', done, 'cloth channels replaced')
