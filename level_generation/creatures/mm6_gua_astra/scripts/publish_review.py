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
scripts = p.parent / 'lod_repair_claude/scripts'
sys.path.insert(0,str(scripts))
from repair import passes, scores
from far_mail import balance

out = p / 'review/lods'
out.mkdir(exist_ok=True)
bake = balance(far, step)
source = far/'guard.glb'
subprocess.run([sys.executable, scripts/'apply_bake.py', far/(step+'.built.glb'), 'Guard',
                bake, source, '2,3'], check=True)
audit = far/'guard_audit'
subprocess.run([scripts/'audit.sh', audit, source], check=True)
table = scores(audit)
assert all(passes(table['guard', level], level, table['guard', 1]) for level in (2,3)), table
subprocess.run([sys.executable, p.parent / 'lod_repair_claude/scripts/verify_far_only.py',
                p / 'work/variants.glb', source], check=True)
(p / 'export').mkdir(exist_ok=True)
shutil.copyfile(source, p / 'export' / (p.name + '.glb'))
shutil.copyfile(audit / 'scores.tsv', out / 'scores.tsv')
for picture in (audit / source.stem).glob('lod*.png'):
    shutil.copyfile(picture, out / picture.name)
assert len(list(out.glob('lod*.png'))) == 12
for level, size in enumerate((450, 180, 72), start=1):
    pairs = [out / f'lod{i}_{view}.png' for view in ('front', 'q34', 'side') for i in [level-1, level]]
    subprocess.run(['montage', *pairs, '-tile', '2x3' if level == 1 else '6x1',
                    '-geometry', f'{size}x{size}+0+0', out / f'switch_{size}.png'], check=True)
