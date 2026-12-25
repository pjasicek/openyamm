"""The whole figure in the bind pose: detailed (figure_1) and the parts at game resolution (figure_0). python preview.py [hi|lo|both] -> work/clay/figure_*.png"""
import sys
import numpy as np
import dress, fast, gear
from shapes import *
SKIN = (.50, .36, .28); GREEN = (.07, .26, .07); MAIL = (.31, .31, .35)
COL = {'head': SKIN, 'belly': SKIN, 'arm_L': SKIN, 'arm_R': SKIN, 'thigh': SKIN, 'collar': GREEN, 'sash': GREEN, 'rag': GREEN, 'mail': MAIL, 'trunks': MAIL, 'wrap': (.04, .04, .12), 'glove': (.17, .07, .035)}
HEM = {'mail': (.0032, .030), 'trunks': (.0032, .014), 'collar': (.0024, .010), 'sash': (.0022, .012), 'rag': (.0022, .012), 'wrap': (.0020, .006)}
def iris(K, v, f):
    """Eye colours by the distance from the middle of the iris: pupil, grey-blue iris with a dark edge, white."""
    p = v[f].mean(1); r = np.hypot(np.abs(p[:, 0]) - K.eye[0], p[:, 2] - K.eye[2]); return np.where((r < .0023)[:, None], [.01, .01, .012], np.where((r < .0050)[:, None], [.10, .17, .24], np.where((r < .0059)[:, None], [.03, .05, .07], [.58, .56, .52])))
def scene(K, G, hi, head=True):
    o = dress.shells(K, hi); P_ = {}
    for k, m in o.items():
        if k in HEM: X, N, W, F = dress.hem(m.X, m.N, m.W, m.F, *HEM[k], m.off)
        else: X, F = m.X, m.F
        P_[k] = (X, F)
    P_.update({k: (v, tri(f)) for k, (v, f) in gear.all_(K, G, hi).items()}); C = {**COL, **gear.COL}
    if head:
        import headgear; P_.update({k: (v, tri(f)) for k, (v, f) in headgear.all_(K, G, hi).items()}); C.update(headgear.COL)
    V, F, c, n = [], [], [], 0
    for k, (v, f) in P_.items(): V.append(v); F.append(f + n); c.append(iris(K, v, f) if k == 'eyes' else np.tile(C[k], (len(f), 1))); n += len(v)
    return np.vstack(V), np.vstack(F), np.vstack(c), {k: len(f) for k, (v, f) in P_.items()}
if __name__ == '__main__':
    K = Skin(); G = gear.Dressed(K); w = sys.argv[1] if len(sys.argv) > 1 else 'both'; hd = (P / 'scripts/headgear.py').exists() and 'nohead' not in sys.argv
    for hi in ([1] if w == 'hi' else [0] if w == 'lo' else [1, 0]):
        V, F, c, cnt = scene(K, G, hi, hd); print(hi, cnt); d = lambda az, at, sz, r=1000, el=0: fast.draw(V, F, c, az, el, at, sz, r, 2 if hi else 1)
        fast.save([[d(a, (0, 0, .87), 1.82)[:, 140:860] for a in (0, -40, 180)]], P / f'work/clay/figure_{hi}.png'); fast.save([[d(0, (0, 0, 1.2), .62, 900), d(-60, (0, 0, 1.2), .62, 900), d(180, (0, 0, 1.2), .62, 900)], [d(0, (0, 0, .74), .62, 900), d(-60, (0, 0, .74), .62, 900), d(90, (0, 0, .30), .62, 900)]], P / f'work/clay/figure_{hi}_near.png')
