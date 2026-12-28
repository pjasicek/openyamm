"""feet_low.py <clip> <stride>: per frame the lowest point of each boot (mm) and how fast the soles run back against the ground speed (1.00 = planted)."""
import sys
from motion import *
name, st = sys.argv[1], float(sys.argv[2]); c = np.load(P / 'work/clips.npz'); R, p = c[name + '|R'], c[name + '|p']; A = skin(R, p); dm = W.argmax(1); n = len(R); v = st / (n - 1)
for s in 'LR':
    f = np.isin(dm, [ix[f'B_{s}_Foot'], ix[f'B_{s}_Toe0']]); low = A[:, f, 2].min(1) * 1000; k = p[:, ix[f'B_{s}_Toe0'], 1]; print(name, s, 'low mm', low.round().astype(int)); print('   toe joint speed / ground', (np.diff(k) / v).round(2))
