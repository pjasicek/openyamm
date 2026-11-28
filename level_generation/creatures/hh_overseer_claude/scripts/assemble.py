"""Apply the five Overseer paint sets to the original rig, held items and their distance models."""

import argparse
import os
from pathlib import Path
import subprocess
import sys

P = Path(__file__).resolve().parents[1]
SHARED = P.parent / 'claude_shared'
REPAIR = P.parent / 'lod_repair_claude'
S = P / 'scripts'
OUT = P / 'export'
WORK = P / 'work'
OUT.mkdir(exist_ok=True)
SETS = {
    'body': ('uv_body', ['OV_Body']),
    'head': ('uv_head', ['OV_Head']),
    'gear': ('uv_gear', ['OV_Equipment', 'OV_Sash']),
    'rod': ('uv_rod_locked', ['OV_Weapon', 'OV_Grip']),
    'pistol': ('uv_pistol', ['OV_Weapon', 'OV_Grip']),
}
MODELS = {
    'hh_overseer': ('hes_overseer', ['body', 'head', 'gear']),
    'hh_overseer_collar_rod': ('overseer_collar_rod', ['rod']),
    'hh_overseer_pulse_pistol': ('overseer_pulse_pistol', ['pistol']),
}


def run(script, *args, env=None):
    subprocess.run([sys.executable, script, *args], env=env, check=True)


def refill(source, stem):
    # LOD1 follows the new near atlas. The existing far geometry and UVs need their own paint and glow masks.
    python = os.environ.get('LOD_REPAIR_PYTHON', str(REPAIR / 'venv/bin/python'))
    subprocess.run(
        [
            python,
            REPAIR / 'scripts/fix_variant_maps.py',
            source,
            OUT / (stem + '.glb'),
            '--all',
            '--levels',
            '2,3',
        ],
        check=True,
    )


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    '--refill-only', action='store_true', help='Resume from the applied tier and emission maps'
)
args = parser.parse_args()
for stem, (source, names) in MODELS.items():
    if args.refill_only:
        prefix = SETS[names[-1]][1][-1]
        refill(WORK / (stem + '_glow_' + prefix + '.glb'), stem)
        continue
    current = WORK / 'before_texpass' / (source + '.glb')
    mapped = []
    for group in names:
        config = 'texpass' + ('' if group == 'body' else '_' + group) + '.json'
        layout, prefixes = SETS[group]
        t = P / 'textures' / group
        output = WORK / (stem + '_' + group + '.glb')
        run(
            S / 'tp_apply.py',
            current,
            WORK / (layout + '.npz'),
            t / 'new',
            output,
            env={**os.environ, 'TP_CONFIG': config},
        )
        current = output
        mapped.extend(prefix + '=' + str(t / 'ramps.json') for prefix in prefixes)
    dressed = WORK / (stem + '_variants.glb')
    run(S / 'finish_materials.py', current, dressed, *mapped)
    current = dressed
    for group in names:
        if group == 'body':
            continue
        for prefix in SETS[group][1]:
            output = WORK / (stem + '_glow_' + prefix + '.glb')
            run(
                SHARED / 'emission.py',
                current,
                output,
                '--material',
                prefix,
                '--mask',
                P / 'textures' / group / 'new_emission.png',
                '--color',
                '1,0.36,0.05',
                '--color',
                'ov_a=1,0.36,0.05',
                '--color',
                'ov_b=1,0.24,0.03',
                '--color',
                'ov_c=0.30,1,0.16',
                '--color',
                'ov_vharg=1,0.17,0.02',
                '--pulse',
                '0.2,2.4',
            )
            current = output
    refill(current, stem)
    print('ASSEMBLED', stem)
