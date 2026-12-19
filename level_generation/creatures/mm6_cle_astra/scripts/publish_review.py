"""Copy only a passing far-level candidate into this project's export and collect the switch renders."""
from pathlib import Path
import shutil
import subprocess
import sys

p = Path(__file__).resolve().parents[1]
far = p / 'work/locked'
scripts = p.parent / 'lod_repair_claude/scripts'
sys.path.insert(0,str(scripts))
from repair import passes, scores
from far_maps import balance


out = p / 'review/lods'
out.mkdir(exist_ok=True)
bake = balance(far)
source = far/'cleric.glb'
subprocess.run([sys.executable, scripts/'apply_bake.py', p/'work/reduced.glb', 'Cleric',
                bake, source, '2,3'], check=True)
audit = far/'cleric_audit'
subprocess.run([scripts/'audit.sh', audit, source], check=True)
table = scores(audit)
assert all(passes(table['cleric', level], level, table['cleric', 1]) for level in (2,3)), table
subprocess.run([sys.executable, p.parent / 'lod_repair_claude/scripts/verify_far_only.py',
                p / 'work/near.glb', source], check=True)

(p / 'export').mkdir(exist_ok=True)
shutil.copyfile(source, p / 'export' / 'mm6_cle.glb')
shutil.copyfile(audit / 'scores.tsv', out / 'scores.tsv')
# Inspect these three native angles at the switch sizes as one contact sheet.
from PIL import Image
for level, size in enumerate((450,180,72),1):
    canvas=Image.new('RGB',(size*2,size*3),'#2c3138')
    for j,view in enumerate(('front','q34','side')):
        for k in (0,1):
            im=Image.open(audit/source.stem/f'lod{level-1+k}_{view}.png').convert('RGBA')
            im=im.resize((size,size),Image.Resampling.LANCZOS)
            canvas.paste(im,(k*size,j*size),im)
    canvas.save(p/f'review/s4/switch_{size}.png')
