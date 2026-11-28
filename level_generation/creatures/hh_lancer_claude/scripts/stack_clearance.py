"""Smoke-stack clearance: for every Forge clip at 60 Hz, the deepest point of the maul (and of the body outside the
head) inside either stack, a stack being its lathe volume (radius r(h) about its axis, from the stacks GLB itself).
Prints per clip the minimum signed clearance in cm (negative = inside). Usage: stack_clearance.py <forge> <maul> <stacks>"""
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
import glb_pose  # noqa: E402

forge, maul, stacks = sys.argv[1:4]
fg = glb_pose.Glb(forge)
fm = glb_pose.Model(fg)
names = {n.get('name'): i for i, n in enumerate(fg.json['nodes'])}
mg = glb_pose.Model(glb_pose.Glb(maul))
maul_pts = np.concatenate([p['positions'] for p in mg.primitives])
sg = glb_pose.Model(glb_pose.Glb(stacks))
sp = sg.primitives[0]['positions']
stacks_local = []
half = len(sp) // 2                     # make_stacks.py writes the left stack's vertices first, then the right's
for pts in (sp[:half], sp[half:]):
    # axis: principal direction of the stack's points
    c = pts.mean(0)
    _, v = np.linalg.eigh(np.cov((pts - c).T))
    ax = v[:, -1]
    h = (pts - c) @ ax
    lo, hi = h.min(), h.max()
    bins = np.linspace(lo, hi, 25)
    rad = np.array([np.linalg.norm((pts - c) - np.outer(h, ax), axis=1)[(h >= a) & (h <= b)].max(initial=0)
                    for a, b in zip(bins[:-1], bins[1:])])
    stacks_local.append((c, ax, lo, hi, bins, rad))
head_joint = names['B_Head']
head_v = None
for prim in fm.primitives:
    if prim['skinned']:
        j = np.array(fm.joints)[prim['joints']]
        w = np.where(np.isin(j, [names[n] for n in ('B_Head', 'B_Neck', 'Bone_025', 'headfront') if n in names]), prim['weights'], 0).sum(1)
        head_v = w
        break


def signed(points, head_world):
    best = []
    for c, ax, lo, hi, bins, rad in stacks_local:
        cw = head_world[:3, :3] @ c + head_world[:3, 3]
        aw = head_world[:3, :3] @ ax
        d = points - cw
        h = d @ aw
        r = np.linalg.norm(d - np.outer(h, aw), axis=1)
        k = np.clip(np.searchsorted(bins, h) - 1, 0, len(rad) - 1)
        inside_h = (h >= lo) & (h <= hi)
        clearance = np.where(inside_h, r - rad[k], np.maximum(r - rad.max(), np.minimum(np.abs(h - lo), np.abs(h - hi))))
        best.append(float(clearance.min()))
    return best


for clip in [c for c in fm.clips if c.startswith('Forge_')]:
    times = fm.clip_times(clip)
    ts = np.arange(times[0], times[-1] + 1e-6, 1 / 60)
    worst_maul, worst_body, low = np.inf, np.inf, np.inf
    side_m = ' '
    tm = tb = 0
    for t in ts:
        world = fm.world(fm.sample(clip, t))
        hw = world[head_joint]
        mw = world[names['Thunder_Maul']]
        mp = maul_pts @ mw[:3, :3].T + mw[:3, 3]
        sl, sr = signed(mp, hw)
        if min(sl, sr) < worst_maul:
            worst_maul, tm, side_m = min(sl, sr), t, 'L' if sl < sr else 'R'
        low = min(low, float((sp @ hw[:3, :3].T + hw[:3, 3])[:, 1].min()))
        posed = fm.skinned_positions(world)
        body = posed[0][0][head_v < 0.3]
        s = min(signed(body, hw))
        if s < worst_body:
            worst_body, tb = s, t
    print(f'{clip:16s} maul {worst_maul * 100:7.1f} cm at {tm:.2f}s {side_m if worst_maul < 0 else " "}   body {worst_body * 100:7.1f} cm at {tb:.2f}s   stacks lowest {low:6.3f} m')
