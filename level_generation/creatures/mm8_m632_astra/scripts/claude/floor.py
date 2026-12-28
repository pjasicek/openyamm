"""Lowest point of body and crossbow against the floor (the sole in the standing pose) over every clip"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pose import *
z0 = skin_pose(pose('Standing', 0))[:, 2].min()
for c, T in lengths.items():
    lo, bo, who = [], [], {}
    for t in np.linspace(0, T, 1 if c == 'Dead' else 31):
        m = pose(c, t); z = skin_pose(m)[:, 2] - z0; b = (bow @ m['Crossbow'][:3, :3].T + m['Crossbow'][:3, 3])[:, 2] - z0; lo.append(z.min()); bo.append(b.min()); k = N[z.argmin()]; who[k] = min(who.get(k, 0), z.min())
    print(c, 'body', round(min(lo), 1), 'to', round(max(lo), 1), {k: round(float(v), 1) for k, v in who.items()}, 'crossbow', round(min(bo), 1))
m = pose('Dead', 0); z = skin_pose(m)[:, 2] - z0; print('corpse', {k: (round(float(z[N == k].min())), round(float(z[N == k].max()))) for k in dict.fromkeys(N)})
