#!/usr/bin/env python3
"""Numeric gates of the Sin-Harvester body (LOD0, every clip at half frames, 60 samples per second):

- contacts: lower-arm vertices inside the rest of the body (generalized winding number against the LOD0 body without
  the lower arms) or inside the other lower arm; vertices already inside at bind (the sunk roots) are not counted;
  depth = distance to the nearest body vertex. Root ring: the copied vertices next to the cut must stay inside.
- stretch: lower-arm edge length / bind length, p99 per clip.
- soles: lowest foot/toe vertex per frame (floor y = 0).
- wrist swing of the lower hands (bone axis +Y vs bind), degrees.
- blade lines: 10 samples along Socket_Blade_* +Y over 0.9 lower-forearm lengths, inside the body.

    hv_gates.py <glb> [--json out.json] [--fps 60]
"""
import argparse
import json
from pathlib import Path

import numpy as np

import hv_glb as H
from hv_glb import glb_pose
from hv_view import mesh_arrays, pose_mesh

UNIT_CM = 104.8623316 / 80 * 100  # one model unit in cm at the Kreegan scale
ROOT_R = 0.13


def winding(points, tri_pts):
    """Generalized winding number of points against triangles (n, 3, 3)."""
    out = np.zeros(len(points))
    points = np.asarray(points, np.float32)
    tri_pts = np.asarray(tri_pts, np.float32)
    for s in range(0, len(tri_pts), 1500):
        T = tri_pts[s:s + 1500]
        a = T[None, :, 0] - points[:, None]
        b = T[None, :, 1] - points[:, None]
        c = T[None, :, 2] - points[:, None]
        la, lb, lc = (np.linalg.norm(x, axis=2) for x in (a, b, c))
        det = np.einsum('ptk,ptk->pt', a, np.cross(b, c))
        den = la * lb * lc + np.einsum('ptk,ptk->pt', a, b) * lc + np.einsum('ptk,ptk->pt', b, c) * la \
            + np.einsum('ptk,ptk->pt', c, a) * lb
        out += np.arctan2(det, den).sum(1)
    return out / (2 * np.pi)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('glb')
    ap.add_argument('--json')
    ap.add_argument('--fps', type=float, default=60)
    ap.add_argument('--clips')
    args = ap.parse_args()
    g = glb_pose.Glb(args.glb)
    m = glb_pose.Model(g)
    names = [n.get('name', '') for n in g.json['nodes']]
    idx = {n: i for i, n in enumerate(names)}
    arm2_k = {s: [k for k, j in enumerate(m.joints) if names[j].startswith(f'B_{s}_Arm2_')] for s in 'LR'}
    foot_k = [k for k, j in enumerate(m.joints) if any(x in names[j] for x in ('_Foot', '_Toe'))]
    arrays = mesh_arrays(g, m, 0)
    body = arrays[0]  # HSD skin primitive
    claws = arrays[3]

    def share(arr, ks):
        pos, tris, J, Wt = arr
        return (np.isin(J, ks) * Wt).sum(1)

    W_rest = m.world({})
    rest = pose_mesh(m, arrays, W_rest)
    sel = {}
    for s in 'LR':
        sel[s] = np.nonzero(share(body, arm2_k[s]) > 0.5)[0]
    arm2_any = share(body, arm2_k['L'] + arm2_k['R']) > 0.5
    body_tris = body[1][~arm2_any[body[1]].any(1)]
    claw_arm2 = share(claws, arm2_k['L'] + arm2_k['R']) > 0.5
    claw_tris = claws[1][~claw_arm2[claws[1]].any(1)]
    arm_tris = {s: body[1][(share(body, arm2_k[s]) > 0.5)[body[1]].all(1)] for s in 'LR'}
    # test points: every second lower-arm vertex; skip the ones inside at bind (the sunk roots)
    rp = rest[0][0]
    occl_rest = np.concatenate([rp[body_tris], rest[3][0][claw_tris]])
    test = {}
    ring = {}
    for s in 'LR':
        pts = sel[s][::2]
        w0 = winding(rp[pts], occl_rest)
        test[s] = pts[w0 < 0.5]
        ring[s] = pts[w0 >= 0.5]
    # the root zone: lower-arm vertices within ROOT_R of the new shoulder joint at bind (where the limb meets the flank)
    root_zone = {s: np.linalg.norm(rp[test[s]] - W_rest[idx[f'B_{s}_Arm2_UpperArm']][:3, 3], axis=1) < ROOT_R
                 for s in 'LR'}
    arm_edges = {}
    for s in 'LR':
        t = arm_tris[s]
        e = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1), axis=0)
        arm_edges[s] = (e, np.linalg.norm(rp[e[:, 0]] - rp[e[:, 1]], axis=1))
    fore_len = np.linalg.norm(W_rest[idx['B_L_Arm2_Hand']][:3, 3] - W_rest[idx['B_L_Arm2_Forearm']][:3, 3])
    hand_rest = {s: W_rest[idx[f'B_{s}_Arm2_Hand']] for s in 'LR'}
    fore_rest = {s: W_rest[idx[f'B_{s}_Arm2_Forearm']] for s in 'LR'}

    report = {}
    clips = args.clips.split(',') if args.clips else list(m.clips)
    for clip in clips:
        times = m.clip_times(clip)
        n = max(2, int(round((times[-1] - times[0]) * args.fps)) + 1)
        r = dict(inside=0, depth=0.0, worst=None, root_inside=0, root_depth=0.0, ring_out=0, stretch=[], sole_min=1e9, sole_max=-1e9,
                 wrist=0.0, blade_in=0, blade_worst=None, frames=n)
        for t in np.linspace(times[0], times[-1], n):
            W = m.world(m.sample(clip, t))
            posed = pose_mesh(m, arrays, W)
            P = posed[0][0]
            occl = np.concatenate([P[body_tris], posed[3][0][claw_tris]])
            for s in 'LR':
                other = 'R' if s == 'L' else 'L'
                pts = P[test[s]]
                w = winding(pts, np.concatenate([occl, P[arm_tris[other]]]))
                for zone, mask in (('', ~root_zone[s]), ('root_', root_zone[s])):
                    ins = (w > 0.5) & mask
                    if ins.any():
                        allbody = P[np.unique(body_tris)]
                        dd = [np.min(np.linalg.norm(allbody - p, axis=1)) for p in pts[ins]]
                        r[zone + 'inside'] = r.get(zone + 'inside', 0) + int(ins.sum())
                        if max(dd) > r.get(zone + 'depth', 0.0):
                            r[zone + 'depth'] = float(max(dd))
                            r[zone + 'worst'] = [round(float(t), 3), s, int(ins.sum())]
                wr = winding(P[ring[s]], occl)
                r['ring_out'] = max(r['ring_out'], int((wr < 0.5).sum()))
                e, l0 = arm_edges[s]
                ratio = np.linalg.norm(P[e[:, 0]] - P[e[:, 1]], axis=1) / np.maximum(l0, 1e-9)
                r['stretch'].append(float(np.percentile(ratio, 99)))
                # wrist swing: hand +Y relative to the forearm frame, vs bind
                Rh = W[idx[f'B_{s}_Arm2_Hand']][:3, :3]
                Rf = W[idx[f'B_{s}_Arm2_Forearm']][:3, :3]
                rel = np.linalg.inv(Rf) @ Rh
                rel0 = np.linalg.inv(fore_rest[s][:3, :3]) @ hand_rest[s][:3, :3]
                y1 = rel @ np.array([0, 1.0, 0])
                y0 = rel0 @ np.array([0, 1.0, 0])
                ang = np.degrees(np.arccos(np.clip(y1 @ y0 / np.linalg.norm(y1) / np.linalg.norm(y0), -1, 1)))
                r['wrist'] = max(r['wrist'], float(ang))
                S = W[idx[f'Socket_Blade_{s}']]
                ydir = S[:3, 1] / np.linalg.norm(S[:3, 1])
                samples = S[:3, 3] + np.outer(np.linspace(0.05, 1, 10) * 0.9 * fore_len, ydir)
                wb = winding(samples, occl)
                if (wb > 0.5).any():
                    r['blade_in'] += 1
                    r['blade_worst'] = [round(float(t), 3), s, int((wb > 0.5).sum())]
            feet = P[(np.isin(body[2], foot_k) * body[3]).sum(1) > 0.5]
            low = float(feet[:, 1].min())
            r['sole_min'] = min(r['sole_min'], low)
            r['sole_max'] = max(r['sole_max'], low)
        r['stretch_p99'] = round(max(r['stretch']), 3)
        del r['stretch']
        r['depth_cm'] = round(r['depth'] * UNIT_CM, 2)
        r['root_depth_cm'] = round(r['root_depth'] * UNIT_CM, 2)
        r['sole_cm'] = [round(r['sole_min'] * UNIT_CM, 2), round(r['sole_max'] * UNIT_CM, 2)]
        r['wrist'] = round(r['wrist'], 1)
        report[clip] = r
        print(clip, json.dumps({k: v for k, v in r.items() if k not in ('sole_min', 'sole_max', 'depth', 'root_depth')}),
              flush=True)
    report['_ring_points'] = {s: int(len(ring[s])) for s in 'LR'}
    report['_test_points'] = {s: int(len(test[s])) for s in 'LR'}
    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
