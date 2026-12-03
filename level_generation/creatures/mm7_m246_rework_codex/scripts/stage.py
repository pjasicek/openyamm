"""Private desktop cook plus replace-only model overlays, independent of the installed asset inodes."""
from common import *
import os,subprocess,shutil,yaml,hashlib
side=sys.argv[1]
stage=ROOT/'work/stage'
rel=Path('worlds/mm7/models')
live=REPO/'assets_dev'
root=stage/'roots-mounted'/side
def put(source,target):
    target.parent.mkdir(parents=True,exist_ok=True)
    temp=target.with_name(target.name+'.a12tmp')
    shutil.copyfile(source,temp);os.replace(temp,target)
# PhysFS refuses symlink escapes. Mount each private root from regular files using the pilots' hard-link snapshot.
if not root.exists():
    root.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run(['cp','-al',live,root],check=True)
selected=yaml.safe_load((ROOT/'integration/mm7-actors.yml').read_text())
installed=yaml.safe_load((live/rel/'actors.yml').read_text())['actors']
assert selected==[a for a in installed if a['model']==str(rel/BODY.name)]==yaml.safe_load((BEFORE/'actors_entries.yml').read_text())
put(live/rel/'actors.yml',root/rel/'actors.yml')
src=stage/side/'source'; cooked=stage/side/'cooked'
for asset in (BODY,SWORD):
    source=EXPORT if asset==BODY and side=='candidate' else asset
    put(source,src/rel/asset.name)
subprocess.run([sys.executable,REPO/'tools/cook_models.py','--profile','desktop','--source',src,'--output',cooked],check=True)
receipt={}
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
for asset in (BODY,SWORD):
    built=cooked/rel/asset.name
    if asset==SWORD or side=='before':
        reference=BEFORE/'runtime'/asset.name
        if sha(built)!=sha(reference):
            print('Using immutable desktop control',asset.name,flush=True)
            built=reference
    put(built,root/rel/asset.name)
    receipt[str(src/rel/asset.name)]=sha(src/rel/asset.name)
    receipt[str(built)]=sha(root/rel/asset.name)
for f in (cooked/rel/'textures').iterdir():
    put(f,root/rel/'textures'/f.name);receipt[str(f)]=sha(f)
save(stage/side/'receipt.json',dict(hashes=receipt,rows=selected,manifest=sha(root/rel/'actors.yml')))
