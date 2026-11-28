#!/usr/bin/env python3
"""review/viewer/manifest.json for a texture pass: every review/viewer/<variant>_<tag>.glb of the given tags, in tag
order per tier; clips (name, duration) from each model; camera focuses from the LOD0 bind pose (body, head from the
head faces, arms/hands, feet). Usage: tp_viewer_manifest.py <default model id> <tag>[=label] ..."""
import hashlib
import json
import sys

import numpy as np

import tp_common as C

cfg = C.config()
V = C.PROJECT / 'review/viewer'
default = sys.argv[1]
tags = [a.split('=', 1) if '=' in a else (a, a) for a in sys.argv[2:]]
variants = []
for path in [C.before_glb(cfg)] + sorted(set((C.PROJECT / 'work' / 'before_texpass').glob('*.glb')) - {C.before_glb(cfg)}):
    other = C.Glb(path).doc
    variants += [v['name'] for v in other.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])
                 if v['name'] not in variants]
variants = variants or ['base']
for tag, _ in tags:
    variants.extend(path.name[:-len(f'_{tag}.glb')] for path in sorted(V.glob(f'*_{tag}.glb'))
                    if path.name[:-len(f'_{tag}.glb')] not in variants)
ONCE = ('Attack', 'Hit', 'Death', 'Cast', 'Shoot', 'Dead')


def model_clips(path):
    body = C.Glb(path)
    clips = {}
    for animation in body.doc.get('animations', []):
        name = animation['name']
        duration = max(float(body.accessor(s['input']).max()) for s in animation['samplers'])
        clips[name] = {'label': name, 'duration': duration, 'mode': 'once' if name.split('_')[-1].startswith(ONCE) else 'loop',
                       'anchors': [], 'provenance': 'Hesper runtime clip'}
    return clips


models = []
for tier in variants:
    for tag, label in tags:
        f = V / f'{tier}_{tag}.glb'
        if not f.exists():
            continue
        h = hashlib.sha256(f.read_bytes()).hexdigest()
        models.append({'id': f'{tier}_{tag}', 'label': f'{tier} · {label}', 'url': f'{f.name}?v={h[:12]}',
                       'sha256': h, 'revision': 'Hesper hive', 'clips': model_clips(f)})
d = np.load(C.lod0_path())
pos = d['pos']
lo, hi = pos.min(0), pos.max(0)
size = float((hi - lo).max())
centre = (lo + hi) / 2
hv = np.unique(d['tri'][d['head_face']])
head = pos[hv].mean(0) if len(hv) else np.array([centre[0], hi[1] - 0.1 * size, centre[2]])
hand = d['g_Hands'] > 0.5 if 'g_Hands' in d.files else None
hands = pos[hand].mean(0) if hand is not None and hand.any() else centre
focuses = {'body': [float(centre[0]), float(centre[1]), float(centre[2]), 2.2 * size],
           'head': [float(head[0]), float(head[1]), float(head[2]), 0.45 * size],
           'arms': [float(hands[0]), float(hands[1]), float(hands[2]), 0.9 * size],
           'shoulders': [float(centre[0]), float(lo[1] + 0.8 * (hi[1] - lo[1])), float(centre[2]), 1.0 * size],
           'skirt': [float(centre[0]), float(lo[1] + 0.45 * (hi[1] - lo[1])), float(centre[2]), 1.0 * size],
           'feet': [float(centre[0]), float(lo[1] + 0.1 * (hi[1] - lo[1])), float(centre[2]), 0.8 * size]}
pick = next(m for m in models if m['id'] == default)
clips = pick['clips']
manifest = {'revision': 'Hesper hive', 'creature': f"{cfg['world']}:{cfg['stem']}", 'default_model': default,
            'default_clip': next((name for name in ('Standing', 'Overseer_Flight') if name in clips), next(iter(clips))),
            'models': models,
            'clips': clips, 'issues': [], 'feedback': 'feedback/user_feedback.json', 'model': pick['url'],
            'model_sha256': pick['sha256'], 'focuses': focuses}
(V / 'manifest.json').write_text(json.dumps(manifest, indent=1) + '\n')
feedback = V / manifest['feedback']
if not feedback.exists():
    feedback.parent.mkdir(exist_ok=True)
    feedback.write_text('{"findings": []}\n')
print('MANIFEST', len(models), 'models', 'focuses', json.dumps(focuses))
