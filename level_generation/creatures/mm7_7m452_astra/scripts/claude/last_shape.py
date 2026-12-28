"""last_shape.py [freeze]: the last round of shape corrections on the finished game mesh, always from work/before_last (the state after the bracer spikes), same triangles, same UVs. Low and dense mesh go through the
same functions, so the bake stays valid in kind. Arms: widths from the front after the walk sprite (rounder forearm, fuller wrist, slimmer upper arm), side depth kept. Bracers: fitted to the new forearm, same share of
the forearm's turn as the skin below; the skin below lies 8 mm deeper. B_*_ForearmHinge carries half of the turn (halfturn in this file sets it in the clips). Elbow: longer bend. Trousers: thinner root of the thigh in front,
where only cloth covers it. Tunic: the paired blocks, the midline and the crease of the chest in the shape taken back. freeze: also writes work/tex/frozen (rig, high, geo_* with new corner normals)."""
import sys
from solve import *
from kit import Rig, clips
from scipy.interpolate import PchipInterpolator as PC
from scipy.ndimage import map_coordinates
SRC = P / 'work/before_last/claude'; W1 = P / 'work/claude'; Z_ = P / 'work/tex/frozen'; PX = 4 / 9.17e-3; tri = lambda f: f if f.shape[1] == 3 else (lambda t: t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])])(f[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3))
RIM0, RIM1 = .086, .203                                                        # upper and lower rim of the bracer along the forearm
def part(t0): return np.clip((t0 - .012) / (RIM0 - .012), 0, 1) * .5 + np.clip((t0 - RIM0) / (RIM1 - .006 - RIM0), 0, 1) * .5      # share of the forearm's turn: 0 below the elbow, half at the upper rim, all at the wrist
class Arm:
    """place along the bent axis shoulder - elbow - wrist - hand and the two rest directions that the walk shows from the front and from the side"""
    def __init__(s, B, k):
        s.S, s.E, s.H = (B[IX[f'B_{k}_{x}']] for x in ('UpperArm', 'Forearm', 'Hand')); s.La, s.Lb = np.linalg.norm(s.E - s.S), np.linalg.norm(s.H - s.E); u, w = un(s.E - s.S), un(s.H - s.E); q = np.vstack([s.S - u * .08, s.S, s.E, s.H, s.H + w * .12]); t = A([-.08, 0, s.La, s.La + s.Lb, s.La + s.Lb + .12]); s.t = np.linspace(-.08, t[-1], 400); c = np.stack([np.interp(s.t, t, q[:, i]) for i in range(3)], 1); s.c = gf(c, 6, axis=0, mode='nearest'); s.d = un(np.gradient(s.c, axis=0)); f = A([.90 if k == 'L' else -.90, 0, 0]) * 0 + A([.92, -.26 if k == 'L' else .26, .30 if k == 'L' else -.30]); s.f = un(f - s.d * (s.d @ f)[:, None]); s.g = np.cross(s.d, s.f)
    def loc(s, v):
        from scipy.spatial import cKDTree
        i = cKDTree(s.c).query(v)[1]; x = s.t[i] + ((v - s.c[i]) * s.d[i]).sum(1); i = np.interp(x, s.t, np.arange(400)); I = lambda a: np.stack([np.interp(i, np.arange(400), a[:, j]) for j in range(3)], 1); c, f, g = I(s.c), un(I(s.f)), un(I(s.g)); d = v - c; return x, (d * f).sum(1), (d * g).sum(1), c, f, g
