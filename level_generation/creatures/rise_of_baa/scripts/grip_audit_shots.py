#!/usr/bin/env python3
"""Grip audit close-up sheet for one audit row: viewer shots (grip_audit_viewer.py's page, headless Chrome through
mm8_m424_claude/scripts/viewer_shots.mjs on the review server 127.0.0.1:8912) of the holding hand, rows = moments
(the gate's worst frame, idle, attack middle), columns = views: world front, hand back (looking at the back of the
hand: a handle above it shows), distal (from the fingertips: the fist ring round the handle), radial (along the
handle from the thumb side). Each row is labelled with the gate's numbers at that moment.

    grip_audit_shots.py <tag> [--dist <m>] [--at Clip:seconds ...]   (default 0.34 m per 11 cm of palm)
Reads grip_audit/runs/<tag>.json, writes grip_audit/sheets/<tag>/*.png and grip_audit/<tag>_sheet.png."""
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
AUDIT = HERE.parent / 'grip_audit'
argv = sys.argv[1:]
dist = None  # default: 0.34 m for an 11 cm palm (wrist to knuckles), scaled with the hand (troll, wraith, devil)
if '--dist' in argv:
    k = argv.index('--dist')
    dist = float(argv[k + 1])
    del argv[k:k + 2]
VIEWS_ARG = None  # --views a,b,...: columns (front, back, distal, radial, palm: looking into the palm, ulnar)
if '--views' in argv:
    k = argv.index('--views')
    VIEWS_ARG = argv[k + 1].split(',')
    del argv[k:k + 2]
extra = []  # --at Clip:seconds (repeatable): more rows, e.g. a bow at full draw
while '--at' in argv:
    k = argv.index('--at')
    extra.append((argv[k + 1].split(':')[0], float(argv[k + 1].split(':')[1])))
    del argv[k:k + 2]
