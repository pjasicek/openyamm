"""V-C2b-court: head-into-shoulders on corpse clips (the gate's head_penetration_mm: head skin weighted > 0.7 to
B_Head above the neck + 1.5 cm against every solid vertex with B_Head + B_Neck weight < 0.2). motion_fix's head_fix
searches every frame and ran 20+ min on a lying corpse; here one correction per clip: neck + head pitch/roll found
at the deepest frame (grid search, smallest total angle that clears to the target), eased in from where the head
starts to sink and held to the end. Writes a motion_fix-format npz (apply with motion_fix_court.py apply).

    corpse_head.py <glb> <out.npz> <clip> [clip ...] [--target 6] [--force pitch,roll]  (same correction on every clip)
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'hh_lancer_claude' / 'scripts'))
from fistkit import Body, mat_to_quat, axis_angle, rg  # noqa: E402
from gatesdf import ExactSigned  # noqa: E402

a = sys.argv[1:]
target = 6.0
force = None
if '--force' in a:
    i = a.index('--force'); force = tuple(float(v) for v in a[i + 1].split(',')); a = a[:i] + a[i + 2:]
if '--target' in a:
    i = a.index('--target'); target = float(a[i + 1]); a = a[:i] + a[i + 2:]
b = Body(a[0]); out_path = a[1]; clips = a[2:]
m = b.mesh
head = np.flatnonzero((m.weight(['B_Head']) > .7) & (m.rest[:, 2] > b.glb.rest[b.names['B_Neck'], 2, 3] + .015))
obst = m.weight(['B_Head', 'B_Neck']) < .2
faces = m.faces[obst[m.faces].all(1)]
NK, HD, SP = b.names['B_Neck'], b.names['B_Head'], b.names['B_Spine2']


def depth(W):
    pts = b.skin(W)
    sd = ExactSigned(pts, faces, m.faces).signed(pts[head])
    return max(0.0, -float(sd.min())) * 1000


def world_all(loc):
    return b.world({k: v[None] for k, v in loc.items()})[0]


out = {}
for clip in clips:
    lo, hi = b.clip_range(clip)
    times = np.arange(lo, hi + 1e-6, 1 / 48.0)
    loc = b.local(clip, times)
    W = b.world(loc)
    d = np.array([depth(W[k]) for k in range(len(times))])
    k0 = int(np.argmax(d))
    print(clip, 'depth max', round(d.max(), 1), 'at', round(times[k0], 3), flush=True)
    if d.max() <= target:
        continue
    l1 = {key: v[k0].copy() for key, v in loc.items()}
    best = None
    ax = W[k0, SP, :3, :3] / np.linalg.norm(W[k0, SP, :3, :3], axis=0)
    for pitch in np.arange(-30, 31, 5):
        for roll in np.arange(-20, 21, 5):
            tot = abs(pitch) + abs(roll)
            if best is not None and tot >= best[0]:
                continue
            R = axis_angle(ax[:, 0], np.radians(pitch)) @ axis_angle(ax[:, 1], np.radians(roll))
            l2 = {key: v.copy() for key, v in l1.items()}
            Wn = W[k0].copy()
            for node, share in ((NK, 0.6), (HD, 0.4)):
                Rs = axis_angle(ax[:, 0], np.radians(pitch * share)) @ axis_angle(ax[:, 1], np.radians(roll * share))
                Pw = world_all(l2)[b.parents[node], :3, :3]; Pw = Pw / np.linalg.norm(Pw, axis=0)
                Wcur = world_all(l2)[node, :3, :3]; Wcur = Wcur / np.linalg.norm(Wcur, axis=0)
                l2['r'][node] = mat_to_quat(Pw.T @ Rs @ Wcur)
            if depth(world_all(l2)) <= target:
                best = (tot, pitch, roll)
    if force is not None:
        best = (0, *force)
    if best is None:
        print(clip, 'NO CLEARING ROTATION in +-30/+-20'); continue
    _, pitch, roll = best
    deep = np.flatnonzero(d > target)
    t0 = max(lo, times[deep[0]] - 0.15); t1 = times[deep[0]]
    u = np.ones(len(times)) if t1 <= t0 + 1e-6 else np.clip((times - t0) / (t1 - t0), 0, 1)
    u = u * u * (3 - 2 * u)
    rn, rh = loc['r'][:, NK].copy(), loc['r'][:, HD].copy()
    for k in range(len(times)):
        lk = {key: v[k].copy() for key, v in loc.items()}
        for node, share, arr in ((NK, 0.6, rn), (HD, 0.4, rh)):
            Wk = world_all(lk)
            axk = Wk[SP, :3, :3] / np.linalg.norm(Wk[SP, :3, :3], axis=0)
            Rs = axis_angle(axk[:, 0], np.radians(pitch * share * u[k])) @ axis_angle(axk[:, 1], np.radians(roll * share * u[k]))
            Pw = Wk[b.parents[node], :3, :3]; Pw = Pw / np.linalg.norm(Pw, axis=0)
            Wcur = Wk[node, :3, :3]; Wcur = Wcur / np.linalg.norm(Wcur, axis=0)
            q = mat_to_quat(Pw.T @ Rs @ Wcur); lk['r'][node] = q; arr[k] = q
    for node, arr in ((NK, rn), (HD, rh)):
        name = b.glb.nodes[node]['name']
        out[f'{clip}|{name}|rotation|t'] = times.astype(np.float32)
        out[f'{clip}|{name}|rotation|v'] = arr.astype(np.float32)
    loc['r'][:, NK] = rn; loc['r'][:, HD] = rh
    d2 = [depth(w) for w in b.world(loc)]
    print(clip, 'pitch', pitch, 'roll', roll, 'from', round(t0, 3), '-> depth max', round(max(d2), 1), flush=True)
np.savez_compressed(out_path, **out)
print('WROTE', out_path, len(out) // 2)
