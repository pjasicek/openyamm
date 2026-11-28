#!/usr/bin/env python3
"""Review viewers (review/viewer/ for the Maw, review/viewer_ganglion/ for the Ganglion; viewer.py maw|ganglion): the standard page from mm9_ram_claude, one GLB per skin with the
region ramps baked into the base colour (three.js has no ramps), the emission mask and pulse kept.
    viewer.py   (after runtime.sh for both models; reads work/<m>_detailed.glb and textures/)"""
import hashlib
import io
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

P = Path(__file__).resolve().parents[1]
REPO = P.parents[2]
sys.path[:0] = [str(REPO / 'tools'), str(P.parent / 'claude_shared')]
from build_actor_lods import read_glb, write_glb
from split_attachment import add_view
from region_variants import srgb_to_linear

which = sys.argv[1] if len(sys.argv) > 1 else 'maw'
view = P / ('review/viewer' if which == 'maw' else 'review/viewer_ganglion')
view.mkdir(parents=True, exist_ok=True)
template = P.parent / 'mm9_ram_claude/review/viewer'
title = 'Gullet Maw' if which == 'maw' else 'Ganglion'
page = (template / 'index.html').read_text()
page = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', page)
page = re.sub(r'<header>.*?</header>', f'<header><h1>{title}</h1></header>', page, flags=re.S)
page = page.replace('48 fps', '30 fps').replace('"48"', '"30"').replace('192 fps', '120 fps').replace('"192"', '"120"')
(view / 'index.html').write_text(page)
script = (template / 'review.js').read_text().replace('MM9 Ram', title).replace('mm9:lobber', 'hh_gullet_maw')
script = script.replace('[48,192]', '[30,120]')
focus = {'body': [0, 2.8, 0, 11] if which == 'maw' else [0, 2.7, 0, 7.5], 'head': [0, 2.6, 1.4, 4.5], 'arms': [-2.5, 3.5, 1.0, 5], 'shoulders': [0, 4.5, 0, 7],
         'skirt': [0, 1.2, 1.0, 6], 'feet': [0, 0.4, 0, 6]}
script = re.sub(r'const focuses = .*?;', 'const focuses = ' + json.dumps(focus) + ';', script, count=1)
script = script.replace('let loadSerial = 0;', 'let loadSerial = 0;\nconst animatedMaterials = new Set();')
script = script.replace('model=gltf.scene;', '''model=gltf.scene;
  animatedMaterials.clear();
  model.traverse(object => {
    for (const material of [].concat(object.material || [])) {
      if (material.userData.openyamm_pulse) animatedMaterials.add(material);
    }
  });''')
script = script.replace('model.updateMatrixWorld(true);', '''for (const material of animatedMaterials) {
    const pulse = material.userData.openyamm_pulse;
    material.emissiveIntensity = 1 + pulse[0] * Math.sin(2 * Math.PI * time / pulse[1]);
  }
  model.updateMatrixWorld(true);''')
(view / 'review.js').write_text(script)
fb = view / 'feedback/user_feedback.json'
fb.parent.mkdir(exist_ok=True)
if not fb.exists():
    fb.write_text('{"findings":[]}\n')


def encode(x):
    return np.where(x <= .0031308, 12.92 * x, 1.055 * np.maximum(x, 0) ** (1 / 2.4) - .055)


def png(array):
    out = io.BytesIO()
    Image.fromarray(np.uint8(np.clip(array * 255, 0, 255))).save(out, format='PNG')
    return out.getvalue()


def append_image(doc, binary, data, name):
    index = len(doc.setdefault('images', []))
    doc['images'].append({'name': name, 'mimeType': 'image/png', 'bufferView': add_view(doc, binary, data)})
    doc.setdefault('textures', []).append({'source': index})
    return {'index': len(doc['textures']) - 1}


models, clips = [], {}
entries = [('maw', 'hh_gullet_maw', 'The Gullet Maw (boss)'), ('maw', 'hh_gullet_maw_b', 'Gullet Maw, gorged skin'),
           ('ganglion', None, 'Ganglion')]
entries = [e for e in entries if e[0] == which]
for m, variant, label in entries:
    doc, raw = read_glb(P / ('export/hh_gullet_maw.glb' if m == 'maw' else 'export/hh_ganglion.glb'))
    b = bytearray(raw)
    variants = [v['name'] for v in doc.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])]
    if variant:
        base = srgb_to_linear(np.asarray(Image.open(P / f'textures/{m}_basecolor.png').convert('RGB'), np.float32) / 255)
        lum = base @ np.array([.2126, .7152, .0722])
        mask = Image.open(P / f'textures/{m}_region_mask.png').convert('RGB').resize(base.shape[1::-1], Image.BILINEAR)
        weights = np.asarray(mask, np.float32) / 255
        ramps = json.loads((P / f'textures/{m}_ramps.json').read_text())['materials'][0]['ramps'][variant]
        colour = base.copy()
        for ch, ramp in enumerate(ramps):
            lo, hi = ramp['range']
            stops = np.asarray(ramp['colors'], np.float32)
            t = np.clip((lum - lo) / (hi - lo), 0, 1) * 15
            i = np.minimum(t.astype(np.int16), 14)
            f = (t - i)[..., None]
            colour = colour * (1 - weights[..., ch, None]) + (stops[i] * (1 - f) + stops[i + 1] * f) * weights[..., ch, None]
        tex = append_image(doc, b, png(encode(colour)), variant)
        vi = variants.index(variant)
        for mesh in doc['meshes']:
            for prim in mesh['primitives']:
                for mp in prim.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []):
                    if vi in mp['variants']:
                        prim['material'] = mp['material']
        for mat in doc['materials']:
            if mat['name'].startswith('Maw') or mat['name'].startswith('DeadThroat'):
                mat['pbrMetallicRoughness']['baseColorTexture'] = dict(tex)
    doc['buffers'][0]['byteLength'] = len(b)
    mid = variant or 'hh_ganglion'
    target = view / f'{mid}.glb'
    write_glb(target, doc, b)
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    models.append({'id': mid, 'label': label, 'url': target.name + '?v=' + digest[:12], 'revision': 'k7b-1',
                   'sha256': digest})
    for anim in doc['animations']:
        name = anim['name']
        duration = max(doc['accessors'][s['input']]['max'][0] for s in anim['samplers'])
        key = name if name not in clips or clips[name]['duration'] == duration else f'{name}'
        clips.setdefault(key, {'label': name, 'duration': duration,
                               'mode': 'loop' if name in ('Standing', 'Fidget') else 'once',
                               'provenance': 'Procedural clip (scripts/maw_build.py, ganglion_build.py)',
                               'anchors': [{'time': 0, 'label': name, 'phase': 'HD design', 'source_images': [
                                   f'../../references_hd/{m}/{v}.png' for v in
                                   ('01_front', '00_three_quarter', '03_left', '04_right', '02_back')]}]})
manifest = {'revision': 'k7b-1', 'model': models[0]['url'], 'model_sha256': models[0]['sha256'],
            'default_model': models[0]['id'], 'models': models, 'clips': clips, 'default_clip': 'Standing',
            'feedback': 'feedback/user_feedback.json'}
(view / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print('viewer', [m['id'] for m in models], list(clips))
