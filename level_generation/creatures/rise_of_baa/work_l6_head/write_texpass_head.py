"""L6 head route: writes each family's texpass_head.json (the Soldier's, on the staged head-split copy
work/before_texpass/<stem>_headsplit.glb, which tp.before_glb() resolves from targets[0][1]). Never overwrites.
Usage: write_texpass_head.py"""
import json
from pathlib import Path

C = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
for f in ('servant', 'devotee', 'prophet', 'recruit', 'crossbowman'):
    P = C / f'rob_{f}_claude'
    out = P / 'texpass_head.json'
    if out.exists():
        print('exists', out)
        continue
    body = json.loads((P / 'texpass.json').read_text())
    world, stem = body['targets'][0]
    mesh = body['layout_meshes'][0]
    cfg = {
        'comment': f'rob_{f} head set (TEXPASS=texpass_head.json, lane L6, 2026-12-11): the head primitive ({mesh} #1, '
                   'cut by rise_of_baa/scripts/l6_head_split.py with scripts/head_split.json) laid out on its own with '
                   'uv_atlas at 1024 for the per-tier head retextures. The target is the staged split copy '
                   f'work/before_texpass/{stem}_headsplit.glb (tp.before_glb); the body layout (texpass.json, '
                   'work/uv_rob1.npz) is untouched. LOCKED once a head paint exists: never re-run uv.py for it.',
        'targets': [[world, f'{stem}_headsplit']],
        'layout_prims': [[mesh, 1]],
        'layout_meshes': [mesh],
        'head_bones': [],
        'head_factor': 1.0,
        'group_factors': {},
        'head_upload': False,
        'no_ao_meshes': [],
        'ao_reach': 0.012,
        'before': 'work/head_before.npz',
        'layout': 'work/uv_head1.npz',
    }
    out.write_text(json.dumps(cfg, indent=1) + '\n')
    print('WROTE', out)
