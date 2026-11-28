"""Build the reworked Harrower-family exports from the old accepted GLBs (work/before_texpass/) and the prepared maps.

  hh_harrower.glb       body (carried hh_kreegan set, hunter-stripe channel A) + gear set (plates, cloth, mantle)
  hh_harrower_cap_l/r, hh_harrower_crest, hh_harrower_trophies, hh_vreth_crest, hh_vreth_trophies   gear set
  hh_harrower_blade_l/r, hh_vreth_blade_l/r                                                          blades set
Right-side parts take their left twin's layout through the mirrored rest pose (mirror_layout.py).
Steps per model: tp_apply.py per set -> far_project.py (far LODs sharing LOD0's material) -> finish_materials.py ->
export/<model>.glb. Tier colours: kc_apply.py (H-77, H-82) afterwards.
Usage: assemble.py [model ...]"""
import json
import os
from pathlib import Path
import subprocess
import sys

P = Path(__file__).resolve().parents[1]
S = P / 'scripts'
W = P / 'work'
T = P / 'textures'
B = W / 'before_texpass'
GEAR = [('HHW_Plate', T / 'gear'), ('HHW_Cloth', T / 'gear'), ('HHW_Mantle', T / 'gear')]


def run(script, *args, config=None):
    env = {**os.environ, **({'TP_CONFIG': config} if config else {})}
    subprocess.run([sys.executable, str(script), *map(str, args)], env=env, check=True, cwd=S)


MODELS = {'hh_harrower': ('hes_harrower', [('texpass_body.json', W / 'uv_body.npz', T / 'body' / 'hhw'),
                                           ('texpass_p_gear.json', W / 'uv_gear_p_gear.npz', T / 'gear' / 'new')],
                          ['HHW_Skin'], GEAR)}
for stem in ('hes_harrower_cap_l', 'hes_harrower_cap_r', 'hes_harrower_crest', 'hes_harrower_trophies',
             'hes_vreth_crest', 'hes_vreth_trophies'):
    MODELS[stem.replace('hes_', 'hh_', 1)] = (stem, [(f'texpass_p_{stem}.json', W / f'uv_gear_p_{stem}.npz',
                                                      T / 'gear' / 'new')], [], [('HHW_Plate', T / 'gear')])
for stem in ('hes_harrower_blade_l', 'hes_harrower_blade_r', 'hes_vreth_blade_l', 'hes_vreth_blade_r'):
    MODELS[stem.replace('hes_', 'hh_', 1)] = (stem, [(f'texpass_b_{stem}.json', W / f'uv_blades_b_{stem}.npz',
                                                      T / 'blades' / 'new')], [], [('HHW_Plate', T / 'blades')])

names = sys.argv[1:] or list(MODELS)
for name in names:
    stem, sets, body, ramp_sets = MODELS[name]
    current = B / f'{stem}.glb'
    for k, (config, layout, maps) in enumerate(sets):
        out = W / f'{name}_set{k}.glb'
        run(S / 'tp_apply.py', current, layout, maps, out, config=config)
        current = out
        if 'body' not in config:
            cfg = json.loads((P / config).read_text())
            far = W / f'{name}_set{k}_far.glb'
            run(S / 'far_project.py', current, far, cfg['node'], ','.join(map(str, cfg['atlas_prims'])))
            current = far
    fin = P / 'export' / f'{name}.glb'
    args = []
    for b in body:
        args += ['--body', b, '--stripe', '1.0']
    if body:
        args += ['--emission', T / 'body' / 'hhw_emission.png']
    for prefix, folder in ramp_sets:
        args += ['--set', f'{prefix}={folder / "ramps.json"}']
    fix = W / f'motion_fix_{name}.npz'
    align = W / f'vreth_align_{name[-1]}.json' if name.startswith('hh_vreth_blade_') else None
    if align is not None and align.exists():
        # V-C2 demonfix: the Vreth warglaive moved rigidly into the shared Harrower fist (align_vreth_blade.py)
        pre = W / 'vreth_orig' / f'{name}.glb'
        pre.parent.mkdir(exist_ok=True)
        run(S / 'finish_materials.py', current, pre, *args)
        run(S / 'align_vreth_blade.py', 'apply', pre, align, fin)
    elif fix.exists():
        # V-C2 demonfix: solved fists/hand placement/head clearance (../hh_lancer_claude/scripts/motion_fix.py)
        pre = W / 'pre_motionfix' / f'{name}.glb'
        pre.parent.mkdir(exist_ok=True)
        run(S / 'finish_materials.py', current, pre, *args)
        run(P.parent / 'hh_lancer_claude' / 'scripts' / 'motion_fix.py', 'apply', pre, fin, fix)
        vfix = W / f'motion_fix_{name}_vreth.npz'
        if vfix.exists():
            # V-C2 demonfix2: Vreth_* copies of the clips with fists solved on his own warglaives
            run(P.parent / 'hh_lancer_claude' / 'scripts' / 'motion_fix.py', 'apply', fin, fin, vfix)
    else:
        run(S / 'finish_materials.py', current, fin, *args)
    print('ASSEMBLED', fin)
