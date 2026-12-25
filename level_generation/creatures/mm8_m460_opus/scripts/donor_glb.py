"""The Cast the user accepted earlier (project mm8_m460_animfix_claude, not a library clip) as a donor for clips.py: world matrices in Blender axes at 30 fps -> work/donor_CAST0.npz (names, bind_R, bind_p, Cast|R p t, Standing|R p t)."""
import sys; from pathlib import Path; import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); from glblib import Glb
a = Glb(P.parent / 'mm8_m460_animfix_claude/export/mm8_m460.glb'); N = a.d['nodes']; par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}; C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]]); order = []
def walk(i): order.append(i); [walk(c) for c in N[i].get('children', [])]
[walk(i) for i in range(len(N)) if i not in par]
def world(clip, sec=None):
    n = 1 if clip is None else round(a.end(clip) * 30) + 1; tq = np.arange(n) / 30; ch = {} if clip is None else {(c['target']['node'], c['target']['path']): a.clip(clip)['samplers'][c['sampler']] for c in a.clip(clip)['channels']}; R, p = {}, {}
    for i in order:
        q = np.tile(N[i].get('rotation', [0, 0, 0, 1.]), (n, 1)); t = np.tile(np.array(N[i].get('translation', [0, 0, 0]), float), (n, 1))
        if (i, 'rotation') in ch: s = ch[i, 'rotation']; k = a.acc(s['input'])[:, 0]; v = a.acc(s['output']).astype(float).copy(); [v.__setitem__(f, -v[f]) for f in range(1, len(v)) if v[f] @ v[f - 1] < 0]; q = PchipInterpolator(k, v)(np.clip(tq, k[0], k[-1])) if len(k) > 1 else np.tile(v[0], (n, 1))
        if (i, 'translation') in ch: s = ch[i, 'translation']; k = a.acc(s['input'])[:, 0]; v = a.acc(s['output']).astype(float); t = PchipInterpolator(k, v)(np.clip(tq, k[0], k[-1])) if len(k) > 1 else np.tile(v[0], (n, 1))
        r = Ro.from_quat(q).as_matrix(); u = par.get(i)
        if u is None: R[i], p[i] = r, t
        else: R[i] = R[u] @ r; p[i] = p[u] + np.einsum('nij,nj->ni', R[u], t)
    return np.stack([C @ R[i] for i in range(len(N))], 1), np.stack([p[i] @ C.T for i in range(len(N))], 1), tq
o = dict(names=np.array([n.get('name', '') for n in N])); R, p, _ = world(None); o['bind_R'], o['bind_p'] = R[0], p[0]
for c in ('Cast', 'Standing'): o[c + '|R'], o[c + '|p'], o[c + '|t'] = world(c)
np.savez_compressed(P / 'work/donor_CAST0.npz', **o); print('CAST0', len(o['Cast|t']), 'frames')
