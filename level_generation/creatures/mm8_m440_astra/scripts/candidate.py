"""Cook only the two exported models and the proposed rows in the local overlay."""
import difflib,hashlib,subprocess,sys,shutil
from pathlib import Path
P=Path(__file__).resolve().parents[1]
repo=P.parents[2]
folder=Path('worlds/mm8/models')
cand=P/'work/cand'
cooked=cand/'cooked'
ready=P/'ready'
rel=folder/'actors.yml'
original=(repo/'assets_dev'/rel).read_text()
assert original.count('worlds/mm8/models/mm8_m440_club.glb')==3
changed=original.replace('worlds/mm8/models/mm8_m440_club.glb','worlds/mm8/models/mm8_m440_club_astra.glb')
(cooked/folder).mkdir(exist_ok=True,parents=True)
(cooked/rel).write_text(changed)
patch=''.join(difflib.unified_diff(original.splitlines(True),changed.splitlines(True),
                                 'a/assets_dev/'+str(rel),'b/assets_dev/'+str(rel)))
assert patch.count('+  - model:')==3
(ready/'actors_rows.patch').write_text(patch)
paths=[ready/'actors_rows.patch']
for name in ['mm8_m440.glb','mm8_m440_club_astra.glb']:
    dst=cand/'source'/folder/name
    dst.parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(P/'export'/name,dst)
    subprocess.run([sys.executable,'-B',repo/'tools/cook_models.py','--profile','desktop',
                    '--source',cand/'source','--output',cooked,'--only',folder/name],check=True)
    assert (cooked/folder/name).is_file()
    shutil.copyfile(dst,ready/name)
    paths.append(ready/name)
(ready/'sha256.txt').write_text(''.join(f'{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}\n' for f in paths))
