"""Publish bound Hesper bodies, skins, socket gear and clips in the interactive creature viewer.

Usage: python3 review_actors.py hh_kreegan_claude | hh_ashkite_claude | hh_hound_claude
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys

import yaml

REPO = Path(__file__).resolve().parents[4]
CREATURES = REPO / 'level_generation/creatures'
sys.path.insert(0, str(CREATURES / 'hh_kreegan_claude/scripts'))
from glb import Glb
from tp_viewer_variants import export_variants


def main():
    project = CREATURES / sys.argv[1]
    viewer = project / 'review/viewer'
    viewer.mkdir(parents=True, exist_ok=True)
    source = CREATURES / 'hh_overseer_claude/viewer'
    shutil.copyfile(source / 'review.js', viewer / 'review.js')
    title = {'hh_kreegan_claude': 'Kreegan Drudge and Trooper', 'hh_hound_claude': 'Hellhounds and Cerberus',
             'hh_ashkite_claude': 'Glassfall Ashkites'}[project.name]
    html = (source / 'index.html').read_text().replace('Hesper Overseer and Kennelmaster Vharg', title).replace('Hesper Overseer and Vharg', title)
    (viewer / 'index.html').write_text(html)
    feedback = viewer / 'feedback/user_feedback.json'
    if not feedback.exists():
        feedback.parent.mkdir(exist_ok=True)
        feedback.write_text('{"findings": []}\n')
    bindings = yaml.safe_load((project / 'binding.yml').read_text())
    rows = bindings['actors'] if isinstance(bindings, dict) else bindings
    models = []
    for row in rows:
        model = project / 'export' / Path(row['model']).name
        tag = model.stem.removeprefix('hh_')
        skin = row['skin']
        variant = viewer / f'{skin}_{tag}.glb'
        if not variant.exists() or variant.stat().st_mtime_ns < model.stat().st_mtime_ns:
            export_variants(model, tag, viewer)
        body = Glb(variant)
        clips = {}
        for animation in body.doc['animations']:
            name = animation['name']
            duration = max(float(body.accessor(sample['input']).max()) for sample in animation['samplers'])
            plays_once = any(role in name for role in ('Attack', 'Claw', 'Bite', 'Pounce', 'Sting', 'Hit', 'Death', 'Dead', 'Cast'))
            clips[name] = {'label': name, 'duration': duration, 'anchors': [], 'mode': 'once' if plays_once else 'loop'}
        mesh = next(n['mesh'] for n in body.doc['nodes'] if 'mesh' in n)
        positions = body.accessor(body.doc['meshes'][mesh]['primitives'][0]['attributes']['POSITION'])
        low, high = positions.min(axis=0), positions.max(axis=0)
        focus = [*((low + high) / 2).tolist(), 1.7 * float(max(high - low))]
        digest = hashlib.sha256(variant.read_bytes()).hexdigest()
        attachments = []
        for part in row.get('attachments', []):
            path = project / 'export' / Path(part['model']).name
            if not path.is_file():
                raise FileNotFoundError(path)
            attachments.append({'node': part['node'], 'url': os.path.relpath(path, viewer)})
        models.append({'id': skin, 'label': row['descriptor'].removeprefix('HH '), 'url': f'{variant.name}?v={digest[:12]}',
                       'sha256': digest, 'revision': 'hesper-slice-1', 'clips': clips, 'default_clip': row['clips']['standing'],
                       'focuses': {'body': focus}, 'attachments': attachments})
    first = models[0]
    manifest = {'creature': title, 'default_model': first['id'], 'default_clip': first['default_clip'],
                'revision': 'hesper-slice-1', 'model': first['url'], 'model_sha256': first['sha256'],
                'feedback': 'feedback/user_feedback.json', 'models': models, 'clips': first['clips'], 'issues': [],
                'focuses': first['focuses']}
    (viewer / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(f'{len(models)} bound models, {sum(len(m["clips"]) for m in models)} model/clip combinations')


if __name__ == '__main__':
    main()
