#!/usr/bin/env python3
"""Browser review viewer of one Kore body (lane C, C.md section 7), from hh_machines2_claude/scripts/review_models.py.

Bakes one viewer GLB per colour skin from the project's export (three.js reads neither KHR_materials_variants nor the
region ramps: hh_overseer_claude/scripts/tp_viewer_variants.py bakes them with the engine rule), writes the manifest
with every clip and the focus boxes, and copies the shared viewer page. Then:

    python3 level_generation/creatures/kr_shared/review_viewer.py level_generation/creatures/kr_pruner_claude
    python3 tools/run_creature_review.py --project level_generation/creatures/kr_pruner_claude check
    python3 tools/run_creature_review.py --project ... --token <lease> shots fly:Fly:0:quarter:body ...

The viewer is the export as the game gets it, minus the attachments (bound in actors.yml, not in the GLB).
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np

CREATURES = Path(__file__).resolve().parents[1]
OVERSEER = CREATURES / 'hh_overseer_claude'
sys.path.insert(0, str(OVERSEER / 'scripts'))
from glb import Glb  # noqa: E402

LOOPS = ('Standing', 'Walking', 'Running', 'Fidget', 'Fly', 'FlyFast', 'Idle', 'Swim', 'SwimIdle')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('project', type=Path)
    parser.add_argument('--glb', type=Path, help='default: the only export/kr_*.glb')
    parser.add_argument('--title', help='page title (default: the README title)')
    parser.add_argument('--default-clip')
    parser.add_argument('--focus-skip', action='append', default=[],
                        help='material name left out of the focus boxes (a mast that rises far over the body)')
    args = parser.parse_args()
    project = args.project.resolve()
    source = args.glb or next(iter(sorted((project / 'export').glob('kr_*.glb'))))
    title = args.title or (project / 'README.md').read_text().splitlines()[0].lstrip('# ').split(':', 1)[-1]
    title = title.split(' (')[0].strip().removeprefix('the ').removeprefix('The ')
    view = project / 'review/viewer'
    view.mkdir(parents=True, exist_ok=True)
    for old in view.glob('*.glb'):
        old.unlink()
    tag = source.stem
    subprocess.run([sys.executable, OVERSEER / 'scripts/tp_viewer_variants.py', source, tag, '--directory', view],
                   check=True)
    glb = Glb(source)
    clips = {}
    for anim in glb.doc['animations']:
        name = anim['name']
        duration = max(float(glb.accessor(s['input']).max()) for s in anim['samplers'])
        clips[name] = dict(label=name, duration=duration, anchors=[], provenance='Kore lane C clip',
                           mode='loop' if name in LOOPS else 'once')
    default_clip = args.default_clip or next((c for c in ('Standing', 'Fly', 'Idle') if c in clips), next(iter(clips)))
    meshes = [n for n in glb.doc['nodes'] if 'mesh' in n and not any(k in n.get('name', '') for k in ('LOD', 'Shadow'))]
    materials = glb.doc.get('materials', [])
    vertices = np.concatenate([glb.accessor(p['attributes']['POSITION'])
                               for n in meshes for p in glb.doc['meshes'][n['mesh']]['primitives']
                               if 'material' not in p or materials[p['material']]['name'] not in args.focus_skip])
    low, high = vertices.min(axis=0), vertices.max(axis=0)
    centre = (low + high) / 2
    size = float(np.max(high - low))
    focuses = {part: [float(centre[0]), float(low[1] + fraction * (high[1] - low[1])), float(centre[2]),
                      distance * size]
               for part, fraction, distance in [('body', 0.50, 2.15), ('head', 0.72, 1.25), ('arms', 0.44, 1.45),
                                                ('shoulders', 0.66, 1.4), ('skirt', 0.42, 1.3),
                                                ('feet', 0.22, 1.1)]}
    # A corpse that ends far from the bind box (the Hung Hive falls 5.12 m): 'feet' frames the corpse and 'skirt' the
    # whole fall, so the death can be read in the viewer.
    if 'Dead' in clips:
        sys.path.insert(0, str(CREATURES / 'claude_shared/floor'))
        import glb_pose
        model = glb_pose.Model(glb_pose.Glb(source))
        posed = model.skinned_positions(model.world(model.sample('Dead', clips['Dead']['duration'])))
        dead = np.concatenate([points for points, _ in posed])
        dead_low, dead_high = dead.min(axis=0), dead.max(axis=0)
        if np.linalg.norm((dead_low + dead_high) / 2 - centre) > size:
            dead_centre = (dead_low + dead_high) / 2
            focuses['feet'] = [*map(float, dead_centre), 2.15 * float(np.max(dead_high - dead_low))]
            all_low, all_high = np.minimum(low, dead_low), np.maximum(high, dead_high)
            focuses['skirt'] = [*map(float, (all_low + all_high) / 2), 1.3 * float(np.max(all_high - all_low))]
    variants = glb.doc.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])
    rows = []
    for variant in variants or [{'name': 'base'}]:
        skin = variant['name']
        target = view / f'{skin}_{tag}.glb'
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        rows.append(dict(id=target.stem, label=title if skin == 'base' else f'{title} · {skin}',
                         url=f'{target.name}?v={digest[:12]}', sha256=digest, revision='Kore', clips=clips,
                         focuses=focuses, default_clip=default_clip))
    template = (OVERSEER / 'viewer/index.html').read_text()
    template = template.replace('Hesper Overseer and Kennelmaster Vharg', f'Kore · {title}')
    template = template.replace('Hesper Overseer and Vharg', f'Kore {title}')
    (view / 'index.html').write_text(template)
    shutil.copy2(OVERSEER / 'viewer/review.js', view / 'review.js')
    feedback = view / 'feedback/user_feedback.json'
    if not feedback.exists():
        feedback.parent.mkdir(exist_ok=True)
        feedback.write_text('{"findings": []}\n')
    first = rows[0]
    manifest = dict(revision='Kore', creature=title, models=rows, default_model=first['id'],
                    default_clip=default_clip, model=first['url'], model_sha256=first['sha256'], clips=first['clips'],
                    focuses=first['focuses'], issues=[], feedback='feedback/user_feedback.json')
    (view / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(f'{view}: {len(rows)} skins, {len(clips)} clips ({", ".join(clips)})')


if __name__ == '__main__':
    main()
