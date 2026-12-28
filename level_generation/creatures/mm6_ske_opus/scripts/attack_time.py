"""Clock of arm, chest and blade in the blow (work/attack.json, 'warp', seconds per frame): the same positions, spread so that the blade never turns much more than 30 degrees a frame and shows one more readable place before the hit.
WANT = turn of the blade per frame, scaled so that the draw and the hit stay on their frames; solved by three passes. python3 attack_time.py"""
import json, numpy as np, attack as K
from proxy import IX
from moves import Ro
from scipy.interpolate import PchipInterpolator as Q
WANT = [0, 4, 13, 20, 25, 28, 29, 29, 27, 20, 12, 11, 20, 27, 30, 31, 31, 30, 29, 27, 24, 18, 12, 7]      # frames 0 to 23, 18 = the hit
AFTER = [19., 20., 21., 22., 23., 24.]      # after the hit the clock runs evenly: anything else made the hand stop for a frame on the way back (panel round 2, point 16)
HIT, N = K.HIT, K.N; f = np.arange(N) / 30; dense = np.arange(0, 24, .1) / 30
turn = lambda q: np.r_[0, [np.degrees(Ro.from_matrix(q['R'][i, IX['Sword']] @ q['R'][i - 1, IX['Sword']].T).magnitude()) for i in range(1, N)]]
if __name__ == '__main__':
    c = dict(K.C); c['warp'] = list(f); w = f.copy(); a = np.cumsum(turn(K.attack(c))); L = len(WANT); W = np.array(WANT, float); W[:HIT + 1] *= a[HIT] / W[:HIT + 1].sum(); W[HIT + 1:] *= (a[L] - a[HIT]) / W[HIT + 1:].sum(); goal = np.cumsum(W); print('scaled', W.round(0))
    for k in range(9):
        a = np.cumsum(turn(K.attack(c))); a[:HIT + 1] *= goal[HIT] / a[HIT]; inv = np.interp(goal[:L], a[:L + 3] + 1e-6 * np.arange(L + 3), w[:L + 3]); inv[HIT] = HIT / 30; w[:L] = w[:L] + (inv - w[:L]) * .7; w[0] = 0; w[HIT + 1:HIT + 1 + len(AFTER)] = np.array(AFTER) / 30; w[L + 2:] = f[L + 2:]; w = np.maximum.accumulate(w); w[HIT] = HIT / 30; c['warp'] = [round(float(x), 4) for x in w]
    print('clock, frames', (w[:26] * 30).round(1)); print('turn now', turn(K.attack(c))[:26].round(0)); K.C['warp'] = c['warp']; (K.P / 'work/attack.json').write_text(json.dumps(K.C))
