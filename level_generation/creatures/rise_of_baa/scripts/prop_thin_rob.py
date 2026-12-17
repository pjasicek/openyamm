#!/usr/bin/env python3
"""Thin a held prop's handle where the hand holds it, so a hand of the model's size can close round it.

The handle axis is the principal axis of LOD0's vertices within --near m of the origin (the socket), as
fist_solve_rob.py and prop_profile.py take it. Every mesh (all LODs) moves its vertices with axial position s below
--s-end towards the axis by --scale (radially, in the prop's own space); from --s-end to --s-taper the scale returns
linearly to 1, so the haft widens back to its own radius before the head. UVs, normals and everything else stay.

A grip in the middle of a prop (a club held by its wrist): --at x,y,z takes the axis from the vertices within --near
of that prop-local point instead of the origin (s is then measured from their centroid), and --s-start/--s-lead
bound the thinned band below too: full scale from --s-start to --s-end, back to 1 over --s-lead .. --s-start and
--s-end .. --s-taper.

Usage: prop_thin_rob.py <prop glb> <out glb> --scale 0.7 --s-end 0.16 --s-taper 0.29 [--near 0.12 --max-r 0.03]
       [--at x,y,z --s-start -0.05 --s-lead -0.09]
(--max-r: only vertices within this distance of the axis move; the head and anything wide stay)."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('prop')
ap.add_argument('out')
ap.add_argument('--scale', type=float, required=True)
ap.add_argument('--s-end', type=float, required=True)
ap.add_argument('--s-taper', type=float, required=True)
ap.add_argument('--near', type=float, default=0.12)
ap.add_argument('--max-r', type=float, default=0.03)
ap.add_argument('--at', help='x,y,z: the prop-local point the handle axis is fitted round (default the origin)')
ap.add_argument('--s-start', type=float, default=None)
ap.add_argument('--s-lead', type=float, default=None)
args = ap.parse_args()

g = Glb(args.prop)
doc = g.json
P0 = g.accessor(doc['meshes'][doc['nodes'][0]['mesh']]['primitives'][0]['attributes']['POSITION']).astype(float)
at = np.array([float(x) for x in args.at.split(',')]) if args.at else np.zeros(3)
near = P0[np.linalg.norm(P0 - at, axis=1) < args.near]
c = near.mean(0)
u = np.linalg.eigh(np.cov((near - c).T))[1][:, -1]
if u[1] < 0:
    u = -u
done = set()
moved = {}
for mi, mesh in enumerate(doc['meshes']):
    for prim in mesh['primitives']:
        ai = prim['attributes']['POSITION']
        if ai in done:
            continue
        done.add(ai)
        acc = doc['accessors'][ai]
        view = doc['bufferViews'][acc['bufferView']]
        if acc['componentType'] != 5126 or view.get('byteStride', 0) not in (0, 12):
            raise SystemExit(f'accessor {ai} is not tightly packed float32')
        P = g.accessor(ai).astype(float)
        v = P - c
        s = v @ u
        radial = v - np.outer(s, u)
        r = np.linalg.norm(radial, axis=1)
        f = np.where(s <= args.s_end, args.scale,
                     np.where(s >= args.s_taper, 1.0,
                              args.scale + (1 - args.scale) * (s - args.s_end) / (args.s_taper - args.s_end)))
        if args.s_start is not None:  # a band: back to full radius below s_start too
            lead = args.s_lead if args.s_lead is not None else args.s_start
            f = np.where(s >= args.s_start, f, np.where(s <= lead, 1.0, args.scale + (1 - args.scale) *
                                                        (args.s_start - s) / max(args.s_start - lead, 1e-9)))
        f = np.where(r <= args.max_r, f, 1.0)
        Pn = c + np.outer(s, u) + radial * f[:, None]
        start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
        data = np.ascontiguousarray(Pn, np.float32).tobytes()
        g.bin[start:start + len(data)] = data
        acc['min'] = Pn.min(0).astype(float).tolist()
        acc['max'] = Pn.max(0).astype(float).tolist()
        moved[mesh.get('name', str(mi))] = int((f < 1).sum())
g.write(args.out)
Path(args.out + '.thin.json').write_text(json.dumps({'prop': args.prop, 'scale': args.scale, 's_end': args.s_end, 'at': at.tolist(),
                                                     's_start': args.s_start, 's_lead': args.s_lead,
                                                     's_taper': args.s_taper, 'axis': u.tolist(), 'centre': c.tolist(),
                                                     'vertices_moved': moved}, indent=1))
print('WROTE', args.out, moved)
