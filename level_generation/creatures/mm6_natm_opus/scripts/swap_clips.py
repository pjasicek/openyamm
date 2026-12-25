"""swap_clips.py <clips.npz> <in.glb> <out.glb>: writes changed clip tracks into the finished file, byte for byte in place. Meshes, UVs, weights, LODs, textures, times and every other track stay as they are; stops if anything but hanging parts (and in Death the right arm) would change."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
P = Path(__file__).resolve().parents[1]; c = np.load(sys.argv[1]); o = np.load(P / 'work/frozen/clips.npz'); g = np.load(P / 'work/frozen/rig.npz'); B = bytearray(open(sys.argv[2], 'rb').read()); B0 = bytes(B); n = struct.unpack_from('<I', B, 12)[0]; d = json.loads(B[20:20 + n]); base = 28 + n; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); K = 1.70 / float(g['v'][:, 2].max()); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); J = len(names); node = {x.get('name'): i for i, x in enumerate(d['nodes'])}
HANG = ('B_Cape', 'B_Loin', 'B_Cord', 'B_Tassel'); ARM = ('B_R_UpperArm', 'B_R_UpperArmTwist', 'B_R_Forearm', 'B_R_ForearmTwist', 'B_R_Hand'); touched = []; spans = []
def local(z, a):
    R = np.einsum('ab,fjbc->fjac', C, z[a + '|R']); p = z[a + '|p'] * K @ C.T; r, t = R.copy(), p.copy()
    for j in range(J):
        k = par[j]
        if k >= 0: r[:, j] = np.einsum('fba,fbc->fac', R[:, k], R[:, j]); t[:, j] = np.einsum('fba,fb->fa', R[:, k], p[:, j] - p[:, k])
    return r, t
for A in d['animations']:
    a = A['name']; (r1, t1), (r0, t0) = local(c, a), local(o, a); ch = {(x['target']['node'], x['target']['path']): A['samplers'][x['sampler']] for x in A['channels']}; used = [s['output'] for s in A['samplers']]; assert len(set(used)) == len(used)
    for j, nm in enumerate(names):
        ang = np.degrees(Rotation.from_matrix(np.einsum('fba,fbc->fac', r0[:, j], r1[:, j])).magnitude()).max(); mv = np.abs(t1[:, j] - t0[:, j]).max()
        for path, val, on in (('rotation', None, ang > .01), ('translation', t1[:, j], mv > 1e-5)):
            if not on: continue
            assert nm.startswith(HANG) or a == 'Death' and nm in ARM and path == 'rotation', (a, nm, path, ang, mv)
            s = ch.get((node[nm], path))
            if s is None: assert path == 'translation' and mv < 2e-4, (a, nm, path, mv); continue
            if path == 'rotation':
                val = Rotation.from_matrix(r1[:, j]).as_quat()
                for i in range(1, len(val)): val[i] *= -1 if val[i] @ val[i - 1] < 0 else 1
            q = d['accessors'][s['output']]; v = d['bufferViews'][q['bufferView']]; assert q['componentType'] == 5126 and q['count'] == len(val) and 'byteStride' not in v and s['interpolation'] == 'LINEAR'; at = base + v.get('byteOffset', 0) + q.get('byteOffset', 0); b = val.astype('<f4').tobytes(); B[at:at + len(b)] = b; spans.append((at, at + len(b))); touched.append((a, nm))
m = np.frombuffer(B0, 'u1') != np.frombuffer(bytes(B), 'u1'); k = np.zeros(len(B), bool)
for x, y in spans: k[x:y] = True
assert not (m & ~k).any() and len(B) == len(B0); open(sys.argv[3], 'wb').write(B); print('SWAPPED', len(touched), 'tracks in', sorted({x for x, _ in touched}), '| other than hanging parts:', sorted({t for t in touched if not t[1].startswith(HANG)}), '| all other bytes equal')