# widths wanted, display pixels (4 per native pixel): along the arm in mm from the shoulder (elbow 272, wrist 494), front, side
WANT = A([[40, 0, 0], [80, 54, 0], [120, 54, 0], [160, 53, 0], [200, 52, 0], [240, 51, 52], [272, 51, 53], [300, 51, 52], [330, 50.5, 50.5], [358, 49, 49], [380, 46, 46], [410, 41, 41], [440, 36, 36], [470, 31, 31.5], [494, 31, 31.5], [512, 31, 32], [540, 0, 0]], float)
CUFF = A([[345, 53, 53], [358, 53, 53], [400, 48.5, 48.5], [440, 44.5, 44.5], [475, 42.5, 42.5], [490, 43, 43]], float)
def slices(x, a, b, xs, h=.007): return A([[(lambda k: (a[k].min(), a[k].max(), b[k].min(), b[k].max()) if k.sum() > 3 else (np.nan,) * 4)(np.abs(x - c) < h)][0] for c in xs])
def arm_fn(B, k, hs, hc):
    """scales per place along the arm from the dense skin and bracer; returns functions for skin and bracer points"""
    m = Arm(B, k); xs = np.arange(.03, .545, .005); x, a, b, *_ = m.loc(hs); Q = slices(x, a, b, xs); xc = np.arange(RIM0 + m.La - .002, RIM1 + m.La + .003, .005); y, ac, bc, *_ = m.loc(hc); QC = slices(y, ac, bc, xc, .005)
    def fit(xs, Q, T):
        t = T[:, 0] / 1e3; out = []
        for j in (0, 1):
            wd = Q[:, 2 * j + 1] - Q[:, 2 * j]; mid = (Q[:, 2 * j + 1] + Q[:, 2 * j]) / 2; ok = T[:, 1 + j] > 0; want = np.interp(xs, t[ok], T[ok, 1 + j]) / PX; s = want / wd; lo, hi = t[ok][0], t[ok][-1]; e0 = t[max(np.flatnonzero(ok)[0] - 1, 0)]; e1 = t[min(np.flatnonzero(ok)[-1] + 1, len(t) - 1)]; w = (S(e0, lo, xs) if e0 < lo else np.ones(len(xs))) * (S(e1, hi, xs) if e1 > hi else np.ones(len(xs))); s = 1 + (s - 1) * w; good = np.isfinite(s); s = np.interp(xs, xs[good], s[good]); mid = np.interp(xs, xs[good], mid[good]); out.append((gf(s, 2, mode='nearest'), gf(mid, 2, mode='nearest')))
        return out
    F = fit(xs, Q, WANT); FC = fit(xc, QC, CUFF)
    def move(v, xs, F): x, a, b, c, f, g = m.loc(v); n = []; [n.append(np.interp(x, xs, md) + (q - np.interp(x, xs, md)) * np.interp(x, xs, s)) for q, (s, md) in zip((a, b), F)]; return x, n[0], n[1], c, f, g
    ych, ah, bh, *_ = move(hc, xc, FC); an = np.arctan2(bh, ah); r = np.hypot(ah, bh); NA, NX = 48, 14; tab = np.zeros((NX, NA)); ix = np.clip((ych - RIM0 - m.La) / (RIM1 - RIM0) * (NX - 1), 0, NX - 1).round().astype(int); np.maximum.at(tab, (ix, ((an / (2 * np.pi)) % 1 * NA).astype(int) % NA), r); tab = np.where(tab == 0, np.nan, tab); from scipy.ndimage import generic_filter; tab = generic_filter(tab, np.nanmean, size=(1, 5), mode='wrap')
    def skin(v, w):
        x, a, b, c, f, g = move(v, xs, F); r = np.hypot(a, b); an = np.arctan2(b, a); y = (x - RIM0 - m.La) / (RIM1 - RIM0); R = map_coordinates(np.pad(tab, ((0, 0), (0, 1)), mode='wrap'), [np.clip(y, 0, 1) * (NX - 1), ((an / (2 * np.pi)) % 1) * NA - .5], order=1, mode='nearest'); deep = .0055 + .0045 * S(-.02, .10, y) ; inn = S(-.02, .06, y) * S(1.03, .93, y); lim = R - deep; k = np.where(r > lim, lim / np.maximum(r, 1e-6), 1); k = 1 + (k - 1) * inn; fx = S(-.1, .8, (f * a[:, None] + g * b[:, None])[:, 1] / -np.maximum(r, 1e-6)); k = k * (1 - .17 * fx * np.exp(-((x - m.La) / .034) ** 2)); p = c + f * (a * k)[:, None] + g * (b * k)[:, None]; on = (x > .03) & (x < .55); return np.where(on[:, None], v + (p - v) * w[:, None], v), x - m.La, k
    def cuff(v): x, a, b, c, f, g = move(v, xc, FC); return c + f * a[:, None] + g * b[:, None], x - m.La
    return skin, cuff
