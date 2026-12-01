#!/usr/bin/env python3
"""Xeen attachment from an installed item model, carried by a bone of the body (remake_c, T4 and the dwarf's cape).

    make_attachment.py <spec.json> [--preview]

spec.json:
  {"source": "assets_source/.../item.glb",          # the item (every mesh = its LODs; node transforms identity)
   "out": "export/<name>.glb",
   "body": "assets_source/worlds/xeen/models/xeen_ske.glb", "bone": "mixamorig:Head",
   "place": {"scale": 0.27, "rotate_deg": [rx, ry, rz], "translate": [x, y, z]},   # item -> body model space, bind pose
                                                     # ("y_to", "z_to": the item's +y and +z axes, before rotate_deg)
   "node_name": "Helm",
   "drop_boxes": [[x0, y0, z0, x1, y1, z1], ...],   # optional: triangles whose centroid (item space) is inside go
   "recolor": [{"hue": [lo, hi], "sat": [lo, hi], "val": [lo, hi], "to_hue": h, "to_sat": s, "sat_scale": k,
                "val_scale": k}],                    # optional, on every base colour image (HSV, first match wins)
   "variants": {"<skin>": [recolor rules]}}          # optional: extra KHR_materials_variants skins, each a copy of
                                                     # the materials with its own recoloured base colour image

Every vertex is written in the bone's bind-pose space (inverse(bone world) . place), so the attachment rides the bone
with no socket node added to the body. Normals and tangents are rotated alike; the scale is baked into the positions.
"""
import copy
import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
import scene_lib as sl                                    # noqa: E402
from xeen_tiers import read, write                       # noqa: E402

ROOT = HERE.parents[3]


def euler(deg):
    rx, ry, rz = np.radians(deg)
    cx, sx, cy, sy, cz, sz = np.cos(rx), np.sin(rx), np.cos(ry), np.sin(ry), np.cos(rz), np.sin(rz)
    mx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    my = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    mz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return mz @ my @ mx


def basis(y_to, z_to):
    """Rotation taking the item's +y to y_to and its +z as near z_to as orthogonality allows."""
    y = np.asarray(y_to, float); y /= np.linalg.norm(y)
    z = np.asarray(z_to, float); z = z - y * np.dot(z, y); z /= np.linalg.norm(z)
    x = np.cross(y, z)
    return np.stack([x, y, z], 1)


def placement(place):
    m = np.eye(4)
    rot = basis(place['y_to'], place['z_to']) if 'y_to' in place else np.eye(3)
    m[:3, :3] = euler(place.get('rotate_deg', [0, 0, 0])) @ rot * place.get('scale', 1.0)
    m[:3, 3] = place.get('translate', [0, 0, 0])
    return m


def recolor_image(data, rules):
    img = Image.open(io.BytesIO(data))
    mode = img.mode
    rgba = np.asarray(img.convert('RGBA'), np.float64) / 255
    hsv = np.asarray(Image.fromarray((rgba[..., :3] * 255).astype(np.uint8)).convert('HSV'), np.float64) / 255
    h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    done = np.zeros(h.shape, bool)
    for r in rules:
        hl, hh = r.get('hue', [0, 360]); sl_, sh = r.get('sat', [0, 1]); vl, vh = r.get('val', [0, 1])
        hue_ok = (h >= hl) & (h <= hh) if hl <= hh else (h >= hl) | (h <= hh)
        sel = hue_ok & (s >= sl_) & (s <= sh) & (v >= vl) & (v <= vh) & ~done
        if 'to_hue' in r:
            h[sel] = r['to_hue']
        if 'to_sat' in r:
            s[sel] = r['to_sat']
        s[sel] = np.clip(s[sel] * r.get('sat_scale', 1.0), 0, 1)
        v[sel] = np.clip(v[sel] * r.get('val_scale', 1.0) + r.get('val_add', 0.0), 0, 1)
        done |= sel
    out = np.stack([h / 360 * 255, s * 255, v * 255], -1).astype(np.uint8)
    rgb = np.asarray(Image.fromarray(out, 'HSV').convert('RGB'))
    res = Image.fromarray(np.dstack([rgb, (rgba[..., 3] * 255).astype(np.uint8)]), 'RGBA')
    if mode != 'RGBA':
        res = res.convert('RGB')
    buf = io.BytesIO()
    res.save(buf, 'PNG')
    return buf.getvalue()


