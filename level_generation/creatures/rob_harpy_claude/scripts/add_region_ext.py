#!/usr/bin/env python3
"""rob_harpy project copy of xeen_tiers_claude/add_region.py with one more spec key, "extend": true: the classified
texels are added to the channel's existing texels (union) instead of filling an empty channel, and the channel's ramp is
replaced on every material (listed skins get their colour, every other skin the ramp fitted to the base colour, which
drops the base skins' old tint on that channel; they are not bound from this copy). Used to grow the harpy's bracer
channel 1 into all her garments (bracers, bra, bikini bottom and hips).

Add a body region to a Xeen tier copy (decision D-10, 2026-11-20): a new region-mask channel classified from the
shared base colour, and a ramp for it on every material that uses the mask, so a tier can recolour a surface its source
model's mask missed (golem bodies, ogre armour, werewolf fur, orc skin). Mesh, clips, LODs and the base colour stay.

    add_region.py <in.glb> <out.glb> <spec.json> [--mask-preview DIR]

spec.json:
  {"channel": 2,                               # the new channel: the materials' ramp count (R=0 G=1 B=2 A=3)
   "classify": [{"hue": [lo, hi], "sat": [lo, hi], "val": [lo, hi]}, ...],   # HSV boxes (deg, 0..1), union; an
                                               # entry may carry its own "bounds" (below) for that box only
   "uv_rects": [[u0, v0, u1, v1], ...],        # optional: keep only texels inside these UV rectangles (LOD0 atlas)
   "bounds": [[x0, y0, z0, x1, y1, z1], ...],  # optional: keep only texels of triangles whose centroid (mesh space,
                                               # bind pose) lies in one of these boxes, on every LOD's own atlas
   "exclude_channels": [0, 1],                 # texels already in these channels (above 0.3) stay out
   "material_prefixes": ["HarpyBody"],         # optional: only atlases of materials named so get texels (the
                                               # others keep the channel empty, with a ramp)
   "include_channels": [0],                    # optional: keep only texels in one of these channels (above 0.3),
                                               # to split an existing region by place (the roc's head out of its body)
   "feather": 1,                               # box blur radius in texels
   "skins": {"<skin>": {"mid": "#rrggbb", "contrast": k, "lift": l, "shadow": "#rrggbb", "highlight": "#rrggbb",
                        "shadow_until": 8, "highlight_from": 8}}}

Every material carrying the mask gets one more ramp. A skin listed in "skins" gets its colour: the region's average
shown colour becomes `mid` (xeen_tiers.py's rule: each stop = target x its luminance ratio to the region's mean
luminance, `contrast` and `lift` as there); optional `shadow`/`highlight` change the hue of the dark/light stops
(stops 0-7 blend shadow -> mid, 8-15 mid -> highlight) at the same luminance. Every other skin gets the ramp fitted to
the base colour itself (claude_shared/region_variants.fit_ramps), so it keeps its current look. Each LOD's own base and
mask textures are classified alike (they were baked from LOD0; their gutters are already nearest-texel filled, so the
mask is padded by construction).
`bounds` separates parts that share a colour but not a place (the D-202 minotaur's cream horns from its white
wristbands): every non-shadow primitive drawing a group's materials is rasterised into that atlas, its in-box triangles
kept and grown by 4 texels so the gutters follow.
"""
import colorsys
import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
XT = HERE.parents[1] / 'xeen_tiers_claude'
sys.path.insert(0, str(XT))
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared'))
import xeen_tiers as xt                       # noqa: E402
import region_variants as rv                  # noqa: E402


def image_bytes(doc, binary, image_index):
    view = doc['bufferViews'][doc['images'][image_index]['bufferView']]
    start = view.get('byteOffset', 0)
    return binary[start:start + view['byteLength']]


def replace_image(doc, binary, image_index, data):
    """Append new image bytes at the buffer end and point the image's bufferView there (the old bytes are dropped by
    the final repack)."""
    pad = (-len(binary)) % 4
    binary = binary + b'\0' * pad
    view = doc['bufferViews'][doc['images'][image_index]['bufferView']]
    view['byteOffset'] = len(binary)
    view['byteLength'] = len(data)
    view.pop('byteStride', None)
    binary = binary + data
    doc['buffers'][0]['byteLength'] = len(binary)
    return binary


def classify(base_rgb, rules):
    hsv = np.asarray(Image.fromarray((base_rgb * 255).astype(np.uint8)).convert('HSV'), np.float64) / 255
    h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    out = np.zeros(base_rgb.shape[:2], bool)
    for r in rules:
        hl, hh = r.get('hue', [0, 360]); sl, sh = r.get('sat', [0, 1]); vl, vh = r.get('val', [0, 1])
        hue_ok = (h >= hl) & (h <= hh) if hl <= hh else (h >= hl) | (h <= hh)
        out |= hue_ok & (s >= sl) & (s <= sh) & (v >= vl) & (v <= vh)
    return out


