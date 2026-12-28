"""Where the second, greyer colour of hands, shins, feet and tail tip lies and where the pale skin of breast, belly and ears: by the rest place, with soft edges. zones(pos, nor, name) -> grey 0..1, pale 0..1"""
import json, math
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
_r = np.random.default_rng(11).normal(size=(64, 64, 64))
def noise(p, mm):
    from scipy import ndimage
    global _N
    if '_N' not in globals(): _N = ndimage.gaussian_filter(_r, 1., mode='wrap'); _N /= _N.std()
    return np.clip(ndimage.map_coordinates(_N, (np.asarray(p, float) / (mm / 1000)).T % 64, order=1, mode='grid-wrap'), -2, 2)
def joints():
    f = P / 'work/frozen/rig.npz'; g = np.load(f if f.exists() else P / 'work/rig.npz'); return dict(zip([str(x) for x in g['names']], g['pos']))
def zones(p, n, name):
    J = joints(); b = np.array([str(x).split('.')[0] for x in name]); x, y, z = p.T; ax = np.abs(x); g, q = np.zeros(len(p)), np.zeros(len(p)); w = noise(p, 12) * .6 + noise(p, 5) * .4
    for s, sx in (('L', 1), ('R', -1)):
        a, h = J[f'B_{s}_Forearm'], J[f'B_{s}_Hand']; u = (h - a) / np.linalg.norm(h - a); t = (p - h) @ u; k = (x * sx > 0) & np.isin(b, ('Arm', 'Hand')); g = np.where(k, ss(-.105, -.02, t + .012 * w), g)
    g = np.where(np.isin(b, ('Leg', 'Foot')), ss(.33, .17, z + .018 * w), g); g = np.where(b == 'TailArrow', 1., g); e = J['B_Tail10']; g = np.where(b == 'TailB', ss(.10, .0, np.linalg.norm(p - e, axis=1) + .006 * w), g)
    front = ss(.1, .55, -n[:, 1]) * (y < -.02); t = b == 'Torso'
    hw = np.interp(z, [1.19, 1.22, 1.29, 1.36, 1.40], [.070, .104, .094, .052, .018]); br = ss(1.12, .22, ax / hw + .12 * w) * ss(1.186, 1.222, z + .010 * w) * ss(1.41, 1.34, z)
    hb = np.interp(z, [.93, .99, 1.08, 1.16], [.030, .062, .088, .070]); wl = noise(p, 24); be = ss(1.30, .45, ax / hb + .20 * w + .16 * wl) * ss(.925, 1.0, z + .012 * wl) * ss(1.196, 1.150, z + .010 * w + .006 * wl); q = np.where(t, np.maximum(br * .94, be * (.26 + .46 * ridges(p))) * front, q)
    q = np.where((b == 'Head') & (ax > .096), ear(p, n)[0], q)
    return g * (1 - q), q
def halo(p, n, name):
    """how far the pale of the breastbone still breaks through on the inner half of the breast muscles, in dimples (only for the grade: the sprite is dotted there)"""
    x, y, z = p.T; b = np.array([str(v).split('.')[0] for v in name]); hw = np.interp(z, [1.19, 1.22, 1.29, 1.36, 1.40], [.050, .078, .070, .040, .015]); r = np.abs(x) / hw
    return (b == 'Torso') * ss(.1, .5, -n[:, 1]) * (y < -.02) * ss(1.185, 1.225, z) * ss(1.40, 1.33, z) * np.clip(.34 * ss(2.2, .7, r) + .06 * noise(p, 2.5) * ss(2.5, 1.2, r), 0, .75)
def belly(p, n, name):
    """1 on the front of the belly below the breast, 0 elsewhere"""
    b = np.array([str(v).split('.')[0] for v in name]); return (b == 'Torso') * ss(1.205, 1.175, p[:, 2]) * ss(.0, .4, -n[:, 1])
