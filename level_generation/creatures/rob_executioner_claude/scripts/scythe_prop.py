#!/usr/bin/env python3
"""The Executioner's scythe as a full-detail static GLB in its grip frame (gltf venv), ready for build_lods.py.

Source: the retexture upload (uploads/meshy/scythe_v1.glb: the Meshy Smart Topology scythe, unit length along +Y,
blade towards -X, UVs by uv_atlas) and the Meshy retexture's maps (meshy/retexture_scythe_v1, 4K colour, 2K metal and
roughness).
1. The blade lengthened (coordinator, 2026-12-11: about 1.5x): every vertex beyond the blade root (x < ROOT_X, above
   the upper wrap) moves away from the root R by 1 + 0.5 w along x and 1 + 0.25 w along y, w a smoothstep over the
   first BLEND of the blade so the socket keeps its shape; the curve grows about 1.45x. Normals by the inverse
   transpose of the local stretch.
2. Grip frame: origin on the haft axis at the hand wrap (GRIP_Y, the brief's "red cloth wrap at the hand position"),
   +Y along the haft to the head, +Z the blade's direction, +X = Y x Z; scaled to LENGTH metres (0.95 of the
   Executioner's Standing height, 2.19 m). 2b: the wrap made round where the fist closes.
3. Maps at 2K: base colour (Lanczos from 4K) and metal/roughness (G roughness, B metallic), then the nearest-texel
   gutter fill (gutter_fill.py on the upload's layout). The full level is only the bake source of the runtime levels'
   own textures (scythe_ex.sh) and is dropped by scythe_promote.py.
Writes <out dir>/scythe_full.glb: node Scythe, mesh LOD0 plus four placeholder levels in extras.openyamm_lods (copies,
for build_lods.py to replace), material ExecutionerScythe; and <out dir>/scythe_full.json.
Usage: scythe_prop.py <out dir> [length m]"""
import json, os, struct, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb_mesh import read_mesh

HERE = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
LENGTH = float(sys.argv[2]) if len(sys.argv) > 2 else 2.08
HAFT_X, HAFT_Z = 0.1208, 0.0          # haft axis in the upload (measured below the head, scythe/profile.py)
GRIP_Y = 0.08                         # the long red wrap (y 0.05..0.11 of the unit length)
ROOT_X, ROOT_Y, BLEND, ABOVE = 0.085, 0.40, 0.05, 0.18
G = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python'
GF = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gutter_fill.py'

up = HERE / 'uploads' / 'meshy' / 'scythe_v1.glb'
P, N, UV, T = read_mesh(str(up))
# 1. blade
t = np.clip((ROOT_X - P[:, 0]) / BLEND, 0, 1); w = t * t * (3 - 2 * t) * (P[:, 1] > ABOVE)
sx, sy = 1 + 0.5 * w, 1 + 0.25 * w
P2 = P.copy(); P2[:, 0] = ROOT_X + (P[:, 0] - ROOT_X) * sx; P2[:, 1] = ROOT_Y + (P[:, 1] - ROOT_Y) * sy
N2 = N.copy(); N2[:, 0] /= sx; N2[:, 1] /= sy; N2 /= np.maximum(np.linalg.norm(N2, axis=1, keepdims=True), 1e-12)
# 2. grip frame: rows are the new axes in upload coordinates
R = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)
Q = (P2 - [HAFT_X, GRIP_Y, HAFT_Z]) @ R.T * LENGTH
NQ = N2 @ R.T
# 2b. a round grip: the Meshy wrap is lumpy (radius 2.3..4.0 cm, its centre up to 1.5 cm off the axis), so a fist
# solved on its median radius leaves fingers inside the dips (grip_audit_gate.py's sink). Within GRIP_IN of the grip
# centre every vertex goes onto a cylinder of the wrap's median radius about the haft axis, easing back to the
# Meshy shape by GRIP_OUT; the section centres ease onto the axis the same way. Normals turn radial with it.
GRIP_IN, GRIP_OUT = 0.075, 0.115
ay = np.abs(Q[:, 1])
wg = np.clip((GRIP_OUT - ay) / (GRIP_OUT - GRIP_IN), 0, 1); wg = wg * wg * (3 - 2 * wg)
zone = ay < GRIP_OUT
cen = np.zeros((len(Q), 2))
for i in np.where(zone)[0]:
    k = zone & (np.abs(Q[:, 1] - Q[i, 1]) < 0.015)
    cen[i] = Q[k][:, [0, 2]].mean(0)
rv = Q[:, [0, 2]] - cen; rr = np.linalg.norm(rv, axis=1)
R_GRIP = float(np.median(rr[ay < GRIP_IN]))
dirn = rv / np.maximum(rr[:, None], 1e-9)
newr = rr + (R_GRIP - rr) * wg
newc = cen * (1 - wg[:, None])
Q[zone, 0] = (newc + dirn * newr[:, None])[zone, 0]; Q[zone, 2] = (newc + dirn * newr[:, None])[zone, 1]
nr = np.c_[dirn[:, 0], np.zeros(len(Q)), dirn[:, 1]]
NQ[zone] = NQ[zone] * (1 - wg[zone, None]) + nr[zone] * wg[zone, None]
NQ /= np.maximum(np.linalg.norm(NQ, axis=1, keepdims=True), 1e-12)
rep = {'length_m': LENGTH, 'grip_y_unit': GRIP_Y, 'tris': int(len(T)), 'verts': int(len(Q)),
       'bbox_min': Q.min(0).round(4).tolist(), 'bbox_max': Q.max(0).round(4).tolist(),
       'butt_from_grip_m': round(float(-Q[:, 1].min()), 4), 'top_from_grip_m': round(float(Q[:, 1].max()), 4),
       'blade_reach_m': round(float(Q[:, 2].max()), 4),
       'blade_reach_before_m': round(float(((HAFT_X - P[:, 0]).max()) * LENGTH), 4)}
