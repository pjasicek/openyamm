#!/usr/bin/env python3
"""Rise of Baa (lane L8): a family's review viewer, <project>/review/viewer/, from its row in viewer/families.json.

The page and script are copies of the shared three.js review viewer (mm6_wwf_texpass_claude/review/viewer: what
tools/run_creature_review.py and check_viewer.mjs drive), retitled, with camera focuses fitted to this model. One GLB
per tier skin: each primitive takes that skin's material and the region ramps are baked into its base colour with the
engine's rule (three.js knows neither KHR_materials_variants selection nor openyamm_region_ramps). Before install the
source is the project's export/<stem>.glb ("candidate"); once the row says "installed": true it is the engine copy
assets_source/engine/models/<stem>.glb ("installed").

    rob_review_viewer.py <family id> [...]      (ids from viewer/families.json)
"""
import copy
import os
import hashlib
import io
import json
import re
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[4]
CREATURES = REPO / 'level_generation/creatures'
ROB = CREATURES / 'rise_of_baa'
TEMPLATE = CREATURES / 'mm6_wwf_texpass_claude/review/viewer'
sys.path.insert(0, str(REPO / 'tools'))
from build_actor_lods import read_glb, write_glb  # noqa: E402

LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)
LOOPS = {'Standing', 'Walking', 'Walk2', 'Running', 'Run2', 'Sprint', 'Flight', 'Fly', 'Fidget', 'Idle'}


def atomic_write(path, data):
    """Write bytes or text so a reader (the review page) never sees a half-written file: temp file beside it, then
    os.replace. The manifest is written last, so it only names complete GLBs."""
    path = Path(path)
    tmp = path.with_name(f'.{path.name}.tmp{os.getpid()}')
    if isinstance(data, str):
        tmp.write_text(data)
    else:
        tmp.write_bytes(data)
    os.replace(tmp, path)


def lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def srgb(c):
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055)


def image(doc, binary, tex):
    v = doc['bufferViews'][doc['images'][doc['textures'][tex]['source']]['bufferView']]
    s = v.get('byteOffset', 0)
    return Image.open(io.BytesIO(bytes(binary[s:s + v['byteLength']])))


def ramp(colors, t):
    c = np.array(colors, np.float32)
    x = np.clip(t, 0, 1) * (len(c) - 1)
    i = np.minimum(x.astype(int), len(c) - 2)
    f = (x - i)[..., None]
    return c[i] * (1 - f) + c[i + 1] * f


def bake(base_rgb, mask_img, ramps, factor):
    """fs_model.sc's region step: luminance of the decoded base colour times its factor, then each channel in order
    mixes in its ramp colour (a later channel wins where two overlap)."""
    base = lin(np.asarray(base_rgb, np.float32) / 255) * np.asarray(factor, np.float32)
    m4 = np.asarray(mask_img.convert('RGBA'))
    mask = np.stack([np.asarray(Image.fromarray(m4[..., k]).resize(base.shape[1::-1], Image.Resampling.BILINEAR))
                     for k in range(4)], -1).astype(np.float32) / 255
    lum = base @ LUMA
    out = base.copy()
    for c, reg in enumerate(ramps):
        lo, hi = reg['range']
        out = out * (1 - mask[..., c:c + 1]) + ramp(reg['colors'], (lum - lo) / (hi - lo)) * mask[..., c:c + 1]
    return (np.clip(srgb(out), 0, 1) * 255 + .5).astype(np.uint8)


def accessor(doc, binary, index):
    acc = doc['accessors'][index]
    view = doc['bufferViews'][acc['bufferView']]
    start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    return np.frombuffer(binary, np.float32, count=acc['count'] * 3, offset=start).reshape(-1, 3)


