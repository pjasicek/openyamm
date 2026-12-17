#!/usr/bin/env python3
"""Lane L6: pending composite rows (rob_<id>_claude/work/row.json) of the wave-1 R families, for
rob_review_viewer.py (which reads a pending row when the family is not yet in viewer/families.json) and, after the
coordinator's word and the install, publish_row.py. Numbers, summary and look are filled per family below; tiers carry
the held prop (the base's installed attachment, shown rigid on its joint). Usage: l6_rows.py <family> [...]"""
import json
import os
import sys
from pathlib import Path

CREATURES = Path(__file__).resolve().parents[2]
GROUP = 'Wave 1 · R (retextures of a base)'

ROWS = {
    'servant': {
        'name': 'Servant of Baa',
        'base': 'worlds/mm7/models/mm7_m274.glb (MM7 Mage; mesh, skin, sockets, clips and LODs kept)',
        'tiers': [
            {'skin': 'rob_servant_a', 'label': 'Servant of Baa (685)', 'maestro': 'xm1094',
             'colours': 'red check coat, cream front panel, brown belt, braided brown beard, red boots',
             'prop': ['assets_source/worlds/mm7/models/mm7_m274_staff.glb', 'Staff']},
        ],
    },
    'devotee': {
        'name': 'Devotee and Worshipper of Baa',
        'base': 'worlds/mm6/models/mm6_sor1.glb (MM6 Sorcerer; mesh, skin, sockets, clips and LODs kept)',
        'tiers': [
            {'skin': 'rob_devotee_a', 'label': 'Devotee / Worshipper of Baa (686-688)', 'maestro': 'xm1019',
             'colours': 'turquoise satin robe, gold ankh, white sash with a sun medallion, flames at the hem, bald',
             'prop': ['assets_source/worlds/mm6/models/mm6_sor1_staff.glb', 'B_Staff']},
        ],
    },
    'crossbowman': {
        'name': 'Crossbowman, Veteran Crossbowman and Marksman of Baa',
        'base': 'worlds/mm7/models/mm7_m154.glb (MM7 Archer; mesh, skin, sockets, clips and LODs kept)',
        'tiers': [
            {'skin': 'rob_crossbowman_a', 'label': 'Crossbowman of Baa (706)', 'maestro': 'xm1004',
             'colours': 'kettle hat with horns, white hood, blue tunic with a white griffin, white and blue hose, brown boots',
             'prop': ['assets_source/worlds/mm7/models/mm7_m154_bow.glb', 'Bow']},
            {'skin': 'rob_crossbowman_b', 'label': 'Veteran Crossbowman (707)', 'maestro': 'xm1005',
             'colours': 'mail coif, plate pauldrons and arms, blue tunic with a white griffin, steel greaves',
             'prop': ['assets_source/worlds/mm7/models/mm7_m154_bow.glb', 'Bow']},
            {'skin': 'rob_crossbowman_c', 'label': 'Marksman of Baa (708)', 'maestro': 'xm1006',
             'colours': 'mail coif, silver gorget and pauldrons, yellow-green tunic with a dark tree, thigh boots',
             'prop': ['assets_source/worlds/mm7/models/mm7_m154_bow.glb', 'Bow']},
        ],
    },
    'recruit': {
        'name': 'Recruit, Footman and Militia of Baa',
        'base': 'worlds/mm7/models/mm7_m226.glb (MM7 Fighter Leather; mesh, skin, sockets, clips and LODs kept)',
        'tiers': [
            {'skin': 'rob_recruit_a', 'label': 'Recruit of Baa (700)', 'maestro': 'xm1059',
             'colours': 'sleeveless black leather vest with spiked pauldrons, leather neck wrap, blond ponytail, brown boots',
             'prop': ['assets_source/worlds/mm7/models/mm7_m226_sword.glb', 'Sword']},
            {'skin': 'rob_recruit_b', 'label': 'Footman of Baa (701)', 'maestro': 'xm1058',
             'colours': 'bare chest with a leather harness, studded sleeves, black gloves and boots, dark ponytail',
             'prop': ['assets_source/worlds/mm7/models/mm7_m226_sword.glb', 'Sword']},
            {'skin': 'rob_recruit_c', 'label': 'Militia of Baa (702)', 'maestro': 'xm1060',
             'colours': 'steel helmet, spiked steel pauldrons, bracers and leg plates, black vest with a steel sash',
             'prop': ['assets_source/worlds/mm7/models/mm7_m226_sword.glb', 'Sword']},
        ],
    },
    'prophet': {
        'name': 'Prophet of Baa',
        'base': 'worlds/mm7/models/mm7_m174.glb (MM7 Cleric; sun crown cut, skin, sockets, clips and LODs kept)',
        'tiers': [
            {'skin': 'rob_prophet_a', 'label': 'Prophet of Baa (693, 696-699)', 'maestro': 'xm1021',
             'colours': 'see TIERS.md (xm1021): one master set for every row',
             'prop': ['level_generation/creatures/rob_prophet_claude/export/rob_prophet_halo.glb', 'B_Head']},
        ],
    },
}


def main():
    for fid in sys.argv[1:]:
        spec = ROWS[fid]
        path = CREATURES / f'rob_{fid}_claude' / 'work' / 'row.json'
        old = json.loads(path.read_text()) if path.exists() else {}
        row = {
            'id': fid, 'name': spec['name'], 'group': GROUP, 'kind': 'R', 'lane': 'L6',
            'dir': f'rob_{fid}_claude', 'stem': f'rob_{fid}', 'base': spec['base'],
            'installed': old.get('installed', False), 'status': old.get('status', 'candidate'),
            'default_clip': 'Standing', 'numbers': old.get('numbers', ''), 'summary': old.get('summary', ''),
            'look': old.get('look', []), 'tiers': spec['tiers'], 'pics': old.get('pics', []),
        }
        tmp = path.with_name('.row.json.tmp')
        tmp.write_text(json.dumps(row, indent=1, ensure_ascii=False) + '\n')
        os.replace(tmp, path)
        print('ROW', path)


main()
