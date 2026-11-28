"""Shape guides for Codex masters without Blender: the texture set's LOD0 (work/lod0_before<tag>.npz, rest pose,
glTF Y-up, the creature facing +Z) flat-shaded in light grey on a transparent background, painter's order, 2x
supersampled. Views: 00_three_quarter (front-right), 01_front, 02_back, 03_left (the creature's left side: it faces
image-left), 04_right (faces image-right). Every view uses one common scale (the largest extent) so they agree.
Usage: guides.py <lod0 npz> <out dir> [width height] [--context other.npz ...] (context meshes drawn dark, behind)"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

args = [a for a in sys.argv[1:]]
ctx = []
if '--context' in args:
    i = args.index('--context')
    ctx = args[i + 1:]
    args = args[:i]
src, out = args[0], Path(args[1])
W = int(args[2]) if len(args) > 2 else 1024
H = int(args[3]) if len(args) > 3 else 1024
out.mkdir(parents=True, exist_ok=True)


def load(p):
    d = np.load(p)
    return d['pos'][d['tri']]


main = load(src)
others = [load(c) for c in ctx]
VIEWS = [('00_three_quarter', 35), ('01_front', 0), ('02_back', 180), ('03_left', 90), ('04_right', -90)]
allpts = np.concatenate([main.reshape(-1, 3)] + [o.reshape(-1, 3) for o in others])
centre = (allpts.min(0) + allpts.max(0)) / 2
SS = 2


def rot(yaw):
    a = np.radians(yaw)
    return np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])


span = 0
for _, yaw in VIEWS:
    v = (allpts - centre) @ rot(yaw).T
    span = max(span, (v[:, 0].max() - v[:, 0].min()) / W, (v[:, 1].max() - v[:, 1].min()) / H)
k = 0.9 / span * SS
for name, yaw in VIEWS:
    R = rot(yaw)
    img = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    groups = [(o, (70, 66, 72)) for o in others] + [(main, (205, 200, 192))]
    polys, cols, depth = [], [], []
    light = np.array([-0.35, 0.55, 0.75])
    light /= np.linalg.norm(light)
    for tris, base in groups:
        v = (tris - centre) @ R.T
        n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        shade = 0.35 + 0.65 * np.abs(n @ light)
        polys.append(v)
        cols.append(shade[:, None] * np.array(base))
        depth.append(v[:, :, 2].mean(1))
    polys, cols, depth = np.concatenate(polys), np.concatenate(cols), np.concatenate(depth)
    for i in np.argsort(depth):
        pts = [(W * SS / 2 + x * k, H * SS / 2 - y * k) for x, y, _ in polys[i]]
        c = tuple(int(min(255, x)) for x in cols[i]) + (255,)
        d.polygon(pts, fill=c)
    img.resize((W, H), Image.Resampling.LANCZOS).save(out / f'{name}.png')
print('GUIDES', out)
