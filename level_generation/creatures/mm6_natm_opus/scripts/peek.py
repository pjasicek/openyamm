"""Quick look at the rest pose, back faces magenta: peek.py [hi|lo]... -> work/tmp/peek_<k>.png; rows: legs, hip, nape and collar"""
import sys
from geo import *
from rast import *
from paint import paint
for k in sys.argv[1:] or ['lo', 'hi']:
    if k == 'lo': m = Mesh.load(P / 'work/low.npz')
    else: m = Mesh.load(P / 'work/gear_hi.npz'); s_ = Mesh.load(P / 'work/skin.npz'); [m.p.__setitem__(n, x) for n, x in s_.p.items()]
    V, F, C, K, o = [], [], [], [], 0
    for n, (v, f, c) in m.p.items():
        if n.startswith('Tassel'): continue
        f = tri(f); V.append(v); F.append(f + o); C.append(np.tile(c, (len(v), 1))); K += [n] * len(f); o += len(v)
    V, F, C = np.vstack(V), np.vstack(F), np.vstack(C); pt = paint(np.array(K)); im = []
    for at, S, el in (((0, 0, .25), .56, 5), ((0, 0, .88), .46, 5), ((0, 0, 1.42), .56, 12)):
        for a in (0, 45, 90, 135, 180): im.append(view(V, F, C, a, el, at, S, 620, cull=True, paint=pt))
    sheet(im, 5, P / f'work/tmp/peek_{k}.png')
