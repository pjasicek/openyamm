"""New clips in a finished GLB, nothing else touched: new_clips.py <installed.glb> <clips.npz> <out.glb>. Works when clips, frames and channels are the same as in the file (they are: same seconds): the numbers of the animation outputs are
written over the old ones in place. Then proves it: header, JSON and every byte outside those outputs are equal, seconds are (frames - 1) / 30, and the joints of every clip stand where clips.npz has them."""
import json, struct, sys
import numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; src, npz, out = sys.argv[1:4]; b = bytearray(open(src, 'rb').read()); old = bytes(b); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); B = 28 + n; g = np.load(P / 'work/frozen/rig.npz'); c = np.load(npz); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); J = len(names); N = d['nodes']; node = {x.get('name'): i for i, x in enumerate(N)}; assert sorted({k.split('|')[0] for k in c.files}) == sorted(a['name'] for a in d['animations'])
def span(i): a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; assert a['componentType'] == 5126 and 'byteStride' not in v; k = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]; return B + v.get('byteOffset', 0) + a.get('byteOffset', 0), a['count'], k
def quat(M): q = Ro.from_matrix(M).as_quat(); s = np.sign((q[1:] * q[:-1]).sum(1)); s[s == 0] = 1; q[1:] *= np.cumprod(s)[:, None]; return q
touched = np.zeros(len(b), bool); seen = set()
for a in d['animations']:
    R = np.einsum('ab,fjbc->fjac', C, c[a['name'] + '|R']); p = c[a['name'] + '|p'] @ C.T; F = len(R); lr, lp = R.copy(), p.copy()
    for j in range(J):
        if par[j] >= 0: k = par[j]; lr[:, j] = np.einsum('fba,fbc->fac', R[:, k], R[:, j]); lp[:, j] = np.einsum('fba,fb->fa', R[:, k], p[:, j] - p[:, k])
    has = {(names.index(N[q['target']['node']]['name']), q['target']['path']): a['samplers'][q['sampler']] for q in a['channels']}
    for j in range(J):
        if (j, 'translation') not in has: assert np.abs(lp[:, j] - N[node[names[j]]]['translation']).max() < 3e-5, (a['name'], names[j])
    for (j, path), s in has.items():
        o, cnt, k = span(s['output']); assert cnt == F and s['output'] not in seen; seen.add(s['output']); v = np.ascontiguousarray(quat(lr[:, j]) if path == 'rotation' else lp[:, j], '<f4'); assert v.shape == (F, k) and np.isfinite(v).all(); b[o:o + v.nbytes] = v.tobytes(); touched[o:o + v.nbytes] = True
        t0, tc, _ = span(s['input']); t = np.frombuffer(b, '<f4', tc, t0); assert np.abs(t - np.arange(F) / 30).max() < 1e-4, 'seconds'
Path(out).parent.mkdir(parents=True, exist_ok=True); open(out, 'wb').write(b); x, y = np.frombuffer(old, 'u1'), np.frombuffer(bytes(b), 'u1'); assert len(x) == len(y) and (x[~touched] == y[~touched]).all(); worst = 0
for a in d['animations']:
    F = len(c[a['name'] + '|R']); val = {(q['target']['node'], q['target']['path']): (lambda o, cnt, k: np.frombuffer(b, '<f4', cnt * k, o).reshape(cnt, k).astype(float))(*span(a['samplers'][q['sampler']]['output'])) for q in a['channels']}; W = {}
    for j in range(J): i = node[names[j]]; q = val.get((i, 'rotation'), np.tile(N[i]['rotation'], (F, 1))); t = val.get((i, 'translation'), np.tile(N[i]['translation'], (F, 1))); M = Ro.from_quat(q).as_matrix(); W[j] = (M, t) if par[j] < 0 else (W[par[j]][0] @ M, W[par[j]][1] + np.einsum('fab,fb->fa', W[par[j]][0], t)); worst = max(worst, np.abs(W[j][1] - c[a['name'] + '|p'][:, j] @ C.T).max())
    print(a['name'], F, 'frames', round((F - 1) / 30, 3), 's')
print(f'WROTE {out}: {touched.sum()} bytes of animation outputs rewritten, the other {(~touched).sum()} bytes and the length are the same; joints off by at most {worst * 1000:.3f} mm')