def bake_skin(src_doc, src_bin, skin, out_path):
    names = [v['name'] for v in src_doc['extensions']['KHR_materials_variants']['variants']]
    vi = names.index(skin)
    doc = copy.deepcopy(src_doc)
    binary = bytearray(src_bin)
    for m in doc['meshes']:
        for p in m['primitives']:
            ext = p.pop('extensions', {}).get('KHR_materials_variants')
            if ext:
                p['material'] = next(x['material'] for x in ext['mappings'] if vi in x['variants'])
    doc['extensions'].pop('KHR_materials_variants')
    if not doc['extensions']:
        doc.pop('extensions')
    doc['extensionsUsed'] = [e for e in doc.get('extensionsUsed', []) if e != 'KHR_materials_variants']
    if not doc['extensionsUsed']:
        doc.pop('extensionsUsed')
    used = {p['material'] for m in doc['meshes'] for p in m['primitives']}
    for mi, mat in enumerate(doc['materials']):
        extras = mat.get('extras', {})
        if 'openyamm_region_ramps' not in extras or mi not in used:
            continue
        pbr = mat['pbrMetallicRoughness']
        tex = pbr['baseColorTexture']['index']
        out = bake(image(doc, binary, tex).convert('RGB'), image(doc, binary, extras['openyamm_region_mask']['index']),
                   extras['openyamm_region_ramps'], pbr.get('baseColorFactor', [1, 1, 1, 1])[:3])
        buf = io.BytesIO()
        Image.fromarray(out).save(buf, 'PNG')
        binary.extend(b'\0' * (-len(binary) % 4))
        doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(buf.getvalue())})
        binary.extend(buf.getvalue())
        doc['images'].append({'bufferView': len(doc['bufferViews']) - 1, 'mimeType': 'image/png',
                              'name': f'{skin}_{mat["name"]}_baked'})
        sampler = {'sampler': doc['textures'][tex]['sampler']} if 'sampler' in doc['textures'][tex] else {}
        doc['textures'].append({'source': len(doc['images']) - 1, **sampler})
        pbr['baseColorTexture'] = {'index': len(doc['textures']) - 1}
        pbr.pop('baseColorFactor', None)
    tmp = Path(out_path).with_name(f'.{Path(out_path).name}.tmp{os.getpid()}')
    write_glb(tmp, doc, bytes(binary))
    os.replace(tmp, out_path)


def focuses(doc, binary):
    """Camera focuses [x, y, z, distance] from the bind-pose bounds of the scene's skinned mesh (LOD0)."""
    scene_nodes = set()
    stack = list(doc['scenes'][0]['nodes'])
    while stack:
        n = stack.pop()
        scene_nodes.add(n)
        stack.extend(doc['nodes'][n].get('children', []))
    pts = np.concatenate([accessor(doc, binary, p['attributes']['POSITION'])
                          for n in scene_nodes if 'mesh' in doc['nodes'][n]
                          for p in doc['meshes'][doc['nodes'][n]['mesh']]['primitives']])
    lo, hi = pts.min(0), pts.max(0)
    c = (lo + hi) / 2
    size = float((hi - lo).max())
    h = float(hi[1] - lo[1])
    # the head: the front (+z) quarter of a long body; on an upright one the upper body's middle column in front of
    # the centre (wings and horns spread sideways or behind, so they stay out of the mean)
    long_body = (hi[2] - lo[2]) > 1.5 * h
    if long_body:
        head = pts[pts[:, 2] > hi[2] - 0.25 * (hi[2] - lo[2])].mean(0)
        head_distance = size * 0.6
    else:
        col = pts[(np.abs(pts[:, 0] - c[0]) < 0.08 * size) & (pts[:, 2] > c[2]) & (pts[:, 1] > lo[1] + 0.6 * h)]
        if len(col):
            head = col[col[:, 1] > np.percentile(col[:, 1], 60)].mean(0)
            head_distance = size * 0.8
        else:
            # the head: the body's front quarter (|x| small, the wings out), lifted by the Fly clip's root offset at
            # its first key (the roc hovers 0.26 above its bind pose; the shots are taken in Fly)
            front = pts[(pts[:, 2] > hi[2] - 0.25 * (hi[2] - lo[2])) & (np.abs(pts[:, 0] - c[0]) < 0.08 * size)]
            head = front.mean(0)
            fly = next((a for a in doc.get('animations', []) if a.get('name') == 'Fly'), None)
            for ch in (fly or {}).get('channels', []):
                node = doc['nodes'][ch['target']['node']]
                if ch['target']['path'] == 'translation' and node.get('name') == 'Root':
                    key0 = accessor(doc, binary, fly['samplers'][ch['sampler']]['output'])[0]
                    head = head + (np.asarray(key0) - np.asarray(node.get('translation', [0, 0, 0])))
            head_distance = size * 0.45
    r = lambda v: [round(float(x), 4) for x in v]  # noqa: E731
    return {
        'body': r([c[0], c[1], c[2], size * 2.0]),
        'head': r([head[0], head[1], head[2], head_distance]),
        'arms': r([c[0], lo[1] + 0.6 * h, c[2], size * 1.6]),
        'shoulders': r([c[0], lo[1] + 0.8 * h, c[2], size * 1.9]),
        'skirt': r([c[0], lo[1] + 0.4 * h, c[2], size * 1.3]),
        'feet': r([c[0], lo[1] + 0.12 * h, c[2], size * 1.2]),
    }


