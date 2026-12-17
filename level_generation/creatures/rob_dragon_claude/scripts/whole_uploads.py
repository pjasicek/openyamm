"""rob_dragon T2R (lane B3, 2026-12-12): whole-dragon uploads, one per texture set, as m182 v3 did ("every upload
carried the whole dragon, target set large, the other two small, so neighbouring sets get one scale size"): Meshy
projects the whole-dragon masters onto geometry with the same silhouette, so a set is not painted as if it were the
whole creature.

Per target set: the target's own upload (its locked layout, untouched) plus the other two sets' uploads, whose UVs are
scaled side by side into the largest empty square of the target layout (coverage raster at 512 px dilated by 6 px,
4 % inner margin), so no other-set triangle lands on a target texel. Positions and normals are the uploads' own
(bind pose, glTF frame). One mesh, one primitive, no materials. Also writes review/whole_upload_<set>.png (UV
picture: target grey, others red) and prints the free square's size.

Usage: whole_uploads.py   (sets: body uv_body1, wings uv_wings1, head uv_head2)"""
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
SETS = {'body': 'uv_body1', 'wings': 'uv_wings1', 'head': 'uv_head2'}
TYPES = {5126: np.float32, 5123: np.uint16, 5125: np.uint32}
NCOMP = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}


def read(path):
    data = Path(path).read_bytes()
    n = struct.unpack_from('<I', data, 12)[0]
    doc = json.loads(data[20:20 + n])
    binary = data[20 + n + 8:]

    def acc(i):
        a = doc['accessors'][i]
        bv = doc['bufferViews'][a['bufferView']]
        off = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        dt = np.dtype(TYPES[a['componentType']])
        return np.frombuffer(binary, dt, a['count'] * NCOMP[a['type']], off).reshape(a['count'], -1)
    pr = doc['meshes'][0]['primitives'][0]
    assert len(doc['meshes']) == 1 and len(doc['meshes'][0]['primitives']) == 1
    at = pr['attributes']
    return (acc(at['POSITION']).astype(np.float32), acc(at['NORMAL']).astype(np.float32),
            acc(at['TEXCOORD_0']).astype(np.float32), acc(pr['indices']).reshape(-1).astype(np.uint32))


def write(path, name, pos, nrm, uv, idx):
    chunks, views, accs = [], [], []

    def add(arr, ctype, kind, target, minmax=False):
        raw = arr.tobytes()
        off = sum(len(c) for c in chunks)
        chunks.append(raw + b'\0' * (-len(raw) % 4))
        views.append({'buffer': 0, 'byteOffset': off, 'byteLength': len(raw), 'target': target})
        a = {'bufferView': len(views) - 1, 'componentType': ctype, 'count': len(arr), 'type': kind}
        if minmax:
            a['min'] = arr.min(0).tolist()
            a['max'] = arr.max(0).tolist()
        accs.append(a)
        return len(accs) - 1
    p = add(pos.astype(np.float32), 5126, 'VEC3', 34962, True)
    n = add(nrm.astype(np.float32), 5126, 'VEC3', 34962)
    t = add(uv.astype(np.float32), 5126, 'VEC2', 34962)
    i = add(idx.astype(np.uint32), 5125, 'SCALAR', 34963)
    binary = b''.join(chunks)
    doc = {'asset': {'version': '2.0', 'generator': 'rob_dragon whole_uploads.py'}, 'scene': 0,
           'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': name}],
           'meshes': [{'name': name, 'primitives': [{'attributes': {'POSITION': p, 'NORMAL': n, 'TEXCOORD_0': t},
                                                     'indices': i}]}],
           'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': len(binary)}]}
    js = json.dumps(doc, separators=(',', ':')).encode()
    js += b' ' * (-len(js) % 4)
    out = struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(binary))
    out += struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(binary), 0x004E4942) + binary
    Path(path).write_bytes(out)


def coverage(uv, idx, size=512):
    img = Image.new('L', (size, size), 0)
    d = ImageDraw.Draw(img)
    for tri in idx.reshape(-1, 3):
        d.polygon([(float(uv[k, 0] * size), float(uv[k, 1] * size)) for k in tri], fill=255)
    return np.asarray(img) > 0


def largest_free_square(cov, pad=6):
    free = ~ndimage.binary_dilation(cov, iterations=pad)
    free[[0, -1], :] = False
    free[:, [0, -1]] = False
    dist = ndimage.distance_transform_cdt(free, metric='chessboard')
    y, x = np.unravel_index(np.argmax(dist), dist.shape)
    r = int(dist[y, x])
    return x - r + 1, y - r + 1, 2 * r - 1          # top-left (x, y) and side, in raster px


data = {s: read(HERE / 'texturing' / f'{lay}_body_upload.glb') for s, lay in SETS.items()}
report = {}
for target in SETS:
    pos, nrm, uv, idx = [list(v) for v in zip(data[target])]
    pos, nrm, uv, idx = [pos[0]], [nrm[0]], [uv[0].copy()], [idx[0]]
    size = 512
    cov = coverage(data[target][2], data[target][3], size)
    x0, y0, side = largest_free_square(cov)
    others = [s for s in SETS if s != target]
    # the two other layouts side by side in a 2 x 1 box, fitted into the free square with a 4 % inner margin
    box = side * 0.92 / size
    cell = box / 2
    ox, oy = (x0 + side * 0.04) / size, (y0 + side * 0.04 + side * 0.92 / 4) / size
    offset = len(pos[0])
    for k, s in enumerate(others):
        p2, n2, u2, i2 = data[s]
        u = u2 * cell + np.array([ox + k * cell, oy], np.float32)
        pos.append(p2)
        nrm.append(n2)
        uv.append(u)
        idx.append(i2 + offset)
        offset += len(p2)
    P, N, U, I = (np.concatenate(v) for v in (pos, nrm, uv, idx))
    clash = coverage(np.concatenate(uv[1:]), np.concatenate(idx[1:]) - len(pos[0]), size) & cov
    out = HERE / 'texturing' / f'whole_{target}_upload.glb'
    write(out, f'whole_{target}_upload', P, N, U, I)
    pic = Image.new('RGB', (size, size), (20, 20, 20))
    pic.paste(Image.fromarray((cov * 150).astype(np.uint8)).convert('RGB'))
    d = ImageDraw.Draw(pic)
    for tri in (np.concatenate(idx[1:]) - len(pos[0])).reshape(-1, 3):
        d.polygon([(float(U[len(pos[0]) + k, 0] * size), float(U[len(pos[0]) + k, 1] * size)) for k in tri],
                  fill=(230, 40, 30))
    (HERE / 'review').mkdir(exist_ok=True)
    pic.save(HERE / 'review' / f'whole_upload_{target}.png')
    report[target] = {'free_square_px_of_512': side, 'others_cell_share_of_side': round(cell, 4),
                      'other_texels_on_target': int(clash.sum()), 'vertices': len(P), 'triangles': len(I) // 3,
                      'upload': str(out.relative_to(HERE))}
print(json.dumps(report, indent=1))
