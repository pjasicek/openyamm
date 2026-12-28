"""Paint, step 3: the mesh for the bake. work/c/high.npz with fur strands on the pelts, bark and cracks on the club, dents in the metal, folds in the green cloth -> work/t/high.npz (Blender axes, metres, bake group and material per face)."""
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1] / 'claude')); sys.argv = sys.argv[:1]
from geo import P, A, B, SPREAD, Rz, unit, vnormals, fnormals, smooth
import numpy as np
from scipy import ndimage
rng = np.random.default_rng(7); Bl = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1); WD = P / 'work/t'
def sub(v, f, n, curve=0.):
    """each triangle into four; curve > 0 rounds the facets with the corner normals (Phong tessellation)"""
    e = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, i = np.unique(e, axis=0, return_inverse=True); i = i.ravel(); m = len(f); a, b = i[:m] + len(v), i[m:2 * m] + len(v); c = i[2 * m:] + len(v); p = (v[u[:, 0]] + v[u[:, 1]]) / 2
    if curve: q = [p - n[u[:, k]] * ((p - v[u[:, k]]) * n[u[:, k]]).sum(1)[:, None] for k in (0, 1)]; p = p * (1 - curve) + curve * (q[0] + q[1]) / 2
    return np.vstack([v, p]), np.vstack([np.c_[f[:, 0], a, c], np.c_[a, f[:, 1], b], np.c_[c, b, f[:, 2]], np.c_[a, b, c]]), np.vstack([n, unit(n[u[:, 0]] + n[u[:, 1]])]), u
