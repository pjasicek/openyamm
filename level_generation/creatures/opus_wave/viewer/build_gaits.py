#!/usr/bin/env python3
"""Writes data_gaits.js: walks and runs of the 15 earlier characters, installed (old) against repaired (new), from ../work/gait_candidates*.json.

Page: opus_wave/viewer/index.html?set=gaits. Both sides use today's bindings; only the clips differ. Run again whenever a candidate changes.
"""
import json
from pathlib import Path

from build_data import CREATURES, HERE, ROLES, ROOT, UP, rows, side

ORDER = ['mm6_gua', 'mm6_mep', 'mm6_nobl', 'mm7_m332', 'mm7_m352', 'mm7_m362', 'mm7_m342', 'mm6_sor1', 'mm6_dru1', 'mm6_cle',
         'mm6_pmn2', 'mm6_figc', 'mm7_m372', 'mm7_m406', 'mm7_m426']
UNUSED = {'mm6_mep'}      # only clips the game never plays were over the limit: nothing to install
NAMES = {'mm6_gua': 'Guard', 'mm6_nobl': 'Swordsman (nobleman)', 'mm7_m332': 'Elf villager', 'mm7_m352': 'Villager in a tunic', 'mm7_m362': 'Villager with puffed sleeves',
         'mm7_m342': 'Village woman', 'mm7_m372': 'Village woman 2', 'mm6_sor1': 'Sorcerer', 'mm6_dru1': 'Druidess', 'mm6_cle': 'Cleric', 'mm6_pmn2': 'Mage (Xeen: Madman)',
         'mm6_figc': 'Fighter in chain mail', 'mm7_m406': 'Swordsman (MM7)', 'mm7_m426': 'Warlock'}
KEEP = {'standing', 'walking', 'run', 'sprint'}


def main():
    candidates = {}
    for path in sorted((CREATURES / 'opus_wave/work').glob('gait_candidates*.json')):      # one file per agent
        candidates.update(json.loads(path.read_text()))
    candidates = {model: entry for model, entry in candidates.items() if (ROOT / entry['new']).exists() and model not in UNUSED}
    for model, entry in candidates.items():                 # installed since: the old one is in the backup
        backup = CREATURES / f'opus_wave/work/before_gait_install/{model}.glb'
        entry['old'] = str(backup.relative_to(ROOT)) if backup.exists() else entry['old']
    result = []
    for model in sorted(candidates, key=ORDER.index):
        entry, world = candidates[model], model[:3]
        bindings = rows((ROOT / f'assets_dev/worlds/{world}/models/actors.yml').read_text(), model)
        source = ROOT / f'assets_source/worlds/{world}/models'
        sides = {}
        for key in ('old', 'new'):
            info = side(model, ROOT / entry[key], bindings, lambda f: source / f)
            info['clips'] = {role: clip for role, clip in info['clips'].items() if role in KEEP}
            info['extra'] = [clip for clip in entry['clips'] if clip not in info['clips'].values()]
            info['impact'] = {}
            sides[key] = info
        tiers = []
        for row in bindings:
            if row['skin'] not in [t['skin'] for t in tiers]:
                tiers.append({'skin': row['skin'], 'label': row['descriptor']})
        used = [clip for clip in sides['new']['clips'].values() if clip in entry['clips']]
        result.append({'id': model, 'name': NAMES.get(model, entry['name']), 'world': world.upper(), 'tiers': tiers, **sides,
                       'look': entry.get('look') or 'Repaired: ' + ', '.join(dict.fromkeys(used + entry['clips'])) + '. Nothing else changed.',
                       'pictures': [[UP + entry['strip'], 'Old and new in stills, front and side']] if entry.get('strip') else []})
    (HERE / 'data_gaits.js').write_text('// Written by build_gaits.py; do not edit.\nexport const ROLES = ' + json.dumps(ROLES)
                                        + ';\nexport const DATA = ' + json.dumps(result, indent=1) + ';\n')
    print(len(result), 'characters', [(r['id'], r['new']['clips'], r['new']['extra']) for r in result])


if __name__ == '__main__':
    main()
