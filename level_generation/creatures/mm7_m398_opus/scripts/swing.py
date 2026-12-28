"""swing.py: the way of a boot through the air in a gait. even(): between two footprints ankle, boot pitch, heading and knee run on one curve each, leaving with the speed the ground had and landing with it: one acceleration, one braking.
The donor still says how high the foot is lifted and how far the heel comes up. As a program: swing.py -> table and verdict (steps of the toe over the ground, steps of the pitch) for the three gaits."""
import sys
import numpy as np
import plant
from scipy.optimize import lsq_linear
def quint(u, w, a, b, va, vb):
    """a at u=0, b at u=1, speeds va, vb per frame, no acceleration at either end; w frames long."""
    u = u[:, None]; d = b - a; A, B = va * w, vb * w; u3, u4, u5 = u ** 3, u ** 4, u ** 5; return a + A * u + (10 * d - 6 * A - 4 * B) * u3 + (-15 * d + 8 * A + 7 * B) * u4 + (6 * d - 3 * A - 3 * B) * u5
bump = lambda u, k=1.: (lambda s: (s * (1 - s)) ** 2 * 16)(u ** k)
def pitch(Q): f = Q @ [0, -1., 0]; return np.arctan2(-f[:, 2], -f[:, 1])
def even(feet, name, R, root, plan, high=None):
    n = len(R); m = n - 1; ix, BR = feet.ix, feet.BR; p = feet.fk(R, root); R = R.copy()
    for k, L in plan.items():
        F, O = ix[f'B_{k}_Foot'], ix[f'B_{k}_Toe0']; (f0, f1), = [c[:2] for c in L]; e = f0 + m; w = e - f1; q = np.arange(f1 + 1, e); x = q % m; u = (q - f1) / w; i1, i0 = f1 % m, f0 % m; h1, h0 = (f1 - 1) % m, (f0 + 1) % m
        A = p[:, F].copy(); QF = R[:, F] @ BR[F].T; QT = R[:, O] @ BR[O].T; pt = np.unwrap(pitch(QF[np.arange(f1 - 1, e + 2) % m])); yw = feet.foot(R, k)[1]; sd = feet.side(R, root, k); a = quint(u, w, A[i1], A[i0], A[i1] - A[h1], A[h0] - A[i0]); d = A[x] - a
        up = bump(u, .8); a[:, 2] += up * max(0, (up @ d[:, 2]) / (up @ up)); a[:, 0] += bump(u) * np.median(d[:, 0]) * .7; py = pt[2:2 + len(q)]; ph = quint(u, w, *(np.array([v]) for v in (pt[1], pt[2 + len(q)], pt[1] - pt[0], pt[3 + len(q)] - pt[2 + len(q)])))[:, 0]; b1 = bump(u, .75); ph += b1 * max(0, b1 @ (py - ph) / (b1 @ b1))
        s_ = u * u * (3 - 2 * u); lerp = lambda a_, b_: a_ + s_ * ((b_ - a_ + np.pi) % (2 * np.pi) - np.pi); A[x] = a; QF[x] = plant.rz(lerp(yw[i1], yw[i0])) @ plant.rx(ph); t1, t0 = (pitch(QF[[j]].transpose(0, 2, 1) @ QT[[j]])[0] for j in (i1, i0)); QT[x] = QF[x] @ plant.rx(t1 * np.clip(1 - u / .35, 0, 1) ** 2 + t0 * np.clip((u - .65) / .35, 0, 1) ** 2); sd[x] = lerp(sd[i1], sd[i0]); A[-1], QF[-1], QT[-1], sd[-1] = A[0], QF[0], QT[0], sd[0]
        R, over = feet.ik(R, root, k, A, QF, QT, 0., sd); print('swing', name, k, 'frames', w - 1, 'leg too short mm', (over * 1000).max().round(1))
    R[-1] = R[0]; return R, root
if __name__ == '__main__':
    import motion; from motion import *
    import os; c = np.load(P / os.environ.get('CLIPS', 'work/clips.npz')); bad = 0
    ST = dict(Walking=(1.50, dict(L=(14, 29), R=(1, 16))), Running=(2.30, dict(L=(6, 11), R=(16, 21))), Sprint=(3.00, dict(L=(5, 8), R=(13, 16))))
    for k, (stride, pl) in ST.items():
        R, p = c[k + '|R'], c[k + '|p']; m = len(R) - 1
        for s, (a, b) in pl.items():
            j, f = ix[f'B_{s}_Toe0'], ix[f'B_{s}_Foot']; q = np.arange(b, a + m + 1); T = p[q % m, j] - np.outer(q * stride / m, [0, 1., 0]); d = np.linalg.norm(np.diff(T, axis=0), axis=1) * 1000; ph = np.degrees(np.unwrap(pitch(R[q % m, f] @ BR[f].T))); dp = np.diff(ph); r = d.argmax(); jag = max([max(0, d[i] - d[i + 1]) for i in range(r)] + [max(0, d[i + 1] - d[i]) for i in range(r, len(d) - 1)] + [0]); ddp = np.abs(np.diff(dp)).max(); worst = np.abs(dp).max(); no = jag > 25 or worst > 34 or ddp > 20; bad += no
            print('FAIL' if no else 'ok  ', k, s, 'toe steps mm', d.round().astype(int).tolist(), 'pitch steps', dp.round().astype(int).tolist(), f'wrong way {jag:.0f} mm, most pitch {worst:.0f}, most change of it {ddp:.0f}')
    print('SWING', 'FAIL' if bad else 'PASS')
