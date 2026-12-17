#!/usr/bin/env python3
"""rob_prophet: the halo attachment (TIERS.md: the halo replaces the base's sun crown, ORCHESTRATOR.md §4.3 rigid
parts are attachments). A flat disc behind the skull, facing forward (+z), authored in B_Head's joint space (the
attachment node), double-sided, with a 1K texture resampled from the front master's halo.

Placement (halo_measure.py, front master 1024 x 1536): figure bottom row 1463 = floor, hair top row 197 = the cut
mesh's top 1.503 m, so 1.187 mm per pixel; the halo's outline circle: centre (510.1, 245.1), radius 130.2 px ->
radius 0.155 m, centre y 1.446 m, x 0; the plane 15 mm behind the back of the skull at the halo centre height
(z -0.062 there; the collar, at z -0.120
lower down, stays behind the disc as in the back master).
Texture: every texel is taken from the master's clean top sector of the halo (60-120 degrees, above the hair and
laurel), at its angle modulo 60 degrees (the pattern is six-fold); inside radius 0.45 the radius is mirrored outward.
Writes export/rob_prophet_halo.glb and review/halo/halo_texture.png. Usage: build_halo.py"""
import io
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
import sys  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

PX = 1.503 / (1463 - 197)
CX, CY, R_PX = 510.1, 245.1, 130.2
RADIUS = R_PX * PX
CENTRE = np.array([0.0, (1463 - CY) * PX, -0.062 - 0.015])
TEX = 1024

# --- texture
m = np.asarray(Image.open(HERE / 'requests' / 'masters_a' / '01_front.png').convert('RGBA')).astype(np.float64)
H, W = m.shape[:2]


def master_at(px, py):
    xi = np.clip(np.round(px).astype(int), 0, W - 1)
    yi = np.clip(np.round(py).astype(int), 0, H - 1)
    return m[yi, xi, :3]


v, u = np.mgrid[0:TEX, 0:TEX]
dx = (u + 0.5) / TEX * 2 - 1
dy = 1 - (v + 0.5) / TEX * 2
rr = np.hypot(dx, dy)
th = np.degrees(np.arctan2(dy, dx))
# every texel samples the clean top sector (60-120 degrees, above the hair and laurel) at the same angle modulo the
# pattern's six-fold turn; inside radius 0.45 (where the head sits even in that sector) the radius is mirrored outward
tt = np.radians(60 + np.abs(np.mod(th - 60, 120) - 60) )  # folded (mirror) so sector edges meet without a seam
r2 = np.where(rr < 0.45, 0.45 + (0.45 - rr) * 0.5, rr)
out = master_at(CX + r2 * R_PX * np.cos(tt), CY - r2 * R_PX * np.sin(tt))
print('texture: every texel from the top sector (six-fold turn), inner radius 0.45 mirrored')
alpha = np.clip((1.0 - rr) * TEX / 4, 0, 1)
img = Image.fromarray(np.dstack([np.clip(out, 0, 255), alpha * 255]).astype(np.uint8), 'RGBA')
(HERE / 'review' / 'halo').mkdir(parents=True, exist_ok=True)
img.save(HERE / 'review' / 'halo' / 'halo_texture.png')

# --- mesh in B_Head joint space
g = Glb(HERE / 'work' / 'source_mm7_m174.glb')
doc = g.doc
names = [n.get('name') for n in doc['nodes']]
skin = doc['skins'][0]
ji = [names[j] for j in skin['joints']].index('B_Head')
ibm = np.asarray(g.accessor(skin['inverseBindMatrices']), np.float64).reshape(-1, 4, 4).transpose(0, 2, 1)[ji]
N = 64
ang = np.linspace(0, 2 * np.pi, N, endpoint=False)
ring = np.c_[np.cos(ang), np.sin(ang)]
pos_w = np.vstack([CENTRE, CENTRE + np.c_[ring * RADIUS, np.zeros(N)]])
uv = np.vstack([[0.5, 0.5], np.c_[0.5 + 0.5 * ring[:, 0], 0.5 - 0.5 * ring[:, 1]]])
nrm_w = np.tile([0.0, 0.0, 1.0], (N + 1, 1))
pos_j = (np.c_[pos_w, np.ones(N + 1)] @ ibm.T)[:, :3]
nrm_j = nrm_w @ ibm[:3, :3].T
nrm_j /= np.linalg.norm(nrm_j, axis=1, keepdims=True)
idx = np.array([[0, 1 + i, 1 + (i + 1) % N] for i in range(N)], np.uint16).reshape(-1)

buf = bytearray()
views, accs = [], []


def add(arr, ctype, typ, target=None, minmax=False):
    data = arr.tobytes()
    while len(buf) % 4:
        buf.append(0)
    view = {'buffer': 0, 'byteOffset': len(buf), 'byteLength': len(data)}
    if target:
        view['target'] = target
    buf.extend(data)
    views.append(view)
    acc = {'bufferView': len(views) - 1, 'componentType': ctype, 'count': len(arr),
           'type': typ}
    if minmax:
        acc['min'] = arr.min(0).tolist()
        acc['max'] = arr.max(0).tolist()
    accs.append(acc)
    return len(accs) - 1


ip = add(pos_j.astype(np.float32), 5126, 'VEC3', 34962, True)
inn = add(nrm_j.astype(np.float32), 5126, 'VEC3', 34962)
iu = add(uv.astype(np.float32), 5126, 'VEC2', 34962)
ii = add(idx, 5123, 'SCALAR', 34963)
png = io.BytesIO()
img.save(png, 'PNG')
while len(buf) % 4:
    buf.append(0)
views.append({'buffer': 0, 'byteOffset': len(buf), 'byteLength': len(png.getvalue())})
buf.extend(png.getvalue())
gl = {
    'asset': {'version': '2.0', 'generator': 'rob_prophet_claude/scripts/build_halo.py'},
    'scene': 0, 'scenes': [{'nodes': [0]}],
    'nodes': [{'name': 'Halo', 'mesh': 0}],
    'meshes': [{'name': 'Halo', 'primitives': [{'attributes': {'POSITION': ip, 'NORMAL': inn, 'TEXCOORD_0': iu},
                                                 'indices': ii, 'material': 0}]}],
    'materials': [{'name': 'Halo', 'doubleSided': True, 'alphaMode': 'MASK', 'alphaCutoff': 0.5,
                   'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0.0,
                                            'roughnessFactor': 1.0}}],
    'textures': [{'source': 0, 'sampler': 0}],
    'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}],
    'images': [{'bufferView': len(views) - 1, 'mimeType': 'image/png', 'name': 'halo_basecolor'}],
    'bufferViews': views, 'accessors': accs, 'buffers': [{'byteLength': len(buf)}],
}
js = json.dumps(gl, separators=(',', ':')).encode()
js += b' ' * (-len(js) % 4)
while len(buf) % 4:
    buf.append(0)
out_path = HERE / 'export' / 'rob_prophet_halo.glb'
out_path.parent.mkdir(parents=True, exist_ok=True)
with open(out_path, 'wb') as f:
    f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(buf)))
    f.write(struct.pack('<II', len(js), 0x4E4F534A) + js)
    f.write(struct.pack('<II', len(buf), 0x004E4942) + bytes(buf))
print(f'WROTE {out_path}: radius {RADIUS:.3f} m, centre {CENTRE.round(3).tolist()} (bind pose), {N} segments')
