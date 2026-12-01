#!/usr/bin/env python3
"""A rigid cloth cape for a body bone (remake_c: Skeleton A's purple cape, the Mad Dwarf's green cloak).

    make_cape.py <cape_spec.json>

No installed cape fits a worn cape (the MM6 cape items lie folded, Hesper's mantles are spiked demon gear), so the cape
is built here: a sheet hung from an elliptic ring round the back of the neck and shoulders, widening and swinging
back towards the hem, with pleats that deepen downwards; two layers 6 mm apart joined at the edges (a closed shell),
four LODs, and a painted cloth texture per skin (weave noise, pleat shading, a darker hem band and lining).

Spec (model space of the body in its bind pose; front +z, up +y):
  {"body": glb, "bone": "<carrier>", "out": "export/<name>.glb", "node_name": "Cape",
   "top_y": 1.32, "centre": [cx, cz], "top": [a, b],          # ring half-width (x) and depth (z) at the top
   "length": 0.55, "flare": [da, db], "back_swing": 0.05,        # extra half-width/depth at the hem; hem moved back
   "wrap_deg": [top, hem],                                       # half-angle of the cape round the body (0 = back)
   "pleats": 7, "pleat_amp": 0.018,                              # pleat count over the width, depth at the hem
   "collar_drop": 0.03,                                          # the front corners sit this much lower
   "skins": {"<skin>": {"cloth": "#rrggbb", "hem": "#rrggbb"}}, "default_skin": "<skin>"}
The first skin is the default material; every skin is also a KHR_materials_variants variant (an attachment follows
the body's skin name).
"""
import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
import scene_lib as sl                      # noqa: E402
from xeen_tiers import write                # noqa: E402

ROOT = HERE.parents[3]
THICK = 0.006


class Cape:
    def __init__(self, spec):
        self.s = spec

    def frame(self, v):
        """Ring parameters at height fraction v (0 top, 1 hem): y, centre z, half-width, depth, wrap half-angle."""
        s = self.s
        y = s['top_y'] - v * s['length']
        a = s['top'][0] + s['flare'][0] * v ** 0.8
        b = s['top'][1] + s['flare'][1] * v ** 0.9
        cz = s['centre'][1] - s.get('back_swing', 0.0) * v ** 1.5
        wt, wh = np.radians(s['wrap_deg'])
        return y, cz, a, b, wt + (wh - wt) * v

    def surface(self, u, v, offset=0.0):
        """Points of the outer sheet (offset > 0 moves inwards) for grid u in [-1, 1] (side to side), v in [0, 1]."""
        s = self.s
        y, cz, a, b, wrap = self.frame(v)
        th = u * wrap
        pleat = s.get('pleat_amp', 0.0) * (0.15 + 0.85 * v) * np.cos(u * np.pi * s.get('pleats', 6))
        ra = a + pleat - offset
        rb = b + pleat - offset
        x = s['centre'][0] + ra * np.sin(th)
        z = cz - rb * np.cos(th)
        # the front corners hang lower at the collar: the ring dips towards its ends
        y = y - s.get('collar_drop', 0.0) * (np.abs(u) ** 2) * (1 - v)
        return np.stack([x, y, z], -1)

    def penetration(self, pts):
        """Body points outside the cape's inner sheet within its height and wrap: (count, worst depth in m)."""
        s = self.s
        v = (s['top_y'] - pts[:, 1]) / s['length']
        inside_h = (v > 0.08) & (v < 1.0)
        p, vv = pts[inside_h], v[inside_h]
        if not len(p):
            return 0, 0.0
        y, cz, a, b, wrap = self.frame(vv)
        dx = p[:, 0] - s['centre'][0]
        dz = cz - p[:, 2]
        th = np.arctan2(dx, dz)
        within = (np.abs(th) < wrap * 0.92) & (dz > 0)
        inner_a = a - s.get('pleat_amp', 0.0) - THICK
        inner_b = b - s.get('pleat_amp', 0.0) - THICK
        rho = np.sqrt((dx / inner_a) ** 2 + (dz / inner_b) ** 2)
        hit = within & (rho > 1.0)
        if not hit.any():
            return 0, 0.0
        depth = (rho[hit] - 1.0) * np.minimum(inner_a[hit], inner_b[hit])
        return int(hit.sum()), float(depth.max())


