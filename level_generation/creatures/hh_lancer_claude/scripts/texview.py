#!/usr/bin/env python3
"""Textured software preview (no Blender): the body's LOD0 skinned at a clip time plus rigid attachments, each
material's base colour run through its region ramps for the chosen variant (fs_model.sc's region step, as
kc_apply.composite), emission added, lambert light, z-buffered. For carry-over seam checks, tier colour sheets and
silhouettes (--silhouette: black on white).

    texview.py <body.glb> <out.png> [--variant V] [--clip C --time T] [--att file.glb:node ...] [--yaws 0,35,90,180]
               [--size 512] [--zoom cx,cy,cz,half] [--silhouette] [--scale s] [--bg r,g,b]
"""
import argparse
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
import glb_pose  # noqa: E402

LUMA = np.array([0.2126, 0.7152, 0.0722])


def to_linear(v):
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def to_srgb(v):
    v = np.clip(v, 0, 1)
    return np.where(v <= 0.0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - 0.055)


class Tex:
    def __init__(self, g):
        self.g, self.cache = g, {}

    def image(self, tex_index, mode, size=None):
        key = (tex_index, mode, size)
        if key not in self.cache:
            doc = self.g.json
            img = doc['images'][doc['textures'][tex_index]['source']]
            view = doc['bufferViews'][img['bufferView']]
            start = view.get('byteOffset', 0)
            im = Image.open(io.BytesIO(bytes(self.g.bin[start:start + view['byteLength']]))).convert(mode)
            if size and im.size != size:
                im = im.resize(size, Image.BILINEAR)
            self.cache[key] = np.asarray(im, np.float64) / 255
        return self.cache[key]


def material_image(g, tex, mat):
    """Final sRGB colour texture of a material (ramps applied), or None + flat factor."""
    pbr = mat.get('pbrMetallicRoughness', {})
    factor = np.array(pbr.get('baseColorFactor', [1, 1, 1, 1])[:3])
    if 'baseColorTexture' not in pbr:
        col = to_srgb(factor)
        em = np.array(mat.get('emissiveFactor', [0, 0, 0]))
        return None, np.clip(col + em, 0, 1)
    base = tex.image(pbr['baseColorTexture']['index'], 'RGB')
    if base.shape[0] > 1024:
        base = base[::2, ::2]
    ex = mat.get('extras', {})
    colour = to_linear(base) * factor
    ramps = ex.get('openyamm_region_ramps')
    if ramps and 'openyamm_region_mask' in ex:
        mask = tex.image(ex['openyamm_region_mask']['index'], 'RGBA', size=base.shape[1::-1])
        lum = to_linear(base) @ LUMA
        for ch, ramp in enumerate(ramps):
            lo, hi = ramp['range']
            stops = np.asarray(ramp['colors'])
            t = np.clip((lum - lo) / max(hi - lo, 1e-4), 0, 1) * 15
            k = np.minimum(np.floor(t).astype(int), 14)
            f = (t - k)[..., None]
            w = mask[..., ch:ch + 1]
            colour = colour * (1 - w) + (stops[k] * (1 - f) + stops[k + 1] * f) * w
    if 'emissiveTexture' in mat:
        em = tex.image(mat['emissiveTexture']['index'], 'RGB', size=base.shape[1::-1])
        colour = colour + em * np.array(mat.get('emissiveFactor', [0, 0, 0])) * 0.8
    return to_srgb(colour), None


def variant_material(doc, prim, variant):
    names = [v['name'] for v in doc.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])]
    if variant in names:
        vi = names.index(variant)
        for m in prim.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []):
            if vi in m['variants']:
                return m['material']
    return prim.get('material', 0)


def collect(path, variant, clip, time, world_node=None, body_world=None):
    g = glb_pose.Glb(path)
    model = glb_pose.Model(g)
    tex = Tex(g)
    doc = g.json
    if world_node is None:
        local = model.sample(clip, time) if clip else {}
        world = model.world(local)
        posed = model.skinned_positions(world)
    else:
        posed = [((np.c_[p['positions'], np.ones(len(p['positions']))] @ world_node.T)[:, :3], p['triangles'])
                 for p in model.primitives]
        world = None
    out = []
    # map model.primitives back to glTF primitives (same traversal as Model.__init__)
    k = 0
    import re
    for index in model.order:
        node = doc['nodes'][index]
        if 'mesh' not in node:
            continue
        mesh = doc['meshes'][node['mesh']]
        found = re.search(r'LOD(\d)', mesh.get('name') or node.get('name') or '', re.I)
        if found and found.group(1) != '0':
            continue
        for prim in mesh['primitives']:
            if prim.get('mode', 4) != 4:
                continue
            pts, tri = posed[k]
            k += 1
            mat = doc['materials'][variant_material(doc, prim, variant)]
            img, flat = material_image(g, tex, mat)
            uv = g.accessor(prim['attributes']['TEXCOORD_0']).astype(np.float64) \
                if 'TEXCOORD_0' in prim['attributes'] else np.zeros((len(pts), 2))
            out.append((pts, tri, uv, img, flat))
    names = {n.get('name'): i for i, n in enumerate(doc['nodes'])}
    return out, world, names


