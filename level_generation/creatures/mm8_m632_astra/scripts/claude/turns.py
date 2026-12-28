"""Turn per 1/60 s of every forearm, upper arm, hand and shin over all clips, from the poses (forearm_turn.py does the forearm on the packed model). turns.py [clip ...]; limit for the forearms in the gaits: 16 degrees"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from pose import *
def rows(clips=None):
    for c in clips or lengths:
        ts = np.arange(0, lengths[c] + 1e-6, 1 / 60); M = [raw(c, t) for t in ts]; out = []
        for side in 'LR':
            for a_, b_ in (('UpperArm', 'Forearm'), ('Forearm', 'Wrist')):
                d = a([unit(m[f'B_{side}_{b_}'][:3, 3] - m[f'B_{side}_{a_}'][:3, 3]) for m in M]); g = np.degrees(np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1))); i = g.argmax(); out.append((side + ' ' + a_, g[i], ts[i]))
            R = [m[f'B_{side}_Hand'][:3, :3] for m in M]; g = a([np.degrees(np.arccos(np.clip((np.trace(p.T @ q) - 1) / 2, -1, 1))) for p, q in zip(R, R[1:])]); i = g.argmax(); out.append((side + ' Hand', g[i], ts[i]))
        yield c, out
if __name__ == '__main__':
    for c, o in rows(sys.argv[1:]): print(f'{c:9s}', ' | '.join(f'{k} {g:4.1f} at {t:.2f}' for k, g, t in o))
