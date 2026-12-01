#!/usr/bin/env python3
"""Region ramps of the Annihilator (CLAUDE_CREATURE_TEXTURES.md): one shared graded paint, four regions (R red armour,
G metal: silver frame, steel legs and blades, gunmetal barrels; B accents: purple fins, magenta lines, blue cables;
A lights). Only Robot B (Darkside image 2, one palette) uses this body, so one skin: annihilator_a reproduces the
native look (the graded paint itself). The mask lets a later row recolour armour, metal, accents and lights by
numbers only. Writes textures/annihilator_ramps.json with the fit report."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'claude_shared'))
import region_variants as RV

base = RV.load_srgb(ROOT / 'textures/annihilator_basecolor_graded.png', 1024)
mask = Image.open(ROOT / 'textures/annihilator_region_mask.png')
ramps, report = {'annihilator_a': []}, {}
for channel, name in (('R', 'armour'), ('G', 'metal'), ('B', 'accents'), ('A', 'lights')):
    weight = np.asarray(mask.getchannel(channel), np.float64) / 255.0
    r, rep = RV.fit_ramps(base, {'annihilator_a': base}, weight)
    ramps['annihilator_a'].append(r['annihilator_a']); report[name] = rep
out = {'variants': ['annihilator_a'],
       'materials': [{'base': 'Annihilator_A', 'prefix': 'Annihilator', 'mask': 'annihilator_region_mask.png',
                      'ramps': ramps}],
       'regions': ['R red armour', 'G metal (silver, steel, gunmetal)', 'B accents (purple, magenta, blue)',
                   'A lights (bores, chest orb, teal chest lights, lime gun lights)'],
       'fit_report': report}
json.dump(out, open(ROOT / 'textures/annihilator_ramps.json', 'w'), indent=1)
print('RAMPS', json.dumps(report))