def tunic_fn(hv):
    """less of the paired blocks: the form between 12 and 45 mm in size goes back by KEEP; r(angle, height) round the trunk's axis from the dense doublet"""
    yc = -.004; na, nz = 360, 160; z0, z1 = .93, 1.37; a = np.arctan2(hv[:, 0], -(hv[:, 1] - yc)); r = np.hypot(hv[:, 0], hv[:, 1] - yc); i = (np.degrees(a) % 360).astype(int) % na; j = np.clip((hv[:, 2] - z0) / (z1 - z0) * nz, 0, nz - 1).astype(int); T = np.zeros((nz, na)); C = np.zeros((nz, na)); np.add.at(T, (j, i), r); np.add.at(C, (j, i), 1); from scipy.ndimage import gaussian_filter as G2
    bl = lambda s: G2(T, s, mode=('nearest', 'wrap')) / np.maximum(G2(C, s, mode=('nearest', 'wrap')), 1e-9); mm = (z1 - z0) / nz; fine = bl((.007 / mm, 3)); wide = bl((.050 / mm, 19)); D = fine - wide
    def go(v):
        a = np.arctan2(v[:, 0], -(v[:, 1] - yc)); r = np.hypot(v[:, 0], v[:, 1] - yc); q = map_coordinates(np.pad(D, ((0, 0), (0, 1)), mode='wrap'), [(v[:, 2] - z0) / mm - .5, (np.degrees(a) % 360) - .5], order=1, mode='nearest'); ad = np.abs(np.degrees(a)); belly = S(1.185, 1.15, v[:, 2]); keep = .95 * belly + .72 * (1 - belly); w = S(92, 66, ad) * S(1.335, 1.25, v[:, 2]) * S(.985, 1.02, v[:, 2]) * keep; d = -q * w; o = v.copy(); o[:, 0] += np.sin(a) * d; o[:, 1] -= np.cos(a) * d; return o, d
    return go
def hose_fn(v, B):
    """root of the thigh in front, always under the tunic: up to 26 mm flatter"""
    o = v.copy()
    for k in (1, -1): f = S(-.015, -.075, v[:, 1]) * S(.795, .860, v[:, 2]) * S(1.0, .975, v[:, 2]) * (v[:, 0] * k > 0); o[:, 1] += .026 * f
    return o
def halfturn(r, p):
    """B_*_ForearmHinge = forearm with half of the turn that B_*_ForearmTwist has about the bone; the angle runs on over 180 degrees"""
    r, p = r.copy(), p.copy(); B = skel.rest()
    for k in 'LR':
        f, t, h = (IX[f'B_{k}_{x}'] for x in ('Forearm', 'ForearmTwist', 'ForearmHinge')); u = un(B[IX[f'B_{k}_Hand']] - B[f]); q = Ro.from_matrix(np.swapaxes(r[:, f], 1, 2) @ r[:, t]).as_quat(); an = np.unwrap(2 * np.arctan2(q[:, :3] @ u, q[:, 3])); an -= 2 * np.pi * np.round(an[0] / (2 * np.pi)); r[:, h] = r[:, f] @ Ro.from_rotvec(np.outer(an / 2, u)).as_matrix(); p[:, h] = p[:, f]
    return r, p
