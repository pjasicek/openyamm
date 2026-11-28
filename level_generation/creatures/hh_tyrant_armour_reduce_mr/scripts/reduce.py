#!/usr/bin/env python3
"""Texture-aware LOD0 reduction of one rigid Tyrant part with per-group ratios and error-lock rounds
(run with lod_repair_claude/venv/bin/python: pymeshlab).

The source LOD0 (work/before/<part>.glb) is welded by position (glTF splits vertices at UV seams; the wedge UVs keep
the seams), every face gets a group (scripts/groups.py; groups at ratio 1.0 stay byte-exact), and each group with a
ratio < 1 is collapsed on its own with MeshLab's quadric collapse with texture, selected faces only (the vertices of
unselected faces are not writable, so kept faces and the group borders do not move; MeshLab's target then counts the
selected faces). Error lock: source points (vertices and surface samples) further than --lock (% of the part's longest
dimension) from the reduced surface, and reduced vertices further than that from the source, lock their source faces
plus one ring; the next round keeps them exactly and takes the same group budget from the rest.

    reduce.py <part> <tag> [--lock 0.5] [--rounds 2] [group=ratio ...]  -> work/<part>_<tag>.npz/.json"""
import argparse
import json
import struct
import sys
import zlib
from pathlib import Path

import numpy as np
import pymeshlab as ml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from analyse import lod0, weld  # noqa: E402
import groups as G  # noqa: E402
from meshdist import closest, sample_surface  # noqa: E402

P = HERE.parent
W = P / 'work'


def load_source(part):
    Pv, N, U, T = lod0(P / 'work/before' / f'{part}.glb')
    first, inv = weld(Pv)
    V = Pv[first]
    F = inv[T]
    wuv = U[T].reshape(-1, 2)
    return V, F, wuv, Pv, N, T


def compact(V, F):
    used, inv = np.unique(F, return_inverse=True)
    return V[used], inv.reshape(-1, 3)


def hausdorff(V0, F0, V1, F1):
    V0, F0 = compact(V0, F0)
    V1, F1 = compact(V1, F1)
    ms = ml.MeshSet()
    ms.add_mesh(ml.Mesh(V0, F0.astype(np.int32)))
    ms.add_mesh(ml.Mesh(V1, F1.astype(np.int32)))
    a = ms.get_hausdorff_distance(sampledmesh=1, targetmesh=0, samplevert=True, sampleface=True, samplenum=20000)
    b = ms.get_hausdorff_distance(sampledmesh=0, targetmesh=1, samplevert=True, sampleface=True, samplenum=20000)
    return max(a['max'], b['max']), max(a['mean'], b['mean'])


def write_obj(folder, V, F, wuv):
    """OBJ with one textured material: MeshLab's texture-aware collapse needs a texture per face."""
    chunk = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b))
    (folder / 'tex.png').write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0))
                                     + chunk(b'IDAT', zlib.compress(b'\x00\xff\xff\xff')) + chunk(b'IEND', b''))
    (folder / 'in.mtl').write_text('newmtl m\nmap_Kd tex.png\n')
    with open(folder / 'in.obj', 'w') as f:
        f.write('mtllib in.mtl\n')
        f.writelines(f'v {x!r} {y!r} {z!r}\n' for x, y, z in V.tolist())
        f.writelines(f'vt {u!r} {v!r}\n' for u, v in wuv.tolist())
        f.write('usemtl m\n')
        f.writelines(f'f {a+1}/{3*i+1} {b+1}/{3*i+2} {c+1}/{3*i+3}\n' for i, (a, b, c) in enumerate(F.tolist()))


MLARGS = dict(qualitythr=0.3, extratcoordw=1.0, preserveboundary=True, boundaryweight=10.0, optimalplacement=True,
              preservenormal=True, planarquadric=False)


def collapse(part, V, F, wuv, gid, names, ratios, locked, add=False):
    """One reduction: locked faces and groups at ratio 1 kept; group g ends with round(n_g x r_g) faces in all
    (add=True: the locked faces come on top, the ratio applies to the group's free faces)."""
    tmp = W / 'obj' / part
    tmp.mkdir(parents=True, exist_ok=True)
    write_obj(tmp, V, F, wuv)
    ms = ml.MeshSet()
    ms.load_new_mesh(str(tmp / 'in.obj'))
    m = ms.current_mesh()
    assert m.face_number() == len(F) and m.vertex_number() == len(V)
    work = np.where(locked, -1, gid)
    m.add_face_custom_scalar_attribute(work.astype(float), 'grp')
    for gi, name in enumerate(names):
        r = ratios.get(name, 1.0)
        n = int((gid == gi).sum())
        free = int((work == gi).sum())
        if r >= 1.0 or free == 0:
            continue
        target = int(round(free * r)) if add else max(int(round(n * r)) - (n - free), int(free * 0.25))
        if target >= free:
            continue
        ms.compute_selection_by_condition_per_face(condselect=f'(grp > {gi - 0.5}) && (grp < {gi + 0.5})')
        ms.meshing_decimation_quadric_edge_collapse_with_texture(targetfacenum=target, selected=True, **MLARGS)
        ms.set_selection_none()
    ms.meshing_remove_unreferenced_vertices()
    m = ms.current_mesh()
    work_out = np.rint(m.face_custom_scalar_attribute_array('grp')).astype(int)
    return m.vertex_matrix(), m.face_matrix(), m.wedge_tex_coord_matrix(), work_out


