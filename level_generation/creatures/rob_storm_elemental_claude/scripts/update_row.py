#!/usr/bin/env python3
"""Fill rob_storm_elemental's pending row (work/row.json) for the candidate on MM6's djinn; written atomically."""
import json
import os
from pathlib import Path

p = Path(__file__).resolve().parents[1] / 'work' / 'row.json'
row = json.loads(p.read_text())
row.pop('viewer_source', None)
row.pop('viewer_models', None)
row.update({
    'status': 'candidate',
    'default_clip': 'Standing',
    'numbers': 'LOD0 8,443 triangles (the base\'s; LOD1 4,220, LOD2 2,108, LOD3 1,050); 4 regions: skin, armband '
               'gems, tail (new), bands, belt, earrings and beard (new); covers 100 % of the front silhouette; '
               'a soft glow on the tail\'s swirl strands (about 8 % of the atlas)',
    'summary': 'Candidate on MM6\'s djinn (base chosen by the user, 2026-12-10), tinted all over so no gold or hair '
               'reads. Whispering Elemental: bright cyan with a cyan whirl tail; Tempest Elemental: a paler, whiter '
               'cyan; Storm Elemental: a darker teal whose tail glows blue-white. Every tail glows softly along its '
               'swirl strands.',
    'look': [
        'Translucency is not reachable with ramps: the body is opaque cyan / teal.',
        'Storm Elemental\'s white, pink and blue lightning streaks are a pattern and are missing; its tail glows '
        'blue-white along MM6\'s swirl strands instead.',
        'MM6\'s tail curls to a point (Maestro: a straight tornado column); the topknot, pointed ears, beard and the '
        'arm, wrist and waist bands remain as relief in the body colour.',
        'Tempest Elemental: the bands, topknot and beard read a shade more cyan than its whitened skin; Maestro\'s B is about as cyan as A with white patches, ours is paler throughout.',
        'The tail glow (all tiers, pulse 0.2 / 2.5 s) needs a check in game with bloom on and off.',
    ],
})
colours = {
    'rob_storm_elemental_a': 'body #2cc8dc bright cyan, tail #40d0e0 cyan, glow cyan',
    'rob_storm_elemental_b': 'body #62d2da pale cyan with white highlights, tail #80d8de, glow pale cyan',
    'rob_storm_elemental_c': 'body #1e6a72 dark teal, tail #2c8088, glow blue-white',
}
for t in row['tiers']:
    t['colours'] = colours[t['skin']]
row['pics'] = [
    ['review/tiers_vs_maestro.png', 'Maestro vs ours, every tier: front, three-quarter, side'],
    ['review/silhouette_alt_mm6_djn.png', 'Silhouette check: Maestro\'s standing views above MM6\'s djinn (the base)'],
    ['review/silhouette_vs_maestro.png', 'The first silhouette check, against the earlier planned base (MM6 air elemental)'],
    ['review/shots_sheet_a.png', 'Whispering Elemental (A): viewer shots'],
    ['review/shots_sheet_b.png', 'Tempest Elemental (B): viewer shots'],
    ['review/shots_sheet_c.png', 'Storm Elemental (C): viewer shots'],
]
tmp = p.with_name('.row.json.tmp')
tmp.write_text(json.dumps(row, indent=1, ensure_ascii=False) + '\n')
os.replace(tmp, p)
print('row updated', p)
