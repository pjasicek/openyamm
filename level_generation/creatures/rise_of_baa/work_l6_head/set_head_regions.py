"""Per-family head_regions allowlists in scripts/head_split.json (l6_head_regions.py): the servant's red check coat
rule took 24 % of its warm face, the crossbowman's brown leather rule 11-13 % of its face; neither material is on
those heads."""
import json
from pathlib import Path

C = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
SET = {
    'servant': (['cream panel and gold trim'], 'head regions: only the gold trim (beard beads); the red check coat '
                'rule (hue 0-18) took the warm face skin and recoloured it red'),
    'crossbowman': ([], 'head regions: none; the brown leather rules (hue 10-40) took face skin and turned it brown, '
                    'and no leather is on the head'),
}
for f, (names, note) in SET.items():
    p = C / f'rob_{f}_claude' / 'scripts' / 'head_split.json'
    d = json.loads(p.read_text())
    d['head_regions'] = names
    d['head_regions_comment'] = note
    p.write_text(json.dumps(d, indent=1) + '\n')
    print(f, d['head_regions'])