def append_image(doc, binary, data):
    pad = (-len(binary)) % 4
    binary = binary + b'\0' * pad
    doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(data)})
    binary = binary + data
    doc['images'].append({'bufferView': len(doc['bufferViews']) - 1, 'mimeType': 'image/png'})
    doc['textures'].append({'source': len(doc['images']) - 1})
    doc['buffers'][0]['byteLength'] = len(binary)
    return binary, len(doc['textures']) - 1


def image_bytes(doc, binary, texture):
    view = doc['bufferViews'][doc['images'][doc['textures'][texture]['source']]['bufferView']]
    start = view.get('byteOffset', 0)
    return binary[start:start + view['byteLength']]


def transform_accessor(doc, binary, index, m3, t, kind):
    acc = doc['accessors'][index]
    view = doc['bufferViews'][acc['bufferView']]
    n = {'VEC3': 3, 'VEC4': 4}[acc['type']]
    stride = view.get('byteStride', 4 * n)
    start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    raw = bytearray(binary)
    for i in range(acc['count']):
        off = start + i * stride
        vals = np.array(struct.unpack_from('<%df' % n, raw, off), np.float64)
        if kind == 'pos':
            vals[:3] = m3 @ vals[:3] + t
        else:
            d = m3 @ vals[:3]
            vals[:3] = d / max(np.linalg.norm(d), 1e-12)
        struct.pack_into('<%df' % n, raw, off, *vals)
    if kind == 'pos':
        pts = np.array([struct.unpack_from('<3f', raw, start + i * stride) for i in range(acc['count'])])
        acc['min'] = pts.min(0).tolist()
        acc['max'] = pts.max(0).tolist()
    return bytes(raw)


def drop_triangles(doc, binary, boxes):
    """Remove the triangles whose centroid lies in one of the item-space boxes (every LOD); new index data appended."""
    boxes = np.asarray(boxes, float)
    for mesh in doc['meshes']:
        for prim in mesh['primitives']:
            pos = sl.pt.accessor(doc, binary, prim['attributes']['POSITION']).astype(float)
            idx = sl.pt.accessor(doc, binary, prim['indices']).reshape(-1, 3).astype(np.int64)
            c = pos[idx].mean(1)
            inside = np.zeros(len(idx), bool)
            for b in boxes:
                inside |= np.all((c >= b[:3]) & (c <= b[3:]), axis=1)
            keep = idx[~inside].astype(np.uint32).reshape(-1)
            data = keep.tobytes()
            binary += b'\0' * ((-len(binary)) % 4)
            doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(data),
                                       'target': 34963})
            binary += data
            doc['accessors'].append({'bufferView': len(doc['bufferViews']) - 1, 'componentType': 5125,
                                     'count': int(len(keep)), 'type': 'SCALAR'})
            prim['indices'] = len(doc['accessors']) - 1
            print('  %s: dropped %d of %d triangles' % (mesh.get('name'), int(inside.sum()), len(idx)))
    return binary


