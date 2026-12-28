"""Stop A2: new hands from the CC0 MakeHuman body (work/base.npz) on the old joints. The rest pose has the thumb straight down inside the palm, so a hand shaped there tears open at the web as soon as a clip moves the thumb.
Therefore: the hand is laid on the joints of a real pose (Standing, frame 0), shaped there, and carried back to the rest pose with the inverse of its own skinning. Writes work/hands.npz: per side v, f, m, weights (detailed) and lv, lf, lm, lw (game), mm.
hands.py [--pic]"""
from nb import *
import fk
from parts import name as jn, par, pos
import newbones; pos = {k: np.array(p, float) for k, (p, b) in newbones.bones({k: [pos[k].tolist(), par[k]] for k in pos}).items()}      # final review 1: the joints of the longer fingers, before assemble.py has written them
G_ = 1.12; TIP = 4.0                                       # girth over a plain scale (plump hand); the finger tips reach this much further, mm
b = np.load(W / 'base.npz'); bn = b['bn'].tolist(); co = b['co'].astype(float); F = b['faces']; F = F[(F < 13380).all(1)]; WB = b['W'].astype(float); hd = lambda n, t=False: b['tail' if t else 'head'][bn.index(n + '.R')].astype(float)
wr = hd('wrist'); K = np.array([hd(f'finger{i}-1') for i in (2, 3, 4, 5)]); h = unit(K.mean(0) - wr); t = K[0] - K[3]; t = unit(t - h * (t @ h)); n = np.cross(t, h); el = hd('lowerarm01'); fa = unit(wr - el); PB = np.array([h, t, n])      # down the hand, towards the index, out of the palm
al = (co - wr) @ fa; hw = WB[:, [i for i, q in enumerate(bn) if q.endswith('.R') and q.startswith(('finger', 'metacarpal', 'wrist', 'lowerarm'))]].sum(1); keep = (hw[F] > .5).all(1) & (al[F] > -.150).all(1); f = F[keep]; u = np.unique(f); ix = np.full(len(co), -1); ix[u] = np.arange(len(u)); v = co[u]; f = ix[f]; w = WB[u]
SC = 165. / (np.linalg.norm(K[1] - wr) + sum(np.linalg.norm(hd(f'finger3-{j}', True) - hd(f'finger3-{j}')) for j in (1, 2, 3))); print('quads', len(f), 'scale mm per unit', round(SC, 1))
# ---- target joints in the standing pose
import os
def pose(side, clip='Standing', fr=0):
    c = W / 'hand_pose.npz'                                # kept: the pose the hands are shaped in must not change with every export
    if c.exists():
        z = np.load(c); I_ = [str(k) for k in z['ids']]; m = newbones.refinger(z['m'][None], I_, pos, z['m'], jn)[0]; p = z['p'].copy()
        for k in pos:
            if 'Finger' in k or 'Thumb' in k: i = I_.index(jn(k)); p[i] = m[i]; p[i][:3, 3] = m[i][:3, 3] - m[i][:3, :3] @ pos[k]
        return {k: (m[i], p[i]) for i, k in enumerate(I_)}
    from boards import matrices, posemat, ids
    M = matrices(clip)[fr]; np.savez(c, m=M, p=posemat(M), ids=np.array(ids)); return {q: (M[i], posemat(M)[i]) for i, q in enumerate(ids)}
