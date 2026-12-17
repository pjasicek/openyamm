#!/usr/bin/env python3
"""rob_soldier review viewer (review/viewer/): the Rise of Baa family viewer page (rise_of_baa/scripts/rob_review_viewer.py:
template, focuses, manifest) with this family's own viewer GLBs: per tier skin, LOD0 only, region ramps baked into the
base colour by the engine rule, and the tier's weapon attachment added as a primitive rigid on Xbase (its vertices
taken from Xbase's bind frame into the skin space), after mm6_gua_rebuild_claude/scripts/viewer_gua.py.

Usage: viewer_rob.py <body glb> <tier>=<prop glb> [...]   e.g. c=base/mm6_gua_halberd.glb a=props/rob_soldier_spear.glb
Only the tiers given are shown. Prefix the body with --comparison to build review/viewer_comparison
using the existing page and a separate manifest."""
import copy
import shutil
import hashlib
import io
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / 'tools'))
sys.path.insert(0, str(HERE.parent / 'rise_of_baa' / 'scripts'))
from build_actor_lods import read_glb, write_glb  # noqa: E402
import rob_review_viewer as RRV  # noqa: E402

LABELS = {'a': 'Soldier of Baa (703, xm1205)', 'b': 'Guard of Baa (704, xm1206)', 'c': 'Lieutenant of Baa (705, xm1207)'}
comparison = sys.argv[1] == '--comparison'
args = sys.argv[2:] if comparison else sys.argv[1:]
body = Path(args[0])
props = dict(a.split('=', 1) for a in args[1:])
TY = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def acc(doc, binary, i):
    a = doc['accessors'][i]
    v = doc['bufferViews'][a['bufferView']]
    off = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    n = NC[a['type']]
    dt = np.dtype(TY[a['componentType']])
    arr = np.frombuffer(bytes(binary[off:off + a['count'] * n * dt.itemsize]), dt)
    return arr.reshape(a['count'], n) if n > 1 else arr


def add(doc, binary, arr, ctype, typ, target=None):
    data = np.ascontiguousarray(arr).tobytes()
    binary.extend(b'\0' * (-len(binary) % 4))
    bv = {'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(data)}
    if target:
        bv['target'] = target
    doc['bufferViews'].append(bv)
    binary.extend(data)
    a = {'bufferView': len(doc['bufferViews']) - 1, 'componentType': ctype, 'count': len(arr), 'type': typ}
    if typ == 'VEC3' and ctype == 5126:
        a['min'] = arr.min(0).tolist()
        a['max'] = arr.max(0).tolist()
    doc['accessors'].append(a)
    return len(doc['accessors']) - 1


def add_png(doc, binary, img, name):
    buf = io.BytesIO()
    img.save(buf, 'PNG')
    binary.extend(b'\0' * (-len(binary) % 4))
    doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(buf.getvalue())})
    binary.extend(buf.getvalue())
    doc['images'].append({'bufferView': len(doc['bufferViews']) - 1, 'mimeType': 'image/png', 'name': name})
    doc['textures'].append({'source': len(doc['images']) - 1})
    return len(doc['textures']) - 1


