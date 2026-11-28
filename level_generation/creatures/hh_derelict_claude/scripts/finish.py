"""Finish a gated Derelict paint, the original rig, regional variants and distance models in the Hesper root."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
SHARED = PROJECT.parent / 'claude_shared'
OUT = REPO / 'output/hesper_hive'
SLOT = REPO / 'level_generation/projects/hesper_hive/tools/slot.sh'
MODELS = {
    'custodian': ('Custodian', 'Custodian_Rig', 'hh_custodian_grafted', 0.045),
    'drone': ('HDR', 'HDR_Rig', 'hh_drone_corrupt', 0.023),
    'sentinel': ('Sentinel', 'SentinelRig', 'hh_sentinel_corrupt', 0.038),
}
sys.path.insert(0, str(REPO / 'tools'))
from build_actor_lods import accessor_bytes, append_accessor, read_glb, write_glb


def mounted_barrel_rotations(bind, rotations):
    """Keep the power-down bounce, fitting the original 20-degree drop to the pedestal's 3-degree rest."""
    from scipy.spatial.transform import Rotation

    rest = Rotation.from_quat(bind)
    motion = (rest.inv() * Rotation.from_quat(rotations)).as_rotvec()
    motion[motion[:, 0] < 0, 0] *= 3 / 20
    return (rest * Rotation.from_rotvec(motion)).as_quat()


def run(command, **options):
    subprocess.run([str(x) for x in command], check=True, cwd=REPO, **options)


def blender(script, *args):
    for attempt in range(100):
        result = subprocess.run(
            [PROJECT / 'scripts/bl.sh', '--slot', script, *[str(x) for x in args]],
            cwd=REPO,
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            print(result.stdout, flush=True)
            return
        if 'Another creature operation is running' not in result.stdout + result.stderr:
            print(result.stdout + result.stderr)
            raise RuntimeError(script + ' failed')
        time.sleep(5)
    raise RuntimeError('Derelict project stayed busy')


def finish(model, only_ao):
    mesh, _, _, reach = MODELS[model]
    name = model + '_paint'
    work = PROJECT / 'work' / name
    if not (work / 'ao.png').is_file():
        blender('bake_ao.py', name, mesh, reach)
    if only_ao:
        return
    run(
        [
            SLOT,
            4,
            sys.executable,
            PROJECT / 'scripts/paint_materials.py',
            model,
            name,
            'hh_derelict_' + model + '_retex_v1',
        ]
    )
    export_models(model)


def export_models(model):
    mesh, rig, _, _ = MODELS[model]
    name = model + '_paint'
    work = PROJECT / 'work' / name
    blender('export_paint.py', model, name, mesh, rig)
    run([sys.executable, REPO / 'tools/prepare_actor_glb.py', work / 'lod0.glb', work / 'prepared.glb'])
    blender('export_lods.py', name, mesh)
    finish_near_lods(model)


def finish_near_lods(model):
    work = PROJECT / 'work' / (model + '_paint')
    t = PROJECT / 'textures' / model
    initial = work / 'initial_lods.glb'
    if (t / 'variants.json').is_file():
        run([sys.executable, SHARED / 'region_variants.py', initial, work / 'tiers.glb', t / 'variants.json'])
        initial = work / 'tiers.glb'
    run(
        [
            sys.executable,
            SHARED / 'emission.py',
            initial,
            work / 'emissive.glb',
            '--material',
            'HH_Ancient',
            '--mask',
            t / 'emission.png',
            '--color',
            '0.12,0.57,1.0',
            '--pulse',
            '0.12,2.8',
        ]
    )
    finish_far(model)


def finish_far(model):
    stem = MODELS[model][2]
    work = PROJECT / 'work' / (model + '_paint')
    repair = PROJECT.parent / 'lod_repair_claude'
    run(
        [
            SLOT,
            16,
            sys.executable,
            repair / 'scripts/repair.py',
            '--world',
            'hesper',
            '--source',
            work / 'emissive.glb',
            stem,
        ],
        env={
            **os.environ,
            'LOD_REPAIR_RUN': 'hesper_hive',
            'LOD_REPAIR_PYTHON': str(repair / 'venv/bin/python'),
        },
    )
    run([SLOT, 6, sys.executable, Path(__file__), model, '--install-accepted'])


def install_accepted(model):
    stem = MODELS[model][2]
    directory = PROJECT.parent / 'lod_repair_claude/work/hesper_hive' / stem
    result = json.loads((directory / 'result.json').read_text())
    if not result['accepted']:
        raise RuntimeError(f'{stem} failed the far-LOD gate: {directory / "result.json"}')
    target = PROJECT / 'export' / (stem + '.glb')
    target.parent.mkdir(exist_ok=True)
    doc, payload = read_glb(directory / (result['chosen'] + '.glb'))
    payload = bytearray(payload)
    if model == 'sentinel':
        import numpy as np

        barrel = next(i for i, node in enumerate(doc['nodes']) if node.get('name') == 'B_Barrel')
        for clip in (clip for clip in doc['animations'] if clip['name'] in ('Death', 'Dead')):
            channel = next(ch for ch in clip['channels'] if ch['target'] == {'node': barrel, 'path': 'rotation'})
            sampler = clip['samplers'][channel['sampler']]
            index = sampler['output']
            values = np.frombuffer(accessor_bytes(doc, payload, index), dtype='<f4').reshape(-1, 4)
            fitted = mounted_barrel_rotations(doc['nodes'][barrel]['rotation'], values).astype('<f4')
            sampler['output'] = append_accessor(doc, payload, doc['accessors'][index], fitted.tobytes())
    # The renderer uses the AO already graded into the colour and the glTF metallic/roughness map.
    for material in doc['materials']:
        material.pop('occlusionTexture', None)
    write_glb(target, doc, payload)
    shutil.copy2(directory / 'result.json', PROJECT / 'review' / (model + '_far.json'))
    run([sys.executable, PROJECT / 'scripts/verify_export.py', model])
    run(
        [sys.executable, REPO / 'tools/install_model.py', target, '--world', 'hesper', '--root', OUT / 'root']
    )
    print('installed', target, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model', choices=MODELS)
    stage = parser.add_mutually_exclusive_group()
    stage.add_argument('--ao-only', action='store_true')
    stage.add_argument('--far-only', action='store_true')
    stage.add_argument('--install-accepted', action='store_true')
    stage.add_argument('--from-near-lods', action='store_true')
    stage.add_argument('--from-paint', action='store_true', help='Re-export geometry using the locked paint and existing maps')
    args = parser.parse_args()
    if args.install_accepted:
        install_accepted(args.model)
    elif args.far_only:
        finish_far(args.model)
    elif args.from_near_lods:
        finish_near_lods(args.model)
    elif args.from_paint:
        export_models(args.model)
    else:
        finish(args.model, args.ao_only)
