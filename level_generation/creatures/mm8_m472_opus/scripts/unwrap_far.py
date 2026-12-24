"""lod_repair_claude/scripts/unwrap_lods.py (same arguments), but the heads get the texels: 256 px at both levels, face and eyes are laid out larger than their share of the surface, black linings much smaller."""
import sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import unwrap_lods as u
u.main(); doc, binary = u.read_glb(Path(sys.argv[1])); node = next(n for n in doc['nodes'] if n.get('name') == sys.argv[2] and 'mesh' in n); ids = doc['meshes'][node['mesh']]['extras']['openyamm_lods']; N = [str(x) for x in np.load(P / 'work/frozen/rig.npz')['parts']]
def installed(x):
    """positions of the first install (work/belly/base): the plate's belly was moved later, the far atlases keep their layout"""
    b = P / 'work/belly/base/rig.npz'
    if not b.exists(): return x
    from scipy.spatial import cKDTree
    C = lambda v: np.c_[v[:, 0], v[:, 2], -v[:, 1]]; o, n = C(np.load(b)['v']), C(np.load(P / 'work/frozen/rig.npz')['v']); d, i = cKDTree(n).query(x); assert d.max() < 1e-5, d.max(); k = np.linalg.norm(o[i] - n[i], axis=1) > 0; x = x.copy(); x[k] = o[i][k].astype('f4'); print('laid out by the installed places:', int(k.sum()), 'vertices'); return x
for level in (2, 3):
    out = Path(sys.argv[3]) / f'lod{level}.npz'; a = dict(np.load(out)); p = doc['meshes'][ids[level - 1]]['primitives'][1]; x = u.floats(doc, binary, p['attributes']['POSITION']).astype('f4'); f = u.source_faces(doc, binary, p); lab = np.load(P / f'work/lod/label_{level}_1.npy'); part = np.array([N[i % 100].split('.')[0] for i in lab]); y = x[f].reshape(-1, 3).copy(); g = np.arange(len(y)).reshape(-1, 3)
    for k, s, off in ((part == 'Skin', 2.2, 1.), (part == 'Brow', 2.2, 1.), (np.array([N[i % 100] == 'Eye.L' for i in lab]), 4., 2.), (np.array([N[i % 100] == 'Eye.R' for i in lab]), 4., 3.)):
        if k.any(): c = g[k].ravel(); m = y[c].mean(0); y[c] = m + (y[c] - m) * s + [0, 0, off]
    b0 = doc['meshes'][ids[level - 1]]['primitives'][0]; x = installed(u.floats(doc, binary, b0['attributes']['POSITION']).astype('f4')); f = u.source_faces(doc, binary, b0); lab = np.load(P / f'work/lod/label_{level}_0.npy'); z = x[f].reshape(-1, 3).copy(); h = np.arange(len(z)).reshape(-1, 3); c = h[(lab >= 100) | (lab == N.index('SkirtIn'))].ravel(); z[c] = z[c] * .3 + [0, 0, 5]      # black linings: hardly any texels
    a['p0_uv'] = u.unwrap(z, h, int(a['p0_size'])); a['p1_size'] = 256; a['p1_uv'] = u.unwrap(y, g, 256); np.savez(out, **a); print('HEAD lod', level, 'eyes', int((part == 'Eye').sum()), 'triangles')
