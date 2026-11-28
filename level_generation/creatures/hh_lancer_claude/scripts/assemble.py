"""Build the reworked Lancer-family exports from the old accepted GLBs (work/before_texpass/) and the prepared maps.

  hh_lancer.glb        body (carried hh_kreegan set) + Lancer plates set
  hh_forgemaster.glb   body (carried) + Forge apron set (plates, resin, brass)
  hh_ion_lance.glb, hh_ion_lance_twin.glb, hh_lancer_graft.glb, hh_thunder_maul.glb, hh_forgemaster_stacks.glb
                       weapons set (one shared atlas; layouts split per part by merge_set.py)
Steps per model: tp_apply.py per set (UVs, vertex splits, maps, LOD1 projection, LOD2/3 transfer) ->
finish_materials.py (body ramps/emission from the Drudge, tier-A ramps of each set) -> emission.py (ember seams of
each painted set, LOD0 only) -> export/<model>.glb. Tier colours: kc_apply.py (H-77) afterwards.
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
SHARED = P.parent / 'claude_shared'
B = W / 'before_texpass'
BODY = T / 'body' / 'hkr'
EMBER = ['--color', '1,0.36,0.05', '--pulse', '0.2,2.4']


def run(script, *args, config=None):
    env = {**os.environ, **({'TP_CONFIG': config} if config else {})}
    subprocess.run([sys.executable, str(script), *map(str, args)], env=env, check=True, cwd=S)


# forge2 (2026-11-27): unmasked materials that still take the set's ember seams. The round-1 Forgemaster install
# (2026-11-26 01:00) had them on the apron resin and brass; the masked-material check below (added 00:27) dropped them.
EMIT_UNMASKED = {'hh_forgemaster': ('Lancer_Resin', 'Forge_Brass')}


def emission(src, dst, prefix, mask, model=None):
    sys.path.insert(0, str(S))
    from glb import Glb
    mats = [m for m in Glb(src).doc['materials'] if m.get('name', '').startswith(prefix)]
    if not mats or (prefix not in EMIT_UNMASKED.get(model, ()) and
                    not any('openyamm_region_mask' in m.get('extras', {}) for m in mats)):
        Path(dst).write_bytes(Path(src).read_bytes())     # no painted, masked material of this prefix here
        return
    run(SHARED / 'emission.py', src, dst, '--material', prefix, '--mask', mask, *EMBER)
    # far LODs have their own UVs: no emission map there (as the Drudge)
    sys.path.insert(0, str(S))
    from glb import Glb
    g = Glb(dst)
    for m in g.doc['materials']:
        if m.get('name', '').startswith(prefix) and '_LOD' in m.get('name', ''):
            m.pop('emissiveTexture', None)
            m['emissiveFactor'] = [0, 0, 0]
    g.save(dst)


MODELS = {
    'hh_lancer': ('hes_lancer', [('texpass_body_hes_lancer.json', W / 'uv_body_hes_lancer.npz', BODY),
                                 ('texpass_plates.json', W / 'uv_plates.npz', T / 'plates' / 'new')],
                  ['Lancer_Body'], [('Lancer_Plate', T / 'plates')]),
    'hh_forgemaster': ('hes_forgemaster', [('texpass_body_hes_forgemaster.json', W / 'uv_body_hes_forgemaster.npz', BODY),
                                           ('texpass_forge.json', W / 'uv_forge.npz', T / 'forge' / 'new')],
                       ['Lancer_Body'], [('Lancer_Plate', T / 'forge'), ('Lancer_Resin', T / 'forge'),
                                         ('Forge_Brass', T / 'forge')]),
}
for stem, node in (('hes_ion_lance', 'Rifle'), ('hes_ion_lance_twin', 'Rifle'), ('hes_lancer_graft', 'Ancient_Graft'),
                   ('hes_thunder_maul', 'Thunder_Maul'), ('hh_forgemaster_stacks', 'B_Head')):
    name = stem.replace('hes_', 'hh_', 1)
    cfg = f'texpass_w_{stem}.json'
    MODELS[name] = (stem, [(cfg, W / f'uv_weapons_w_{stem}.npz', T / 'weapons' / 'new')], [],
                    [('Lancer_Plate', T / 'weapons'), ('Lancer_Resin', T / 'weapons'), ('Lancer_Ancient', T / 'weapons'),
                     ('Forge_Brass', T / 'weapons'), ('Forge_Stack_A', T / 'weapons')])

names = sys.argv[1:] or list(MODELS)
for name in names:
    stem, sets, body, ramp_sets = MODELS[name]
    current = B / f'{stem}.glb'
    for k, (config, layout, maps) in enumerate(sets):
        out = W / f'{name}_set{k}.glb'
        run(S / 'tp_apply.py', current, layout, maps, out, config=config)
        current = out
        cfg = json.loads((P / config).read_text())
        if 'body' not in config:
            split = W / f'{name}_set{k}_far.glb'
            small = ['256', '128'] if name.startswith(('hh_ion', 'hh_lancer_graft', 'hh_forgemaster_stacks')) else []
            run(S / 'far_project.py', current, split, cfg['node'], ','.join(map(str, cfg['atlas_prims'])))
            current = split
    fin = W / f'{name}_fin.glb'
    args = []
    for b in body:
        args += ['--body', b]
    if body:
        args += ['--emission', T / 'body' / 'hkr_emission.png']
    for prefix, folder in ramp_sets:
        args += ['--set', f'{prefix}={folder / "ramps.json"}']
    run(S / 'finish_materials.py', current, fin, *args)
    current = fin
    seen = set()
    for prefix, folder in ramp_sets:
        if folder in seen:
            continue
        seen.add(folder)
        for p in [p for p, f in ramp_sets if f == folder]:
            out = W / f'{name}_glow_{p}.glb'
            emission(current, out, p, folder / 'new_emission.png', name)
            current = out
    final = P / 'export' / f'{name}.glb'
    fix = W / f'motion_fix_{name}.npz'
    if fix.exists():
        # V-C2 demonfix: solved fists/hand stations/feet (motion_fix.py) replace those animation channels
        pre = W / 'pre_motionfix' / f'{name}.glb'
        pre.parent.mkdir(exist_ok=True)
        pre.write_bytes(Path(current).read_bytes())
        run(S / 'motion_fix.py', 'apply', pre, final, fix)
    else:
        final.write_bytes(Path(current).read_bytes())
    print('ASSEMBLED', final)
