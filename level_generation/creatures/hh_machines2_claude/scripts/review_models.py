"""Browser review of the map-2 machines from the kc_apply builds the game installs (output/hesper_hive/KC/install)."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
OVERSEER = PROJECT.parent / 'hh_overseer_claude'
VIEW = PROJECT / 'review/viewer'
sys.path.insert(0, str(OVERSEER / 'scripts'))
from glb import Glb

MODELS = {
    'siege': ('hh_siege_turret', 'Sentinel', 'Siege Turret'),
    'lightning': ('hh_lightning_turret', 'Sentinel', 'Lightning Turret'),
    'bulwark': ('hh_bulwark', 'Bulwark', 'Bulwark'),
    'cannon': ('hh_great_cannon', 'TestEmplacement', 'Great Cannon'),
    'column': ('hh_capacitor_column', 'CapacitorCell', 'Capacitor Column'),
    'conduit': ('hh_throne_conduit', 'ThroneConduit', 'Throne Conduit'),
}
INSTALL = PROJECT.parents[2] / 'output/hesper_hive/KC/install'


def review_export(key):
    stem, mesh, display_name = MODELS[key]
    source = INSTALL / (stem + '.glb')
    glb = Glb(source)
    subprocess.run(
        [sys.executable, OVERSEER / 'scripts/tp_viewer_variants.py', source, key, '--directory', VIEW],
        check=True,
    )
    clips = {}
    for anim in glb.doc['animations']:
        name = anim['name']
        duration = max(float(glb.accessor(s['input']).max()) for s in anim['samplers'])
        clips[name] = dict(
            label=name,
            duration=duration,
            anchors=[],
            provenance='Hesper runtime clip',
            mode='loop' if name in ('Standing', 'Walking', 'Running', 'Fidget') else 'once',
        )
    node = next(n for n in glb.doc['nodes'] if n.get('name') == mesh)
    vertices = np.concatenate(
        [glb.accessor(p['attributes']['POSITION']) for p in glb.doc['meshes'][node['mesh']]['primitives']]
    )
    low, high = vertices.min(axis=0), vertices.max(axis=0)
    centre = (low + high) / 2
    size = float(np.max(high - low))
    focuses = {}
    for part, fraction, distance in [
        ('body', 0.50, 2.15),
        ('head', 0.72, 1.25),
        ('arms', 0.44, 1.45),
        ('shoulders', 0.66, 1.4),
        ('skirt', 0.42, 1.3),
        ('feet', 0.22, 1.1),
    ]:
        focuses[part] = [
            float(centre[0]),
            float(low[1] + fraction * (high[1] - low[1])),
            float(centre[2]),
            distance * size,
        ]
    variants = glb.doc.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])
    for variant in variants or [{'name': 'base'}]:
        skin = variant['name']
        target = VIEW / f'{skin}_{key}.glb'
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        yield dict(
            id=target.stem,
            label=display_name if skin == 'base' else f'{display_name} · {skin}',
            url=f'{target.name}?v={digest[:12]}',
            sha256=digest,
            revision='Hesper hive',
            clips=clips,
            focuses=focuses,
            default_clip='Standing',
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('models', nargs='*', choices=MODELS)
    args = parser.parse_args()
    VIEW.mkdir(exist_ok=True, parents=True)
    template = (OVERSEER / 'viewer/index.html').read_text()
    template = template.replace('Hesper Overseer and Vharg', 'Map-2 Kreegan machines')
    template = template.replace('Hesper Overseer and Kennelmaster Vharg', 'Map-2 Kreegan machines')
    (VIEW / 'index.html').write_text(template)
    shutil.copy2(OVERSEER / 'viewer/review.js', VIEW / 'review.js')
    feedback = VIEW / 'feedback/user_feedback.json'
    if not feedback.exists():
        feedback.parent.mkdir(exist_ok=True)
        feedback.write_text('{"findings": []}\n')
    rows = [row for key in args.models or MODELS if (INSTALL / (MODELS[key][0] + '.glb')).exists() for row in review_export(key)]
    first = rows[0]
    manifest = dict(
        revision='Hesper hive',
        creature='Map-2 Kreegan machines',
        models=rows,
        default_model=first['id'],
        default_clip='Standing',
        model=first['url'],
        model_sha256=first['sha256'],
        clips=first['clips'],
        focuses=first['focuses'],
        issues=[],
        feedback='feedback/user_feedback.json',
    )
    (VIEW / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main()
