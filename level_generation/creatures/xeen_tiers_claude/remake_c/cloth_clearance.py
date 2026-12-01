#!/usr/bin/env python3
"""Clearance gate for a body with a skinned cloth cape (cloth_cape.py), on every frame of the given clips.

    cloth_clearance.py <body with cape.glb> [--clips A,B,...] [--fps 30] [--attach glb@node ...]

Per frame, LOD0 skinned: the cape is the last primitive of mesh 0, the body the others. A cape vertex lies inside the
body when at least 6 of its 8 nearest body vertices (within 6 cm) face away from it (it is behind their surface):
depth = the median distance behind them. One nearest vertex alone gives false hits beside thin parts (a cloak corner
beside the upper arm, 7 cm off its surface). The collar band (v < 0.1 of the cape, sitting on the shoulders by design) is reported apart. Also the
lowest cape point and the lowest point of each rigid attachment (the floor rule: none below -0.5 cm)."""
import argparse

import numpy as np
from scipy.spatial import cKDTree

import scene_lib as sl


def skinned(model, worlds, joints_mats, prim):
    a = prim['attributes']
    pos = model.acc(a['POSITION']).astype(float)
    nor = model.acc(a['NORMAL']).astype(float)
    jn, wt = model.influences(a)
    m = np.einsum('vk,vkij->vij', wt, joints_mats[jn])
    p = np.einsum('vij,vj->vi', m[:, :3, :3], pos) + m[:, :3, 3]
    n = np.einsum('vij,vj->vi', m[:, :3, :3], nor)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    return p, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('glb')
    ap.add_argument('--clips')
    ap.add_argument('--fps', type=float, default=30)
    ap.add_argument('--attach', action='append', default=[])
    args = ap.parse_args()
    model = sl.Model(args.glb)
    bi = model.body_node()
    skin = model.doc['skins'][model.nodes[bi]['skin']]
    ibm = model.acc(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    prims = model.doc['meshes'][0]['primitives']
    cape_prim, body_prims = prims[-1], prims[:-1]
    cape_v = model.acc(cape_prim['attributes']['TEXCOORD_0'])[:, 1]
    collar = cape_v < 0.1
    atts = []
    for spec in args.attach:
        glb, node = spec.split('@')
        t, _, _, _ = sl.static_mesh(glb, np.eye(4))
        atts.append((glb.split('/')[-1], node, np.concatenate([x.reshape(-1, 3) for x in t])))
    clips = args.clips.split(',') if args.clips else model.clip_names()
    worst_all = 0.0
    for clip in clips:
        length = model.clip_length(clip)
        worst = (0.0, 0, 0.0)
        worst_collar = 0.0
        low = 9.0
        low_att = {}
        for f in range(int(length * args.fps) + 1):
            t = min(f / args.fps, length)
            worlds = model.worlds(clip, t)
            J = np.stack([worlds[j] @ ibm[k] for k, j in enumerate(skin['joints'])])
            bp, bn = zip(*[skinned(model, worlds, J, p) for p in body_prims])
            bp, bn = np.concatenate(bp), np.concatenate(bn)
            cp, _ = skinned(model, worlds, J, cape_prim)
            low = min(low, cp[:, 1].min())
            d, i = cKDTree(bp).query(cp, k=8, distance_upper_bound=0.06)
            ok = np.isfinite(d)
            idx = np.where(ok, i, 0)
            behind = -np.einsum('vkj,vkj->vk', cp[:, None, :] - bp[idx], bn[idx])
            votes = np.where(ok, behind > 0, False).sum(1)
            depth = np.where(votes >= 6, np.median(np.where(ok, behind, 0), axis=1), 0.0)
            inside = depth > 0.005
            main = inside & ~collar
            if main.any() and (int(main.sum()), depth[main].max()) > (worst[1], worst[2]):
                worst = (t, int(main.sum()), float(depth[main].max()))
            if (inside & collar).any():
                worst_collar = max(worst_collar, float(depth[inside & collar].max()))
            for name, node, pts in atts:
                w = worlds[model.by_name[node]]
                low_att[name] = min(low_att.get(name, 9), (pts @ w[:3, :3].T + w[:3, 3])[:, 1].min())
        worst_all = max(worst_all, worst[2])
        extra = '  '.join('%s low %.3f' % (k, v) for k, v in low_att.items())
        print('%-9s %5.2fs  cape inside body: worst %.2fs %d vertices %.3f m | collar %.3f | cape low %.3f  %s' % (
            clip, length, worst[0], worst[1], worst[2], worst_collar, low, extra))
    print('WORST %.3f' % worst_all)


if __name__ == '__main__':
    main()
