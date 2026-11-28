"""V-C2b-court3: clear the gate's elbow_plane_deg on an authored (library) arm without rebuilding it. The upper arm turns
about its own long axis (shoulder->elbow) until its hinge (local -Z, as the gate) is perpendicular to the forearm;
the forearm, forearm twist and hand keep their world rotations, so every joint position and the hand stay exactly as
authored (only the upper-arm roll changes). The per-frame angle is applied where the plane error exceeds `above`
degrees (only down to `above`), lightly smoothed (never below what the frame needs), so the roll moves gradually.

    elbow_plane_fix.py <in glb> <out npz> <clip>:<side>[:<above deg>] ...

The npz is in motion_fix_court.py's format (`apply <src> <dst> <npz>`).
"""
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import motion_fix_court as mfc  # noqa: E402
from fistkit import axis_angle, continuous  # noqa: E402


def unit(v):
    return v / np.linalg.norm(v)


def main(src, out, jobs):
    b = mfc.Body(src)
    res = {}
    for job in jobs:
        parts = job.split(':')
        clip, side = parts[0], parts[1]
        above = float(parts[2]) if len(parts) > 2 else 3.0
        lo, hi = b.clip_range(clip)
        ts = np.arange(lo, hi + 1e-6, 1 / 48)
        if ts[-1] < hi - 1e-6:
            ts = np.append(ts, hi)
        P = mfc.Pose(b, clip, ts)
        n = b.names
        un, fn, hn = (n[f'B_{side}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand'))
        tw = n.get(f'B_{side}_ForearmTwist')
        keep = [fn] + ([tw] if tw is not None else []) + [hn]          # parents first

        def plane(ti):
            W = P.W[ti]
            u = unit(W[fn, :3, 3] - W[un, :3, 3]); f = unit(W[hn, :3, 3] - W[fn, :3, 3])
            R = P.rotw(ti, un)
            h = unit(R @ np.array([0., 0, -1]))
            return u, f, h

        ang = np.zeros(len(ts))
        before = []
        for ti in range(len(ts)):
            u, f, h = plane(ti)
            err = np.degrees(np.arcsin(np.clip(f @ h, -1, 1)))
            before.append(abs(err))
            a, c = f @ h, f @ np.cross(u, h)
            th = np.arctan2(-a, c)                      # the roll that zeroes the plane error (hinge sign kept)
            if abs(th) > np.pi / 2:
                th = th - np.sign(th) * np.pi
            ang[ti] = th * max(0.0, 1 - above / abs(err)) if abs(err) > above else 0.0   # only down to `above`
        sm = np.convolve(np.pad(ang, 2, mode='edge'), np.array([1, 2, 3, 2, 1]) / 9, mode='valid')
        sm = np.where(np.abs(sm) > np.abs(ang), sm, ang)  # never less than the frame itself needs
        after = []
        for ti in range(len(ts)):
            if abs(sm[ti]) < 1e-6:
                u, f, h = plane(ti)
                after.append(abs(np.degrees(np.arcsin(np.clip(f @ h, -1, 1)))))
                continue
            saved = {i: P.rotw(ti, i).copy() for i in keep}
            u, _, _ = plane(ti)
            P.set_world_rot(ti, un, axis_angle(u, sm[ti]) @ P.rotw(ti, un))
            for i in keep:                                 # children keep their world rotations
                P.set_world_rot(ti, i, saved[i])
            P.touched.update({(un, 'rotation')} | {(i, 'rotation') for i in keep})
            u, f, h = plane(ti)
            after.append(abs(np.degrees(np.arcsin(np.clip(f @ h, -1, 1)))))
        print('ELBOW_PLANE', clip, side, 'max', round(max(before), 1), '->', round(max(after), 1),
              'roll added max', round(float(np.degrees(np.abs(sm).max())), 1), flush=True)
        for (i, path) in sorted(P.touched):
            res[f'{clip}|{b.glb.nodes[i]["name"]}|rotation|t'] = ts.astype(np.float32)
            res[f'{clip}|{b.glb.nodes[i]["name"]}|rotation|v'] = continuous(P.loc['r'][:, i]).astype(np.float32)
    np.savez_compressed(out, **res)
    print('WROTE', out)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
