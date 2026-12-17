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
import subprocess
import sys
import tempfile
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
    # a one-tier model without material variants (row skin "default", lane L5's Fallen Angel and Blooddrinker) keeps
    # its materials as they are
    variants = src_doc.get('extensions', {}).get('KHR_materials_variants')
    names = [v['name'] for v in variants['variants']] if variants else []
    vi = names.index(skin) if variants else -1
    doc = copy.deepcopy(src_doc)
    binary = bytearray(src_bin)
    for m in doc['meshes']:
        for p in m['primitives']:
            ext = p.pop('extensions', {}).get('KHR_materials_variants')
            if ext:
                p['material'] = next(x['material'] for x in ext['mappings'] if vi in x['variants'])
    if variants:
        doc['extensions'].pop('KHR_materials_variants')
    if 'extensions' in doc and not doc['extensions']:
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
        base = image(doc, binary, tex)
        factor = pbr.pop('baseColorFactor', [1, 1, 1, 1])
        out = bake(base.convert('RGB'), image(doc, binary, extras['openyamm_region_mask']['index']),
                   extras['openyamm_region_ramps'], factor[:3])
        # Ramps change only RGB. Some tiers hide entire parts with a zero alpha factor.
        baked = Image.fromarray(out)
        if mat.get('alphaMode', 'OPAQUE') != 'OPAQUE':
            if 'A' in base.getbands():
                baked.putalpha(base.getchannel('A'))
            if factor[3] != 1:
                pbr['baseColorFactor'] = [1, 1, 1, factor[3]]
        buf = io.BytesIO()
        baked.save(buf, 'PNG')
        binary.extend(b'\0' * (-len(binary) % 4))
        doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(buf.getvalue())})
        binary.extend(buf.getvalue())
        doc['images'].append({'bufferView': len(doc['bufferViews']) - 1, 'mimeType': 'image/png',
                              'name': f'{skin}_{mat["name"]}_baked'})
        sampler = {'sampler': doc['textures'][tex]['sampler']} if 'sampler' in doc['textures'][tex] else {}
        doc['textures'].append({'source': len(doc['images']) - 1, **sampler})
        pbr['baseColorTexture'] = {'index': len(doc['textures']) - 1}
    tmp = Path(out_path).with_name(f'.{Path(out_path).name}.tmp{os.getpid()}')
    write_glb(tmp, doc, bytes(binary))
    os.replace(tmp, out_path)


TYPES = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
COMPONENTS = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def read_accessor(doc, binary, index):
    a = doc['accessors'][index]
    view = doc['bufferViews'][a['bufferView']]
    n = COMPONENTS[a['type']]
    dt = np.dtype(TYPES[a['componentType']])
    arr = np.frombuffer(binary, dt, count=a['count'] * n, offset=view.get('byteOffset', 0) + a.get('byteOffset', 0))
    return arr.reshape(a['count'], n) if n > 1 else arr


def add_accessor(doc, binary, arr, ctype, typ, target):
    data = np.ascontiguousarray(arr).tobytes()
    binary.extend(b'\0' * (-len(binary) % 4))
    doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(data), 'target': target})
    binary.extend(data)
    a = {'bufferView': len(doc['bufferViews']) - 1, 'componentType': ctype, 'count': len(arr), 'type': typ}
    if typ == 'VEC3':
        a['min'] = arr.min(0).tolist()
        a['max'] = arr.max(0).tolist()
    doc['accessors'].append(a)
    return len(doc['accessors']) - 1


def add_texture(doc, binary, src_doc, src_bin, tex):
    data = image(src_doc, src_bin, tex)
    buf = io.BytesIO()
    data.save(buf, 'PNG')
    binary.extend(b'\0' * (-len(binary) % 4))
    doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(buf.getvalue())})
    binary.extend(buf.getvalue())
    doc['images'].append({'bufferView': len(doc['bufferViews']) - 1, 'mimeType': 'image/png', 'name': f'prop_{tex}'})
    doc['textures'].append({'source': len(doc['images']) - 1})
    return len(doc['textures']) - 1


