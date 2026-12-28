"""gravity.py <clips> [clip…]: per frame the angle of the topknot's free half and of every skirt panel to straight down, and how high the lowest and the highest point of each lies over the floor (cm)"""
from solve import *
from kit import Rig, clips
b = Rig(P / 'work/claude/rig.npz'); cl = clips(sys.argv[1]); tag = np.empty(len(b.v), object); tag[b.f.ravel()] = np.repeat(b.tag, 3); lk = np.flatnonzero(tag == 'Lock'); t = b.v[lk]; y = t[:, 1]; root = lk[(t[:, 2] > 1.74) & (y < .05)]; tip = lk[t[:, 2] < 1.62]; top = lk[y > .08]; top = top[b.v[top][:, 2] > 1.76]
PJ = ('Front', 'SkirtBack', 'SkirtL', 'SkirtR'); hem = {j: np.flatnonzero((b.w[:, IX[j]] > .6) & (b.v[:, 2] < .85)) for j in PJ}; ang = lambda d: np.degrees(np.arccos(np.clip(-un(d)[2], -1, 1)))
for c in sys.argv[2:] or ('Hit', 'Death', 'Dead'):
    r, p = cl[c]
    for i in range(0, len(r), 2 if c != 'Dead' else 100):
        v = b.skin(r[i], p[i]); print(f'{c:6s} {i:2d} topknot {ang(v[tip].mean(0) - v[top].mean(0)):4.0f} deg from down, z {v[lk][:, 2].min() * 100:4.0f}..{v[lk][:, 2].max() * 100:4.0f} |', ' '.join(f'{j} {ang(v[hem[j]].mean(0) - p[i, IX[j]]):4.0f} z {v[hem[j]][:, 2].mean() * 100:3.0f}' for j in PJ))
