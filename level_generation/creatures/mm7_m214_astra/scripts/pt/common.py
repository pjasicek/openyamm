"""Paint route of the Claude round, shared names. work/frozen: rig.npz, clips.npz, geo_<Head|Body>.npz (v, f rows of the rig, uv per corner with v up, n per corner, part, mat, tri row of the rig's faces, hid never seen);
work/pt: rasters, bakes, painted texels. PT_FROZEN: another folder than work/frozen, to try things before the freeze."""
import os, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[2]; F_ = Path(os.environ.get('PT_FROZEN', P / 'work/frozen')); OUT = Path(os.environ.get('PT_OUT', P / 'work/pt')); OUT.mkdir(exist_ok=True, parents=True); SETS_ = ('Head', 'Body'); SIZE = dict(Head=1024, Body=2048)
nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-20)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def rig(): g = dict(np.load(F_ / 'rig.npz', allow_pickle=True)); g['MT'] = np.array([str(x) for x in g['mats']]); g['PN'] = np.array([str(x) for x in g['parts']]); return g
