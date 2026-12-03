"""Cook only into the pilot and assemble two read-through asset roots. No cooker output points to shared content."""
from common import *
import subprocess,shutil,yaml,os
repo=ROOT.parents[2]
stage=ROOT/'work/stage'; rel=Path('worlds/mm7/models'); body='mm7_m406.glb'
src=stage/'source'; cooked=stage/'cooked'; (src/rel).mkdir(parents=True,exist_ok=True)
shutil.copyfile(EXPORT,src/rel/body)
subprocess.run([sys.executable,str(repo/'tools/cook_models.py'),'--source',str(src),'--output',str(cooked),'--profile','desktop','--only',str(rel/body)],check=True)
shared=repo/'assets_dev'
def replace(source,destination):
    fresh=destination.with_suffix(destination.suffix+'.pilot-tmp')
    if fresh.exists(): fresh.unlink()
    os.link(source,fresh); fresh.replace(destination)
for version in ('before','candidate'):
    dst=stage/'roots'/version
    dst.parent.mkdir(exist_ok=True)
    if not dst.exists():
        subprocess.run(['cp','-al',shared,dst],check=True)
    replace(cooked/rel/body if version=='candidate' else BEFORE/'mm7_m406_runtime.glb',dst/rel/body)
    replace(BEFORE/'mm7_m406_sword_runtime.glb',dst/rel/'mm7_m406_sword.glb')
    manifest=yaml.safe_load((shared/rel/'actors.yml').read_text())
    rows=yaml.safe_load((ROOT/'integration/mm7_actors.yml' if version=='candidate' else BEFORE/'mm7_actors.yml').read_text())
    lookup={a['descriptor']:a for a in rows}
    previous=yaml.safe_load((BEFORE/'mm7_actors.yml').read_text())
    installed = [a for a in manifest['actors'] if a['descriptor'] in lookup]
    assert installed in (previous, yaml.safe_load((ROOT/'integration/mm7_actors.yml').read_text()))
    manifest['actors']=[lookup.get(a['descriptor'],a) for a in manifest['actors']]
    target=stage/(version+'-actors.yml'); target.unlink(missing_ok=True); target.write_text(yaml.safe_dump(manifest,sort_keys=False)); replace(target,dst/rel/'actors.yml')
    textures = (cooked/rel if version=='candidate' else BEFORE)/'textures'
    for x in textures.iterdir():
        replace(x,dst/rel/'textures'/x.name)
