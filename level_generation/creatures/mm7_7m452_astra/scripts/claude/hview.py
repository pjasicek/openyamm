"""hview.py <out> <cell> <cols> <az:el:x:y:z:size,...> [clay] [file...]: the dense parts in the rest pose"""
from geo import *
import sys
COL = {'Skin': (.36, .43, .22), 'Fleece': (.66, .63, .57), 'Hem': (.66, .63, .57), 'Doublet': (.46, .20, .17), 'Skirt': (.46, .20, .17), 'Lining': (.25, .12, .1), 'Belt': (.42, .29, .07), 'Buckle': (.8, .62, .35), 'Hose': (.33, .38, .47), 'Boot': (.36, .25, .15), 'Sole': (.35, .27, .1), 'Cuff': (.30, .19, .11), 'Stud': (.8, .78, .72), 'Lock': (.5, .5, .5), 'Ring': (.7, .5, .3), 'Root': (.5, .5, .5), 'Eye': (.8, .78, .6), 'Haft': (.55, .36, .19), 'Blade': (.45, .44, .43), 'Iron': (.2, .2, .2)}
a = sys.argv[1:]; clay = 'clay' in a; files = [q for q in a[4:] if q != 'clay'] or [str(P / 'work/claude/wear_a.npz')]; V, F_, C_, o = [], [], [], 0
for p in files:
    d = np.load(p)
    for n in sorted({k.split('|')[0] for k in d.files}): f = tri(d[n + '|f']); v = d[n + '|v']; V.append(v); F_.append(f + o); o += len(v); C_.append(np.tile((.55, .55, .55) if clay else next((c for k, c in COL.items() if n.startswith(k)), (.6, .6, .6)), (len(f), 1)))
V, F_, C_ = np.vstack(V), np.vstack(F_), np.vstack(C_); cells = []
for q in a[3].split(','): az, el, x, y, z, s = map(float, q.split(':')); cells.append(view(V, F_, C_, az, el, (x, y, z), s, int(a[1]), wh=.75, cull=True))
sheet(cells, int(a[2]), a[0]); print('PICTURE', a[0])
