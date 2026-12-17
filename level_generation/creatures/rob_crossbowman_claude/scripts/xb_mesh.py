"""Crossbowman (lane L6b): small mesh kit for the procedural props (crossbow, bolt case, shield): swept tubes with
per-station sections, UV charts per part (u along the path in metres, v around the section in metres), shelf packing
of the charts into one square atlas at one texel density, smooth normals per part, and a GLB writer for a rigid
attachment (one mesh, one material with base colour, metallic-roughness and optional normal textures, LODs as
openyamm_lods meshes are not written: these props are small)."""
import io
import json
import struct

import numpy as np
from PIL import Image


class Part:
    def __init__(self, name, pos, tri, uv, group):
        self.name, self.pos, self.tri, self.uv, self.group = name, np.asarray(pos, float), np.asarray(tri, int), \
            np.asarray(uv, float), group


def frames_along(path, ref):
    """Tangent/normal/binormal per path point; the normal is ref made orthogonal to the tangent."""
    path = np.asarray(path, float)
    t = np.gradient(path, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    ref = np.broadcast_to(np.asarray(ref, float), path.shape)
    n = ref - t * np.sum(ref * t, axis=1, keepdims=True)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    b = np.cross(t, n)
    return t, n, b


def sweep(name, path, sections, ref, group, caps=True):
    """A closed tube along `path` (n, 3); sections: (n, k, 2) loop points in the (normal, binormal) plane per station
    (counter-clockwise seen from the path's end). UVs: u = arc length, v = perimeter length (metres)."""
    path = np.asarray(path, float)
    sec = np.asarray(sections, float)
    n, k = sec.shape[:2]
    t, nn, bb = frames_along(path, ref)
    ring = path[:, None, :] + sec[..., 0:1] * nn[:, None, :] + sec[..., 1:2] * bb[:, None, :]
    # duplicate the first column for the UV seam
    ring = np.concatenate([ring, ring[:, :1]], 1)
    sec2 = np.concatenate([sec, sec[:, :1]], 1)
    per = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(sec2, axis=1), axis=2), 1)], 1)
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    U = np.broadcast_to(arc[:, None], per.shape)
    pos = ring.reshape(-1, 3)
    uv = np.stack([U.reshape(-1), per.mean(0)[None, :].repeat(n, 0).reshape(-1)], 1)
    K = k + 1
    tri = []
    for i in range(n - 1):
        for j in range(k):
            a, b, c, d = i * K + j, i * K + j + 1, (i + 1) * K + j, (i + 1) * K + j + 1
            tri += [[a, c, b], [b, c, d]]
    tri = np.array(tri)
    parts = [Part(name, pos, tri, uv, group)]
    if caps:
        for end, flip in ((0, True), (n - 1, False)):
            cp = ring[end, :k]
            centre = cp.mean(0)
            cpos = np.vstack([cp, centre])
            cuv = np.c_[sec[end, :, 0] - sec[end, :, 0].min(), sec[end, :, 1] - sec[end, :, 1].min()]
            cuv = np.vstack([cuv, cuv.mean(0)])
            ct = np.array([[j, (j + 1) % k, k] for j in range(k)])
            if flip:
                ct = ct[:, ::-1]
            parts.append(Part(name + ('_cap0' if end == 0 else '_cap1'), cpos, ct, cuv, group))
    # outward winding (glTF: counter-clockwise seen from outside): the tube's signed volume about its own centroid
    # must be positive; the caps follow the tube
    c = pos.mean(0)
    a, b, d = pos[tri[:, 0]] - c, pos[tri[:, 1]] - c, pos[tri[:, 2]] - c
    if np.einsum('ij,ij->i', a, np.cross(b, d)).sum() < 0:
        for q in parts:
            q.tri = q.tri[:, ::-1].copy()
    return parts


def ellipse(k, rx, ry, phase=0.0):
    a = np.linspace(0, 2 * np.pi, k, endpoint=False) + phase
    return np.stack([rx * np.cos(a), ry * np.sin(a)], 1)


def pack(parts, size, texel_m, margin=3):
    """Shelf-pack every part's chart (its own UV bounds, in metres) at texel_m metres per texel; returns the scale used
    (shrunk until everything fits) and writes part.uv into [0, 1]."""
    scale = 1.0 / texel_m
    while True:
        boxes = []
        for p in parts:
            lo = p.uv.min(0)
            wh = (p.uv.max(0) - lo) * scale
            rot = wh[1] > wh[0] * 1.5
            boxes.append((lo, wh[::-1] if rot else wh, rot))
        order = sorted(range(len(parts)), key=lambda i: -boxes[i][1][1])
        x = y = row = 0
        place = {}
        ok = True
        for i in order:
            w, h = boxes[i][1] + 2 * margin
            if x + w > size:
                x, y, row = 0, y + row, 0
            if y + h > size or w > size:
                ok = False
                break
            place[i] = (x + margin, y + margin)
            x += w
            row = max(row, h)
        if ok:
            break
        scale *= 0.95
    for i, p in enumerate(parts):
        lo, wh, rot = boxes[i]
        q = (p.uv - lo) * scale
        if rot:
            q = q[:, ::-1]
        ox, oy = place[i]
        p.uv = np.c_[(q[:, 0] + ox) / size, (q[:, 1] + oy) / size]
        p.box = (ox, oy, wh[0], wh[1])
    return scale


