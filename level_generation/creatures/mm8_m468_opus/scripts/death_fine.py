"""death_fine.py <clips in> <clips out> [stage]: panel round 3, last touches on Death only (every other clip is passed on bit by bit). 29 the upper left spine turns evenly into its place over f52-57; 27 the left middle finger lands with its neighbours, f43-49; 28 web, front piece and side panel give way to one another on the ground, f42-57; 25 index and middle finger of the right hand at the side of the throat, f6-10. RIG= rig. Corrections are turns of a joint against its parent, found by the searches in work/tmp/r3 and kept in work/death_fine.json. At the end the last pose goes to Dead."""
import json, os, sys
from geo import *
import rt
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d
r = rt.Rig(P / os.environ.get('RIG', 'work/frozen/rig.npz')); ix, NM, par = r.ix, r.NM, r.par; F = r.g['f']; PT = np.array([str(x) for x in r.g['parts']])[r.g['part']]
def local(R): L = R.copy(); L[:, 1:] = np.einsum('nkba,nkbc->nkac', R[:, par[1:]], R[:, 1:]); return L
def world(L):
    R = L.copy()
    for j in range(1, len(NM)): R[:, j] = R[:, par[j]] @ L[:, j]
    return R
def turned(L, name, w):
    """extra turn (degrees, joint's own axes) per frame"""
    L = L.copy(); L[:, ix[name]] = L[:, ix[name]] @ Ro.from_rotvec(np.radians(w)).as_matrix(); return L
def bump(n, keys):
    """soft weight per frame from (frame, value) keys"""
    a, b = zip(*keys); w = np.interp(np.arange(n), a, b); return w
def even_spine(L, a=51, v=(14, 13.5, 12.3, 10.3, 7.4, 3.5)):
    j = ix['B_L_Web12']; q = Ro.from_matrix(L[a:, j]); s = np.r_[0, np.cumsum(np.degrees((q[1:] * q[:-1].inv()).magnitude()))]; u = np.r_[0, np.cumsum(v)] / np.sum(v) * s[-1]; L = L.copy(); L[a:, j] = Slerp(s, q)(np.clip(u, 0, s[-1])).as_matrix(); return L
def run(C, J, stages):
    R, p = C['Death|R'], C['Death|p']; L = local(R); n = len(R)
    if 29 in stages: L = even_spine(L)
    for a in ('27', '28', '25'):
        if int(a) in stages and a in J:
            for name, l in J[a].items(): w = np.zeros((n, 3)); [w.__setitem__(int(f), v) for f, v in l.items()]; L = turned(L, name, w)
    return L
if __name__ == '__main__':
    C = dict(np.load(sys.argv[1])); J = json.load(open(P / 'work/death_fine.json')) if (P / 'work/death_fine.json').exists() else {}; st = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else [29, 27, 28, 25]; R0 = C['Death|R']; W = world(run(C, J, st)); ch = [j for j in range(len(NM)) if np.abs(W[:, j] - R0[:, j]).max() > 1e-6]; R = R0.copy(); R[:, ch] = W[:, ch].astype(R0.dtype); C['Death|R'] = R; C['Death|p'] = r.fk(R, C['Death|p'][:, 0]).astype(C['Death|p'].dtype)
    for k in 'Rp': C['Dead|' + k] = np.repeat(C['Death|' + k][-1:], 2, 0)
    np.savez(sys.argv[2], **C); print('joints changed', [NM[j] for j in ch], 'frames', np.nonzero(np.abs(R - R0).max((1, 2, 3)) > 1e-6)[0].tolist())