def build():
    g = dict(np.load(SRC / 'rig.npz')); h = dict(np.load(SRC / 'high.npz')); B = g['pos'].astype(float); tag = np.array([str(x) for x in g['mats']])[g['mat']]; v = g['v'].astype(float).copy(); w = g['w'].astype(float).copy(); vt = np.empty(len(v), object); vt[g['f'].ravel()] = np.repeat(tag, 3); hv = {n: h[n + '|v'].astype(float) for n in ('Skin', 'CuffL', 'CuffR', 'StudL', 'StudR', 'Doublet', 'Hose')}
    for k in 'LR':
        J = [IX[n] for n in skel.NAMES if n.startswith(f'B_{k}_') and any(q in n for q in ('UpperArm', 'Forearm', 'Hand', 'Finger'))]; sg = 1 if k == 'L' else -1; hw = h['Skin|w'][:, J].sum(1); hm = hw > .5; skin, cuff = arm_fn(B, k, hv['Skin'][hm], hv['Cuff' + k]); ease = lambda x: S(.25, .75, x)
        sel = np.flatnonzero((vt == 'Skin') & (w[:, J].sum(1) > .2)); lw = w[sel][:, J].sum(1); v[sel], x, inn = skin(v[sel], ease(lw)); s2 = np.flatnonzero(hw > .2); hv['Skin'][s2] = skin(hv['Skin'][s2], ease(hw[s2]))[0]
        # weights along the arm
        up, fo, tw, hi, ha = (IX[f'B_{k}_{q}'] for q in ('UpperArm', 'Forearm', 'ForearmTwist', 'ForearmHinge', 'Hand'))
        n1, n2 = un(B[fo] - B[up]), un(B[ha] - B[fo]); m = un(n1 + n2); xb = (v[sel] - B[fo]) @ m; tot = w[sel][:, [up, fo, tw, hi]].sum(1); near = (x > -.10) & (tot > .02); fl = S(-.2, .7, un((v[sel] - B[fo]) - xb[:, None] * m) @ A([0., -1, 0])); sf = S(-.062 - .030 * fl, .050 + .030 * fl, xb); s_ = np.where(x > -.09, sf, 0); old = w[sel]; T = part(x); new = old.copy(); lowarm = tot; new[:, up] = np.where(near, lowarm * (1 - s_), old[:, up]); f_ = lowarm * s_; new[:, fo] = np.where(near, f_ * np.maximum(0, 1 - 2 * T), old[:, fo]); new[:, hi] = np.where(near, f_ * (1 - np.abs(2 * T - 1)), 0); new[:, tw] = np.where(near, f_ * np.maximum(0, 2 * T - 1), old[:, tw]); w[sel] = new
        for n in ('Cuff', 'Stud'):
            q = np.flatnonzero(vt == n + k)
            if n == 'Cuff': v[q], xx = cuff(v[q]); hv[n + k] = cuff(hv[n + k])[0]
            else:                                                             # a spike moves as a whole: its foot follows the leather
                for d_, step in ((v, 7), (hv[n + k], 97)):
                    idx = q if d_ is v else np.arange(len(d_))
                    for i in idx.reshape(-1, step): c = d_[i].mean(0); e = cuff(c[None])[0][0]; d_[i] += e - c
                xx = np.concatenate([np.full(7, Arm(B, k).loc(v[i].mean(0)[None])[0][0] - np.linalg.norm(B[fo] - B[up])) for i in q.reshape(-1, 7)])
            T = part(np.clip(xx, RIM0, .3)); w[q] = 0; w[q, fo] = np.maximum(0, 1 - 2 * T); w[q, hi] = 1 - np.abs(2 * T - 1); w[q, tw] = np.maximum(0, 2 * T - 1)
    import os
    from scipy.spatial import cKDTree
    al = float(os.environ.get('FUR', '.6')); rg = float(os.environ.get('FURR', '.05'))
    sf = g['f'][tag == 'Skin']; E = np.unique(np.sort(np.vstack([sf[:, [0, 1]], sf[:, [1, 2]], sf[:, [2, 0]]]), 1), axis=0); E = np.vstack([E, E[:, ::-1]]); deg = np.bincount(E[:, 0], minlength=len(v)); ax = np.abs(v[:, 0]); zone = S(.115, .15, ax) * S(.29, .25, ax) * S(1.12, 1.18, v[:, 2]) * S(1.45, 1.40, v[:, 2]) * S(.05, .0, v[:, 1]) * (vt == 'Skin')
    for _ in range(int(os.environ.get('SM', '4'))): m = np.stack([np.bincount(E[:, 0], w[E[:, 1], j], len(v)) if w[:, j].any() else np.zeros(len(v)) for j in range(w.shape[1])], 1) / np.maximum(deg, 1)[:, None]; w = w + (m - w) * (.7 * zone)[:, None]
    for k in 'LR':                                                            # the fur beside the deltoid goes with the shoulder when the arm reaches forward
        ua = IX[f'B_{k}_UpperArm']; sk = np.flatnonzero((vt == 'Skin') & (w[:, ua] > .45) & (v[:, 2] > 1.16)); q = np.flatnonzero(vt == 'Fleece' + k); d, i = cKDTree(v[sk]).query(v[q], k=6); ws = 1 / np.maximum(d, .004) ** 2; ws /= ws.sum(1, keepdims=True); W_ = (w[sk[i]] * ws[..., None]).sum(1); a = al * S(rg, .008, d[:, 0]) * S(.045, -.02, v[q, 1]); w[q] = w[q] * (1 - a[:, None]) + W_ * a[:, None]
    go = tunic_fn(hv['Doublet']); q = vt == 'Doublet'; v[q], d = go(v[q]); hv['Doublet'], d2 = go(hv['Doublet']); print('tunic moved mm', (d.min() * 1e3).round(1), (d.max() * 1e3).round(1))
    q = np.flatnonzero((vt == 'Skin') & (np.abs(v[:, 0]) < .20) & (v[:, 2] < 1.35)); o, d = go(v[q]); v[q] = np.where((d < 0)[:, None], o, v[q])      # skin under the tunic goes back with it
    q = vt == 'Hose'; v[q] = hose_fn(v[q], B); hv['Hose'] = hose_fn(hv['Hose'], B)
    q = np.flatnonzero(vt == 'Hose'); low_ = float(os.environ.get('HIP', '.60'))      # the crease of the hip: front of the trousers bends over a longer way, so a raised thigh lies lower under the tunic
    for k in 'LR': t_, pv = IX[f'B_{k}_Thigh'], IX['B_Pelvis']; fr_ = S(.01, -.05, v[q, 1]); lim = S(.97, low_, v[q, 2]); d = np.maximum(0, w[q, t_] - lim) * fr_; w[q, t_] -= d; w[q, pv] += d
    k4 = np.argsort(-w, 1)[:, :4]; o = np.zeros_like(w); np.put_along_axis(o, k4, np.take_along_axis(w, k4, 1), 1); o /= o.sum(1, keepdims=True); g['v'], g['w'] = v, o
    if (P / 'work/claude/tuck.npz').exists() and 'notuck' not in sys.argv: t = np.load(P / 'work/claude/tuck.npz')['d']; g['v'] = g['v'] + t
    for n, q in hv.items(): h[n + '|v'] = q
    return g, h, vt
