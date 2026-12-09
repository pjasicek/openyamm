#!/usr/bin/env python3
"""The unicorn's ribbon bands (C-26): a new region-mask channel cut out of an existing one by the bind-pose point under
each texel, so the palette's `ribbon` region dyes bands across the mane and tail ("a mane dyed in bands like a show
ribbon", art/batch_firstleaf/BRIEF.md). add_region.py's `bounds` keep whole triangles and grow them by 4 texels; on the
source's hair, a soup of thin UV charts, that swallowed neighbouring charts of other bands, so this works per texel.

    ribbon_bands.py <in.glb> <out.glb> <spec.json> [--preview <png>]

spec: {"channel": 2, "include_channels": [1], "boxes": [[x0, y0, z0, x1, y1, z1], ...],   (mesh space, glTF axes)
       "body_to_channel": 0, "body_boxes": [[x0, y0, z0, x1, y1, z1], ...]}             (both optional)

Every mask atlas: its drawing primitives are rasterised (kr_shared/texels.py), each covered texel's bind-pose point
tested against the boxes; the new channel is min(that, the included channels' weight), gutters nearest-texel padded,
softened by 0.8 texel and clipped to the included channels again. With `body_to_channel`, texels of the included
channels whose triangle lies on its primitive's largest connected piece (welded by position: the body skin, not the
separate hair cards) first move to that channel, only inside `body_boxes` when given: the source's mane channel also
covers a slab of neck and spots on the cheeks, invisible while every ramp kept the paint, a white block on the grey Herd
Sire (the tail's core strands are welded to the rump, so the move stays forward of it). Each material carrying the mask
gets one more ramp
fitted to the base colour (region_variants.fit_ramps; a far LOD with too few texels takes LOD0's), so the source skin
keeps its look and reskin.py can map the channel. Mesh, clips, LODs and base colour are unchanged.
"""
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/creatures/kr_shared'))
sys.path.insert(0, str(REPO / 'level_generation/creatures/xeen_tiers_claude'))
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
from add_region import image_bytes, replace_image, rv, xt  # noqa: E402
import glb_pose  # noqa: E402
from scipy.sparse import coo_matrix  # noqa: E402
from scipy.sparse.csgraph import connected_components  # noqa: E402
from texels import pad, raster  # noqa: E402


def on_largest_piece(positions, triangles):
    """Per triangle: is it on the primitive's largest connected piece (vertices welded by position)?"""
    _, weld = np.unique(np.round(positions, 5), axis=0, return_inverse=True)
    corners = weld.ravel()[triangles]
    rows = np.concatenate([corners[:, 0], corners[:, 1], corners[:, 2]])
    cols = np.concatenate([corners[:, 1], corners[:, 2], corners[:, 0]])
    count = int(corners.max()) + 1
    graph = coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(count, count))
    _, label = connected_components(graph, directed=False)
    piece = label[corners[:, 0]]
    return piece == np.bincount(piece).argmax()