def build(side):
    s = {'R': 1, 'L': -1}[side]; M = pose(side); jp = lambda k: M[jn(k)][0][:3, 3]; REST = {k: np.array(pos[k], float) for k in pos}
    B_ = lambda k: M[jn(k)][1][:3, :3] @ np.array([[0, 0, -1.], [0, -1., 0], [s, 0, 0]]).T      # rest axes (down, towards the index, out of the palm) carried by the pose, columns
    ss1 = np.array([1, 1, 1.]); X = np.zeros_like(v); W_, P0 = [], np.zeros((len(v), 3)); lab_ = []
    HB = side + '_Hand'; loc = (v - wr) @ PB.T; kn = (K - wr) @ PB.T; tk = np.array([(REST[f'{side}_Finger{i}0'] - REST[HB]) for i in range(4)]) @ np.array([[0, 0, -1.], [0, -1., 0], [s, 0, 0]]).T; sc = np.array([tk[:, 0].mean() / kn[:, 0].mean(), np.ptp(tk[:, 1]) / np.ptp(kn[:, 1]), SC * G_]); pl = loc * sc
    pts, off = [np.zeros(3)], [np.zeros(3)]
    for a, c in zip(kn * sc, tk): pts.append(a); off.append(c - a)
    tb = (hd('finger1-1') - wr) @ PB.T * sc; tt = (REST[side + '_Thumb0'] - REST[HB]) @ np.array([[0, 0, -1.], [0, -1., 0], [s, 0, 0]]).T
    pts, off = np.array(pts), np.array(off); d = 1 / (np.linalg.norm(pl[:, None] - pts[None], axis=2) + 9) ** 2; pl = pl + (d[:, :, None] * off[None]).sum(1) / d.sum(1)[:, None] * ss(0, 30, pl[:, 0])[:, None]
    if side == 'R': print('palm scale', sc.round(1), 'thumb base MakeHuman', tb.round(1), 'joint', tt.round(1), 'knuckles off by', np.round(off[1:], 1).tolist())
    rest = np.ones(len(v)); O = np.zeros((len(v), 3)); groups = {}
    for k in range(1, 6):
        lb = f'{side}_Thumb' if k == 1 else f'{side}_Finger{k - 2}'; T = [jp(f'{lb}{j}') for j in range(3)]; L = [np.linalg.norm(REST[f'{lb}{j + 1}'] - REST[f'{lb}{j}']) for j in (0, 1)]
        for j in range(3):
            a, c = hd(f'finger{k}-{j + 1}'), hd(f'finger{k}-{j + 1}', True); ln = np.linalg.norm(c - a); L_ = L[j] if j < 2 else ln * SC * (1.27 if k > 1 else 1.12) + TIP; ax = (c - a) / ln; ta = t - ax * (t @ ax); ta = unit(ta); na = np.cross(ta, ax); q = (v - a) @ np.array([ax, ta, na]).T
            g = SC * G_ * (1.0 if k > 1 else 1.02) * (1 - .02 * j); q = q * [L_ / ln, g, g]; wt = w[:, bn.index(f'finger{k}-{j + 1}.R')]; O += wt[:, None] * (T[j] + q * [1, 1, 1] @ B_(f'{lb}{j}').T); rest -= wt; groups[f'{lb}{j}'] = wt
    # palm and the stub of the forearm
    back = np.maximum(0, -(v - wr) @ h) * SC; ph = jp(HB) + pl @ B_(HB).T; e0 = REST[side + '_Forearm'] - REST[HB]; ld = np.linalg.norm(e0); ua = e0 / ld; fr_ = np.array([-ua, unit(np.cross(np.cross(-ua, [0, -1., 0]), -ua)), 0 * ua]); fr_[2] = np.cross(fr_[1], fr_[0]) * s
    tm = unit(t - fa * (t @ fa)); q = (v - wr) @ np.array([fa, tm, np.cross(tm, fa)]).T; q = q * [SC * 1.0, SC * 1.06, SC * 1.06]; FT = M[jn(side + '_ForearmTwist')][1]; pf = (REST[HB] + q @ fr_) @ FT[:3, :3].T + FT[:3, 3]; along = np.maximum(0, -q[:, 0]); bl = ss(-14, 24, -q[:, 0])[:, None]; O += rest[:, None] * (ph * (1 - bl) + pf * bl)
    tw = np.clip((-q[:, 0] + 21) / 46, 0, 1); a_ = along / ld; mi, fo = np.clip((a_ - .20) / .29, 0, 1), np.clip((a_ - .49) / .28, 0, 1); groups |= {f'{side}_ForearmTwist': rest * tw * (1 - mi), f'{side}_ForearmMid': rest * tw * (mi - fo), f'{side}_ForearmRoll': rest * tw * fo, HB: rest * (1 - tw)}
    gk = list(groups); GW = np.clip(np.array([groups[k] for k in gk]).T, 0, None); GW /= GW.sum(1, keepdims=True); E0 = edges(f); th0 = GW[:, [gk.index(f'{side}_Thumb0'), gk.index(HB)]]; near_ = lap((th0[:, 0] > .02) * 1., E0, 3, .5)[:, 0] * (GW[:, gk.index(f'{side}_Thumb1')] < .5); GW = lap(GW, E0, 9, .5, near_); GW /= GW.sum(1, keepdims=True); return O, GW, gk, M
def finger_uv(p, M, lb, j, side, REST):                    # coordinates in the bone: down, towards the index, palm side
    s = {'R': 1, 'L': -1}[side]; m = M[jn(f'{lb}{j}')]; return (p - m[0][:3, 3]) @ (m[1][:3, :3] @ np.array([[0, 0, -1.], [0, -1., 0], [s, 0, 0]]).T)
