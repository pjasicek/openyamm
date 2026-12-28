"""Panel 3 points 14 and 28: width of a limb across its own axis in sprite pixels (8.518 mm), in the picture plane. limbwidth.py <glb|folder|fin> ..; front = seen from the front, profile = from the side"""
import sys
import numpy as np
from glbpose import load, Fin
PX = 8.518
def width(v, f, a, b, axes, s):                            # outline width across the line a-b at the shares s of its length
    q = v[:, axes] * 1000; a, b = a[axes] * 1000, b[axes] * 1000; u = (b - a) / np.linalg.norm(b - a); n = np.array([-u[1], u[0]]); L = np.linalg.norm(b - a); t = (q - a) @ u; h = (q - a) @ n; e = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0); o = []
    for x in s: d0, d1 = t[e[:, 0]] - x * L, t[e[:, 1]] - x * L; m = d0 * d1 < 0; y = h[e[m, 0]] + (h[e[m, 1]] - h[e[m, 0]]) * (d0[m] / (d0[m] - d1[m])); o.append(np.ptp(y) / PX if m.any() else np.nan)
    return np.array(o)
def joints(m, c, f):
    if isinstance(m, Fin): d = m.clip(c); return {n: d['p'][int(f), i] for i, n in enumerate(m.nm)}
    return {n: x[:3, 3] for n, x in m.pose(c, f)[1].items()}
if __name__ == '__main__':
    for path in sys.argv[1:]:
        m = load(path); print(path[-40:])
        for c, f in (('Attack', 25), ('Standing', 0)):
            v = m.pose(c, f)[0]; J = joints(m, c, f)
            for nm, parts, a, b, s in (('strapped thigh', ('Breeches.R', 'Band'), 'B_R_Thigh', 'B_R_Calf', (.55, .65, .75, .85, .92)), ('calf', ('Boot.shaft',), 'B_R_Calf', 'B_R_Foot', (.2, .3, .4, .5, .6)), ('left forearm', ('Bone.radius.L', 'Bone.ulna.L'), 'B_L_Forearm', 'B_L_Hand', (.3, .5, .6, .7, .8, .9))):
                print(f'  {c} f{f} {nm:15s}', 'front', width(v, m.fs(*parts), J[a], J[b], [0, 2], s).round(1).tolist(), 'profile', width(v, m.fs(*parts), J[a], J[b], [1, 2], s).round(1).tolist())