def build(row):
    project = CREATURES / row['dir']
    viewer = project / 'review/viewer'
    viewer.mkdir(parents=True, exist_ok=True)
    installed = bool(row.get('installed'))
    src = (REPO / 'assets_source/engine/models' / f'{row["stem"]}.glb') if installed else \
        (project / 'export' / f'{row["stem"]}.glb')
    tag = 'installed' if installed else 'candidate'
    # a family flagged before tiering shows its base model with the base's own skins
    tiers = [{'skin': t['skin'], 'label': t['label']} for t in row['tiers']]
    if row.get('viewer_source'):
        src = REPO / row['viewer_source']
        tag = 'base'
        tiers = [{'skin': s, 'label': label} for s, label in row['viewer_models']]
    doc, binary = read_glb(src)
    title = f'Rise of Baa · {row["name"]} ({row["stem"]}, {tag})'

    html = (TEMPLATE / 'index.html').read_text()
    html = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', html)
    # one line of text under the title: viewer_shots.mjs captures a fixed page rectangle, so a taller header shifts
    # the stage out of the shots
    base_stem = Path(row['base'].split()[0]).stem
    html = re.sub(r'<h1>.*?</h1><p>.*?</p>',
                  f'<h1>{title}</h1><p>{"base model " + src.name + " (not tiered)" if tag == "base" else ("engine copy" if installed else "project export") + " " + row["stem"] + ".glb"}, one model'
                  f' per tier skin (ramps baked); rig and clips of {base_stem}.</p>', html)
    atomic_write(viewer / 'index.html', html)
    js = (TEMPLATE / 'review.js').read_text()
    js = js.replace("'openyamm:mm6_wwf_texpass_claude:notes'", f"'openyamm:{row['dir']}:notes'")
    js = js.replace('MM6 Werewolf (mm6_wwf) texpass', f'Rise of Baa {row["name"]} ({row["stem"]})')
    js = js.replace("creature:'mm8:m480-texpass'", f"creature:'engine:{row['stem']}'")
    js = js.replace('mm8_m480_texpass_claude_frame_feedback.json', f'{row["dir"]}_frame_feedback.json')
    fx = focuses(doc, binary)
    js, n = re.subn(r'const focuses = \{.*?\};', 'const focuses = ' + json.dumps(fx).replace('"', '') + ';', js)
    if n != 1:
        raise SystemExit('focuses line not found in the template review.js')
    atomic_write(viewer / 'review.js', js)

    stale = set(viewer.glob('*.glb'))
    models = []
    for tier in tiers:
        out = viewer / f'{tier["skin"]}_{tag}.glb'
        bake_skin(doc, binary, tier['skin'], out)
        h = hashlib.sha256(out.read_bytes()).hexdigest()
        models.append({'id': f'{tier["skin"]}_{tag}', 'label': f'{tier["label"]} · {tier["skin"]} · {tag}',
                       'url': f'{out.name}?v={h[:12]}', 'sha256': h, 'revision': f'rob-{tag}'})
        print('VIEWER', out.relative_to(REPO), h[:12])
    durations = {}
    for anim in doc['animations']:
        t = 0.0
        for sm in anim['samplers']:
            acc = doc['accessors'][sm['input']]
            t = max(t, float(acc['max'][0]))
        durations[anim['name']] = round(t, 6)
    clips = {name: {'label': name, 'duration': d, 'mode': 'loop' if name in LOOPS else 'once',
                    'provenance': f'base clips of {row["base"]} (unchanged)', 'anchors': []}
             for name, d in durations.items()}
    default_clip = row.get('default_clip') or ('Standing' if 'Standing' in clips else next(iter(clips)))
    manifest = {'revision': f'rob-{tag}', 'creature': row['name'], 'default_model': models[0]['id'],
                'default_clip': default_clip, 'models': models, 'clips': clips, 'issues': [],
                'feedback': 'feedback/user_feedback.json', 'model': models[0]['url'],
                'model_sha256': models[0]['sha256'], 'source_glb': str(src.relative_to(REPO)),
                'source_sha256': hashlib.sha256(src.read_bytes()).hexdigest()}
    atomic_write(viewer / 'manifest.json', json.dumps(manifest, indent=1) + '\n')
    for old in stale - {viewer / m['url'].split('?')[0] for m in models}:
        old.unlink()
    (viewer / 'feedback').mkdir(exist_ok=True)
    fb = viewer / 'feedback/user_feedback.json'
    if not fb.exists():
        fb.write_text(json.dumps({'findings': []}) + '\n')
    print('MANIFEST', row['id'], len(models), 'models,', len(clips), 'clips, focuses', fx['body'])


def main():
    rows = {r['id']: r for r in json.loads((ROB / 'viewer/families.json').read_text())['families']}
    for fid in sys.argv[1:]:
        pending = CREATURES / f'rob_{fid}_claude' / 'work' / 'row.json'
        if fid not in rows and pending.exists():  # a candidate not yet published (publish_row.py)
            rows[fid] = json.loads(pending.read_text())
    for fid in sys.argv[1:]:
        build(rows[fid])


if __name__ == '__main__':
    main()
