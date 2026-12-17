"""Hand gate (audit fix F4): per clip, how deep each hand (Hand and finger joints) goes into the body (every vertex off
the arm chains: torso, tail coils, head), LOD0 posed at 30 fps. Depth: a hand vertex behind the nearest posed body
triangle by centroid, within 40 mm of it. Prints per clip and side the deepest
point (mm) and the frames deeper than 5 mm; HAND GATE PASS when no clip goes past LIMIT.
Usage: hand_gate.py <glb> [clip ...]"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
import glb_pose as gp  # noqa: E402

LIMIT = 0.005
FPS = 30
HAND = ('Hand', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky')
ARM = ('Hand', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky', 'ForeArm', 'UpperArm', 'Clavicle', 'Shoulder', 'Elbow')


def main():
    g = gp.Glb(sys.argv[1])
    m = gp.Model(g)
    names = [n.get('name', '') for n in g.json['nodes']]
    jn = np.array([names[j] for j in m.joints])
    prim = m.primitives[0]
    dom = jn[prim['joints'][np.arange(len(prim['joints'])), prim['weights'].argmax(1)]]
    side = {s: np.flatnonzero([d.startswith(HAND) and d.endswith('_' + s) for d in dom]) for s in 'LR'}
    torso_v = np.array([not d.startswith(ARM) for d in dom])   # every body vertex off the arms
    T = prim['triangles']
    torso_t = T[torso_v[T].all(1)]
    clips = sys.argv[2:] or list(m.clips)
    worst_all = 0.0
    for clip in clips:
        times = m.clip_times(clip)
        grid = np.arange(times[0], times[-1] + 1e-6, 1 / FPS)
        res = {s: [] for s in 'LR'}
        for t in grid:
            pts = m.skinned_positions(m.world(m.sample(clip, float(t))))[0][0]
            a, b, c = pts[torso_t[:, 0]], pts[torso_t[:, 1]], pts[torso_t[:, 2]]
            cen = (a + b + c) / 3
            n = np.cross(b - a, c - a)
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
            tree = cKDTree(cen)
            for s in 'LR':
                h = pts[side[s]]
                # behind the closest triangle only (a point beside a curved torso is behind far triangles too)
                d, i = tree.query(h)
                depth = ((cen[i] - h) * n[i]).sum(1)
                res[s].append(float(np.where(d < .04, depth, 0).max(initial=0)))
        for s in 'LR':
            r = np.array(res[s])
            worst_all = max(worst_all, r.max())
            print(f'{clip:14s} {s} deepest {r.max() * 1000:5.1f} mm  frames > 5 mm {int((r > LIMIT).sum())}/{len(r)}')
    print('HAND GATE', 'PASS' if worst_all <= LIMIT else 'FAIL', f'deepest {worst_all * 1000:.1f} mm')


if __name__ == '__main__':
    main()
