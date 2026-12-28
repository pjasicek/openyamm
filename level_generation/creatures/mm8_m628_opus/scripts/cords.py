"""Gate, panel 2 point 11: millimetres of each string's middle line inside each draw finger. cords.py [glb|folder|fin] [first last step]
Every finger part (joints weighted > .9) is taken as a convex body; middle line of a string = middles of its ring sections; the arrow hand has to have left by the release (f27)."""
import sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import ConvexHull
from glbpose import load, Fin
REF = Fin()
FINGERS = [[np.nonzero(REF.W[:, REF.nm.index(f'B_R_Finger{d}{k}')] > .9)[0] for k in ('', '1', '2')] for d in range(5)]
S = REF.fs('Bow.String'); E = np.unique(np.sort(np.concatenate([S[:, [0, 1]], S[:, [1, 2]], S[:, [2, 0]]]), 1), axis=0); LAB = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(len(REF.rest),) * 2), directed=False)[1]; STR = [E[LAB[E[:, 0]] == l] for l in np.unique(LAB[S])]
def lines(v):                                              # points every 1 mm on each middle line: the strings are cut across their length
    out = []
    for e in STR:
        a, b = v[e[:, 0]], v[e[:, 1]]; i = np.unique(e); c = v[i] - v[i].mean(0); ax = np.linalg.svd(c, full_matrices=False)[2][0]; o = v[i].mean(0); ta, tb = (a - o) @ ax, (b - o) @ ax; P = []
        for t in np.arange(min(ta.min(), tb.min()) + .0005, max(ta.max(), tb.max()), .001):
            m = (ta - t) * (tb - t) < 0
            if m.sum() > 2: x = a[m] + (b[m] - a[m]) * ((t - ta[m]) / (tb[m] - ta[m]))[:, None]; P.append((x.min(0) + x.max(0)) / 2)
        out.append(np.array(P))
    return out
def inside(v, hands):                                      # (strings, fingers) mm
    L = lines(v); r = np.zeros((len(L), 5))
    for d, parts in enumerate(hands):
        for i in parts:
            if len(i) < 6: continue
            q = ConvexHull(v[i]).equations; n = [((l @ q[:, :3].T + q[:, 3]).max(1) < -.0005).sum() for l in L]; r[:, d] = np.maximum(r[:, d], n)
    return r
def main():
    m = load(sys.argv[1]) if len(sys.argv) > 1 else REF; a, b, st = (float(x) for x in (sys.argv[2:5] if len(sys.argv) > 4 else (13, 27, 1)))
    if isinstance(m, Fin): hands = FINGERS; back = None
    else:                                                  # the exported vertices are another list: match by rest place
        from scipy.spatial import cKDTree
        back = cKDTree(m.rest).query(REF.rest)[1]; k = np.unique(np.concatenate([S.ravel()] + [i for p in FINGERS for i in p])); assert np.abs(m.rest[back] - REF.rest)[k].max() < 1e-3
    print('mm of string middle inside thumb, index, middle, ring, little; both strings')
    for f in np.arange(a, b + 1e-6, st):
        v = m.pose('Attack', f)[0]; v = v if back is None else v[back]; r = inside(v, FINGERS); print(f'f{f:g}', r[0].astype(int).tolist(), r[1].astype(int).tolist() if len(r) > 1 else '', '' if r.max() < 1 else '<-')
if __name__ == '__main__': main()
