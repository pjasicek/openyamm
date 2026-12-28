"""last_strip.py <out> <clip> <frames a,b,..> <cell> <cols> <view>...: one view over many frames in clay; view = az:el:<joint or x:y:z>:size"""
from solve import *
from kit import Rig, clips, COL
from geo import view, sheet
from PIL import Image, ImageDraw
b, w = Rig(P / 'work/claude/rig.npz'), Rig(P / 'work/claude/bill.npz'); a = sys.argv[1:]; r, p = clips(P / 'work/claude/clips.npz')[a[1]]; js = IX['Sword']; Cc = np.array([COL.get(t, (.6, .6, .6)) for t in list(b.tag) + list(w.tag)]) ** .8; F = np.vstack([b.f, w.f + len(b.v)]); cells = []
for q in a[5:]:
    q = q.split(':')
    for i in map(int, a[2].split(',')):
        V = np.vstack([b.skin(r[i], p[i]), w.v @ r[i, js].T + p[i, js]]); at, s = (p[i, IX[q[2]]], float(q[3])) if len(q) == 4 else (tuple(map(float, q[2:5])), float(q[5])); cells.append(view(V, F, Cc, float(q[0]), float(q[1]), tuple(at), s, int(a[3]), wh=.9, cull=True))
sheet(cells, int(a[4]), a[0]); print('PICTURE', a[0])
