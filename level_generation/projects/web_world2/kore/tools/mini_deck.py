#!/usr/bin/env python3
"""The deck miniature (ENGINE_WORK.md W-3; lane P): one GLB per deck from the deck's own heights, seen at 0.135 to
1:16 under glass and in view rooms. No Blender: the mesh and the picture are made here and written as a GLB.

    python3 mini_deck.py --heights <heights.json> [--sketch <sketch.yml>] --name kr_mini_first --out <dir>
                         [--walk 23.5 156.5] [--walls 27.5 152.5] [--sun 90 40] [--picture 4096]

- Mesh: the walked square as a grid of two-cell quads (67 by 67 on a 180 deck), a skirt round its edge down to a
  base, blocks for the landmarks (`structures` of the sketch with `from: {glb}`, by the GLB's bounds; or `size` and
  `height`), one eight-triangle cone for every four trees (`decorations`/`scatter` whose name has `tree`), no
  collision. Under 15,000 triangles (checked).
- The land outside `--walls` (the four cells raised for the engine's stop) is flattened to the walls' foot.
- Picture: one square picture from straight above, made from the same heights: colours by height and slope (or
  `--palette`), water bodies of the sketch in their colour, the lamp's light (`--sun azimuth elevation`, degrees,
  azimuth 0 north, 90 east) with cast shadows. It is the model's only texture and the model is unlit
  (KHR_materials_unlit): every miniature lights itself and reads the same in any room.
- Frame: map units of the deck (1:1); a decoration row scales it (its height = the model's height x the scale).
  Origin at the middle of the walked square at its lowest point; the deck's north toward glTF -Z, so the model's
  front (glTF +Z) is the deck's south: place it facing the map's south and its north lies at the map's north.

Writes <out>/<name>.glb and <out>/<name>_top.png (the picture) and prints the triangle count, the extent and the
row height for each scale asked (--scales).
"""
import argparse
import json
import math
import os
import struct
import sys

import numpy as np
from PIL import Image

CELL = 512.0


def load_heights(path):
    d = json.load(open(path))
    unit = float(d.get('unit', 32))
    return np.array(d['nodes'], dtype=np.float64) * unit   # [row = y south, column = x east], node = cell corner


def sample(nodes, cx, cy):
    """Bilinear height at cell coordinates (cx east, cy south); arrays allowed."""
    n = nodes.shape[0] - 1
    cx = np.clip(cx, 0, n - 1e-6)
    cy = np.clip(cy, 0, n - 1e-6)
    x0, y0 = np.floor(cx).astype(int), np.floor(cy).astype(int)
    fx, fy = cx - x0, cy - y0
    h00, h10 = nodes[y0, x0], nodes[y0, x0 + 1]
    h01, h11 = nodes[y0 + 1, x0], nodes[y0 + 1, x0 + 1]
    return (h00 * (1 - fx) + h10 * fx) * (1 - fy) + (h01 * (1 - fx) + h11 * fx) * fy


def flatten_outside(nodes, walls):
    """Nodes outside the walls' square take the height of the nearest node on the walls' line (the walls' foot)."""
    if not walls:
        return nodes
    lo, hi = walls
    out = nodes.copy()
    n = nodes.shape[0]
    ys, xs = np.mgrid[0:n, 0:n]
    cx = np.clip(xs, math.ceil(lo), math.floor(hi))
    cy = np.clip(ys, math.ceil(lo), math.floor(hi))
    outside = (xs < lo) | (xs > hi) | (ys < lo) | (ys > hi)
    out[outside] = nodes[cy[outside], cx[outside]]
    return out


def point_in_poly(px, py, poly):
    inside = np.zeros(px.shape, dtype=bool)
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        cond = ((yi > py) != (yj > py)) & (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi)
        inside ^= cond
        j = i
    return inside


DEFAULT_PALETTE = {   # height band (fraction of the walked range) -> sRGB; slopes darken toward rock
    'low': (88, 96, 70), 'mid': (112, 120, 84), 'high': (140, 132, 110), 'rock': (92, 86, 80),
    'water': (70, 110, 130), 'lava': (255, 120, 30),
}


