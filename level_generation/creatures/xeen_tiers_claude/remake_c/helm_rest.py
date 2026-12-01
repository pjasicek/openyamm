#!/usr/bin/env python3
"""Keep a rigid head attachment out of the floor on the corpse (remake_c polish: Skeleton A's horned helm).

    helm_rest.py <body.glb> <out.glb> <helm attachment.glb> [--bone mixamorig:Head] [--clips Death,Dead]

MM6's skeleton falls apart and its skull lands face up with the helm's horn pointing down: up to 14 cm of horn below
the floor. The fix turns the skull on its neck pivot in the corpse: the smallest extra rotation (searched over
axes x angles) after which the helm and the skull both clear the floor, the helm resting on it. Death eases it in from
the moment the head falls below 0.5 m; Dead holds it. A frame that would still dip gets a small lift of the head
bone. The head bone's rotation and translation channels of those clips are resampled at 30 Hz with the correction."""
import argparse
import copy
from pathlib import Path

import numpy as np

import scene_lib as sl
from cloth_cape import Writer, orthonormal
from xeen_tiers import write

FPS = 30.0
FLOOR = 0.008


def rot_axis(axis, angle):
    axis = axis / np.linalg.norm(axis)
    k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(angle) * k + (1 - np.cos(angle)) * k @ k


def fib_axes(n):
    i = np.arange(n) + 0.5
    phi = np.arccos(1 - 2 * i / n)
    th = np.pi * (1 + 5 ** 0.5) * i
    return np.stack([np.cos(th) * np.sin(phi), np.cos(phi), np.sin(th) * np.sin(phi)], 1)


def slerp_rot(r, w):
    if w <= 0:
        return np.eye(3)
    q = sl.mat_to_quat(r)
    return sl.quat_to_mat(sl.slerp(np.array([0, 0, 0, 1.0]), q, w))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('body')
    ap.add_argument('out')
    ap.add_argument('helm')
    ap.add_argument('--bone', default='mixamorig:Head')
    ap.add_argument('--clips', default='Death,Dead')
    args = ap.parse_args()
    model = sl.Model(args.body)
    head = model.by_name[args.bone]
    parent = model.parent[head]
    t, _, _, _ = sl.static_mesh(args.helm, np.eye(4))
    helm = np.concatenate([x.reshape(-1, 3) for x in t])            # head-local
    # the skull: body vertices carried mostly by the head (and its children)
    bind = model.worlds()
    skin = model.doc['skins'][model.nodes[model.body_node()]['skin']]
    carried = {head} | set(model.nodes[head].get('children', []))
    skull = []
    for p in model.doc['meshes'][0]['primitives']:
        jn, wt = model.influences(p['attributes'])
        dom = np.array(skin['joints'])[jn[np.arange(len(jn)), wt.argmax(1)]]
        pos = model.acc(p['attributes']['POSITION']).astype(float)
        skull.append(pos[np.isin(dom, list(carried))])
    skull = np.concatenate(skull)
    inv_head = np.linalg.inv(bind[head])
    skull = skull @ inv_head[:3, :3].T + inv_head[:3, 3]
    pts = np.concatenate([helm, skull])

    def low_with(world_head, rc):
        r = world_head[:3, :3] @ rc
        return (pts @ r.T + world_head[:3, 3])[:, 1].min(), (helm @ r.T + world_head[:3, 3])[:, 1].min()

    # the correction, found on the corpse (Dead's pose)
    dead_head = model.worlds('Dead', 0.0)[head]
    best = (np.eye(3), 0.0)
    low, helm_low = low_with(dead_head, np.eye(3))
    print('corpse before: lowest %.3f (helm %.3f)' % (low, helm_low))
    if low < FLOOR:
        found = None
        for angle in np.radians(np.arange(5, 181, 5)):
            for axis in fib_axes(240):
                rc = rot_axis(axis, angle)
                lo, hl = low_with(dead_head, rc)
                if lo >= FLOOR - 0.002:
                    # resting: the lowest point near the floor; prefer the helm touching it
                    score = abs(lo - FLOOR) + abs(hl - lo) * 0.2
                    if found is None or score < found[0]:
                        found = (score, rc, lo, hl)
            if found is not None and found[0] < 0.03:
                break
        if found is None:
            raise SystemExit('no rotation clears the floor')
        best = (found[1], np.degrees(np.arccos(np.clip((np.trace(found[1]) - 1) / 2, -1, 1))))
        print('correction %.0f deg: lowest %.3f, helm %.3f' % (best[1], found[2], found[3]))
    rc = best[0]

    doc = copy.deepcopy(model.doc)
    w = Writer(doc, model.binary)
    report = []
    for anim in doc['animations']:
        clip = anim['name']
        if clip not in args.clips.split(','):
            continue
        length = model.clip_length(clip)
        n = int(round(length * FPS)) + 1
        times = np.array([min(i / FPS, length) for i in range(n)])
        # ease-in start: the first time the head is below 0.5 m (Dead: from the start)
        t0 = 0.0
        if clip != 'Dead':
            t0 = next((tt for tt in times if model.worlds(clip, tt)[head][1, 3] < 0.5), length)
        rots, trans = [], []
        worst = 9.0
        for tt in times:
            worlds = model.worlds(clip, tt)
            wgt = 1.0 if clip == 'Dead' else np.clip((tt - t0) / max(length - t0, 1e-6), 0, 1)
            wgt = wgt * wgt * (3 - 2 * wgt)
            rcw = slerp_rot(rc, wgt)
            wh = worlds[head].copy()
            lo, _ = low_with(wh, rcw)
            lift = max(0.0, FLOOR - lo)
            wh[:3, :3] = wh[:3, :3] @ rcw
            wh[1, 3] += lift
            worst = min(worst, lo + lift)
            local = np.linalg.inv(worlds[parent]) @ wh
            rots.append(sl.mat_to_quat(orthonormal(local[:3, :3])))
            trans.append(local[:3, 3])
        q = np.array(rots)
        for k in range(1, len(q)):
            if np.dot(q[k], q[k - 1]) < 0:
                q[k] = -q[k]
        tin = w.acc(times.astype(np.float32), 'SCALAR', minmax=True)
        for path, data, kind in (('rotation', q, 'VEC4'), ('translation', np.array(trans), 'VEC3')):
            out = w.acc(data.astype(np.float32), kind)
            sampler = {'input': tin, 'output': out, 'interpolation': 'LINEAR'}
            chans = [c for c in anim['channels'] if c['target'].get('node') == head and c['target']['path'] == path]
            if chans:
                anim['samplers'][chans[0]['sampler']] = sampler
            else:
                anim['samplers'].append(sampler)
                anim['channels'].append({'sampler': len(anim['samplers']) - 1, 'target': {'node': head, 'path': path}})
        report.append('%s: eased in from %.2fs, lowest point now %.3f' % (clip, t0, worst))
    doc['buffers'] = [{'byteLength': len(w.bin)}]
    write(args.out, doc, bytes(w.bin))
    print('\n'.join(report))
    print('WROTE', args.out)


if __name__ == '__main__':
    main()
