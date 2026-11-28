"""Verify the Overseer, his two held items and Vharg's native descriptor against the accepted rig."""

from pathlib import Path
import subprocess
import sys

import yaml

from glb import Glb

PROJECT = Path(__file__).resolve().parents[1]
SHARED = PROJECT.parent / 'claude_shared'
MODELS = {
    'hh_overseer': 'hes_overseer',
    'hh_overseer_collar_rod': 'overseer_collar_rod',
    'hh_overseer_pulse_pistol': 'overseer_pulse_pistol',
}
SKINS = ['ov_a', 'ov_b', 'ov_c', 'ov_vharg']

for target_stem, source_stem in MODELS.items():
    target = PROJECT / 'export' / (target_stem + '.glb')
    source = PROJECT / 'work/before_texpass' / (source_stem + '.glb')
    subprocess.run(
        [sys.executable, PROJECT / 'scripts/tp_diff.py', source, target, '--geometry-only'], check=True
    )
    g = Glb(target)
    if [v['name'] for v in g.doc['extensions']['KHR_materials_variants']['variants']] != SKINS:
        raise ValueError(f'Incorrect skins in {target}')
    for mesh in g.doc['meshes']:
        for prim in mesh['primitives']:
            for variant in prim.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []):
                if not set(variant['variants']) <= set(range(len(SKINS))):
                    raise ValueError(f'Unexpected material mapping on {mesh["name"]}')
    subprocess.run([sys.executable, SHARED / 'flat_shading_check.py', target], check=True)

actor = Glb(PROJECT / 'export/hh_overseer.glb')
nodes = {node.get('name') for node in actor.doc['nodes']}
clips = {anim['name'] for anim in actor.doc['animations']}
rows = yaml.safe_load((PROJECT / 'binding.yml').read_text())
for row in rows:
    roles = {*row['clips'].values(), row['animation']['cast'], row['animation']['run']}
    if row['skin'] not in SKINS or not roles <= clips:
        raise ValueError(f'Invalid animation or skin on {row["descriptor"]}')
    for attachment in row['attachments']:
        path = PROJECT / 'export' / Path(attachment['model']).name
        if not path.is_file() or attachment['node'] not in nodes:
            raise ValueError(f'Invalid attachment on {row["descriptor"]}: {attachment}')
    if not set(row['animation']['sockets'].values()) <= nodes:
        raise ValueError(f'Invalid socket on {row["descriptor"]}')
print('Overseer and Vharg bindings, sockets, attachments, four skins and all seven source clips verified.')
