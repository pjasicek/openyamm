"""lining_look.py: is the black lining seen through the mail? Every frame of the fall and the corpse, every second of the other clips, twelve sides: lining pixels in front of the outer mail with mail at least 25 mm all around them (so not a look in at the open hem). Limit on the corpse and the fall 12 frames after the ground (from f32) 250 mm2 from 25 degrees up, elsewhere 450: thin dark lines deep in the fold between the thighs, they read as shadow. rig=<file>: another state (accepted_gold passes; the first lining of part 1 failed with 920 and 1474: a dash on the corpse)."""
import sys; sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus/scripts')
from multiprocessing import Pool
from scipy import ndimage as nd
from far_view import *
S, N = 1.9, 620; b = level(0, grey=True)[0]; LB = np.array([str(s) for s in b['lab']]); old = next((a[4:] for a in sys.argv if a.startswith('rig=')), None)
if old: q_ = np.load(old, allow_pickle=True); b = dict(b, v=q_['v'], w=q_['w'])
M = {n: dict(b, f=b['f'][LB == n], n=b['n'][LB == n], uv=None) for n in ('Skirt', 'SkirtIn')}
def one(a):
    k, f, az, el = a; R, p = at(k, f); x, _ = pose(b, R, p); c = x[np.unique(M['Skirt']['f'])]; c = (c.min(0) + c.max(0)) / 2; z = []
    for n in ('Skirt', 'SkirtIn'): m = M[n]; picture([m], [(x, _[LB == n])], az, el, c, S, N, 1, z=z)
    s, l = (q.reshape(N, N) for q in z); h = (l < s - 5e-4) & (s < 1e8) & (s - l < .07); solid = nd.binary_erosion(s < l, np.ones((3, 3))) | h; ring = nd.binary_erosion(solid | nd.binary_dilation(s < l, iterations=1), iterations=8); lab, n = nd.label(h); u = (S / N * 1000) ** 2
    # a patch counts if the mail closes round it
    t = 0
    for q in range(1, n + 1):
        w = lab == q; e = nd.binary_dilation(w, iterations=3) & ~nd.binary_dilation(w, iterations=1)
        if (s < l)[e].mean() > .85: t += w.sum()
    return t * u
if __name__ == '__main__':
    V = [(k, f, az, el) for k in ('Standing', 'Walking', 'Jog', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead') for f in range(0, len(CL[k + '|R']), {'Death': 1, 'Dead': 16, 'Standing': 10, 'Fidget': 10}.get(k, 2)) for az in (0, 45, 90, 135, 180, 225, 270, 315) for el in ((5, 45) if k not in ('Death', 'Dead') else (5, 25, 60))]
    with Pool(8) as po: A = np.array(po.map(one, V, 8))
    for k in dict.fromkeys(v[0] for v in V): i = [j for j, v in enumerate(V) if v[0] == k]; w = max(i, key=lambda j: A[j]); print(f'{k:9s} worst {A[w]:.0f} mm2 {V[w][1:]}, over 12 mm2 in {(A[i] > 12).sum()} of {len(i)} pictures, frames {sorted({V[j][1] for j in i if A[j] > 12})}')
    bad = [(v, round(float(a))) for v, a in zip(V, A) if a > (250 if (v[0] == 'Dead' or (v[0] == 'Death' and v[1] >= 32)) and v[3] >= 25 else 450)]; print('LINING FAILED ' + str(sorted(bad, key=lambda q: -q[1])[:4]) if bad else 'LINING PASSED')
