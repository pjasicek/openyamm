"""Fit a Vreth warglaive into the Harrower fist (V-C2 demonfix). Vreth and the Harrowers share one body and its
solved fists (../hh_lancer_claude/scripts/motion_fix.py), so each Vreth blade gets the small rigid transform (in its
own file) that puts its handle where the Harrower blade's handle is held: every digit and the palm touching the grip
surface, no hand skin inside the blade.

    align_vreth_blade.py solve <body.glb> <blade.glb> <side> <gates json> <out.json>
    align_vreth_blade.py apply <blade.glb> <out.json> <dst.glb>     (positions, normals, tangents of every mesh)
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'hh_lancer_claude' / 'scripts'))
from fistkit import Body, Prop, CI, rg, axis_angle, digit_ids  # noqa: E402
from motion_fix import Grip  # noqa: E402

CLIPS = ['Harrower_Standing']


def rigid(x):
    r = x[:3]; ang = np.linalg.norm(r)
    R = axis_angle(r / ang, ang) if ang > 1e-9 else np.eye(3)
    return R, x[3:]


def solve(body_path, blade_path, side, cfg_path, out):
    body = Body(body_path); prop = Prop(blade_path)
    cfg = json.loads(Path(cfg_path).read_text())
    spec = [p for p in cfg['props'] if p['file'].endswith(Path(blade_path).name)][0]
    grip = Grip(prop, spec['grip_surface'])
    solid = grip.solid_near(grip.centre, 0.4)
    node = body.names[spec['node']]
    groups = []
    for clip in CLIPS:
        W = body.pose(clip, [0.0])[0]
        Minv = np.linalg.inv(W[node] @ CI)
        for dg in ['palm', 0, 1, 2, 3, 4]:
            pts = rg.transform(Minv, body.skin(W, ids=digit_ids(body, side, dg)))
            groups.append(pts)

    def cost(x):
        R, t = rigid(x)
        c = 0.0
        for pts in groups:
            q = (pts - t) @ R          # blade moved by (R, t): hand point in the moved blade's original frame
            sd = solid.sd(q)
            gd, _ = grip.gtree.query(q, distance_upper_bound=0.1)
            gd = np.minimum(gd, 0.1)
            c += max(gd.min() - 0.0006, 0) ** 2 + 30 * max(-sd.min() - 0.0008, 0) ** 2
        return c + 1e-4 * np.sum(x[:3] ** 2) + 1e-2 * np.sum(x[3:] ** 2)

    best = None
    for seed in [np.zeros(6)] + [np.r_[np.random.default_rng(k).normal(0, 0.08, 3),
                                       np.random.default_rng(k + 50).normal(0, 0.01, 3)] for k in range(0)]:
        r = minimize(cost, seed, method='Powell', options={'maxiter': 800, 'xtol': 1e-5, 'ftol': 1e-12})
        if best is None or r.fun < best.fun:
            best = r
    R, t = rigid(best.x)
    rep = {'rotation_deg': float(np.degrees(np.linalg.norm(best.x[:3]))), 'translation_mm': (t * 1000).tolist(),
           'cost': float(best.fun), 'R_zup': R.tolist(), 't_zup': t.tolist()}
    Path(out).write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep))


def apply(blade_path, fit_path, dst):
    from glb import Glb
    fit = json.loads(Path(fit_path).read_text())
    Rz = np.array(fit['R_zup']); tz = np.array(fit['t_zup'])
    Ci = np.linalg.inv(rg.C[:3, :3])
    Rg = Ci @ Rz @ rg.C[:3, :3]; tg = Ci @ tz                    # same motion in glTF (Y-up) coordinates
    g = Glb(blade_path)
    done = set()
    for m in g.doc['meshes']:
        for p in m['primitives']:
            a = p['attributes']
            for key in ('POSITION', 'NORMAL', 'TANGENT'):
                if key not in a or a[key] in done:
                    continue
                done.add(a[key])
                v = g.accessor(a[key]).astype(np.float64)
                if key == 'POSITION':
                    v = v @ Rg.T + tg
                elif key == 'NORMAL':
                    v = v @ Rg.T
                else:
                    v[:, :3] = v[:, :3] @ Rg.T
                g.set_accessor(a[key], v.astype(np.float32))
    for n in g.doc['nodes']:                                      # sockets / child nodes follow the blade
        if 'mesh' not in n and 'translation' in n:
            n['translation'] = (Rg @ np.array(n['translation']) + tg).tolist()
    g.save(dst)
    print('APPLIED', dst)


if __name__ == '__main__':
    if sys.argv[1] == 'solve':
        solve(*sys.argv[2:7])
    else:
        apply(*sys.argv[2:5])
