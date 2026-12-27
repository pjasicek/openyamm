"""What every garment step shares: the finely divided body with a rounded chest and a neutral hip (she is always dressed), its joints, arm and leg tubes, the trunk map."""
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
from limb import *
PI = math.pi; TW = 2 * PI; SKN = (.76, .53, .38)
_r = np.load(P / 'work/body_rig.npz'); bn = [str(x) for x in _r['bn']]; J = {n: j for n, j in zip(bn, _r['J'])}; JT = {n: j for n, j in zip(bn, _r['JT'])}
_B = Mesh.load(P / 'work/body.npz').p['Body']; _W = _r['W']; _sel = lambda *k: _W[:, [i for i, n in enumerate(bn) if any(q in n for q in k)]].sum(1)
bv, bf, ba = cc(_B[0], np.asarray(_B[1]), 1, np.c_[_sel('shoulder01', 'upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'), _sel('head', 'neck'), _sel('upperleg', 'lowerleg', 'foot', 'toe')]); bf = np.asarray(bf); BT = tri(bf); _E = edges(bf)
CUP = dict(x=.078, z=1.203, y=-.098, inn=.062, out=.066, up=.105, dn=.066, d=.068)      # one egg each side: middle, height, base plane, widths, heights, depth
def _chest(v):
    v = smooth(v, _E, 400, .5, ss(.056, .040, np.hypot(np.abs(v[:, 0]) - .106, v[:, 2] - 1.226)) * (v[:, 1] < -.06) * (ba[:, 0] < .4)); x, z = np.abs(v[:, 0]), v[:, 2]; c = CUP
    u = ((x - c['x']) / np.where(x < c['x'], c['inn'], c['out'])) ** 2 + ((z - c['z']) / np.where(z > c['z'], c['up'], c['dn'])) ** 2; e = c['y'] + .035 * ss(c['z'] + .03, c['z'] + .11, z) - c['d'] * np.clip(1 - u, 0, 1) ** .62; k = .012; a = v[:, 1]; h = np.clip(.5 + .5 * (a - e) / k, 0, 1); y = a * (1 - h) + e * h - k * h * (1 - h)
    v = v.copy(); fr = (a < -.03) & (ba[:, 0] < .5) & (u < 1); v[:, 1] = np.where(fr, a + (y - a) * ss(.150, .125, x), a); return smooth(v, _E, 14, .5, np.exp(-((v[:, 2] - c['z']) / .06) ** 4) * (v[:, 1] < -.05) * (ba[:, 0] < .3))
def _hip(v):
    c = np.array([0, .0, .825]); r = np.linalg.norm((v - c) / [.070, .12, .055], axis=1); return smooth(v, _E, 60, .5, ss(1., .55, r))
bv = _hip(_chest(bv)); BODY = Tree(bv, BT)
def wrap_(a): return (np.asarray(a) + PI) % TW - PI
ARM, LEG = {}, {}
for k in 'LR':
    s, e, w = (J[b + '.' + k] for b in ('upperarm01', 'lowerarm01', 'wrist')); A = Limb([s + (s - e) * .10, s, (s + e) / 2, e, (e + w) / 2, w, w + (w - e) * .15], (0, -1, 0), BODY, rmax=.065); A.L -= np.linalg.norm(s + (s - e) * .10 - s); A.Le = np.linalg.norm(e - s); A.Lw = A.Le + np.linalg.norm(w - e); ARM[k] = A
    s, e, w = (J[b + '.' + k] for b in ('upperleg01', 'lowerleg01', 'foot')); LEG[k] = Limb([s, s + (e - s) * .3, (s + e) / 2, e, (e + w) / 2, w], (0, -1, 0), BODY, rmax=.115); LEG[k].Lk = np.linalg.norm(e - s)
TR = Trunk(BODY, .80, 1.38)
if __name__ == '__main__':
    deg = [0, 20, 45, 70, 90, 110, 135, 160, 180]; print('trunk radius (mm) by angle', deg)
    for z in np.arange(.84, 1.37, .04): print(round(z, 2), 'yc', round(float(np.interp(z, TR.z, TR.yc)) * 1e3), (TR.R(np.radians(deg), np.full(9, z)) * 1e3).round().astype(int).tolist())
    H = Mesh.load(P / 'work/head.npz').p['Skin']; hv = H[0]; print('head y range by z:')
    for z in np.arange(1.38, 1.67, .02): q = hv[np.abs(hv[:, 2] - z) < .004]; print(round(z, 2), 'y', q[:, 1].min().round(3), q[:, 1].max().round(3), 'x', q[:, 0].max().round(3))
    for k in 'L': print('arm', ARM[k].Le, ARM[k].Lw, (ARM[k].r.mean(1)[::12] * 1e3).round()); print('leg', LEG[k].len, (LEG[k].r.mean(1)[::12] * 1e3).round())
    m = Mesh(); m.add('Body', bv, bf, (.45, .47, .52)); m.save(P / 'work/base_body.npz')
