"""Posed clay views of a skinned GLB (LOD0) at clip times, via claude_shared/floor/glb_pose.py.
Usage: pose_views.py <glb> <out.png> --clip <name|bind> --times 0,0.5 [--yaws 0,90] [--size 400]
       [--list] (prints clips and durations). Columns = times, rows = yaws. glTF frame (y up); front is +z unless --front -z."""
import sys, argparse
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
from raster import render, fit_frame

ap = argparse.ArgumentParser()
ap.add_argument('glb'); ap.add_argument('out', nargs='?')
ap.add_argument('--clip', default='bind'); ap.add_argument('--times', default='0')
ap.add_argument('--yaws', default='180,90'); ap.add_argument('--size', type=int, default=400)
ap.add_argument('--list', action='store_true'); ap.add_argument('--fractions', action='store_true')
ap.add_argument('--pitch', type=float, default=0.0)
a = ap.parse_args()
m = Model(Glb(a.glb))
if a.list:
    for c in m.clips:
        t = m.clip_times(c); print(c, round(t[-1], 3), len(t))
    sys.exit()
times = [float(t) for t in a.times.split(',')]
if a.fractions and a.clip != 'bind':
    T = m.clip_times(a.clip)[-1]; times = [f * T for f in times]
poses = []
for t in times:
    W = m.world({} if a.clip == 'bind' else m.sample(a.clip, t))
    P = m.skinned_positions(W)
    co = np.vstack([p for p, _ in P]); base = 0; tris = []; labs = []
    for k, (p, t_) in enumerate(P):
        tris.append(t_ + base); labs.append(np.full(len(t_), k)); base += len(p)
    poses.append((co, np.vstack(tris), np.concatenate(labs)))
yaws = [float(y) for y in a.yaws.split(',')]
S = a.size
sheet = Image.new('RGB', (S * len(times), S * len(yaws) + 20), (30, 30, 30))
for r, y in enumerate(yaws):
    fr = fit_frame([p[0] for p in poses], y, a.pitch)
    for c, (co, tri, lab) in enumerate(poses):
        sheet.paste(render(co, tri, lab, y, S, a.pitch, fr), (c * S, 20 + r * S))
ImageDraw.Draw(sheet).text((4, 4), f'{Path(a.glb).name} {a.clip} t={",".join(f"{t:.2f}" for t in times)} yaws={a.yaws}', fill=(255, 255, 255))
sheet.save(a.out); print('POSE', a.out)
