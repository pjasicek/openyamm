"""patch_gaits.py <in.glb> <clips.npz> <out.glb> [clip ...]: writes the keys of Walk, Run, Sprint into a copy of an exported GLB. Every other byte (meshes, LODs, textures, one-shots) stays."""
import json, struct, sys
import numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); N = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
b = bytearray(open(sys.argv[1], 'rb').read()); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); o0 = 28 + n; c = np.load(sys.argv[2]); clips = sys.argv[4:] or ['Walk', 'Run', 'Sprint']; js = json.dumps(d)
def acc(i): a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; k = dict(SCALAR=1, VEC3=3, VEC4=4)[a['type']]; assert a['componentType'] == 5126 and 'byteStride' not in v; return np.frombuffer(b, '<f4', a['count'] * k, o0 + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
for an in d['animations']:
    if an['name'] not in clips: continue
    R, p, t = (c[f"{an['name']}|{k}"].astype(float) for k in 'Rpt'); W = np.einsum('ab,njbc->njac', C, R); w = p @ C.T; worst = 0
    for ch in an['channels']:
        s = an['samplers'][ch['sampler']]; j = N.index(d['nodes'][ch['target']['node']]['name']); q = par[j]; out = acc(s['output']); x = acc(s["input"])[:, 0]; assert len(out) == len(R) == len(x); worst = max(worst, np.abs(x - t).max())
        if ch['target']['path'] == 'rotation':
            v = Ro.from_matrix(W[:, j] if q < 0 else np.einsum('nba,nbc->nac', W[:, q], W[:, j])).as_quat()
            for i in range(1, len(v)): v[i] *= 1 if v[i] @ v[i - 1] >= 0 else -1
        else: v = w[:, j] if q < 0 else np.einsum('nba,nb->na', W[:, q], w[:, j] - w[:, q])
        out[:] = v.astype('<f4')
        k = d['accessors'][s['output']]
        if 'min' in k: k['min'], k['max'] = v.min(0).tolist(), v.max(0).tolist()
    print(an['name'], len(an["channels"]), "channels written; key times against the clip file, max s", worst.round(4), "end", x[-1].round(4), t[-1].round(4))
assert json.dumps(d) == js, 'an output accessor carries min/max: header would change'
open(sys.argv[3], 'wb').write(b)
