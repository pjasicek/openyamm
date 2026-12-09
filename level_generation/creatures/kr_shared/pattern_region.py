#!/usr/bin/env python3
"""A patterned region mask for a copied body (lane C, C-09: the koi on MM7's shark): the source's mask is replaced by
three channels computed per texel from the bind pose under it, so the palette's ramps give patterns the source never
had, with no paint and no credits.

    kr_shared/pattern_region.py <in.glb> <out.glb> <spec.json> [--preview <png>]

    R  ground   every covered texel that is neither of the others
    G  patches  smooth 3D value noise over the bind-pose position (`scale` model units per cell, `octaves`), above
                `threshold`, kept above the height `above_y` (a koi's white belly) and off the fins
    B  fins     texels whose triangle's dominant joint is one of `bones`, or whose point lies in one of `boxes`
                ([x0, y0, z0, x1, y1, z1], model units, glTF axes)

Every mask atlas (the LOD0 atlas and each far LOD's own) is computed from the primitives drawing it, its texels
rasterised from their UVs (kr_shared/texels.py), gutters nearest-texel padded, feathered by one texel. Materials keep
their first ramp and get fitted ramps for the new channels (region_variants.fit_ramps, as add_region.py does), so
reskin.py can map ground, patches and fins.
"""
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / 'xeen_tiers_claude'))
sys.path.insert(0, str(HERE.parent / 'claude_shared/floor'))
from add_region import image_bytes, replace_image, rv, xt  # noqa: E402
import glb_pose  # noqa: E402
from texels import pad, raster  # noqa: E402


def value_noise(points, scale, octaves, seed):
    rng = np.random.default_rng(seed)
    total, weight = np.zeros(len(points)), 0.0
    for octave in range(octaves):
        lattice = rng.random((32, 32, 32))
        p = points / (scale / 2 ** octave) + rng.random(3) * 16
        i = np.floor(p).astype(int)
        f = p - i
        f = f * f * (3 - 2 * f)
        value = np.zeros(len(points))
        for corner in range(8):
            o = np.array([(corner >> 0) & 1, (corner >> 1) & 1, (corner >> 2) & 1])
            w = np.prod(np.where(o, f, 1 - f), axis=1)
            idx = (i + o) % 32
            value += w * lattice[idx[:, 0], idx[:, 1], idx[:, 2]]
        amplitude = 0.5 ** octave
        total += amplitude * value
        weight += amplitude
    return total / weight


