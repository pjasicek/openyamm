"""Gate, panel 3 point 25: millimetres of each cord's middle line inside the bare forearm (radius, ulna: slices of 12 mm taken as convex), every clip, eighth steps, and how near the cord's skin comes.
armcords.py <glb|folder|fin> [clips] ; STEP=.125"""
import os, sys
import numpy as np
from glbpose import load, Fin
from cords import S, STR, lines, REF
from scipy.spatial import ConvexHull, cKDTree
def bones(ref):                                            # slices along each shaft in the rest pose: index lists
    o = []
    for n in ('Bone.radius.L', 'Bone.ulna.L'):
        i = np.unique(ref.fs(n)); q = ref.rest[i]; c = q - q.mean(0); ax = np.linalg.svd(c, full_matrices=False)[2][0]; t = c @ ax; u = np.unique(t.round(3)); rings = []
        for x in u:
            if not rings or x - rings[-1][0] > .009: rings.append([x, x])
            rings[-1][1] = x
        g = [i[(t >= a - .001) & (t <= b + .001)] for a, b in rings]; o += [np.r_[a, b] for a, b in zip(g[:-1], g[1:]) if len(np.r_[a, b]) > 5]
    return o
B = bones(REF); BF = np.unique(np.concatenate([REF.fs('Bone.radius.L'), REF.fs('Bone.ulna.L')]), axis=0); K_ = np.array([(a, b, 4 - a - b) for a in range(5) for b in range(5 - a)]) / 4      # points on every face for the distance
def test(v):
    L = lines(v); w = 0; near = 9
    for i in B:
        q = ConvexHull(v[i], qhull_options='QJ').equations
        for l in L: d = (l @ q[:, :3].T + q[:, 3]).max(1); w = max(w, int((d < -.0003).sum()))
    return w, cKDTree(np.einsum('kc,fcx->fkx', K_, v[BF]).reshape(-1, 3)).query(np.concatenate(L))[0].min() * 1000
def main():
    from glovecoat import edges, pierce
    m = load(sys.argv[1]); st = float(os.environ.get('STEP', .125)); st = 1 if isinstance(m, Fin) else st; back = None; bad = 0; fs_, fb_ = REF.fs('Bow.String'), REF.fs('Bone.radius.L', 'Bone.ulna.L'); es_, eb_ = edges(fs_), edges(fb_)
    if not isinstance(m, Fin): back = cKDTree(m.rest).query(REF.rest)[1]
    for c in sys.argv[2:] or ('Attack', 'Hit', 'Standing', 'Walk', 'Run', 'Fidget', 'Death', 'Dead'):
        r = []
        for f in np.arange(0, m.length(c) + 1e-6, st if c in ('Attack', 'Hit', 'Death', 'Walk', 'Run') else max(st, 1)):
            v = m.pose(c, f)[0]; v = v if back is None else v[back]; r.append((float(f), *test(v), pierce(v, es_, fb_)[0] + pierce(v, eb_, fs_)[0]))
        x = [(a, b) for a, b, *_ in r if b]; y = [(q[0], q[3]) for q in r if q[3]]; k = min(r, key=lambda q: q[2]); bad += len(x) + len(y); print(f'{c:9} samples {len(r)}, cord in bone at', x or 'none', '(mm of cord), skin cuts', y or 'none', f'; nearest middle line {k[2]:.1f} mm at f{k[0]:g}')
    print('GATE', 'ok' if not bad else 'FAILED')
if __name__ == '__main__': main()
