#!/usr/bin/env python3
"""Give one skin of a model its own emission colours (remake_a, 2026-12-01): the materials of that skin get a copy of
their emissive texture in which each glowing part is recoloured by its dominant channel (the guardian's red gem and
green eyes), keeping each texel's intensity. Other skins keep the original texture.

    recolor_emission.py <in.glb> <out.glb> <skin> [--red r,g,b] [--green r,g,b] [--blue r,g,b] [--factor f]

Colours are sRGB 0..255 at full intensity; a texel's new colour is the colour times its dominant channel / 255.
--factor sets that skin's emissiveFactor (all three channels), default unchanged."""
import argparse
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent / 'claude_shared'))
import xeen_tiers as xt                 # noqa: E402
import region_variants as rv            # noqa: E402
from add_region import image_bytes      # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('skin')
    for c in ('red', 'green', 'blue'):
        ap.add_argument(f'--{c}')
    ap.add_argument('--factor', type=float)
    a = ap.parse_args()
    doc, binary = xt.read(a.src)
    binary = bytearray(binary)
    variants = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
    vi = variants.index(a.skin)
    mats = set()
    for mesh in doc['meshes']:
        if mesh.get('name', '').endswith('_Shadow'):
            continue
        for prim in mesh['primitives']:
            for m in prim.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []):
                if vi in m['variants']:
                    if len(m['variants']) > 1:
                        raise SystemExit(f'material {m["material"]} is shared with other skins: copy it first')
                    mats.add(m['material'])
    targets = {i: np.array([int(v) for v in getattr(a, c).split(',')], np.float64)
               for i, c in enumerate(('red', 'green', 'blue')) if getattr(a, c)}
    made = {}
    for mi in sorted(mats):
        mat = doc['materials'][mi]
        if 'emissiveTexture' not in mat:
            continue
        tex = mat['emissiveTexture']['index']
        if tex not in made:
            src = doc['textures'][tex]['source']
            rgb = np.asarray(Image.open(io.BytesIO(image_bytes(doc, binary, src))).convert('RGB'), np.float64)
            dom = rgb.argmax(-1)
            peak = rgb.max(-1)
            out = rgb.copy()
            for ch, col in targets.items():
                sel = (dom == ch) & (peak > 0)
                out[sel] = col[None, :] * (peak[sel] / 255.0)[:, None]
            buf = io.BytesIO()
            Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8), 'RGB').save(buf, 'PNG', optimize=True)
            data = buf.getvalue()
            binary += b'\0' * ((-len(binary)) % 4)
            doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(data)})
            binary += data
            doc['buffers'][0]['byteLength'] = len(binary)
            doc['images'].append({'bufferView': len(doc['bufferViews']) - 1, 'mimeType': 'image/png',
                                  'name': f'{doc["images"][src].get("name", "emission")}_{a.skin}'})
            new_tex = dict(doc['textures'][tex]); new_tex['source'] = len(doc['images']) - 1
            doc['textures'].append(new_tex)
            made[tex] = len(doc['textures']) - 1
            print(f'texture {tex} -> {made[tex]} for {a.skin}')
        mat['emissiveTexture'] = dict(mat['emissiveTexture'], index=made[tex])
        if a.factor is not None:
            mat['emissiveFactor'] = [a.factor] * 3
        print('material', mat['name'])
    doc, binary = rv._compact(doc, bytes(binary))
    xt.write(a.dst, doc, binary)
    print('WROTE', a.dst)


if __name__ == '__main__':
    main()
