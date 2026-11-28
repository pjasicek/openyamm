#!/usr/bin/env python3
"""Lane MR copy of hh_kreegan_lords_claude/scripts/fit_parts.py (env FIT_PARTS_DIR / FIT_PLACE_DIR / FIT_OUT_DIR).
Mount the kit's finished add-ons (export/<part>.glb: metres, origin bottom centre, front +Z, LOD0-3) on a Kreegan
body as rigid attachments: every LOD's positions and normals go into the carrier bone's rest frame, so the engine's
`attachments: [{model, node}]` (or evt.AttachActorItem) shows them in place. Right-side pieces are the left fit
mirrored across the body's centre plane (winding flipped). Per-tier skins are material variants with colour factors
on the one painted texture set (no per-tier baked colour).

    fit_parts.py <spec.json> [<name>...]     spec: scripts/fit_<creature>.json

Spec: {"body": <glb>, "out_dir": "export", "items": [{"name", "part", "node", "center": [x,y,z] rest-world metres
(the part's bounding-box centre lands here), "size": metres of the part's longest side (or "scale"),
"rotate": [rx, ry, rz] degrees (applied x, y, z about the part's own centre in the order given, body frame: +X the
body's left, +Y up, +Z forward), "mirror": <name of the left item to mirror onto this node>, "variants": {name:
{"tint": [r,g,b], "emissive": [r,g,b]}}}]}
"""
import copy
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
PROJECT = HERE.parents[1]
REPO = HERE.parents[4]
# lane MR copy: parts from PARTS_DIR, placement from PLACE_DIR (the unreduced sources), output to OUT_DIR
import os  # noqa: E402
PARTS_DIR = Path(os.environ.get('FIT_PARTS_DIR', PROJECT / 'export'))
PLACE_DIR = Path(os.environ.get('FIT_PLACE_DIR', PROJECT / 'work/before/export'))
OUT_DIR = Path(os.environ.get('FIT_OUT_DIR', PROJECT / 'export'))
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
import glb_pose  # noqa: E402
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared'))
import drop_clips  # noqa: E402


