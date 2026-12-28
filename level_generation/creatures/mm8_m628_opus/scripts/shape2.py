"""Panel round 1, positions and weights only (called by panelfix.py last): glove rings that keep their size, ..."""
import numpy as np
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def apply(F, PN, V0, V, W, N, pos, names):
    u = lambda *n: np.unique(F[[q.startswith(n) for q in PN]]); unit = lambda x: x / np.linalg.norm(x)
    # glove: every ring turns with one bone (forearm a third of the roll, twist bone two thirds, hand all of it)
    i = u('Glove.arm'); a, b = pos[N['B_R_Forearm']], pos[N['B_R_Hand']]; L = np.linalg.norm(b - a); s = (V0[i] - a) @ unit(b - a) / L
    for q, x in zip(i, s):
        if x > .2: W[q] = 0; W[q, N['B_R_Forearm']] = 1 - ss(.40, .62, x); W[q, N['B_R_ForeTwist']] = ss(.40, .62, x) * (1 - ss(.80, 1.0, x)); W[q, N['B_R_Hand']] = ss(.80, 1.0, x)
    # hood: from chest to head over the whole neck (z 1.545 - 1.69) instead of three rows
    i = u('Mail.coif'); i = i[(V0[i, 2] > 1.53) & (V0[i, 2] < 1.70) & (W[i, N['CoifPeak']] < .02)]; hd, nk = N['B_Head'], N['B_Neck']
    for q in i: t = float(ss(1.54, 1.695, V0[q, 2])); b = W[q].copy(); b[[hd, nk]] = 0; b = b / b.sum() if b.sum() > .05 else np.eye(len(b))[N['B_Spine2']]; w = b * (1 - t) ** 2; w[nk] += 2 * t * (1 - t); w[hd] += t * t; W[q] = w
    # left forearm: radius and ulna a little apart, more towards the wrist (one sprite pixel in all)
    a, b = pos[N['B_L_Forearm']], pos[N['B_L_Hand']]; ax = unit(b - a); L = np.linalg.norm(b - a); r, l = u('Bone.radius.L'), u('Bone.ulna.L'); c = V0[r].mean(0) - V0[l].mean(0); d = unit(c - ax * (c @ ax))
    for i, k in ((r, .35), (l, -1.65)): s = (V0[i] - a) @ ax / L; V[i] += (d * k)[None] * (.0045 * ss(.10, .55, s) * (1 - .45 * ss(.90, 1.0, s)))[:, None]
    # left knee: ragged cuff over the joint, kneecap in towards it
    for n in ('Breeches.L', 'Lining.breeches'):
        i = u(n); i = i[V0[i, 2] < .625]; an = np.arctan2(V0[i, 0] - .085, -V0[i, 1]); fr = .5 + .5 * np.cos(an); V[i, 2] -= (1 - ss(.565, .62, V0[i, 2])) * (.007 + .013 * fr + .004 * np.sin(5 * an + .7) * fr)
    i = u('Bone.patella.L'); V[i] += [0, .0065, .002]
    # linings well inside their cloth: they lay on it (up to 4 mm outside in the poses) and threw a black shadow on hem and coat back
    i = u('Lining.breeches'); i = i[V0[i, 2] > .57]; c = np.array([.087, -.004]); x = V[i, :2] - c; r = np.linalg.norm(x, axis=1, keepdims=True); V[i, :2] = c + x * (r - .014) / r
    i = u('Lining.coat'); i = i[V0[i, 2] < 1.36]; c = np.array([0, .033]); x = V[i, :2] - c; r = np.linalg.norm(x, axis=1, keepdims=True); V[i, :2] = c + x * (r - .016 * ss(1.36, 1.28, V0[i, 2])[:, None]) / r
    # boot: shaft goes over into the ankle, strap lies on it
    i = u('Boot.shaft'); ca, ft = N['B_R_Calf'], N['B_R_Foot']; z = V0[i, 2]; m = z < .235; j = i[m]; f = 1 - ss(.095, .225, z[m]); W[j] = 0; W[j, ft] = f; W[j, ca] = 1 - f; c = np.array([-.0855, .003]); V[j, :2] = c + (V0[j, :2] - c) * (1 - .09 * np.exp(-((z[m] - .135) / .05) ** 2))[:, None]
    lo = i[(z > .07) & (z < .17)]; s = u('Belt.ankle'); ang = lambda q: np.arctan2(q[:, 1] - c[1], q[:, 0] - c[0]); rad = lambda q: np.linalg.norm(q[:, :2] - c, axis=1); o = np.argsort(ang(V[lo])); A = ang(V[lo])[o]; Rr = rad(V[lo])[o]; surf = np.interp(ang(V0[s]), np.r_[A - 2 * np.pi, A, A + 2 * np.pi], np.r_[Rr, Rr, Rr]); r0 = rad(V0[s]); body = r0 < .068
    out = np.zeros(len(s)); 
    for k in np.nonzero(body)[0]: near = np.abs(np.angle(np.exp(1j * (ang(V0[s]) - ang(V0[s])[k])))) < .12; out[k] = r0[k] > (r0[near & body].min() + r0[near & body].max()) / 2
    new = np.where(body, surf + np.where(out > 0, .0052, .0004), r0 - .007); V[s, :2] = c + (V0[s, :2] - c) * (new / r0)[:, None]; print('ankle strap: radius before', (np.sort(r0) * 1000).round(0)[[0, -1]].tolist(), 'boot there', (Rr.min() * 1000).round(1), (Rr.max() * 1000).round(1))
    # breeches reach up under the belt and touch the coat there: nothing to look past from below in the fall
    k = u('Coat.body'); k = k[(V0[k, 2] < 1.15) & (np.abs(V0[k, 2] - V0[k, 2].min()) < .004)]; cc = np.array([0, .033]); an = lambda q: np.arctan2(q[:, 1] - cc[1], q[:, 0] - cc[0]); ka, kr = an(V0[k]), np.linalg.norm(V0[k][:, :2] - cc, axis=1); o = np.argsort(ka); ka, kr, k = ka[o], kr[o], k[o]
    bb = V0[u('Belt.band')]; ba, br = an(bb), np.linalg.norm(bb[:, :2] - cc, axis=1); inner = lambda x: np.array([br[np.abs(np.angle(np.exp(1j * (ba - y)))) < .30].min() for y in x]) - .004          # inside of the belt in that direction
    for n in ('Breeches.L', 'Breeches.R'):
        i = u(n); i = i[V0[i, 2] > 1.045]; q = V0[i]; out = (np.abs(q[:, 0]) > .025) | (q[:, 1] > .05); j = i[out]; a = an(V0[j]); sd = 1 if n[-1] == 'L' else -1
        for e in (np.pi / 2, -np.pi / 2):                       # the two legs' tops meet behind and in front (they stood 52 and 76 mm apart: one saw through between them)
            c_ = np.nonzero((np.sin(a) * np.sin(e) > .5) & (np.abs(V0[j, 0]) < .045))[0]; c_ = c_[np.argsort(np.abs(V0[j[c_], 0]))][:1]; a[c_] = e + sd * np.sign(e) * .05; None and print(n, 'middle vertex from x', (V0[j[c_], 0] * 1000).round(0).tolist())
        r = np.interp(a, np.r_[ka - 2 * np.pi, ka, ka + 2 * np.pi], np.r_[kr, kr, kr]) * 1.08; r = np.maximum(np.minimum(r, inner(a)), r / 1.08 * .975); V[j] = np.c_[cc + np.c_[np.cos(a), np.sin(a)] * r[:, None], np.full(len(j), V0[k, 2].mean() + .008)]; V[i[~out], 2] += .05
        # only behind: in front the edge stays where it was, inside belt and coat (panel 2, 21: raised there it came out through the coat in the fall); the middle pair meets a little higher
        b = ss(-.02, .06, V0[j, 1])[:, None]; fr = V0[j].copy(); m_ = (np.abs(V[j, 0]) < .012) & (V0[j, 1] < 0); fr[m_] = np.c_[V[j[m_], 0], np.full(m_.sum(), -.058), np.full(m_.sum(), 1.085)]; V[j] = fr * (1 - b) + V[j] * b
        for v_, b_ in zip(j, b[:, 0]): W[v_] = W[v_] * (1 - b_) + W[k[np.argmin(np.linalg.norm(V0[k] - V[v_], axis=1))]] * b_
