#!/usr/bin/env python3
"""Review viewer (review/viewer/): the standard page from mm9_ram_claude with the Queen (her bound skin, the region
ramps baked into each material's base colour since three.js has no ramps; emission and pulse kept) and the egg sac.
    viewer.py    (after kc_apply.py build hh_hive_queen.glb and sac/scripts/actor.sh)"""
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

P = Path(__file__).resolve().parents[1]
REPO = P.parents[2]
sys.path[:0] = [str(REPO / 'level_generation/projects/hesper_hive/tools')]
import kc_apply

which = sys.argv[1] if len(sys.argv) > 1 else 'queen'
view = P / ('review/viewer' if which == 'queen' else 'review/viewer_sac')
view.mkdir(parents=True, exist_ok=True)
template = P.parent / 'mm9_ram_claude/review/viewer'
title = 'The Hive Queen' if which == 'queen' else "The Queen's Egg Sac"
page = (template / 'index.html').read_text()
page = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', page)
page = re.sub(r'<header>.*?</header>', f'<header><h1>{title}</h1></header>', page, flags=re.S)
page = page.replace('48 fps', '30 fps').replace('"48"', '"30"').replace('192 fps', '120 fps').replace('"192"', '"120"')
(view / 'index.html').write_text(page)
script = (template / 'review.js').read_text().replace('MM9 Ram', title).replace('mm9:lobber', 'hh_hive_queen')
script = script.replace('[48,192]', '[30,120]')
focus = {'body': [0, 7.5, 0, 22], 'head': [0, 12.5, 1.0, 5], 'arms': [0, 8, 2, 9], 'shoulders': [0, 10, 0, 16],
         'skirt': [0, 3, 2, 14], 'feet': [0, 0.5, 0, 14]}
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


def baked_queen(src, dst, variant):
    doc = kc_apply.Doc(src)
    names = doc.variants()
    vi = names.index(variant)
    chosen = {}
    for mesh in doc.json['meshes']:
        for prim in mesh['primitives']:
            for mp in prim.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []):
                if vi in mp['variants']:
                    prim['material'] = mp['material']
                    chosen[mp['material']] = True
    done = {}
    for index in chosen:
        mat = doc.json['materials'][index]
        ramps = mat.get('extras', {}).get('openyamm_region_ramps')
        if not ramps:
            continue
        tex = mat['pbrMetallicRoughness']['baseColorTexture']['index']
        key = (tex, json.dumps(ramps))
        if key not in done:
            base_img = doc.image(tex, 'RGB')
            mask = doc.image(mat['extras']['openyamm_region_mask']['index'], 'RGBA').resize(base_img.size,
                                                                                             Image.BILINEAR)
            base = np.asarray(base_img, np.float64) / 255
            comp = kc_apply.composite(base, np.asarray(mask, np.float64) / 255, ramps)
            img = doc.add_image(Image.fromarray(np.uint8(np.clip(comp * 255 + 0.5, 0, 255))), mat['name'] + '_baked')
            doc.json['textures'].append({'source': img})
            done[key] = len(doc.json['textures']) - 1
        mat['pbrMetallicRoughness']['baseColorTexture'] = {'index': done[key]}
    doc.json['buffers'][0]['byteLength'] = len(doc.bin)
    doc.write(dst)


models, clips = [], {}
entries = [(REPO / 'output/hesper_hive/KC/install/hh_hive_queen.glb', 'hh_hive_queen', 'The Hive Queen (boss)', 'queen'),
           (P / 'sac/export/hh_queen_eggsac_actor.glb', None, "Queen's Egg Sac", 'sac')]
entries = [e for e in entries if e[3] == which]
for src, variant, label, refs in entries:
    target = view / (f'{variant}.glb' if variant else 'hh_queen_eggsac_actor.glb')
    if variant:
        baked_queen(src, target, variant)
    else:
        target.write_bytes(src.read_bytes())
    doc = kc_apply.Doc(target).json
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    mid = target.stem
    models.append({'id': mid, 'label': label, 'url': target.name + '?v=' + digest[:12], 'revision': 'vc1-1',
                   'sha256': digest})
    for anim in doc['animations']:
        name = anim['name']
        duration = max(doc['accessors'][s['input']]['max'][0] for s in anim['samplers'])
        key = name if name not in clips or abs(clips[name]['duration'] - duration) < 1e-4 else f'{name} ({mid})'
        clips.setdefault(key, {'label': name, 'duration': duration,
                               'mode': 'loop' if name in ('Standing', 'Fidget', 'Walking') else 'once',
                               'provenance': 'Procedural clip (scripts/queen_clips.py, sac/scripts/build_egg_actor.py)',
                               'anchors': [{'time': 0, 'label': name, 'phase': 'HD design', 'source_images': [
                                   f'../../references_hd/{refs}/{v}.png' for v in
                                   ('01_front', '00_three_quarter', '03_left', '04_right', '02_back')]}]})
manifest = {'revision': 'vc1-1', 'model': models[0]['url'], 'model_sha256': models[0]['sha256'],
            'default_model': models[0]['id'], 'models': models, 'clips': clips, 'default_clip': 'Standing',
            'feedback': 'feedback/user_feedback.json'}
(view / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print('viewer', [m['id'] for m in models], list(clips))