bdoc, bbin = read_glb(body)
names = [n.get('name') for n in bdoc['nodes']]
skin = bdoc['skins'][0]
jn = [names[k] for k in skin['joints']]
ji = jn.index('Xbase')
IBM = acc(bdoc, bbin, skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
M = np.linalg.inv(IBM[ji].astype(float))
variants = [v['name'] for v in bdoc['extensions']['KHR_materials_variants']['variants']]
row = {'id': 'soldier', 'name': 'Soldier, Guard, Lieutenant of Baa', 'dir': HERE.name, 'stem': 'rob_soldier',
       'base': 'worlds/mm6/models/mm6_gua.glb (MM6 Guard, MM9-rig rebuild)',
       'installed': body.resolve().parent == REPO / 'assets_source/engine/models',  # the engine copy: "installed"
       'default_clip': 'Standing', 'tiers': [{'skin': f'rob_soldier_{t}', 'label': LABELS[t]} for t in props]}
V = HERE / 'review' / 'viewer'
if comparison:
    dest = HERE / 'review/viewer_comparison'
    (dest / 'feedback').mkdir(parents=True, exist_ok=True)
    for name in ['index.html', 'review.js', 'manifest.json', 'feedback/user_feedback.json']:
        shutil.copyfile(V / name, dest / name)
    V = dest
else:
    RRV.build(row)
# head and feet focuses measured on the Standing shots (the bind-pose estimate aims above the helmet)
js = (V / 'review.js').read_text()
if comparison and 'frustumCulled=false' not in js:
    js = js.replace('model=gltf.scene;', 'model=gltf.scene;model.traverse(o=>{if(o.isSkinnedMesh)o.frustumCulled=false;});')
js = re.sub(r'head: \[[^\]]*\]', 'head: [0.0, 1.56, 0.03, 0.95]', js)
js = re.sub(r'feet: \[[^\]]*\]', 'feet: [0.0, 0.2, 0.0, 1.3]', js)
(V / 'review.js').write_text(js)
manifest = json.loads((V / 'manifest.json').read_text())
if comparison:
    manifest['revision'] = body.stem
    manifest['models'] = [dict(id=f'rob_soldier_{t}_{body.stem}', label=LABELS[t], revision=body.stem,
                               url=f'{body.stem}_{t}.glb') for t in props]
    manifest['default_model'] = manifest['models'][0]['id']
# RRV.build lists the clips of export/rob_soldier.glb; a body with extra clips (the tier A thrust) adds its own
for anim in bdoc.get('animations', []):
    if anim['name'] not in manifest['clips']:
        dur = max(float(acc(bdoc, bbin, s['input']).max()) for s in anim['samplers'])
        manifest['clips'][anim['name']] = {'label': anim['name'], 'duration': round(dur, 6), 'mode': 'once',
                                           'provenance': f'{body.name} (new clip)', 'anchors': []}
for model in manifest['models']:
    t = model['id'].split('_')[2]
    vi = variants.index(f'rob_soldier_{t}')
    hdoc, hbin = read_glb(HERE / props[t])
    doc = copy.deepcopy(bdoc)
    binary = bytearray(bbin)
    for node in doc['nodes']:
        if 'mesh' in node and any(k in doc['meshes'][node['mesh']].get('name', '') for k in ('LOD', 'Shadow')):
            node.pop('mesh')
    for m in doc['meshes']:
        for p in m['primitives']:
            ext = p.pop('extensions', {}).get('KHR_materials_variants')
            if ext:
                p['material'] = next(x['material'] for x in ext['mappings'] if vi in x['variants'])
    doc['extensions'].pop('KHR_materials_variants')
    if not doc['extensions']:
        doc.pop('extensions')
    doc['extensionsUsed'] = [e for e in doc['extensionsUsed'] if e != 'KHR_materials_variants']
    used = {p['material'] for nd in doc['nodes'] if 'mesh' in nd for p in doc['meshes'][nd['mesh']]['primitives']}
    for mi, mat in enumerate(doc['materials']):
        extras = mat.get('extras', {})
        if 'openyamm_region_ramps' not in extras or mi not in used:
            continue
        tex = mat['pbrMetallicRoughness']['baseColorTexture']['index']
        out = RRV.bake(RRV.image(doc, binary, tex).convert('RGB'), RRV.image(doc, binary, extras['openyamm_region_mask']['index']),
                       extras['openyamm_region_ramps'], mat['pbrMetallicRoughness'].get('baseColorFactor', [1, 1, 1, 1])[:3])
        mat['pbrMetallicRoughness']['baseColorTexture'] = {'index': add_png(doc, binary, Image.fromarray(out), f'{t}_{mat["name"]}_baked')}
    # prop: first mesh, every primitive, the tier's variant material (ramps baked)
    lod0 = next(nd['mesh'] for nd in doc['nodes'] if 'mesh' in nd and 'skin' in nd)
    for hp in hdoc['meshes'][0]['primitives']:
        HP = acc(hdoc, hbin, hp['attributes']['POSITION']).astype(float)
        HN = acc(hdoc, hbin, hp['attributes']['NORMAL']).astype(float)
        HUV = acc(hdoc, hbin, hp['attributes']['TEXCOORD_0']).astype(np.float32)
        HI = acc(hdoc, hbin, hp['indices']).astype(np.uint32)
        Pw = HP @ M[:3, :3].T + M[:3, 3]
        Nw = HN @ M[:3, :3].T
        Nw /= np.linalg.norm(Nw, axis=1, keepdims=True)
        hvar = hp.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])
        pvar = [v['name'] for v in hdoc.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])]
        pvi = min(vi, len(pvar) - 1) if pvar else 0
        hm = copy.deepcopy(hdoc['materials'][next((x['material'] for x in hvar if pvi in x['variants']), hp.get('material', 0))])
        ex = hm.get('extras', {})
        col = RRV.image(hdoc, hbin, hm['pbrMetallicRoughness']['baseColorTexture']['index']).convert('RGB')
        if 'openyamm_region_ramps' in ex:
            col = Image.fromarray(RRV.bake(col, RRV.image(hdoc, hbin, ex['openyamm_region_mask']['index']),
                                           ex['openyamm_region_ramps'], [1, 1, 1]))
        hm['pbrMetallicRoughness']['baseColorTexture'] = {'index': add_png(doc, binary, col, f'prop_base_{t}')}
        if 'metallicRoughnessTexture' in hm['pbrMetallicRoughness']:
            hm['pbrMetallicRoughness']['metallicRoughnessTexture'] = {'index': add_png(doc, binary, RRV.image(
                hdoc, hbin, hm['pbrMetallicRoughness']['metallicRoughnessTexture']['index']), f'prop_mr_{t}')}
        if 'normalTexture' in hm:
            hm['normalTexture'] = {'index': add_png(doc, binary, RRV.image(hdoc, hbin, hm['normalTexture']['index']), f'prop_n_{t}')}
        hm.pop('extras', None)
        hm['name'] = 'Prop_viewer'
        doc['materials'].append(hm)
        prim = {'attributes': {
            'POSITION': add(doc, binary, Pw.astype(np.float32), 5126, 'VEC3', 34962),
            'NORMAL': add(doc, binary, Nw.astype(np.float32), 5126, 'VEC3', 34962),
            'TEXCOORD_0': add(doc, binary, HUV, 5126, 'VEC2', 34962),
            'JOINTS_0': add(doc, binary, np.tile(np.array([ji, 0, 0, 0], np.uint16), (len(Pw), 1)), 5123, 'VEC4', 34962),
            'WEIGHTS_0': add(doc, binary, np.tile(np.array([1, 0, 0, 0], np.float32), (len(Pw), 1)), 5126, 'VEC4', 34962)},
            'indices': add(doc, binary, HI.ravel(), 5125, 'SCALAR', 34963), 'material': len(doc['materials']) - 1}
        doc['meshes'][lod0]['primitives'].append(prim)
    doc['buffers'][0]['byteLength'] = len(binary)
    out = V / model['url'].split('?')[0]
    write_glb(out, doc, bytes(binary))
    h = hashlib.sha256(out.read_bytes()).hexdigest()
    model['sha256'] = h
    model['url'] = f'{out.name}?v={h[:12]}'
    model['label'] += f' · {Path(props[t]).stem}'
    print('VIEWER', out.name, h[:12], 'prop', props[t])
manifest['model'] = manifest['models'][0]['url']
manifest['model_sha256'] = manifest['models'][0]['sha256']
(V / 'manifest.json').write_text(json.dumps(manifest, indent=1) + '\n')
print('MANIFEST', [m['id'] for m in manifest['models']])
