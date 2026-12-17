#!/usr/bin/env python3
"""Lane L6: a grip close-up sheet in the grip audit's style (grip_audit_shots.py: viewer shots of the holding hand
through mm8_m424_claude/scripts/viewer_shots.mjs on the review server 127.0.0.1:8912, rows labelled with the gate's
numbers) with chosen moments and world views, for before/after sheets of a lane's fix.

The viewer is grip_audit_viewer.py's page (built with its <out dir> argument), the numbers come from a
grip_audit_gate.py --json run of the same body. Views: front (world +z, a little from above, as the audit's front),
side (the hand's outer side: world +x for L, -x for R), below (from under the hand, a little from the outer side and the front), distal (from the fingertips, as
the audit's distal).

Usage: l6_audit_sheet.py <viewer dir> <model id> <gate json> <out png> --moments "idle:Standing:0,walk:Walking:0.4"
       [--views front,side,below] [--title text] [--dist m]"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

SCRIPT = REPO / 'level_generation/creatures/mm8_m424_claude/scripts/viewer_shots.mjs'
ap = argparse.ArgumentParser()
ap.add_argument('viewer')
ap.add_argument('model')
ap.add_argument('run')
ap.add_argument('out')
ap.add_argument('--moments', required=True)
ap.add_argument('--views', default='front,side,below')
ap.add_argument('--title', default='')
ap.add_argument('--dist', type=float)
a = ap.parse_args()
viewer = Path(a.viewer).resolve()
run = json.loads(Path(a.run).read_text())
shots = Path(a.out).with_suffix('')
shots = shots.parent / (shots.name + '_shots')
shots.mkdir(parents=True, exist_ok=True)
glb = Glb(viewer / f'{a.model}.glb')
m = Model(glb)
names = [n.get('name') for n in glb.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
sign = 1.0 if run['side'] == 'R' else -1.0
roots = run['roots']
longs = [f for f in ('index', 'middle', 'ring', 'little') if f in roots]
moments = []
for item in a.moments.split(','):
    nm, clip, t = item.split(':')
    moments.append((nm, clip, float(t)))
views = a.views.split(',')
specs = []
for name, clip, t in moments:
    W = m.world(m.sample(clip, t))
    wrist = W[ni[run['hand']]][:3, 3]
    kp = {f: W[ni[roots[f]]][:3, 3] for f in longs}
    kn = np.mean(list(kp.values()), 0)
    target = 0.4 * wrist + 0.6 * kn
    fwd = kn - wrist
    fwd /= np.linalg.norm(fwd)
    acr = kp['index'] - kp[run['ulnar']]
    acr -= fwd * (acr @ fwd)
    acr /= np.linalg.norm(acr)
    npal = sign * np.cross(acr, fwd)
    dirs = {'front': np.array([0.0, 0.15, 1.0]), 'side': np.array([-sign, 0.15, 0.2]),
            'below': np.array([-0.5 * sign, -1.0, 0.6]), 'distal': fwd - 0.3 * npal, 'back': -npal + 0.25 * fwd}
    dist_m = a.dist if a.dist else max(0.3, 0.34 * float(np.linalg.norm(kn - wrist)) / 0.11)
    for view in views:
        d = dirs[view] / np.linalg.norm(dirs[view])
        cam = target + d * dist_m
        f = lambda v: ','.join(f'{x:.4f}' for x in v)  # noqa: E731
        specs.append(f'{a.model}_{name}_{view}:{clip}:{t:.4f}:front:body:{f(cam)}:{f(target)}')
url = f'http://127.0.0.1:8912/{viewer.relative_to(REPO).as_posix()}/?model={a.model}'
res = subprocess.run(['node', str(SCRIPT), url, str(shots), *specs], cwd=REPO, text=True, capture_output=True,
                     timeout=900)
print(res.stdout.strip()[-400:], res.stderr.strip()[-400:])
if res.returncode:
    raise SystemExit(res.returncode)


def row_at(clip, t):
    rows = run['clips'][clip]['frames']
    return min(rows, key=lambda r: abs(r['t'] - t))


cw, ch = 400, 330
sheet = Image.new('RGB', (cw * len(views), (ch + 38) * len(moments) + 26), (24, 26, 30))
draw = ImageDraw.Draw(sheet)
draw.text((6, 6), a.title or f"{Path(run['body']).name} + {Path(run['prop']).name} ({run['side']} hand)  "
          f"{'PASS' if run['pass'] else 'FAIL'}", fill=(240, 240, 240))
for r_, (name, clip, t) in enumerate(moments):
    g = row_at(clip, t)
    y = 26 + r_ * (ch + 38)
    if g.get('prop_hidden') or g.get('no_handle'):
        txt = 'no handle measured here'
    else:
        fs = ' '.join(f"{f}{g[f].get('wrap_deg', '')}/{g[f]['gap_cm']:.1f}" for f in longs if f in g)
        th = g.get('thumb', {})
        txt = (f"offset {g['offset_cm']:.1f} cm (palmar {g['handle_palmar_of_channel_cm']:+.1f}), angle "
               f"{g['angle_deg']:.0f}, depth vs back {g['depth_cm']:+.1f} cm, sink {g['sink_cm']:.1f} | wrap deg/gap cm "
               f"{fs} | thumb {min(th.get('gap_cm', 99), th.get('to_fingers_cm', 99)):.1f} | {','.join(g['fails']) or 'ok'}")
    draw.text((4, y + 2), f'{name}: {clip} {t:.3f} s', fill=(255, 220, 120))
    draw.text((4, y + 17), txt, fill=(230, 230, 230))
    for c, view in enumerate(views):
        im = Image.open(shots / f'{a.model}_{name}_{view}.png').convert('RGB')
        w, h = im.size
        im = im.crop(((w - 760) // 2, (h - 615) // 2, (w + 760) // 2, (h + 615) // 2)).resize((cw, ch))
        sheet.paste(im, (c * cw, y + 36))
        draw.text((c * cw + 4, y + 38), view, fill=(255, 255, 255))
sheet.save(a.out)
print('SHEET', a.out, sheet.size)
