#!/usr/bin/env python3
"""Clearance of a rigid attachment against the moving body over every frame of the bound clips (remake_c gate).

    clearance.py <body.glb> <bone> <kind> <params json> [--clips A,B] [--fps 30] [--ignore-bones b1,b2]

kind `disc`: a round item in its own item space (the shield): params {"source": item.glb, "place": {...as
make_attachment}, "radius": r, "y": [lo, hi]} - body vertices inside the disc volume count as hits.
kind `cape`: params {"cape": cape_spec.json} - body vertices behind the cape sheet (outside it, within its height and
angle range) count as hits, measured by how far they stick out.
Vertices whose strongest joint is in --ignore-bones (the carrying arm) are skipped. Prints the worst frames per clip."""
import argparse
import json

import numpy as np

import scene_lib as sl
import make_attachment as ma


def body_vertices(model, worlds, ignore):
    bi = model.body_node()
    skin = model.doc['skins'][model.nodes[bi]['skin']]
    ibm = model.acc(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    joints = np.stack([worlds[j] @ ibm[k] for k, j in enumerate(skin['joints'])])
    ignore_idx = {k for k, j in enumerate(skin['joints']) if any(
        model.nodes[j].get('name', '') == b or (b.endswith('*') and model.nodes[j].get('name', '').startswith(b[:-1]))
        for b in ignore)}
    out = []
    for prim in model.doc['meshes'][0]['primitives']:
        a = prim['attributes']
        pos = model.acc(a['POSITION']).astype(float)
        jn, wt = model.influences(a)
        strongest = jn[np.arange(len(jn)), wt.argmax(1)]
        keep = ~np.isin(strongest, list(ignore_idx))
        mats = np.einsum('vk,vkij->vij', wt[keep], joints[jn[keep]])
        out.append(np.einsum('vij,vj->vi', mats[:, :3, :3], pos[keep]) + mats[:, :3, 3])
    return np.concatenate(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('body')
    ap.add_argument('bone')
    ap.add_argument('kind')
    ap.add_argument('params')
    ap.add_argument('--clips')
    ap.add_argument('--fps', type=float, default=30)
    ap.add_argument('--ignore-bones', default='')
    args = ap.parse_args()
    model = sl.Model(args.body)
    params = json.loads(open(args.params).read()) if args.params.endswith('.json') else json.loads(args.params)
    bone = model.by_name[args.bone]
    bind_bone = model.worlds()[bone]
    ignore = set(b for b in args.ignore_bones.split(',') if b)
    if args.kind == 'disc':
        place = ma.placement(params['place'])        # item -> model (bind)
        to_item_bind = np.linalg.inv(place)
    else:
        import make_cape
        cape = make_cape.Cape(json.loads(open(params['cape']).read()))
    clips = args.clips.split(',') if args.clips else model.clip_names()
    total_worst = 0.0
    for clip in clips:
        length = model.clip_length(clip)
        worst = (0.0, 0, 0.0)
        for f in range(int(length * args.fps) + 1):
            t = min(f / args.fps, length)
            worlds = model.worlds(clip, t)
            verts = body_vertices(model, worlds, ignore)
            # bone-relative motion: where the vertices are in the bind-pose frame of the carrying bone
            rel = bind_bone @ np.linalg.inv(worlds[bone])
            v = verts @ rel[:3, :3].T + rel[:3, 3]
            if args.kind == 'disc':
                p = v @ to_item_bind[:3, :3].T + to_item_bind[:3, 3]
                r = np.hypot(p[:, 0], p[:, 2])
                hit = (r < params['radius']) & (p[:, 1] > params['y'][0]) & (p[:, 1] < params['y'][1])
                depth = float(params['radius'] - r[hit].min()) * params['place'].get('scale', 1) if hit.any() else 0.0
                n = int(hit.sum())
            else:
                n, depth = cape.penetration(v)
            if n and (n, depth) > (worst[1], worst[2]):
                worst = (t, n, depth)
        total_worst = max(total_worst, worst[2])
        print('%-10s %5.2fs  worst frame %.2fs: %d vertices, %.3f m' % (clip, length, worst[0], worst[1], worst[2]))
    print('WORST %.3f' % total_worst)


if __name__ == '__main__':
    main()
