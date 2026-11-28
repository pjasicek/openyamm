#!/usr/bin/env python3
"""Per-group texture-aware reduction of one single-side part (work/<part>.npz from dump.py), MeshLab quadric collapse
with wedge UVs (the decoration/prop chain's settings). Each group is collapsed on its own with `selected` only, so
the vertices on its border with other groups are locked and groups never crack apart; ratio 1 = kept exactly.
Groups are matched in order; a face takes the first group whose selector matches it:
  {"name": str, "ratio": r, "comp": [ids], "bone": true|false, "y": [lo, hi], "not_comp": [ids]}  (all optional)
The last group should have no selector ("rest"). Two-way surface distance (pymeshlab Hausdorff) in % of the part's
longest side, as in prop_ladder.py.
    reduce.py <part> <tag> <spec.json | inline json>   -> work/<part>_<tag>.npz, printed line"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pymeshlab as ml

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'mm6_natf_reduce_claude/scripts'))
from prop_ladder_io import write_obj  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
W = HERE / 'work'
sys.path.insert(0, str(Path(__file__).resolve().parent))


def assign(d, groups):
    F, V = d['faces'], d['verts']
    cy = V[F].mean(1)[:, 1]
    gid = np.full(len(F), -1)
    for k, g in enumerate(groups):
        sel = gid < 0
        if 'comp' in g:
            sel &= np.isin(d['comp'], g['comp'])
        if 'not_comp' in g:
            sel &= ~np.isin(d['comp'], g['not_comp'])
        if 'bone' in g:
            sel &= (d['plate'] < 0.5) == bool(g['bone'])
        if 'y' in g:
            sel &= (cy >= g['y'][0]) & (cy <= g['y'][1])
        if 'vis' in g:
            v = np.load(W / f"vis_{d['part']}.npy")
            sel &= (v >= g['vis'][0]) & (v <= g['vis'][1])
        if 'faces' in g:
            m = np.zeros(len(F), bool); m[np.load(W / g['faces'])] = True; sel &= m
        gid[sel] = k
    assert (gid >= 0).all(), 'faces without a group: add a rest group'
    return gid


def face_neighbours(F):
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    fi = np.tile(np.arange(len(F)), 3)
    key = np.sort(e, 1)
    order = np.lexsort((key[:, 1], key[:, 0]))
    k, f = key[order], fi[order]
    same = (k[1:] == k[:-1]).all(1)
    a, b = f[:-1][same], f[1:][same]
    return np.concatenate([a, b]), np.concatenate([b, a])


def smooth_groups(F, gid, groups, rounds=3, min_island=24):
    """Groups that come from per-face measures (visibility) are noisy; every group border locks its vertices, so a
    speckled assignment blocks the collapse. Fixed groups (kept/exact, `fixed: true`) never change."""
    fixed = np.array([g.get('ratio', 1.0) >= 1.0 or g.get('fixed', False) for g in groups])
    a, b = face_neighbours(F)
    for _ in range(rounds):
        new = gid.copy()
        votes = {}
        for x, y in zip(a, b):
            votes.setdefault(x, []).append(gid[y])
        for x, vs in votes.items():
            if fixed[gid[x]]:
                continue
            vs = [v for v in vs if not fixed[v]]
            if len(vs) >= 2:
                vals, cnt = np.unique(vs, return_counts=True)
                if cnt.max() >= 2 and vals[cnt.argmax()] != gid[x]:
                    new[x] = vals[cnt.argmax()]
        gid = new
    # small islands of a movable group join the neighbouring movable group they touch most
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    same = gid[a] == gid[b]
    n, lab = connected_components(coo_matrix((np.ones(same.sum()), (a[same], b[same])), shape=(len(F), len(F))),
                                  directed=False)
    sizes = np.bincount(lab)
    for isl in np.where(sizes < min_island)[0]:
        faces = np.where(lab == isl)[0]
        if fixed[gid[faces[0]]]:
            continue
        m = np.isin(a, faces) & ~np.isin(b, faces)
        nb = [g for g in gid[b[m]] if not fixed[g]]
        if nb:
            vals, cnt = np.unique(nb, return_counts=True)
            gid[faces] = vals[cnt.argmax()]
    return gid


def hausdorff(a, b, H):
    ms = ml.MeshSet()
    ms.add_mesh(ml.Mesh(a[0], a[1].astype(np.int32)))
    ms.add_mesh(ml.Mesh(b[0], b[1].astype(np.int32)))
    x = ms.get_hausdorff_distance(sampledmesh=1, targetmesh=0, samplevert=True, sampleface=True, samplenum=40000)
    y = ms.get_hausdorff_distance(sampledmesh=0, targetmesh=1, samplevert=True, sampleface=True, samplenum=40000)
    return max(x['max'], y['max']) / H * 100, max(x['mean'], y['mean']) / H * 100


def reduce(d, groups, qualitythr=0.3, optimal=True, smooth=True):
    gid = assign(d, groups)
    if smooth and any('vis' in g for g in groups):
        gid = smooth_groups(d['faces'], gid, groups)
    if os.environ.get('RED_ENGINE', 'he') == 'he':
        import hecollapse
        ratios = {k: g.get('ratio', 1.0) for k, g in enumerate(groups)}
        tol = float(os.environ.get('RED_LOCK_ERR', '0.02'))      # part units (about 1 cm on the fitted parts)
        lockv = np.zeros(0, int)
        for rnd in range(int(os.environ.get('RED_LOCK_ROUNDS', '4'))):
            V, F, W, G, _ = hecollapse.collapse(d, gid, ratios, lockv=lockv)
            dev = hecollapse.deviation(d['verts'], V, F)
            bad = np.where(dev > tol)[0]
            print(f'  error-lock round {rnd}: {len(F)} faces, {len(bad)} source vertices over {tol}, max {dev.max():.4f}')
            if len(bad) == 0:
                break
            lockv = np.union1d(lockv, bad)
        return V, F, W, G, gid
    # MeshLab's texture-aware collapse needs a texture index per wedge, which an OBJ with one textured material gives;
    # faces are written sorted by group and the group goes into face quality from the face index ranges.
    order = np.argsort(gid, kind='stable')
    tmp = W / 'obj'
    tmp.mkdir(exist_ok=True)
    write_obj(str(tmp / 'in.obj'), d['verts'], d['faces'][order], d['wuv'][order].reshape(-1, 2))
    ms = ml.MeshSet()
    ms.load_new_mesh(str(tmp / 'in.obj'))
    starts = [int((gid < k).sum()) for k in range(1, len(groups))]
    expr = ' + '.join(f'(fi >= {s})' for s in starts) or '0'
    ms.compute_scalar_by_function_per_face(q=expr)
    assert np.array_equal(np.round(ms.current_mesh().face_scalar_array()).astype(int), gid[order])
    for k, g in enumerate(groups):
        n = int((gid == k).sum())
        if n == 0 or g.get('ratio', 1.0) >= 1.0:
            continue
        ms.compute_selection_by_condition_per_face(condselect=f"(fq > {k - 0.5}) && (fq < {k + 0.5})")
        target = int(round(n * g['ratio']))      # selected mode: the target counts the selected faces
        opts = dict(qualitythr=qualitythr, extratcoordw=1.0, preserveboundary=True, boundaryweight=10.0,
                    optimalplacement=optimal, preservenormal=True, planarquadric=False)
        opts.update(g.get('opts', {}))
        opts.update(json.loads(os.environ.get('RED_OPTS', '{}')))
        ms.meshing_decimation_quadric_edge_collapse_with_texture(targetfacenum=max(target, 4), selected=True, **opts)
        ms.set_selection_none()
    ms.meshing_remove_unreferenced_vertices()
    out = ms.current_mesh()
    return (out.vertex_matrix().copy(), out.face_matrix().copy(), out.wedge_tex_coord_matrix().reshape(-1, 3, 2).copy(),
            np.round(out.face_scalar_array()).astype(int), gid)


def main():
    part, tag, spec = sys.argv[1:4]
    groups = json.loads(Path(spec).read_text() if os.path.exists(spec) else spec)
    if isinstance(groups, dict):
        groups = groups['groups']
    d = dict(np.load(W / f'{part}.npz'))
    d['part'] = part
    V, F, U, G, gid0 = reduce(d, groups)
    H = float(np.ptp(d['verts'], 0).max())
    mx, mean = hausdorff((d['verts'], d['faces']), (V, F), H)
    per = ' '.join(f"{g.get('name', k)}:{int((gid0 == k).sum())}->{int((G == k).sum())}" for k, g in enumerate(groups))
    np.savez(W / f'{part}_{tag}.npz', verts=V, faces=F, wuv=U, group=G,
             groups=json.dumps(groups), kept=np.array([g.get('ratio', 1.0) >= 1.0 for g in groups]))
    print(f'{part} {tag}: {len(d["faces"])} -> {len(F)}  max {mx:.3f} % mean {mean:.4f} %  [{per}]')


if __name__ == '__main__':
    main()