def attach_prop(glb_path, prop_path, joint):
    """Show a held prop (an actors.yml attachment) in a viewer GLB: the prop's first mesh (LOD0), authored in the
    joint's space, becomes extra primitives of the skinned LOD0 mesh, rigid on that joint (vertices taken through the
    joint's bind matrix into skin space), as rob_soldier_claude/scripts/viewer_rob.py does."""
    doc, raw = read_glb(glb_path)
    raw = bytes(raw)
    binary = bytearray(raw)  # grows; numpy views are taken on raw only (a view would pin the bytearray's size)
    pdoc, pbin = read_glb(prop_path)
    pbin = bytes(pbin)
    names = [n.get('name') for n in doc['nodes']]
    skin = doc['skins'][0]
    ji = [names[k] for k in skin['joints']].index(joint)
    ibm = read_accessor(doc, raw, skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    m = np.linalg.inv(ibm[ji].astype(np.float64))
    lod0 = next(nd['mesh'] for nd in doc['nodes'] if 'mesh' in nd and 'skin' in nd
                and not any(k in doc['meshes'][nd['mesh']].get('name', '') for k in ('LOD', 'Shadow')))
    for prim in pdoc['meshes'][0]['primitives']:
        pos = read_accessor(pdoc, pbin, prim['attributes']['POSITION']).astype(np.float64)
        nrm = read_accessor(pdoc, pbin, prim['attributes']['NORMAL']).astype(np.float64)
        uv = read_accessor(pdoc, pbin, prim['attributes']['TEXCOORD_0']).astype(np.float32)
        idx = read_accessor(pdoc, pbin, prim['indices']).astype(np.uint32)
        pw = pos @ m[:3, :3].T + m[:3, 3]
        nw = nrm @ m[:3, :3].T
        nw /= np.linalg.norm(nw, axis=1, keepdims=True)
        mat = copy.deepcopy(pdoc['materials'][prim.get('material', 0)])
        pbr = mat.setdefault('pbrMetallicRoughness', {})
        for key in ('baseColorTexture', 'metallicRoughnessTexture'):
            if key in pbr:
                pbr[key] = {'index': add_texture(doc, binary, pdoc, pbin, pbr[key]['index'])}
        if 'normalTexture' in mat:
            mat['normalTexture'] = {'index': add_texture(doc, binary, pdoc, pbin, mat['normalTexture']['index'])}
        # A retained emissiveFactor without its mask makes the whole wand glow.
        if 'emissiveTexture' in mat:
            emission = mat['emissiveTexture']
            emission['index'] = add_texture(doc, binary, pdoc, pbin, emission['index'])
        mat.pop('occlusionTexture', None)
        mat.pop('extras', None)
        mat.pop('extensions', None)
        mat['name'] = f'{Path(prop_path).stem}_viewer'
        doc['materials'].append(mat)
        count = len(pw)
        doc['meshes'][lod0]['primitives'].append({'attributes': {
            'POSITION': add_accessor(doc, binary, pw.astype(np.float32), 5126, 'VEC3', 34962),
            'NORMAL': add_accessor(doc, binary, nw.astype(np.float32), 5126, 'VEC3', 34962),
            'TEXCOORD_0': add_accessor(doc, binary, uv, 5126, 'VEC2', 34962),
            'JOINTS_0': add_accessor(doc, binary, np.tile(np.array([ji, 0, 0, 0], np.uint16), (count, 1)), 5123,
                                     'VEC4', 34962),
            'WEIGHTS_0': add_accessor(doc, binary, np.tile(np.array([1, 0, 0, 0], np.float32), (count, 1)), 5126,
                                      'VEC4', 34962)},
            'indices': add_accessor(doc, binary, idx.ravel(), 5125, 'SCALAR', 34963),
            'material': len(doc['materials']) - 1})
    doc['buffers'][0]['byteLength'] = len(binary)
    tmp = Path(glb_path).with_name(f'.{Path(glb_path).name}.tmp{os.getpid()}')
    write_glb(tmp, doc, bytes(binary))
    os.replace(tmp, glb_path)


def focuses(doc, binary, head_lift=None):
    """Camera focuses [x, y, z, distance] from the bind-pose bounds of the scene's skinned mesh (LOD0); head_lift
    [clip, root node] adds that clip's first root offset to the head (a hovering Fly clip)."""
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
        else:  # nothing above the middle in the centre column (a bird with spread wings): the body's front quarter
            head = pts[(pts[:, 2] > hi[2] - 0.25 * (hi[2] - lo[2])) & (np.abs(pts[:, 0] - c[0]) < 0.08 * size)].mean(0)
            head_distance = size * 0.45
    lift = np.zeros(3)
    if head_lift:
        clip = next((a for a in doc.get('animations', []) if a.get('name') == head_lift[0]), None)
        for ch in (clip or {}).get('channels', []):
            node = doc['nodes'][ch['target']['node']]
            if ch['target']['path'] == 'translation' and node.get('name') == head_lift[1]:
                key0 = accessor(doc, binary, clip['samplers'][ch['sampler']]['output'])[0]
                lift = np.asarray(key0, np.float64) - np.asarray(node.get('translation', [0, 0, 0]), np.float64)
    # every focus follows the hovering root (head_lift), not only the head: MM9's dragonfly hovers 0.85 above its bind
    # pose in every clip, and an unlifted body focus framed only its tail
    r = lambda v, d: [round(float(x), 4) for x in (np.asarray(v, np.float64) + lift)] + [round(float(d), 4)]  # noqa: E731
    return {
        'body': r(c, size * 2.0),
        'head': r(head, head_distance),
        'arms': r([c[0], lo[1] + 0.6 * h, c[2]], size * 1.6),
        'shoulders': r([c[0], lo[1] + 0.8 * h, c[2]], size * 1.9),
        'skirt': r([c[0], lo[1] + 0.4 * h, c[2]], size * 1.3),
        'feet': r([c[0], lo[1] + 0.12 * h, c[2]], size * 1.2),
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
    # a tier may name its own model ("stem", e.g. the Plague Zombie's rob_plague_zombie, with the family's clip names;
    # "export": its project export before install) and a held prop ("prop": [GLB path from the repo root, joint])
    tiers = row['tiers']
    if row.get('viewer_source'):
        src = REPO / row['viewer_source']
        tag = 'base'
        tiers = [{'skin': s, 'label': label} for s, label in row['viewer_models']]
    if row["id"] == "executioner" and tag != "base":
        # Scythe is an animated socket outside the skin. Use the family's socket baker for the preview.
        with tempfile.TemporaryDirectory() as tmp:
            body = Path(tmp) / src.name
            subprocess.run([sys.executable, project / "scripts/bake_prop_ex.py", src,
                            src.with_name("rob_executioner_scythe.glb"), "Scythe", body], check=True)
            doc, binary = read_glb(body)
    else:
        doc, binary = read_glb(src)
    title = f'Rise of Baa · {row["name"]} ({row["stem"]}, {tag})'

    html = (TEMPLATE / 'index.html').read_text()
    # the template's vendor paths climb out of <project>/review/viewer; a nested project dir (the imp's
    # rob_imp_claude/n) climbs one level more per extra part (F2, 2026-12-12: its installed viewer found no three.js)
    html = html.replace('"../../../', '"' + '../' * (2 + len(Path(row['dir']).parts)))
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
    # A separately skinned head can move outside its bind-pose sphere. Keep it visible in close-ups.
    load = 'model=gltf.scene;'
    if js.count(load) != 1:
        raise SystemExit('model load line not found in the template review.js')
    js = js.replace(load, load + 'model.traverse(o=>{if(o.isSkinnedMesh)o.frustumCulled=false;});')
    # a row may give its own focuses (centre x, y, z, distance) where the bounding-box guess fails: the Water spirit's
    # long curled tail puts the box centre far from the body and leaves no points for the head
    fx = row.get('viewer_focuses') or focuses(doc, binary, row.get('head_lift'))
    js, n = re.subn(r'const focuses = \{.*?\};', 'const focuses = ' + json.dumps(fx).replace('"', '') + ';', js)
    if n != 1:
        raise SystemExit('focuses line not found in the template review.js')
    atomic_write(viewer / 'review.js', js)

    stale = set(viewer.glob('*.glb'))
    models = []
    for tier in tiers:
        out = viewer / f'{tier["skin"]}_{tag}.glb'
        if tier.get('stem') and tag != 'base':
            tsrc = (REPO / 'assets_source/engine/models' / f'{tier["stem"]}.glb') if installed else \
                (REPO / tier['export'])
            tdoc, tbin = read_glb(tsrc)
            bake_skin(tdoc, tbin, tier['skin'], out)
        else:
            bake_skin(doc, binary, tier['skin'], out)
        if tag != 'base':
            for path, joint in ([tier['prop']] if 'prop' in tier else tier.get('props', [])):
                attach_prop(out, REPO / path, joint)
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
