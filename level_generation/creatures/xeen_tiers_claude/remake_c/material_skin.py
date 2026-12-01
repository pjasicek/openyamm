#!/usr/bin/env python3
"""Give one skin its own base-colour image on chosen materials (remake_c, R11 and T3 on the harpy copy): the harpy's
wings and head have no region for their feathers and hair, so a skin recolours a copy of their texture.

    material_skin.py <in.glb> <out.glb> <spec.json>

spec: {"<skin>": {"<material name prefix>": {"mid": "#rrggbb", "contrast": 1.0,          # whole image, by luminance
                                             "select": {"hue": [lo, hi], "val": [lo, hi], "sat": [lo, hi],
                                                        "soft": 0.06, "hue_soft": 3}}}}  # optional: only these texels (soft
                                                                                  # edges), the rest kept
A prefix may take a list of rules, applied in order (the head's skin, then its hair). A rule may carry "keep_out_boxes": [[x0, y0, z0, x1, y1, z1], ...] (mesh space): the texels of triangles whose
centroid is inside stay as they are (the harpy's mouth); "only_boxes" likewise limits a rule to the triangles inside
its boxes (the hairline's darker strands, where a looser colour rule would catch the face elsewhere). Every material of the prefix (all LODs) used by that skin (its variant mapping, else the primitive's default) is copied
for the skin with the recoloured image; primitives without a mapping get one for that skin only. Region ramps on the
copied material still apply on top (a masked texel shows its ramp)."""
import colorsys
import copy
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from xeen_tiers import read, write  # noqa: E402

LUMA = np.array([0.2126, 0.7152, 0.0722])


def to_lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def band(x, lo, hi, soft):
    return np.clip((x - lo) / soft + 1, 0, 1) * np.clip((hi - x) / soft + 1, 0, 1)


def keep_out_mask(doc, binary, mat_index, boxes, size):
    """Texels of the triangles (mesh space centroid inside a box) of every primitive drawing this material."""
    import preview_tiers as pt
    from PIL import ImageDraw, ImageFilter
    mask = Image.new('L', size, 0)
    draw = ImageDraw.Draw(mask)
    boxes = np.asarray(boxes, float)
    for mesh in doc['meshes']:
        for prim in mesh['primitives']:
            uses = prim.get('material', 0) == mat_index or any(
                m['material'] == mat_index for m in prim.get('extensions', {}).get('KHR_materials_variants', {})
                .get('mappings', []))
            if not uses:
                continue
            pos = pt.accessor(doc, binary, prim['attributes']['POSITION']).astype(float)
            uv = pt.accessor(doc, binary, prim['attributes']['TEXCOORD_0']).astype(float)
            idx = pt.accessor(doc, binary, prim['indices']).reshape(-1, 3).astype(np.int64)
            c = pos[idx].mean(1)
            inside = np.zeros(len(idx), bool)
            for b in boxes:
                inside |= np.all((c >= b[:3]) & (c <= b[3:]), axis=1)
            for tri in idx[inside]:
                draw.polygon([(uv[k, 0] * size[0], uv[k, 1] * size[1]) for k in tri], fill=255)
    mask = mask.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1.5))
    return np.asarray(mask, np.float64) / 255


def recolour(data, rule, keep_out=None, select_from=None, keep_in=None):
    """Recolour `data`; the texel selection (and the mean luminance) are read from `select_from` (the original image,
    so a later rule of a list does not pick up texels an earlier rule recoloured), by default `data` itself."""
    im = Image.open(io.BytesIO(select_from or data)).convert('RGB')
    cur = np.asarray(Image.open(io.BytesIO(data)).convert('RGB'), np.float64) / 255
    srgb = np.asarray(im, np.float64) / 255
    lin = to_lin(srgb)
    lum = lin @ LUMA
    weight = np.ones(lum.shape)
    if 'select' in rule:
        sel = rule['select']
        hsv = np.asarray(im.convert('HSV'), np.float64) / 255
        soft = sel.get('soft', 0.05)
        weight = band(hsv[..., 2], *sel.get('val', [0, 1]), soft) * band(hsv[..., 1], *sel.get('sat', [0, 1]), soft)
        lo, hi = sel.get('hue', [0, 360])
        weight *= band(hsv[..., 0] * 360, lo, hi, sel.get('hue_soft', 3.0))
    if keep_out is not None:
        weight = weight * (1 - keep_out(im.size))
    if keep_in is not None:
        weight = weight * keep_in(im.size)
    mean = float((lum * weight).sum() / max(weight.sum(), 1e-6))
    target = to_lin(np.array([int(rule['mid'][i:i + 2], 16) / 255 for i in (1, 3, 5)]))
    ratio = (lum / max(mean, 1e-6)) ** rule.get('contrast', 1.0)
    new = target[None, None] * ratio[..., None]
    out = to_lin(cur) * (1 - weight[..., None]) + new * weight[..., None]
    res = Image.fromarray((to_srgb(out) * 255 + 0.5).astype(np.uint8))
    buf = io.BytesIO()
    res.save(buf, 'PNG')
    return buf.getvalue()


