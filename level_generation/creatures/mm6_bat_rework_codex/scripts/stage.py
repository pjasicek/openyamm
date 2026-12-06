"""Cook only the candidate. Give the engine a private read-through root for each side."""
import subprocess
import sys
import yaml
from common import OLD, OUT, P, REPO, Glb, save, sha

from pathlib import Path
rel=Path('worlds/mm6/models')
live=REPO/'assets_dev'
stage=P/'work/stage'
source=stage/'source'
cooked=stage/'cooked'
(source/rel).mkdir(parents=True,exist_ok=True)
src=source/rel/OUT.name
if not src.is_symlink(): src.symlink_to(OUT)
recipe=src.with_suffix('.cook.yml')
if not recipe.exists():recipe.symlink_to(OUT.with_suffix('.cook.yml'))
assert recipe.resolve()==OUT.with_suffix('.cook.yml')
subprocess.run([sys.executable,REPO/'tools/cook_models.py','--source',source,'--output',cooked,'--profile','desktop',
                '--only',str(rel/OUT.name)],check=True)
rows=yaml.safe_load((OLD.parent/'mm6_actors.yml').read_text())
hits={}
for path in sorted(live.glob('worlds/*/models/actors.yml')):
    found=[r for r in yaml.safe_load(path.read_text())['actors'] if r.get('model')==str(rel/OUT.name)]
    if found: hits[path.relative_to(live).as_posix()]=found
assert list(hits.values())==[rows]
save(P/'review/after/bindings.json',hits)
# Keep the comparison mount on the dated baseline even after the reviewed Bat is installed.
baseline = OLD.parent / 'runtime'
for side,body,tex,master in [('before',baseline/OUT.name,baseline/'textures',OLD),
                             ('after',cooked/rel/OUT.name,cooked/rel/'textures',OUT)]:
    overrides={rel/OUT.name:body,**{rel/'textures'/t.name:t for t in (tex.glob('*.oytex') if tex else [])}}
    root=stage/'roots'/side
    folders={d for f in overrides for d in f.parents}
    for d in sorted(folders,key=lambda d:len(d.parts)):
        dest=root/d
        assert not dest.is_symlink()
        dest.mkdir(parents=True,exist_ok=True)
        for name in {f.name for f in (live/d).iterdir()} | {f.name for f in overrides if f.parent==d}:
            child=d/name
            if child in folders: continue
            path=root/child
            target=overrides.get(child,live/child)
            if target.is_dir() and path.is_symlink() and path.readlink()==target: continue
            if target.is_file() and path.is_file() and not path.is_symlink() and path.samefile(target): continue
            if path.is_symlink(): path.unlink()
            if target.is_dir():
                assert not path.exists()
                path.symlink_to(target)
            else:
                tmp=path.with_name(path.name+'.a18tmp')
                tmp.unlink(missing_ok=True)
                tmp.hardlink_to(target)
                tmp.replace(path)
    receipt=Glb(root/rel/OUT.name).json['asset']['extras']['openyamm_cooked']
    assert receipt['source_sha256']==sha(master)
    save(P/f'review/{side}/cook.json',dict(receipt=receipt,runtime_sha256=sha(body),
         texture_hashes={p.name:sha(p) for p in overrides.values() if p.suffix=='.oytex'}))
