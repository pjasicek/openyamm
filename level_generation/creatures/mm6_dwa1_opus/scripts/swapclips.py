"""New clips into the finished GLB, meshes, LODs, skins and textures left byte for byte as they are: swapclips.py <in.glb> <clips.npz> <out.glb>. Same clip names and lengths as in the file (else export.py and all.sh).
The values are those of export.py; a channel the file does not have must rest at its bind value."""
import json, sys, numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation
import glblib
ALIAS = {'Walking': 'Walk2', 'Running': 'Run2'}      # second names over the same keys (finish.sh)
P = Path(__file__).resolve().parents[1]; src, cl, out = sys.argv[1:]; G = glblib.Glb(src); d = G.d; g = np.load(P / 'work/rig.npz'); c = np.load(cl); N = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); node = {x.get('name'): i for i, x in enumerate(d['nodes'])}; old = bytes(G.B)
def quat(M): q = Rotation.from_matrix(M).as_quat(); s = np.sign((q[1:] * q[:-1]).sum(1)); s[s == 0] = 1; q[1:] *= np.cumprod(s)[:, None]; return q
names = {k.split('|')[0] for k in c.files}; assert names == {a['name'] for a in d['animations']} - set(ALIAS), names; seen = set()
for a in d['animations']:
    if a['name'] in ALIAS: b = next(b for b in d['animations'] if b['name'] == ALIAS[a['name']]); assert [s['output'] for s in a['samplers']] == [s['output'] for s in b['samplers']]; continue
    k = a['name']; R = np.einsum('ab,fjbc->fjac', C, c[k + '|R']); p = c[k + '|p'] @ C.T; r, t = R.copy(), p.copy(); ch = {(x['target']['node'], x['target']['path']): a['samplers'][x['sampler']] for x in a['channels']}; worst = 0.
    for j in range(len(N)):
        if par[j] >= 0: q = par[j]; r[:, j] = np.einsum('fba,fbc->fac', R[:, q], R[:, j]); t[:, j] = np.einsum('fba,fb->fa', R[:, q], p[:, j] - p[:, q])
    for j in range(len(N)):
        for path, val in (('rotation', quat(r[:, j])), ('translation', t[:, j])):
            s = ch.get((node[N[j]], path))
            if s is None: assert path == 'translation' and np.abs(val - np.array(d['nodes'][node[N[j]]]['translation'])).max() < 2e-5, (k, N[j], path); continue
            A = d['accessors'][s['output']]; v = d['bufferViews'][A['bufferView']]; o = v.get('byteOffset', 0) + A.get('byteOffset', 0); assert A['componentType'] == 5126 and A['count'] == len(val) and 'byteStride' not in v and s['output'] not in seen, (k, N[j], A['count'], len(val)); seen.add(s['output']); b = np.ascontiguousarray(val, '<f4').tobytes(); worst = max(worst, np.abs(np.frombuffer(G.B[o:o + len(b)], '<f4') - np.frombuffer(b, '<f4')).max()); G.B[o:o + len(b)] = b
    print(f'{k:9} largest change of a stored value {worst:.4f}')
G.write(out); rest = np.ones(len(old), bool)
for i in seen: A = d['accessors'][i]; v = d['bufferViews'][A['bufferView']]; o = v.get('byteOffset', 0) + A.get('byteOffset', 0); rest[o:o + A['count'] * glblib.K[A['type']] * 4] = False
assert (np.frombuffer(old, 'u1')[rest] == np.frombuffer(bytes(G.B[:len(old)]), 'u1')[rest]).all(); print('everything but the clips unchanged:', int(rest.sum()), 'bytes; WROTE', out)
