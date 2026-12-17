"""Paint the scimitar prop by planar projection of its flat-on master (uploads/prop_scimitar/01_profile.png, tip up,
haze cleared), no Meshy credits: the blade is flat (4 mm), so one projection along the prop's thickness axis (Z in
the Sword joint's space) gives both faces; the hilt's sides take the nearest projected colour. The prop's (x, y)
silhouette is fitted to the image's alpha box (scale per axis), the x flip chosen by silhouette overlap (IoU), then
the image is cropped to that box and written into a copy of the prop GLB with TEXCOORD_0, a base colour texture and
the old metal factors (metallic 0.6, roughness 0.4).
Usage: python3 scimitar_tex.py <prop glb> <out glb> [texture px, default 1024] -> prints IoU and the flip."""
import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

N = Path(__file__).resolve().parents[1]
SRC, OUT = sys.argv[1], sys.argv[2]
PX = int(sys.argv[3]) if len(sys.argv) > 3 else 1024
raw = open(SRC, 'rb').read()
jl = struct.unpack('<I', raw[12:16])[0]
J = json.loads(raw[20:20 + jl])
off = 20 + jl
bl = struct.unpack('<I', raw[off:off + 4])[0]
BIN = bytearray(raw[off + 8:off + 8 + bl])


def acc(i, dt, k):
    a = J['accessors'][i]
    bv = J['bufferViews'][a['bufferView']]
    o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bytes(BIN[o:o + a['count'] * k * np.dtype(dt).itemsize]), dt).reshape(a['count'], k)


prim = J['meshes'][0]['primitives'][0]
Pp = acc(prim['attributes']['POSITION'], np.float32, 3).astype(float)
T = acc(prim['indices'], np.uint16, 1).reshape(-1, 3)
im = Image.open(N / 'uploads' / 'prop_scimitar' / '01_profile.png').convert('RGBA')
A = np.array(im)[:, :, 3] > 40
ys, xs = np.nonzero(A)
x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
crop = im.crop((x0, y0, x1, y1))
W, H = crop.size
mask = np.array(crop)[:, :, 3] > 40
# landmark along the length: the top of the guard (claws included). Mesh: the highest y bin in the lower 35 % whose
# x extent is over twice the blade's median; image: the highest row in the lower 35 % that is mostly gold.
yb = np.linspace(Pp[:, 1].min(), Pp[:, 1].max(), 161)
wid = np.array([np.ptp(Pp[(Pp[:, 1] >= a) & (Pp[:, 1] < b), 0]) if ((Pp[:, 1] >= a) & (Pp[:, 1] < b)).sum() > 1
                else 0.0 for a, b in zip(yb[:-1], yb[1:])])
low = np.arange(160) < 56
blade_w = np.median(wid[~low][wid[~low] > 0])
g_mesh = (yb[np.nonzero(low & (wid > 2 * blade_w))[0].max() + 1] - yb[0]) / (yb[-1] - yb[0])
ca = np.array(crop).astype(float)
gold = (ca[:, :, 0] - ca[:, :, 2] > 35) & mask
frac = gold.sum(1) / np.maximum(mask.sum(1), 1)
rows = np.nonzero((np.arange(H) > 0.65 * H) & (frac > 0.5))[0]
g_img = (H - rows.min()) / H
print('LANDMARK guard top: mesh', round(float(g_mesh), 3), 'image', round(float(g_img), 3))


def vmap(V):
    return np.where(V < g_mesh, V * g_img / g_mesh, g_img + (V - g_mesh) * (1 - g_img) / (1 - g_mesh))


best = None
for flip in (1.0, -1.0):
    u = flip * Pp[:, 0]
    v = Pp[:, 1]
    U = (u - u.min()) / (u.max() - u.min())
    V = vmap((v - v.min()) / (v.max() - v.min()))
    sil = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(sil)
    for t in T:
        d.polygon([(U[k] * (W - 1), (1 - V[k]) * (H - 1)) for k in t], fill=255)
    m2 = np.array(sil) > 0
    iou = float((m2 & mask).sum() / max((m2 | mask).sum(), 1))
    if best is None or iou > best[0]:
        best = (iou, flip, U, V)
iou, flip, U, V = best
print('SCIMITAR_TEX', json.dumps({'iou': round(iou, 3), 'flip_x': flip, 'image_box': [int(x0), int(y0), int(x1),
                                                                                         int(y1)]}))
# texture: the crop, padded square-ish to a power of two, alpha holes filled with the nearest opaque colour (edges)
tex = crop.resize((max(8, int(PX * W / max(W, H))), PX) if H >= W else (PX, int(PX * H / W)), Image.LANCZOS)
arr = np.array(tex).astype(float)
op = arr[:, :, 3] > 40
from scipy.ndimage import distance_transform_edt  # noqa: E402
_, (iy, ix) = distance_transform_edt(~op, return_indices=True)
rgb = arr[iy, ix, :3].astype(np.uint8)
tex = Image.fromarray(rgb, 'RGB')
buf = io.BytesIO()
tex.save(buf, 'PNG')
png = buf.getvalue()
uv = np.c_[U, 1 - V].astype(np.float32)        # glTF v points down


def add(data, target=None):
    while len(BIN) % 4:
        BIN.append(0)
    o = len(BIN)
    BIN.extend(data)
    bv = {'buffer': 0, 'byteOffset': o, 'byteLength': len(data)}
    if target:
        bv['target'] = target
    J['bufferViews'].append(bv)
    return len(J['bufferViews']) - 1


bv_uv = add(uv.tobytes(), 34962)
J['accessors'].append({'bufferView': bv_uv, 'componentType': 5126, 'count': len(uv), 'type': 'VEC2'})
prim['attributes']['TEXCOORD_0'] = len(J['accessors']) - 1
bv_im = add(png)
J['images'] = [{'bufferView': bv_im, 'mimeType': 'image/png', 'name': 'scimitar_basecolor'}]
J['samplers'] = [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}]
J['textures'] = [{'sampler': 0, 'source': 0}]
J['materials'] = [{'name': 'scimitar', 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0},
                                                                'metallicFactor': 0.6, 'roughnessFactor': 0.4}}]
while len(BIN) % 4:
    BIN.append(0)
J['buffers'][0]['byteLength'] = len(BIN)
js = json.dumps(J, separators=(',', ':')).encode()
while len(js) % 4:
    js += b' '
out = b'glTF' + struct.pack('<II', 2, 12 + 8 + len(js) + 8 + len(BIN))
out += struct.pack('<I', len(js)) + b'JSON' + js + struct.pack('<I', len(BIN)) + b'BIN\x00' + bytes(BIN)
Path(OUT).parent.mkdir(parents=True, exist_ok=True)
open(OUT, 'wb').write(out)
print('WROTE', OUT, len(out))
