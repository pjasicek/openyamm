"""The frozen UVs as the texture steps read them: geo.py freezes (work/uv_trial -> work/uv, once) and adds normals, parts, materials. load(set) -> dict; raster(set, N) -> per texel pos, nor, face (cached). Row 0 is the top of the picture.
The mesh (v, f, cn of work/rig.npz) must stay what it was at the freeze: check() compares the sums in work/uv/FROZEN. Weights and clips may change."""
import hashlib, json, shutil, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; U = P / 'work/uv'
def sums(g): return {k: hashlib.sha256(np.ascontiguousarray(g[k]).tobytes()).hexdigest() for k in ('v', 'f', 'cn', 'part', 'mat')}
def check():
    a, b = json.loads((U / 'FROZEN').read_text()), sums(np.load(P / 'work/rig.npz')); assert a == b, 'the mesh changed after the freeze: ' + ', '.join(k for k in a if a[k] != b[k])
def load(which):
    g = np.load(U / f'geo_{which}.npz'); r = np.load(P / 'work/rig.npz'); t = g['tri']; PN = np.array([str(x) for x in r['parts']]); MN = np.array([str(x) for x in r['mats']])
    return dict(v=r['v'].astype(float), f=r['f'][t], n=r['cn'][t].astype(float), uv=g['uv'] * [1, -1] + [0, 1], tri=t, part=PN[r['part'][r['f'][t][:, 0]]], mat=MN[r['mat'][t]])      # uv: glTF, v down
def tri_raster(p, H, W, grow=.02):
    for i, t in enumerate(p):
        lo = np.maximum(np.floor(t.min(0) - 1).astype(int), 0); hi = np.minimum(np.ceil(t.max(0) + 1).astype(int), [W, H]); d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if (hi <= lo).any() or abs(d) < 1e-9: continue
        y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5; u = ((x - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (y - t[0, 1])) / d; v = ((t[1, 0] - t[0, 0]) * (y - t[0, 1]) - (x - t[0, 0]) * (t[1, 1] - t[0, 1])) / d; m = (u > -grow) & (v > -grow) & (u + v < 1 + grow)
        if m.any(): r, c = np.nonzero(m); yield i, r + lo[1], c + lo[0], np.c_[1 - u[m] - v[m], u[m], v[m]]
def raster(which, N):
    out = U / f'raster_{which}_{N}.npz'
    if out.exists() and out.stat().st_mtime > (U / f'geo_{which}.npz').stat().st_mtime: return dict(np.load(out))
    g = load(which); pos, nor, face = np.zeros((N, N, 3), 'f4'), np.zeros((N, N, 3), 'f4'), np.full((N, N), -1, 'i4')
    for i, r, c, b in tri_raster(g['uv'] * N, N, N): pos[r, c] = b @ g['v'][g['f'][i]]; nor[r, c] = b @ g['n'][i]; face[r, c] = i
    nor /= np.maximum(np.linalg.norm(nor, axis=2, keepdims=True), 1e-9); d = dict(pos=pos, nor=nor, face=face); np.savez(out, **d); return d
if __name__ == '__main__':
    assert not (U / 'FROZEN').exists(), 'already frozen'; U.mkdir(parents=True, exist_ok=True); r = np.load(P / 'work/rig.npz'); n = 0
    for w in ('Head', 'Body'):
        g = np.load(P / f'work/uv_trial/geo_{w}.npz'); assert np.abs(g['v'] - r['v']).max() < 1e-6 and (r['f'][g['tri']] == g['f']).all(), 'the trial belongs to another mesh'; n += len(g['f'])
        for f in (f'geo_{w}.npz', f'uv_{w}.json'): shutil.copy2(P / 'work/uv_trial' / f, U / f)
    assert n == len(r['f']); (U / 'FROZEN').write_text(json.dumps(sums(r), indent=1)); print('FROZEN', n, 'triangles')
