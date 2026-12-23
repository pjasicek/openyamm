#!/usr/bin/env python3
"""build_rd.py <source.glb> <node> <out.glb> <level:x> with $PICK = <config>:<L*.json>: build_lods.py with the triangles chosen by rd.py; the linings are the reduced outer cloth turned over, on the lining's
own vertices where it has them (same place, same weights, its texture), and a sleeve lining is closed in the arm by a fan, the hem's lining by a fan to the middle of the floor in the robe (dark, as in LOD0). Only the named level changes."""
import json, os, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import rd; import build_lods as b
cfg = pick = rig = near = lad = lid = turn = None; call = [0]


def rim(f): e = [tuple(x) for x in np.r_[f[:, :2], f[:, 1:], f[:, [2, 0]]].tolist()]; s = set(e); return [x for x in e if x[::-1] not in s]


def collapse(points, faces, target, weight=0.0):
    k = call[0]; call[0] += 1; o = rig.off[k]; assert np.abs(rig.X[o:o + len(points)] - points).max() < 5e-5; here = set(rig.L[rig.prim == k].tolist()); out = []
    for x, n in pick.items():
        if x not in here or not n: continue
        q = lad[f'{x}|{n}']; out.append(q - o); lin = cfg['lining'].get(x)
        if not lin: continue
        if turn is not None: q = turn[f'{x}|{n}']; out.append(q - o); print('TURNED', x, len(q)); continue
        for p in [z for z in cfg['lining_parts'][x] if z[0] == 'Z']:
            zf = rig.F[rig.L == p]; zv = np.unique(zf); ov = np.unique(rig.F[rig.L == x]); d, i = cKDTree(rig.X[ov]).query(rig.X[zv]); on = d < 1e-3; to = dict(zip(ov[i[on]].tolist(), zv[on].tolist())); m = np.array([lin == 'all' or any(v in to for v in t) for t in q.tolist()]); back = np.array([[to.get(v, v) for v in t[::-1]] for t in q[m].tolist()], int).reshape(-1, 3); out.append(back - o); r = 0
            shut = cfg.get('closing', {}).get(p); fv = np.unique(rig.F[rig.L == shut]) if shut else zv[~on]
            if lin != 'all' and len(fv):
                apex = int(fv[np.linalg.norm(rig.X[fv] - rig.X[fv].mean(0), axis=1).argmin()]); cuff = {v for e in rim(zf) for v in e}; e = [x_ for x_ in rim(back) if not (x_[0] in cuff and x_[1] in cuff)]; out.append(np.array([(c, a_, apex) for a_, c in e], int).reshape(-1, 3) - o); r = len(e)
            print('LINING', p, len(back), 'fan', r)
    q = np.vstack([x for x in out if len(x)]); print('PRIMITIVE', k, len(q)); return q


def exact(doc, binary, primitive, ratio, weight=0.0):
    """LOD1 stays on LOD0's atlas: rd.py's collapse followed every corner's texture vertex (build_lods.py guesses the chart of a triangle by a vote, which smeared the face and the headband)."""
    k = call[0]; call[0] += 1; at = primitive['attributes']; P, N = (b.floats(doc, binary, at[s]) for s in ('POSITION', 'NORMAL')); here = set(rig.L[rig.prim == k].tolist()); added = []; turned = {}
    T = np.concatenate([rig.FO[(rig.L == x) & (rig.prim == k) & drawn] for x in (cfg['whole1'] if not top else [x for x in dict.fromkeys(rig.L.tolist()) if x not in cfg['reduce0']])] + [lid[f'{x}|{n}'] for x, n in pick.items() if x in here and n]).copy(); n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    own = np.concatenate([np.ones(int(((rig.L == x) & (rig.prim == k) & drawn).sum()), bool) for x in (cfg['whole1'] if not top else [x for x in dict.fromkeys(rig.L.tolist()) if x not in cfg['reduce0']])] or [np.zeros(0, bool)]); own = np.r_[own, np.zeros(len(T) - len(own), bool)]      # LOD0's own triangles keep LOD0's normals
    for f, c in np.argwhere((np.einsum('fck,fk->fc', N[T], n) < b.AGAINST) & ~own[:, None]):
        v = int(T[f, c])
        if v not in turned: added.append((v, None, True)); turned[v] = len(added)
        T[f, c] = -turned[v]
    print('PRIMITIVE', k, len(T), 'normals turned', len(turned)); return T, added


def ready(source, conf, near_, top_=False):
    global cfg, rig, near, lad, lid, top, drawn, turn
    cfg = json.loads(Path(conf).read_text()); cfg.update(cfg.get('near', {}) if near_ else {}); near = near_; top = top_; rig = rd.Rig(cfg, source); f = Path(cfg['project']) / 'work/reduce/rd'; n = 'ladders_uv0' if top else 'ladders_uv' if near else 'ladders'; lad = np.load(f / f'{n}.npz'); lid = np.load(f / f'{n}_ids.npz') if near else None; drawn = np.load(f / 'seen.npy') > (cfg.get('unseen', 10) if top else -1); b.collapse = collapse
    if near: b.decimate_primitive = exact
    if cfg.get('turned') and not near: turn = np.load(f / 'turned.npz')


if __name__ == '__main__':
    conf, p = os.environ['PICK'].split(':'); pick = json.loads(Path(p).read_text()); ready(sys.argv[1], conf, sys.argv[4][0] in '01'); b.main()
