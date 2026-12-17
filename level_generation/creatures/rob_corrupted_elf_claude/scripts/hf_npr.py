"""Head-fix lane: a small numpy rasteriser for quick head close-ups without Blender (bind pose, LOD0 mesh 0).
Orthographic, z-buffered, smooth normals, base colour sampled through each primitive's material for a tier's variant
(KHR_materials_variants), Lambert key light plus ambient. Normal maps are ignored.

Usage: hf_npr.py <glb> <out png> [--tier a|b|c] [--views front,q,left,back] [--res 700] [--span 0.30]
       [--centre x,y,z] [--clay] [--hide name1,name2] [--only name1,...]
Views turn about the vertical (y) axis; glTF front is +z."""
import argparse
import io
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('out')
ap.add_argument('--tier', default='a')
ap.add_argument('--views', default='front,q,left,back')
ap.add_argument('--res', type=int, default=700)
ap.add_argument('--span', type=float, default=0.30)
ap.add_argument('--centre', default='-0.007,1.49,0.02')
ap.add_argument('--clay', action='store_true')
ap.add_argument('--hide', default='')
ap.add_argument('--only', default='')
ap.add_argument('--mesh', type=int, default=0)
a = ap.parse_args()

g = Glb(a.glb)
doc = g.doc
mats = doc['materials']
variants = [v['name'] for v in doc.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])]
vidx = next((i for i, v in enumerate(variants) if v.lower().endswith('_' + a.tier) or v.lower() == a.tier), None)
hide = [h for h in a.hide.split(',') if h]
only = [h for h in a.only.split(',') if h]
img_cache = {}


def tex_of(mi):
    m = mats[mi]
    t = m.get('pbrMetallicRoughness', {}).get('baseColorTexture')
    if t is None:
        f = m.get('pbrMetallicRoughness', {}).get('baseColorFactor', [0.7, 0.7, 0.7, 1])
        return None, np.array(f[:3]) ** (1 / 2.2) * 255
    src = doc['textures'][t['index']]['source']
    if src not in img_cache:
        img_cache[src] = np.asarray(g.image(src).convert('RGB'), np.float32)
    return img_cache[src], None


prims = []
for p in doc['meshes'][a.mesh]['primitives']:
    mi = p.get('material')
    if vidx is not None:
        for mp in p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []):
            if vidx in mp['variants']:
                mi = mp['material']
    name = mats[mi]['name']
    if name.startswith('Elf_Hidden') or any(name.startswith(h) for h in hide):
        continue
    if only and not any(name.startswith(h) for h in only):
        continue
    if mats[mi].get('alphaMode') == 'MASK' and mats[mi].get('pbrMetallicRoughness', {}).get(
            'baseColorFactor', [1, 1, 1, 1])[3] == 0:
        continue
    P = g.accessor(p['attributes']['POSITION']).astype(float)
    N = g.accessor(p['attributes']['NORMAL']).astype(float)
    UV = g.accessor(p['attributes']['TEXCOORD_0']).astype(float)
    T = g.accessor(p['indices']).reshape(-1, 3)
    prims.append((P, N, UV, T, tex_of(mi), mats[mi].get('doubleSided', False)))

C = np.array([float(v) for v in a.centre.split(',')])
angles = {'front': 0, 'q': 40, 'ql': -40, 'left': 90, 'right': -90, 'back': 180}
light = np.array([-0.45, 0.55, 0.8])
light /= np.linalg.norm(light)
R = a.res
tiles = []
for vname in a.views.split(','):
    th = math.radians(angles[vname])
    # rotate the model by -th about y so that the view direction is always -z (camera on +z)
    rot = np.array([[math.cos(th), 0, -math.sin(th)], [0, 1, 0], [math.sin(th), 0, math.cos(th)]])
    zbuf = np.full((R, R), -1e9)
    col = np.zeros((R, R, 3)) + np.array([88, 90, 96])
    lrot = light  # light fixed to the camera
    for P, N, UV, T, (tex, flat), ds in prims:
        Q = (P - C) @ rot.T
        NN = N @ rot.T
        px = (Q[:, 0] / a.span + 0.5) * R
        py = (0.5 - Q[:, 1] / a.span) * R
        for t in T:
            x0, x1, x2 = px[t]
            y0, y1, y2 = py[t]
            n_face = np.cross(Q[t[1]] - Q[t[0]], Q[t[2]] - Q[t[0]])
            if n_face[2] <= 0 and not ds:
                continue
            xmin, xmax = int(max(0, math.floor(min(x0, x1, x2)))), int(min(R - 1, math.ceil(max(x0, x1, x2))))
            ymin, ymax = int(max(0, math.floor(min(y0, y1, y2)))), int(min(R - 1, math.ceil(max(y0, y1, y2))))
            if xmin > xmax or ymin > ymax:
                continue
            xs, ys = np.meshgrid(np.arange(xmin, xmax + 1) + 0.5, np.arange(ymin, ymax + 1) + 0.5)
            den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(den) < 1e-12:
                continue
            l0 = ((y1 - y2) * (xs - x2) + (x2 - x1) * (ys - y2)) / den
            l1 = ((y2 - y0) * (xs - x2) + (x0 - x2) * (ys - y2)) / den
            l2 = 1 - l0 - l1
            inside = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
            if not inside.any():
                continue
            z = l0 * Q[t[0], 2] + l1 * Q[t[1], 2] + l2 * Q[t[2], 2]
            sub = zbuf[ymin:ymax + 1, xmin:xmax + 1]
            win = inside & (z > sub)
            if not win.any():
                continue
            sub[win] = z[win]
            nrm = (l0[..., None] * NN[t[0]] + l1[..., None] * NN[t[1]] + l2[..., None] * NN[t[2]])[win]
            nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
            if n_face[2] <= 0:
                nrm = -nrm
            shade = 0.35 + 0.75 * np.clip(nrm @ lrot, 0, 1)
            if a.clay or (tex is None and flat is None):
                c = np.array([170, 165, 160.0])[None] * shade[:, None]
            elif tex is None:
                c = flat[None] * shade[:, None]
            else:
                uv = (l0[..., None] * UV[t[0]] + l1[..., None] * UV[t[1]] + l2[..., None] * UV[t[2]])[win]
                h, w = tex.shape[:2]
                ui = np.clip((uv[:, 0] % 1.0) * w, 0, w - 1).astype(int)
                vi = np.clip((uv[:, 1] % 1.0) * h, 0, h - 1).astype(int)
                c = tex[vi, ui] * np.clip(shade, 0, 1.25)[:, None]
            csub = col[ymin:ymax + 1, xmin:xmax + 1]
            csub[win] = c
    im = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8))
    ImageDraw.Draw(im).text((6, 4), vname, fill=(255, 255, 0))
    tiles.append(im)
out = Image.new('RGB', (R * len(tiles), R))
for i, t in enumerate(tiles):
    out.paste(t, (i * R, 0))
out.save(a.out)
print('WROTE', a.out)
