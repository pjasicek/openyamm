"""scrape.py [clip ...]: do the toes scrape forwards when a foot leaves the ground, does a sole carry in the clips on the spot (review panel 1, P5 and P6)? For the gaits: the farthest any point of the foot goes forward over the ground within one frame while it is low (under 13 mm before, under 20 mm after), per foot. For the others: the height of the lowest sole per frame."""
import sys
from motion import *
c = np.load(P / 'work/clips.npz'); PNV = np.array(PARTS)[part]; ST = dict(Walking=1.66, Running=3.05, Sprint=3.95)
for n in sys.argv[1:] or ('Walking', 'Running', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Standing'):
    R, p = c[n + '|R'], c[n + '|p']; N = len(R); lo = {}
    for s in 'LR':
        m = np.isin(PNV, ('Boots', 'Toes', 'ToeClaws')) & (V[:, 0] * (1 if s == 'L' else -1) > 0) & (V[:, 2] < .08); x = skin(R, p, m); lo[s] = x[..., 2].min(1) * 1e3
        if n in ST:
            fw = -np.diff(x[..., 1], axis=0) + ST[n] / (N - 1); z0, z1 = x[:-1, :, 2] * 1e3, x[1:, :, 2] * 1e3; k = (z0 < 13) & (z1 < 20); d = np.where(k, fw * 1e3, 0); b = d.max(1); q = [(int(f), int(b[f]), round(float(z0[f, d[f].argmax()]), 1), round(float(z1[f, d[f].argmax()]), 1)) for f in np.flatnonzero(b > 25)]; print(n, s, 'forward mm in a frame while low (frame, mm, height before, after):', q, '| lowest', lo[s].round().astype(int).tolist())
    if n not in ST: w = np.minimum(lo['L'], lo['R']); print(n, 'lowest sole of the two: most mm', w.max().round(1), 'at f', int(w.argmax()), '; frames over 2 mm', np.flatnonzero(w > 2).tolist(), '; L', lo['L'].round().astype(int).tolist(), 'R', lo['R'].round().astype(int).tolist())
