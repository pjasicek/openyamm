"""line.py <mm6_lch.glb> : LOD2 and LOD3 lose the inner shells before the reduction (shell.py); here the sleeves, boot shafts and bracers get a lining after it: a reversed
twin of every triangle, normals turned, .7 mm inside (ray tests lose one of two faces in the same place). The dark face of the mouth gets one too. In place; the shadow meshes stay."""
from glbio import *
import os; CFG = json.loads(Path(os.environ['LCH_FAR']).read_text()) if os.environ.get('LCH_FAR') else {}; LOD_DIR = Path(CFG.get('dir', P / 'work/lod'))
LINED = {2: ('Sleeve', 'Boot', 'Bracer'), 3: ('Sleeve.outer', 'Boot', 'Bracer')}
LINED = {int(k): tuple(v) for k, v in CFG['lined'].items()} if 'lined' in CFG else LINED
def mouth(p, F, teeth, dark):
    """The tooth strips on a smooth arch between two even edges (picked from LOD0's single teeth they were ragged), and the dark face as a sheet of its own, both sides, 1 cm behind them."""
    A = p['attributes']; pos = acc(A['POSITION'])
    for lo, hi, part in ((1.606, 1.640, 'Teeth.up'), (1.572, 1.600, 'Teeth.low')):
        q = X[np.unique(shell.F[shell.PN == part])]; c = q[:, 2].min() - .012; r, a = np.hypot(q[:, 0], q[:, 2] - c), np.arctan2(q[:, 0], q[:, 2] - c); out = np.array([r[np.abs(a - b) < .22].max() for b in np.linspace(a.min(), a.max(), 15)]); i = np.unique(F[teeth]); i = i[np.abs(pos[i, 1] - q[:, 1].mean()) < .022]; b = np.arctan2(pos[i, 0], pos[i, 2] - c); m = 7 if L == 2 else 5; g = np.linspace(a.min(), a.max(), m); b = g[np.abs(b[:, None] - g).argmin(1)]; R = np.interp(b, np.linspace(a.min(), a.max(), 15), np.convolve(np.pad(out, 1, 'edge'), [.25, .5, .25], 'valid')) + .001
        pos[i] = np.stack([np.sin(b) * R, np.where(pos[i, 1] > q[:, 1].mean(), hi, lo), c + np.cos(b) * R], 1)
    A['POSITION'] = put(pos.astype('<f4'), d['accessors'][A['POSITION']], 34962); u, i = np.unique(F[dark], return_inverse=True); i = i.reshape(-1, 3); w = RAW[u].astype(float); mid = np.abs(w[:, 0]) < .04; w[mid, 0] *= .9; w[mid, 2] -= .010; w[w[:, 1] > 1.60, 1] += .014; o = w - [0, 1.6, -.02]; o[:, 1] = 0; o /= np.linalg.norm(o, axis=1)[:, None]; N0 = len(pos)
    for k, q in list(A.items()): x = acc(q); y = (np.r_[w, w - .0007 * o] if k == 'POSITION' else np.r_[o, -o] if k == 'NORMAL' else np.r_[x[u], x[u]]).astype(x.dtype); A[k] = put(np.concatenate([x, y]), d['accessors'][q], 34962)
    G = np.concatenate([F[~dark], i + N0, i[:, ::-1] + N0 + len(u)]); p['indices'] = put(G.reshape(-1, 1).astype('<u4'), dict(type='SCALAR'), 34963); print('MOUTH teeth', int(teeth.sum()), 'dark', int(dark.sum()) * 2); return G
for L, names in LINED.items():
    tot = 0
    for p in M[f'Lich_LOD{L}']['primitives']:
        A = p['attributes']; pos = acc(A['POSITION']); F = acc(p['indices']).reshape(-1, 3).astype(int); raw = RAW = pos.copy(); n = parts(pos, F); thin = np.unique(F[np.array([x.startswith(('Bone.femur', 'Bone.tibia')) for x in n])]) if L == 3 else []
        if len(thin):                                          # LOD3: the leg bones a third thicker than they are, or they break into threads
            for s_ in (-1, 1):
                for bone in ('Bone.femur', 'Bone.tibia'):
                    i = np.unique(F[np.array([x == f"{bone}.{'L' if s_ > 0 else 'R'}" for x in n])]); q = pos[i]; h = np.linspace(q[:, 1].min(), q[:, 1].max(), 5); c = np.array([[(lambda z: (z.min(0) + z.max(0)) / 2)(q[np.abs(q[:, 1] - y) < max(.07, np.abs(q[:, 1] - y).min() + .02)]) for y in h]])[0]; m = np.stack([np.interp(q[:, 1], h, c[:, k]) for k in (0, 2)], 1); w = 1 + (CFG.get('thick', 1.33) - 1) * (1 - np.clip((q[:, 1] - .82) / .13, 0, 1)); pos[i[:, None], [0, 2]] = m + (q[:, [0, 2]] - m) * w[:, None]; pos[i, 1] += np.where(q[:, 1] > .93, .015, np.where(q[:, 1] < .56, -.012, 0)) if bone == 'Bone.femur' else np.where(q[:, 1] > .50, .012, 0)
            like = d['accessors'][A['POSITION']]; A['POSITION'] = put(pos.astype('<f4'), like, 34962); print('THICK', len(thin), 'corners')
        crown = np.unique(F[n == 'Crown.band']); q = pos[crown]
        if len(crown): c = (q.min(0) + q.max(0)) / 2; pos[crown[:, None], [0, 2]] = c[[0, 2]] + (q[:, [0, 2]] - c[[0, 2]]) * (1.035 - .085 * np.clip((q[:, 2] - .05) / .045, 0, 1))[:, None]; A['POSITION'] = put(pos.astype('<f4'), d['accessors'][A['POSITION']], 34962); print('BAND', len(crown))      # its chords cut into the skull
        is_ = lambda f: cKDTree(np.load(LOD_DIR / f'{f}_{L}.npy')).query(raw[F].mean(1))[0] < 1e-4
        if is_('teeth').any(): F = mouth(p, F, is_('teeth'), is_('dark')); pos = acc(A['POSITION']); n = parts(pos, F)
        k = np.array([x.startswith(names) for x in n]) & ~(np.array([x.startswith('Boot') for x in n]) & (pos[F][:, :, 1].min(1) < .08)); tot += int(k.sum())
        if not k.any(): continue
        u, i = np.unique(F[k], return_inverse=True); new = {}
        for a, q in A.items(): x = acc(q); new[a] = put(np.concatenate([x, -x[u] if a == 'NORMAL' else x[u] - .0007 * acc(A['NORMAL'])[u] if a == 'POSITION' else x[u]]).astype(x.dtype), d['accessors'][q], 34962)
        F = np.concatenate([F, i.reshape(-1, 3)[:, ::-1] + len(pos)]); p['attributes'] = new; p['indices'] = put(F.reshape(-1, 1).astype('<u4'), dict(type='SCALAR'), 34963)
    print('LINING LOD', L, tot)
save()
