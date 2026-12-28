"""film.py <clip> <out> <cols> <res> <frames a:b:step | all> <az,az,...> [size] : strips of a finished clip from work/clips.npz"""
import sys
from strip import *
r = Rig(); c, out, cols, res, fr, az = sys.argv[1:7]; size = float(sys.argv[7]) if len(sys.argv) > 7 else 2.2; o = np.load(P / 'work/clips.npz'); R, p = o[c + '|R'], o[c + '|p']; n = len(R); fr = range(n)[slice(*[int(x) if x else None for x in fr.split(':')])] if fr != 'all' else range(n)
strip(r, R, p[:, 0], fr, out, [(float(a), 6) for a in az.split(',')], int(cols), size=size, res=int(res), wh=1., label=c[:4] + ' ')
