"""put_clips.py <in.glb> <out.glb>: writes the cloth joints' motion of work/clips.npz over the same numbers of a finished GLB. Everything else (meshes, LODs, UVs, textures, the body's own motion) keeps every byte. Same joints and frame counts only."""
import json, struct, sys, numpy as np; from pathlib import Path; from scipy.spatial.transform import Rotation
P = Path(__file__).resolve().parents[1]; raw = bytearray(open(sys.argv[1], 'rb').read()); n = struct.unpack_from('<I', raw, 12)[0]; d = json.loads(raw[20:20 + n]); base = 28 + n; g, c = np.load(P / 'work/rig.npz'), np.load(P / 'work/clips.npz'); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); cloth = {j for j, x in enumerate(names) if x.startswith(('Skirt', 'Front', 'Mantle')) and x[-1].isdigit()}
def quat(M): q = Rotation.from_matrix(M).as_quat(); s = np.sign((q[1:] * q[:-1]).sum(1)); s[s == 0] = 1; q[1:] *= np.cumprod(s)[:, None]; return q
def room(i, k):
    a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; assert a['componentType'] == 5126 and not v.get('byteStride'); return np.ndarray((a['count'], k), '<f4', raw, base + v.get('byteOffset', 0) + a.get('byteOffset', 0)), a
seen = set(); old = {}
for a in d['animations']:
    R = np.einsum('ab,fjbc->fjac', C, c[a['name'] + '|R'].astype(float)); p = c[a['name'] + '|p'].astype(float) @ C.T; got = set()
    for ch in a['channels']:
        j = names.index(d['nodes'][ch['target']['node']]['name']); path = ch['target']['path']; k = par[j]; lr = np.einsum('fba,fbc->fac', R[:, k], R[:, j]) if k >= 0 else R[:, j]; new = quat(lr) if path == 'rotation' else np.einsum('fba,fb->fa', R[:, k], p[:, j] - p[:, k]) if k >= 0 else p[:, j]
        i = a['samplers'][ch['sampler']]['output']; x, ac = room(i, new.shape[1]); assert len(x) == len(new), a['name']
        if j not in cloth:
            e = np.abs(np.abs(x) - np.abs(new)).max(); assert e < 2e-4, (a['name'], names[j], path, 'the body differs', e); continue
        assert i not in seen, 'one track shared by two joints'; seen.add(i); x[:] = new; got.add((j, path))
        if 'min' in ac: old[i] = 1
    assert got == {(j, q) for j in cloth for q in ('rotation', 'translation')}, a['name']
assert not old, 'tracks with min and max: rewrite them too'
Path(sys.argv[2]).write_bytes(raw); print('WROTE', sys.argv[2], len(seen), 'tracks')
