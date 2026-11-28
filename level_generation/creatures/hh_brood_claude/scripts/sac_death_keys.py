"""H-62: the Brood Mother's egg sac slumps onto the floor in Death and lies there in Dead. The corpse rests on its
side propped on its curled legs (abdomen about 0.9 m up), so the sac, which follows Abd2, would float; here
Socket_Sac gets rotation/translation/scale keys in Death and Dead that swing the sac about its neck (where it joins
the abdomen) down toward the floor, eased in from START to GROUND s, until its lowest point rests on the floor
(glTF y = 0, exact from GROUND s on and in Dead). The pulse (uniform scale keys) is kept. Evaluated with glb_pose
(hierarchy, samplers, as the engine); only Socket_Sac's channels of the two clips change (new accessors appended).
Living clips are untouched. Run it on the body GLB after lod_repair (it does not touch meshes or materials).
Usage: sac_death_keys.py <body_in.glb> <sac.glb> <body_out.glb>"""
import sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parent / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, matrix_quaternion  # noqa: E402
START, GROUND = 0.45, 1.1          # Death: the sac starts to slump; the corpse is grounded from GROUND on


def ss(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)


def rotation(axis, angle):
    axis = axis / np.linalg.norm(axis)
    k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(angle) * k + (1 - np.cos(angle)) * k @ k


def main(body_in, sac_path, body_out):
    g = Glb(body_in); m = Model(g)
    names = [n.get('name') for n in g.json['nodes']]
    socket = names.index('Socket_Sac'); parent = m.parent[socket]
    s = Glb(sac_path)
    sp = s.accessor(s.json['meshes'][0]['primitives'][0]['attributes']['POSITION']).astype(np.float64)
    # Neck: the end of the long (principal) axis with the smaller cross-section.
    c = sp.mean(0); u, _, vt = np.linalg.svd(sp - c, full_matrices=False); axis = vt[0]
    proj = (sp - c) @ axis; lo, hi = proj.min(), proj.max(); span = hi - lo
    ends = [sp[proj < lo + .1 * span], sp[proj > hi - .1 * span]]
    spread = [np.linalg.norm(e - e.mean(0), axis=1).mean() for e in ends]
    neck_s = ends[0 if spread[0] < spread[1] else 1].mean(0)
    hom = np.c_[sp, np.ones(len(sp))]
    for clip in ('Death', 'Dead'):
        animation = g.json['animations'][m.clips[clip]]
        times = np.array(m.clip_times(clip))
        poses = [m.world(m.sample(clip, t)) for t in times]
        keys = {'translation': [], 'rotation': [], 'scale': []}
        report = []
        for t, w in zip(times, poses):
            M = w[socket]
            neck = (M @ np.r_[neck_s, 1])[:3]
            bulb = (M @ np.r_[c, 1])[:3] - neck
            swing = np.cross(bulb, [0.0, -1.0, 0.0])          # rotates the bulb toward the floor

            def posed(angle, drop=0.0):
                R = np.eye(4); R[:3, :3] = rotation(swing, angle)
                T = np.eye(4); T[:3, 3] = neck - R[:3, :3] @ neck - [0, drop, 0]
                return T @ R @ M

            def low(angle, drop=0.0):
                return float((hom @ posed(angle, drop).T)[:, 1].min())
            # The angle that puts the lowest point on the floor (the bulb at most straight down); then a drop if
            # even that leaves it above the floor.
            full = np.arccos(np.clip(np.dot(bulb, [0, -1, 0]) / np.linalg.norm(bulb), -1, 1))
            if low(full) > 0:
                a, drop = full, low(full)
            elif low(0.0) <= 0:
                a, drop = 0.0, 0.0
            else:
                l, h = 0.0, full
                for _ in range(50):
                    mid = (l + h) / 2
                    l, h = (mid, h) if low(mid) > 0 else (l, mid)
                a, drop = l, 0.0
            k = 1.0 if clip == 'Dead' else ss((t - START) / (GROUND - START))
            new = posed(k * a, k * drop)
            local = np.linalg.inv(w[parent]) @ new
            scale = np.linalg.norm(local[:3, :3], axis=0)
            keys['translation'].append(local[:3, 3]); keys['scale'].append(scale)
            q = matrix_quaternion(local[:3, :3] / scale[None, :])
            if keys['rotation'] and np.dot(q, keys['rotation'][-1]) < 0:
                q = -q
            keys['rotation'].append(q)
            report.append((t, np.degrees(k * a), k * drop, float((hom @ new.T)[:, 1].min())))
        start = g.append_accessor(times[:, None], 'SCALAR')
        for path, values in keys.items():
            kind = 'VEC4' if path == 'rotation' else 'VEC3'
            out = g.append_accessor(np.array(values), kind)
            channel = next((ch for ch in animation['channels']
                            if ch['target'].get('node') == socket and ch['target']['path'] == path), None)
            if channel is None:
                animation['samplers'].append({'input': start, 'output': out, 'interpolation': 'LINEAR'})
                animation['channels'].append({'sampler': len(animation['samplers']) - 1,
                                              'target': {'node': socket, 'path': path}})
            else:
                animation['samplers'][channel['sampler']].update({'input': start, 'output': out,
                                                                  'interpolation': 'LINEAR'})
        last = report[-1]
        print(f'SAC_DEATH {clip}: keys {len(times)}, end swing {last[1]:.1f} deg, drop {last[2]:.3f} m, '
              f'sac lowest {last[3]:.4f} m; min over clip {min(r[3] for r in report):.4f}')
    g.write(body_out)


if __name__ == '__main__':
    main(*sys.argv[1:4])
