#!/usr/bin/env python3
"""Lane L8: the user's decisions of 2026-12-10 on the batch 3 flags, written into the composite's families.json
(atomic) and the pending rows of the two rebased families:

- Serpentfly: T on a copy of MM9's dragonfly (mm9_dfly), installed as engine rob_serpentfly (no MM9 dependency).
- Storm Elemental: T on MM6's djinn (mm6_djn), rob_storm_elemental.
- Dire Wolf Yearling: reuses the installed MM8 wolf, skin wolf_a; no model (a row that shows it).
- Hydra keeps five heads.
- Spider and Fire Elemental: N in other lanes; their rows leave this page (decisions kept as answered).

Until a rebased family's candidate is published (publish_row.py), its row shows the new base untiered.

    rows_decisions_20261210.py"""
import json
import os
from pathlib import Path

ROB = Path(__file__).resolve().parents[1]
PATH = ROB / 'viewer' / 'families.json'
DATE = '2026-12-10'

ANSWERS = {
    'spider_kind': f'N, in another lane (user, {DATE}); removed from lane L8\'s list.',
    'fire_elemental_kind': f'N, in another lane (user, {DATE}); removed from lane L8\'s list.',
    'serpentfly_base': f'T on a copy of MM9\'s dragonfly (mm9_dfly), installed as engine rob_serpentfly, with no '
                       f'dependency on the MM9 world (user, {DATE}).',
    'storm_base': f'T on MM6\'s djinn (mm6_djn) as rob_storm_elemental (user, {DATE}).',
    'dire_wolf': f'Reuse the installed MM8 wolf, skin wolf_a; no new model (user, {DATE}).',
}

REBASED = {
    'serpentfly': {
        'base': 'worlds/mm9/models/mm9_dfly.glb (MM9 dragonfly; base changed from mm6_drg1 by the user, '
                f'{DATE}; installed as a copy, engine rob_serpentfly)',
        'viewer_source': 'assets_source/worlds/mm9/models/mm9_dfly.glb',
        'viewer_models': [['dfly_a', 'mm9_dfly skin A (the new base, untiered)'],
                          ['dfly_b', 'mm9_dfly skin B (the new base, untiered)'],
                          ['dfly_c', 'mm9_dfly skin C (the new base, untiered)']],
        'summary': f'Base changed (user, {DATE}): a T on a copy of MM9\'s dragonfly, whose S-shaped serpent body '
                   'under dragonfly wings is Maestro\'s shape; the planned MM6 dragon had legs and bat wings. '
                   'The page shows the new base until the tiered candidate is built.',
    },
    'storm_elemental': {
        'base': f'worlds/mm6/models/mm6_djn.glb (MM6 djinn; base changed from mm6_aie1 by the user, {DATE})',
        'viewer_source': 'assets_source/worlds/mm6/models/mm6_djn.glb',
        'viewer_models': [['djn_a', 'mm6_djn skin A (the new base, untiered)'],
                          ['djn_b', 'mm6_djn skin B (the new base, untiered)'],
                          ['djn_c', 'mm6_djn skin C (the new base, untiered)']],
        'summary': f'Base changed (user, {DATE}): a T on MM6\'s djinn, whose muscular torso over a whirling tail is '
                   'Maestro\'s storm elemental; the planned MM6 air elemental was a whirlwind cone. It shares its '
                   'body with the Rise of Baa djinns. The page shows the new base until the tiered candidate is built.',
    },
}

YEARLING = {
    'id': 'dire_wolf', 'name': 'Dire Wolf Yearling', 'group': 'Wave 2 · T (colour tiers on a base)',
    'kind': 'Reuse (no model)', 'lane': 'L8', 'dir': 'rob_dire_wolf_claude', 'stem': 'mm8_wolf',
    'base': 'worlds/mm8/models/mm8_wolf.glb (MM8 dire wolf, installed; used as it is)', 'installed': False,
    'status': 'reuse', 'default_clip': None,
    'numbers': 'No model of its own: the draft binding points 910-912 at mm8_wolf, skin wolf_a',
    'summary': f'Reuses the installed MM8 wolf, skin wolf_a (user, {DATE}). Rise of Baa draws 910-912 with MM8\'s own '
               'Dire Wolf A sprite (m513, no tint) at Dire Wolf A\'s height (160) and radius (100); Maestro made no '
               'art for it.',
    'look': [],
    'tiers': [{'skin': 'wolf_a', 'label': 'Dire Wolf Yearling (910-912)', 'maestro': '', 'colours': 'MM8 wolf_a'}],
    'viewer_source': 'assets_source/worlds/mm8/models/mm8_wolf.glb',
    'viewer_models': [['wolf_a', 'mm8_wolf skin A (as installed; used for 910-912)']],
    'pics': [],
}

PENDING_TIERS = {
    'serpentfly': [('a', 'Serpentfly (724)', 'xm1028'), ('b', 'Venom Serpentfly (725)', 'xm1029'),
                   ('c', 'Plague Serpentfly (726)', 'xm1030')],
    'storm_elemental': [('a', 'Whispering Elemental (817)', 'xm1034'), ('b', 'Tempest Elemental (818)', 'xm1035'),
                        ('c', 'Storm Elemental (819)', 'xm1036')],
}


def write(path, data):
    tmp = path.with_name(f'.{path.name}.tmp')
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + '\n')
    os.replace(tmp, path)


def main():
    data = json.loads(PATH.read_text())
    data['families'] = [r for r in data['families'] if r['id'] not in ('spider', 'fire_elemental')]
    rows = {r['id']: r for r in data['families']}
    for d in data['decisions']:
        if d['id'] in ANSWERS:
            d['answered'] = ANSWERS[d['id']]
    for fam, change in REBASED.items():
        r = rows[fam]
        if r.get('status') == 'blocked':  # not yet published as a candidate
            r.update(change)
            r['kind'] = 'T (base changed)'
            r['look'] = [f'Base changed by the user ({DATE}); the tiered candidate is in progress.']
            r['pics'] = [p for p in r['pics'] if 'silhouette_alt' in p[0]] + \
                        [['review/silhouette_vs_maestro.png', 'The first silhouette check, against the planned base']]
        pending = ROB.parent / r['dir'] / 'work' / 'row.json'
        if not pending.exists():
            write(pending, {
                'id': fam, 'name': r['name'], 'group': r['group'], 'kind': 'T (base changed)', 'lane': 'L8',
                'dir': r['dir'], 'stem': f'rob_{fam}', 'base': change['base'], 'installed': False,
                'status': 'candidate', 'default_clip': None, 'numbers': '', 'summary': '', 'look': [],
                'tiers': [{'skin': f'rob_{fam}_{x}', 'label': label, 'maestro': m, 'colours': ''}
                          for x, label, m in PENDING_TIERS[fam]],
                'pics': [[p[0], p[1]] for p in r['pics']]})
            print('PENDING', pending)
    if 'dire_wolf' not in rows:
        data['families'].append(YEARLING)
    else:
        rows['dire_wolf'].update(YEARLING)
    hydra = rows['hydra']
    note = f'Five heads kept (user, {DATE}): Maestro\'s Plague Hydra draws three.'
    hydra['look'] = [note] + [x for x in hydra['look'] if 'three' not in x.lower() or 'head' not in x.lower()]
    write(PATH, data)
    print('WROTE', PATH)


if __name__ == '__main__':
    main()
