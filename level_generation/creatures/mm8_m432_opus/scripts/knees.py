"""Which way the knees point: knees.py <clips.npz> [clip ...] [table]. Seen from above, degrees, 0 = towards the victim, + = to his left: the knee off the line from hip to ankle, against its foot (ankle to toe).
Per leg over the clip (Attack: .45-1.25 s): furthest from the foot, wander = largest swing back after a swing one way, turns = changes of direction over 3 degrees, most degrees a frame while the foot stands still, the knee's bend."""
import sys
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; a = sys.argv[1:]; tab = 'table' in a; a = [x for x in a if x != 'table']; c = np.load(a[0]); ix = {str(x): i for i, x in enumerate(np.load(P / 'work/rig.npz')['names'])}
def leg(p, s):
    h, k, n, o = (p[:, ix[f'B_{s}_{x}']] for x in ('Thigh', 'Calf', 'Foot', 'Toe0')); u, v, w = k - h, n - k, n - h; yaw = lambda d: np.degrees(np.unwrap(np.arctan2(d[:, 0], -d[:, 1]))); d = u - w * ((u * w).sum(1) / (w * w).sum(1))[:, None]
    f = np.where(np.linalg.norm((o - n)[:, :2], axis=1) > .10, yaw(o - n), np.nan); return yaw(d), f, np.degrees(np.arccos(np.clip((u * v).sum(1) / np.linalg.norm(u, axis=1) / np.linalg.norm(v, axis=1), -1, 1))), np.linalg.norm(np.diff(o, axis=0), axis=1) * 1000 < 1.5
def swings(x, lim=3.):                                     # turning points of x further apart than lim
    pts = [x[0]]; hi = lo = x[0]; way = 0
    for v in x[1:]:
        hi, lo = max(hi, v), min(lo, v)
        if way <= 0 and v - lo > lim: way = 1; pts.append(lo); hi = v
        elif way >= 0 and hi - v > lim: way = -1; pts.append(hi); lo = v
    pts.append(x[-1]); q = pts[1:-1]; return max(0, len(q) - 1), max([abs(q[i + 1] - q[i]) for i in range(len(q) - 1)], default=0.)
for name in a[1:] or ('Attack', 'Hit', 'Cast', 'Fidget', 'Standing', 'Walking', 'Running', 'Sprint', 'Death'):
    p = c[name + '|p'].astype(float); L = {s: leg(p, s) for s in 'LR'}; r = slice(14, 38) if name == 'Attack' else slice(0, len(p))
    for s in 'LR': k, f, b, still = L[s]; k = k - 360 * np.round(np.nanmedian(k - f) / 360); n, w = swings(k[r]); st = np.abs(np.diff(k))[r.start:r.stop - 1][still[r.start:r.stop - 1]]; print(f'{name:8s} {s} foot {np.nanmedian(f[r]):4.0f} | knee {k[r].min():4.0f}..{k[r].max():4.0f} | off the foot {np.nanmax(np.abs((k - f + 180) % 360 - 180)[r]):3.0f} | turns {n} wander {w:3.0f} | {st.max() if len(st) else 0:4.1f} deg/frame standing | bend {b[r].min():3.0f}..{b[r].max():3.0f}')
    if tab:
        print(' fr    t | L foot knee  bend | R foot knee  bend')
        for i in range(len(p)): print(f'{i:3d} {i / 30:4.2f} | ' + ' | '.join(f'{L[s][1][i]:6.0f} {L[s][0][i]:4.0f} {L[s][2][i]:5.1f}' for s in 'LR'))