def picture(nodes, walk, size, sun, waters, palette, blocks, trees):
    lo, hi = walk
    t = (np.arange(size) + 0.5) / size
    cx = lo + t[None, :] * (hi - lo) * np.ones((size, 1))
    cy = lo + t[:, None] * (hi - lo) * np.ones((1, size))
    h = sample(nodes, cx, cy)
    texel = (hi - lo) * CELL / size
    gy, gx = np.gradient(h, texel)          # gy along south, gx along east
    slope = np.sqrt(gx ** 2 + gy ** 2)
    hmin, hmax = np.percentile(h, 2), np.percentile(h, 98)
    f = np.clip((h - hmin) / max(1.0, hmax - hmin), 0, 1)[..., None]
    low, mid, high = (np.array(palette[k], dtype=np.float64) for k in ('low', 'mid', 'high'))
    col = np.where(f < 0.5, low + (mid - low) * (f / 0.5), mid + (high - mid) * ((f - 0.5) / 0.5))
    rockw = np.clip((slope - 0.35) / 0.6, 0, 1)[..., None]
    col = col * (1 - rockw) + np.array(palette['rock'], dtype=np.float64) * rockw
    # The lamp: normals from the gradient, x east, y north (= -south), z up.
    az, el = math.radians(sun[0]), math.radians(sun[1])
    sx, sy, sz = math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)
    nx, ny, nz = -gx, gy, np.ones_like(h)
    norm = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    lambert = np.clip((nx * sx + ny * sy + nz * sz) / norm, 0, 1)
    # Cast shadows on a coarser grid: march toward the lamp.
    small = max(256, size // 4)
    hs = np.array(Image.fromarray(h.astype(np.float32)).resize((small, small), Image.BILINEAR))
    step = (hi - lo) * CELL / small
    lit = np.ones_like(hs, dtype=bool)
    dxp, dyp = sx / math.hypot(sx, sy), -sy / math.hypot(sx, sy)   # pixel steps: x east, y south
    rise = math.tan(el) * step
    yy, xx = np.mgrid[0:small, 0:small].astype(np.float64)
    for k in range(1, small // 2):
        px, py = xx + dxp * k, yy + dyp * k
        ok = (px >= 0) & (px < small - 1) & (py >= 0) & (py < small - 1)
        if not ok.any():
            break
        hv = np.where(ok, hs[np.clip(py.astype(int), 0, small - 1), np.clip(px.astype(int), 0, small - 1)], -1e9)
        lit &= ~(hv > hs + rise * k)
    shadow = np.array(Image.fromarray((lit * 255).astype(np.uint8)).resize((size, size), Image.BILINEAR)) / 255.0
    light = 0.42 + 0.58 * lambert * (0.35 + 0.65 * shadow)
    col = col * light[..., None]
    for body in waters:
        poly, level, kind = body
        if isinstance(poly, tuple) and poly and poly[0] == 'tris':
            # a water model of the sketch (lane O's rivers): its triangles in cells, drawn into a mask
            from PIL import ImageDraw
            mask = Image.new('L', (size, size), 0)
            dr = ImageDraw.Draw(mask)
            for tri in poly[1]:
                dr.polygon([((x - lo) / (hi - lo) * size, (y - lo) / (hi - lo) * size) for x, y in tri], fill=255)
            inside = (np.asarray(mask) > 127) & (h <= level + 16)
        else:
            inside = point_in_poly(cx, cy, poly) & (h <= level + 16)
        wc = np.array(palette['lava' if kind == 'lava' else 'water'], dtype=np.float64)
        col[inside] = wc * (1.0 if kind == 'lava' else 0.85 + 0.15 * light[inside][..., None])
    for (bx0, by0, bx1, by1) in blocks:
        u0, u1 = int((bx0 - lo) / (hi - lo) * size), int((bx1 - lo) / (hi - lo) * size)
        v0, v1 = int((by0 - lo) / (hi - lo) * size), int((by1 - lo) / (hi - lo) * size)
        col[max(0, v0):max(0, v1), max(0, u0):max(0, u1)] = (196, 190, 176)
    for (tx, ty) in trees:
        u, v = int((tx - lo) / (hi - lo) * size), int((ty - lo) / (hi - lo) * size)
        r = max(2, int(1.2 * CELL / texel))
        col[max(0, v - r):v + r, max(0, u - r):u + r] = col[max(0, v - r):v + r, max(0, u - r):u + r] * 0.55 + \
            np.array((40, 80, 30)) * 0.45
    return np.clip(col, 0, 255).astype(np.uint8)


EXCLUDE = []
# Structures whose GLB bounds overstate them (roots spread down a hill): (bole width in cells, height).
TRUNKS = {'thing:lm_first_tree': (4.0, 4240.0)}


def glb_bounds(path):
    data = open(path, 'rb').read()
    n = struct.unpack('<I', data[12:16])[0]
    doc = json.loads(data[20:20 + n])
    lo, hi = [1e18] * 3, [-1e18] * 3
    for m in doc['meshes']:
        for prim in m['primitives']:
            acc = doc['accessors'][prim['attributes']['POSITION']]
            for i in range(3):
                lo[i] = min(lo[i], acc['min'][i])
                hi[i] = max(hi[i], acc['max'][i])
    return (lo[0], -hi[2], lo[1]), (hi[0], -lo[2], hi[1])   # map x, y north, z


def water_model(path, side):
    """The triangles (in cells, x east, y south) and level of a water model in the map's own axes (`up: z`)."""
    import struct
    data = open(path, 'rb').read()
    n = struct.unpack('<I', data[12:16])[0]
    doc = json.loads(data[20:20 + n])
    binary = data[28 + n:]
    tris, zs = [], []
    for node in doc.get('nodes', []):
        if 'mesh' not in node:
            continue
        off = node.get('translation', [0, 0, 0])
        for prim in doc['meshes'][node['mesh']]['primitives']:
            acc = doc['accessors'][prim['attributes']['POSITION']]
            view = doc['bufferViews'][acc['bufferView']]
            start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
            pos = np.frombuffer(binary[start:start + acc['count'] * 12], np.float32).reshape(-1, 3) + np.array(off)
            if 'indices' in prim:
                ia = doc['accessors'][prim['indices']]
                iv = doc['bufferViews'][ia['bufferView']]
                dt = {5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[ia['componentType']]
                s0 = iv.get('byteOffset', 0) + ia.get('byteOffset', 0)
                idx = np.frombuffer(binary[s0:s0 + ia['count'] * np.dtype(dt).itemsize], dt).reshape(-1, 3)
            else:
                idx = np.arange(len(pos)).reshape(-1, 3)
            for a, b, c in idx:
                tri = pos[[a, b, c]]
                tris.append([(float(q[0]) / CELL + side / 2, side / 2 - float(q[1]) / CELL) for q in tri])
                zs.extend(tri[:, 2].tolist())
    return tris, (float(np.median(zs)) if zs else 0.0)


def read_sketch(path, project, side=None):
    """Water bodies (polygon, level, kind), landmark blocks (cell box + height) and tree points from a sketch. A
    model structure in the map's own axes (`up: z`, no `at`) whose textures name a liquid is water too (lane O's
    rivers), given as ('tris', triangles in cells)."""
    if not path:
        return [], [], []
    import yaml
    s = yaml.safe_load(open(path))
    lava = 'lav' in str((s.get('tile_sets') or {}).get('water', ''))
    waters = [(b['polygon'], float(b.get('level', 0)), 'lava' if lava else 'water')
              for b in (s.get('water') or {}).get('bodies', []) if b.get('polygon')]
    blocks, trees = [], []
    for st in s.get('structures') or []:
        at = st.get('at')
        glb = (st.get('from') or {}).get('glb')
        liquid = any(isinstance(v, dict) and v.get('liquid') for v in (st.get('textures') or {}).values())
        if liquid and glb and not at and side and (st.get('from') or {}).get('up') == 'z':
            p = glb if os.path.isabs(glb) else os.path.join(project, glb)
            if os.path.exists(p):
                tris, level = water_model(p, side)
                kinds = {str(v.get('liquid')) for v in st['textures'].values() if isinstance(v, dict)}
                waters.append((('tris', tris), level, 'lava' if any('lav' in k for k in kinds) else 'water'))
            continue
        if at and any(str(st.get('id', '')).startswith(x) for x in EXCLUDE):
            continue
        if at and glb:
            p = glb if os.path.isabs(glb) else os.path.join(project, glb)
            if os.path.exists(p):
                lo, hi = glb_bounds(p)
                w, d, hgt = (hi[0] - lo[0]) / CELL, (hi[1] - lo[1]) / CELL, hi[2] - lo[2] + float(st.get('raise', 0))
                if st.get('ethereal'):
                    # a canopy in the air (the First Tree's crown): a flattened double cone over its footprint
                    lift = float(st.get('raise', 0))
                    blocks.append((at[0] - w / 2, at[1] - d / 2, at[0] + w / 2, at[1] + d / 2, lift, lift + hi[2] - lo[2],
                                   'dome'))
                    continue
                if st.get('id') in TRUNKS:     # a trunk whose roots spread wide: its bole only
                    w = d = TRUNKS[st['id']][0]
                    hgt = TRUNKS[st['id']][1]
                blocks.append((at[0] - w / 2, at[1] - d / 2, at[0] + w / 2, at[1] + d / 2, max(256.0, hgt)))
        elif at and st.get('size') and st.get('kind') in ('building', 'tower'):
            w, d = st['size']
            blocks.append((at[0] - w / 2, at[1] - d / 2, at[0] + w / 2, at[1] + d / 2, float(st.get('height', 1024))))
        if st.get('kind') == 'decoration' and 'tree' in str(st.get('decoration', st.get('name', ''))) and at:
            trees.append(tuple(at))
    for sc in s.get('scatter') or []:
        kinds = ' '.join((sc.get('kinds') or {}).keys())
        if 'tree' in kinds and sc.get('polygon'):
            poly = sc['polygon']
            xs, ys = [p[0] for p in poly], [p[1] for p in poly]
            rng = np.random.default_rng(abs(hash(sc.get('id', ''))) % (2 ** 32))
            for _ in range(int(sc.get('count', 0))):
                trees.append((rng.uniform(min(xs), max(xs)), rng.uniform(min(ys), max(ys))))
    return waters, blocks, trees


def build_mesh(nodes, walk, blocks, trees, centre, base_z):
    lo, hi = walk
    k = int(round((hi - lo) / 2))
    cells = np.linspace(lo, hi, k + 1)
    verts, uvs, tris = [], [], []

    def V(cx, cy, z):
        verts.append(((cx - centre[0]) * CELL, z - base_z, (cy - centre[1]) * CELL))   # glTF: x east, y up, z south
        uvs.append(((cx - lo) / (hi - lo), (cy - lo) / (hi - lo)))
        return len(verts) - 1

    grid = [[V(x, y, float(sample(nodes, x, y))) for x in cells] for y in cells]
    for j in range(k):
        for i in range(k):
            a, b, c, d = grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]
            tris += [(a, d, c), (a, c, b)]          # counter-clockwise seen from above (+y up, +z south)
    floor = min(v[1] for v in verts) - 96.0
    edge = [grid[0][i] for i in range(k + 1)] + [grid[j][k] for j in range(1, k + 1)] + \
        [grid[k][i] for i in range(k - 1, -1, -1)] + [grid[j][0] for j in range(k - 1, 0, -1)]
    for n in range(len(edge)):
        a, b = edge[n], edge[(n + 1) % len(edge)]
        pa, pb = verts[a], verts[b]
        a2 = len(verts)
        verts.append((pa[0], floor, pa[2]))
        uvs.append(uvs[a])
        verts.append((pb[0], floor, pb[2]))
        uvs.append(uvs[b])
        tris += [(a, a2, a2 + 1), (a, a2 + 1, b)]
    for b in blocks:
        if len(b) == 7:     # a dome: an eight-sided double cone from z0 to z1 over the land, widest a third up
            x0, y0, x1, y1, d0, d1, _ = b
            cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
            g = float(sample(nodes, cx, cy))
            ring = [V(cx + rx * math.cos(a), cy + ry * math.sin(a), g + d0 + (d1 - d0) * 0.35)
                    for a in (2 * math.pi * i / 8 for i in range(8))]
            top, bot = V(cx, cy, g + d1), V(cx, cy, g + d0)
            for n in range(8):
                tris.append((top, ring[n], ring[(n + 1) % 8]))
                tris.append((bot, ring[(n + 1) % 8], ring[n]))
            continue
        x0, y0, x1, y1, hgt = b
        g = float(sample(nodes, (x0 + x1) / 2, (y0 + y1) / 2))
        z0, z1 = g - 64.0, g + hgt
        corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        bot = [V(x, y, z0) for x, y in corners]
        top = [V(x, y, z1) for x, y in corners]
        tris += [(top[0], top[3], top[2]), (top[0], top[2], top[1])]
        for n in range(4):
            m = (n + 1) % 4
            tris += [(bot[n], top[n], top[m]), (bot[n], top[m], bot[m])]
    # One cone of eight triangles for every four trees (grouped on a 2-cell grid).
    groups = {}
    for (tx, ty) in trees:
        groups.setdefault((int(tx // 2), int(ty // 2)), []).append((tx, ty))
    for pts in groups.values():
        for q in range(0, len(pts), 4):
            sub = pts[q:q + 4]
            tx, ty = sum(p[0] for p in sub) / len(sub), sum(p[1] for p in sub) / len(sub)
            g = float(sample(nodes, tx, ty))
            r = 1.1 * (1 + 0.2 * (len(sub) - 1))
            apex = V(tx, ty, g + 900.0)
            ring = [V(tx + r * math.cos(a), ty + r * math.sin(a), g + 120.0) for a in
                    (2 * math.pi * i / 8 for i in range(8))]
            for n in range(8):
                tris.append((apex, ring[n], ring[(n + 1) % 8]))
    return np.array(verts, dtype=np.float32), np.array(uvs, dtype=np.float32), np.array(tris, dtype=np.uint32)


def fix_winding(verts, tris):
    """Turn every triangle to face away from the model's middle line (up for the land, out for skirts, blocks and
    cones), so nothing is inverted (check_winding.py)."""
    out = tris.copy()
    p = verts[tris]
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    flip = n[:, 1] < -1e-6                       # anything facing down is turned up (land, block and cone tops)
    side = np.abs(n[:, 1]) <= 1e-6
    c = p.mean(axis=1)
    flip |= side & ((n[:, 0] * c[:, 0] + n[:, 2] * c[:, 2]) < 0)   # skirts face outward
    out[flip] = out[flip][:, [0, 2, 1]]
    return out


def write_glb(path, verts, uvs, tris, png_bytes, name):
    def pad(b, fill=b'\x00'):
        return b + fill * ((4 - len(b) % 4) % 4)

    pos = pad(verts.tobytes())
    uv = pad(uvs.tobytes())
    idx = pad(tris.astype(np.uint32).tobytes())
    img = pad(png_bytes)
    binary = pos + uv + idx + img
    offs = [0, len(pos), len(pos) + len(uv), len(pos) + len(uv) + len(idx)]
    doc = {
        'asset': {'version': '2.0', 'generator': 'kore/tools/mini_deck.py'},
        'extensionsUsed': ['KHR_materials_unlit'],
        'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'name': name, 'mesh': 0}],
        'meshes': [{'name': name, 'primitives': [{'attributes': {'POSITION': 0, 'TEXCOORD_0': 1}, 'indices': 2,
                                                  'material': 0}]}],
        'materials': [{'name': name, 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0.0,
                                                               'roughnessFactor': 1.0},
                       'extensions': {'KHR_materials_unlit': {}}}],
        'textures': [{'source': 0, 'sampler': 0}],
        'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}],
        'images': [{'bufferView': 3, 'mimeType': 'image/png'}],
        'buffers': [{'byteLength': len(binary)}],
        'bufferViews': [{'buffer': 0, 'byteOffset': offs[0], 'byteLength': verts.nbytes, 'target': 34962},
                        {'buffer': 0, 'byteOffset': offs[1], 'byteLength': uvs.nbytes, 'target': 34962},
                        {'buffer': 0, 'byteOffset': offs[2], 'byteLength': tris.nbytes, 'target': 34963},
                        {'buffer': 0, 'byteOffset': offs[3], 'byteLength': len(png_bytes)}],
        'accessors': [
            {'bufferView': 0, 'componentType': 5126, 'count': len(verts), 'type': 'VEC3',
             'min': verts.min(axis=0).tolist(), 'max': verts.max(axis=0).tolist()},
            {'bufferView': 1, 'componentType': 5126, 'count': len(uvs), 'type': 'VEC2'},
            {'bufferView': 2, 'componentType': 5125, 'count': int(tris.size), 'type': 'SCALAR'}],
    }
    js = pad(json.dumps(doc, separators=(',', ':')).encode(), b' ')
    total = 12 + 8 + len(js) + 8 + len(binary)
    with open(path + '.tmp', 'wb') as fh:
        fh.write(struct.pack('<III', 0x46546C67, 2, total))
        fh.write(struct.pack('<II', len(js), 0x4E4F534A))
        fh.write(js)
        fh.write(struct.pack('<II', len(binary), 0x004E4942))
        fh.write(binary)
    os.replace(path + '.tmp', path)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--heights', required=True)
    ap.add_argument('--sketch')
    ap.add_argument('--name', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--walk', nargs=2, type=float, help='walked square in cells (default by map side)')
    ap.add_argument('--walls', nargs=2, type=float, help='the walls\' face lines in cells; outside is flattened')
    ap.add_argument('--sun', nargs=2, type=float, default=(90.0, 40.0), help='azimuth (0 north, 90 east), elevation')
    ap.add_argument('--picture', type=int, default=4096)
    ap.add_argument('--scales', nargs='*', type=float, default=[])
    ap.add_argument('--palette', help='JSON file of sRGB colours: low, mid, high, rock, water, lava')
    ap.add_argument('--exclude', nargs='*', default=[], help='structure id prefixes left out (D06\'s copy without the '
                    'First Tree: thing:lm_first_tree)')
    args = ap.parse_args()
    EXCLUDE.extend(args.exclude)

    nodes = load_heights(args.heights)
    side = nodes.shape[0]
    walk = tuple(args.walk) if args.walk else (23.5, side - 23.5)
    nodes = flatten_outside(nodes, args.walls)
    palette = dict(DEFAULT_PALETTE)
    if args.palette:
        palette.update({k: tuple(v) for k, v in json.load(open(args.palette)).items()})
    project = os.path.dirname(os.path.abspath(args.sketch)) if args.sketch else '.'
    map_side = json.load(open(args.heights)).get('side', side - 1)
    waters, blocks, trees = read_sketch(args.sketch, project, map_side)
    centre = ((walk[0] + walk[1]) / 2, (walk[0] + walk[1]) / 2)
    lo, hi = walk
    t = np.linspace(lo, hi, 64)
    base_z = float(sample(nodes, *np.meshgrid(t, t)).min())
    verts, uvs, tris = build_mesh(nodes, walk, [b for b in blocks], trees, centre, base_z)
    tris = fix_winding(verts, tris)
    if len(tris) > 15000:
        sys.exit(f'{len(tris)} triangles: over the 15,000 budget')
    pic = picture(nodes, walk, args.picture, args.sun, waters, palette, [b[:4] for b in blocks if len(b) == 5], trees)
    os.makedirs(args.out, exist_ok=True)
    top = os.path.join(args.out, args.name + '_top.png')
    Image.fromarray(pic).save(top, optimize=True)
    png = open(top, 'rb').read()
    glb = os.path.join(args.out, args.name + '.glb')
    write_glb(glb, verts, uvs, tris, png, args.name)
    ext = verts.max(axis=0) - verts.min(axis=0)
    print(f'MINI {glb}: triangles {len(tris)}, extent x {ext[0]:.0f} y(up) {ext[1]:.0f} z {ext[2]:.0f}, '
          f'blocks {len(blocks)}, trees {len(trees)}, waters {len(waters)}, picture {args.picture} '
          f'({(hi - lo) * CELL / args.picture:.1f} units a texel)')
    for s in args.scales:
        print(f'  scale {s:g}: {ext[0] * s:.0f} across, row height {ext[1] * s:.1f}')


if __name__ == '__main__':
    main()
