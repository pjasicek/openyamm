"""end_search.py: finds the numbers of clip_attack_end.py: smallest joint steps with the wrist inside its limits, then clear of the body. Prints the best vector."""
import sys, os
from scipy.optimize import differential_evolution
src = (P0 := __import__('pathlib').Path(__file__).resolve().parent) / 'clips.py'; sys.argv[1:] = ['Attack']; os.environ['CLIP_OUT'] = 'tmp/none'
import numpy as np, pathlib
code = (P0 / 'clip_attack.py').read_text().split("exec((P / 'scripts/clip_attack_end.py')")[0]; T_ = P0 / 'clips.py'; body = T_.read_text().split("exec((P / 'scripts/clips_set.py')")[0]; exec(compile(body, 'clips.py', 'exec'))
st = (P / 'scripts/clips_set.py').read_text().split("if W_('Walk2')")[0]; exec(compile(st, 'clips_set.py', 'exec')); exec(compile(code, 'clip_attack.py', 'exec')); exec(compile((P / 'scripts/clip_attack_end.py').read_text().split('QE = ')[0], 'end', 'exec'))
J3 = [ix['B_R_' + x] for x in ('UpperArm', 'Forearm', 'Hand')]
def steps(Q): M = Q[F0:, J3]; T2 = M[:-1].transpose(0, 1, 3, 2) @ M[1:]; return np.degrees(np.arccos(np.clip((np.trace(T2, axis1=2, axis2=3) - 1) / 2, -1, 1)))
def cost(q, say=False):
    Q = ending(q); s = steps(Q); b, c, ro = (x[F0:] for x in bend_of(Q, 'R')); lim = np.array([11, 13, 15.])[None]; over = np.maximum(s - lim, 0); wr = np.maximum(np.abs(b) - 42, 0).max() / 10 + np.maximum(np.abs(c) - 36, 0).max() / 10 + np.maximum(np.abs(ro) - 55, 0).max() / 20
    KI = GR.in_hand(Q, r.fk(Q, rootA)); _, _, _, KS, KSp = ending(q, True); w_ = range(int(round(q[0])) - 1, int(round(q[1])) + 1); mis = max(np.degrees(np.linalg.norm(Ro.from_matrix(KI[0][f].T @ KS[f]).as_rotvec())) for f in w_); slip = max(1000 * np.linalg.norm(KI[1][f] - KSp[f]) for f in w_); tilt = 0.
    d2 = np.linalg.norm(np.diff(Q[F0:, J3], n=2, axis=0), axis=(2, 3)).max()
    if say: print('steps max upper/fore/hand', s.max(0).round(1), 'at', s.argmax(0) + F0 + 1, 'wrist', b.min().round(), b.max().round(), c.min().round(), c.max().round(), 'roll', ro.min().round(), ro.max().round(), 'knife off at the letting go deg', mis.round(1), 'point', tilt, 'mm', slip.round(1)); print(s.round(0).astype(int).T)
    return (over ** 1.3).sum() / 6 + s.max(0).sum() / 40 + wr * 2 + max(mis - 30, 0) / 5 + max(tilt - 10, 0) / 4 + max(slip - 8, 0) / 5 + d2
if __name__ == '__main__':
    bd = [(25.5, 28.4), (30.6, 33.4), (45, 75), (-45, 0), (30, 60), (-45, 5), (-50, 20), (15, 24), (-.08, .0), (-.08, .0), (-.03, .04), (36, 38), (1., 1.8)]
    z = differential_evolution(cost, bd, maxiter=70, popsize=8, seed=3, tol=1e-6, x0=[27.735, 31.859, 45.825, -11.721, 40.013, -33.669, 8.115, 15.004, -.033, 0, -.004, 37.99, 1.0]); print('cost', z.fun); print('Q =', z.x.round(3).tolist()); cost(z.x, True)
