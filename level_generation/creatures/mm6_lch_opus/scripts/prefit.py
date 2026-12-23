"""prefit.py <built.glb>: for budget files with "fit" ($LCH_FAR), after the textures are baked and before line.py: the parts of LOD2 and LOD3 are fitted to the real surface (fit.py). After, not before: with the fit
before the bake a cuff on LOD3 read the ember behind it (red triangle). The shadow meshes keep LOD0's vertices (inside the colour mesh). The centres of the tooth and dark faces for line.py and transfer_far.py are written anew."""
import os
from glbio import *
CFG = json.loads(Path(os.environ['LCH_FAR']).read_text()); D = Path(CFG['dir'])
def fitted(pos, F, n, L, p):
    """Budget files with "fit": the corners leave LOD0's vertices so that the coarse part is as large as the real one (fit.py). Mouth and crown band are laid by hand and stay."""
    from fit import fit
    hide = HIDE_.setdefault(0, shell.inner()); out = pos.astype(float).copy(); far = []
    for x in np.unique(n):
        if x.startswith(('Teeth', 'Crown.band', 'Niche', 'Inner', 'Lip', 'Plug', 'Neck', *CFG.get('nofit', []))): continue
        k = n == x; q, i = np.unique(pos[np.unique(F[k])].round(6), axis=0, return_inverse=True); u = np.unique(F[k]); m = np.zeros(len(pos), int); m[u] = i.ravel(); f = m[F[k]]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; f0 = shell.F[(np.array([q.startswith(x[:7]) and q.endswith(x[-2:]) for q in shell.PN]) if x.startswith('Hand.f') else shell.PN == x) & ~hide]
        if len(f) < 4 or not len(f0): continue
        v = fit(q, f, X, f0, limit=.03 if L == 3 else .015); k = next((z for y, z in CFG.get('scale', {}).get(str(L), {}).items() if x.startswith(y)), 1.); v = v if k == 1. else slim(v, k); out[u] = v[i.ravel()]; far.append((float(np.linalg.norm(v - q, axis=1).max()), x))
    A = p['attributes']; A['POSITION'] = put(out.astype('<f4'), d['accessors'][A['POSITION']], 34962); print('FIT LOD', L, 'largest moves mm', [(x, round(m * 1000)) for m, x in sorted(far, reverse=True)[:6]]); return out.astype('<f4')
def slim(v, k):
    """The radius of a rod times k: a prism of 3 or 4 sides with the volume of a round rod has an outline 13 to 28 % wider than the rod."""
    c = v.mean(0); ax = np.linalg.svd(v - c)[2][0]; s = (v - c) @ ax; w = max(.12 * np.ptp(s), 1e-4); mid = np.array([np.average(v, axis=0, weights=np.exp(-((s - t) / w) ** 2 / 2) + 1e-9) for t in s]); r = v - mid; r -= (r @ ax)[:, None] * ax; return v + (k - 1) * r
HIDE_ = {}
def grow(pos, F, n, L):
    """Small parts that must be seen on a far level, larger about their middle: {"grow": {"3": {"Eye": 1.2}}}."""
    for x in np.unique(n):
        k = next((z for y, z in CFG.get('grow', {}).get(str(L), {}).items() if x.startswith(y)), None)
        if k: u = np.unique(F[n == x]); c = (pos[u].min(0) + pos[u].max(0)) / 2; pos[u] = c + (pos[u] - c) * k; print('GROW', L, x, k)
    return pos
if CFG.get('fit'):
    for L in (2, 3):
        for p in M[f'Lich_LOD{L}']['primitives']:
            pos = acc(p['attributes']['POSITION']); F = acc(p['indices']).reshape(-1, 3).astype(int); mark = {}
            for f in ('teeth', 'dark'): q = np.load(D / f'{f}_{L}.npy'); e, i = cKDTree(pos[F].mean(1)).query(q); mark[f] = i[e < 1e-4]
            n = parts(pos, F); new = grow(fitted(pos, F, n, L, p), F, n, L); p['attributes']['POSITION'] = put(new.astype('<f4'), d['accessors'][p['attributes']['POSITION']], 34962); [np.save(D / f'{f}_{L}.npy', new[F[i]].mean(1)) for f, i in mark.items() if len(i)]
    save()
