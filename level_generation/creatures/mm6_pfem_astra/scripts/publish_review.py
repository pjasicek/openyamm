"""Copy only a passing far-level candidate into this project's export and collect the switch renders."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

p = Path(__file__).resolve().parents[1]
far = p / 'work/far' / p.name
result = json.loads((far / 'result.json').read_text())
assert result['accepted'] and result['passed']
step = result['chosen']
source = far / (step + '.glb')
subprocess.run([sys.executable, p.parent / 'lod_repair_claude/scripts/verify_far_only.py',
                p / 'work/variants.glb', source], check=True)
(p / 'export').mkdir(exist_ok=True)
shutil.copyfile(source, p / 'export' / (p.name + '.glb'))
out = p / 'review/lods'
out.mkdir(exist_ok=True)
audit = far / ('audit_' + step)
shutil.copyfile(audit / 'scores.tsv', out / 'scores.tsv')
for picture in (audit / step).glob('lod*.png'):
    shutil.copyfile(picture, out / picture.name)
assert len(list(out.glob('lod*.png'))) == 12
for level, size in enumerate((450, 180, 72), start=1):
    pairs = [out / f'lod{i}_{view}.png' for view in ('front', 'q34', 'side') for i in [level-1, level]]
    subprocess.run(['montage', *pairs, '-tile', '2x3' if level == 1 else '6x1',
                    '-geometry', f'{size}x{size}+0+0', out / f'switch_{size}.png'], check=True)
