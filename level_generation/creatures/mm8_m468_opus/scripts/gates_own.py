"""gates_own.py: every clip of work/clips.npz against the rules no shared tool measures: hand and forearm to the head, elbow against shoulder and body middle, wrist sideways, knee over foot, planted feet, start and end in Standing, the longest near stop before the blow."""
import sys; from anim import *
c = np.load(P / 'work/clips.npz'); X0 = c['Standing|R'][0]; HEAD = np.nonzero(SKIN & (r.W[:, [ix['B_Head'], ix['B_Jaw']]].sum(1) > .6))[0]; from scipy.spatial import cKDTree
for n in sorted({k.split('|')[0] for k in c.files if k.endswith('|R')}):
    R = c[n + '|R']; q = c[n + '|p']; out = []; N_ = len(R)
    if n == 'Dead': continue
    for s, g in (('L', 1), ('R', -1)):
        idx = np.nonzero(SKIN & (r.W[:, kin(f'B_{s}_Forearm')].sum(1) > .6))[0]; d = min(cKDTree(r.skin(R[f:f + 1], q[f:f + 1], HEAD)[0]).query(r.skin(R[f:f + 1], q[f:f + 1], idx)[0])[0].min() for f in range(N_)); S, E, H = (q[:, ix[f'B_{s}_{x}']] for x in ('UpperArm', 'Forearm', 'Hand')); ax = R[:, ix['B_Spine2']] @ BR[ix['B_Spine2']].T; inn = (np.einsum('nba,nb->na', ax, E - S)[:, 0] * g).min(); b = bend_of(R, s); k, f_, st = knee_dir(q, s, R); kd = np.degrees(np.angle(np.exp(1j * np.radians(k - f_)))); an = q[:, ix[f'B_{s}_Toe0']]; ends_ = np.degrees(np.max([(Ro.from_matrix(R[e]) * Ro.from_matrix(X0).inv()).magnitude().max() for e in ((0, -1) if n != 'Death' else (0,))])) if n not in ('Walk2', 'Jog', 'Sprint') else 0
        out.append(f"{s}: arm to head {100 * d:.1f} cm, elbow over shoulder {1e3 * (E - S)[:, 2].max():.0f} mm, elbow inside shoulder {-1e3 * min(inn, 0):.0f} mm, wrist side {np.abs(b[1]).max():.0f} back {b[0].min():.0f}..{b[0].max():.0f}, knee-foot {np.abs(kd[st > .06]).max() if (st > .06).any() else 0:.0f} deg, toe moves {1e3 * np.linalg.norm((an - an[0])[:, :2], axis=1).max():.0f} mm")
    print(f'{n} {float(c[n + "|s"]) if c[n + "|s"].ndim == 0 else c[n + "|s"][-1]:.2f}s ends off Standing {ends_:.1f} deg\n   ' + '\n   '.join(out))