def render(parts, yaw, size, zoom=None, silhouette=False, bg=(0.16, 0.16, 0.18), span=None, ground=None):
    a = np.radians(yaw)
    R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    allp = np.concatenate([p[0] for p in parts]) @ R.T
    if zoom is not None:
        c = np.asarray(zoom[:3]) @ R.T
        half = zoom[3]
        lo, hi = c[:2] - half, c[:2] + half
    else:
        lo, hi = allp[:, :2].min(0), allp[:, :2].max(0)
        mid = (lo + hi) / 2
        half = (span or (hi - lo).max() * 1.06) / 2
        lo, hi = mid - half, mid + half
        if ground is not None:
            lo[1], hi[1] = ground - 0.03 * 2 * half, ground + 0.97 * 2 * half
    W = H = size
    zbuf = np.full((H, W), np.inf)
    col = np.zeros((H, W, 3))
    col[:] = (1, 1, 1) if silhouette else bg
    light = np.array([-0.4, 0.6, 0.7])
    light /= np.linalg.norm(light)
    for pts, tri, uv, img, flat in parts:
        v = pts @ R.T
        sx = (v[:, 0] - lo[0]) / (hi[0] - lo[0]) * W
        sy = (hi[1] - v[:, 1]) / (hi[1] - lo[1]) * H
        z = -v[:, 2]
        P = np.stack([sx, sy], 1)[tri]
        n = np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        shade = 0.35 + 0.65 * np.abs(n @ light)
        for t in range(len(tri)):
            p = P[t]
            x0, x1 = int(max(0, np.floor(p[:, 0].min()))), int(min(W - 1, np.ceil(p[:, 0].max())))
            y0, y1 = int(max(0, np.floor(p[:, 1].min()))), int(min(H - 1, np.ceil(p[:, 1].max())))
            if x1 < x0 or y1 < y0:
                continue
            xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            (ax, ay), (bx, by), (cx, cy) = p
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-9:
                continue
            w0 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den
            w1 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / den
            w2 = 1 - w0 - w1
            inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not inside.any():
                continue
            zt = z[tri[t]]
            depth = w0 * zt[0] + w1 * zt[1] + w2 * zt[2]
            sub = zbuf[y0:y1 + 1, x0:x1 + 1]
            upd = inside & (depth < sub)
            if not upd.any():
                continue
            sub[upd] = depth[upd]
            if silhouette:
                col[y0:y1 + 1, x0:x1 + 1][upd] = 0
                continue
            if img is not None:
                u = uv[tri[t]]
                uu = (w0 * u[0, 0] + w1 * u[1, 0] + w2 * u[2, 0])[upd]
                vv = (w0 * u[0, 1] + w1 * u[1, 1] + w2 * u[2, 1])[upd]
                h, w = img.shape[:2]
                c = img[np.clip((vv % 1) * h, 0, h - 1).astype(int), np.clip((uu % 1) * w, 0, w - 1).astype(int)]
            else:
                c = np.tile(flat, (upd.sum(), 1))
            col[y0:y1 + 1, x0:x1 + 1][upd] = c * shade[t]
    return Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8))


def build(body, variant, clip, time, atts, scale=1.0):
    parts, world, names = collect(body, variant, clip, time)
    for spec in atts:
        path, node = spec.rsplit(':', 1)
        more, _, _ = collect(path, variant, None, 0, world_node=world[names[node]])
        parts += more
    return [(p[0] * scale,) + p[1:] for p in parts]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('body')
    ap.add_argument('out')
    ap.add_argument('--variant')
    ap.add_argument('--clip')
    ap.add_argument('--time', type=float, default=0)
    ap.add_argument('--att', action='append', default=[])
    ap.add_argument('--yaws', default='0,35,90,180')
    ap.add_argument('--size', type=int, default=512)
    ap.add_argument('--zoom')
    ap.add_argument('--silhouette', action='store_true')
    a = ap.parse_args()
    parts = build(a.body, a.variant, a.clip, a.time, a.att)
    zoom = [float(x) for x in a.zoom.split(',')] if a.zoom else None
    tiles = [render(parts, float(y), a.size, zoom, a.silhouette) for y in a.yaws.split(',')]
    sheet = Image.new('RGB', (a.size * len(tiles), a.size))
    for i, t in enumerate(tiles):
        sheet.paste(t, (i * a.size, 0))
    sheet.save(a.out)
    print('TEXVIEW', a.out)


if __name__ == '__main__':
    main()