def corner(v, f, tag, fid):
    """corner normals as in tex/uv.py"""
    cr = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); fn = un(cr); at = [[] for _ in range(len(v))]; hard = np.isin(tag, ('Buckle', 'Belt', 'SoleL', 'SoleR', 'StudL', 'StudR', 'CuffL', 'CuffR', 'Ring', 'Blade', 'Iron')); [at[x].append(i) for i in range(len(f)) for x in f[i]]; n = np.empty((len(f), 3, 3))
    for i in range(len(f)):
        for c in range(3): q = A(at[f[i, c]]); q = q[(fn[q] @ fn[i] > (.64 if hard[i] else -.4)) & (tag[q] == tag[i])]; s = cr[q].sum(0) if len(q) else cr[i]; l = np.linalg.norm(s); n[i, c] = s / l if l > 1e-14 else fn[i]
    return n
if __name__ == '__main__':
    g, h, vt = build(); np.savez(W1 / 'rig.npz', **g); np.savez(W1 / 'high.npz', **h); print('largest move mm', (np.linalg.norm(g['v'] - np.load(SRC / 'rig.npz')['v'], axis=1).max() * 1e3).round(1))
    if 'freeze' in sys.argv:
        np.savez(Z_ / 'rig.npz', **g); np.savez(Z_ / 'high.npz', **h); tg = np.array([str(x) for x in g['mats']])[g['mat']]; n = corner(g['v'], g['f'], tg, None); ov = np.load(SRC / 'rig.npz')['v']; moved = np.abs(g['v'] - ov).max(1) > 1e-7
        for t in ('Head', 'Body'):
            q = dict(np.load(P / f'work/before_last/frozen/geo_{t}.npz')); ff = g['f'][q['fid']]; o = np.stack([(ff == q['f'][:, [c]]).argmax(1) for c in range(3)], 1); nn = np.take_along_axis(n[q['fid']], o[..., None], 1); touch = np.zeros(len(ov), bool); touch[g['f'][moved[g['f']].any(1)]] = True; m = touch[q['f']] & ~np.char.startswith(q['tag'].astype(str), 'Stud')[:, None]; q['n'] = np.where(m[..., None], nn, q['n']); q['v'] = g['v'].copy(); np.savez(Z_ / f'geo_{t}.npz', **q); print(t, 'corners with new normals', int(m.sum()), 'of', m.size)
