"""Posed game mesh as strips: python film.py <npz> <clip,clip..> [azimuths] [columns] [frame,frame..] -> work/clay/film.png. The spear is drawn when the clip has its path."""
import sys
import numpy as np
import fast, gear, headgear
from mh import *
from shapes import tri, brief, split
r = np.load(P / 'work/rig.npz'); V, F, Wt, H = r['V'], r['F'], r['W'], r['head']; COL = {'skin': (.50, .36, .28), **headgear.COL, **gear.COL}; col = np.array([COL[str(p)] for p in r['parts']])[r['part'][F[:, 0]]]; col[r['eye'] == 1] = .7
PTS = np.array([str(p) for p in r['parts']])[r['part']]; _arm = np.array([any(q in str(n) for q in ('Arm', 'Forearm', 'Hand', 'Finger')) for n in r['joints']]); _d = np.where((PTS == 'skin') & (Wt[:, _arm].sum(1) < .3), brief(V), -.05); _d = np.where(np.abs(_d) < 1e-5, 1e-5, _d); CUT, FS, _src = split(F, _d); CS = col[_src].copy(); _dc = np.r_[_d, np.zeros(len(CUT))]; CS[_dc[FS].sum(1) > 0] = COL['cloth']; _lf = PTS[F[_src][:, 0]] == 'twigs'; LV = np.unique(FS[_lf]); _m = np.zeros(len(V) + len(CUT), int); _m[LV] = len(V) + len(CUT) + np.arange(len(LV)); FS = np.vstack([FS, _m[FS[_lf][:, ::-1]]]); CS = np.vstack([CS, CS[_lf]]); CA = CUT[:, 0].astype(int); CB = CUT[:, 1].astype(int); CT = CUT[:, 2:]
def spear_mesh():
    vs, fs, cs, m = [], [], [], 0
    for (v, f), c in zip(gear.spear(False), ('shaft', 'lash', 'blade')): f = tri(f); vs.append(v); fs.append(f + m); cs.append(np.tile(COL[c], (len(f), 1))); m += len(v)
    return np.vstack(vs), np.vstack(fs), np.vstack(cs)
SV, SF, SC = spear_mesh(); HOLD = -.10
def pose(R, p): return np.einsum('vj,jab,vjb->va', Wt, R, V[:, None] - H[None]) + Wt @ p
def spear_at(G, Rs): return G + (SV - [0, 0, HOLD]) @ Rs.T
def spear_turn(R, j, bind): return R[:, j] @ bind
def full(c, k, f):
    v = pose(c[k + '|R'][f], c[k + '|p'][f])
    v = np.vstack([v, v[CA] * (1 - CT) + v[CB] * CT, v[LV]])
    if k + '|G' not in c and k + '|S' not in c: return v, FS, CS
    return np.vstack([v, spear_at(*spear_frame(c, k, f))]), np.vstack([FS, SF + len(v)]), np.vstack([CS, SC])
def spear_frame(c, k, f):
    """The spear is fixed in the left hand (its z axis along the grip's direction towards the blade, its edge away from the palm), except where a clip carries its own path ('|S')."""
    from motion import SD, IX, nrm
    if k + '|S' in c: return c[k + '|S'][f][:, 3], c[k + '|S'][f][:, :3]
    q = SD['L']; j = IX['B_L_Hand']; R, p = c[k + '|R'][f][j], c[k + '|p'][f][j]; z = q['d']; y = nrm(q['pn'] - z * (q['pn'] @ z)); return p + R @ (q['C'] - q['w']), R @ np.stack([np.cross(y, z), y, z], -1)
if __name__ == '__main__':
    c = dict(np.load(P / 'work' / sys.argv[1])); az = [float(a) for a in (sys.argv[3] if len(sys.argv) > 3 else '35').split(',')]; nc = int(sys.argv[4]) if len(sys.argv) > 4 else 8; rows = []
    for k in sys.argv[2].split(','):
        n = len(c[k + '|R']); fr = [int(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else [round(i * (n - 1) / (nc - 1)) for i in range(nc)]; X = [full(c, k, f) for f in fr]; px = 2720 // len(fr)
        for a in az: rows.append([fast.draw(*x, a, 5, (c[k + '|p'][0][0][0], c[k + '|p'][0][0][1], .90), 2.25, px, 2) for x in X])
    fast.save(rows, P / 'work/clay/film.png')
