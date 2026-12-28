"""Rig meshes (npz with v, f, w, mat, mats, names, pos, R, parent) and clips (r, p per frame and joint, Blender axes, metres) in numpy."""
import sys, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(P / 'scripts'))
import fast
W_ = P / 'work'
class Rig:
    def __init__(s, path):
        g = np.load(path, allow_pickle=False); s.v, s.f, s.w = g['v'].astype(float), g['f'].astype(int), g['w'].astype(float); s.mat, s.mats = g['mat'], [str(x) for x in g['mats']]; s.names = [str(x) for x in g['names']]; s.pos, s.R, s.parent = g['pos'].astype(float), g['R'].astype(float), g['parent'].astype(int); s.i = {n: k for k, n in enumerate(s.names)}
        s.tag = np.array(s.mats)[s.mat]
    def skin(s, r, p, v=None, w=None):
        v = s.v if v is None else v; w = s.w if w is None else w; M = r @ s.R.transpose(0, 2, 1); d = p - np.einsum('jab,jb->ja', M, s.pos); return np.einsum('vab,vb->va', (w @ M.reshape(len(M), 9)).reshape(-1, 3, 3), v) + w @ d
COL = {'Skin': (.33, .42, .19), 'PalmL': (.33, .42, .19), 'PalmR': (.33, .42, .19), 'Fleece': (.62, .6, .55), 'Hem': (.62, .6, .55), 'Doublet': (.4, .17, .15), 'Panels': (.4, .17, .15), 'Belt': (.35, .24, .06), 'Buckle': (.75, .6, .35), 'Hose': (.25, .31, .42), 'Boot': (.24, .16, .1), 'Instep': (.24, .16, .1), 'Sole': (.4, .3, .1), 'CuffL': (.24, .16, .1), 'CuffR': (.24, .16, .1), 'Lock': (.45, .45, .45), 'Haft': (.5, .32, .16), 'Hook': (.4, .4, .41), 'Bands': (.12, .12, .12), 'Skirt': (.4, .17, .15), 'Lining': (.25, .1, .09), 'FleeceL': (.62, .6, .55), 'FleeceR': (.62, .6, .55), 'BootL': (.24, .16, .1), 'BootR': (.24, .16, .1), 'SoleL': (.4, .3, .1), 'SoleR': (.4, .3, .1), 'StudL': (.75, .73, .66), 'StudR': (.75, .73, .66), 'Ring': (.6, .42, .22), 'Root': (.45, .45, .45), 'Eye': (.75, .72, .5), 'Blade': (.4, .4, .41), 'Iron': (.12, .12, .12)}
def colours(rig, clay=False): return np.array([(.42, .42, .42) if clay else COL.get(m, (.6, .6, .6)) for m in rig.mats])[rig.mat]
def clips(path): g = np.load(path); return {k[:-2]: (g[k].astype(float), g[k[:-2] + '|p'].astype(float)) for k in g.files if k.endswith('|R')}
