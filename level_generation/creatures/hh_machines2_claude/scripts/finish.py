"""Finish a composed machine: export, initial LODs, region variant, glow, far LODs (lod_repair), export/<stem>.glb.
    finish.py <model> <layout> [--from lods|tiers|far|accept]
Then: kc_apply.py build/install <stem>.glb (H-77)."""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from machines import MODELS, PROJECT, REPO

SHARED = PROJECT.parent / 'claude_shared'
SLOT = REPO / 'level_generation/projects/hesper_hive/tools/slot.sh'
sys.path.insert(0, str(REPO / 'tools'))
from build_actor_lods import read_glb, write_glb

GREEN = '0.33,1.0,0.042'           # Kreegan reactor green #9cff3a (linear)
GLOW = {'conduit': '0.62,0.42,1.0'}  # the Hierarch's violet-white link
# Resting glow of the _Energy faces (the cannon's dim zones must leave room for its _Hot wind-up; in-game check).
ENERGY = {'cannon': '0.3', 'column': '0.6'}


def run(cmd, **kw):
    subprocess.run([str(x) for x in cmd], check=True, cwd=REPO, **kw)


def blender(script, *a):
    run([SLOT, 16, PROJECT / 'scripts/retry_bl.sh', script, *a])


def main():
    p = argparse.ArgumentParser()
    p.add_argument('model')
    p.add_argument('layout')
    p.add_argument('--from', dest='start', default='export', choices=['export', 'lods', 'tiers', 'far', 'accept'])
    a = p.parse_args()
    m, work = a.model, PROJECT / 'work' / a.layout
    stem = MODELS[m]['stem']
    steps = ['export', 'lods', 'tiers', 'far', 'accept']
    todo = steps[steps.index(a.start):]
    if 'export' in todo:
        blender('export.py', m, a.layout)
        run([sys.executable, REPO / 'tools/prepare_actor_glb.py', work / 'lod0.glb', work / 'prepared.glb'])
    if 'lods' in todo:
        blender('lods.py', m, a.layout)
    if 'tiers' in todo:
        t = PROJECT / 'textures' / m
        run([sys.executable, SHARED / 'region_variants.py', work / 'initial_lods.glb', work / 'tiers.glb',
             t / 'variants.json'])
        glow = GLOW.get(m, GREEN)
        run([sys.executable, SHARED / 'emission.py', work / 'tiers.glb', work / 'emissive.glb', '--material',
             f'HM_{m}_Body', '--mask', t / 'emission.png', '--color', glow, '--pulse', '0.10,3.0'])
        extra = []
        doc, _ = read_glb(work / 'emissive.glb')
        names = [x['name'] for x in doc['materials']]
        if any(n.startswith(f'HM_{m}_Energy') for n in names):
            run([sys.executable, SHARED / 'emission.py', work / 'emissive.glb', work / 'emissive.glb', '--material',
                 f'HM_{m}_Energy', '--color', glow, '--strength', ENERGY.get(m, '0.8'), '--pulse', '0.12,2.4'])
        if any(n.startswith(f'HM_{m}_Hot') for n in names):
            run([sys.executable, SHARED / 'emission.py', work / 'emissive.glb', work / 'emissive.glb', '--material',
                 f'HM_{m}_Hot', '--color', glow, '--strength', '3.0'])
    repair = PROJECT.parent / 'lod_repair_claude'
    if 'far' in todo:
        run([SLOT, 16, sys.executable, repair / 'scripts/repair.py', '--world', 'hesper', '--source',
             work / 'emissive.glb', stem],
            env={**os.environ, 'LOD_REPAIR_RUN': 'hesper_hive', 'LOD_REPAIR_PYTHON': str(repair / 'venv/bin/python')})
    if 'accept' in todo:
        d = repair / 'work/hesper_hive' / stem
        result = json.loads((d / 'result.json').read_text())
        print('far-LOD', stem, 'accepted' if result['accepted'] else 'NOT ACCEPTED', result.get('chosen'))
        doc, payload = read_glb(d / (result['chosen'] + '.glb'))
        for mat in doc['materials']:
            mat.pop('occlusionTexture', None)
        (PROJECT / 'export').mkdir(exist_ok=True)
        write_glb(PROJECT / 'export' / (stem + '.glb'), doc, bytearray(payload))
        shutil.copy2(d / 'result.json', PROJECT / 'review' / (m + '_far.json'))
        print('wrote', PROJECT / 'export' / (stem + '.glb'))


if __name__ == '__main__':
    main()