def grid_mesh(cape, nu, nv):
    """Closed shell: outer sheet, inner sheet (reversed), edge strips. Returns positions, normals, uvs, indices."""
    u = np.linspace(-1, 1, nu)
    v = np.linspace(0, 1, nv)
    U, V = np.meshgrid(u, v)                                  # nv x nu
    outer = cape.surface(U, V)
    inner = cape.surface(U, V, THICK)
    uv = np.stack([(U + 1) / 2, V], -1)

    def normals(P, sign):
        du = np.gradient(P, axis=1)
        dv = np.gradient(P, axis=0)
        n = np.cross(dv, du) * sign
        return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)

    n_out = normals(outer, 1.0)
    # the outer normal must point away from the ring centre (out of the cape): flip the sign if not
    centre = np.array([cape.s['centre'][0], 0, 0])
    probe = outer[nv // 2, nu // 2] - inner[nv // 2, nu // 2]
    if np.dot(n_out[nv // 2, nu // 2], probe) < 0:
        n_out = -n_out
    n_in = -n_out
    pos, nor, uvs, idx = [], [], [], []

    def add_grid(P, N, UV, flip):
        base = sum(len(p) for p in pos)
        pos.append(P.reshape(-1, 3)); nor.append(N.reshape(-1, 3)); uvs.append(UV.reshape(-1, 2))
        rows, cols = P.shape[:2]
        for r in range(rows - 1):
            for c in range(cols - 1):
                a, b, cc, d = base + r * cols + c, base + r * cols + c + 1, base + (r + 1) * cols + c, base + (r + 1) * cols + c + 1
                tri = [(a, cc, b), (b, cc, d)]
                for t in tri:
                    idx.append(t[::-1] if flip else t)

    add_grid(outer, n_out, uv, False)
    add_grid(inner, n_in, uv * [1, 1] + [0, 0], True)
    # edges: left, right (u = -1, 1), bottom (v = 1), top (v = 0): strips joining outer and inner
    for sel, axis_n in (((slice(None), 0), None), ((slice(None), -1), None), ((-1, slice(None)), None),
                        ((0, slice(None)), None)):
        o = outer[sel]; i = inner[sel]
        P = np.stack([o, i], 1)                               # k x 2 x 3
        mid = (o + i) / 2
        along = np.gradient(mid, axis=0)
        across = i - o
        n = np.cross(along, across)
        n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
        N = np.stack([n, n], 1)
        UVe = np.stack([uv[sel], uv[sel]], 1)
        # orient the strip so its normal points away from the sheet's interior (from the cape's middle)
        centre_pt = outer[nv // 2, nu // 2]
        flip = np.dot(n.mean(0), mid.mean(0) - centre_pt) < 0
        if flip:
            N = -N
        add_grid(P, N, UVe, not flip)
    P = np.concatenate(pos); N = np.concatenate(nor); UVa = np.concatenate(uvs)
    I = np.array(idx, np.uint32)
    # make each triangle's winding agree with its vertex normals
    tri = P[I]
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    wrong = np.einsum('ij,ij->i', fn, N[I].mean(1)) < 0
    I[wrong] = I[wrong][:, ::-1]
    return P, N, UVa, I


def cloth_texture(colour, hem, pleats, size=(1024, 512), seed=7):
    """sRGB PNG bytes: cloth colour with weave noise, pleat shading across u, a hem band at v near 1."""
    w, h = size
    rng = np.random.default_rng(seed)
    c = np.array([int(colour[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
    hc = np.array([int(hem[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
    u = (np.arange(w) + 0.5) / w
    v = (np.arange(h) + 0.5) / h
    U, V = np.meshgrid(u, v)
    pleat = np.cos((U * 2 - 1) * np.pi * pleats)              # +1 ridge, -1 valley (as the geometry)
    shade = 1.0 + 0.10 * pleat * (0.2 + 0.8 * V)
    streak = Image.fromarray((rng.random((h // 8, w)) * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)
    streak = np.asarray(streak.filter(ImageFilter.GaussianBlur(2)), float) / 255
    weave = rng.random((h, w))
    weave = np.asarray(Image.fromarray((weave * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)),
                       float) / 255
    tone = shade * (0.92 + 0.10 * streak + 0.06 * (weave - 0.5))
    band = np.clip((V - 0.93) / 0.012, 0, 1) * (V < 0.985)
    top = np.clip((0.025 - V) / 0.01, 0, 1)
    edge = np.clip(np.maximum(band, top), 0, 1)
    edge_u = np.clip((0.012 - np.minimum(U, 1 - U)) / 0.006, 0, 1)
    edge = np.maximum(edge, edge_u)
    col = c[None, None] * tone[..., None]
    col = col * (1 - edge[..., None]) + hc[None, None] * (0.95 + 0.1 * weave[..., None]) * edge[..., None]
    img = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8))
    buf = io.BytesIO()
    img.save(buf, 'PNG')
    return buf.getvalue()


class GlbBuilder:
    def __init__(self):
        self.doc = {'asset': {'version': '2.0', 'generator': 'remake_c make_cape.py'}, 'buffers': [],
                    'bufferViews': [], 'accessors': [], 'meshes': [], 'materials': [], 'textures': [],
                    'images': [], 'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071,
                                                'wrapT': 33071}], 'nodes': [], 'scenes': [], 'scene': 0}
        self.bin = b''

    def view(self, data, target=None):
        self.bin += b'\0' * ((-len(self.bin)) % 4)
        v = {'buffer': 0, 'byteOffset': len(self.bin), 'byteLength': len(data)}
        if target:
            v['target'] = target
        self.bin += data
        self.doc['bufferViews'].append(v)
        return len(self.doc['bufferViews']) - 1

    def accessor(self, arr, kind):
        arr = np.ascontiguousarray(arr)
        if kind == 'SCALAR':
            vi = self.view(arr.astype(np.uint32).tobytes(), 34963)
            acc = {'bufferView': vi, 'componentType': 5125, 'count': int(arr.size), 'type': 'SCALAR'}
        else:
            vi = self.view(arr.astype(np.float32).tobytes(), 34962)
            acc = {'bufferView': vi, 'componentType': 5126, 'count': int(len(arr)), 'type': kind}
            if kind == 'VEC3':
                acc['min'] = arr.min(0).astype(float).tolist()
                acc['max'] = arr.max(0).astype(float).tolist()
        self.doc['accessors'].append(acc)
        return len(self.doc['accessors']) - 1

    def material(self, name, png):
        vi = self.view(png)
        self.doc['images'].append({'bufferView': vi, 'mimeType': 'image/png'})
        self.doc['textures'].append({'source': len(self.doc['images']) - 1, 'sampler': 0})
        self.doc['materials'].append({'name': name, 'pbrMetallicRoughness': {
            'baseColorTexture': {'index': len(self.doc['textures']) - 1}, 'metallicFactor': 0.0,
            'roughnessFactor': 0.92}})
        return len(self.doc['materials']) - 1

    def finish(self):
        self.bin += b'\0' * ((-len(self.bin)) % 4)
        self.doc['buffers'] = [{'byteLength': len(self.bin)}]
        return self.doc, self.bin


def main():
    spec_path = Path(sys.argv[1])
    spec = json.loads(spec_path.read_text())
    cape = Cape(spec)
    body = sl.Model(ROOT / spec['body'])
    bone_world = body.worlds()[body.by_name[spec['bone']]]
    inv = np.linalg.inv(bone_world)
    g = GlbBuilder()
    skins = list(spec['skins'].items())
    mats = [g.material('Cape_' + name, cloth_texture(c['cloth'], c['hem'], spec.get('pleats', 6), seed=11))
            for name, c in skins]
    lods = [(41, 34), (25, 20), (15, 12), (9, 7)]
    stats = []
    for li, (nu, nv) in enumerate(lods):
        P, N, UV, I = grid_mesh(cape, nu, nv)
        Pl = P @ inv[:3, :3].T + inv[:3, 3]
        rot = inv[:3, :3] / np.cbrt(np.linalg.det(inv[:3, :3]))
        Nl = N @ rot.T
        prim = {'attributes': {'POSITION': g.accessor(Pl, 'VEC3'), 'NORMAL': g.accessor(Nl, 'VEC3'),
                               'TEXCOORD_0': g.accessor(UV, 'VEC2')},
                'indices': g.accessor(I.reshape(-1), 'SCALAR'), 'material': mats[0],
                'extensions': {'KHR_materials_variants': {'mappings': [
                    {'material': m, 'variants': [k]} for k, m in enumerate(mats)]}}}
        name = spec.get('node_name', 'Cape') + ('' if li == 0 else '_LOD%d' % li)
        g.doc['meshes'].append({'name': name, 'primitives': [prim]})
        stats.append(len(I))
    g.doc['nodes'].append({'name': spec.get('node_name', 'Cape'), 'mesh': 0})
    g.doc['scenes'].append({'nodes': [0]})
    g.doc['extensionsUsed'] = ['KHR_materials_variants']
    g.doc['extensions'] = {'KHR_materials_variants': {'variants': [{'name': n} for n, _ in skins]}}
    doc, binary = g.finish()
    out = spec_path.parent / spec['out']
    out.parent.mkdir(parents=True, exist_ok=True)
    write(out, doc, binary)
    print('WROTE', out, 'triangles per LOD', stats)


if __name__ == '__main__':
    main()
