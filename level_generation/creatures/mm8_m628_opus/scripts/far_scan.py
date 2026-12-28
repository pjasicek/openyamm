"""far_scan.py <level> <clip> <first:last:step> <out.png> [az] [size] [off z] [px]: LOD0 above the level, frame by frame, painted"""
import sys
from far_view import *
from multiprocessing import Pool
l, k, F, out = sys.argv[1:5]; az = [float(x) for x in (sys.argv[5] if len(sys.argv) > 5 else '-70').split(',')]; S = float(sys.argv[6]) if len(sys.argv) > 6 else 2.2; oz = float(sys.argv[7]) if len(sys.argv) > 7 else 0; px = int(sys.argv[8]) if len(sys.argv) > 8 else 240
F = list(range(*[int(x) for x in F.split(':')])); at, N, JX, SWJ = poser((k,)); M_ = {'0': level('0'), l: level(l)}
def cell(a):
    v, f, z = a; R, p = at(k, f); c = np.array([p[0][0], p[0][1], (max(p[0][2] - .05, .35) if S > 1.5 else p[0][2]) + oz]); return (enc(np.clip(picture(M_[v], [pose(x, R, p, JX, SWJ) for x in M_[v]], z, 5, c, S, px, 2)[0], 0, 1)) * 255).astype('u1')
if __name__ == '__main__':
    F = [f for f in F if f < N[k]]; j = [(v, f, z) for z in az for v in ('0', l) for f in F]
    with Pool(5) as P_: r = P_.map(cell, j, 1)
    n = len(F); Image.fromarray(np.vstack([np.hstack(r[i:i + n]) for i in range(0, len(r), n)])).save(out); print(out, n, 'frames')
