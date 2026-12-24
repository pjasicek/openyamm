#!/usr/bin/env python3
"""LOD0 gates for leaf_crown.py, old model against new, with the overdraw pass's own renderer, framing and limits.

coverage within 3 % and mean colour within 3/255 (mean of eye, three-quarter and side); LOD0 -> LOD1 step (eye) at most
max(4, old + 1)/255 and max(5 %, old + 0.5 %) coverage; black patches (luminance < 12) in the views up and low3q at
most old + 0.5 %; check_winding: no inverted closed part; card layers (overdraw.py) are reported.
Usage: gate.py <old.glb> <new.glb> <work dir>   (prints one line, writes gate.json, sheet.jpg)"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); PASS = os.path.join(HERE, '..', '..', 'mm6_trees_overdraw', 'scripts')
sys.path.insert(0, PASS)
import common, overdraw
old, new = sys.argv[1:3]; work = os.path.abspath(sys.argv[3]); os.makedirs(work, exist_ok=True)
WHOLE = ['eye', 'three_quarter', 'side']; NEAR = ['under', 'up', 'low3q']


def pixels(path):
    x = np.asarray(Image.open(path).convert('RGBA')).astype(float); return x[x[..., 3] > 128][:, :3]


def measure(tag, model):
    prefix = os.path.join(work, tag)
    subprocess.run([common.BLENDER, '--gpu-backend', 'opengl', '--background', '--python', os.path.join(PASS, 'render.py'), '--', os.path.abspath(model), prefix,
                    ','.join(WHOLE + NEAR), '540'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    whole = {lod: [pixels(f'{prefix}_LOD{lod}_{v}.png') for v in WHOLE] for lod in (0, 1)}
    near = {v: pixels(next(p for p in (f'{prefix}_{v}.png', f'{prefix}_LOD0_{v}.png') if os.path.exists(p))) for v in NEAR}
    luma = lambda p: p @ [.2126, .7152, .0722]
    layers = overdraw.analyse(model, 256, None, (0,))
    return {'cover': np.mean([len(p) for p in whole[0]]), 'colour': np.mean([p.mean(0) for p in whole[0]], 0),
            'step_colour': np.abs(whole[0][0].mean(0) - whole[1][0].mean(0)).max(),
            'step_cover': abs(len(whole[0][0]) / len(whole[1][0]) - 1) * 100,
            'black': {v: float((luma(near[v]) < 12).mean() * 100) for v in ('up', 'low3q')},
            'front': float(np.mean([v['front_mean'] for v in layers.values()]))}


a, b = measure('old', old), measure('new', new)
winding = subprocess.run([sys.executable, os.path.join(HERE, '..', '..', 'mm8_3d', 'animated', 'scripts', 'check_winding.py'), new],
                         capture_output=True, text=True).stdout
cover = (b['cover'] / a['cover'] - 1) * 100; colour = np.abs(b['colour'] - a['colour']).max()
fails = [name for name, bad in (
    ('coverage', abs(cover) > 3), ('colour', colour > 3), ('step colour', b['step_colour'] > max(4, a['step_colour'] + 1)),
    ('step coverage', b['step_cover'] > max(5, a['step_cover'] + .5)),
    ('black patches', any(b['black'][v] > a['black'][v] + .5 for v in b['black'])),
    ('winding', 'inverted closed parts: 0' not in winding)) if bad]
name = os.path.basename(new)[:-4]
print(f"{name:26} cover {cover:+.1f}% colour {colour:.1f} step {a['step_colour']:.1f}->{b['step_colour']:.1f} / {a['step_cover']:.1f}->"
      f"{b['step_cover']:.1f}% black up {a['black']['up']:.1f}->{b['black']['up']:.1f} low {a['black']['low3q']:.1f}->{b['black']['low3q']:.1f} "
      f"front {a['front']:.2f}->{b['front']:.2f} {'FAIL ' + ', '.join(fails) if fails else 'ok'}", flush=True)
json.dump({'fails': fails, 'coverage_pct': cover, 'colour': float(colour), 'front_old': a['front'], 'front_new': b['front']},
          open(os.path.join(work, 'gate.json'), 'w'))
sheet = Image.new('RGB', (6 * 320, 2 * 360), (150, 170, 200))
for row, tag in enumerate(('old', 'new')):
    for i, v in enumerate(['eye', 'three_quarter', 'side'] + NEAR):
        f = next(p for p in (f'{work}/{tag}_LOD0_{v}.png', f'{work}/{tag}_{v}.png') if os.path.exists(p))
        im = Image.open(f).convert('RGBA').resize((320, 360)); sheet.paste(im, (i * 320, row * 360), im)
sheet.save(os.path.join(work, 'sheet.jpg'), quality=88)
