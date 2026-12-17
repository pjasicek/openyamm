"""Gate for the Water spirit's rigid plates (tail fluke, B's hip fins) on every clip, LOD0 posed at 30 fps:
- floor: the plates' lowest point per clip (m), and the lowest point of the whole mesh;
- into the body: triangles of a plate that cut a body triangle more than two joints away in the skeleton (the tail
  coils, the arms, the hands; the plate's own joint and its neighbours are where it is fixed, so they are skipped), as
  extra_clip_gates counts body in body; per clip the frames with a cut, the most cuts in a frame, and the joints hit.
  The root zone (where a plate is set into the tail tip or the hip in the bind pose, rest_roots) is not gated.
Prints PART GATE PASS when no plate dips below FLOOR_TOL and no frame has a cut.
Usage: part_gate.py <glb> [clip ...]"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import extra_clip_gates as ecg  # noqa: E402
from fluke_parts import components  # noqa: E402

FLOOR_TOL = -0.010   # the base's own Dead and Death reach -0.008
ROOT = 0.03          # m: margin round the plate triangles that cut the body in the bind pose (the root zone)


def plate_triangles(body):
    """Triangle mask (over body.tris) of the LOD0 plates: components fully on Tail_27 or Pelvis."""
    m = body.model
    mask = []
    for p in m.primitives:
        T = p['triangles']
        P = p['positions']
        k, lab = components(P, T)
        part = np.zeros(len(P), bool)
        if p['skinned']:
            w = p['weights']
            jn = np.array(m.joints)[p['joints']]
            for c in range(k):
                v = np.nonzero(lab == c)[0]
                if len(v) == len(P) or len(v) < 8:
                    continue
                for joint in ('Tail_27', 'Pelvis'):
                    node = body.names.index(joint)
                    if (w[v] * (jn[v] == node)).sum() / w[v].sum() > 0.99:
                        part[v] = True
        mask.append(part[T].all(axis=1))
    return np.concatenate(mask)


def cuts(body, V, plate, skip_near=True):
    T = body.tris
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    cen = (a + b + c) / 3
    rad = np.max(np.stack([np.linalg.norm(x - cen, axis=1) for x in (a, b, c)]), axis=0)
    pi = np.nonzero(plate)[0]
    oi = np.nonzero(~plate)[0]
    tree = cKDTree(cen[oi])
    r = 2 * float(np.percentile(rad, 99))
    pairs = [(i, oi[j]) for i, js in zip(pi, tree.query_ball_point(cen[pi], r)) for j in js]
    if not pairs:
        return 0, [], []
    i, j = np.array(pairs).T
    ok = ~body.near[body.tri_joint[i], body.tri_joint[j]] if skip_near else np.ones(len(i), bool)
    ok &= np.linalg.norm(cen[i] - cen[j], axis=1) <= rad[i] + rad[j]
    i, j = i[ok], j[ok]
    if not len(i):
        return 0, [], []
    hit = ecg.seg_tri(V, T[i], T[j]) | ecg.seg_tri(V, T[j], T[i])
    return int(hit.sum()), [body.names[x] for x in body.tri_joint[j[hit]]], np.unique(i[hit])


def rest_roots(body, plate):
    """Root zone: the plate triangles that cut the body in the bind pose (any joint: the plate is set into the tail tip
    or the hip there), and every plate triangle with a corner within ROOT of theirs."""
    V0 = np.concatenate([p['positions'] for p in body.model.primitives])
    _, _, hit = cuts(body, V0, plate, skip_near=False)
    root = np.zeros(len(plate), bool)
    if len(hit):
        rv = np.unique(body.tris[hit])
        tree = cKDTree(V0[rv])
        pt = np.nonzero(plate)[0]
        d = np.min([tree.query(V0[body.tris[pt, k]])[0] for k in range(3)], axis=0)
        root[pt[d < ROOT]] = True
    return root


def main():
    body = ecg.Body(sys.argv[1])
    plate = plate_triangles(body)
    root = rest_roots(body, plate)
    pverts = np.unique(body.tris[plate])
    clips = sys.argv[2:] or list(body.model.clips)
    print('plates', int(plate.sum()), 'triangles, of which', int(root.sum()), 'in the roots (not gated for cuts)')
    ok = True
    for clip in clips:
        low, low_t, all_low, frames_cut, worst, hit = 9.0, 0.0, 9.0, 0, 0, Counter()
        for t in ecg.frames(body.model, clip, 30):
            V = body.posed(clip, t)[0]
            y = float(V[pverts, 1].min())
            if y < low:
                low, low_t = y, float(t)
            all_low = min(all_low, float(V[:, 1].min()))
            n, joints, _ = cuts(body, V, plate & ~root)
            if n:
                frames_cut += 1
                worst = max(worst, n)
                hit.update(joints)
        bad = low < FLOOR_TOL or frames_cut > 0
        ok &= not bad
        print(f'{clip:10s} plate low {low:+.3f} at {low_t:.2f}s (mesh low {all_low:+.3f}); frames with a cut '
              f'{frames_cut}, most cuts {worst}, joints {dict(hit.most_common(4))} {"FAIL" if bad else "ok"}')
    print('PART GATE', 'PASS' if ok else 'FAIL')


if __name__ == '__main__':
    main()
