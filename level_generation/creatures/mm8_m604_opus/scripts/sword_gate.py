"""Gate of the sword on the floor (Y1 of panel 2), on the exported GLB as the game plays it (local keys, linear between them), at every quarter frame.
FAIL when: its lowest point is under -3 mm in any clip; in Death from f30 on and in Dead it is not within -0.5..3 mm, its top is over 70 mm, or it moves more than 4 mm (the keys hang on the hand); it crosses skin, mantle or strip there. sword_gate.py [glb] [sword glb]; exit 1 on FAIL."""
import sys
import numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation as Ro
from glblib import *
P = Path(__file__).resolve().parents[1]; a = sys.argv[1:]; g = Glb(a[0] if a else P / 'export/mm8_m604.glb'); s = Glb(a[1] if len(a) > 1 else P / 'export/mm8_m604_sword_opus.glb'); N = g.d['nodes']; par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}; js = next(i for i, n in enumerate(N) if n.get('name') == 'Sword'); bad = 0
q = s.d['meshes'][0]['primitives'][0]; SV = s.acc(q['attributes']['POSITION']).astype(float); SF = s.acc(q['indices']).reshape(-1, 3).astype(int)
def world(clip, t):      # 4x4 of every node at the times t
    T = [np.repeat(np.array(n.get('translation', [0, 0, 0]), float)[None], len(t), 0) for n in N]; Q = [np.repeat(np.array(n.get('rotation', [0, 0, 0, 1]), float)[None], len(t), 0) for n in N]; A = g.clip(clip)
    for c in A['channels']:
        m = A['samplers'][c['sampler']]; k = g.acc(m['input'])[:, 0].astype(float); v = g.acc(m['output']).astype(float); i = np.clip(np.searchsorted(k, t, 'right') - 1, 0, max(len(k) - 2, 0)); e = np.minimum(i + 1, len(k) - 1); u = np.clip((t - k[i]) / np.maximum(k[e] - k[i], 1e-9), 0, 1)[:, None]; j = c['target']['node']
        if c['target']['path'] == 'translation': T[j] = v[i] * (1 - u) + v[e] * u
        else: x, y = Ro.from_quat(v[i]), Ro.from_quat(v[e]); Q[j] = (x * Ro.from_rotvec((x.inv() * y).as_rotvec() * u)).as_quat()
    W = {}
    def w(i):
        if i not in W:
            M = np.zeros((len(t), 4, 4)); M[:, 3, 3] = 1; M[:, :3, :3] = Ro.from_quat(Q[i]).as_matrix(); M[:, :3, 3] = T[i]; W[i] = w(par[i]) @ M if i in par else M
        return W[i]
    return [w(i) for i in range(len(N))]
def cross(A, a, B, b):      # edges of (A,a) through triangles of (B,b): number
    lo, hi = np.maximum(A.min(0), B.min(0)) - .002, np.minimum(A.max(0), B.max(0)) + .002; a = a[((A[a].min(1) <= hi) & (A[a].max(1) >= lo)).all(1)]; b = b[((B[b].min(1) <= hi) & (B[b].max(1) >= lo)).all(1)]
    if not len(a) or not len(b): return 0
    e = np.unique(np.sort(np.vstack([a[:, [0, 1]], a[:, [1, 2]], a[:, [2, 0]]]), 1), axis=0); o, d = A[e[:, 0]], A[e[:, 1]] - A[e[:, 0]]; v0, e1, e2 = B[b[:, 0]], B[b[:, 1]] - B[b[:, 0]], B[b[:, 2]] - B[b[:, 0]]; n = 0
    for i in range(0, len(o), 400):
        O, D = o[i:i + 400, None], d[i:i + 400, None]; h = np.cross(D, e2[None]); det = (e1 * h).sum(2); det = np.where(np.abs(det) < 1e-14, 1e-14, det); S = O - v0; u = (S * h).sum(2) / det; k = np.cross(S, e1[None]); v = (D * k).sum(2) / det; t = (e2 * k).sum(2) / det; n += int(((u >= 0) & (v >= 0) & (u + v <= 1) & (t >= 0) & (t <= 1)).sum())
    return n
sk = g.d['skins'][0]; IB = g.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); prims = g.d['meshes'][g.skinned_mesh()]['primitives']; BV, BF, BJ, BW, o = [], [], [], [], 0
for q in prims: at = q['attributes']; x = g.acc(at['POSITION']).astype(float); BV.append(x); BF.append(g.acc(q['indices']).reshape(-1, 3).astype(int) + o); BJ.append(g.acc(at['JOINTS_0']).astype(int)); BW.append(g.acc(at['WEIGHTS_0']).astype(float)); o += len(x)
BV, BF, BJ, BW = map(np.vstack, (BV, BF, BJ, BW))
def body(W, f): M = np.stack([W[j][f] for j in sk['joints']]) @ IB; X = np.einsum('vkab,vb->vka', M[BJ][..., :3, :], np.c_[BV, np.ones(len(BV))]); return (X * BW[..., None]).sum(1)
for clip in sorted(x['name'] for x in g.d['animations']):
    n = int(round(g.end(clip) * 30)); f = np.arange(0, n + .01, .25); W = world(clip, f / 30); X = np.einsum('fab,vb->fva', W[js][:, :3, :3], SV) + W[js][:, None, :3, 3]; lo, hi = X[..., 1].min(1) * 1e3, X[..., 1].max(1) * 1e3; msg = []; k = lo.argmin()      # y is up in the GLB
    if lo[k] < -3: msg.append('under the floor')
    if clip in ('Death', 'Dead'):
        r = np.flatnonzero(f >= (30 if clip == 'Death' else 0)); mv = np.linalg.norm(X[r] - X[r[-1]], axis=2).max() * 1e3; c = sum(cross(X[i], SF, B, BF) + cross(B, BF, X[i], SF) for i in r[::2] for B in [body(W, i)]); print(f'   {clip} lying: lowest {lo[r].min():.1f}..{lo[r].max():.1f} mm, top {hi[r].max():.1f}, moves {mv:.1f}, crossings with the figure {c}')
        if lo[r].min() < -.5 or lo[r].max() > 3 or hi[r].max() > 70: msg.append('does not lie on the floor')
        if mv > 4: msg.append('moves while lying')
        if c: msg.append('crosses the figure')
        if clip == 'Death': fl = [(float(f[i]), cross(X[i], SF, B, BF) + cross(B, BF, X[i], SF)) for i in np.flatnonzero((f >= 4) & (f < 30))[::2] for B in [body(W, i)]]; print('   in the air, crossings', [x for x in fl if x[1]])
    print(clip, f'sword lowest {lo[k]:.1f} mm at f{f[k]:g}', 'FAIL ' + ', '.join(msg) if msg else 'PASS'); bad += bool(msg)
print('SWORD GATE', 'FAIL' if bad else 'PASS'); sys.exit(bool(bad))
