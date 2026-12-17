"""Merge the closed v6 coif into the original head primitive at every level.

The body, shadows, clips and map table are v5. Keep all v6 head and coif
triangles, positions and weights, with an independent UV split per packed chart.
Usage: python3 f4_restore_head.py <pack folder> <output GLB>
"""
from pathlib import Path
import sys

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

from f4_pack import HERE, SIZE, panels, read, remap_sheet
from glb import Glb, png
import texlib
from detached_parts_audit import closest_on_triangles


def materials(doc, prim):
    out = {}
    for item in prim['extensions']['KHR_materials_variants']['mappings']:
        for tier in item['variants']:
            mat = doc['materials'][item['material']]
            pbr = mat['pbrMetallicRoughness']
            fields = [pbr['baseColorTexture'], pbr['metallicRoughnessTexture'],
                      mat['normalTexture'], mat['extras']['openyamm_region_mask']]
            out[tier] = [doc['textures'][f['index']]['source'] for f in fields]
    return out


def chart_transforms(layout, packed):
    # Sparrow uses a single uniform scale and one rigid turn per chart.
    labels = layout['island']
    matrices = []
    for i in range(labels.max() + 1):
        ids = labels == i
        orig = layout['uv'][ids].reshape(-1, 2)
        new = packed[ids].reshape(-1, 2)
        source = np.c_[orig, np.ones(len(orig))]
        transform, _, rank, _ = np.linalg.lstsq(source, new, rcond=None)
        if rank < 3 or np.max(np.abs(source @ transform - new)) > 1e-6:
            raise ValueError(f'Chart {i} is not rigid')
        matrices.append(transform)
    return np.array(matrices)


def charts_lod1(head, coif, layout, transforms, pos, full):
    # LOD1 uses the same charts. A collapsed triangle can join two chart
    # boundaries. Pick its chart by majority vote of the old UV corners.
    panel0 = len(transforms) - 4
    keep = layout['island'] < panel0
    before = layout['uv'][keep]
    labels = layout['island'][keep]
    dist, idx = cKDTree(before.reshape(-1, 2)).query(head)
    votes = labels[idx // 3]
    chart = np.array([np.bincount(v).argmax() for v in votes])
    split = (np.ptp(votes, axis=1) > 0) | (dist.min(axis=1) > .02) | (dist.max(axis=1) > .04)
    # A few LOD1 triangles still reference pieces of the eliminated coif.
    # Recover their colours from the closest remaining LOD0 surface in 3D.
    for i in np.flatnonzero(split):
        x = pos[i].mean(0)
        closest, _ = closest_on_triangles(np.broadcast_to(x, (len(full), 3)), *full.transpose(1, 0, 2))
        chosen = np.argmin(np.linalg.norm(closest - x, axis=1))
        chart[i] = labels[chosen]
        keep = chart[i] == labels
        for j, vertex in enumerate(pos[i]):
            closest, bary = closest_on_triangles(np.broadcast_to(vertex, (keep.sum(), 3)),
                                                 *full[keep].transpose(1, 0, 2))
            k = np.argmin(np.linalg.norm(closest - vertex, axis=1))
            head[i, j] = bary[k] @ before[keep][k]
    print('LOD1 reprojected', split.sum(), 'triangles')
    sheet = remap_sheet(coif, layout['u'], layout['v'])
    coords = np.concatenate((head, sheet))
    labels = np.r_[chart, panel0 + panels(coif)]
    new = np.einsum('tij,tjk->tik', coords, transforms[labels, :2]) + transforms[labels, None, 2]
    return new, labels


def write_head(model, level, source, packed, labels):
    # Each new chart can split a vertex on the meridian but preserves its
    # attributes. Remove unused vertices from the old open sheet.
    dst = model.doc['meshes'][level]['primitives'][1]
    (h, th), (c, tc) = source
    triangles = np.concatenate((th, tc + len(h['POSITION'])))
    keys = np.column_stack((triangles.ravel(), packed.reshape(-1, 2).round(7)))
    _, first, indices = np.unique(keys, axis=0, return_index=True, return_inverse=True)
    uv = packed.reshape(-1, 2)[first]
    np.testing.assert_allclose(uv[indices.ravel()], packed.reshape(-1, 2), atol=1e-6)
    if uv.min() < 0 or uv.max() > 1:
        raise ValueError(f'Level {level} UV range {uv.min()}..{uv.max()}')
    for key, index in dst['attributes'].items():
        values = np.concatenate((h[key], c[key]))[triangles.ravel()[first]]
        model.set_accessor(index, uv if key == 'TEXCOORD_0' else values)
    model.set_accessor(dst['indices'], indices.ravel())


def transfer(target, donor, level, original, packed, labels, transforms):
    _, head, coif = donor.doc['meshes'][level]['primitives']
    sources = materials(donor.doc, head), materials(donor.doc, coif)
    target_images = materials(target.doc, target.doc['meshes'][level]['primitives'][1])
    size = SIZE[level]
    tri, bary = texlib.raster(packed, size)
    covered, samples = texlib.corresponding_uv(tri, bary, original)
    charts = labels[tri[covered]]
    pieces = charts >= len(transforms) - 4
    # Normal maps are glTF tangent-space +Y up, image axes are +V down.
    rotations = transforms[:, :2] / np.linalg.norm(transforms[:, :1], axis=2)[:, :, None]
    rotations *= np.array([[1., -1.], [-1., 1.]])
    gutter = ndimage.distance_transform_edt(~covered, return_indices=True, return_distances=False)
    for tier, images in target_images.items():
        for channel, index in enumerate(images):
            data = np.zeros((len(samples), 4 if channel == 3 else 3), float)
            for part in (0, 1):
                section = pieces == part
                image = np.asarray(donor.image(sources[part][tier][channel]), dtype=float)
                data[section] = texlib.bilinear(image, samples[section])
            if channel == 2:
                normal = data / 127.5 - 1
                normal[:, :2] = np.einsum('ni,nij->nj', normal[:, :2], rotations[charts])
                normal[pieces] = [0, 0, 1]
                normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-6)
                data = (normal + 1) * 127.5
            pixels = np.zeros((size, size, data.shape[1]), np.uint8)
            pixels[covered] = np.clip(np.round(data), 0, 255)
            target.set_image(index, png(pixels[tuple(gutter)]))
    print('TRANSFER', level, f'{100 * covered.mean():.2f}% coverage')


def main(folder, output):
    target = Glb(HERE / 'export/rob_soldier_v5.glb')
    donor = Glb(HERE / 'export/rob_soldier_v6.glb')
    for level in range(4):
        _, head, coif = donor.doc['meshes'][level]['primitives']
        source = [read(donor, prim) for prim in (head, coif)]
        a, b = [att['TEXCOORD_0'][tri] for att, tri in source]
        pos = source[0][0]['POSITION'][source[0][1]].astype(float)
        if level != 1:
            full = pos
            layout = dict(np.load(folder / f'layout{level}.npz'))
            packed = np.load(folder / f'packed{level}.npz')['uv']
            transforms = chart_transforms(layout, packed)
            labels = layout['island']
            np.testing.assert_allclose(layout['uv'][:len(a)], a)
            transfer(target, donor, level, np.concatenate((a, b)), packed, labels, transforms)
        else:
            packed, labels = charts_lod1(a, b, layout, transforms, pos, full)
        write_head(target, level, source, packed, labels)
    target.save(output)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))

