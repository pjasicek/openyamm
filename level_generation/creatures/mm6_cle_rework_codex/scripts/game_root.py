"""Cook only the two staged models, then build a private development asset tree for preinstall review."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import yaml

project=Path(__file__).resolve().parents[1]
repo=project.parents[2]
work=project/'work'
source=work/'cook_source'
cooked=work/'cooked'
models=Path('worlds/mm6/models')
(source/models).mkdir(parents=True,exist_ok=True)
for path in (project/'export').glob('*.glb'):
    shutil.copyfile(path,source/models/path.name)
subprocess.run([sys.executable,str(repo/'tools/cook_models.py'),'--source',str(source),'--output',str(cooked),
                '--profile','desktop','--only','worlds/mm6/models/mm6_cle*.glb'],check=True,cwd=repo)
full=yaml.safe_load((repo/'assets_dev'/models/'actors.yml').read_text())
entries={a['descriptor']:a for a in yaml.safe_load((project/'export/actors.yml').read_text())['actors']}
assert len(entries)==3
full['actors']=[entries.get(a['descriptor'],a) for a in full['actors']]
(cooked/models/'actors.yml').write_text(yaml.safe_dump(full,sort_keys=False))
# PhysicsFS disallows references outside its mounted root. Hardlink the unchanged base, replacing only private names.
private=work/'preview_assets'
private.mkdir(exist_ok=True)
if not (private/'engine').exists():
    subprocess.run(['cp','-al',str(repo/'assets_dev')+'/.',str(private)],check=True)
for path in cooked.rglob('*'):
    if not path.is_file():continue
    dest=private/path.relative_to(cooked)
    dest.parent.mkdir(parents=True,exist_ok=True)
    scratch=dest.with_name(dest.name+'.tmp-candidate')
    shutil.copyfile(path,scratch)
    scratch.replace(dest)
assert (private/models/'mm6_cle.glb').read_bytes()==(cooked/models/'mm6_cle.glb').read_bytes()
print(private)