def main():
    args = sys.argv[1:]
    preview = None
    if '--preview' in args:
        i = args.index('--preview')
        preview = args[i + 1]
        del args[i:i + 2]
    src, dst, spec_path = args
    spec = json.loads(Path(spec_path).read_text())
    doc, binary = xt.read(src)
    pose = glb_pose.Model(glb_pose.Glb(src))
    names = {j: doc['nodes'][j].get('name') for j in pose.joints}
    fin_slots = {s for s, j in enumerate(pose.joints) if names[j] in set(spec['fins'].get('bones', []))}
    glb = glb_pose.Glb(src)
    groups = {}
    for index, material in enumerate(doc['materials']):
        extras = material.get('extras', {})
        if 'openyamm_region_mask' in extras:
            groups.setdefault(extras['openyamm_region_mask']['index'], []).append(index)
    # Primitives drawing each mask atlas (by any of its materials, the variant mappings included).
    drawing = {key: [] for key in groups}
    for mesh in doc['meshes']:
        if 'Shadow' in (mesh.get('name') or ''):
            continue
        for primitive in mesh['primitives']:
            used = {primitive.get('material')}
            used |= {m['material'] for m in primitive.get('extensions', {}).get('KHR_materials_variants', {})
                     .get('mappings', [])}
            for key, materials in groups.items():
                if used & set(materials) and 'TEXCOORD_0' in primitive['attributes']:
                    drawing[key].append(primitive)
    sheets = []
    for mask_tex, materials in sorted(groups.items()):
        mask_index = doc['textures'][mask_tex]['source']
        mask_img = Image.open(io.BytesIO(image_bytes(doc, binary, mask_index))).convert('RGBA')
        size = mask_img.size[0]
        tri_uv, tri_xyz, tri_fin = [], [], []
        for primitive in drawing[mask_tex]:
            attributes = primitive['attributes']
            positions = glb.accessor(attributes['POSITION']).astype(np.float64)
            uv = glb.accessor(attributes['TEXCOORD_0']).astype(np.float64)
            triangles = glb.accessor(primitive['indices']).astype(np.int64).reshape(-1, 3)
            joints = glb.accessor(attributes['JOINTS_0']).astype(np.int64) if 'JOINTS_0' in attributes else None
            weights = glb.accessor(attributes['WEIGHTS_0']).astype(np.float64) if 'WEIGHTS_0' in attributes else None
            fin_weight = np.zeros(len(positions))
            if joints is not None:
                for slot in fin_slots:
                    fin_weight += np.where(joints == slot, weights, 0).sum(1)
            tri_uv.append(uv[triangles])
            tri_xyz.append(positions[triangles])
            tri_fin.append(fin_weight[triangles].mean(1) > 0.5)
        tri_uv, tri_xyz, tri_fin = np.concatenate(tri_uv), np.concatenate(tri_xyz), np.concatenate(tri_fin)
        face, bary = raster(tri_uv.astype(np.float32), size)
        covered = face >= 0
        f = np.maximum(face, 0)
        point = np.einsum('hwk,hwkc->hwc', bary, tri_xyz[f])
        flat = point[covered]
        fins = tri_fin[f[covered]].copy()
        for box in spec['fins'].get('boxes', []):
            lo, hi = np.array(box[:3]), np.array(box[3:])
            fins |= np.all((flat >= lo) & (flat <= hi), axis=1)
        p = spec['patches']
        noise = value_noise(flat, p['scale'], p.get('octaves', 2), p.get('seed', 1))
        patches = (noise > p['threshold']) & (flat[:, 1] > p.get('above_y', -1e9)) & ~fins
        channels = np.zeros((size, size, 3), np.float32)
        channels[covered, 0] = (~patches & ~fins).astype(np.float32)
        channels[covered, 1] = patches.astype(np.float32)
        channels[covered, 2] = fins.astype(np.float32)
        channels = pad(channels, covered)
        image = Image.fromarray(np.rint(channels * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
        rgba = np.zeros((size, size, 4), np.uint8)
        rgba[..., :3] = np.asarray(image)
        out = io.BytesIO()
        Image.fromarray(rgba, 'RGBA').save(out, 'PNG', optimize=True)
        binary = replace_image(doc, binary, mask_index, out.getvalue())
        sheets.append(Image.fromarray(rgba[..., :3]))
        # Ramps: keep the first, add fitted ramps for the patches and fins channels.
        base_tex = doc['materials'][materials[0]]['pbrMetallicRoughness']['baseColorTexture']['index']
        base_img = Image.open(io.BytesIO(image_bytes(doc, binary, doc['textures'][base_tex]['source']))).convert('RGB')
        base = np.asarray(base_img.resize((size, size), Image.BILINEAR), np.float64) / 255
        fitted = []
        for channel in (1, 2):
            weight = np.asarray(image, np.float64)[..., channel] / 255
            fitted.append(rv.fit_ramps(base, {'id': base}, weight)[0]['id'])
        for index in materials:
            ramps = doc['materials'][index]['extras']['openyamm_region_ramps']
            del ramps[1:]
            ramps.extend(fitted)
        print(f'mask {mask_tex}: {size}px, covered {covered.mean() * 100:.1f} %, patches '
              f'{patches.mean() * 100:.1f} %, fins {fins.mean() * 100:.1f} % of the covered texels')
    doc, binary = rv._compact(doc, bytes(binary))
    xt.write(dst, doc, binary)
    if preview:
        sheets[0].save(preview)
    print('WROTE', dst)


if __name__ == '__main__':
    main()