tag = argv[0]
run = json.loads((AUDIT / 'runs' / f'{tag}.json').read_text())
viewer = AUDIT / 'viewers' / tag
out = AUDIT / 'sheets' / tag
out.mkdir(parents=True, exist_ok=True)
glb = Glb(viewer / f'{tag}.glb')
m = Model(glb)
names = [n.get('name') for n in glb.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
sign = 1.0 if run['side'] == 'R' else -1.0
roots = run['roots']
longs = [f for f in ('index', 'middle', 'ring', 'little') if f in roots]

# moments: worst, idle, attack middle
clips = run['clips']
wc, wrow = run['worst']['clip'], run['worst']['row']
listed = False
VERDICT = 'PASS' if run['pass'] else 'FAIL'
for tj in ('table.json', 'table_offhand.json'):  # the table's worst held frame (grip_audit_table.py) when listed
    tpath = AUDIT / tj
    if tpath.exists() and tag in json.loads(tpath.read_text()) and 'worst_clip' in json.loads(tpath.read_text())[tag]:
        ent = json.loads(tpath.read_text())[tag]
        wc, wrow = ent['worst_clip'], ent['worst_row']
        listed = True
if not listed:  # a fix candidate: the worst held frame by the table's rule (let-go and hidden frames left out)
    lim, held = run['limits'], []
    for clip, c in clips.items():
        dying, let_go = any(w in clip.lower() for w in ('death', 'dead', 'die')), False
        for fr in c['frames']:
            if fr.get('prop_hidden'):
                continue
            gone = fr.get('no_handle') or fr['offset_cm'] > 10.0
            let_go |= dying and (gone or fr['offset_cm'] > 2.0)
            if not (gone or let_go):
                held.append((clip, fr))

    def excess(fr):
        s = max(0.0, fr['offset_cm'] - lim['max_offset']) + 2 * max(0.0, fr['depth_cm'] - lim['max_depth'])
        s += max(0.0, fr['sink_cm'] - lim['max_sink']) + 0.01 * len(fr['fails'])
        for f in ('index', 'middle', 'ring', 'little'):
            if f in fr:
                s += max(0.0, fr[f]['gap_cm'] - lim['max_gap'])
        if 'thumb' in fr:
            s += max(0.0, min(fr['thumb']['gap_cm'], fr['thumb']['to_fingers_cm']) - lim['max_thumb_gap'])
        return s + 1e-3 * fr['sink_cm']
    if held:
        wc, wrow = max(held, key=lambda x: excess(x[1]))
    VERDICT = 'PASS (held frames)' if not any(fr['fails'] for _, fr in held) else 'FAIL (held frames)'
moments = [('worst', wc, float(wrow['t']))]
idle = next((c for c in ('Standing', 'Idle', 'Stand', 'Fidget') if c in clips), next(iter(clips)))
if (idle, 0.0) != (wc, float(wrow['t'])):
    moments.append(('idle', idle, 0.0))
atk = next((c for c in clips if c.lower().startswith('attack')), None)
if atk:
    mid = round(m.clip_times(atk)[-1] * 0.5, 4)
    if not (atk == wc and abs(mid - float(wrow['t'])) < 0.05):
        moments.append(('attack', atk, mid))
moments += [(f'at_{c}_{t:.2f}', c, t) for c, t in extra]
VIEWS = VIEWS_ARG or ['front', 'back', 'distal', 'radial']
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
    dirs = {'front': np.array([0.0, 0.15, 1.0]), 'back': -npal + 0.25 * fwd, 'distal': fwd - 0.3 * npal,
            'radial': acr - 0.2 * npal, 'palm': npal + 0.15 * fwd, 'ulnar': -acr - 0.2 * npal}
    dist_m = dist if dist else max(0.3, 0.34 * float(np.linalg.norm(kn - wrist)) / 0.11)
    for view in VIEWS:
        d = dirs[view] / np.linalg.norm(dirs[view])
        cam = target + d * dist_m
        f = lambda v: ','.join(f'{x:.4f}' for x in v)  # noqa: E731
        specs.append(f'{tag}_{name}_{view}:{clip}:{t:.4f}:front:body:{f(cam)}:{f(target)}')
url = f'http://127.0.0.1:8912/{viewer.relative_to(REPO).as_posix()}/?model={tag}'
res = subprocess.run(['node', str(SCRIPT), url, str(out), *specs], cwd=REPO, text=True, capture_output=True,
                     timeout=900)
print(res.stdout.strip()[-600:], res.stderr.strip()[-400:])
if res.returncode:
    raise SystemExit(res.returncode)


def row_at(clip, t):
    rows = clips[clip]['frames']
    return min(rows, key=lambda r: abs(r['t'] - t))


cw, ch = 400, 330
sheet = Image.new('RGB', (cw * len(VIEWS), (ch + 38) * len(moments) + 26), (24, 26, 30))
draw = ImageDraw.Draw(sheet)
draw.text((6, 6), f"grip audit {tag}: {Path(run['body']).name} + {Path(run['prop'] or run['handle_joints']).name}"
                  f" ({run['side']} hand)  {VERDICT}", fill=(240, 240, 240))
for r_, (name, clip, t) in enumerate(moments):
    g = row_at(clip, t)
    y = 26 + r_ * (ch + 38)
    if g.get('prop_hidden'):
        txt = 'prop hidden here (attach node scaled to zero): not measured'
    elif g.get('no_handle'):
        txt = 'no handle within the palm width of the hand'
    else:
        fs = ' '.join(f"{f}{g[f].get('wrap_deg', '')}/{g[f]['gap_cm']:.1f}" for f in longs if f in g)
        th = g.get('thumb', {})
        txt = (f"offset {g['offset_cm']:.1f} cm (palmar {g['handle_palmar_of_channel_cm']:+.1f}), angle "
               f"{g['angle_deg']:.0f}, depth vs back {g['depth_cm']:+.1f} cm, sink {g['sink_cm']:.1f} | wrap deg/gap cm "
               f"{fs} | thumb {min(th.get('gap_cm', 99), th.get('to_fingers_cm', 99)):.1f} | {','.join(g['fails']) or 'ok'}")
    draw.text((4, y + 2), f'{name}: {clip} {t:.3f} s', fill=(255, 220, 120))
    draw.text((4, y + 17), txt, fill=(230, 230, 230))
    for c, view in enumerate(VIEWS):
        im = Image.open(out / f'{tag}_{name}_{view}.png').convert('RGB')
        w, h = im.size
        im = im.crop(((w - 760) // 2, (h - 615) // 2, (w + 760) // 2, (h + 615) // 2)).resize((cw, ch))
        sheet.paste(im, (c * cw, y + 36))
        draw.text((c * cw + 4, y + 38), view, fill=(255, 255, 255))
DEST = AUDIT / 'fixes' if (AUDIT / 'fixes/fix_list.tsv').exists() and any(
    r.split('\t')[0] == tag for r in (AUDIT / 'fixes/fix_list.tsv').read_text().splitlines()) else AUDIT
sheet.save(DEST / f'{tag}_sheet.png')
print('SHEET', DEST / f'{tag}_sheet.png', sheet.size)
