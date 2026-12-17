#!/usr/bin/env python3
"""Close-up viewer shots of the wand/staff hand and its held prop, and a sheet (rows = moments, columns = views).
Copy of rise_of_baa/scripts/grip_shots.py for the Witch and the Succubus: their prop hand is MM9's raw Bip01 L (her
right); --hand <prefix> picks the joints (default 'Bip01 L ': Hand, Index1, Middle1, Ring1, Pinky1).

The camera targets the right hand (wrist and MCP centroid, posed with glb_pose from the viewer GLB) from the model's
front (+Z), its right side (-X) and below (-Y, tilted slightly forward so the viewer's Y-up orbit stays defined), at
--dist metres. Shots come from the review page itself (mm8_m424_claude/scripts/viewer_shots.mjs, headless Chrome) via
the review server on 127.0.0.1:8912.

    grip_shots.py <viewer dir> <model id> <out dir> <label> name:clip:t [...] [--dist 0.32] [--views front,side,below]
Writes <out dir>/<model id>_<name>_<view>.png and <out dir>/<model id>_sheet.png."""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
RB = REPO / 'level_generation/creatures/rise_of_baa/scripts'
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

SCRIPT = REPO / 'level_generation/creatures/mm8_m424_claude/scripts/viewer_shots.mjs'
VIEWS = {'front': np.array([0.0, 0.15, 1.0]), 'side': np.array([-1.0, 0.15, 0.0]), 'below': np.array([0.0, -1.0, 0.25])}

argv = sys.argv[1:]
dist = 0.32
views = ['front', 'side', 'below']
if '--dist' in argv:
    k = argv.index('--dist')
    dist = float(argv[k + 1])
    del argv[k:k + 2]
pre = 'Bip01 L '
if '--hand' in argv:
    k = argv.index('--hand'); pre = argv[k + 1]; del argv[k:k + 2]
if '--views' in argv:  # also hand-frame views: palm, back (palmar normal), radial, ulnar (across), distal (forward)
    k = argv.index('--views')
    views = argv[k + 1].split(',')
    del argv[k:k + 2]
viewer, mid, out, label = Path(argv[0]).resolve(), argv[1], Path(argv[2]).resolve(), argv[3]
moments = [a.split(':') for a in argv[4:]]
out.mkdir(parents=True, exist_ok=True)
glb = Glb(viewer / f'{mid}.glb')
m = Model(glb)
names = [n.get('name') for n in glb.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
specs = []
for name, clip, t in moments:
    W = m.world(m.sample(clip, float(t)))
    pts = [W[ni[n]][:3, 3] for n in (pre + 'Hand', pre + 'Index1', pre + 'Middle1', pre + 'Ring1', pre + 'Pinky1')]
    target = 0.5 * pts[0] + 0.5 * np.mean(pts[1:], 0)
    fwd = np.mean(pts[1:], 0) - pts[0]
    acr = pts[1] - pts[4]
    npal = np.cross(acr - fwd * (acr @ fwd) / (fwd @ fwd), fwd)
    au = (acr - fwd * (acr @ fwd) / (fwd @ fwd))
    hand_views = {'palm': npal / np.linalg.norm(npal), 'back': -npal / np.linalg.norm(npal),
                  'radial': au / np.linalg.norm(au), 'ulnar': -au / np.linalg.norm(au),
                  'distal': fwd / np.linalg.norm(fwd)}
    for view in views:
        d = VIEWS[view] if view in VIEWS else hand_views[view]
        cam = target + d / np.linalg.norm(d) * dist
        f = lambda v: ','.join(f'{x:.4f}' for x in v)  # noqa: E731
        specs.append(f'{mid}_{name}_{view}:{clip}:{float(t):.4f}:front:body:{f(cam)}:{f(target)}')
url = f'http://127.0.0.1:8912/{viewer.relative_to(REPO).as_posix()}/index.html?model={mid}'
res = subprocess.run(['node', str(SCRIPT), url, str(out), *specs], cwd=REPO, text=True, capture_output=True,
                     timeout=900)
print(res.stdout.strip(), res.stderr.strip()[-400:])
if res.returncode:
    raise SystemExit(res.returncode)

cw, ch = 420, 340
sheet = Image.new('RGB', (cw * len(views), (ch + 20) * len(moments) + 24), (24, 26, 30))
draw = ImageDraw.Draw(sheet)
draw.text((6, 5), label, fill=(240, 240, 240))
for r, (name, clip, t) in enumerate(moments):
    for c, view in enumerate(views):
        im = Image.open(out / f'{mid}_{name}_{view}.png').convert('RGB')
        w, h = im.size
        im = im.crop(((w - 760) // 2, (h - 615) // 2, (w + 760) // 2, (h + 615) // 2)).resize((cw, ch))
        x, y = c * cw, 24 + r * (ch + 20)
        sheet.paste(im, (x, y + 20))
        draw.text((x + 4, y + 4), f'{name}: {clip} {float(t):.3f} s, {view}', fill=(235, 235, 235))
sheet.save(out / f'{mid}_sheet.png')
print('SHEET', out / f'{mid}_sheet.png', sheet.size)
