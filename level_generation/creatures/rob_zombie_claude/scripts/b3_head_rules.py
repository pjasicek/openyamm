#!/usr/bin/env python3
"""rob_zombie T2R (lane B3): scripts/tier_regions.json gets the body's regions (b3_regions_<t>.json: trousers; flesh on A)
in l6_regions form per tier, and scripts/head_split.json "head_regions": ["flesh"] (only tier A's flesh region may take head
texels), so rise_of_baa/scripts/l6_head_regions.py writes the head mask on the body's channel order: the head skin
follows the body flesh ramp, the rest of the head shows its paint; l6_compose_head.py finds no skin region (the seam is matched to the same tier's body paint).
Usage: b3_head_rules.py"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
rules = {'comment': 'rob_zombie T2R (lane B3): written by scripts/b3_head_rules.py from b3_regions_<t>.json (the body '
                    'build uses b3_regions.py; this file only feeds l6_head_regions.py and l6_compose_head.py).'}
for t in 'ab':
    cfg = json.load(open(HERE / 'scripts' / f'b3_regions_{t}.json'))
    rules[t] = [{k: v for k, v in r.items() if k in ('name', 'hue', 'sat', 'val', 'y')} | {'target': 'identity'}
                for r in cfg['regions']]
json.dump(rules, open(HERE / 'scripts' / 'tier_regions.json', 'w'), indent=1)
hs = json.load(open(HERE / 'scripts' / 'head_split.json'))
hs['head_regions'] = ['flesh']
json.dump(hs, open(HERE / 'scripts' / 'head_split.json', 'w'), indent=1)
print("WROTE tier_regions.json, head_split.json head_regions [flesh]")
