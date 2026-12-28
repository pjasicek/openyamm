"""Panel 3 point 25: while the cords change sides of the bow arm, does any part of the bow go through the body? Attack at eighth steps, both changes. swapcuts.py <glb> [<glb> ..]"""
import sys
import numpy as np
from glbpose import Model
from glovecoat import edges, pierce
for path in sys.argv[1:]:
    m = Model(path); names = sorted({str(x) for x in m.pn}); bow = [n for n in names if n.startswith('Bow.') and n not in ('Bow.Grip',)]; body = [n for n in names if not n.startswith('Bow') and not n.startswith(('Bone.finger', 'Bone.meta', 'Bone.wrist', 'Sinew.wrist'))]; fb = m.fs(*bow); fo = m.fs(*body); pb = m.pn[[any(p.startswith(q) for q in bow) for p in m.pn]]; po = m.pn[[any(p.startswith(q) for q in body) for p in m.pn]]; print(path); tot = 0
    for f in np.r_[np.arange(2, 6.01, .125), 3.52, 3.54, np.arange(32, 36.01, .125), 33.52, 33.54]:
        v = m.pose('Attack', f)[0]; lo, hi = v[fb].min((0, 1)) - .01, v[fb].max((0, 1)) + .01; near = ((v[fo].max(1) > lo) & (v[fo].min(1) < hi)).all(1); r = {}
        for b in bow:
            x = fb[pb == b]; l2, h2 = v[x].min((0, 1)), v[x].max((0, 1)); k = near & ((v[fo].max(1) > l2) & (v[fo].min(1) < h2)).all(1)
            for o in np.unique(po[k]):
                y = fo[k & (po == o)]; a, c = pierce(v, edges(x), y), pierce(v, edges(y), x)
                if a[0] + c[0]: r[f'{b[4:]} in {o}'] = (a[0] + c[0], round(max(a[1], c[1]), 1))
        if r: tot += 1; print(f'  f{f:g}', r)
    print('  samples with a cut', tot)
