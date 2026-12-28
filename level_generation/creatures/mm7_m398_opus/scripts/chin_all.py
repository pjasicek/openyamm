"""chin_all.py [yaw limit] [down limit] [clips.npz]: deepest dip (mm) of jaw into the neck rim over EVERY second frame of the clips that let him look, all yaw up to the limit and pitch -15 (up) .. down limit; + = depth, - = air."""
import sys
from motion import *
from scipy.spatial import cKDTree
Y, D = float(sys.argv[1]), float(sys.argv[2]); c = np.load(sys.argv[3] if len(sys.argv) > 3 else P / 'work/clips.npz'); pn = np.array(PARTS)[part]; jaw = np.isin(pn, ['Jaw', 'Teeth.low', 'Skull']); rim = np.array([x.startswith('Rim.neck') for x in pn]); nk, hd = ix['B_Neck'], ix['B_Head']; RAD = 1.95 * .00955 * 1.03
for name in ('Standing', 'Walking', 'Running', 'Sprint', 'Fidget'):
    best = []
    for f in range(0, len(c[name + '|R']), 2):
        p = c[name + '|p'][f]; A = skin(c[name + '|R'][f][None], p[None])[0]; q = A[rim].reshape(-1, 6, 3).mean(1); q = np.concatenate([q + (np.roll(q, -1, 0) - q) * t for t in np.linspace(0, 1, 8, endpoint=False)]); T = cKDTree(q)
        for yaw in np.linspace(-Y, Y, 7):
            for pit in (-15, 0, D):
                M = lambda k: rv(np.array([0, 0, 1.]) * math.radians(yaw * k)) @ rv(np.array([1., 0, 0]) * math.radians(pit * k)); X = (A[jaw] - p[nk]) @ M(.5).T + p[nk]; h = (p[hd] - p[nk]) @ M(.5).T + p[nk]; X = (X - h) @ M(.5).T + h; best.append((round((RAD - T.query(X)[0].min()) * 1000, 1), f, round(yaw), pit))
    best.sort(reverse=True); print(name, best[:4], 'frames over 0:', sorted({b[1] for b in best if b[0] > 0}))
