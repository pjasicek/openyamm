"""Limb table of the built game mesh against the raw sprite: lengths, shaft widths (mean over all directions round the bone, median of its middle part), spans and heights in the stand. -> work/limbtable.txt"""
import numpy as np, export, clips
from rig import *
parts, names = body(); PT = {n: (v, f, j) for (v, f, m, j, a), n in zip(parts, names)}; H = 1.546; o = []
R, p = export.full('Standing', clips.clips()['Standing']); w = {}
for n, (v, f, j) in PT.items(): w[n] = (v - JX[j]) @ R[0, j].T + p[0, j] if np.ndim(j) == 0 else sum(j[0][k] * ((v - JX[k]) @ R[0, k].T + p[0, k]) for k in np.flatnonzero(j[0]))
def shaft(n, a, b):
    v, f, _ = PT[n]; d = u(np.asarray(b) - a); e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); r = []; x = u(np.cross(d, [.3, .5, .8])); y = np.cross(d, x)
    for t in np.linspace(.35, .65, 7):
        s = (v - (a + (np.asarray(b) - a) * t)) @ d; i = e[(s[e[:, 0]] < 0) != (s[e[:, 1]] < 0)]; k = s[i[:, 0]] / (s[i[:, 0]] - s[i[:, 1]]); q = v[i[:, 0]] + (v[i[:, 1]] - v[i[:, 0]]) * k[:, None]; r.append(np.mean([np.ptp(q @ (x * np.cos(g) + y * np.sin(g))) for g in np.linspace(0, np.pi, 24)]))
    return float(np.median(r))
L = lambda a, b: float(np.linalg.norm(POS[IX[a]] - POS[IX[b]])); S = lambda *k: np.vstack([w[n] for n in w if n.split('.')[0] in k]); sp = lambda q, i: float(np.ptp(q[:, i])); sk, rb, pv = S('Skull', 'Cheek'), S('Rib', 'Sternum', 'Arch'), S('Wing', 'Sacrum'); hd = S('Skull', 'Jaw')
A_, E_, W_, H_, K_, F_ = (POS[IX['Left' + k]] for k in ('Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot')); tip = FJ['Middle'][3]
T_ = [('upper arm', .231, L('LeftArm', 'LeftForeArm')), ('forearm', .274, L('LeftForeArm', 'LeftHand')), ('hand to the middle fingertip', .139, float(np.linalg.norm(tip - W_))), ('thigh', .411, L('LeftUpLeg', 'LeftLeg')), ('shin', .437, L('LeftLeg', 'LeftFoot')), ('foot', .238, float(np.ptp(np.vstack([PT[n][0] for n in PT if n.endswith('.L') and (n.startswith('Foot') or n.startswith('Toe'))]) @ u(np.array([*(POS[IX['LeftToeBase']] - F_)[:2], 0]))))),
 ('shaft upper arm', .017, shaft('Humerus.L', A_, E_)), ('shaft ulna', .014, shaft('Ulna.L', E_, W_)), ('shaft radius', .014, shaft('Radius.L', E_, W_)), ('shaft thigh', .027, shaft('Femur.L', H_ + [.03, 0, 0], K_)), ('shaft shin', .026, shaft('Tibia.L', K_, F_)), ('shaft outer shin', .006, shaft('Fibula.L', K_ + [.03, 0, 0], F_ + [.03, 0, 0])),
 ('skull wide', .125, sp(sk, 0)), ('skull deep', .159, sp(sk, 1)), ('skull and jaw high', .181, sp(hd, 2)), ('shoulders apart', .289, 2 * A_[0]), ('rib cage wide', .227, sp(rb, 0)), ('rib cage high', .249, sp(rb, 2)), ('rib cage deep', .187, sp(rb, 1)), ('pelvis wide', .244, sp(pv, 0)), ('pelvis high', .187, sp(pv, 2)), ('pelvis deep', .113, sp(pv, 1)), ('hips apart', .142, 2 * H_[0])]
o.append(f'{"part":30s}{"sprite m":>9s}{"built m":>9s}{"%":>7s}'); o += [f'{n:30s}{a:9.3f}{b:9.3f}{(b / a - 1) * 100:+7.0f}' for n, a, b in T_]
top = max(q[:, 2].max() for q in w.values()); PJ = lambda k: p[0, JI[k], 2]; Yp = lambda y: (320 - y) / 273 * 100
HT = [('chin', Yp(79), hd[:, 2].min()), ('eyes', Yp(60.5), S('Eye')[:, 2].mean()), ('left shoulder', Yp(97), PJ('LeftArm')), ('elbow right', Yp(142), PJ('RightForeArm')), ('wrist right (front view)', Yp(173), PJ('RightHand')), ('rib cage bottom', Yp(137), rb[:, 2].min()), ('pelvis top', Yp(149), pv[:, 2].max()), ('hip joint', Yp(173), (PJ('LeftUpLeg') + PJ('RightUpLeg')) / 2), ('knee', Yp(241), (PJ('LeftLeg') + PJ('RightLeg')) / 2), ('ankle', Yp(309), PJ('LeftFoot'))]
o.append(f'\nheight in the stand, % of {top:.3f} m: sprite, built, difference'); o += [f'{n:30s}{a:7.1f}{b / top * 100:7.1f}{b / top * 100 - a:+7.1f}' for n, a, b in HT]
print('\n'.join(o)); (P / 'work/limbtable.txt').write_text('\n'.join(o))
