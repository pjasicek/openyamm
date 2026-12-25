"""bodycheck.py <clip ...> [v]: arm spin against swing, hand speed and the order of hips, chest, arm on work/clips_body.npz (before the hanging parts are simulated); same measures as motion.py."""
import sys
from anim import *
C = np.load(P / 'work/clips_body.npz'); K = 1 / 1.663 * 1.70; H = 1.5; an = lambda A, B: Ro.from_matrix(B @ A.T).as_rotvec(degrees=True)
for c in [x for x in sys.argv[1:] if x != 'v']:
    R, p, t = C[c + '|R'], C[c + '|p'], C[c + '|s']; n = len(t); q = lambda x: p[:, ix[x]]; f = np.diff(t) * 30; sp = lambda x: np.linalg.norm(np.diff(q(x), axis=0), axis=1) * 30 / f * K / H; w = lambda x: np.array([np.linalg.norm(an(R[i, ix[x]], R[i + 1, ix[x]])) for i in range(n - 1)])
    for s in 'RL':
        ax = unit(q(f'B_{s}_Forearm') - q(f'B_{s}_UpperArm')); o = []
        for i in range(n - 1): v = an(R[i, ix[f'B_{s}_UpperArm']], R[i + 1, ix[f'B_{s}_UpperArm']]) / f[i]; a = v @ ax[i]; o.append((a, np.sqrt(max(v @ v - a * a, 0))))
        o = np.array(o); bad = [(round(float(t[i + 1]), 2), round(o[i, 0]), round(o[i, 1])) for i in range(n - 1) if abs(o[i, 0]) > 8 and abs(o[i, 0]) > o[i, 1]]; print(c, s, 'spin max', np.abs(o[:, 0]).max().round(1), 'over swing', bad, 'hand top', sp(f'B_{s}_Hand').max().round(2), 'heights/s at', t[sp(f'B_{s}_Hand').argmax() + 1].round(2))
        if 'v' in sys.argv: print('   spin/swing', ' '.join(f'{t[i + 1]:.2f}:{o[i, 0]:.0f}/{o[i, 1]:.0f}' for i in range(n - 1))); print('   hand', sp(f'B_{s}_Hand').round(1).tolist())
    if 'v' in sys.argv: print('   turning deg/frame: pelvis', w('B_Pelvis').round().astype(int).tolist(), '\n   chest', w('B_Spine1').round().astype(int).tolist(), '\n   pelvis speed', sp('B_Pelvis').round(1).tolist())
