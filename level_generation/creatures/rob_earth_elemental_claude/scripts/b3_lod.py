"""Bake the living body's far levels. The larger death rubble keeps its original LODs (LOD_PLAYBOOK.md §2)."""
import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from glb import Glb


project = Path(__file__).resolve().parents[1]
repair = project.parent / 'lod_repair_claude'
work = project / 'work'
stem = 'rob_earth_elemental'
export = project / 'export' / f'{stem}.glb'
python = repair / 'venv/bin/python'

(work / 'before').mkdir(exist_ok=True)
src = work / 'before' / f'{stem}_pre_lodrepair.glb'
shutil.copyfile(export, src)
node = 'EarthElemental'
run = f'{stem}_{datetime.datetime.now():%Y%m%d_%H%M%S}'
env = dict(os.environ, LOD_REPAIR_RUN=run, LOD_REPAIR_PYTHON=str(python))
print('RUN', run, flush=True)
with (work / 'lod_repair.log').open('w') as log:
    subprocess.run([sys.executable, repair / 'scripts/repair.py', '--source', src, '--node', node, stem],
                   env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
out = repair / 'work' / run / stem
result = json.loads((out / 'result.json').read_text())
step = result['chosen']
print('CHOSEN', step, result['passed'], result['accepted'], node, flush=True)
dst = work / f'{stem}_lodfix.glb'
subprocess.run([python, repair / 'scripts/fix_variant_maps.py', out / f'{step}.glb', dst,
                '--node', node, '--all', '--param', out / f'{step}.built.glb'], check=True)

# The two near levels and all four death meshes share Magma's original paint and pulse.
doc = Glb(dst).doc
for mesh in doc['meshes']:
    if 'Shadow' in mesh['name']:
        continue
    for prim in mesh['primitives']:
        tiers = prim['extensions']['KHR_materials_variants']['mappings']
        glowing = [doc['materials'][m['material']] for m in tiers
                   if 'emissiveTexture' in doc['materials'][m['material']]]
        suffix = '_' + mesh['name'].split('_')[-1] if mesh['name'] in ('EarthElemental_LOD2', 'EarthElemental_LOD3') else ''
        assert [m['name'] for m in glowing] == ['EarthElemental_C' + suffix]
        assert glowing[0]['emissiveFactor'] == [1, 0.2, 0.03] and glowing[0]['extras']['openyamm_pulse']
        print(mesh['name'], glowing[0]['name'], 'emission', glowing[0]['emissiveTexture']['index'])
assert len({m['emissiveTexture']['index'] for m in doc['materials'] if 'emissiveTexture' in m}) == 3
shutil.copyfile(dst, export)
