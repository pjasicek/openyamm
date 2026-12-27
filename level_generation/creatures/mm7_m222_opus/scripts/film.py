"""Posed game mesh as strips: python film.py <npz> <clip,clip..> [azimuths] [columns] [frame,frame..] -> work/clay/film.png. The scimitar goes with her right hand, or along its own path ('<clip>|S')."""
import sys
import numpy as np
import fast, gear, headgear, preview, sword
from mh import *
r = np.load(P / 'work/rig.npz'); V, F, Wt, H = r['V'], r['F'], r['W'], r['head']; COL = {**preview.COL, **gear.COL, **headgear.COL}; COL['cuffs'] = (.23, .11, .05); PTS = np.array([str(p) for p in r['parts']])[r['part']]; col = np.array([COL[p] for p in PTS[F[:, 0]]])
K_ = preview.Skin(); EY = r['eye'] == 1; SKIN_ = PTS[F[:, 0]] == 'head'; import clay_paint; PAINT = clay_paint.Paint(K_); FACE = clay_paint.Face(PAINT, V, F, col, EY, SKIN_)      # eyes, brows and lips as marks on the clay
SV, SF, SC = sword.mesh(False); TIP = sword.tip()
def pose(R, p): return np.einsum('vj,jab,vjb->va', Wt, R, V[:, None] - H[None], optimize=True) + Wt @ p
def sword_at(G, M): return G + SV @ M.T
def sword_frame(c, k, f):
    """Place of the grip's middle and the sword's axes (x edge, y out of the palm, z blade) in frame f."""
    from motion import SD, IX, SWORD
    if k + '|S' in c: return c[k + '|S'][f][:, 3], c[k + '|S'][f][:, :3]
    q = SD['R']; j = IX['B_R_Hand']; R, p = c[k + '|R'][f][j], c[k + '|p'][f][j]; return p + R @ (q['C'] - q['w']), R @ SWORD
def full(c, k, f): return scene_(pose(c[k + '|R'][f], c[k + '|p'][f]), sword_at(*sword_frame(c, k, f)))
def scene_(v, s):
    """Posed body with the marks of the face, and the scimitar: points, triangles, colours."""
    x, f, cl, n = FACE(v); g = np.vstack([f, SF + len(x)]).view(fast.Faces); g.N = np.vstack([n, fast.vnormals(s, SF)]); return np.vstack([x, s]), g, np.vstack([cl, SC])
if __name__ == '__main__':
    c = dict(np.load(P / 'work' / sys.argv[1])); az = [float(a) for a in (sys.argv[3] if len(sys.argv) > 3 else '35').split(',')]; nc = int(sys.argv[4]) if len(sys.argv) > 4 else 8; rows = []
    for k in sys.argv[2].split(','):
        n = len(c[k + '|R']); fr = [int(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else [round(i * (n - 1) / (nc - 1)) for i in range(nc)]; X = [full(c, k, f) for f in fr]; px = 2720 // len(fr)
        for a in az: rows.append([fast.draw(*x, a, 5, (c[k + '|p'][0][0][0], c[k + '|p'][0][0][1], .95), 2.35, px, 2) for x in X])
    fast.save(rows, P / 'work/clay/film.png')
