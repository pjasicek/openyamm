"""Changes of form after panel round 1, laid on the frozen body by a smooth field: vertices move, UVs, triangles and weights stay, the baked maps stay valid. deform(name, v) is used by rig.body(); running the file writes the
frozen body, normals and joints anew from the round-1 state (work/frozen_base): python3 scripts/shape2.py. Values are metres in the bind pose, given for his left side."""
import numpy as np
from skel import *
import trunk_axis as A
bump = lambda t, a, b, c, d: (lambda f: f(t, a, b) * (1 - f(t, c, d)))(lambda t, a, b: (lambda x: x * x * (3 - 2 * x))(np.clip((t - a) / (b - a), 0, 1)))
_z = np.load(P_ / 'work/arm_frame.npz') if (P_ := __import__('pathlib').Path(__file__).resolve().parents[1]) else None; HX = _z['hx']; M_ = LEN['farm']; ZF = u(WR - EL)
KH = KNH if KNH[0] > 0 else -KNH; ZS = u(AN - KN); FW = np.cross(ZS, KH); FW = -FW if FW[1] > 0 else FW                                    # shin: outward, down, forward
#            wide  deep  process longer (m), one line per vertebra from below
NECK = [(1.05, 1.34, .0015), (.99, 1.28, -.0020), (1.03, 1.33, .0005), (.97, 1.26, -.0015), (1.01, 1.32, .0010), (.96, 1.27, -.0010), (1.02, 1.30, .0005)]; LOWB = [(1.02, 1.30, .0010), (.98, 1.24, -.0015), (1.01, 1.29, .0005), (.97, 1.23, -.0010)]
SIDE = [.0034, .0038, .0033, .0039, .0034, .0038, .0033]        # panel round 2: neck bodies wider to each side (m); the side processes keep their reach
def left(name, v):
    k = name.split('.')[0]; v = np.asarray(v, float)
    if k == 'Radius': t = (v - EL) @ ZF / M_; return v + HX * .0040 * bump(t, .08, .42, .55, .90)[:, None]
    if k == 'Ulna': t = (v - EL) @ ZF / M_; return v - HX * .0034 * bump(t, .14, .45, .55, .92)[:, None]
    if k == 'Scapula': return v + np.array([.555, .823, .121]) * (.0023 * np.exp(-(np.linalg.norm(v - [.083, .041, 1.205], axis=1) / .042) ** 2))[:, None]        # the middle of the blade a little further off the ribs, front and back face alike
    if k == 'Fibula':                                        # further behind the shin bone: light between them from the side, one pixel less from the front
        t = np.clip((v - KN) @ ZS / LEN['shin'], 0, 1); from scipy.interpolate import PchipInterpolator as Q; x = [0, .12, .35, .60, .85, 1]; a = Q(x, [-.0020, -.0016, .0006, .0010, .0002, 0])(t); b = Q(x, [-.0040, -.0070, -.0125, -.0140, -.0070, -.0010])(t); return v + KH * a[:, None] + FW * b[:, None]
    if k in ('Neck', 'Lumbar'):
        i = int(name.split('.')[1]); w, d, l = (NECK if k == 'Neck' else LOWB)[i]; z = (A.NEC if k == 'Neck' else A.LUM)[i]; c, t = A.at(z), A.up(z); b = np.cross(t, [1, 0, 0]); b = b * np.sign(b[1]); r, h = (.0170, .0150) if k == 'Neck' else (.0235, .0170); x, y = (v - c)[:, 0], (v - c) @ b
        e = SIDE[i] * bump(np.abs(x), .005, .013, .0195, .027) * np.sign(x) if k == 'Neck' else 0 * x; return v + np.array([1., 0, 0]) * ((w - 1) * np.clip(x, -r, r) + e)[:, None] + b * ((d - 1) * np.clip(y, -h, h) + l * np.clip((y - h) / .012, 0, 1))[:, None]
    return v
MIRROR = np.array([-1, 1, 1.])
OFF = bool(__import__('os').environ.get('NOSHAPE'))        # the form of round 1, for comparisons
_f = P_ / 'scripts/finger_push.npz'; PUSH = dict(np.load(_f)) if _f.exists() else {}
def push(name, v):
    """right hand: finger vertices that lay in the hilt, out to its surface (exact.py push); by nearest vertex"""
    if name not in PUSH: return v
    from scipy.spatial import cKDTree; a, d = PUSH[name]; e, k = cKDTree(a).query(v); return v + np.where(e[:, None] < 2e-4, d[k], 0)
def deform(name, v): return np.asarray(v, float) if OFF else push(name, left(name[:-2] + '.L', np.asarray(v) * MIRROR) * MIRROR if name.endswith('.R') else left(name, v))
def normals(name, v, n, e=2e-5):
    t1 = np.cross(n, np.where(np.abs(n[:, :1]) < .8, [[1., 0, 0]], [[0, 1., 0]])); t1 /= np.linalg.norm(t1, axis=1, keepdims=True); t2 = np.cross(n, t1); d = lambda t: (deform(name, v + t * e) - deform(name, v - t * e)) / (2 * e); m = np.cross(d(t1), d(t2)); return m / np.linalg.norm(m, axis=1, keepdims=True)
if __name__ == '__main__':
    import rig; P = rig.P; S, F = P / 'work/frozen_base', P / 'work/frozen'
    q = dict(np.load(S / 'body.npz')); v = q['v'].copy(); N = [str(x) for x in q['parts']]; v1 = v.copy()
    for i, n in enumerate(N): k = q['part'] == i; v[k] = deform(n, v[k])
    moved = sorted({n.split('.')[0] for i, n in enumerate(N) if np.abs(v - v1)[q['part'] == i].max() > 1e-6}); assert [str(x) for x in q['names']] == rig.J; ch = np.linalg.norm(rig.JX - q['jx'], axis=1); assert np.all(ch[[i for i, n in enumerate(rig.J) if n != 'Sword']] < 1e-9); q['v'], q['jx'] = v.astype(q['v'].dtype), rig.JX; np.savez(F / 'body.npz', **q); print('moved', moved, 'at most', round(np.linalg.norm(v - v1, axis=1).max() * 1000, 1), 'mm; cutlass joint', (rig.JX - np.load(S / 'body.npz')['jx'])[rig.JI['Sword']].round(4))
    for s in ('Body', 'Head'):
        g = dict(np.load(S / f'geo_{s}.npz')); f = g['f']; same = np.array_equal(g['v'].shape, v1.shape) and np.allclose(g['v'], v1, atol=1e-6); assert same, 'geo and body differ in their vertices'; n = g['n'].reshape(-1, 3).copy(); fi = f.ravel(); pt = q['part'][fi]
        for i in np.unique(pt):
            if N[i].split('.')[0] in moved: k = pt == i; n[k] = normals(N[i], v1[fi[k]], n[k])
        g['n'] = n.reshape(g['n'].shape).astype(g['n'].dtype); g['v'] = v.astype(g['v'].dtype); np.savez(F / f'geo_{s}.npz', **g); print(s, len(f), 'triangles, UVs as they were')