low = (Q[:, 1] < -0.3) & (Q[:, 1] > -0.8)
rep['haft_radius_m'] = round(float(np.median(np.linalg.norm(Q[low][:, [0, 2]], axis=1))), 4)
rep['grip_radius_m'] = round(R_GRIP, 4)
# 3. maps
src = HERE / 'meshy' / 'retexture_scythe_v1'
Image.open(src / 'texture_urls_0_base_color.png').convert('RGB').resize((2048, 2048), Image.LANCZOS).save(OUT / 'scythe_basecolor.png')
rough = np.asarray(Image.open(src / 'texture_urls_0_roughness.png').convert('L').resize((2048, 2048), Image.LANCZOS))
metal = np.asarray(Image.open(src / 'texture_urls_0_metallic.png').convert('L').resize((2048, 2048), Image.LANCZOS))
mr = np.dstack([np.full_like(rough, 255), rough, metal]); Image.fromarray(mr).save(OUT / 'scythe_metal_rough.png')
r = subprocess.run([G, GF, str(up), str(OUT / 'scythe_basecolor.png'), str(OUT / 'scythe_metal_rough.png'), '--in-place'],
                   capture_output=True, text=True)
rep['gutter'] = [l for l in r.stdout.splitlines() if 'GUTTER' in l][-2:]


# 4. GLB
def pad(b, c=b'\0'):
    return b + c * ((4 - len(b) % 4) % 4)


blob = bytearray(); bviews = []; accs = []


def add(arr, typ, target=None, ctype=5126, minmax=False):
    global blob
    arr = np.ascontiguousarray(arr)
    off = len(blob); data = arr.tobytes(); blob += pad(data)
    bv = {'buffer': 0, 'byteOffset': off, 'byteLength': len(data)}
    if target: bv['target'] = target
    bviews.append(bv)
    a = {'bufferView': len(bviews) - 1, 'componentType': ctype, 'count': int(len(arr)), 'type': typ}
    if minmax: a['min'] = arr.min(0).tolist(); a['max'] = arr.max(0).tolist()
    accs.append(a); return len(accs) - 1


def image(path):
    global blob
    data = open(path, 'rb').read(); off = len(blob); blob += pad(data)
    bviews.append({'buffer': 0, 'byteOffset': off, 'byteLength': len(data)})
    return {'bufferView': len(bviews) - 1, 'mimeType': 'image/png'}


ip = add(Q.astype(np.float32), 'VEC3', 34962, minmax=True)
inn = add(NQ.astype(np.float32), 'VEC3', 34962)
iuv = add(UV.astype(np.float32), 'VEC2', 34962)
ii = add(T.astype(np.uint32).ravel(), 'SCALAR', 34963, ctype=5125)
prim = {'attributes': {'POSITION': ip, 'NORMAL': inn, 'TEXCOORD_0': iuv}, 'indices': ii, 'material': 0}
meshes = [{'name': 'Scythe', 'primitives': [prim], 'extras': {'openyamm_lods': [1, 2, 3, 4]}}]
meshes += [{'name': f'Scythe_LOD{k}', 'primitives': [dict(prim)]} for k in (1, 2, 3, 4)]
images = [image(OUT / 'scythe_basecolor.png'), image(OUT / 'scythe_metal_rough.png')]
doc = {'asset': {'version': '2.0', 'generator': 'rob_executioner_claude scythe_prop.py'}, 'scene': 0,
       'scenes': [{'nodes': [0]}], 'nodes': [{'name': 'Scythe', 'mesh': 0}], 'meshes': meshes,
       'materials': [{'name': 'ExecutionerScythe', 'pbrMetallicRoughness': {
           'baseColorTexture': {'index': 0}, 'metallicRoughnessTexture': {'index': 1},
           'metallicFactor': 1.0, 'roughnessFactor': 1.0}, 'extras': {'openyamm_specular': 0}}],
       'textures': [{'source': 0, 'sampler': 0}, {'source': 1, 'sampler': 0}],
       'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}],
       'images': images, 'bufferViews': bviews, 'accessors': accs, 'buffers': [{'byteLength': len(blob)}]}
js = pad(json.dumps(doc, separators=(',', ':')).encode(), b' ')
out = OUT / 'scythe_full.glb'
with open(out, 'wb') as f:
    f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob)))
    f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
    f.write(struct.pack('<II', len(blob), 0x004E4942)); f.write(bytes(blob))
json.dump(rep, open(OUT / 'scythe_full.json', 'w'), indent=1)
print('SCYTHE', out, json.dumps({k: v for k, v in rep.items() if k != 'gutter'}))