def smooth_normals(pos, tri):
    fn = np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]])
    vn = np.zeros_like(pos)
    for c in range(3):
        np.add.at(vn, tri[:, c], fn)
    return vn / (np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12)


def write_glb(path, mesh_name, parts, images, material_name, metallic=0.0, roughness=1.0, double_sided=False,
              generator='rob_crossbowman_claude'):
    """One node, one mesh, one primitive (parts concatenated, normals smoothed per part). images: dict with
    'base' (RGB PIL), optional 'mr' (metal-rough PIL, G roughness, B metallic) and 'normal'."""
    P, Tr, UV, N = [], [], [], []
    off = 0
    for p in parts:
        P.append(p.pos)
        UV.append(p.uv)
        N.append(p.nrm if getattr(p, "nrm", None) is not None else smooth_normals(p.pos, p.tri))
        Tr.append(p.tri + off)
        off += len(p.pos)
    P, Tr, UV, N = np.vstack(P), np.vstack(Tr), np.vstack(UV), np.vstack(N)
    buf = bytearray()
    views, accs = [], []

    def add(arr, ctype, typ, target=None, minmax=False):
        data = np.ascontiguousarray(arr).tobytes()
        buf.extend(b'\0' * (-len(buf) % 4))
        v = {'buffer': 0, 'byteOffset': len(buf), 'byteLength': len(data)}
        if target:
            v['target'] = target
        buf.extend(data)
        views.append(v)
        a = {'bufferView': len(views) - 1, 'componentType': ctype, 'count': len(arr), 'type': typ}
        if minmax:
            a['min'] = np.asarray(arr).min(0).tolist()
            a['max'] = np.asarray(arr).max(0).tolist()
        accs.append(a)
        return len(accs) - 1

    ip = add(P.astype(np.float32), 5126, 'VEC3', 34962, True)
    inn = add(N.astype(np.float32), 5126, 'VEC3', 34962)
    iu = add(UV.astype(np.float32), 5126, 'VEC2', 34962)
    ii = add(Tr.reshape(-1).astype(np.uint32 if off > 65535 else np.uint16), 5125 if off > 65535 else 5123,
             'SCALAR', 34963)
    imgs, texs = [], []
    for key in ('base', 'mr', 'normal'):
        if key not in images:
            continue
        b = io.BytesIO()
        images[key].save(b, 'PNG')
        buf.extend(b'\0' * (-len(buf) % 4))
        views.append({'buffer': 0, 'byteOffset': len(buf), 'byteLength': len(b.getvalue())})
        buf.extend(b.getvalue())
        imgs.append({'bufferView': len(views) - 1, 'mimeType': 'image/png', 'name': f'{mesh_name}_{key}'})
        texs.append({'source': len(imgs) - 1, 'sampler': 0})
    mat = {'name': material_name, 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0},
                                                           'metallicFactor': metallic if 'mr' not in images else 1.0,
                                                           'roughnessFactor': roughness if 'mr' not in images else 1.0}}
    k = 1
    if 'mr' in images:
        mat['pbrMetallicRoughness']['metallicRoughnessTexture'] = {'index': k}
        k += 1
    if 'normal' in images:
        mat['normalTexture'] = {'index': k}
    if double_sided:
        mat['doubleSided'] = True
    gl = {'asset': {'version': '2.0', 'generator': generator}, 'scene': 0, 'scenes': [{'nodes': [0]}],
          'nodes': [{'name': mesh_name, 'mesh': 0}],
          'meshes': [{'name': mesh_name, 'primitives': [{'attributes': {'POSITION': ip, 'NORMAL': inn,
                                                                         'TEXCOORD_0': iu},
                                                          'indices': ii, 'material': 0}]}],
          'materials': [mat], 'textures': texs,
          'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}],
          'images': imgs, 'bufferViews': views, 'accessors': accs, 'buffers': [{'byteLength': len(buf)}]}
    js = json.dumps(gl, separators=(',', ':')).encode()
    js += b' ' * (-len(js) % 4)
    buf.extend(b'\0' * (-len(buf) % 4))
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(buf)))
        f.write(struct.pack('<II', len(js), 0x4E4F534A) + js)
        f.write(struct.pack('<II', len(buf), 0x004E4942) + bytes(buf))
    return len(Tr)
