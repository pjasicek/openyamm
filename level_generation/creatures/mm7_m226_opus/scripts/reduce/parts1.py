"""parts1.py [tris.npz]: triangles per part of LOD0, of LOD1 (work/lod/tris.npz or the given file), LOD2 and LOD3 (work/lod/far*.npz)"""
import sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(P / 'scripts')); import plug
PN = [str(x) for x in np.load(P / 'work/frozen/rig.npz')['parts']]; T = np.load(sys.argv[1] if len(sys.argv) > 1 else P / 'work/lod/tris.npz'); R = {}
for i, w in enumerate(('Body', 'Head')):
    h = plug.body(np.load(P / f'work/geo_{w}.npz'), w); p = np.array(PN)[h['part']].astype(object); p[h['fid'] < 0] = 'Plug'
    for n in p: R.setdefault(n, [0] * (3 + len(T.files)))[0] += 1
    for k, f in enumerate(sorted(T.files)):
        for n in p[T[f][T[f][:, 0] == i, 4]]: R[n][1 + k] += 1
for k, lv in enumerate((2, 3)):
    for s in ('m226', 'm226_head'):
        for n in np.load(P / f'work/lod/far{lv}_{s}.npz')['P']: R.setdefault(str(n), [0] * (3 + len(T.files)))[-2 + k] += 1
print('part', 'LOD0', *sorted(T.files), 'LOD2', 'LOD3')
for n in sorted(R): print('%-16s' % n, *['%5d' % x for x in R[n]])
print('sum', *np.sum(list(R.values()), 0))