def sole_user(doc, mat_index, vi):
    """True when only the skin `vi` draws this material (a copy made for that skin already)."""
    for mesh in doc['meshes']:
        for prim in mesh['primitives']:
            if prim.get('material', 0) == mat_index:
                return False
            for m in prim.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []):
                if m['material'] == mat_index and m['variants'] != [vi]:
                    return False
    return True


def main():
    src, dst, spec_path = sys.argv[1:4]
    doc, binary = read(src)
    spec = json.loads(Path(spec_path).read_text())
    variants = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
    for skin, per_material in spec.items():
        if skin.startswith('_'):
            continue
        vi = variants.index(skin)
        made = {}
        for mesh in doc['meshes']:
            for prim in mesh['primitives']:
                maps = prim.setdefault('extensions', {}).setdefault('KHR_materials_variants', {'mappings': []})
                current = next((m for m in maps['mappings'] if vi in m['variants']), None)
                mat_index = current['material'] if current else prim.get('material', 0)
                name = doc['materials'][mat_index].get('name', '')
                prefix = next((p for p in per_material if name.startswith(p)), None)
                if prefix is None:
                    continue
                if mat_index not in made:
                    own = sole_user(doc, mat_index, vi)
                    mat = doc['materials'][mat_index] if own else copy.deepcopy(doc['materials'][mat_index])
                    if not own:
                        mat['name'] = name + '_' + skin
                    tex = mat['pbrMetallicRoughness']['baseColorTexture']['index']
                    img = doc['textures'][tex]['source']
                    view = doc['bufferViews'][doc['images'][img]['bufferView']]
                    start = view.get('byteOffset', 0)
                    rules = per_material[prefix]
                    rules = rules if isinstance(rules, list) else [rules]
                    data = original = binary[start:start + view['byteLength']]
                    for rule in rules:
                        keep = None
                        if rule.get('keep_out_boxes'):
                            keep = (lambda size, mi=mat_index, r=rule: keep_out_mask(doc, binary, mi,
                                                                                     r['keep_out_boxes'], size))
                        keep_in = None
                        if rule.get('only_boxes'):
                            keep_in = (lambda size, mi=mat_index, r=rule: keep_out_mask(doc, binary, mi,
                                                                                        r['only_boxes'], size))
                        data = recolour(data, rule, keep, original, keep_in)
                    binary += b'\0' * ((-len(binary)) % 4)
                    doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(data)})
                    binary += data
                    doc['images'].append({'bufferView': len(doc['bufferViews']) - 1, 'mimeType': 'image/png'})
                    new_tex = copy.deepcopy(doc['textures'][tex])
                    new_tex['source'] = len(doc['images']) - 1
                    doc['textures'].append(new_tex)
                    mat['pbrMetallicRoughness']['baseColorTexture']['index'] = len(doc['textures']) - 1
                    if not own:
                        doc['materials'].append(mat)
                    made[mat_index] = mat_index if own else len(doc['materials']) - 1
                    print('%s: %s -> %s' % (skin, name, mat['name']))
                if current:
                    current['variants'] = [v for v in current['variants'] if v != vi]
                    if not current['variants']:
                        maps['mappings'].remove(current)
                maps['mappings'].append({'material': made[mat_index], 'variants': [vi]})
    doc['buffers'][0]['byteLength'] = len(binary)
    write(dst, doc, binary)
    print('WROTE', dst)


if __name__ == '__main__':
    main()
