"""runs.py <rig> <bill> <clips> : at given heights the runs of sprite and model (left edge, width in cm) in the front, right side and back view, with the colour class of the sprite"""
import overlay as O
from kit import *
from PIL import Image
v, f, col, k0 = O.V, O.f, O.col, None; tag = np.concatenate([O.body.tag, O.bill.tag]); CL = {'Skin': 'g', 'Hose': 'b', 'BootL': 'o', 'BootR': 'o', 'SoleL': 'o', 'SoleR': 'o', 'Doublet': 'r', 'Skirt': 'r', 'CuffL': 'o', 'CuffR': 'o', 'FleeceL': 'f', 'FleeceR': 'f', 'Hem': 'f', 'Belt': 'y', 'Hem': 'f'}
def cls(x):
    r, g, b = x[:3].astype(int)
    if r + g + b < 95: return 'k'
    if g > r + 8 and g > b + 20: return 'g'
    if b > r + 5: return 'b'
    if r > g + 38 and abs(g - b) < 25: return 'r'
    if r > b + 60 and g > b + 40 and r - g < 60: return 'y'
    if r > b + 18: return 'o'
    return 'f'
def runs(row, k, x0):
    out = []; i = 0
    while i < len(row):
        j = i
        while j < len(row) and row[j] == row[i]: j += 1
        if row[i] != ' ' and (j - i) * k > .012: out.append(f'{row[i]}{(i * k - x0) * 100:.0f}:{(j - i) * k * 100:.1f}')
        i = j
    return ' '.join(out)
for n, az in (('7m452sa0', 0), ('7m452sa2', -90), ('7m452sa4', 180)):
    x, m = O.sprite(n); green = (x[..., 1].astype(int) > x[..., 0] + 8) & (x[..., 1].astype(int) > x[..., 2] + 25) & m; top = np.nonzero(green.sum(1) > 4)[0][0]; h = len(x); k = O.crown / (h - top); foot = np.nonzero(m[int(h * .97):].any(0))[0]; xs = (foot.min() + foot.max() + 1) / 2 * k
    r = fast.view_axes(az, 0); ax, d = r[0], r[1]; dirn = np.array([np.sin(np.radians(az)), -np.cos(np.radians(az)), 0]); s = v @ ax; dep = v @ dirn; fv = O.body.f[np.isin(O.body.tag, ['SoleL', 'SoleR', 'Sole'])].ravel(); cx = (s[fv].min() + s[fv].max()) / 2; print(n)
    for z in (1.60, 1.55, 1.50, 1.44, 1.38, 1.32, 1.26, 1.20, 1.14, 1.08, 1.04, .985, .93, .88, .80, .74, .68, .62, .56, .50, .44, .38, .32, .26, .20, .14, .10, .05):
        y = int(h - z / k); sr = ''.join(cls(p) if q else ' ' for p, q in zip(x[y], m[y])); T = v[f]; hit = (T[..., 2].min(1) < z) & (T[..., 2].max(1) > z); g = .003; W_ = np.full(700, -9.); C_ = np.full(700, ' ')
        for t, c in zip(T[hit], tag[hit]):
            q = []
            for a in range(3):
                p0, p1 = t[a], t[(a + 1) % 3]
                if (p0[2] - z) * (p1[2] - z) < 0: u = (z - p0[2]) / (p1[2] - p0[2]); q.append(p0 + u * (p1 - p0))
            if len(q) < 2: continue
            a_, b_ = sorted([(p @ ax, p @ dirn) for p in q[:2]]); i0, i1 = int((a_[0] - cx) / g) + 350, int((b_[0] - cx) / g) + 350
            for i in range(max(i0, 0), min(i1, 699) + 1): D = a_[1] + (b_[1] - a_[1]) * ((i - i0) / max(i1 - i0, 1)); (D > W_[i]) and (W_.__setitem__(i, D), C_.__setitem__(i, CL.get(c, 'w')))
        print(f'{z:.2f} S', runs(sr, k, xs), '\n     M', runs(''.join(C_), g, 350 * g))
