#!/usr/bin/env python3
"""D-243 grip gate for the orc's spear and shield on xeen_ogr (remake_d).

    grip_gate.py [--body <xeen_ogr.glb>] [--fps 30] [--grip-y -0.05] [--spear-scale 1.0] [--json out.json]

The spear is placed on the ogre's own sword grip: item +y along the sword axis (the `Sword` node's +y, the MM6 ogre's
blade), the item origin (the orc's grip point: butt 0.86 below, tip 0.99 above) at the sword grip centre. The shield is
measured as a disc strapped to the outside of the left forearm. For every frame of every bound clip it reports:

- spear: how deep shaft sample points sit inside the body (nearest body triangle, signed along its normal), ignoring
  the right hand, fingers and the `Sword` node; the lowest point of the shaft (floor at y=0, living clips only);
- fist: the distance of the shaft axis from the right fingers' middle joints (a closed fist holds the axis);
- shield: body vertices inside the disc volume, ignoring the left forearm, hand and fingers.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'remake_c'))
import scene_lib as sl          # noqa: E402

ROOT = HERE.parents[3]
CLIPS = ['Standing', 'Walking', 'Jog', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead']
LIVING = {'Standing', 'Walking', 'Jog', 'Sprint', 'Attack', 'Hit', 'Fidget'}
BUTT, TIP, SHAFT_R = -0.861, 0.988, 0.019


def posed_body(model, worlds):
    """Triangle centroids, unit normals and the strongest joint name of each triangle (LOD0)."""
    bi = model.body_node()
    skin = model.doc['skins'][model.nodes[bi]['skin']]
    ibm = model.acc(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    joints = np.stack([worlds[j] @ ibm[k] for k, j in enumerate(skin['joints'])])
    jname = np.array([model.nodes[j].get('name', '') for j in skin['joints']])
    cs, ns, bs, vs, vb = [], [], [], [], []
    for prim in model.doc['meshes'][0]['primitives']:
        a = prim['attributes']
        pos = model.acc(a['POSITION']).astype(float)
        jn, wt = model.influences(a)
        mats = np.einsum('vk,vkij->vij', wt, joints[jn])
        p = np.einsum('vij,vj->vi', mats[:, :3, :3], pos) + mats[:, :3, 3]
        strongest = jname[jn[np.arange(len(jn)), wt.argmax(1)]]
        idx = model.acc(prim['indices']).reshape(-1, 3).astype(np.int64)
        t = p[idx]
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        ln = np.linalg.norm(n, axis=1)
        ok = ln > 1e-12
        cs.append(t[ok].mean(1)); ns.append(n[ok] / ln[ok, None]); bs.append(strongest[idx[ok, 0]])
        vs.append(p); vb.append(strongest)
    return np.concatenate(cs), np.concatenate(ns), np.concatenate(bs), np.concatenate(vs), np.concatenate(vb)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--body', default=str(ROOT / 'assets_source/worlds/xeen/models/xeen_ogr.glb'))
    ap.add_argument('--fps', type=float, default=30)
    ap.add_argument('--grip-y', type=float, default=-0.05)
    ap.add_argument('--spear-scale', type=float, default=1.0)
    ap.add_argument('--shield-radius', type=float, default=0.31)
    ap.add_argument('--json')
    args = ap.parse_args()
    model = sl.Model(args.body)
    sword = model.by_name['Sword']
    fingers = [model.by_name[n] for n in ('B_R_Finger11', 'B_R_Finger21', 'B_R_Finger41')]
    hand_r = lambda b: b.startswith('B_R_Finger') or b in ('B_R_Hand', 'Sword')       # noqa: E731
    arm_l = lambda b: b.startswith('B_L_Finger') or b in ('B_L_Hand', 'B_L_Forearm', 'B_L_ForearmTwist')  # noqa: E731
    ys = np.linspace(BUTT, TIP, 60) * args.spear_scale
    report = {}
    for clip in CLIPS:
        length = model.clip_length(clip)
        times = np.arange(0, length + 1e-6, 1 / args.fps)
        worst_depth, worst_t, low, fist, shield_hits = 0.0, 0.0, 9.0, 0.0, 0
        depth_frames = 0
        for t in times:
            w = model.worlds(clip, float(t))
            c, n, b, verts, vb = posed_body(model, w)
            keep = ~np.vectorize(hand_r)(b)
            tree = cKDTree(c[keep])
            cn = n[keep]
            m = w[sword]
            pts = (m[:3, :3] @ np.stack([np.zeros_like(ys), ys + args.grip_y, np.zeros_like(ys)])).T + m[:3, 3]
            d, k = tree.query(pts)
            signed = np.einsum('ij,ij->i', pts - c[keep][k], cn[k])
            # inside: behind the nearest triangle; the shaft's own radius counts as contact
            depth = np.where(signed < 0, -signed + SHAFT_R, np.maximum(0, SHAFT_R - d))
            dmax = float(depth.max())
            if dmax > 0.03:
                depth_frames += 1
            if dmax > worst_depth:
                worst_depth, worst_t = dmax, float(t)
            if clip in LIVING:
                low = min(low, float(pts[:, 1].min()))
            axis0, axis1 = pts[0], pts[-1]
            u = (axis1 - axis0) / np.linalg.norm(axis1 - axis0)
            for f in fingers:
                q = w[f][:3, 3] - axis0
                fist = max(fist, float(np.linalg.norm(q - u * np.dot(q, u))))
            # shield: a disc of the given radius on the outside of the left forearm (forearm axis = normal's plane)
            fa = w[model.by_name['B_L_Forearm']][:3, 3]
            ha = w[model.by_name['B_L_Hand']][:3, 3]
            centre = fa + 0.55 * (ha - fa)
            along = (ha - fa) / np.linalg.norm(ha - fa)
            # outward = away from the body's spine
            spine = w[model.by_name['B_Spine2']][:3, 3] if 'B_Spine2' in model.by_name else w[model.by_name['B_Spine']][:3, 3]
            out = centre - spine
            out = out - along * np.dot(out, along)
            out /= np.linalg.norm(out)
            disc_c = centre + out * 0.07
            sel = ~np.vectorize(arm_l)(vb)
            q = verts[sel] - disc_c
            h = q @ out
            r = np.linalg.norm(q - np.outer(h, out), axis=1)
            shield_hits = max(shield_hits, int(((h > -0.03) & (h < 0.10) & (r < args.shield_radius)).sum()))
        report[clip] = {'frames': len(times), 'spear_depth_cm': round(worst_depth * 100, 1), 'at_s': round(worst_t, 3),
                        'frames_over_3cm': depth_frames,
                        'lowest_cm': None if clip not in LIVING else round(low * 100, 1),
                        'fist_axis_cm': round(fist * 100, 1), 'shield_hits': shield_hits}
        print(clip, report[clip], flush=True)
    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
