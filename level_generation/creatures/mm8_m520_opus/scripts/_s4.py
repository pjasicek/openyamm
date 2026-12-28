"""spin.py [clip]: spin and swing of both upper arms and forearms, degrees over 0.1 s as opus_wave/motion_trace/scan.py counts them, straight from work/before4/clips_body.npz (fast loop for clip_attack.py)"""
import sys
from geo import *
c = np.load(P / 'work/before4/clips_body.npz'); g = np.load(P / 'work/rig.npz', allow_pickle=True); N = [str(x) for x in g['names']]; clip = sys.argv[1] if len(sys.argv) > 1 else 'Attack'; R, p = c[clip + '|R'], c[clip + '|p']
for s in 'LR':
    for a, b in (('UpperArm', 'Forearm'), ('Forearm', 'Hand')):
        i, j = N.index(f'B_{s}_{a}'), N.index(f'B_{s}_{b}'); ax = p[:, j] - p[:, i]; ax /= np.linalg.norm(ax, axis=1)[:, None]; o = []
        for f in range(len(R) - 1): D = R[f + 1, i] @ R[f, i].T; w = np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]]) / 2; l = np.linalg.norm(w); an = np.degrees(np.arctan2(l, (np.trace(D) - 1) / 2)); w = w / (l + 1e-9); o.append((an * (w @ ax[f]), an * np.sqrt(max(0, 1 - (w @ ax[f]) ** 2))))
        o = np.array(o); r3 = lambda x: np.convolve(x, np.ones(3), 'valid'); k, w = np.abs(r3(o[:, 0])), r3(o[:, 1]); bad = [(int(x), round(float(k[x])), round(float(w[x]))) for x in np.nonzero((k > 35) & (k > w))[0]]; print(s, a, 'most', round(float(k.max())), 'at frame', int(k.argmax()), 'swing', round(float(w[k.argmax()])), 'over the limit', bad); print('   spin per frame 11..26', o[11:27, 0].round().astype(int).tolist(), 'swing', o[11:27, 1].round().astype(int).tolist())
