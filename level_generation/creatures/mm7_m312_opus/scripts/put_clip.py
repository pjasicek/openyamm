"""put_clip.py <in.glb> <out.glb> <clip in the model> <clip in work/clips.npz>: replaces the keys of one clip in a finished GLB (same frames, joints and channels) and leaves every other byte range as it is, so a change of one clip needs no new LODs."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
P = Path(__file__).resolve().parents[1]; b = Path(sys.argv[1]).read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); B = bytearray(b[28 + n:]); g = np.load(P / 'work/rig.npz'); NM = [str(x) for x in g['names']]; par = g['parent'].astype(int)
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); c = np.load(P / 'work/clips.npz'); R = np.einsum('ab,fjbc->fjac', C, c[sys.argv[4] + '|R']); p = c[sys.argv[4] + '|p'] @ C.T; an = next(a for a in d['animations'] if a['name'] == sys.argv[3]); done = set(); rest = g['pos'] @ C.T; R0 = C @ g['R']
def loc(j):
    if par[j] < 0: return R[:, j], p[:, j]
    k = par[j]; return np.swapaxes(R[:, k], 1, 2) @ R[:, j], np.einsum('fba,fb->fa', R[:, k], p[:, j] - p[:, k])
for ch in an['channels']:
    j = NM.index(d['nodes'][ch['target']['node']]['name']); path = ch['target']['path']; done.add((j, path)); a = d['accessors'][an['samplers'][ch['sampler']]['output']]; v = d['bufferViews'][a['bufferView']]; r, t = loc(j)
    if path == 'rotation': q = Rotation.from_matrix(r).as_quat(); s = np.sign((q[1:] * q[:-1]).sum(1)); s[s == 0] = 1; q[1:] *= np.cumprod(s)[:, None]
    else: q = t
    q = q.astype('f4'); assert q.shape == (a['count'], 4 if path == 'rotation' else 3) and 'byteStride' not in v and sum(x.get('bufferView') == a['bufferView'] for x in d['accessors']) == 1, (j, path); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); B[o:o + q.nbytes] = q.tobytes()
for j in range(len(NM)):                                    # nothing may move that the model has no channel for
    if par[j] >= 0 and (j, 'translation') not in done: assert np.abs(loc(j)[1] - R0[par[j]].T @ (rest[j] - rest[par[j]])).max() < 5e-5, NM[j]
Path(sys.argv[2]).write_bytes(b[:28 + n] + bytes(B)); print('put', sys.argv[3], len(R), 'frames,', len(done), 'channels ->', sys.argv[2])