out = {}
for side in 'RL':
    O, GW, gk, M = build(side); ff = f if side == 'R' else f[:, ::-1]
    if side == 'L': O = O                                  # the left hand takes the same right hand surface through mirrored axes
    LV = 3; q, F2, m = subdiv(np.c_[O, GW], ff, np.full(len(ff), 'Skin'), None, LV); V, W2 = q[:, :3], np.clip(q[:, 3:], 0, None); W2 /= W2.sum(1, keepdims=True); E = edges(F2)
    if volume(V, F2) < 0: F2 = flip(F2)
    N = normals(V, F2); H = np.zeros(len(V)); nail = np.zeros(len(V))
    for k in range(5):
        lb = f'{side}_Thumb' if k == 0 else f'{side}_Finger{k - 1}'; wt = sum(W2[:, gk.index(f'{lb}{j}')] for j in range(3)); on = ss(.55, .9, wt)
        for j in (1, 2):
            c = finger_uv(V, M, lb, j, side, None); dors = ss(-1., -5., c[:, 2]); palm = ss(1., 5., c[:, 2])
            H += on * dors * (-.34 * sum(np.exp(-((c[:, 0] - o - .06 * np.abs(c[:, 1]) * np.sign(o)) / .75) ** 2) * a for o, a in ((-3.2, .7), (-.6, 1.), (2.2, .8))) + .45 * np.exp(-((c[:, 0] - .4) / 5.5) ** 2) * (j == 1)) - on * palm * .55 * np.exp(-((c[:, 0] - 1.5) / 1.0) ** 2)
        c = finger_uv(V, M, lb, 2, side, None); wd = 7.2 if k == 0 else [6.0, 6.3, 6.0, 5.0][k - 1]
        tip = c[W2[:, gk.index(f'{lb}2')] > .9][:, 0].max(); mid = tip - (9.0 if k else 10.0); hl = 6.6 if k else 7.8; cy = np.median(c[(c[:, 0] > tip - 4) & (wt > .9)][:, 1]); e = (np.abs(c[:, 1] - cy) / wd) ** 3 + (np.abs(c[:, 0] - mid) / hl) ** 3; nl = on * ss(-1.2, -3.2, c[:, 2]) * (e < 1); nail = np.maximum(nail, nl); H += on * ss(-1.2, -3.2, c[:, 2]) * (-.55 * np.exp(-((e - 1.12) / .16) ** 2) + .30 * ss(1.0, .75, e))
    hk = gk.index(side + '_Hand')
    for k in range(4):                                     # knuckles: a soft bump, a dimple between them, tendons fading towards the wrist
        lb = f'{side}_Finger{k}'; c = finger_uv(V, M, lb, 0, side, None); dors = ss(-3, -9, c[:, 2]); H += dors * (.9 * np.exp(-((c[:, 0] - 1) / 7) ** 2 - (c[:, 1] / 7) ** 2) + .35 * np.exp(-(c[:, 1] / 2.6) ** 2) * ss(-46, -18, c[:, 0]) * ss(-2, -10, c[:, 0]))
    H += .10 * noise(V[:, 0] * .16 + V[:, 1] * .11, V[:, 2] * .17, 77, 9, .6, 2.)
    H = lap(H, E, 2, .5)[:, 0]; V = V + N * H[:, None]; Mx = np.array([M[jn(k)][1] for k in gk]); T_ = np.einsum('vk,kab->vab', W2, Mx); R = np.einsum('vab,vb->va', np.linalg.inv(T_), np.c_[V, np.ones(len(V))])[:, :3]
    fn = nail[np.where(F2 >= 0, F2, F2[:, :1])].mean(1) > .5; m = np.where(fn, 'Nail', 'Skin'); n0 = len(O); out |= {side + '_v': R, side + '_pose': V, side + '_f': F2, side + '_m': m, side + '_w': W2, side + '_b': np.array(gk), side + '_n0': n0, side + '_cage': pad(ff) if volume(O, pad(ff)) > 0 else flip(pad(ff)), side + '_nail': nail[:n0]}
np.savez(W / 'hands_raw.npz', **out); print({k: out[k].shape for k in out if hasattr(out[k], 'shape')})
if '--pic' in sys.argv:
    import shot; shot.COL |= {'Skin': shot.COL['skin'], 'Nail': (.55, .33, .24)}
    for side in 'RL':
        V = out[side + '_pose'] / 1000; c = V[out[side + '_w'][:, 0] * 0 + 1 > 0]; c = V[V[:, 2] < V[:, 2].min() + .15].mean(0); s = {'R': 1, 'L': -1}[side]; r = [shot.small(shot.view([(V, out[side + '_f'], out[side + '_m'])], d, center=c + [0, 0, .01], wide=.21, h=1100)) for d in ((-s, 0, 0), (s, 0, 0), (0, -1, 0), (-.5 * s, -.8, .3))]; shot.save(shot.hcat(r), W / f'tmp/hand{side}.png')