def accessor(doc, binary, index):
    acc = doc['accessors'][index]
    view = doc['bufferViews'][acc['bufferView']]
    kinds = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}
    sizes = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
    dtype, width = np.dtype(kinds[acc['componentType']]), sizes[acc['type']]
    start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    stride = view.get('byteStride', dtype.itemsize * width)
    raw = np.frombuffer(binary, np.uint8, count=stride * (acc['count'] - 1) + dtype.itemsize * width, offset=start)
    rows = np.lib.stride_tricks.as_strided(raw, (acc['count'], dtype.itemsize * width), (stride, 1))
    return np.ascontiguousarray(rows).view(dtype).reshape(acc['count'], width)


def bounds_coverage(doc, binary, mats, size, boxes):
    """Texels (H x W bool) covered by triangles whose centroid lies in one of the boxes, over every non-shadow
    primitive that draws one of `mats` (its own material or a variant mapping)."""
    from PIL import ImageDraw
    W, H = size
    img = Image.new('L', (W, H), 0)
    draw = ImageDraw.Draw(img)
    boxes = np.asarray(boxes, np.float64)
    for mesh in doc['meshes']:
        if mesh.get('name', '').endswith('_Shadow'):
            continue
        for prim in mesh['primitives']:
            used = {prim.get('material')} | {m['material'] for m in prim.get('extensions', {}).get(
                'KHR_materials_variants', {}).get('mappings', [])}
            if not used & set(mats):
                continue
            pos = accessor(doc, binary, prim['attributes']['POSITION'])
            uv = accessor(doc, binary, prim['attributes']['TEXCOORD_0'])
            tri = accessor(doc, binary, prim['indices']).reshape(-1, 3)
            cen = pos[tri].mean(1)
            inside = np.zeros(len(tri), bool)
            for b in boxes:
                inside |= np.all((cen >= b[:3]) & (cen <= b[3:]), axis=1)
            for t in tri[inside]:
                draw.polygon([(float(uv[i, 0] * W), float(uv[i, 1] * H)) for i in t], fill=255)
    img = img.filter(ImageFilter.MaxFilter(9))
    return np.asarray(img) > 0


def stop_targets(rule):
    mid = np.array(xt.srgb_hex_to_linear(rule['mid']))
    lo = np.array(xt.srgb_hex_to_linear(rule.get('shadow', rule['mid'])))
    hi = np.array(xt.srgb_hex_to_linear(rule.get('highlight', rule['mid'])))
    # `shadow_until` / `highlight_from` (stops, default 8): where the shadow hue has blended into mid and where the
    # highlight hue starts, for a region whose texels sit low on its ramp (the minotaur's fur: stops 1.5-4.7)
    a, h = rule.get('shadow_until', 8), rule.get('highlight_from', 8)
    out = []
    for i in range(16):
        c = lo + (mid - lo) * min(i / a, 1.0) if i < a else mid + (hi - mid) * max(i - h, 0) / (15 - h)
        c = c * (xt.luminance(mid) / max(xt.luminance(c), 1e-6))     # hue only: the luminance stays mid's
        out.append(c)
    return out


def coloured_ramp(identity, rule, reference):
    targets = stop_targets(rule)
    contrast, lift = rule.get('contrast', 1.0), rule.get('lift', 0.0)
    colors = []
    for c, tgt in zip(identity['colors'], targets):
        k = lift + (1 - lift) * (max(xt.luminance(c), 0.0) / max(reference, 1e-5)) ** contrast
        colors.append([round(float(min(1.0, x * k)), 6) for x in tgt])
    return {'range': identity['range'], 'colors': colors}


