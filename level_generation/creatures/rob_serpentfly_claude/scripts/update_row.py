#!/usr/bin/env python3
"""Fill rob_serpentfly's pending row (work/row.json) for the candidate on MM9's dragonfly; written atomically."""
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
    'head_lift': ['Standing', 'Scene Root'],
    'numbers': 'LOD0 5,867 triangles (the base\'s: body 4,907, wings 960; LOD1 2,930, LOD2 1,019, LOD3 313); '
               'body regions scales, belly, eyes and head + tail end (new, in MM9\'s mouth channel, graded by '
               'height), wing membrane; covers 96 % of the front silhouette',
    'summary': 'Candidate on a copy of MM9\'s dragonfly (base chosen by the user, 2026-12-10). Serpentfly: grass-green '
               'scales with a lighter belly, green eyes and pale pinkish-white wings; Venom Serpentfly: dark red with '
               'red eyes and the same pale wings; Plague Serpentfly: green at the front fading to blue-violet towards '
               'the tail, a blue-violet head with purple eyes and cyan wings.',
    'look': [
        'No back spines: MM9\'s dragonfly has none (Maestro: pale green on A, red on B and C).',
        'Wings keep MM9\'s dark oval spots; Maestro\'s are pale and finely veined. C\'s dark blue wing bands '
        '(a pattern) are missing: the wings are cyan throughout.',
        'Plague Serpentfly: the head and the tail end share one blue-violet (Maestro: a purple head, a deep blue '
        'tail and a purple tip).',
        'The mouth shows MM9\'s pink on every tier (its region was freed for C\'s head and tail); the eyes are MM9\'s '
        'large orbs.',
    ],
})
colours = {
    'rob_serpentfly_a': 'scales #405a26 grass green, belly #56702e, eyes #38c030, wings #e2d0ce pale pink-white',
    'rob_serpentfly_b': 'scales #461619 dark red, belly #561d1e, eyes #e02a20, wings #e2d0ce pale pink-white',
    'rob_serpentfly_c': 'scales #26721c green fading to #2c1c98 blue-violet at the tail, head #2c1c98, '
                        'eyes #8a60e8 purple, wings #6cdcec cyan',
}
for t in row['tiers']:
    t['colours'] = colours[t['skin']]
row['pics'] = [
    ['review/tiers_vs_maestro.png', 'Maestro vs ours, every tier: front, three-quarter, side'],
    ['review/silhouette_alt_mm9_dfly.png', 'Silhouette check: Maestro\'s standing views above MM9\'s dragonfly (the base)'],
    ['review/silhouette_vs_maestro.png', 'The first silhouette check, against the earlier planned base (MM6 dragon)'],
    ['review/shots_sheet_a.png', 'Serpentfly (A): viewer shots'],
    ['review/shots_sheet_b.png', 'Venom Serpentfly (B): viewer shots'],
    ['review/shots_sheet_c.png', 'Plague Serpentfly (C): viewer shots'],
]
tmp = p.with_name('.row.json.tmp')
tmp.write_text(json.dumps(row, indent=1, ensure_ascii=False) + '\n')
os.replace(tmp, p)
print('row updated', p)
