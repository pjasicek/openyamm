"""Stages the Rise of Baa normal-map cook sidecars for the six plate woman GLBs: the text of the existing
rob_plate_woman.cook.yml (rob_normal_sidecars.py's header and keys, unchanged) for each. That generator stops at
rob_ancient_vampire's hand-merged sidecar before it reaches these. Args: <stage dir>"""
import sys
from pathlib import Path

models = Path('/home/pjasicek/github/OpenYAMM/assets_source/engine/models')
text = (models / 'rob_plate_woman.cook.yml').read_text()
assert 'normal_scale: {desktop: 1, android: 0.5}' in text and 'normal_relief: {target: 0.25, max: 3}' in text
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
for n in ('rob_plate_woman', 'rob_plate_woman_b', 'rob_plate_woman_c', 'rob_plate_woman_sword',
          'rob_plate_woman_b_sword', 'rob_plate_woman_c_sword'):
    assert not (models / f'{n}.cook.yml').exists() or n == 'rob_plate_woman', n
    (out / f'{n}.cook.yml').write_text(text)
    print(n, 'staged')