def main(src, dst, spec_path, preview_dir=None):
    doc, binary = xt.read(src)
    spec = json.load(open(spec_path))
    ch = spec['channel']
    variants = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
    mat_skins = {}
    for mesh in doc['meshes']:
        for prim in mesh['primitives']:
            for m in prim.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []):
                mat_skins.setdefault(m['material'], set()).update(variants[i] for i in m['variants'])
    # group materials by (base texture, mask texture): one classification per LOD atlas
    groups = {}
    for mi, mat in enumerate(doc['materials']):
        ex = mat.get('extras', {})
        if 'openyamm_region_mask' not in ex:
            continue
        key = (mat['pbrMetallicRoughness']['baseColorTexture']['index'], ex['openyamm_region_mask']['index'])
        groups.setdefault(key, []).append(mi)
    first = None
    for gi, ((base_tex, mask_tex), mats) in enumerate(sorted(groups.items())):
        base_img = Image.open(io.BytesIO(image_bytes(doc, binary, doc['textures'][base_tex]['source']))).convert('RGB')
        mask_index = doc['textures'][mask_tex]['source']
        mask_img = Image.open(io.BytesIO(image_bytes(doc, binary, mask_index))).convert('RGBA')
        base = np.asarray(base_img, np.float64) / 255
        H, Wd = base.shape[:2]
        # per band: PIL resizes RGBA premultiplied, so a mask whose alpha channel is still 0 would come out black
        mask_full = np.stack([np.asarray(band.resize((Wd, H), Image.BILINEAR), np.float64)
                              for band in mask_img.split()], axis=-1) / 255
        sel = np.zeros(base.shape[:2], bool)
        for entry in spec['classify']:
            part = classify(base, [entry])
            if entry.get('bounds'):
                part &= bounds_coverage(doc, binary, mats, (Wd, H), entry['bounds'])
            sel |= part
        for c in spec.get('exclude_channels', []):
            sel &= mask_full[..., c] < 0.3
        if spec.get('include_channels'):
            sel &= np.max(mask_full[..., spec['include_channels']], axis=-1) >= 0.3
        if spec.get('uv_rects') and gi == 0:
            uu, vv = np.meshgrid((np.arange(Wd) + 0.5) / Wd, (np.arange(H) + 0.5) / H)
            keep = np.zeros_like(sel)
            for u0, v0, u1, v1 in spec['uv_rects']:
                keep |= (uu >= u0) & (uu <= u1) & (vv >= v0) & (vv <= v1)
            sel &= keep
        if spec.get('bounds'):
            sel &= bounds_coverage(doc, binary, mats, (Wd, H), spec['bounds'])
        if spec.get('material_prefixes') and not any(
                doc['materials'][m].get('name', '').startswith(tuple(spec['material_prefixes'])) for m in mats):
            sel[:] = False
        weight = Image.fromarray((sel * 255).astype(np.uint8), 'L')
        if spec.get('feather', 1):
            weight = weight.filter(ImageFilter.BoxBlur(spec.get('feather', 1)))
        wfull = np.asarray(weight, np.float64) / 255
        if spec.get('extend'):
            wfull = np.maximum(wfull, mask_full[..., ch])
        for c in spec.get('exclude_channels', []):
            wfull = np.minimum(wfull, 1 - mask_full[..., c])
        if spec.get('include_channels'):
            wfull = np.minimum(wfull, np.max(mask_full[..., spec['include_channels']], axis=-1))
        # the new channel at the mask's own resolution
        mw, mh = mask_img.size
        wmask = np.asarray(Image.fromarray((wfull * 255 + 0.5).astype(np.uint8), 'L').resize((mw, mh), Image.BOX))
        arr = np.asarray(mask_img).copy()
        if ch == 3 and arr[..., 3].min() == 255:
            # an RGB mask read as RGBA (alpha 255 everywhere, the harpy's LOD2/3 masks): the alpha holds no region
            arr[..., 3] = 0
        if arr[..., ch].max() > 0 and not spec.get('extend'):
            raise SystemExit(f'mask texture {mask_tex}: channel {ch} is already used')
        arr[..., ch] = wmask
        out = io.BytesIO(); Image.fromarray(arr, 'RGBA').save(out, 'PNG', optimize=True)
        binary = replace_image(doc, binary, mask_index, out.getvalue())
        if preview_dir:
            Path(preview_dir).mkdir(parents=True, exist_ok=True)
            vis = (base * 0.35 * 255).astype(np.uint8); vis[..., 0] = np.maximum(vis[..., 0], (wfull * 255).astype(np.uint8))
            Image.fromarray(vis).save(Path(preview_dir) / f'mask_{gi}_tex{mask_tex}.png')
        # ramps
        try:
            identity, report = rv.fit_ramps(base, {'id': base}, wfull)
            identity = identity['id']
            lum = rv.luminance(base)[wfull >= 0.9]
            lo, hi = identity['range']
            t = np.clip((lum - lo) / max(hi - lo, 1e-4), 0, 1)
            stops = np.array([xt.luminance(c) for c in identity['colors']])
            reference = float(np.interp(t * 15, np.arange(16), stops).mean())
            first = first or (identity, reference)
        except ValueError:
            # a far LOD's small atlas holds too few texels of a small part (the minotaur's eyes): its ramps follow
            # the first (LOD0) group's
            if not first:
                raise
            identity, reference = first
            report = {'id': 'LOD0 ramp (too few texels here)'}
        print(f'group {gi}: base tex {base_tex} mask tex {mask_tex}: region {wfull.mean() * 100:.1f} % of the atlas, '
              f'identity fit {report["id"]}, reference luminance {reference:.4f}')
        for mi in mats:
            ex = doc['materials'][mi]['extras']
            ramps = ex['openyamm_region_ramps']
            if spec.get('extend'):
                skins = mat_skins.get(mi, set())
                rule = next((spec['skins'][s] for s in skins if s in spec.get('skins', {})), None)
                ramps[ch] = coloured_ramp(identity, rule, reference) if rule else identity
                continue
            if len(ramps) != ch:
                raise SystemExit(f'material {doc["materials"][mi]["name"]}: {len(ramps)} ramps, channel {ch}')
            skins = mat_skins.get(mi, set())
            rule = next((spec['skins'][s] for s in skins if s in spec.get('skins', {})), None)
            ramps.append(coloured_ramp(identity, rule, reference) if rule else identity)
    doc, binary = rv._compact(doc, bytes(binary))      # drops the replaced mask bytes
    xt.write(dst, doc, binary)
    print('WROTE', dst)


if __name__ == '__main__':
    args = sys.argv[1:]
    prev = None
    if '--mask-preview' in args:
        i = args.index('--mask-preview'); prev = args[i + 1]; del args[i:i + 2]
    main(*args[:3], preview_dir=prev)
