#!/usr/bin/env python3
"""Remove MM6's spiked collar studs from a copy of mm6_rat (user, 2026-12-10: "darker T, collar removed"). The studs
are separate closed parts (welded by position) around the neck, z 0.30-0.326 in mesh space: 10 on LOD0 and LOD1, 9 on
LOD2, none left on LOD3; the shadow meshes carry the same parts. Every primitive drops the triangles of parts whose
bounds lie inside the collar box and that are small (< 200 triangles); the index accessor is rewritten, vertices and
everything else stay. The black band under the studs belongs to the body surface and is in the fur region, so it takes
the fur colour (near-black on every rob tier). Checks: no joint loses its last weighted vertex (the studs weigh on
Head, Neck1 and the front paws, which the body also uses).

    remove_collar.py <in.glb> <out.glb>"""
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import add_region as ar  # noqa: E402
import xeen_tiers as xt  # noqa: E402
from collar_parts import parts  # noqa: E402

BOX = np.array([-0.08, 0.03, 0.295, 0.08, 0.175, 0.33])
MAX_TRIS = 200


def used_joints(doc, binary, prims):
    used = set()
    for p in prims:
        if 'JOINTS_0' not in p['attributes']:
            continue
        idx = np.unique(ar.accessor(doc, binary, p['indices']).reshape(-1))
        j = ar.accessor(doc, binary, p['attributes']['JOINTS_0'])[idx]
        w = ar.accessor(doc, binary, p['attributes']['WEIGHTS_0'])[idx]
        used |= set(np.unique(j[w > 0]).tolist())
    return used


def band_to_fur(doc, binary):
    """The collar's black band (with painted stud dots) is body surface outside every region: put its texels into the
    fur channel (G) of each LOD's mask, so every tier draws it as fur. Texels of triangles whose centroid lies in the
    collar box and that no channel covers (all below 0.3)."""
    import io
    from PIL import Image
    groups = {}
    for mi, mat in enumerate(doc['materials']):
        ex = mat.get('extras', {})
        if 'openyamm_region_mask' in ex:
            key = (mat['pbrMetallicRoughness']['baseColorTexture']['index'], ex['openyamm_region_mask']['index'])
            groups.setdefault(key, []).append(mi)
    for (base_tex, mask_tex), mats in sorted(groups.items()):
        src = doc['textures'][mask_tex]['source']
        img = Image.open(io.BytesIO(ar.image_bytes(doc, bytes(binary), src))).convert('RGBA')
        arr = np.asarray(img).copy()
        free_full = arr[..., :3].max(-1) < 77
        cover = ar.bounds_coverage(doc, bytes(binary), mats, img.size, [BOX.tolist()])
        sel = cover & free_full
        arr[..., 1] = np.where(sel, 255, arr[..., 1])
        out = io.BytesIO()
        Image.fromarray(arr, 'RGBA').save(out, 'PNG', optimize=True)
        binary = bytearray(ar.replace_image(doc, bytes(binary), src, out.getvalue()))
        # the band's painted stud dots: flatten the band texels of the base colour to the band's dark median, so the
        # fur ramp draws an even dark ring instead of grey dots where the studs were
        bsrc = doc['textures'][base_tex]['source']
        bimg = Image.open(io.BytesIO(ar.image_bytes(doc, bytes(binary), bsrc))).convert('RGB')
        barr = np.asarray(bimg).copy()
        free_b = np.asarray(Image.fromarray(free_full.astype(np.uint8) * 255).resize(bimg.size, Image.NEAREST)) > 0
        bsel = ar.bounds_coverage(doc, bytes(binary), mats, bimg.size, [BOX.tolist()]) & free_b
        if bsel.any():
            barr[bsel] = np.median(barr[bsel], axis=0).astype(np.uint8)
            out = io.BytesIO()
            Image.fromarray(barr, 'RGB').save(out, 'PNG', optimize=True)
            binary = bytearray(ar.replace_image(doc, bytes(binary), bsrc, out.getvalue()))
        print(f'mask texture {mask_tex}: {sel.sum()} collar band texels moved into the fur channel; '
              f'base texture {base_tex}: {bsel.sum()} band texels flattened')
    return binary


def main(src, dst):
    doc, binary = xt.read(src)
    binary = bytearray(binary)
    prims = [p for m in doc['meshes'] for p in m['primitives']]
    before = used_joints(doc, bytes(binary), prims)
    for m in doc['meshes']:
        for p in m['primitives']:
            pos = ar.accessor(doc, bytes(binary), p['attributes']['POSITION']).astype(np.float64)
            acc = doc['accessors'][p['indices']]
            tri = ar.accessor(doc, bytes(binary), p['indices']).reshape(-1, 3)
            roots = parts(pos, tri.astype(np.int64))
            drop = np.zeros(len(tri), bool)
            n_parts = 0
            for r in np.unique(roots):
                sel = roots == r
                v = np.unique(tri[sel])
                lo, hi = pos[v].min(0), pos[v].max(0)
                if sel.sum() < MAX_TRIS and np.all(lo >= BOX[:3]) and np.all(hi <= BOX[3:]):
                    drop |= sel
                    n_parts += 1
            if not n_parts:
                print(f'{m["name"]}: no collar parts')
                continue
            kept = tri[~drop].reshape(-1).astype(tri.dtype)
            data = kept.tobytes()
            binary.extend(b'\0' * (-len(binary) % 4))
            doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(data),
                                       'target': 34963})
            binary.extend(data)
            new = {k: v for k, v in acc.items() if k not in ('bufferView', 'byteOffset', 'count', 'min', 'max')}
            new.update({'bufferView': len(doc['bufferViews']) - 1, 'count': int(kept.size)})
            doc['accessors'].append(new)
            p['indices'] = len(doc['accessors']) - 1
            print(f'{m["name"]}: removed {n_parts} collar parts, {drop.sum()} of {len(tri)} triangles')
    doc['buffers'][0]['byteLength'] = len(binary)
    after = used_joints(doc, bytes(binary), prims)
    lost = before - after
    if lost:
        names = [doc['nodes'][doc['skins'][0]['joints'][j]].get('name') for j in sorted(lost)]
        raise SystemExit(f'joints left without weighted vertices: {names}')
    print(f'joints weighted before {len(before)}, after {len(after)}: none lost')
    binary = band_to_fur(doc, binary)
    # drop the old index accessors and views through the shared compaction (keeps every material and texture)
    import region_variants as rv  # noqa: E402  (claude_shared, on add_region's path)
    doc, out = rv._compact(doc, bytes(binary))
    xt.write(dst, doc, out)
    print('WROTE', dst)


if __name__ == '__main__':
    main(*sys.argv[1:3])
