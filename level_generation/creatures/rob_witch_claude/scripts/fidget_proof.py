"""Fidget v9/v10 contact proof using the installed viewer's genuine level-zero skinned body and held wand."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
AUDIT = PROJECT.parent / 'rise_of_baa' / 'audit_20261212' / 'scripts'
sys.path.insert(0, str(AUDIT))
from fix_capture_f4 import read_glb, bake_skin, attach_prop, finish

out = PROJECT / 'review/fidget'
view = out / 'viewer'
temp = PROJECT / 'work/fidget'
shutil.copytree(PROJECT / 'review/viewer', view, ignore=shutil.ignore_patterns('*.glb'), dirs_exist_ok=True)
html = view / 'index.html'
html.write_text(html.read_text().replace('"../../../mm6_goblin/', '"/level_generation/creatures/mm6_goblin/'))
js = view / 'review.js'
js.write_text(js.read_text().replace('model=gltf.scene;', 'model=gltf.scene;model.traverse(o=>{if(o.isSkinnedMesh)'
                                     'o.frustumCulled=false;});window.__auditNoCull=1;'))
manifest = view / 'manifest.json'
man = json.loads(manifest.read_text())
plan = {'viewer': str(view.relative_to(REPO)), 'family': 'witch', 'tiers': []}
man['models'] = []
shots = []
for name, camera, target, time in [
    ('front', [-.17, .99, .69], [-.17, .95, .015], 1.4375),
    ('side', [-.78, .93, .12], [-.17, .95, .015], 1.4375),
    ('back', [-.22, 1, -.62], [-.17, .95, .015], 1.4375),
    ('under', [-.19, .62, -.08], [-.17, .95, .015], 1.4375),
    ('approach', [0, 1, 2.5], [0, 1, .015], .925),
    ('peak', [0, 1, 2.5], [0, 1, .015], 1.4375),
    ('depart', [0, 1, 2.5], [0, 1, .015], 2.275),
    ('full', [0, .9, 3.7], [0, .9, .015], 1.4375),
]:
    shots.append(dict(name=name, camera=camera, target=target, t=time, clip='Fidget'))
for skin in ['wi_a', 'wi_b']:
    for variant, body in [('v9', temp / 'pre/rob_witch.glb'), ('v10', temp / 'rob_witch.glb')]:
        tid = f'{skin}_{variant}'
        dst = view / f'{tid}.glb'
        bake_skin(*read_glb(body), skin, dst)
        finish(dst)
        attach_prop(dst, PROJECT / 'export/rob_witch_wand.glb', 'Wand')
        sha = hashlib.sha256(dst.read_bytes()).hexdigest()
        man['models'].append(dict(id=tid, label=tid, revision=variant, url=f'{dst.name}?v={sha[:12]}', sha256=sha))
        plan['tiers'].append({'id': tid, 'shots': shots})
        for shot in shots:
            (out / tid / 'raw' / (shot['name'] + '.jpg')).unlink(missing_ok=True)
man.update(default_model=man['models'][0]['id'], model=man['models'][0]['url'], model_sha256=man['models'][0]['sha256'])
manifest.write_text(json.dumps(man, indent=1) + '\n')
(out / 'plan.json').write_text(json.dumps(plan, indent=1) + '\n')
subprocess.run(['timeout', '-k', '20', '300', 'node', AUDIT / 'capture.mjs', out / 'plan.json', out, '8912'],
               cwd=REPO, check=True)
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
for skin in ['wi_a', 'wi_b']:
    sheet = Image.new('RGB', (4*410, 4*440), (29, 33, 40))
    draw = ImageDraw.Draw(sheet)
    for i, shot in enumerate(shots):
        for j, variant in enumerate(['v9', 'v10']):
            tid = f'{skin}_{variant}'
            x, y = 410*(i % 4), 440*(2*(i//4) + j)
            name = shot['name']
            draw.text((x+10, y+5), f"{skin}  {variant}   {name}   {shot['t']:.3f}s", font=font)
            img = Image.open(out / tid / 'raw' / (name + '.jpg'))
            sheet.paste(img.resize((400, 400), Image.Resampling.LANCZOS), (x+5, y+32))
    sheet.save(out / f'{skin}_before_after.jpg', quality=94)
