#!/usr/bin/env python3
"""Body vertices that the source cape hides but a reduced cape reveals (or the reverse), seen from a direction:
a body vertex is hidden when the ray from it towards the camera hits the cape (orthographic, as pair_sheet's views).

    cape_reveal.py <source glb> <steps.npz> <tag> <clip:time,...|all> [--dirs back,left,right,front,three]
    (all: every clip at 10 Hz)

Prints per pose and direction the revealed count and the cape grid points (row, column) nearest them, so the spots can
be kept exactly (the dwarf's zigzag tunic hem through the cloak in Fidget)."""
import argparse
import numpy as np
from scipy.spatial import cKDTree
import cape_lib as cl

DIRS = {'back': [0, 0, -1], 'front': [0, 0, 1], 'left': [1, 0, 0], 'right': [-1, 0, 0],
        'three': [np.sin(np.radians(35)), 0, np.cos(np.radians(35))], 'top': [0, 1, 0]}


def hits(orig, d, tri, chunk=4096):
    """bool per origin: the ray orig + t d (t > 1 mm) meets any triangle"""
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
    e1, e2 = b - a, c - a
    pv = np.cross(d, e2)
    det = (e1 * pv).sum(-1)
    ok = np.abs(det) > 1e-12
    a, e1, e2, pv, det = a[ok], e1[ok], e2[ok], pv[ok], det[ok]
    inv = 1 / det
    out = np.zeros(len(orig), bool)
    for s in range(0, len(orig), 64):
        o = orig[s:s + 64, None, :]
        tv = o - a
        u = (tv * pv).sum(-1) * inv
        qv = np.cross(tv, e1)
        v = (d * qv).sum(-1) * inv
        t = (e2 * qv).sum(-1) * inv
        out[s:s + 64] = ((u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0.001)).any(1)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('glb'); ap.add_argument('steps'); ap.add_argument('tag'); ap.add_argument('poses')
    ap.add_argument('--dirs', default='back,left,right,three')
    a = ap.parse_args()
    model = cl.load(a.glb)
    _, mi = cl.body_mesh(model)
    prims = model.doc['meshes'][mi]['primitives']
    ci = cl.cape_index(model, mi)
    P, N, UV, J, W, I = cl.prim_arrays(model, prims[ci])
    st = cl.structure(P, UV, J, W, I)
    ng, nu = st['ng'], st['nu']
    F = np.load(a.steps)[a.tag]
    body = [cl.prim_arrays(model, p) for i, p in enumerate(prims) if i != ci]
    if a.poses == 'all':
        poses = cl.pose_times(model, 10.0)
    else:
        poses = []
        for pose in a.poses.split(','):
            clip, t = pose.split(':')
            poses.append((clip, model.clip_length(clip) * float(t[1:]) / 100 if t.startswith('%') else float(t)))
    total = {}
    for clip, t in poses:
        mats, _ = cl.joint_mats(model, clip, t)
        bp = np.concatenate([cl.skin(Pb, Jb, Wb, mats) for Pb, _, _, Jb, Wb, _ in body])
        cp = cl.skin(P, J, W, mats)
        near = cKDTree(cp[:ng]).query(bp, distance_upper_bound=0.08)[0] < 0.08
        idx = np.flatnonzero(near)
        for dn in a.dirs.split(','):
            d = np.array(DIRS[dn], float)
            h0 = hits(bp[idx], d, cp[I])
            h1 = hits(bp[idx], d, cp[F])
            rev = idx[h0 & ~h1]; hid = idx[~h0 & h1]
            g = cKDTree(cp[:ng]).query(bp[rev])[1] if len(rev) else np.zeros(0, int)
            spots = sorted({(int(x) // nu, int(x) % nu) for x in g})
            if len(rev) or a.poses != 'all':
                print('%s %.2fs %-5s revealed %3d hidden %3d  near grid %s' % (clip, t, dn, len(rev), len(hid), spots[:20]))
            tot = total.setdefault(clip, [0, 0, 0])
            tot[0] = max(tot[0], len(rev)); tot[1] += len(rev); tot[2] += len(hid)
    for clip, (mx, sr, sh) in total.items():
        print('SUMMARY %-9s revealed: most in one pose/direction %d, sum %d | newly hidden sum %d' % (clip, mx, sr, sh))


if __name__ == '__main__':
    main()
