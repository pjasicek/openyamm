"""Where the bow arm crosses the string's plane: side.py <clip>: per frame the forearm's sideways place (mm, + his left) and height at the string's depth, in the bow's frame, and the bow's turn in the hand."""
import sys
from motion import *
c = np.load(P / f'work/clip_{sys.argv[1]}.npz'); R, p = c['R'], c['p']; e, h, b = ix['B_L_Forearm'], ix['B_L_Hand'], ix['Bow']; u = ix['B_L_UpperArm']; nk = ix['Nock']; o = []
for f in range(len(R)):
    q = lambda j: R[f, b].T @ (p[f, j] - p[f, b]); E, H, S = q(e), q(h), q(u); y = q(nk)[1]; A, B = (E, H) if E[1] > y else (S, E); t = (y - B[1]) / (A[1] - B[1] + 1e-9); x = B + (A - B) * t; o.append(f"{f}:{'fore' if E[1] > y else 'upper'} x{x[0]*1000:.0f} z{x[2]*1000:.0f}")
print('  '.join(o))
