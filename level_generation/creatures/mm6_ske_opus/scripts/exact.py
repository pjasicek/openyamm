"""Exact contacts (igl, true triangles; the distance fields are too coarse for tenths of a millimetre): right hand in the hilt, and shoulder blades against the ribs in the frames the panel named.
python3 scripts/exact.py [push] (poses the clips, then calls itself with the environment that has igl): push also writes scripts/finger_push.npz, the way of every finger vertex that lies in the hilt out to its surface (used by shape2.py)."""
import sys, subprocess, numpy as np, cutlass
from rig import *
FR = dict(Death=(0, 9, 10, 11, 12, 13, 14, 19, 29, 30, 48), Hit=tuple(range(5, 11)), Fidget=(30, 59, 60, 61), Attack=(6, 7, 16, 18, 22, 26, 34)); TMP = P / 'work/tmp/exact_poses.npz'
if 'igl' not in sys.argv:
    import clips, export
    C_ = clips.clips(list(FR)); o = {}
    for k in FR: o[k + '|R'], o[k + '|p'] = export.full(k, C_[k])
    np.savez(TMP, **o); sys.exit(subprocess.run([str(P.parent / 'claude_shared/partuv_venv/bin/python'), __file__, 'igl', *sys.argv[1:]]).returncode)
import igl; POSE = np.load(TMP)
parts, names = body(); PT = {n: (v, np.asarray(f), j) for (v, f, m, j, c), n in zip(parts, names)}; CV = np.vstack([p[0] for p in cutlass.parts]); o = np.cumsum([0] + [len(p[0]) for p in cutlass.parts]); CF = np.vstack([p[1] + k for p, k in zip(cutlass.parts, o)]).astype(np.int64)
sd = lambda x, v, f: igl.signed_distance(np.asarray(x, float), v, f.astype(np.int64), igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)
def bary(v, f, d=.0006):
    a, b, c = (v[f[:, i]] for i in range(3)); ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2; g = np.random.default_rng(2); n = int(np.clip(ar.sum() / d ** 2, 400, 30000)); t = np.r_[np.arange(len(f)).repeat(3), g.choice(len(f), n, p=ar / ar.sum())]; r = g.random((n, 2)); s = np.sqrt(r[:, :1]); w = np.r_[np.tile(np.eye(3), (len(f), 1)), np.c_[1 - s, s * (1 - r[:, 1:]), s * r[:, 1:]]]; return t, w
def hand(push=False):
    R, p = POSE['Attack|R'][18], POSE['Attack|p'][18]; S = JI['Sword']; out = {}; res = {}
    for n, (v, f, j) in PT.items():
        if not (n.startswith(('Finger', 'Meta', 'Carpus')) and n.endswith('.R') and 'toe' not in n): continue
        A = R[S].T @ R[j]; b = R[S].T @ (p[j] - p[S]) - A @ JX[j]; x = v @ A.T + b; x0 = x.copy(); t, w = bary(v, f)
        smp = lambda x: np.einsum('nk,nkc->nc', w, x[f[t]]); d0 = sd(smp(x), CV, CF)[0].min()
        if push and d0 < .0001:
            for k in range(60):
                y = smp(x); d, _, c, _ = sd(y, CV, CF); i = np.flatnonzero(d < .00012)
                if not len(i): break
                nrm = (y[i] - c[i]) * np.sign(d[i])[:, None]; nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9); mv = np.zeros_like(x); 
                for q_ in range(3):
                    V = f[t[i], q_]; amt = (.00016 - d[i])[:, None] * nrm * w[i, q_][:, None]; big = np.linalg.norm(amt, axis=1); od = np.argsort(big); better = np.zeros(len(x)); better[V[od]] = big[od]; cand = np.zeros_like(x); cand[V[od]] = amt[od]; mv = np.where((np.linalg.norm(cand, axis=1) > np.linalg.norm(mv, axis=1))[:, None], cand, mv)
                x = x + mv
            out[n] = np.stack([v, (x - x0) @ A])
        res[n] = (d0 * 1000, sd(smp(x), CV, CF)[0].min() * 1000, np.linalg.norm(x - x0, axis=1).max() * 1000)
    return res, out
def blades(clip, fr):
    R, p = POSE[clip + '|R'], POSE[clip + '|p']; rib = [n for n in PT if PT[n][2] is not None and np.ndim(PT[n][2]) == 0 and PT[n][2] == JI['Spine2']]; o = np.cumsum([0] + [len(PT[n][0]) for n in rib]); RV = np.vstack([PT[n][0] for n in rib]); RF = np.vstack([PT[n][1] + k for n, k in zip(rib, o)]); rs = np.vstack([np.einsum('nk,nkc->nc', w, PT[n][0][PT[n][1][t]]) for n in rib for t, w in [bary(PT[n][0], PT[n][1], .002)]]); i2 = JI['Spine2']; line = []
    for i in fr:
        for S in 'RL':
            v, f, j = PT['Scapula.' + S]; t, w = bary(v, f, .0012); A = R[i, i2].T @ R[i, j]; b = R[i, i2].T @ (p[i, j] - p[i, i2]) + JX[i2] - A @ JX[j]; x = v @ A.T + b; y = np.einsum('nk,nkc->nc', w, x[f[t]]); d1 = sd(y, RV, RF)[0]; d2 = sd(rs, x, f)[0]; line.append(f'{i}{S} {min(d1.min(), d2.min()) * 1000:.1f}'); k = np.einsum('nk,nkc->nc', w, v[f[t]])[d1.argmin()] if d1.min() < d2.min() else (rs[d2.argmin()] - b) @ A; at_ = np.round(k * [1 if S == 'L' else -1, 1, 1] * 1000).astype(int).tolist(); line[-1] += f' at {at_}' if 'where' in sys.argv and S == 'R' else ''
    return line
if __name__ == '__main__':
    push = 'push' in sys.argv; res, out = hand(push); print('hand in the hilt, mm (below 0 = inside)' + (', then after, most moved' if push else '')); print('  ' + ', '.join(f'{n[:-2]} {a:.2f}' + (f' -> {b:.2f} ({c:.2f})' if c else '') for n, (a, b, c) in sorted(res.items(), key=lambda q: q[1][0]) if a < 2))
    if push: np.savez(P / 'scripts/finger_push.npz', **out)
    else:
        for c, fr in FR.items(): print(f'shoulder blade to ribs, {c}: ' + ', '.join(blades(c, fr)), flush=True)
