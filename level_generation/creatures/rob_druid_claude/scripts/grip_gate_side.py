#!/usr/bin/env python3
"""rob_druid copy of rise_of_baa/scripts/grip_gate_rob.py with --side (L: the left hand, the palmar normal mirrored;
B_R_ below reads B_<side>_), 2026-12-11.

Grip gate for a held prop in the right hand, on every clip at <fps> (default 48, the viewer's rate).

The prop GLB's LOD0 mesh is placed in the space of the body's socket node (as the engine and review viewer attach
it). The handle is a cylinder: axis = principal axis of the prop vertices within --near m of the socket origin,
radius --radius, axial span --grip s0,s1 (metres along that axis from the near-vertex centre; prop_profile.py prints
it). Hand frame per frame from the joints: fwd = wrist -> MCP centroid (B_R_Finger1..4), across = pinky -> index MCP,
palmar normal = across x fwd (a right hand). Checks per frame:

  channel   the handle axis point nearest the MCP centroid lies on the palm side: palmar offset >= --min-palmar
            (cm) and within the palm's width (|across| <= half the index-pinky MCP span + 1 cm)
  wrap      per finger (index..little): the angles around the axis covered by that finger's skin within
            radius + 3 cm, in 15 deg bins, finger alone >= --min-finger deg (little finger --min-little); all hand
            skin in the finger's axial slab >= --min-closed deg (the axis is enclosed); closest finger skin within --max-gap cm of the surface
  thumb     the thumb touches: its closest skin within --max-gap cm of the handle surface, or (thumb over the index)
            within --max-gap + --vertex-spacing cm of the index or middle finger skin (vertex to vertex); and its
            covered sector lies on the far side of the axis from the palm (median angle >= 90 deg from the palm)
  back      no prop vertex above the back of the hand: in the hand's (fwd, across) footprint, 1 cm cells, the dorsal
            height of a prop vertex must stay under the highest hand / proximal-phalanx skin of its cell (+2 mm)
  inside    finger and thumb skin inside the handle by more than --max-inside cm (reported, gated)

Defaults calibrated on mm6_bar1's accepted solved sword fist (grip_check/bar1_reference/): index/middle/ring cover
150-180 deg, little 105, closed 210-315, finger gap <= 0.12 cm, thumb gap 0, thumb 148 deg round, palmar +2.2 cm,
index 0.34 cm into the grip, 0 above the back: it passes every frame of every clip.

Usage: grip_gate_rob.py <body glb> <prop glb> --socket Sword_R --radius 0.0205 --grip -0.10,0.58 [--near 0.12]
       [--fps 48] [--clips A,B] [--json out.json]
Exit 0 when every frame of every clip passes."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

FINGERS = {'thumb': 'B_R_Finger0', 'index': 'B_R_Finger1', 'middle': 'B_R_Finger2', 'ring': 'B_R_Finger3',
           'little': 'B_R_Finger4'}

ap = argparse.ArgumentParser()
ap.add_argument('body')
ap.add_argument('prop')
ap.add_argument('--socket', required=True)
ap.add_argument('--radius', type=float, required=True)
ap.add_argument('--grip', required=True)
ap.add_argument('--near', type=float, default=0.12)
ap.add_argument('--fps', type=float, default=48.0)
ap.add_argument('--clips')
ap.add_argument('--json')
ap.add_argument('--side', default='R', choices=('R', 'L'))
ap.add_argument('--min-palmar', type=float, default=1.0)
ap.add_argument('--min-finger', type=float, default=135.0)
ap.add_argument('--min-little', type=float, default=90.0)
ap.add_argument('--min-closed', type=float, default=210.0)
ap.add_argument('--max-gap', type=float, default=0.4)
ap.add_argument('--max-inside', type=float, default=0.4)
ap.add_argument('--vertex-spacing', type=float, default=0.3, help='cm allowed for skin-to-skin vertex distance')
args = ap.parse_args()
SD = f'B_{args.side}_'
FINGERS = {k: v.replace('B_R_', SD) for k, v in FINGERS.items()}

g = Glb(args.body)
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]

# hand-region vertices of every skinned primitive, with their dominant joint
hand_names = [n for n in jn if n == f'{SD}Hand' or n.startswith(f'{SD}Finger')]
hand_joint_idx = {jn.index(n) for n in hand_names}
sel = []
for pi, p in enumerate(m.primitives):
    if not p['skinned']:
        continue
    dom = p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)]
    k = np.where(np.isin(dom, list(hand_joint_idx)))[0]
    if len(k):
        sel.append((pi, k, dom[k]))
pos = np.concatenate([np.c_[m.primitives[pi]['positions'][k], np.ones(len(k))] for pi, k, _ in sel])
joi = np.concatenate([m.primitives[pi]['joints'][k] for pi, k, _ in sel])
wei = np.concatenate([m.primitives[pi]['weights'][k] for pi, k, _ in sel])
domn = np.array([jn[d] for _, _, ds in sel for d in ds])


def chain_of(name):
    if name == f'{SD}Hand':
        return 'palm'
    for f, pre in FINGERS.items():
        if name.startswith(pre):
            return f
    return '?'


group = np.array([chain_of(n) for n in domn])
# proximal segment of each finger (the joint named exactly B_R_FingerN): its knuckle forms the back of the fist
proximal = np.isin(domn, [f'{SD}Finger{k}' for k in (1, 2, 3, 4)])

prop = Glb(args.prop)
pnode = prop.json['nodes'][0]
P = prop.accessor(prop.json['meshes'][pnode['mesh']]['primitives'][0]['attributes']['POSITION']).astype(float)
near = P[np.linalg.norm(P, axis=1) < args.near]
c_loc = near.mean(0)
u_loc = np.linalg.eigh(np.cov((near - c_loc).T))[1][:, -1]
if u_loc[1] < 0:
    u_loc = -u_loc
s0, s1 = (float(x) for x in args.grip.split(','))
R = args.radius
Ph = np.c_[P, np.ones(len(P))]
sock = ni[args.socket]


def bins_deg(angles):
    return len(np.unique(np.floor(np.degrees(angles) / 15.0).astype(int) % 24)) * 15


def frame(clip, t):
    loc = m.sample(clip, t)
    W = m.world(loc)
    pal = W[m.joints] @ m.inverse_binds
    X = np.einsum('vij,vj->vi', np.einsum('vk,vkij->vij', wei, pal[joi]), pos)[:, :3]
    S = W[sock]
    a0 = S[:3, :3] @ c_loc + S[:3, 3]
    u = S[:3, :3] @ u_loc
    u /= np.linalg.norm(u)
    Pw = (Ph @ S.T)[:, :3]
    wrist = W[ni[f'{SD}Hand']][:3, 3]
    mcp = np.array([W[ni[f'{SD}Finger{k}']][:3, 3] for k in (1, 2, 3, 4)])
    mc = mcp.mean(0)
    fwd = mc - wrist
    fwd /= np.linalg.norm(fwd)
    acr = mcp[0] - mcp[3]
    span = np.linalg.norm(acr)
    acr = acr - fwd * (acr @ fwd)
    acr /= np.linalg.norm(acr)
    npal = np.cross(acr, fwd)
    if args.side == 'L':
        npal = -npal
    # channel: axis point nearest the MCP centroid, clamped to the grip span
    sc = np.clip((mc - a0) @ u, s0, s1)
    q = a0 + sc * u
    d = q - mc
    palmar = float(d @ npal) * 100
    across = float(d @ acr) * 100
    forward = float(d @ fwd) * 100
    # cylinder coordinates of the hand skin about the handle axis
    v = X - a0
    s = v @ u
    rv = v - np.outer(s, u)
    r = np.linalg.norm(rv, axis=1)
    on_grip = (s >= s0 - 0.01) & (s <= s1 + 0.01)
    e0 = -npal - u * (-npal @ u)  # angle 0 = from the axis toward the palm (dorsal direction)
    e0 /= np.linalg.norm(e0)
    e1 = np.cross(u, e0)
    ang = np.arctan2(rv @ e1, rv @ e0)
    out = {'t': round(t, 4), 'palmar_cm': round(palmar, 2), 'across_cm': round(across, 2),
           'forward_cm': round(forward, 2), 'half_span_cm': round(span * 50, 2)}
    fails = []
    if palmar < args.min_palmar:
        fails.append('channel')
    if abs(across) > span * 50 + 1.0:
        fails.append('channel_across')
    band = r < R + 0.03
    skin_k = on_grip & band  # any hand skin: palm, fingers, thumb
    inside = 0.0
    for f in ('index', 'middle', 'ring', 'little', 'thumb'):
        fk = (group == f) & on_grip
        gap = float((r[fk] - R).min()) * 100 if fk.any() else 99.0
        inside = max(inside, -gap)
        fb = fk & band
        cov = bins_deg(ang[fb]) if fb.sum() >= 3 else 0
        rec = {'gap_cm': round(gap, 2), 'cover_deg': cov}
        if f != 'thumb':
            if fb.sum() >= 3:
                lo, hi = s[fb].min() - 0.005, s[fb].max() + 0.005
                rec['closed_deg'] = bins_deg(ang[skin_k & (s >= lo) & (s <= hi)])
            else:
                rec['closed_deg'] = 0
            need = args.min_little if f == 'little' else args.min_finger
            if cov < need or rec['closed_deg'] < args.min_closed or gap > args.max_gap:
                fails.append(f'wrap_{f}')
        else:
            med = float(np.degrees(np.abs(np.angle(np.mean(np.exp(1j * ang[fb])))))) if fb.sum() else 0.0
            rec['far_side_deg'] = round(med, 1)
            fing = np.isin(group, ['index', 'middle'])
            tf = float(cKDTree(X[fing]).query(X[group == 'thumb'])[0].min()) * 100
            rec['to_fingers_cm'] = round(tf, 2)
            if min(gap, tf - args.vertex_spacing) > args.max_gap or med < 90.0:
                fails.append('thumb')
        out[f] = rec
    out['inside_cm'] = round(max(inside, 0.0), 2)
    if inside > args.max_inside:
        fails.append('inside')
    # back of hand: footprint cells of the palm and proximal phalanges
    top = (group == 'palm') | proximal
    rel = X[top] - wrist
    fh, ah, dh = rel @ fwd, rel @ acr, -(rel @ npal)
    cells = {}
    for key, hgt in zip(zip(np.floor(fh * 100).astype(int), np.floor(ah * 100).astype(int)), dh):
        cells[key] = max(cells.get(key, -1.0), hgt)
    pr = Pw - wrist
    pf, pa, pd = pr @ fwd, pr @ acr, -(pr @ npal)
    above, worst = 0, 0.0
    for kf, ka, hgt in zip(np.floor(pf * 100).astype(int), np.floor(pa * 100).astype(int), pd):
        top_h = cells.get((kf, ka))
        if top_h is not None and hgt > top_h + 0.002:
            above += 1
            worst = max(worst, (hgt - top_h) * 100)
    out['above_back'] = above
    out['above_back_cm'] = round(worst, 2)
    if above:
        fails.append('back')
    out['fails'] = fails
    return out


clips = args.clips.split(',') if args.clips else list(m.clips)
report = {'body': str(args.body), 'prop': str(args.prop), 'socket': args.socket, 'radius_m': R,
          'grip': [s0, s1], 'fps': args.fps, 'clips': {}}
all_ok = True
for clip in clips:
    dur = m.clip_times(clip)[-1]
    n = max(2, int(round(dur * args.fps)) + 1)
    rows = [frame(clip, float(t)) for t in np.linspace(0.0, dur, n)]
    bad = [r for r in rows if r['fails']]
    kinds = sorted({f for r in bad for f in r['fails']})
    worst_f = min(min(r[f]['cover_deg'] for f in ('index', 'middle', 'ring', 'little')) for r in rows)
    worst_c = min(min(r[f]['closed_deg'] for f in ('index', 'middle', 'ring', 'little')) for r in rows)
    summary = {'frames': n, 'failing_frames': len(bad), 'fail_kinds': kinds,
               'palmar_cm_min': min(r['palmar_cm'] for r in rows), 'palmar_cm_max': max(r['palmar_cm'] for r in rows),
               'across_cm_maxabs': max(abs(r['across_cm']) for r in rows),
               'finger_cover_min_deg': worst_f, 'finger_closed_min_deg': worst_c,
               'finger_gap_max_cm': max(max(r[f]['gap_cm'] for f in ('index', 'middle', 'ring', 'little'))
                                        for r in rows),
               'thumb_gap_max_cm': max(r['thumb']['gap_cm'] for r in rows),
               'thumb_to_fingers_max_cm': max(r['thumb']['to_fingers_cm'] for r in rows),
               'thumb_far_side_min_deg': min(r['thumb']['far_side_deg'] for r in rows),
               'inside_max_cm': max(r['inside_cm'] for r in rows),
               'above_back_max_verts': max(r['above_back'] for r in rows),
               'above_back_max_cm': max(r['above_back_cm'] for r in rows)}
    all_ok &= not bad
    report['clips'][clip] = {'summary': summary, 'frames': rows}
    print(f"{clip:10s} {'PASS' if not bad else 'FAIL'} {len(bad):3d}/{n:3d} {','.join(kinds) or '-':40s} "
          f"palmar {summary['palmar_cm_min']:+5.1f}..{summary['palmar_cm_max']:+5.1f} across {summary['across_cm_maxabs']:4.1f} "
          f"cover {worst_f:3d} closed {worst_c:3d} fgap {summary['finger_gap_max_cm']:5.2f} "
          f"thumb gap {summary['thumb_gap_max_cm']:5.2f} to fingers {summary['thumb_to_fingers_max_cm']:5.2f} far {summary['thumb_far_side_min_deg']:5.1f} "
          f"inside {summary['inside_max_cm']:4.2f} back {summary['above_back_max_verts']:3d} "
          f"({summary['above_back_max_cm']:.1f} cm)", flush=True)
report['pass'] = bool(all_ok)
if args.json:
    Path(args.json).write_text(json.dumps(report, indent=1))
print('GRIP', 'PASS' if all_ok else 'FAIL')
sys.exit(0 if all_ok else 1)