def rot(axis, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    if axis == 0:
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == 1:
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def body_rest(path):
    g = glb_pose.Glb(path)
    m = glb_pose.Model(g)
    world = m.world({})
    names = {n.get('name'): i for i, n in enumerate(g.json['nodes'])}
    return world, names


def part_points(g):
    pts = []
    for mesh in g.json['meshes']:
        for prim in mesh['primitives']:
            pts.append(g.accessor(prim['attributes']['POSITION']))
    pts = np.concatenate(pts)
    return pts


def place(item, part_glb):
    """3x3 linear map and translation taking part coordinates to rest-world body coordinates."""
    pts = part_points(part_glb)
    lo, hi = pts.min(0), pts.max(0)
    centre = (lo + hi) / 2
    scale = item.get('scale') or item['size'] / float((hi - lo).max())
    linear = np.eye(3) * scale
    if item.get('part_frame'):
        # Part directions that count as its up and front (then mapped by `axes`).
        pu = np.asarray(item['part_frame']['up'], float); pu /= np.linalg.norm(pu)
        pf = np.asarray(item['part_frame']['front'], float); pf -= pu * (pf @ pu); pf /= np.linalg.norm(pf)
        linear = np.vstack([np.cross(pu, pf), pu, pf]) @ linear
    if item.get('pca_up'):
        # Turn the part so its longest principal axis is +Y (sign kept toward +Y), keeping +Z as near as possible.
        w, v = np.linalg.eigh(np.cov((pts - pts.mean(0)).T))
        long_axis = v[:, -1] * np.sign(v[1, -1] or 1.0)
        z = np.array([0.0, 0.0, 1.0]) - long_axis * long_axis[2]
        z /= np.linalg.norm(z)
        x = np.cross(long_axis, z)
        linear = np.vstack([x, long_axis, z]) @ linear
    for axis, deg in zip((0, 1, 2), item.get('rotate', [0, 0, 0])):
        linear = rot(axis, deg) @ linear
    axes = item.get('axes')
    if axes:
        up = np.asarray(axes['up'], float)
        up /= np.linalg.norm(up)
        if 'side' in axes:
            front = np.cross(np.asarray(axes['side'], float), up)
        else:
            front = np.asarray(axes['front'], float)
        front = front - up * (front @ up)
        front /= np.linalg.norm(front)
        side = np.cross(up, front)
        linear = np.column_stack([side, up, front]) @ linear
    if 'grip_top' in item:
        top = pts[pts[:, 1] > hi[1] - item['grip_top'] * (hi[1] - lo[1])]
        centre = top.mean(0)
    if 'grip' in item:
        # The haft's axis at `grip` of the part's height above its butt (bottom 15 % of the points give the axis).
        low = pts[pts[:, 1] < lo[1] + 0.15 * (hi[1] - lo[1])]
        centre = np.array([low[:, 0].mean(), lo[1] + item['grip'] * (hi[1] - lo[1]), low[:, 2].mean()])
    translation = np.asarray(item['center'], float) - linear @ centre
    return linear, translation


def write_item(spec, item, world, names, items_by_name):
    mirror_of = item.get('mirror')
    source = items_by_name[mirror_of] if mirror_of else item
    part_path = PARTS_DIR / f"{source['part']}.glb"
    g = glb_pose.Glb(part_path)
    # Placement from the unreduced source part (its bounding box and haft axis), so the reduced geometry lands
    # exactly where the installed fit put it.
    linear, translation = place(source, glb_pose.Glb(PLACE_DIR / f"{source['part']}.glb"))
    if mirror_of:
        flip = np.diag([-1.0, 1.0, 1.0])
        linear, translation = flip @ linear, flip @ translation
    bone = world[names[item['node']]]
    inv = np.eye(4) if source.get('local') else np.linalg.inv(bone)
    full = inv[:3, :3] @ linear
    shift = inv[:3, :3] @ translation + inv[:3, 3]
    normal_matrix = np.linalg.inv(full).T
    det = np.linalg.det(full)
    done = {}
    for mesh in g.json['meshes']:
        for prim in mesh['primitives']:
            attrs = prim['attributes']
            key = attrs['POSITION']
            if key not in done:
                done[key] = g.append_accessor(g.accessor(key) @ full.T + shift, 'VEC3')
            attrs['POSITION'] = done[key]
            if 'NORMAL' in attrs:
                nkey = ('n', attrs['NORMAL'])
                if nkey not in done:
                    n = g.accessor(attrs['NORMAL']) @ normal_matrix.T
                    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
                    done[nkey] = g.append_accessor(n, 'VEC3')
                attrs['NORMAL'] = done[nkey]
            if 'TANGENT' in attrs:
                del attrs['TANGENT']
            if det < 0 and 'indices' in prim:
                ikey = ('i', prim['indices'])
                if ikey not in done:
                    acc = g.json['accessors'][prim['indices']]
                    idx = g.accessor(prim['indices']).astype(np.uint32).reshape(-1, 3)[:, [0, 2, 1]]
                    g.bin += b'\0' * (-len(g.bin) % 4)
                    g.json['bufferViews'].append({'buffer': 0, 'byteOffset': len(g.bin), 'byteLength': idx.nbytes,
                                                  'target': 34963})
                    g.bin += idx.astype(np.uint32).tobytes()
                    g.json['accessors'].append({'bufferView': len(g.json['bufferViews']) - 1, 'componentType': 5125,
                                                'count': int(idx.size), 'type': 'SCALAR'})
                    g.json['buffers'][0]['byteLength'] = len(g.bin)
                    done[ikey] = len(g.json['accessors']) - 1
                prim['indices'] = done[ikey]
    for node in g.json['nodes']:
        for key in ('translation', 'rotation', 'scale', 'matrix'):
            node.pop(key, None)
    g.json['nodes'][0]['name'] = item['node']
    variants = source.get('variants') or {}
    if variants:
        doc = g.json
        names_v = list(variants)
        doc.setdefault('extensions', {})['KHR_materials_variants'] = {'variants': [{'name': v} for v in names_v]}
        used = doc.setdefault('extensionsUsed', [])
        if 'KHR_materials_variants' not in used:
            used.append('KHR_materials_variants')
        clones = {}
        for mesh in doc['meshes']:
            for prim in mesh['primitives']:
                base = prim.get('material')
                if base is None:
                    continue
                maps = []
                for vi, vname in enumerate(names_v):
                    cfg = variants[vname]
                    if (base, vname) not in clones:
                        mat = copy.deepcopy(doc['materials'][base])
                        mat['name'] = f"{mat.get('name', 'm')}_{vname}"
                        pbr = mat.setdefault('pbrMetallicRoughness', {})
                        if cfg.get('tint'):
                            factor = pbr.get('baseColorFactor', [1, 1, 1, 1])
                            pbr['baseColorFactor'] = [factor[i] * cfg['tint'][i] for i in range(3)] + [factor[3]]
                        if cfg.get('emissive') and 'emissiveTexture' in mat:
                            mat['emissiveFactor'] = cfg['emissive']
                        doc['materials'].append(mat)
                        clones[(base, vname)] = len(doc['materials']) - 1
                    maps.append({'material': clones[(base, vname)], 'variants': [vi]})
                prim.setdefault('extensions', {})['KHR_materials_variants'] = {'mappings': maps}
    out = OUT_DIR / f"{item['name']}.glb"
    tmp = out.with_suffix('.tmp.glb')
    g.write(tmp)
    compact(tmp, out)
    tmp.unlink()
    print('FIT', item['name'], 'node', item['node'], 'det', round(float(det), 4))


def compact(src, dst):
    """Drop the accessors and buffer views nothing references (the replaced originals)."""
    g = glb_pose.Glb(src)
    doc = g.json
    refs = drop_clips.accessor_refs(doc)
    used = sorted({container[key] for container, key in refs})
    remap = {old: new for new, old in enumerate(used)}
    accessors = [doc['accessors'][i] for i in used]
    for container, key in refs:
        container[key] = remap[container[key]]
    doc['accessors'] = accessors
    views_used = sorted({a['bufferView'] for a in accessors if 'bufferView' in a}
                        | {im['bufferView'] for im in doc.get('images', []) if 'bufferView' in im})
    out = bytearray()
    vremap = {}
    for new, old in enumerate(views_used):
        view = doc['bufferViews'][old]
        start = view.get('byteOffset', 0)
        out += b'\0' * (-len(out) % 4)
        data = g.bin[start:start + view['byteLength']]
        view = dict(view)
        view['byteOffset'] = len(out)
        out += data
        vremap[old] = new
        doc['bufferViews'][old] = view
    doc['bufferViews'] = [doc['bufferViews'][i] for i in views_used]
    for a in doc['accessors']:
        if 'bufferView' in a:
            a['bufferView'] = vremap[a['bufferView']]
    for im in doc.get('images', []):
        if 'bufferView' in im:
            im['bufferView'] = vremap[im['bufferView']]
    g.bin = out
    doc['buffers'][0]['byteLength'] = len(out)
    g.write(dst)


def main():
    spec = json.loads(Path(sys.argv[1]).read_text())
    only = set(sys.argv[2:])
    world, names = body_rest(PROJECT / 'work/before/assets_source/hh_pitlord.glb')
    items = {i['name']: i for i in spec['items']}
    for item in spec['items']:
        if only and item['name'] not in only:
            continue
        write_item(spec, item, world, names, items)


if __name__ == '__main__':
    main()