def noise(shape, wrap=(True, False), sig=.7): r = rng.normal(size=shape); r = ndimage.gaussian_filter(r, sig, mode=['wrap' if w else 'nearest' for w in wrap]); return r / r.std()
def at(t, x, y): return ndimage.map_coordinates(t, [np.mod(x, 1) * t.shape[0], np.clip(y, 0, .999) * (t.shape[1] - 1)], order=1, mode='grid-wrap')
_n3 = ndimage.gaussian_filter(rng.normal(size=(48, 48, 48)), 1., mode='wrap'); _n3 /= _n3.std()
def n3(p, mm): return ndimage.map_coordinates(_n3, (p / mm).T % 48, order=1, mode='grid-wrap')
def main():
    d = dict(np.load(P / 'work/c/high.npz')); v, f, part, mat = d['vb'], d['f'], d['parts'].astype(str), d['mat'].astype(str); fp = part[f[:, 0]]; OUT = dict(v=[], f=[], g=[], m=[]); n_ = 0
    def put(v, f, g, m): nonlocal n_; OUT['v'].append(Bl(v / 1000)); OUT['f'].append(f + n_); OUT['g'] += [g] * len(f) if isinstance(g, str) else list(g); OUT['m'] += list(m); n_ += len(v)
    SK = ('Face', 'Nape', 'Barrel', 'Arm', 'Leg', 'Palm', 'Digit', 'Foot', 'Toes'); skin = np.array([p.startswith(SK) for p in fp]); GRP = {'Scale': 'Skirt', 'Skirt': 'Skirt', 'Band stud': 'Cross band', 'Spike base': 'Pad', 'Spike': 'Pad', 'Pad': 'Pad', 'Vest stud': 'Vest', 'Rim stud': 'Helmet', 'Crest stud': 'Crest', 'Plate stud': 'Plate', 'Greave': 'Plate', 'Cuff': 'Plate', 'NailsL': 'Nails', 'NailsR': 'Nails', 'Eyes': 'Eye'}
    def take(k): u, i = np.unique(f[k], return_inverse=True); return v[u], i.reshape(-1, 3), mat[k]
    q = take(skin); put(q[0], q[1], 'Skin', q[2])
    for p in np.unique(fp[~skin]):
        vv, ff, mm = take(fp == p); nn = vnormals(vv, ff); g = GRP.get(p, p)
        if p in ('Shin pelt', 'Bicep pelt'):
            for _ in range(3): vv, ff, nn, _u = sub(vv, ff, nn, .6); mm = np.tile(mm, 4)
            nn = vnormals(vv, ff); s = np.sign(vv[:, 0]); h = np.zeros(len(vv))
            for sd in (-1, 1):
                k = s == sd; side = 'B_L_' if sd > 0 else 'B_R_'; O = B[side + ('Calf' if p[0] == 'S' else 'UpperArm')]; R = np.eye(3) if p[0] == 'S' else Rz(sd * SPREAD); x = (vv[k] - O) @ R; a = np.arctan2(x[:, 0], x[:, 2]) / (2 * np.pi); y = (x[:, 1] + 480) / 560; w = .012 * at(noise((18, 9)), a, y); a = a + w
                lock = at(noise((46, 9)), a, y); hair = at(noise((330, 26)), a + .004 * lock, y); fine = at(noise((620, 40)), a + .006 * lock, y); h[k] = 2.6 * lock + 1.5 * hair + .7 * fine - 1.6 * np.maximum(0, -lock) ** 1.5
            vv = vv + nn * h.clip(-7, 8)[:, None]
        elif p == 'Wrap':
            for _ in range(3): vv, ff, nn, _u = sub(vv, ff, nn, .6); mm = np.tile(mm, 4)
            vv = vv + vnormals(vv, ff) * (1.1 * n3(vv * [1, 2.6, 1], 9) + .8 * n3(vv, 22))[:, None]
        elif p in ('Greave', 'Cuff', 'Helmet', 'Crest', 'Buckle', 'Cross band'):
            for _ in range(2 if p in ('Greave', 'Cuff') else 3): vv, ff, nn, _u = sub(vv, ff, nn, .5); mm = np.tile(mm, 4)
            vv = vv + vnormals(vv, ff) * (.8 * n3(vv, 16) - 1.5 * np.maximum(0, n3(vv + 300, 11) - 1.3) + .25 * n3(vv, 4))[:, None]
        elif p in ('Horn', 'Tusk', 'Belt', 'Vest'):
            for _ in range(2 if p != 'Vest' else 1): vv, ff, nn, _u = sub(vv, ff, nn, .6 if p in ('Horn', 'Tusk') else 0); mm = np.tile(mm, 4)
            am = dict(Horn=.7, Tusk=.3, Belt=.9, Vest=.9)[p]; q = vv * ([1, .35, 1] if p in ('Horn', 'Tusk') else 1); vv = vv + vnormals(vv, ff) * (am * n3(q, 7 if p != 'Horn' else 3.5) + am * .7 * n3(vv, 25))[:, None]
        put(vv, ff, g, mm)
    c = dict(np.load(P / 'work/c/Club.npz')); cv, cf, cn, cm = c['v'][:, [0, 2, 1]] * [1000, 1000, -1000], c['f'], c['n'][:, [0, 2, 1]] * [1, 1, -1], c['mat'].astype(str); key, inv = np.unique(np.c_[cv.round(2)], axis=0, return_inverse=True); inv = inv.ravel()
    for _ in range(4): cv, cf, cn, _u = sub(cv, cf, cn, .55); cm = np.tile(cm, 4)
    oak = np.zeros(len(cv), bool); oak[cf[cm == 'Oak']] = True; iron = np.zeros(len(cv), bool); iron[cf[cm != 'Oak']] = True; oak &= ~iron; a = np.arctan2(cv[:, 0], cv[:, 2]) / (2 * np.pi); y = (cv[:, 1] + 180) / 1210; a = a + .010 * at(noise((14, 20)), a, y)
    ridge = at(noise((34, 26), sig=.8), a, y); crack = at(noise((60, 14), sig=.8), a + .5, y); h = np.where(oak, 2.4 * ridge + 1.0 * at(noise((130, 60)), a, y) - 3.4 * np.maximum(0, crack - 1.1) + 1.5 * n3(cv, 45), .7 * n3(cv, 14) + .3 * n3(cv, 5) - 1.2 * np.maximum(0, n3(cv + 500, 12) - 1.4)); cv = cv + unit(cn) * h.clip(-8, 7)[:, None]; put(cv, cf, 'Club', cm)
    np.savez(WD / 'high.npz', v=np.vstack(OUT['v']), f=np.vstack(OUT['f']), g=np.array(OUT['g']), m=np.array(OUT['m'])); u, k = np.unique(OUT['g'], return_counts=True); print(dict(zip(u.tolist(), k.tolist())))
main()
