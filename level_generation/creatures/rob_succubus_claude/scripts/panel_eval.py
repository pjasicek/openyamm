"""Gown panel gate (coordinator, 2026-12-11), before and after panel_thigh.py.

1. The same 272 triangles: the LOD0 triangles dominated by the Skirt joint in the reference GLB (v3/v5: the pelvis-led
   panel rows), matched into the test GLB by rest centroid. Per clip, at 30 fps as motion_audit.py: the area share of
   them bad (stretch s1 > 1.6, squash s2 < 0.55 or folded against the skinned normal), its maximum over the clip, and
   that minus Standing's.
2. Off the legs: every part-6 panel vertex against the leg skin (part-1 triangles led by a thigh, calf or foot joint),
   3 surface samples per triangle with its normal; a vertex is inside when the nearest sample within 6 cm has it behind
   by more than 0.7 of the distance. Per clip the deepest and the frames with any vertex over 1 cm. Run on both GLBs:
   the reference's numbers are the baseline (the panels' inner faces touch the hips at rest).
3. The corpse: part-6 vertex positions in Dead and at the end of Death against the reference: max and p95 distance.
Usage: panel_eval.py <reference glb> <test glb> [--clips a,b] [--fps 30]"""
import argparse
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import motion_audit as ma  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument('ref'); ap.add_argument('test')
ap.add_argument('--clips', default=''); ap.add_argument('--fps', type=float, default=30)
ap.add_argument('--parts', default=str(Path(__file__).resolve().parents[2] / 'rob_witch_claude' / 'work' / 'head_tris.npz'))
o = ap.parse_args()
D = np.load(o.parts)
PC = D['p'].mean(1); PC = np.stack([PC[:, 0], PC[:, 2], -PC[:, 1]], 1)
PV = D['p'].reshape(-1, 3); PV = np.stack([PV[:, 0], PV[:, 2], -PV[:, 1]], 1); PVP = np.repeat(D['part'], 3)
BARY = np.array([[2 / 3, 1 / 6, 1 / 6], [1 / 6, 2 / 3, 1 / 6], [1 / 6, 1 / 6, 2 / 3]])


def setup(path):
    a = ma.Audit(path)
    cc = a.rest[a.tris].mean(1)
    d, k = cKDTree(PC).query(cc); a.tpart = np.where(d < 1e-4, D['part'][k], -1)
    d, k = cKDTree(PV).query(a.rest); a.vpart = np.where(d < 1e-4, PVP[k], -1)
    leg = [i for i, n in enumerate(a.joint_names) if any(f' {t}' in n for t in ('Thigh', 'Calf', 'Foot'))]
    a.legtris = np.nonzero((a.tpart == 1) & np.isin(a.tri_joint, leg) & a.valid)[0]
    a.panelv = np.nonzero(a.vpart == 6)[0]
    return a


R = setup(o.ref); T = setup(o.test)
sk = R.joint_names.index('Skirt')
ref_set = R.rest[R.tris[R.tri_joint == sk]].mean(1)
d, k = cKDTree(T.rest[T.tris].mean(1)).query(ref_set)
assert d.max() < 1e-4, f'set not matched: {d.max()}'
SET = np.zeros(len(T.tris), bool); SET[k] = True
# vertex correspondence for the corpse check
d, vk = cKDTree(T.rest).query(R.rest[R.panelv]); assert d.max() < 1e-4
print(f'SET {SET.sum()} triangles, area {T.rest_area[SET].sum():.4f} m2; panel vertices {len(R.panelv)}; '
      f'leg triangles {len(T.legtris)}')


def leg_depth(a, posed):
    tri = a.tris[a.legtris]; A, B, C = posed[tri[:, 0]], posed[tri[:, 1]], posed[tri[:, 2]]
    n = np.cross(B - A, C - A); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    S = np.einsum('kb,fbc->fkc', BARY, np.stack([A, B, C], 1)).reshape(-1, 3); N = np.repeat(n, 3, 0)
    pts = posed[a.panelv]
    dist, i = cKDTree(S).query(pts, distance_upper_bound=0.06)
    ok = np.isfinite(dist); dep = np.zeros(len(pts))
    v = pts[ok] - S[i[ok]]
    behind = np.einsum('ij,ij->i', v, N[i[ok]]) < -0.7 * dist[ok]
    dep[np.where(ok)[0][behind]] = dist[ok][behind]
    return dep


clips = [c for c in T.model.clips if not o.clips or c in o.clips.split(',')]
res = {}
for clip in clips:
    row = {}
    for tag, a in (('ref', R), ('new', T)):
        times = a.model.clip_times(clip)
        ts = np.linspace(times[0], times[-1], max(2, int(round((times[-1] - times[0]) * o.fps)) + 1))
        sset = SET if tag == 'new' else (R.tri_joint == sk)
        tot = a.rest_area[sset & a.valid].sum()
        worst, wt, deep, dt, over = 0.0, 0.0, 0.0, 0.0, 0
        for t in ts:
            posed, scale, palette, world = a.pose(clip, float(t))
            s1, s2, fold, live = a.deformation(posed, scale, palette)
            bad = live & sset & ((s1 > 1.6) | (s2 < 0.55) | fold)
            sh = a.rest_area[bad].sum() / tot
            if sh > worst: worst, wt = sh, t
            dp = leg_depth(a, posed).max()
            if dp > deep: deep, dt = dp, t
            over += dp > 0.01
        row[tag] = (worst, wt, deep, dt, over)
    res[clip] = row
st = {tag: res.get('Standing', {}).get(tag, (0,))[0] for tag in ('ref', 'new')}
print(f"{'clip':13s} | bad share ref -> new (beyond Standing)        | panel into legs ref -> new (frames > 1 cm)")
for clip, row in res.items():
    r, n = row['ref'], row['new']
    print(f"{clip:13s} | {100 * r[0]:5.1f} % -> {100 * n[0]:5.1f} % at {n[1]:.2f} s ({100 * (n[0] - st['new']):+5.1f}) "
          f"| {100 * r[2]:4.1f} cm ({r[4]}) -> {100 * n[2]:4.1f} cm at {n[3]:.2f} s ({n[4]})")
for clip, at in (('Dead', 0.0), ('Death', None)):
    if clip not in T.model.clips: continue
    t = at if at is not None else T.model.clip_times(clip)[-1]
    pr = R.pose(clip, t)[0][R.panelv]; pn = T.pose(clip, t)[0][vk]
    dd = np.linalg.norm(pr - pn, axis=1)
    print(f'CORPSE {clip} t {t:.2f}: panel vertices moved max {100 * dd.max():.1f} cm, p95 {100 * np.percentile(dd, 95):.1f} cm, '
          f'mean {100 * dd.mean():.1f} cm')
