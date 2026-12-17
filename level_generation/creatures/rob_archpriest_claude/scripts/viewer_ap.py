#!/usr/bin/env python3
"""Review viewer for the Archpriest (after mm6_gua_rebuild_claude/scripts/viewer_gua.py and viewer_manifest.py, no attachment):
per tier a LOD0-only GLB with the region ramps baked into the base colour by the engine rule
(mm7_m274_texpass_claude/scripts/viewer_variants.py), then review/viewer/manifest.json. index.html and review.js are the
guard viewer's. Usage (gltf venv python): viewer_ap.py <runtime glb> <tag> <revision>"""
import copy, hashlib, io, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parents[1]; REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / 'tools'))
from build_actor_lods import read_glb, write_glb  # noqa: E402
sys.path.insert(0, str(HERE.parent / 'mm7_m274_texpass_claude/scripts'))
from viewer_variants import bake, image  # noqa: E402
V = HERE / 'review/viewer'; V.mkdir(parents=True, exist_ok=True)
src, tag, rev = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
bdoc, bbin = read_glb(src)
TIERS = {'ap_a': 'Archpriest A (rows 657, 661: the masters)', 'ap_b': 'Archpriest B (row 662: bronze wings, cream gown)',
         'ap_c': 'Archpriest C (row 663: ash-gold wings, silver hair)'}
SRC = {'Standing': 'EBORA stand x2 + wing breathing', 'Walking': 'EBORA walk + wing sway', 'Running': 'EBORA run',
       'Fidget': 'EBORA fidget1 + wing lift', 'AttackMelee': 'EBORA Castspell x0.85 + wing spread and sweep',
       'AttackRanged': 'EBORA Castspell + wing spread and sweep (impact 0.6 s)', 'Hit': 'EBORA wince1 + wing jolt',
       'Death': 'EBORA die2 + wings laid flat (solved)', 'Dead': 'die2 end pose'}
variants = [v['name'] for v in bdoc['extensions']['KHR_materials_variants']['variants']]
models = []
for vi, variant in enumerate(variants):
    doc = copy.deepcopy(bdoc); binary = bytearray(bbin)
    for node in doc['nodes']:
        if 'mesh' in node and any(k in doc['meshes'][node['mesh']].get('name', '') for k in ('LOD', 'Shadow')): node.pop('mesh')
    for m in doc['meshes']:
        for p in m['primitives']:
            ext = p.pop('extensions', {}).get('KHR_materials_variants')
            if ext: p['material'] = next(x['material'] for x in ext['mappings'] if vi in x['variants'])
    doc.pop('extensions'); doc['extensionsUsed'] = [e for e in doc['extensionsUsed'] if e != 'KHR_materials_variants']
    for mi, mat in enumerate(doc['materials']):
        extras = mat.get('extras', {})
        used = any(p.get('material') == mi for nd in doc['nodes'] if 'mesh' in nd for p in doc['meshes'][nd['mesh']]['primitives'])
        if 'openyamm_region_ramps' not in extras or not used: continue
        tex = mat['pbrMetallicRoughness']['baseColorTexture']['index']
        out = bake(image(doc, binary, tex).convert('RGB'), image(doc, binary, extras['openyamm_region_mask']['index']), extras['openyamm_region_ramps'])
        buf = io.BytesIO(); Image.fromarray(out).save(buf, 'PNG'); binary.extend(b'\0' * (-len(binary) % 4))
        doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(buf.getvalue())}); binary.extend(buf.getvalue())
        doc['images'].append({'bufferView': len(doc['bufferViews']) - 1, 'mimeType': 'image/png', 'name': f'{variant}_baked'})
        doc['textures'].append({'source': len(doc['images']) - 1}); mat['pbrMetallicRoughness']['baseColorTexture'] = {'index': len(doc['textures']) - 1}
    doc['buffers'][0]['byteLength'] = len(binary)
    out = V / f'{variant}_{tag}.glb'; write_glb(out, doc, bytes(binary))
    h = hashlib.sha256(out.read_bytes()).hexdigest()
    models.append({'id': f'{variant}_{tag}', 'label': f'{TIERS.get(variant, variant)} · {tag}', 'url': f'{out.name}?v={h[:12]}',
                   'sha256': h, 'revision': rev})
    print('VIEWER', out.name)
clips = {}
for anim in bdoc['animations']:
    n = anim['name']
    import struct
    d = 0.0
    for s in anim['samplers']:
        a = bdoc['accessors'][s['input']]; d = max(d, float(a['max'][0]))
    clips[n] = {'label': n, 'duration': d, 'mode': 'loop' if n in ('Standing', 'Walking', 'Running', 'Dead') else 'once',
                'provenance': SRC.get(n, ''), 'anchors': []}
man = {'revision': rev, 'default_model': models[0]['id'], 'default_clip': 'Standing', 'models': models, 'clips': clips, 'issues': [],
       'feedback': 'feedback/user_feedback.json', 'model': models[0]['url'], 'model_sha256': models[0]['sha256']}
(V / 'manifest.json').write_text(json.dumps(man, indent=1) + '\n'); print('MANIFEST', tag, len(models), list(clips))
