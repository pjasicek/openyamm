#!/usr/bin/env python3
"""T -> R phase, lane B1: write scripts/head_split.json (l6_head_split.py) and texpass_head.json (the 1K head layout)
for the B1 families with a head set, from the piece choices below (pieces from rise_of_baa/scripts/l6_head_shells.py
and the plots review/head_t2r/pieces.png by t2r_piece_plot.py). Existing files are kept unless --force.
Usage: t2r_head_cfg.py <family> [...] [--force]"""
import json
import sys
from pathlib import Path

CREATURES = Path(__file__).resolve().parents[2]
CFG = {
    'corrupted_angel': ('mm7', 'mm7_m150', 'M150', [74, 83, 52, 63, 64, 73, 84, 86, 93], [27],
                        'head and neck cut from the body piece 27 by B_Head weight > 0.5; the eyes (74, 83) and the '
                        'hair locks at the back of the head (52, 63, 64, 73, 84, 86, 93) whole. Beard and hair are '
                        'paint on this head.'),
    'titan': ('mm7', 'mm7_m414', 'Titan', [7, 8, 9, 11], [2],
              'face and neck cut from the torso piece 2 by B_Head weight > 0.5; the helmet bowl (8), the cheek and '
              'neck guard (7) and the eyes (9, 11) whole. The crest (10, a large flat fan and a tier region) stays '
              'on the 2K body set.'),
    'monk': ('mm6', 'mm6_mnk1', 'Monk', [7, 8], [],
             'the hood (7) and the flat face shell inside it (8), whole; the cowl (5) stays body. Seam: the hood rim '
             'on the cowl. The face is a flat plate (MM6 drew a black void); Maestro shows a face: paint only.'),
    'ghoul': ('mm7', 'mm7_m470', 'Ghoul', [17, 25, 26, 27, 28, 29], [0],
              'face, ears and neck cut from the body piece 0 by B_Head weight > 0.5; the long hair (17), the eyes '
              '(25, 29) and the mouth pieces (26, 27, 28) whole.'),
    'harpy': ('mm7', 'mm7_m262', 'M262', [36, 38, 40, 41, 42, 47, 63, 64, 65, 68, 46, 57], [23],
              'face and neck cut from the body piece 23 by B_Head weight > 0.5; the hair (36, 38, 40, 41, 42, 47, '
              '63, 64, 65, 68) and the eyes (46, 57) whole. The wings stay body.'),
    'djinn': ('mm6', 'mm6_djn', 'Body.002', [9, 14, 10, 13, 11, 12], [0],
              'head, topknot and neck cut from the upper-body piece 0 by B_Head weight > 0.5; the earrings (9, 14), '
              'the eyes (10, 13) and the mouth pieces (11, 12) whole.'),
}
force = '--force' in sys.argv
for f in [a for a in sys.argv[1:] if a != '--force']:
    world, stem, mesh, parts, wparts, why = CFG[f]
    P = CREATURES / f'rob_{f}_claude'
    hs = P / 'scripts' / 'head_split.json'
    if force or not hs.exists():
        json.dump({'comment': f'1K head set (rise_of_baa/scripts/l6_head_split.py, T -> R lane B1 2026-12-12): {why}',
                   'parts': parts, 'weight_parts': wparts, 'bones': ['B_Head'], 'threshold': 0.5, 'seam': 'lab'},
                  open(hs, 'w'), indent=1)
        print('wrote', hs)
    th = P / 'texpass_head.json'
    if th.exists() and (P / 'work' / 'uv_head1.npz').exists():
        print('kept (head layout locked)', th)
        continue
    if force or not th.exists():
        json.dump({
            'comment': f'rob_{f} head set (TEXPASS=texpass_head.json, T -> R lane B1, 2026-12-12): the head primitive '
                       f'({mesh} #1, cut by rise_of_baa/scripts/l6_head_split.py with scripts/head_split.json) laid '
                       f'out on its own with uv_atlas at 1024 for the head retexture. Target: the staged split copy '
                       f'work/before_texpass/{stem}_headsplit.glb; the body layout (texpass.json, work/uv_rob1.npz) '
                       f'is untouched. LOCKED once a head paint exists: never re-run uv.py for it.',
            'targets': [[world, f'{stem}_headsplit']], 'layout_prims': [[mesh, 1]], 'layout_meshes': [mesh],
            'head_bones': [], 'head_factor': 1.0, 'group_factors': {}, 'head_upload': False, 'no_ao_meshes': [],
            'ao_reach': 0.012, 'before': 'work/head_before.npz', 'layout': 'work/uv_head1.npz'}, open(th, 'w'), indent=1)
        print('wrote', th)
