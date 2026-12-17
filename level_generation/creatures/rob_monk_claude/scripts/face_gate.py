"""T2R face graft gate: head penetration in every clip. The grafted face (work/face_graft.npz, 100 % B_Head) and the
monk's LOD0 (8 influences; the hood is partly B_Spine2) are posed at the bind pose and at every key time of every
clip (union of the clip's sampler inputs). Per frame:
  - face -> hood: min distance of face vertices to hood triangles; hood -> face: min distance of hood vertices to
    face triangles;
  - face -> body: min distance to every other LOD0 triangle near the head (cowl, robe, hands, ...), plate excepted;
    face -> plate (the dark backdrop) separately;
  - crossings: edges of the face through body triangles and body edges through face triangles (0 = no clipping);
  - outside: face vertices whose segment to a cavity anchor (bind (-0.005, 1.52, 0.08), carried by B_Head) crosses the
    hood an odd number of times (on the far side of a hood wall: poking through).
Writes review/face_graft/gate_clips.json and prints the worst frame per clip.
Usage: face_gate.py [face npz, default work/face_graft.npz] [--every N: every Nth key] [--clip C ...]"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import facelib as fl  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("face", nargs="?", default=str(HERE / "work" / "face_graft.npz"))
ap.add_argument("--every", type=int, default=1)
ap.add_argument("--clip", action="append", help="only these clips")
ap.add_argument("--no-bind", action="store_true", help="leave out the bind pose")
ap.add_argument("--out", help="json path (default review/face_graft/gate_clips[_partial].json)")
ap.add_argument("--mesh", type=int, default=0, help="Monk mesh index (1 = Monk_LOD1, with --labels)")
ap.add_argument("--labels", default=str(HERE / "work" / "face_piece_labels.npy"), help="piece label per triangle")
a = ap.parse_args()
every = a.every
f = np.load(a.face)
FV, FT = f['V'], f['T']
mon = fl.Posed(HERE / 'base' / 'mm6_mnk1.glb', a.mesh)
m = mon.model
hk = mon.names.index('B_Head')
pl = np.load(a.labels)
hood_T = mon.T[pl == 7]
plate_T = mon.T[pl == 8]
body_T = mon.T[pl != 8]
body_piece = pl[pl != 8]
ANCHOR = np.array([-0.005, 1.52, 0.08, 1.0])
poses = [] if a.no_bind else [('bind', None, 0.0)]
for clip in (a.clip or m.clips):
    ts = m.clip_times(clip)
    poses += [(clip, clip, t) for t in ts[::every]]
rows = []
for label, clip, t in poses:
    X, world = mon.pose(clip, t)
    Hm = world[m.joints[hk]] @ m.inverse_binds[hk]
    FX = (np.c_[FV, np.ones(len(FV))] @ Hm.T)[:, :3]
    c = FX.mean(0)
    nsel = np.linalg.norm(X[body_T].mean(1) - c, axis=1) < 0.3
    near, near_piece = body_T[nsel], body_piece[nsel]
    d_hood, _ = fl.min_dist(FX, X, hood_T)
    hv = np.unique(hood_T)
    d_hood_face, _ = fl.min_dist(X[hv], FX, FT)
    d_body, arg = fl.min_dist(FX, X, near)
    d_plate, _ = fl.min_dist(FX, X, plate_T)
    cross = fl.intersections(FX, FT, X, near)
    cross_by = {int(p): fl.intersections(FX, FT, X, near[near_piece == p]) for p in np.unique(near_piece)} if cross else {}
    cross_by = {k: v for k, v in cross_by.items() if v}
    anchor = (Hm @ ANCHOR)[:3]
    outside = int((fl.seg_tri_hits(FX, np.repeat(anchor[None], len(FX), 0), X, hood_T) % 2).sum())
    worst = int(d_body.argmin())
    rows.append({'clip': label, 't': round(float(t), 4), 'face_hood_mm': round(float(d_hood.min()) * 1000, 2),
                 'hood_face_mm': round(float(d_hood_face.min()) * 1000, 2),
                 'face_body_mm': round(float(d_body.min()) * 1000, 2),
                 'face_plate_mm': round(float(d_plate.min()) * 1000, 2), 'crossings': cross, 'crossings_by_piece': cross_by,
                 'closest_piece': int(near_piece[arg[int(d_body.argmin())]]), 'outside': outside,
                 'worst_vertex_bind': np.round(FV[worst], 4).tolist()})
    print(json.dumps(rows[-1]), flush=True)
out = Path(a.out) if a.out else HERE / "review" / "face_graft" / ("gate_clips.json" if not a.clip else "gate_clips_partial.json")
summary = {}
for r in rows:
    s = summary.setdefault(r['clip'], {'frames': 0, 'face_hood_mm': 1e9, 'hood_face_mm': 1e9, 'face_body_mm': 1e9,
                                       'face_plate_mm': 1e9, 'crossings': 0, 'outside': 0})
    s['frames'] += 1
    for k in ('face_hood_mm', 'hood_face_mm', 'face_body_mm', 'face_plate_mm'):
        if r[k] < s[k]:
            s[k] = r[k]
            s[k + '_t'] = r['t']
    s['crossings'] = max(s['crossings'], r['crossings'])
    s['outside'] = max(s['outside'], r['outside'])
worst = min(rows, key=lambda r: r['face_body_mm'])
total = {'frames': len(rows), 'min_face_hood_mm': min(r['face_hood_mm'] for r in rows),
         'min_hood_face_mm': min(r['hood_face_mm'] for r in rows),
         'min_face_body_mm': worst['face_body_mm'], 'worst': {'clip': worst['clip'], 't': worst['t']},
         'max_crossings': max(r['crossings'] for r in rows), 'max_outside': max(r['outside'] for r in rows),
         'min_face_plate_mm': min(r['face_plate_mm'] for r in rows), 'face_tris': int(len(FT))}
out.write_text(json.dumps({'summary': total, 'per_clip': summary, 'frames': rows}, indent=1))
for k, s in summary.items():
    print(k, s)
print('TOTAL', total)
print('wrote', out)
