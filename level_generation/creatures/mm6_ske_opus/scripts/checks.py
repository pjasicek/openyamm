"""check(name, solved): clearances and limits of a clip on the stick skeleton, bones as points along their own thickness. One line per finding group; mm and degrees, frame numbers at 30 Hz.
arm = forearm + hand (upper arm only against the skull); blade against every bone but the sword arm's hand and forearm; floor = lowest point of any bone or of the blade."""
import sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts'))
import proxy as X, retarget as T, moves as M, cutlass
from proxy import IX, POS, NAMES
from scipy.spatial import cKDTree
def cloud():
    out = {}
    for V, F, m, j, a in X.mesh() + [((V @ T.SW0.T) + POS[IX['Sword']], F, 3, IX['Sword'], a) for V, F, m, j, a in cutlass.parts]:
        t = V[F]; k = np.array([(1/3, 1/3, 1/3), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (.75, .25, 0), (.25, .75, 0), (0, .75, .25), (0, .25, .75), (.75, 0, .25), (.25, 0, .75)]); out.setdefault(NAMES[j], []).append(np.vstack([V, np.einsum('ka,fac->fkc', k, t).reshape(-1, 3)]))
    return {k: np.vstack(v) for k, v in out.items()}
CL = cloud(); TREE = {}; TOR = ('Hips', 'Spine', 'Spine1', 'Spine2'); SKU = ('Head', 'Jaw', 'Neck'); LEG = [S + q for S in ('Left', 'Right') for q in ('UpLeg', 'Leg', 'Foot', 'ToeBase')]
def pts(q, i, names): return np.vstack([(CL[n] - POS[IX[n]] if n != 'Sword' else (CL[n] - POS[IX[n]]) @ T.SW0) @ q['R'][i, IX[n]].T + q['p'][i, IX[n]] for n in names if n in CL])
def loc(n): return CL[n] - POS[IX[n]] if n != 'Sword' else (CL[n] - POS[IX[n]]) @ T.SW0
def near(q, i, a, b):
    """smallest distance of the bones a to the bones b; every tree is built once, in its own bone's frame"""
    x = pts(q, i, a)[::2]; best = 9.
    for n in b:
        if n not in CL: continue
        if n not in TREE: TREE[n] = cKDTree(loc(n))
        best = min(best, TREE[n].query((x - q['p'][i, IX[n]]) @ q['R'][i, IX[n]], distance_upper_bound=best)[0].min())
    return best
def check(name, q, floor=True):
    n = len(q['R']); G = {'arm R-ribs': (['RightForeArm', 'RightHand'], TOR), 'arm R-skull': (['RightArm', 'RightForeArm', 'RightHand'], ('Head',)), 'arm L-ribs': (['LeftForeArm', 'LeftHand'], TOR), 'arm L-skull': (['LeftArm', 'LeftForeArm', 'LeftHand'], ('Head',)), 'arms-legs': (['LeftForeArm', 'LeftHand', 'RightForeArm', 'RightHand'], LEG), 'blade-body': (['Sword'], TOR + SKU + tuple(LEG) + ('LeftArm', 'LeftForeArm', 'LeftHand', 'RightArm')), 'leg-leg': ([x for x in LEG if x[0] == 'L'], [x for x in LEG if x[0] == 'R'])}; r = {}
    for k, (a, b) in G.items(): d = np.array([near(q, i, a, b) for i in range(n)]); r[k] = f'{k} {d.min() * 1000:.0f} mm at {d.argmin()}' + (' <<' if d.min() < (.010 if 'skull' not in k else .060) else '')
    print(f'{name:9s} ' + ' | '.join(r.values()))
    for s in 'RL':
        w = M.wrist(q, s); b = M.bend(q, s); u_ = b > 28; tw = (w[:, 2] - (180 if s == 'R' else 0) + 180) % 360 - 180; st = np.degrees([np.arccos(np.clip((np.trace(a.T @ c) - 1) / 2, -1, 1)) for a, c in zip(q['R'][:-1, IX[dict(R='Right', L='Left')[s] + 'Hand']], q['R'][1:, IX[dict(R='Right', L='Left')[s] + 'Hand']])])
        el = q['p'][:, IX[dict(R='Right', L='Left')[s] + 'ForeArm']]; sh = q['p'][:, IX[dict(R='Right', L='Left')[s] + 'Arm']]; print(f"          wrist {s}: flex {w[:, 0].min():.0f}..{w[:, 0].max():.0f}  tilt {w[:, 1].min():.0f}..{w[:, 1].max():.0f}  forearm turn (bent elbow only) {tw[u_].min() if u_.any() else 0:.0f}..{tw[u_].max() if u_.any() else 0:.0f} | hand turns at most {st.max():.0f} deg a frame at {st.argmax() + 1} | elbow bend {b.min():.0f}..{b.max():.0f}, above the shoulder in {(el[:, 2] > sh[:, 2] + .01).sum()} frames")
    if floor:
        z = np.array([[pts(q, i, [k for k in CL if k != 'Sword'])[:, 2].min(), pts(q, i, ['Sword'])[:, 2].min()] for i in range(n)]); print(f'          floor: bones {z[:, 0].min() * 1000:.0f} mm at {z[:, 0].argmin()}, highest lowest point {z[:, 0].max() * 1000:.0f} at {z[:, 0].argmax()}; blade {z[:, 1].min() * 1000:.0f} at {z[:, 1].argmin()}'); return z
if __name__ == '__main__':
    import clips; [check(k, q) for k, q in clips.clips().items() if k != 'Dead']