def ridges(p):
    """light on the ridges between the belly folds of detail.folds_belly, 0..1"""
    x, _, z = p.T; v = np.zeros(len(p))
    for z0, sl, cu, xw, a in ((1.160, .08, .9, .058, .8), (1.125, .02, .7, .064, 1.), (1.087, .0, .35, .066, 1.), (1.042, -.02, -.15, .060, .85), (.996, -.09, -.5, .044, .6)):
        d = z - (z0 + sl * x + cu * x * x * 4 + .004 * noise(p * [1, .3, .3], 22)); v = np.maximum(v, a * np.exp(-(d / .0145) ** 2) * ss(1.35, .15, np.abs(x + .011 * noise(p, 20)) / xw) * (.8 + .25 * noise(p, 19)).clip(.35, 1.1))
    return v
def ear(p, n):
    """inside of the ear: pale 0..1 only on the inner ridge, and the shade of the bowl (factor on the colour), darkest at the root; the back of the ear is not touched"""
    ax = np.abs(p[:, 0]); z = p[:, 2]; w = noise(p, 8); fr = ss(.05, .45, -n[:, 1] - .25 * np.sign(p[:, 0]) * n[:, 0]) * ss(.096, .102, ax); a, b = ax - .128, z - 1.561; u, v = a * .62 + b * .785, b * .62 - a * .785
    pale = .92 * ss(1.15, .15, np.hypot(u / .030, v / .0085) + .10 * w) * fr
    rim = ss(.0105, .026, _rim(p) + .0012 * w); root = ss(.150, .106, ax + .003 * w); deep = rim * (.40 + .42 * root) * (1 - .85 * pale)
    return pale, (1 - .80 * deep * fr) * (1 + .35 * pale)
def _rim(p):
    """metres to the outline of the ear in the front picture"""
    global _EAR; from scipy import ndimage
    if '_EAR' not in globals():
        r = np.load(P / 'work/frozen/rig.npz'); v, f = r['v'], r['f'][(r['part'][r['f'][:, 0]] == [str(k) for k in r['parts']].index('Skin'))]; t = v[f]; t = t[np.abs(t[:, :, 0]).max(1) > .07]; o = np.zeros((600, 500), bool); w3 = np.random.default_rng(1).dirichlet((1, 1, 1), 1500); i = ((np.einsum('sk,tkc->tsc', w3, t)[..., [2, 0]] - [1.40, -.25]) * 1000).astype(int).reshape(-1, 2); k = (i >= 0).all(1) & (i[:, 0] < 600) & (i[:, 1] < 500); o[tuple(i[k].T)] = True; _EAR = ndimage.distance_transform_edt(ndimage.binary_closing(o, iterations=2))
    return _EAR[np.clip(((p[:, 2] - 1.40) * 1000).astype(int), 0, 599), np.clip(((p[:, 0] + .25) * 1000).astype(int), 0, 499)] / 1000
def quiet(p, n, name):
    """1 where the skin is smooth on the sprite (shoulders, arms, forehead, cheeks, ears), 0 where the fine grain sits (breast, flanks, back, legs, tail). The lines of the face (brow, nose, mouth, eyes) stay at 0.35"""
    J = joints(); b = np.array([str(v).split('.')[0] for v in name]); ax = np.abs(p[:, 0]); z = p[:, 2]; w = noise(p, 14) * .012; q = np.zeros(len(p)); q[np.isin(b, ('Arm', 'Hand'))] = 1; q[b == 'Foot'] = .6
    s = np.abs(J['B_L_UpperArm']); d = np.linalg.norm(np.c_[ax, p[:, 1], z] - [s[0], J['B_L_UpperArm'][1], s[2]], axis=1); q = np.where(b == 'Torso', ss(.195, .075, d + .5 * w), q)
    h = b == 'Head'; line = ss(.075, .055, ax) * ss(1.475, 1.49, z) * ss(1.605, 1.590, z) * ss(.0, -.04, p[:, 1]); q = np.where(h, 1 - .65 * line, q); q = np.where(h, q * ss(1.44, 1.48, z), q); return q
def groove(p, n, name):
    """shade of the centre line between the breast muscles, and wider behind the beard (factor on the colour)"""
    b = np.array([str(v).split('.')[0] for v in name]); x, _, z = p.T; x = x + .0015 * noise(p, 18); f = (b == 'Torso') * ss(.1, .5, -n[:, 1]) * ss(1.195, 1.225, z) * ss(1.43, 1.39, z); return 1 - f * np.maximum(.42 * np.exp(-(x / .0036) ** 2), .26 * ss(1.225, 1.275, z) * np.exp(-(x / .013) ** 2))
