#!/usr/bin/env python3
"""Write the rat's row in rise_of_baa/viewer/families.json for the redo (user 2026-12-10: darker T, collar removed)."""
import json
from pathlib import Path

path = Path(__file__).resolve().parents[2] / 'rise_of_baa' / 'viewer' / 'families.json'
data = json.loads(path.read_text())
row = next(f for f in data['families'] if f['id'] == 'rat')
row['numbers'] = ('LOD0 4,178 triangles (MM6 4,560 less the collar\'s 382; LOD1 2,066, LOD2 1,098, LOD3 570); '
                  '4 regions: tail and ears, fur, eyes, bare skin of face, legs and belly; covers 99 % of the front '
                  'silhouette')
colours = {
    'rob_rat_a': 'fur #1c1b1a, face/legs/belly #3a3433, tail/ears #68504c, eyes #857c3a',
    'rob_rat_b': 'fur #2e2620, face/legs/belly #463b3a, tail/ears #856863, eyes #9a221c',
    'rob_rat_c': 'fur #25243d, face/legs/belly #3c3750, tail/ears #7d697a, eyes #4a5ad0',
}
for tier in row['tiers']:
    tier['colours'] = colours[tier['skin']]
row['summary'] = ('Redone to the user\'s choice "darker T, collar removed" (2026-12-10). The MM6 rat without its '
                  'spiked collar (the ten stud parts dropped from LOD0-2 and the shadow meshes; the band under them '
                  'drawn as fur). Fur from the darkest third of Maestro\'s bodies: near-black, near-black with a warm '
                  'brown cast, blue-black. Face, legs and belly a dusky grey-pink; the tail and ears stay pink-brown. '
                  'Rig and clips are the base\'s.')
row['look'] = [
    'Maestro\'s Plague Rat has small glowing blue flecks and spikes along the back and a blue band at the tail root; '
    'only its blue-black colour is carried over.',
    'Eyes are MM6\'s large eyeballs in Maestro\'s colours; his rats have small eyes.',
    'The neck where the collar sat shows MM6\'s seam as a slightly darker ring (it takes the fur colour).',
]
path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + '\n')
print('WROTE', path)