def main():
    spec_path = Path(sys.argv[1])
    spec = json.loads(spec_path.read_text())
    doc, binary = read(ROOT / spec['source'])
    body = sl.Model(ROOT / spec['body'])
    bone_world = body.worlds()[body.by_name[spec['bone']]]
    m = np.linalg.inv(bone_world) @ placement(spec['place'])
    m3, t = m[:3, :3], m[:3, 3]
    rot = m3 / np.cbrt(np.linalg.det(m3))
    normal_m = np.linalg.inv(m3).T
    if spec.get('drop_boxes'):
        binary = drop_triangles(doc, binary, spec['drop_boxes'])
    done = set()
    for mesh in doc['meshes']:
        for prim in mesh['primitives']:
            a = prim['attributes']
            for key, kind, mat in (('POSITION', 'pos', m3), ('NORMAL', 'nor', normal_m), ('TANGENT', 'nor', rot)):
                if key in a and a[key] not in done:
                    binary = transform_accessor(doc, binary, a[key], mat, t, kind)
                    done.add(a[key])
    for node in doc['nodes']:
        for k in ('translation', 'rotation', 'scale', 'matrix'):
            node.pop(k, None)
        if 'mesh' in node and spec.get('node_name'):
            node['name'] = spec['node_name']
    # a determinant below zero would flip the winding; placements are rotations and positive scales only
    assert np.linalg.det(m3) > 0
    if spec.get('recolor'):
        images = set()
        for mat in doc['materials']:
            pbr = mat.get('pbrMetallicRoughness', {})
            if 'baseColorTexture' in pbr:
                images.add(doc['textures'][pbr['baseColorTexture']['index']]['source'])
        for src in sorted(images):
            view = doc['bufferViews'][doc['images'][src]['bufferView']]
            start = view.get('byteOffset', 0)
            data = recolor_image(binary[start:start + view['byteLength']], spec['recolor'])
            binary += b'\0' * ((-len(binary)) % 4)
            view['byteOffset'] = len(binary)
            view['byteLength'] = len(data)
            binary += data
            doc['images'][src]['mimeType'] = 'image/png'
    if spec.get('variants'):
        ext = doc.setdefault('extensions', {}).setdefault('KHR_materials_variants', {'variants': []})
        doc.setdefault('extensionsUsed', [])
        if 'KHR_materials_variants' not in doc['extensionsUsed']:
            doc['extensionsUsed'].append('KHR_materials_variants')
        base_count = len(doc['materials'])
        for name, rules in spec['variants'].items():
            ext['variants'].append({'name': name})
            vi = len(ext['variants']) - 1
            copies = {}
            for mi in range(base_count):
                mat = copy.deepcopy(doc['materials'][mi])
                mat['name'] = mat.get('name', 'm%d' % mi) + '_' + name
                pbr = mat.get('pbrMetallicRoughness', {})
                if 'baseColorTexture' in pbr:
                    data = recolor_image(image_bytes(doc, binary, pbr['baseColorTexture']['index']), rules)
                    binary, pbr['baseColorTexture']['index'] = append_image(doc, binary, data)
                doc['materials'].append(mat)
                copies[mi] = len(doc['materials']) - 1
            for mesh in doc['meshes']:
                for prim in mesh['primitives']:
                    maps = prim.setdefault('extensions', {}).setdefault('KHR_materials_variants', {'mappings': []})
                    maps['mappings'].append({'material': copies[prim.get('material', 0)], 'variants': [vi]})
    # repack: keep only referenced buffer views' bytes (the replaced images are dropped)
    out = ROOT / spec['out'] if not Path(spec['out']).is_absolute() else Path(spec['out'])
    if not str(spec['out']).startswith('/'):
        out = spec_path.parent / spec['out']
    out.parent.mkdir(parents=True, exist_ok=True)
    doc, binary = repack(doc, binary)
    write(out, doc, binary)
    print('WROTE', out, 'bone', spec['bone'])


def repack(doc, binary):
    used = set()
    for acc in doc['accessors']:
        if 'bufferView' in acc:
            used.add(acc['bufferView'])
    for img in doc.get('images', []):
        used.add(img['bufferView'])
    remap, out = {}, b''
    views = []
    for i, view in enumerate(doc['bufferViews']):
        if i not in used:
            continue
        start = view.get('byteOffset', 0)
        data = binary[start:start + view['byteLength']]
        out += b'\0' * ((-len(out)) % 4)
        nv = dict(view)
        nv['byteOffset'] = len(out)
        out += data
        remap[i] = len(views)
        views.append(nv)
    doc['bufferViews'] = views
    for acc in doc['accessors']:
        if 'bufferView' in acc:
            acc['bufferView'] = remap[acc['bufferView']]
    for img in doc.get('images', []):
        img['bufferView'] = remap[img['bufferView']]
    out += b'\0' * ((-len(out)) % 4)
    doc['buffers'] = [{'byteLength': len(out)}]
    return doc, out


if __name__ == '__main__':
    main()
