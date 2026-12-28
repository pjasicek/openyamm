"""Panel round 1: the shape after the review, on the frozen mesh (same vertices, triangles and UVs; only places, weights and normals move). reshape.py: work/before_panel1/{rig.npz, frozen/geo_*.npz} -> work/rig.npz, work/frozen/rig.npz,
work/frozen/geo_{Body,Head}.npz. Three joints are added at the end: B_L_Knee, B_R_Knee (kneecap, half way between thigh and shin) and B_L_Flap (the long torn flap at his left knee, hangs down by itself; clips.py turns them).
Weights of the breeches come from cloth_weights.py (work/cloth_w.npz) when that file exists. Units inside: sprite pixels (x his left, y back, z up from the floor of the bind pose)."""
import sys
from pathlib import Path
import numpy as np
import skel
P = Path(__file__).resolve().parents[1]; B = P / 'work/before_panel1'; U = skel.U; J = {k: v / U for k, v in skel.J.items()}
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
bump = lambda x, a, b, c, d: ss(a, b, x) * (1 - ss(c, d, x))
CAP_IN, CAP_CALF = .45, .35                                 # the kneecap: px nearer to the bone, share of the shin's turn (it goes on round the end of the thigh bone as the knee bends and comes nearer to it)
def build(cloth=True, hem=True):
    g = dict(np.load(B / 'rig.npz')); V0 = g['v'].astype(float); v = V0 / U; W = g['w'].astype(float); pn = np.array([str(x) for x in g['parts']])[g['part']]; is_ = lambda *k: np.array([x.startswith(k) for x in pn]); s = np.where(v[:, 0] >= 0, 1., -1.); X, Y, Z = v[:, 0] * s, v[:, 1].copy(), v[:, 2].copy()      # X outwards on both sides
    names = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(names)}
    # 12 breastplate: the lower corners of the armholes stand further out and a little deeper; bracers fuller in the middle
    k = is_('Cuirass', 'Lining.cuirass', 'Rim.arm'); h, f = Z - skel.WAIST, -Y; X[k] += (2.7 * np.exp(-((h - 22.5) / 6.3) ** 2) * np.exp(-((f + .5) / 11) ** 2) * ss(7, 15, X))[k]; Y[k] -= (np.sign(f) * 1.5 * np.exp(-((h - 25) / 6) ** 2) * ss(5, 12, np.abs(f)) * ss(7, 14, X))[k]
    e, w = J['elbow'], J['wrist']; ax = (w - e) / np.linalg.norm(w - e); M_ = np.linalg.norm(w - e); q = np.c_[X, Y, Z] - e; t = q @ ax / M_; c = e + np.outer(t * M_, ax); k = is_('Cuff.plate'); a = 1 + .135 * bump(t, .22, .45, .60, .92); n_ = c + (np.c_[X, Y, Z] - c) * a[:, None]; X[k], Y[k], Z[k] = n_[k].T
    # 4 the ball of the upper arm is slimmer, so that it can turn inside the rolled rim
    a0 = J['shoulder']; ax = J['elbow'] - a0; ax = ax / np.linalg.norm(ax); q = np.c_[X, Y, Z] - a0; t = q @ ax; rad_ = q - np.outer(t, ax); k = is_('Bone.humerus'); a = np.interp(t, [0, 4.5, 8.5], [.76, .80, 1.]); n_ = a0 + np.outer(np.where(t < 0, t * .80, t), ax) + rad_ * a[:, None]; X[k], Y[k], Z[k] = n_[k].T
    # 13 knee ends wider, upper shin deeper, boots narrow at ankle and toe
    k = is_('Bone.femur', 'Bone.tibia', 'Bone.fibula', 'Bone.patella', 'Sinew.knee'); a = 1 + .15 * bump(Z, 33, 42, 51, 60); X[k] = 9.8 + (X[k] - 9.8) * a[k]
    k = is_('Bone.femur'); a = 1 + .155 * bump(Z, 50, 57, 74, 80); X[k] = 8.9 + (X[k] - 8.9) * a[k]      # panel 2: thigh bone .7 px wider from the front, shins 1.3 px deeper, greaves 1 px wider in the middle
    for side, (dx, dy, top, tap) in ((1, (2., 3.3, 75.5, .75)), (-1, (0., 2., 78., .8))):      # panel 3: the covered upper end of the thigh bone bends back into the middle of the cloth, a little thinner and shorter; nothing below z 63 moves
        k = is_('Bone.femur') & (s == side) & (Z > 63); t = (Z[k] - 63) / 15; q_ = 1 - (1 - tap) * t ** 1.5; X[k] = 7.6 + (X[k] - 7.6) * q_ + dx * t ** 1.3; Y[k] = -.9 + (Y[k] + .9) * q_ + dy * t ** 1.3; Z[k] = 63 + (Z[k] - 63) * (top - 63) / 15
    k = is_('Bone.tibia'); a = 1 + .34 * bump(Z, 20, 30, 40, 47); Y[k] = -.6 + (Y[k] + .6) * a[k]; Y[k] -= (.75 * bump(Z, 20, 29, 36, 43) * ss(.6, -1.6, Y))[k]; k = is_('Bone.fibula'); Y[k] += .7 * bump(Z, 20, 30, 42, 47)[k]; Y[k] += (.70 * bump(Z, 20, 28, 40, 46) * ss(1.4, 2.8, Y))[k]
    k = is_('Bone.tibia') & (s < 0); Y[k] -= (.28 * bump(Z, 25, 31, 37, 43) * ss(.6, -1.6, Y))[k]; k = is_('Bone.fibula') & (s < 0); Y[k] += (.20 * bump(Z, 25, 31, 37, 43) * ss(1.4, 2.8, Y))[k]      # panel 3: the right shin's shaft half a sprite pixel deeper
    k = is_('Boot', 'Lining.boot'); xc = J['ankle'][0] + (J['knee'][0] - J['ankle'][0]) * np.clip((Z - J['ankle'][2]) / (J['knee'][2] - J['ankle'][2]), 0, 1) + .09 * np.maximum(J['ankle'][1] - Y, 0) * ss(14, 6, Z); a = np.interp(Z, [0, 5, 9, 12, 15, 18, 22, 26, 30], [.80, .80, .81, .84, .925, 1.0, 1.055, 1.04, 1]); a = a * (1 - .05 * ss(8, 13, -Y) * ss(8, 5, Z)); X[k] = (xc + (X - xc) * a)[k]
    # 7 the kneecap lies closer to the thigh bone, the cords end inside the bones
    k = is_('Bone.patella'); Y[k] += .7 + CAP_IN; k = is_('Sinew.knee'); i = np.flatnonzero(k); row = (np.arange(len(i)) % 36) // 3; band = row // 4; row = row % 4
    sd = np.where(band == 1, -1, 1); top = row == 0; Y[i] += np.where(band == 0, .6, 0); X[i] += np.where((band > 0) & top, -sd * 2.4, 0) - np.where((band > 0) & (row == 1), sd * 1.9, 0) - np.where((band > 0) & (row == 2), sd * 1.5, 0); X[i] += np.where((band > 0) & (row == 3), -sd * .5, 0)
    # panel 2, 7: the lower cord is no strip in the air but a wedge: its edge runs from inside the cap over the front of the shin, its back reaches into the joint
    tb = is_('Bone.tibia'); front = lambda z: min(Y[tb & (np.abs(Z - z) < 1.6) & (np.abs(X - 9.8) < 3)].min(), -4.4)
    for r_, (zz, dy, wi, dp) in enumerate(((48.6, None, 1.1, 1.6), (45.3, -.75, 1.7, 3.0), (42.6, -.30, 1.7, 2.2), (39.4, .60, 1.2, 1.6))):
        for q_, (dx, back) in enumerate(((0, 0), (-1, 1), (1, 1))): j = i[(band == 0) & (row == r_) & (np.arange(len(i)) % 3 == q_)]; X[j] = 9.9 + dx * wi; Z[j] = zz; Y[j] = (-5.9 + CAP_IN if dy is None else front(zz) + dy) + back * dp
    # 1, 6, 13 breeches: the waist band higher and well inside the plate, narrower hips and legs, the short leg shorter
    k = is_('Breeches', 'Lining.breeches'); left = v[:, 0] > 0; tz = np.clip((J['hip'][2] - Z) / (J['hip'][2] - J['knee'][2]), -1, 1); cx, cy = J['hip'][0] + (J['knee'][0] - J['hip'][0]) * tz, J['hip'][1] + (J['knee'][1] - J['hip'][1]) * tz
    lin = is_('Lining.breeches'); X1, Y1, Z1 = X.copy(), Y.copy(), Z.copy(); r = np.where(left, 1 - .09 * ss(84, 72, Z), 1 - .13 * ss(84, 74, Z)); X1 = cx + (X - cx) * r; Y1 = cy + (Y - cy) * r; Z1 = np.where(~left & (Z < 84), 84 - (84 - Z) * .84, Z)
    X1 *= 1 - .075 * bump(Z, 78, 88, 96, 101); up = np.maximum(Z - 95, 0); Z1 = np.where(Z > 95, 95 + up * np.interp(Z, [95, 98, 102, 107], [1.0, 1.2, 1.62, 1.50]), Z1)
    rad = np.hypot(X1, Y1); lim = np.interp(Z1, [94, 97, 100, 104, 108, 114], [17.5, 15.2, 13.0, 12.2, 11.4, 10.6]) - .75 * lin; back = np.interp(Z1, [94, 98, 104, 114], [0, .4, 1.2, 1.6]) * ss(0, 6, Y1); m = np.minimum(1, (lim - back) / np.maximum(rad, 1e-6)); X1 *= m; Y1 *= m
    X[k], Y[k], Z[k] = X1[k], Y1[k], Z1[k]
    # 11 eye sockets: lower and narrower, the inner ends of the brows down, a thicker bridge
    k = is_('Skull') & (v[:, 1] < -5.2); xm, zm = X * U, Z * U; a, b = (xm - .0335) / .0232, (zm - 1.5825) / .0250; r = np.hypot(a, b); m = (1 - ss(1.08, 1.85, r)) * np.where(zm < 1.590, ss(.0085, .0145, xm), ss(.002, .0125, xm)); dx = .0012 + .0232 * (.86 - 1) * a; dz = -.0026 + .0250 * (.76 - 1) * b - .0074 * np.clip(b, 0, 1.2) * np.clip(-a + .15, -.35, 1.1); X[k] += (m * dx / U)[k]; Z[k] += (m * dz / U)[k]; fr = (xm < .0105) & (zm > 1.589) & (zm < 1.612); 
    k &= (r < 2.2) & (b > 0); Y[k] -= (.0030 / U * m * np.clip(b, 0, 1) * np.clip(1 - np.abs(r - 1.15) / .6, 0, 1))[k]      # the brow stands forward a little
    Vn = np.c_[X * s, Y, Z] * U; same = np.abs(Vn - V0).max(1) < 1e-9; Vn[same] = V0[same]
    # joints
    add = [('B_L_Knee', 'B_L_Thigh', skel.J['knee']), ('B_R_Knee', 'B_R_Thigh', skel.J['knee'] * [-1, 1, 1]), ('B_L_Flap', 'B_L_Thigh', np.array([15.2, -.4, 64.]) * U)]
    for n, p, at in add: g['names'] = np.r_[g['names'], [n]]; g['parent'] = np.r_[g['parent'], [ix[p]]]; g['pos'] = np.r_[g['pos'], at[None]]; g['R'] = np.r_[g['R'], g['R'][ix[p]][None]]; W = np.c_[W, np.zeros(len(W))]; ix[n] = len(ix)
    def setw(k, **kw): W[k] = 0; [W.__setitem__((k, ix[n]), x) for n, x in kw.items()]
    for q in 'LR':
        kn, ca, th = f'B_{q}_Knee', f'B_{q}_Calf', f'B_{q}_Thigh'; setw(pn == 'Bone.patella.' + q, **{kn: 1 - CAP_CALF, ca: CAP_CALF}); i = np.flatnonzero(pn == 'Sinew.knee.' + q); r_ = (np.arange(36) // 3); bd = r_ // 4; r_ = r_ % 4; W[i] = 0
        W[i, ix[th]] = np.where(bd > 0, np.array([1, .67, .33, 0])[r_], 0); W[i, ix[kn]] = np.where(bd == 0, np.array([1 - CAP_CALF, .5 * (1 - CAP_CALF), 0, 0])[r_], 0.); W[i, ix[ca]] = 1 - W[i, ix[th]] - W[i, ix[kn]]
        if q == 'R': W[i, ix[kn]] += W[i, ix[th]]; W[i, ix[th]] = 0      # the right shin comes off in Death: nothing of its knee may hang on the thigh
    k = np.flatnonzero(is_('Breeches', 'Lining.breeches')); cw = P / 'work/cloth_w.npz'
    if cloth and cw.exists():
        z = np.load(cw); assert np.array_equal(z['idx'], k); W[k] = 0; W[np.ix_(k, [ix[str(n)] for n in z['names']])] = z['w']
    else: W[np.ix_(k, [ix[n] for n in CN])] = first(Vn[k] / U, V0[k] / U); W[np.ix_(k, [j for j in range(W.shape[1]) if j not in [ix[n] for n in CN]])] = 0
    hm = P / 'work/hem.npz'                                # panel 2: the left hem and its flap, fitted round bones and boot (hem_fit.py)
    if hem and hm.exists(): z = np.load(hm); q = z['idx']; Vn[q] += z['dv'] * U; W[q] = 0; W[np.ix_(q, [ix[str(n)] for n in z['names']])] = z['w']; W[q] /= W[q].sum(1, keepdims=True)
    assert np.allclose(W.sum(1), 1); g['v'], g['w'] = Vn, W; return g, V0
CN = ['B_Spine1', 'B_Spine', 'B_Pelvis', 'B_L_Thigh', 'B_R_Thigh', 'B_L_Calf', 'B_L_Knee', 'B_L_Flap']
def lower(b):
    """share of flap, knee and shin on his left hem, by the first shape b (px)"""
    cx, cy = 9.6, -1.1; an = np.degrees(np.arctan2(b[:, 0] - cx, -(b[:, 1] - cy))); z = b[:, 2]; L = b[:, 0] > 0; out = L * ss(38, 58, an) * (1 - ss(92, 118, an)); fl = out * ss(73, 57, z); kn = L * (1 - out) * (np.abs(an) < 70) * ss(56, 44, z) * .55; ca = L * (1 - out) * ss(75, 110, np.abs(an)) * ss(57, 44, z) * .65; return fl, kn, ca
def first(n, b):
    z = n[:, 2]; s1 = ss(86, 97, z); pel = 1 - s1; th = ss(92, 74, z); sd = ss(-3.2, 3.2, n[:, 0]); w = np.zeros((len(n), len(CN))); w[:, 0] = s1; w[:, 2] = pel * (1 - th); w[:, 3] = pel * th * sd; w[:, 4] = pel * th * (1 - sd); fl, kn, ca = lower(b); t = w[:, 3].copy(); w[:, 7] = t * fl; w[:, 6] = t * kn; w[:, 5] = t * ca; w[:, 3] = t * (1 - fl - kn - ca); return w
def normals(V, F, soft, ri, fid):
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); un = fn / (np.linalg.norm(fn, axis=1)[:, None] + 1e-15); at = [[] for _ in V]; n = np.empty((len(ri), 3, 3)); [at[x].append(i) for i, t in enumerate(F) for x in t]
    for r, i in enumerate(fid):
        for c in range(3): q = np.array(at[ri[r, c]]); s = fn[q[un[q] @ un[i] > (-.1 if soft[i] else .5)]].sum(0); l = np.linalg.norm(s); n[r, c] = s / l if l > 1e-14 else un[i]
    return n
