"""Cook only the candidate. Give the engine a private read-through root for each side."""
import difflib
import re
import subprocess
import sys
import yaml
from common import OLD, OUT, P, REPO, Glb, save, sha

from pathlib import Path
rel=Path('worlds/mm7/models')
live=REPO/'assets_dev'
stage=P/'work/stage'
source=stage/'source'
cooked=stage/'cooked'
(source/rel).mkdir(parents=True,exist_ok=True)
src=source/rel/OUT.name
if not src.is_symlink(): src.symlink_to(OUT)
subprocess.run([sys.executable,REPO/'tools/cook_models.py','--source',source,'--output',cooked,'--profile','desktop',
                '--only',str(rel/OUT.name)],check=True)
rows=yaml.safe_load((OLD.parent/'mm7_actors.yml').read_text())
hits={}
for path in sorted(live.glob('worlds/*/models/actors.yml')):
    found=[r for r in yaml.safe_load(path.read_text())['actors'] if r.get('model')==str(rel/OUT.name)]
    if found: hits[path.relative_to(live).as_posix()]=found
assert list(hits.values())==[rows]
save(P/'review/after/bindings.json',hits)
for side,body,tex,master in [('before',OLD.with_name('mm7_m394_runtime.glb'),OLD.parent/'runtime/textures',OLD),
                             ('after',cooked/rel/OUT.name,cooked/rel/'textures',OUT)]:
    overrides={rel/OUT.name:body,**{rel/'textures'/t.name:t for t in tex.glob('*.oytex')}}
    if side=='after':
        shared=live/rel/'actors.yml'
        original=shared.read_text()
        revised,n=re.subn(r'(- descriptor: Sea Monster [ABC]\n  model: worlds/mm7/models/mm7_m394.glb\n(?:(?!- descriptor:).)*?gait_rate: )\[0.8, 1.5\]',r'\g<1>[0.8, 2.05]',original,flags=re.S)
        assert n==3
        binding=stage/'actors.yml'
        binding.write_text(revised)
        (P/'export/actors.patch').write_text(''.join(difflib.unified_diff(original.splitlines(True),revised.splitlines(True),
            fromfile='a/assets_dev/worlds/mm7/models/actors.yml',tofile='b/assets_dev/worlds/mm7/models/actors.yml')))
        overrides[rel/'actors.yml']=binding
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
