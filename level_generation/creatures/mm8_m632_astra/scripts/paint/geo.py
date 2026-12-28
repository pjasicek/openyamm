"""The frozen UVs as the paint steps read them. geo.py freeze: work/uv2/trial_<set>.npz -> geo_<set>.npz with the mesh of that moment, and FROZEN with its sums (points, triangles, normals; weights and clips may still change).
geo.py refreeze: accepts moved points (same triangles, same names, UVs stay), prints which pieces moved and by how much, writes FROZEN anew. geo_<set>.npz keeps the points as they were painted: projection, bakes and compose read those, pack0.py takes the points from the export.
load(set) -> dict (v metres, front -y; f; n, uv per corner, uv in glTF sense; part, mat, src); raster(set, N) -> pos, nor, face per texel (row 0 on top)."""
import hashlib, json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[2]; U = P / 'work/uv2'; SETS = ('Head', 'Body', 'Bow'); SIZE = dict(Head=1024, Body=2048, Bow=1024)
def load(which): d = dict(np.load(U / f'geo_{which}.npz')); d['v'] = d['v'].astype(float); d['n'] = d['n'].astype(float); return d
def sums(): import mesh as Q; return {k: hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest() for k, x in (('v', Q.v.round(8)), ('f', Q.f.astype('i4')), ('name', Q.name.astype('U12')))}
def check():
    a, b = json.loads((U / 'FROZEN').read_text()), sums(); assert a == b, 'the mesh changed after the freeze: ' + ', '.join(k for k in a if a[k] != b[k])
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
if __name__ == '__main__' and 'freeze' in sys.argv:
    import mesh as Q; assert not (U / 'FROZEN').exists(), 'already frozen'; m = Q.pose('Standing', 0); stand = np.vstack([Q.skin_pose(m) * Q.M, Q.bow * Q.M]); seen = []
    for w in SETS:
        t = np.load(U / f'trial_{w}.npz'); s = t['src']; assert (np.sort(s) == np.flatnonzero(Q.SET == w)).all(); seen.append(s); q = np.load(U / f'in_{w}.npz'); assert np.abs(q['v'][q['f']] - Q.v[Q.f[s]]).max() < 1e-6, w + ': the trial belongs to another mesh'
        np.savez(U / f'geo_{w}.npz', v=Q.v, stand=stand, f=Q.f[s].astype('i4'), n=Q.n[Q.f[s]], uv=(t['uv'] * [1, -1] + [0, 1]).astype('f8'), src=s, part=Q.name[s].astype('U12'), mat=Q.mat[s].astype('U8'))
    assert sum(map(len, seen)) == len(Q.f); (U / 'FROZEN').write_text(json.dumps(sums(), indent=1)); print('FROZEN', len(Q.f), 'triangles')

if __name__ == '__main__' and 'refreeze' in sys.argv:
    import mesh as Q; a, b = json.loads((U / 'FROZEN').read_text()), sums(); assert a['f'] == b['f'] and a['name'] == b['name'], 'triangles or names changed'; d = np.linalg.norm(Q.v - load('Body')['v'], axis=1) * 1000; n = np.r_[Q.N, Q.bn].astype(str)
    print('moved since the painting:', {k: f'{(d[n == k] > 1e-3).sum()} points, at most {d[n == k].max():.1f} mm' for k in np.unique(n) if d[n == k].max() > 1e-3}); (U / 'FROZEN').write_text(json.dumps(b, indent=1)); print('FROZEN again')