def main():
    args = sys.argv[1:]
    preview = None
    if '--preview' in args:
        i = args.index('--preview')
        preview = args[i + 1]
        del args[i:i + 2]
    src, dst, spec_path = args
    spec = json.loads(Path(spec_path).read_text())
    channel, include = spec['channel'], spec['include_channels']
    boxes = np.array(spec['boxes'], np.float64)
    doc, binary = xt.read(src)
    glb = glb_pose.Glb(src)
    groups = {}
    for index, material in enumerate(doc['materials']):
        extras = material.get('extras', {})
        if 'openyamm_region_mask' in extras:
            groups.setdefault(extras['openyamm_region_mask']['index'], []).append(index)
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
    first_ramp = None
    for mask_tex, materials in sorted(groups.items()):
        mask_index = doc['textures'][mask_tex]['source']
        mask_img = Image.open(io.BytesIO(image_bytes(doc, binary, mask_index))).convert('RGBA')
        width, height = mask_img.size
        size = max(width, height)
        tri_uv, tri_xyz, tri_body = [], [], []
        for primitive in drawing[mask_tex]:
            attributes = primitive['attributes']
            positions = glb.accessor(attributes['POSITION']).astype(np.float64)
            uv = glb.accessor(attributes['TEXCOORD_0']).astype(np.float64)
            triangles = glb.accessor(primitive['indices']).astype(np.int64).reshape(-1, 3)
            tri_uv.append(uv[triangles])
            tri_xyz.append(positions[triangles])
            tri_body.append(on_largest_piece(positions, triangles))
        tri_uv, tri_xyz, tri_body = np.concatenate(tri_uv), np.concatenate(tri_xyz), np.concatenate(tri_body)
        face, bary = raster(tri_uv.astype(np.float32), size)
        covered = face >= 0
        point = np.einsum('hwk,hwkc->hwc', bary, tri_xyz[np.maximum(face, 0)])
        inside = np.zeros((size, size), bool)
        for box in boxes:
            inside |= np.all((point >= box[:3]) & (point <= box[3:]), axis=-1)
        inside &= covered
        arr = np.asarray(mask_img.resize((size, size), Image.NEAREST) if (width, height) != (size, size)
                         else mask_img).copy()
        if arr[..., channel].max() > 0:
            raise SystemExit(f'mask texture {mask_tex}: channel {channel} is already used')
        moved = 0.0
        if 'body_to_channel' in spec:
            body = covered & tri_body[np.maximum(face, 0)]
            if 'body_boxes' in spec:
                where = np.zeros((size, size), bool)
                for box in np.array(spec['body_boxes'], np.float64):
                    where |= np.all((point >= box[:3]) & (point <= box[3:]), axis=-1)
                body &= where
            body = pad(body.astype(np.float32), covered) >= 0.5
            target = spec['body_to_channel']
            for c in include:
                take = np.where(body, arr[..., c], 0)
                arr[..., target] = np.maximum(arr[..., target], take)
                arr[..., c] = np.where(body, 0, arr[..., c])
                moved += float((take >= 128).sum())
        holder = np.max(arr[..., include].astype(np.float32) / 255, axis=-1)
        band = pad(inside.astype(np.float32), covered)
        band = np.asarray(Image.fromarray(np.rint(band * 255).astype(np.uint8), 'L')
                          .filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255
        weight = np.minimum(band, holder)
        arr[..., channel] = np.rint(weight * 255).astype(np.uint8)
        out_img = Image.fromarray(arr, 'RGBA')
        if (width, height) != (size, size):
            out_img = out_img.resize((width, height), Image.NEAREST)
        out = io.BytesIO()
        out_img.save(out, 'PNG', optimize=True)
        binary = replace_image(doc, binary, mask_index, out.getvalue())
        base_tex = doc['materials'][materials[0]]['pbrMetallicRoughness']['baseColorTexture']['index']
        base_img = Image.open(io.BytesIO(image_bytes(doc, binary, doc['textures'][base_tex]['source']))).convert('RGB')
        base = np.asarray(base_img.resize((size, size), Image.BILINEAR), np.float64) / 255
        try:
            ramp = rv.fit_ramps(base, {'id': base}, weight)[0]['id']
            first_ramp = first_ramp or ramp
        except ValueError:
            if first_ramp is None:
                raise
            ramp = first_ramp
        for index in materials:
            ramps = doc['materials'][index]['extras']['openyamm_region_ramps']
            if len(ramps) != channel:
                raise SystemExit(f'{doc["materials"][index]["name"]}: {len(ramps)} ramps, channel {channel} expected')
            ramps.append(ramp)
        if preview and first_ramp is ramp:
            vis = (base * 0.35 * 255).astype(np.uint8)
            vis[..., 2] = np.maximum(vis[..., 2], (holder * 160).astype(np.uint8))
            vis[..., 0] = np.maximum(vis[..., 0], (weight * 255).astype(np.uint8))
            Image.fromarray(vis).save(preview)
        share = (weight >= 0.5).sum() / max((holder >= 0.5).sum(), 1) * 100
        print(f'mask {mask_tex}: {size}px, {moved:.0f} body texels moved out of channels {include}; channel '
              f'{channel} = {share:.1f} % of what is left in them')
    doc, binary = rv._compact(doc, bytes(binary))
    xt.write(dst, doc, binary)
    print('WROTE', dst)


if __name__ == '__main__':
    main()
