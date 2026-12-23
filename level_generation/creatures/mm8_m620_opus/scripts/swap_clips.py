"""swap_clips.py <glb in> <glb out> <clip> ...: writes these clips from work/clips.npz into a finished GLB, in place of the old numbers. Same frames and channels
as before or it stops; meshes, textures, LODs and all other clips stay byte for byte. For repairs of a clip without a new LOD build."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; a = sys.argv[1:]; b = bytearray(open(a[0], 'rb').read()); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); o0 = 28 + n
g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); N = [str(x) for x in g['names']]; par = g['parent']; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); own = {}
for an in d['animations']:
    for s in an['samplers']: own.setdefault(s['output'], set()).add(an['name'])
for an in [x for x in d['animations'] if x['name'] in a[2:]]:
    R = np.einsum('ab,fjbc->fjac', C, c[an['name'] + '|R']); p = c[an['name'] + '|p'] @ C.T; worst = 0
    for ch in an['channels']:
        k = an['samplers'][ch['sampler']]['output']; A = d['accessors'][k]; v = d['bufferViews'][A['bufferView']]; o = o0 + v.get('byteOffset', 0) + A.get('byteOffset', 0); j = N.index(d['nodes'][ch['target']['node']]['name']); q = par[j]
        assert own[k] == {an['name']} and A['componentType'] == 5126 and A['count'] == len(R), (an['name'], N[j])
        if ch['target']['path'] == 'rotation':
            x = Ro.from_matrix(R[:, j] if q < 0 else R[:, q].transpose(0, 2, 1) @ R[:, j]).as_quat()
            for f in range(1, len(x)): x[f] *= -1 if x[f] @ x[f - 1] < 0 else 1
        else: x = p[:, j] if q < 0 else np.einsum('fba,fb->fa', R[:, q], p[:, j] - p[:, q])
        w = np.ndarray(x.shape, '<f4', b, o); worst = max(worst, float(np.abs(np.abs(w) - np.abs(x)).max())); w[:] = x; [A.pop(m, None) for m in ()]
        assert 'min' not in A
    print(an['name'], len(R), 'frames', len(an['channels']), 'channels, largest change', round(worst, 4))
Path(a[1]).write_bytes(b)