if __name__ == '__main__':
    g, V0 = build('first' not in sys.argv, 'nohem' not in sys.argv and 'first' not in sys.argv); V = g['v']; [np.savez(o, **g) for o in (P / 'work/rig.npz', P / 'work/frozen/rig.npz')]
    for which in ('Body', 'Head'):
        q = dict(np.load(B / f'frozen/geo_{which}.npz')); old = normals(V0, g['f'], g['soft'], q['f'], q['fid']); new = normals(V, g['f'], g['soft'], q['f'], q['fid']); o_ = q['n'].reshape(-1, 3, 3); keep = np.abs(new - old).max((1, 2)) < 1e-6; print(which, 'normals: rule against the frozen ones', round(float(np.abs(old - o_)[~q['lin']].max()), 4), 'changed triangles', int((~keep).sum())); new[keep] = o_[keep]; q['n'] = new; q['v'] = V[:len(q['v'])]
        e = lambda v: np.linalg.norm(v[q['f']][:, [1, 2, 0]] - v[q['f']], axis=2); r = e(q['v']) / np.maximum(e(V0), 1e-9); pn = np.array([str(x) for x in g['parts']])[q['part']]; st = [(n, r[pn == n].min().round(2), r[pn == n].max().round(2)) for n in np.unique(pn) if np.abs(r[pn == n] - 1).max() > .12]; print('edges against the painted shape', st); np.savez(P / f'work/frozen/geo_{which}.npz', **q)
    print('moved', int((np.abs(V - V0).max(1) > 1e-9).sum()), 'vertices, most influences', (g['w'] > 1e-6).sum(1).max(), 'joints', len(g['names']))
