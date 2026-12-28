"""rock_rise.py: Z1 of panel 3, the last step of the motion (after mouth.py): the rock pushes out of the ground over f3 to f6 of the Attack instead of appearing at f6. Only the node Boulder: place and turn of f3 to f5, and the scale switch at f3.
It keeps the turn and the place of f6 and only rises; from f6 on nothing changes. TOP: height of its top over the ground in game mm at f3, f4, f5."""
import os, sys, numpy as np; from pathlib import Path
P = Path(__file__).resolve().parents[1]; K = float((P / 'work/scale.txt').read_text()); TOP = [float(x) for x in os.environ.get('TOP', '-150,95,275').split(',')]; v = np.load(P / 'work/panel/geo_Rock.npz')['v']
for d in ('fixed', 'panel'):
    f = P / f'work/{d}/clips.npz'; c = dict(np.load(f)); j = [str(x) for x in np.load(P / f'work/{d}/rig.npz')['names']].index('Boulder'); old = {k: a.copy() for k, a in c.items()}; R, p, s = c['Attack|R'], c['Attack|p'], c['Attack|vis']; h = (v @ R[6, j].T)[:, 2].max()
    for i, t in zip((3, 4, 5), TOP): R[i, j] = R[6, j]; p[i, j] = p[6, j]; p[i, j, 2] = t / 1000 / K - h
    s[3:6] = 1; np.savez(P / 'work/tmp/clips_rock.npz', **c); os.replace(P / 'work/tmp/clips_rock.npz', f)
    for k in c:
        q = np.argwhere(old[k] != c[k])
        if len(q): print(d, k, 'frames', sorted(set(q[:, 0].tolist())), 'joints', sorted(set(q[:, 1].tolist())) if q.shape[1] > 1 else '-', '(Boulder is', j, ')')
    print(d, 'top f3-f9 mm', [round(float(((v @ R[i, j].T + p[i, j]) * K * 1e3)[:, 2].max())) for i in range(3, 10)])
