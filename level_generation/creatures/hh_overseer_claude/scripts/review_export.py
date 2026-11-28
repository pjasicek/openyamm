"""Make the animated comparison viewer, with the collar rod and pulse pistol on their native sockets."""

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import yaml

PROJECT = Path(__file__).resolve().parents[1]
SCRIPTS = PROJECT / 'scripts'
VIEW = PROJECT / 'review/viewer'
WEAPONS = {'hh_overseer_collar_rod': 'rod', 'hh_overseer_pulse_pistol': 'pistol'}


def bake(source, tag, only=()):
    argv = [sys.executable, SCRIPTS / 'tp_viewer_variants.py', source, tag]
    if only:
        argv.extend(['--variants', *only])
    subprocess.run(argv, check=True)


VIEW.mkdir(parents=True, exist_ok=True)
for name in ('index.html', 'review.js'):
    shutil.copy2(PROJECT / 'viewer' / name, VIEW / name)


for version, folder, names, only in [
    (
        'before',
        PROJECT / 'work/before_texpass',
        ['hes_overseer', 'overseer_collar_rod', 'overseer_pulse_pistol'],
        ['ov_a'],
    ),
    ('hive', PROJECT / 'export', ['hh_overseer', *WEAPONS], []),
]:
    for source, suffix in zip(names, ['', '_rod', '_pistol']):
        bake(folder / (source + '.glb'), version + suffix, only)
subprocess.run(
    [sys.executable, SCRIPTS / 'tp_viewer_manifest.py', 'ov_a_hive', 'hive=Hive', 'before=Original'],
    check=True,
)
manifest = VIEW / 'manifest.json'
doc = json.loads(manifest.read_text())
rows = {r['skin']: r for r in yaml.safe_load((PROJECT / 'binding.yml').read_text())}
for model in doc['models']:
    skin, version = model['id'].rsplit('_', 1)
    row = rows.get(skin, rows['ov_a'])
    model['attachments'] = []
    for attachment in row['attachments']:
        suffix = WEAPONS[Path(attachment['model']).stem]
        file = VIEW / f'{skin}_{version}_{suffix}.glb'
        digest = hashlib.sha256(file.read_bytes()).hexdigest()
        model['attachments'].append(dict(node=attachment['node'], url=f'{file.name}?v={digest[:12]}'))
manifest.write_text(json.dumps(doc, indent=2) + '\n')