def errors(V, F, nv, nf):
    """Per source vertex and per reduced vertex: distance to the other surface; plus surface-sample errors."""
    e_src, _, _ = closest(V, nv, nf)
    e_red, t_red, _ = closest(nv, V, F)
    pts, f_pts = sample_surface(V, F, n=30000)
    e_smp, _, _ = closest(pts, nv, nf)
    return e_src, e_red, t_red, e_smp, f_pts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('part')
    ap.add_argument('tag')
    ap.add_argument('--lock', type=float, default=None, help='error-lock threshold, %% of the longest dimension')
    ap.add_argument('--rounds', type=int, default=2)
    ap.add_argument('--lock-add', action='store_true', help='locked faces on top of the group budget')
    ap.add_argument('ratio', nargs='*')
    a = ap.parse_args()
    part = a.part
    ratios = dict(G.RATIOS.get(part, {}))
    for kv in a.ratio:
        k, v = kv.split('=')
        ratios[k] = float(v)
    V, F, wuv, *_ = load_source(part)
    gid, names = G.groups(part, V, F)
    L = float(np.ptp(V, axis=0).max())
    locked = np.zeros(len(F), bool)
    # vertex -> faces
    vf = [[] for _ in range(len(V))]
    for fi, f in enumerate(F.tolist()):
        for v in f:
            vf[v].append(fi)
    rounds = a.rounds if a.lock else 0
    for rnd in range(rounds + 1):
        nv, nf, nu, wo = collapse(part, V, F, wuv, gid, names, ratios, locked, a.lock_add)
        e_src, e_red, t_red, e_smp, f_pts = errors(V, F, nv, nf)
        print(f'  round {rnd}: {len(nf)} faces, locked {int(locked.sum())}, src-vertex max '
              f'{e_src.max() / L * 100:.3f} % p99 {np.percentile(e_src, 99) / L * 100:.3f} %, reduced-vertex max '
              f'{e_red.max() / L * 100:.3f} %, sample max {e_smp.max() / L * 100:.3f} %')
        if rnd == rounds:
            break
        thr = a.lock / 100 * L
        bad = set()
        for v in np.where(e_src > thr)[0]:
            bad.update(vf[v])
        bad.update(t_red[e_red > thr].tolist())
        bad.update(f_pts[e_smp > thr].tolist())
        bad = np.array(sorted(bad), int)
        if not len(bad):
            break
        ring = np.unique(F[bad])
        new = np.zeros(len(F), bool)
        for v in ring:
            new[vf[v]] = True
        locked |= new
    # group of each output face: kept/locked faces carry -1, map them back to their source group by position
    ng = wo.copy()
    if (ng < 0).any():
        from scipy.spatial import cKDTree
        idx = cKDTree(V[F].mean(1)).query(nv[nf[ng < 0]].mean(1))[1]
        ng[ng < 0] = gid[idx]
    mx, mean = hausdorff(V, F, nv, nf)
    keyset = {tuple(k) for k in np.round(V / 1e-7).astype(np.int64).tolist()}
    kept_moved = 0
    for gi, name in enumerate(names):
        if ratios.get(name, 1.0) >= 1.0:
            pts = np.round(nv[np.unique(nf[ng == gi])] / 1e-7).astype(np.int64)
            kept_moved += sum(tuple(p) not in keyset for p in pts.tolist())
    rows = {'part': part, 'tag': a.tag, 'ratios': ratios, 'lock_pct': a.lock, 'lock_add': a.lock_add, 'rounds': a.rounds, 'source_faces': int(len(F)),
            'faces': int(len(nf)), 'locked_faces': int(locked.sum()), 'longest_m': L,
            'max_pct': mx / L * 100, 'mean_pct': mean / L * 100,
            'src_vertex_p99_pct': float(np.percentile(e_src, 99) / L * 100),
            'src_vertex_max_pct': float(e_src.max() / L * 100), 'kept_vertices_moved': kept_moved, 'groups': {}}
    for gi, name in enumerate(names):
        g_a, g_b = F[gid == gi], nf[ng == gi]
        e = hausdorff(V, g_a, nv, g_b) if len(g_b) and ratios.get(name, 1.0) < 1.0 else (None, None)
        rows['groups'][name] = {'source': int(len(g_a)), 'faces': int(len(g_b)), 'ratio': ratios.get(name, 1.0),
                                'max_pct': None if e[0] is None else e[0] / L * 100,
                                'mean_pct': None if e[1] is None else e[1] / L * 100}
    np.savez(W / f'{part}_{a.tag}.npz', verts=nv, faces=nf, wuv=nu, group=ng, names=np.array(names),
             locked=locked)
    json.dump(rows, open(W / f'{part}_{a.tag}.json', 'w'), indent=1)
    print(f'{part} {a.tag}: {len(F)} -> {len(nf)}  max {rows["max_pct"]:.3f} % mean {rows["mean_pct"]:.4f} %  '
          f'kept moved {kept_moved}')
    for name, g in rows['groups'].items():
        err = '' if g['max_pct'] is None else f'max {g["max_pct"]:.3f} % mean {g["mean_pct"]:.4f} %'
        print(f'   {name:14s} {g["source"]:5d} -> {g["faces"]:5d} (r {g["ratio"]}) {err}')


if __name__ == '__main__':
    main()
